# Dynamic arrays and amortised append

L05 left a question open: an array needs a size fixed at allocation time, and yet `list` grows without limit. The book's framing is exactly that problem —

> "the capacity of an array cannot trivially be increased by expanding into subsequent cells." (GTG p. 192)

— and its answer is the one every dynamic array uses:

> "a list instance maintains an underlying array that often has greater capacity than the current length of the list" (GTG p. 192)

This lesson re-runs the book's own experiment on a 2024 interpreter, gets **different numbers**, and then does the thing the book does on paper: counts the copies to show that append is amortised O(1), and then finds the single slowest append to show what "amortised" does not promise.

## The book's experiment, re-run

The book infers capacity from `sys.getsizeof` by watching where the number jumps. Ten years later the jumps are still there, at different places:

```console
$ python3 docs/level-05-data-structures/probes/L06-dynamic-array.py
== the book's experiment, re-run on this interpreter
empty list: 56 bytes
n=  0:   56 bytes, capacity 0
n=  1:   88 bytes, capacity   4  <- grew
n=  5:  120 bytes, capacity   8  <- grew
n=  9:  184 bytes, capacity  16  <- grew
n= 17:  248 bytes, capacity  24  <- grew
```

The book measured "an empty list instance already requires a certain number of bytes of memory (72 on our system)" (GTG p. 194) and the first insert taking it "from 72 to 104, an increase of exactly 32 bytes" (GTG p. 194). Here: **56 → 88, an increase of exactly 32 bytes** — the same 32-byte jump, four slots at 8 bytes each, on a smaller header. The mechanism is identical; only the object's bookkeeping shrank.

Note the sequence after that: 4, 8, 16, 24. Not doubling, and the 16 → 24 step is a 1.5× jump. That is a 2013-vs-now difference worth pursuing, because the book's whole proof assumes doubling.

## The policy is not doubling any more

```console
== the full growth pattern up to a million
number of resizes: 86
first ten (length, capacity): [(1, 4), (5, 8), (9, 16), (17, 24), (25, 32), (33, 40), (41, 52), (53, 64), (65, 76), (77, 92)]
last five: [(586033, 659292), (659293, 741708), (741709, 834428), (834429, 938736), (938737, 1056084)]
capacity multiplier per resize: min 1.125, max 2.000
final capacity minus length (slack slots): 56084
```

A million appends caused **86 resizes**, and beyond the first few each one grows capacity by about **12.5%**, not 100%. CPython's growth rule is `newsize + newsize>>3 + 6`, which is why the multipliers are 1.125 and why the last rows show capacity ≈ 1.125 × length.

This matters for the analysis and not for the conclusion. Amortised O(1) needs *geometric* growth — any constant factor above 1 works, and 1.125 is one — but the **constants** change: 12.5% growth means more frequent copies (86 instead of ~20) and much less wasted slack at the end (56,084 slots instead of up to a million). It is a deliberate trade of copy work for memory, and it is the kind of trade this level keeps asking you to notice.

## Counting the copies: the amortised argument made concrete

The book proves Proposition 5.1 with cyber-dollars, noting that "there are many simple append operations for each expensive one" (GTG p. 197) and concluding that "the total time to perform a series of n append operations in S, starting from S being empty, is O(n)" (GTG p. 198), so "the amortized running time of each append operation is O(1)" (GTG p. 198).

The same claim falls out of a two-line simulation:

```console
== amortisation, counted: doubling versus growing by one
n=  1000: doubling copies      1023 (1.0 per append) | +1 copies     499500 ( 499.5 per append)
n= 10000: doubling copies     16383 (1.6 per append) | +1 copies   49995000 (4999.5 per append)
n= 50000: doubling copies     65535 (1.3 per append) | +1 copies 1249975000 (24999.5 per append)
```

Doubling copies about **1–1.6 elements per append** no matter how many appends there are; growing by one copies exactly `n/2` per append. The difference between O(1) and O(n) per operation is right there, and the total-copy column is the cyber-dollar ledger: 65,535 copies for 50,000 appends, which is the geometric series `1 + 2 + 4 + ... ≤ 2n`.

The book's own argument is worth reading for the accounting (GTG p. 198): charge each append three cyber-dollars, spend one, bank two, and the bank pays for the next resize. The technique generalises — L24 uses the same accounting for splay trees.

## Timing a real dynamic array

```console
== a pure-Python dynamic array against list.append
300000 appends: pure Python    65.41 ms | list.append    16.74 ms | list is 4x faster
same contents: True
```

A `DynamicArray` that doubles and copies in a Python loop is only **4× slower** than `list.append` for 300,000 appends. That is a smaller gap than expected, and the reason is the amortisation itself: copying happens 19 times, so almost all of the 300,000 iterations do a single store. The pure-Python overhead per append — a method call, a comparison, an index write — dominates, not the resizing.

A naive implementation that copies on *every* append would be ~150,000× worse in copy volume. The 4× figure is the price of Python, not the price of the algorithm.

## What "amortised" does not promise

```console
== the worst single append is not amortised
slowest single append: 52.1 us at n=295847 (a resize)
average of the next 1000 appends: 0.080 us
```

One append took **52 microseconds** while the average is **0.08** — a 650× worst case, sitting at the resize boundary. Amortised O(1) is a statement about a **sequence** of operations; it says nothing about any single one, and a system with a latency budget has to care about the 52 µs, not the average.

