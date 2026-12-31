# Python's sequences and the low-level array underneath

Every sequence type in Python — `list`, `tuple`, `str` — is built on the same low-level idea: "each uses a low-level concept known as an array to represent the sequence" (GTG p. 184). What separates them is *what* sits in the array. A `str` stores characters; a `list` stores references to objects somewhere else in memory. Get that distinction straight and the cost of every operation in the next four lessons becomes predictable rather than mysterious.

The chapter's justification for looking under the hood is worth keeping, because it is this level's justification too: understanding the representation is what makes a slice, a copy or an `extend` behave the way it does, and it is what stops `[0] * 8` from being either a surprise or a bug.

## Memory as numbered bytes, and the one rule arrays obey

> "each byte of memory is associated with a unique number that serves as its address" (GTG p. 185)

An array is a run of those bytes holding related values, indexed from zero. One rule makes random access possible:

> "Each cell of an array must use the same number of bytes." (GTG p. 186)

Fixed-width cells turn indexing into arithmetic: address of `A[k]` is the base address plus `k` times the cell width, so any index costs the same. That is the entire reason `a[k]` is O(1) and the reason a compact structure can afford binary search, binary heaps and the offset arithmetic used for matrices.

A Python `list` cannot satisfy the rule directly, because its elements are strings or integers of wildly different sizes. So it uses the escape hatch the book describes:

> "Python represents a list or tuple instance using an internal storage mechanism of an array of object references." (GTG p. 187)

The cells are all the same width — 8 bytes for a pointer on this machine ("a referential structure will typically use 64-bits for the memory address stored in the array", GTG p. 190) — and the objects themselves live wherever the allocator put them.

## The referential list, seen directly

```console
$ python3 docs/level-05-data-structures/probes/L05-arrays.py
== a list holds references, and repetition shows it
ids of the eight cells: 1 distinct object(s)
after counters[2] += 1: [0, 0, 1, 0] | cell 2 is a new object: True | others untouched: True
a copied list shares its elements: True
```

`[0] * 8` produced eight cells pointing at **one** object — "Technically, all eight cells of the list reference the same object" (GTG p. 189). That is harmless because integers are immutable: `counters[2] += 1` computed a new integer and stored its address in cell 2, leaving the other seven alone. The same mechanism explains why `list(names)` copies the *structure* and shares the *elements* — the behaviour L02 measured for shallow copies.

It is also the reason `[[0] * 3] * 2` is a trap and `[[0] * 3 for _ in range(2)]` is not: repetition duplicates references, and references to a mutable object duplicate the object's *use*, not the object.

## Compact storage: the same values with no objects

```console
== the same values, stored compactly
array: array('q', [10, 20, 30]) | itemsize: 8 | len: 3 | getsizeof: 104
memoryview of it: [10, 20, 30]
two reads of cell 0 are distinct objects: True (boxed on access)
```

`array.array('q', ...)` stores 8-byte integers **in the cells**. There is no per-element object; each read constructs a Python `int` on the way out, which is why two reads of the same cell are different objects. That boxing is the whole ergonomic difference between the two storage schemes: referential storage makes every element a first-class object at all times, compact storage makes it an object only for as long as you are holding it.

The book's own motivating example is a million 64-bit integers — "suppose we wish to store a sequence of one million, 64-bit integers" (GTG p. 190) — and the measurement says exactly how much that costs:

```console
== one million 64-bit integers, three ways
list of ints  : build  273.53 ms | peak   39.99 MB | getsizeof   8.00 MB
array('q')    : build  318.86 ms | peak    8.18 MB | getsizeof   8.18 MB
bytearray     : build    0.74 ms | peak    8.00 MB | getsizeof   8.00 MB
```

Read the `list` row carefully, because it is the lesson's central number: `getsizeof` reports **8 MB** (the pointer array) while `tracemalloc` reports **40 MB** of real allocation. The missing 32 MB is one million integer objects at 32 bytes each. The `array` row is 8.18 MB total, all of it data.

