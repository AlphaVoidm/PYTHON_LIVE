# Multidimensional data and the row-major trap

> "A two-dimensional array is sometimes also called a matrix." (GTG p. 219)

Every table, grid, image and adjacency matrix in the rest of this level is one of these, and Python has no built-in for it. The book's answer is the one everyone uses — "A common representation for a two-dimensional data set in Python is as a list of lists." (GTG p. 219) — and it comes with a construction bug so common that the chapter spends a full page on it.

This lesson covers the bug, the cost of the four ways to store a 1000×1000 table, and the finding that surprised me: **traversal order matters more than representation**, and the "flat array with offset arithmetic" that looks fastest on paper is not the fastest thing in Python.

## The construction bug, in the book's own sequence

The book walks through the attempts in order, and so does the probe:

```console
$ python3 docs/level-05-data-structures/probes/L08-matrices.py
== three ways to write the same 3x6 table
A. [0] * (r*c) gives a single list of length 18 - not a table
B. [[0]*c] * r: setting data[2][0] = 100 gives [[100, 0, 0, 0, 0, 0], [100, 0, 0, 0, 0, 0], [100, 0, 0, 0, 0, 0]]
   every row is the same object: True | True
C. [[0]*c for _ in range(r)]: setting data[2][0] = 100 gives [[0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0], [100, 0, 0, 0, 0, 0]]
   rows are distinct objects: 3 distinct rows
```

`[0] * (r*c)` is flat, not two-dimensional. `[[0]*c] * r` is a list of lists — and every element is the **same** list, which the book states precisely: "The problem is that all r entries of the list known as `data` are references to the same instance of a list of `c` zeros." (GTG p. 220) Writing to `data[2][0]` therefore wrote to all three rows.

The fix is the comprehension, and the book explains why it works: "By using list comprehension, the expression `[0] * c` is reevaluated for each pass of the embedded for loop." (GTG p. 221) — a fresh list per row, which is exactly what "we must ensure that each cell of the primary list refers to an independent instance of a secondary list" (GTG p. 221) demands.

This is not a curiosity. At the size a real table reaches, one write is a silent corruption:

```console
== the same bug at scale: one write, a thousand rows changed
rows changed by one write: 1000 of 1000
rows changed by one write: 1 of 1000
```

One assignment to `bad[0][0]` changed **every row** of a 1000×1000 table. Nothing raised, nothing warned; the table simply became wrong in a way that a row-wise checksum would catch and a column-wise one would not.

## What a 1000×1000 table costs, four ways

```console
== what a 1000x1000 integer table costs, four representations
list of lists (zeros)          build    39.2 ms | peak    8.07 MB | getsizeof   0.01 MB
list of lists (distinct ints)  build   298.5 ms | peak   31.84 MB | getsizeof   0.01 MB
flat list                      build   289.7 ms | peak   39.99 MB | getsizeof   8.00 MB
flat array('q')                build   285.3 ms | peak    8.18 MB | getsizeof   8.18 MB
```

Read the third column first: `getsizeof` on a list of lists reports **0.01 MB** for an 8 MB structure, because it measures the outer list only — 1,000 pointers. Every lesson so far has warned that `getsizeof` is shallow; this is the case where believing it is catastrophic.

With `tracemalloc` the real numbers separate cleanly:

- **zeros, nested:** 8.07 MB, all of it pointers, because the single `0` object is shared.
- **distinct ints, nested:** 31.84 MB — 8 MB of pointers plus 1,000,000 integers at ~24 bytes each.
- **flat list:** 39.99 MB — the same pointers and the same integers, minus the 1,000 inner-list headers.
- **flat `array('q')`:** 8.18 MB, because there are no integer objects at all.

So the compact representation is **4.9× smaller** than the flat list and 3.9× smaller than the nested one at the same size. That is L05's finding restated for two dimensions, and it is why numeric work in Python either uses `array`/`memoryview` or leaves for NumPy.

## Traversal order beats representation

Here is where the intuition from L05 fails, and it is worth stating plainly: the compact flat array is **not** the fastest way to sum this table in Python.

```console
== traversal order matters more than representation
nested, row-major            22.2 ms  ( 1.0x the fastest)
nested, column-major         45.0 ms  ( 2.0x the fastest)
flat, row-major              36.6 ms  ( 1.7x the fastest)
flat, column-major           57.0 ms  ( 2.6x the fastest)
```

Four loops over the same 640,000 cells:

1. **Nested, row-major** is fastest — 22.2 ms. Iterating a row means iterating one contiguous list object, and the inner loop does `row[j]` with no arithmetic.
2. **Nested, column-major** doubles to 45.0 ms, because each step re-fetches `nested[i]` — a pointer dereference into a different list object per element.
3. **Flat, row-major** pays for the offset arithmetic: `flat[base + j]` is one addition per element, and that addition costs more than the pointer dereference it replaces (36.6 ms).
4. **Flat, column-major** is worst at 57.0 ms — offset arithmetic *and* a stride of `n` through memory.

Two conclusions, both measured. First, **contiguous iteration of the outer structure is what the CPU rewards**; a flat array only wins once the loop is in C, which is why NumPy exists and why plain-Python "compact is faster" is false (L05 measured the same thing for `sum`). Second, **column-major access doubles the cost on either representation**, and no amount of clever storage fixes a bad access order.