Figure 5.13 (GTG p. 197) is this measured phenomenon drawn as a bar chart: primitive operations per append across sixteen inserts, with spikes exactly at 1, 2, 4, 8 and 16. Under the 2013 doubling policy the spikes sit at powers of two; on this interpreter they sit at the resize points the growth table above reports — 1, 5, 9, 17, 25 — which is the same picture with a different schedule. This is the first place in the level where the distinction between "total cost" and "worst case" is a practical engineering problem rather than a definition.

## The other end of the array

```console
== insert at the front is the other cost
1000 front inserts into n=  1000:    0.58 ms (  0.58 us each)
1000 front inserts into n= 10000:    3.26 ms (  3.26 us each)
1000 front inserts into n= 50000:   15.55 ms ( 15.55 us each)
```

Inserting at index 0 shifts every element, so the cost per insert grows linearly with the list: 0.58, 3.26 and 15.55 µs as n goes 1,000 → 10,000 → 50,000 — approximately 5× for each 5× in n. Ten thousand such inserts into a 50,000-element list is 15 ms, and a million is minutes. That is precisely the workload a **deque** exists for (L09), and the reason "use a list as a queue" is a bug at scale rather than a style preference.

## Divergences from the 2013 text

| The book | Python 3.11.2 here |
| --- | --- |
| Empty list 72 bytes; 72 → 104 on first insert | 56 bytes; 56 → 88 — same 32-byte step, smaller header |
| Doubling strategy, proved with `2^k`-sized reallocations | Geometric growth of 1.125 (`newsize + newsize>>3 + 6`), 86 resizes for a million appends |
| Slack after growth is up to 100% of length | Slack is 56,084 slots at one million, because the growth factor is small |
| `sys.getsizeof` used to infer capacity | Same technique, re-derived with the 3.11 header size |

## Limits of this lesson

- **Capacity is inferred, not exposed.** `sys.getsizeof` divided by the pointer size gives the allocation only because a list's only variable-size part is its slot array; that inference is stated, not proved from CPython source.
- **The 1.125 factor is read from behaviour**, not from the source: the probe reports the multipliers and the lesson names the documented-looking rule as a likely explanation, not as a line of C that was read.
- **Only `append` and front `insert` are measured.** `pop`, `extend`, `remove` and slicing are L07's subject.
- **Timing includes interpreter noise**; the 4× and 650× figures are stable to within ~20% between runs, not exact.
- **Memory fragmentation and `realloc` behaviour are invisible here.** The probe measures what `sys.getsizeof` and `tracemalloc` report, not what the allocator does.

## Connections

- **L05** showed why cells must be fixed-width; this lesson shows how a fixed-width block is grown.
- **L07** measures every `list` operation, including the ones shifted by front insertion.
- **L09** builds the deque that makes front insertion O(1).
- **L24** reuses the cyber-dollar accounting to prove splay-tree amortised cost.
- **L31** benchmarks containers on workloads where these constants decide the winner.

## Questions this lesson should let you answer

1. Why can't an array simply grow into the memory after it?
2. How can capacity be inferred from `sys.getsizeof`, and what is the assumption?
3. Why does geometric growth give amortised O(1) while `+1` growth does not?
4. What did the book measure as 72 → 104, and what is it here?
5. Why do 86 resizes still mean O(1) amortised per append?
6. What is the worst single append, and why does amortised analysis not cover it?
7. Why is `insert(0, x)` linear, and what structure fixes it?
8. Why is a pure-Python doubling array only 4× slower than `list.append`?

## Exercises

1. Reproduce the capacity table for n = 0…20 and mark every jump.
2. Count the resizes for one million appends and compute the average number of appends between them.
3. Simulate doubling growth and +1 growth for n = 20,000 and compare total copies.
4. Compute the total copies for growth factors 1.125, 1.5, 2 and 3, and explain the trade each makes.
5. Time a pure-Python dynamic array against `list.append` at 100,000 and 1,000,000 appends.
6. Find the worst single append in a million and report its position relative to a power of two (or not).
7. Measure front insertion at four sizes and confirm the linear growth.
8. Write a `pop_front` on a list and measure it; then explain why `collections.deque` exists.
9. Show that a list built with `[None] * n` then filled by index avoids all resizing, and time it.
10. State one situation where the 12.5% growth policy is better than doubling and one where it is worse.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Arrays cannot grow in place | GTG p. 192 | "the capacity of an array cannot trivially be increased by expanding into subsequent cells" |
| Lists over-allocate | GTG p. 192 | "a list instance maintains an underlying array that often has greater capacity than the current length of the list" |
| The book's empty-list size | GTG p. 194 | "We see that an empty list instance already requires a certain number of bytes of memory (72 on our system)." |
| The book's first insert | GTG p. 194 | "the number of bytes jump from 72 to 104, an increase of exactly 32 bytes" |
| Cheap ops outnumber expensive ones | GTG p. 197 | "there are many simple append operations for each expensive one" |
| Amortisation as a technique | GTG p. 197 | "using an algorithmic design pattern called amortization" |
| Proposition 5.1 | GTG p. 198 | "the total time to perform a series of n append operations in S, starting from S being empty, is O(n)" |
| The per-operation bound | GTG p. 198 | "the amortized running time of each append operation is O(1)" |

All eight quotes are verified against the PDF's own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L06-dynamic-array.py`; the capacity and copy counts are exact, the timings are not.
