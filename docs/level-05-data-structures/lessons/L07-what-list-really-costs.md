# What `list` really costs, measured

The book gives two tables that together define the `list` class's contract: Table 5.3 for the operations that do not mutate (GTG p. 202) and Table 5.4 for the ones that do (GTG p. 204). This lesson takes both tables to the machine — every row, timed — and finds that they are correct, that several of them hide a constant factor that grows with `n`, and that one of them is the reason `str +=` in a loop is a bug.

That last one is not a list operation at all, but it is the most common way the table is misapplied: `str` is immutable, so the `+=` row's amortised O(1) does not carry over.

## The contract, in the book's words

| Operation | Book says | Measured at n = 10⁶ |
| --- | --- | --- |
| `data[j]` | O(1) | 71.7 ns |
| `data[j] = val` | O(1) | 159.7 ns |
| `len(data)` | O(1) | 75.7 ns |
| `append` | O(1) amortised | 70.2 ns |
| `pop()` | O(1) amortised | 63.2 ns |

Those five are the constant-time row, and the numbers are within a factor of 2.5 of each other — which is what "constant time" looks like when you measure it: not identical, but not growing.

The mutating table's careful language is the part worth quoting, because it is where the subtlety lives:

> "inserts a given value into the list at index 0 ≤ k ≤ n while shifting all subsequent elements back one slot" (GTG p. 204)

and for `append`, that "it requires Ω(n) time because the underlying array is resized, but it uses O(1) time in the amortized sense" (GTG p. 204) — the two-part claim L06 verified by counting copies.

## The linear rows, measured at two sizes

```console
$ python3 docs/level-05-data-structures/probes/L07-list-costs.py
== linear operations, one call each
operation                 n=1,000,000  n=4,000,000   ratio  book
insert(0)                     0.597 ms      4.524 ms    7.6  O(n)
insert(n//2)                  0.217 ms      1.514 ms    7.0  O(n-k+1)
pop(0)                        0.323 ms      3.192 ms    9.9  O(n)
del data[k] (middle)          0.150 ms      1.202 ms    8.0  O(n-k)
value in data (absent)        6.417 ms     25.521 ms    4.0  O(n)
data.index(n-1)               8.079 ms     31.394 ms    3.9  O(n)
data[:] copy                  7.707 ms     36.238 ms    4.7  O(n)
data + other                 16.983 ms     93.513 ms    5.5  O(n1+n2)
data.count(0)                 7.936 ms     37.237 ms    4.7  O(n)
```

Two groups, and the difference between them is the lesson.

The **scanning** operations — `in`, `index`, slice, `count`, `+` — quadrupled when `n` quadrupled (ratios 3.9–5.5). They read every element once, in order, and the cost tracks the element count. That is O(n) behaving exactly as advertised, with the small excess over 4.0 explained by allocation and by the memory traffic of the larger copy.

The **shifting** operations — `insert(0)`, `pop(0)`, `del` in the middle — grew by **7 to 10×** for the same 4× in `n`. The asymptotic claim is still right (they are linear), but the constant is not: moving a million 8-byte references is a 8 MB `memmove`, and moving four million is 32 MB, which no longer fits in cache. The book's own experiment reports the same shape — "inserting at the beginning of a list is most expensive, requiring linear time per operation" (GTG p. 205) — while "Inserting at the end displays O(1) behavior, akin to append." (GTG p. 205)

The book's own Table 5.5 makes the same point with the same operation and a different measurement convention: inserting at index 0 into a growing list, averaged over a sequence of N calls, costs **351,590 µs per operation at N = 1,000,000**, while inserting at the end costs 0.397 µs. Those two numbers are 10⁶ apart, and neither contradicts the 0.597 ms measured above — the book averages over a loop where the *average* list holds n/2 elements and therefore shifts n/2 references each time, while this probe times one insertion into an already-full million-element list. Same operation, three different questions, three different numbers.