The last pair of prints makes the same point at the level of a single index:

```console
nested[i][j]:    424.8 us for 1000 rows
flat[i*n + j]:   439.9 us for 1000 rows
```

Two list lookups cost essentially the same as one lookup plus a multiply-add, because in CPython the arithmetic and the additional `BINARY_SUBSCR` are the same order of work. The "one indirection is cheaper than one multiplication" folklore is false here — and it is exactly why L27's adjacency-list-versus-matrix decision will be made on memory and access pattern, not on address arithmetic.

## Transposing, and the type that changes under you

```console
== transposing: zip builds tuples, and the rows are still shared references
3x4 becomes 4 rows of 3 | first row: (0, 4, 8)
cell types after zip: tuple (tuples, not lists)
```

`list(zip(*m))` is the idiomatic transpose and it returns **tuples**, not lists: the transpose of a list of lists is a list of tuples, so writing to `transposed[0][1]` raises `TypeError` rather than mutating the original. That is a feature when you wanted a read-only view and a bug when you did not, and it is the kind of quiet type change that L02's protocol discussion prepares you for.

## Divergences and caveats

- Figure 5.23 (GTG p. 220) draws the aliased construction — three row arrows into one six-cell list. The probe reproduces the corruption rather than trusting the picture.
- All sizes here are 64-bit CPython 3.11.2: 8-byte slots, ~24-byte small integers in the nested case, 56-byte list headers.
- The traversal comparison uses a deliberate full-matrix sum so that the difference is in access order, not in loop count; a workload dominated by something else would blunt it.
- `zip(*m)` materialises every row as a tuple, so transposing a 1000×1000 table allocates a second full set of pointers — it is not free, only convenient.

## Limits of this lesson

- **No NumPy.** Two-dimensional numeric work in Python is done with NumPy in practice; it belongs to level 04, and this level stays with the built-in tools so the costs are visible.
- **No cache instrumentation.** "Column-major is slower" is measured as a timing difference; the cache-miss counts are L29's subject.
- **Only integer tables.** Float tables behave identically in structure but differ in object size, and are not tabulated here.
- **The 1000×1000 case is the largest measured.** At 10,000² the flat array would be the only practical representation, but the probe keeps to sizes that run in seconds.
- **No sparse structures.** Matrices with mostly zeros are L21's and L27's territory.

## Connections

- **L05** measured referential versus compact storage for one dimension; this lesson is the same question with a second index.
- **L07** established that iteration cost depends on access pattern; here the pattern is the row/column axis.
- **L19** uses the same table-thinking for hash tables, where the offset arithmetic is inside the interpreter.
- **L27** chooses between adjacency matrices (compact, O(V²)) and adjacency lists (referential, O(V+E)) using exactly these trade-offs.
- **L29** explains the column-major penalty in terms of cache lines.

## Questions this lesson should let you answer

1. Why is `[[0]*c] * r` wrong, and what does it actually build?
2. What does `[0] * (r*c)` produce, and why is it not a matrix?
3. Why does `getsizeof` report 0.01 MB for an 8 MB table?
4. Which is smaller at 1000×1000: nested lists of distinct integers, a flat list, or a flat `array('q')` — and by how much?
5. Why is the flat array **not** the fastest way to sum in pure Python?
6. Why does column-major traversal double the cost on both representations?
7. Why does `zip(*m)` change the row type?
8. When does "one indirection beats one multiplication" turn out to be false?

## Exercises

1. Build a 3×6 table three ways and show the aliasing by writing one cell.
2. Reproduce the thousand-row corruption and then fix it with a comprehension.
3. Measure `getsizeof` and `tracemalloc` peaks for the four representations.
4. Sum a 800×800 table row-major and column-major on nested lists; report both times.
5. Repeat the sum on a flat `array('q')` and explain why it does not win.
6. Transpose a 3×4 list of lists with `zip`, then show that writing to the result raises.
7. Build a matrix with `[row[:] for row in m]` and show it is a deep-enough copy for row-level writes but not for cell-level ones.
8. Write the row-major index formula and use it to access the same cell three ways: nested, flat list, flat array.
9. Compare iterating `for row in matrix:` against `for i in range(n): matrix[i]` and explain the difference.
10. State when you would store a table flat and when you would store it nested.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Two-dimensional data is a matrix | GTG p. 219 | "A two-dimensional array is sometimes also called a matrix." |
| List of lists is the usual representation | GTG p. 219 | "A common representation for a two-dimensional data set in Python is as a list of lists." |
| The intent being built | GTG p. 220 | "If our goal were to create the equivalent of a two-dimensional list of integers" |
| Why the multiplication fails | GTG p. 220 | "The problem is that all r entries of the list known as data are references to the same instance of a list of c zeros." |
| What a correct table requires | GTG p. 221 | "we must ensure that each cell of the primary list refers to an independent instance of a secondary list" |
| Why the comprehension works | GTG p. 221 | "By using list comprehension, the expression [0] c is reevaluated for each pass of the embedded for loop." |

All six quotes are verified against the PDF's own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L08-matrices.py`; the memory and row-count figures are stable, the timings are not.