`bytearray` is the extreme: 8 MB and 0.74 ms to allocate, because it is a block of zeroed bytes with no interpretation at all. Nothing is being stored except the bytes themselves.

## Smaller is not faster

```console
== compact is smaller, not automatically faster
sum over list :    4.29 ms (total 499999500000)
sum over array:   10.68 ms (total 499999500000)
```

The compact array is **2.5× slower** to sum than the list it saves 5× the memory on. Every element read from an `array('q')` boxes a fresh Python `int`, and `sum` over a list of existing `int` objects does no such work. So "compact arrays have several advantages over referential structures in terms of computing performance" (GTG p. 190) is true of **memory** and false of **element-by-element Python loops**.

This is the single most useful sentence in the lesson for practical work: compact storage pays when the data is handled in bulk by something that understands the buffer (`memoryview`, `bytes`, a NumPy array, a C extension) and loses when the access pattern is one Python object at a time. L34 will return to exactly this trade under the name "vectorise the inner loop".

## Strings are compact, but the width is decided per string

The book states the 2013 model plainly: "Python internally represents each Unicode character with 16 bits" (GTG p. 186). Python 3.3 changed that with PEP 393, and the difference is measurable on any string:

```console
== strings are compact, and the width depends on the text (PEP 393)
latin-1 : 1000 chars, 1049 bytes, 1.05 bytes per char
2-byte  : 1000 chars, 2074 bytes, 2.07 bytes per char
4-byte  : 1000 chars, 4076 bytes, 4.08 bytes per char
```

The same length, three different sizes: the interpreter picks the narrowest of 1, 2 or 4 bytes per character that can hold the widest code point in that string. So "a string is an array of 2-byte cells" is a 2013 fact that is now true only for text in the Basic Multilingual Plane, and the constant-time indexing guarantee survives either way because the width is uniform *within* a string.

## Two dimensions on one block

A matrix stored as a flat array is indexed by arithmetic — `flat[r * cols + c]` — which is the definition of row-major layout, and the reason the width must be fixed:

```console
== a two-dimensional array is offset arithmetic on one block
flat[r*cols + c]: [[0, 1, 2, 3], [4, 5, 6, 7], [8, 9, 10, 11]]
list of lists agrees: True
getsizeof flat: 144 | nested: 352
```

Same values, 144 bytes against 352 for the same 3×4 grid as nested lists — the difference is four list headers and their pointer arrays. L08 takes this further, where the naive nested construction becomes an O(n²) allocation mistake.

## Fixed width, and what it forbids

```console
== compact arrays have fixed-width cells, lists do not
array('b').append(128) -> OverflowError signed char is greater than maximum
a list element may grow without limit: 1000000000000000000000000000000 | its size: 40 bytes
```

An `array('b')` cell is one signed byte, so 128 does not fit and the append raises. A list cell is a pointer to an arbitrary `int` object, so a 30-digit integer is fine and occupies 40 bytes elsewhere. Compactness is a contract about **range**; referential storage is a contract about **flexibility**, and the level's structures choose between those contracts explicitly.

## Building compactly

```console
== building compactly: frombytes beats appending
append loop:    32.34 ms | frombytes:     0.25 ms | 129x
same contents: True
```

Growing a compact array one element at a time pays Python-level overhead per element; handing it a block of bytes pays it once. **129×** is not a micro-optimisation, it is the difference between two different costs — and it previews L06, where the same insight (bulk move versus per-element work) is what makes `list.append` amortised O(1) in the first place.

## Divergences from the 2013 text

| The book | Python 3.11.2 here |
| --- | --- |
| "each Unicode character with 16 bits" | PEP 393: 1, 2 or 4 bytes per character, chosen per string — measured at 1.05 / 2.07 / 4.08 |
| A million 64-bit integers "might hope to use 64 million bits" | `array('q')` delivers 8.18 MB; the list alternative costs 40 MB because of one object per element |
| Arrays presented as a memory-layout concept | `array`, `bytearray` and `memoryview` make the layout addressable from Python, at the cost of boxing on every read |