So the practical reading of Table 5.4 is: the O(n) rows are right, and at scale they are *worse* than linear in wall-clock because the constant grows with the working set. L29 measures that locality effect directly; here it is enough to note that the same table row can be 4× and 10× depending on which direction the data moves.

## Membership depends on where the value sits

The book is precise about this — "Each of the count, index, and contains methods proceed through iteration of the sequence from left to right." (GTG p. 203) — and the difference is enormous:

```console
== containment depends on where the value is
first  :   0.000 ms
last   :   6.421 ms
absent :   7.378 ms
```

`0 in data` is effectively free; `999_999 in data` costs 6.4 ms. This is why the book writes the cost as `O(k + 1)` rather than `O(n)`: the operation stops at the first match, and the absence check is the true worst case. It is also the single most common reason a loop over a list is slow while looking innocent — `if x in seen` inside a loop is O(n²) with a small constant, which is exactly the crossover L03 measured.

## Bulk operations beat loops

```console
== extend versus an append loop, 1,000,000 references each
extend:    4.58 ms | append loop:   41.87 ms | 9x

== += versus + on a list: same values, different object
base += more: best   2.57 ms, worst   5.51 ms
base + more: best  12.76 ms, worst  21.89 ms
+= keeps the same object: True | + builds a new one: True
```

`extend` is 9× faster than an append loop for the same result, because the copy happens once in C instead of a million times in Python. `+=` is about 5× faster than `+` **and** keeps the object identity, which is the difference L01 measured on integers now applied to a container: `base += more` mutated `base`, while `base + more` built a second list of two million references.

Which one you want is a semantic question, not a performance one — but the performance follows from the semantics, which is why the book lists `data1 += data2` and `data1.extend(data2)` together and gives them the same cost (GTG p. 204).

## Sorting and reversing

```console
== reverse and sort
reverse():  0.66 ms
sort():     498.91 ms
sorted():   peak 8.00 MB (a new list of 1000000 references)
```

`reverse()` is O(n) and does no allocation — 0.66 ms to flip a million elements by swapping references. `sort()` is O(n log n) and took 499 ms on a shuffled million, which is 750× the cost of the reversal; `sorted()` adds the 8 MB of a new reference array on top.

Nothing here contradicts Table 5.4. The point is the ratio: an O(n) operation on the same data is essentially free compared to an O(n log n) one, because the log factor is ~20 and Timsort's inner loop does real work per comparison.

## The row that does not transfer: `str +=`

```console
== string building: += in a loop against join
+= loop: 4.20 ms | join: 0.18 ms | 24x | same result: True
```

Twenty-four times slower for the same string, and the ratio grows with the number of pieces. The reason is that `list.__iadd__` extends a buffer in place — it is the row L06 proved amortised O(1) — while `str.__add__` cannot: strings are immutable, so each `+=` allocates a new string and copies everything accumulated so far. That is O(n²) over the loop, disguised by an operator that looks identical.

`''.join(pieces)` builds once, in C, from a known length. This is the one place where reading Table 5.4 as "`+=` is cheap" leads directly to a quadratic program, and it is why the book's own code fragments use `join` for string assembly.

## What the tables are good for

Tables 5.3 and 5.4 are a **shape** catalogue, and the measurements above say what shapes to expect:

| Question the table answers | Question it does not |
| --- | --- |
| Does this operation depend on n at all? | By how much, at the n you actually have |
| Which end of the list is cheap? | Whether a shifting constant will exceed a scanning one |
| Is the cost paid per operation or amortised? | What the worst single call costs |

The answers it does not give are exactly the ones L03's rig exists to supply, and every one of them was measured above.

## Divergences and caveats

- The O(n) shifting rows scale **super-linearly** in wall clock (7–10× for 4× data) because of memory bandwidth; the table's asymptotic claim stands, its constant does not.
- `data + other` measured 5.5× for a 4× size increase, since both operands grow.
- The `+=` versus `+` timings vary run to run (the first run of this probe showed 8.9 ms vs 6.3 ms because of allocator reuse); the **identity** difference is the reliable fact, and the timing difference is best-of-three.
- The book's Table 5.5 experiment (insert at 0, middle, end for N up to a million) was not fully replicated — the front-insert row is measured in L06 and here, the million-element loop is not, because it would dominate the probe's runtime.

## Limits of this lesson

- **Only one machine and one interpreter**; every absolute number is CPython 3.11.2 on this sandbox.
- **`sort()` timing depends on input order.** A shuffled list exercises Timsort's average case; an already-sorted list would be far faster, and that is L06's chapter-12 material.
- **No `bisect` or `heapq` comparison here** — sorted containers are L18–L21's subject.
- **Allocation effects are not isolated**: the `+=`/`+` comparison shows allocator variance across runs rather than a clean per-operation cost.
- **Strings are covered only for the `+`/`join` pattern**; the full string-cost story belongs with the text structures of L26.

## Connections

- **L06** proved append amortised O(1); this lesson shows what the same table says about the other mutating operations.
- **L05** explains why `extend` can move references in bulk — they are 8-byte pointers in one block.
- **L09** builds the deque that turns the 0.6 ms front insertion into O(1).
- **L19** makes `x in ...` O(1) with a hash table, which is the fix for the 6.4 ms scan.
- **L29** explains why the shifting rows scale worse than linearly.

## Questions this lesson should let you answer

1. Which five `list` operations are constant time, and what are their measured costs?
2. Why did `insert(0)` and `pop(0)` grow by 8–10× when n grew by 4×?
3. Why is membership O(k + 1) rather than O(n)?
4. Why is `extend` nine times faster than an append loop?
5. What is the semantic difference between `+=` and `+`, and which one allocates?
6. Why does `str +=` in a loop not inherit `list +=`'s amortised cost?
7. What does `sorted()` cost beyond `sort()`?
8. Which questions can Tables 5.3 and 5.4 answer, and which can only measurement answer?

## Exercises

1. Time all five constant-time operations and compare the spread.
2. Measure `insert(0)` at n = 10⁵, 10⁶ and 4×10⁶ and report the scaling ratios.
3. Show that `x in data` costs almost nothing for the first element and milliseconds for the last.
4. Build a million-element list with `extend` and with an append loop; report the ratio.
5. Use `id()` to show `+=` keeps identity and `+` does not.
6. Replace a `str +=` accumulation with `join` and measure the speedup at three sizes.
7. Compare `sort()` on a shuffled list and on an already sorted one.
8. Measure the memory `sorted()` adds over `sort()` for a million elements.
9. Explain, with a measurement, why `data[:]` is a copy while `reversed(data)` is not.
10. Write a loop that is accidentally O(n²) with `in`, then fix it with a set and measure both.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Tuples waste no slack | GTG p. 202 | "We note that tuples are typically more memory efficient than lists because they are immutable" |
| Non-mutating costs | GTG p. 202 | "Table 5.3: Asymptotic performance of the nonmutating behaviors of the list and tuple classes." |
| Scans run left to right | GTG p. 203 | "Each of the count, index, and contains methods proceed through iteration of the sequence from left to right." |
| Mutating costs | GTG p. 204 | "Table 5.4: Asymptotic performance of the mutating behaviors of the list class." |
| What insert shifts | GTG p. 204 | "inserts a given value into the list at index 0 ≤ k ≤ n while shifting all subsequent elements back one slot" |
| Append's two-part cost | GTG p. 204 | "it requires Ω(n) time because the underlying array is resized, but it uses O(1) time in the amortized sense" |
| Front insertion is linear | GTG p. 205 | "inserting at the beginning of a list is most expensive, requiring linear time per operation" |
| End insertion is constant | GTG p. 205 | "Inserting at the end displays O(1) behavior, akin to append." |

All eight quotes are verified against the PDF's own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L07-list-costs.py`; the ratios and the identity results are stable, the microsecond figures are not.