## Limits of this lesson

- **No C-level layout inspection.** Buffer offsets are demonstrated through `memoryview`, not through `ctypes` pointer arithmetic or `id()` hex dumps; addresses are not stable facts to teach from.
- **`ctypes` arrays are not used.** The book's low-level array section motivates `ctypes`, but `array.array` and `memoryview` cover the same ground with less risk.
- **Only 64-bit `array` codes are timed.** `array('i')` and `array('d')` behave the same way with different `itemsize`; the platform dependence of `itemsize` is stated rather than tabulated.
- **NumPy is out of scope here.** It is the industrial version of this idea and belongs to level 04's array work, not to this level's structure-building.
- **Cache effects are deferred.** The reason a compact structure can be faster in C but slower in Python is partly locality; L29 measures locality properly.

## Connections

- **L01** measured 8 bytes per list slot; this lesson shows what those slots point at, and what an alternative looks like.
- **L02**'s shallow copy is the referential structure's copy semantics; `list(names)` was the same measurement in a different costume.
- **L06** explains how a compact array grows without copying on every append.
- **L08** builds matrices and shows the nested-list trap at scale.
- **L29** revisits locality and the memory hierarchy, where compactness starts winning in Python too.

## Questions this lesson should let you answer

1. Why must every cell of a compact array be the same width?
2. What exactly does a `list` store in its cells, and how wide is a cell on this machine?
3. Why is `[0] * 8` safe but `[[0] * 3] * 2` a trap?
4. Why does `getsizeof` report 8 MB for a list holding 40 MB of integers?
5. When is an `array('q')` the right choice, and when is it the wrong one?
6. What changed about Python strings after the 2013 edition, and what stayed the same?
7. How does row-major indexing turn two indices into one address?
8. Why is `frombytes` 129× faster than appending in a loop?

## Exercises

1. Show that eight cells of `[0] * 8` share one object, then break the sharing deliberately.
2. Measure the real memory of a million-element list against `array('q')` and `bytearray` with `tracemalloc`, and compute the ratio.
3. Sum a million integers from a list and from an array; explain the sign of the result.
4. Measure `sys.getsizeof` for the same string length in latin-1, 2-byte and 4-byte text.
5. Build a 4×6 matrix as a flat array and as nested lists; compare memory and indexing arithmetic.
6. Trigger an `OverflowError` with `array('b')` and store the same value in a list.
7. Build a 200,000-element array by appending and by `frombytes`, and report the ratio.
8. Use `memoryview` to read every other element of an array without copying it.
9. Explain why a `tuple` of million integers is not smaller than a `list` of them.
10. Write one sentence stating when you would choose compact storage in Python and one stating when you would not.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Sequences rest on arrays | GTG p. 184 | "each uses a low-level concept known as an array to represent the sequence" |
| Bytes have addresses | GTG p. 185 | "each byte of memory is associated with a unique number that serves as its address" |
| Fixed-width cells | GTG p. 186 | "Each cell of an array must use the same number of bytes." |
| The 2013 Unicode claim | GTG p. 186 | "Python internally represents each Unicode character with 16 bits" |
| Lists store references | GTG p. 187 | "Python represents a list or tuple instance using an internal storage mechanism of an array of object references." |
| Repetition aliases | GTG p. 189 | "Technically, all eight cells of the list reference the same object" |
| Compact arrays' advantage | GTG p. 190 | "Compact arrays have several advantages over referential structures in terms of computing performance." |
| 64-bit pointers | GTG p. 190 | "a referential structure will typically use 64-bits for the memory address stored in the array" |
| The million-integer example | GTG p. 190 | "suppose we wish to store a sequence of one million, 64-bit integers" |

All nine quotes are verified against the PDF's own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L05-arrays.py`; build times move between runs, the memory figures do not.
