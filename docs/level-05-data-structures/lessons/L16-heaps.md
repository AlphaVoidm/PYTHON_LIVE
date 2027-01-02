# Priority queues and heaps: the compromise that beats both lists

The priority queue exists because FIFO is not always right, and GTG's opening example is an air-traffic control centre deciding which aircraft lands. Skiena states the ADT's advantage over sorting in two sentences:

> "The priority queue is an abstract data type that provides more flexibility than simple sorting, because it allows new elements to enter a system at arbitrary intervals." (TADM p. 88)

> "It can be much more cost-effective to insert a new job into a priority queue than to re-sort everything on each such arrival." (TADM p. 88)

That is the workload this lesson measures: elements arriving and leaving interleaved, so neither "keep it unsorted" nor "keep it sorted" is obviously right. The heap's answer is to be neither:

> "use the structure of a binary tree to find a compromise between elements being entirely unsorted and perfectly sorted" (GTG p. 370)

and the payoff is stated as a bound: "This data structure allows us to perform both insertions and removals in logarithmic time" (GTG p. 370).

## Two properties, one array

> "In a heap T, for every position p other than the root, the key stored at p is greater than or equal to the key stored at p's parent." (GTG p. 370)

That is the heap-order property, and its consequence is why `min` is free: "a minimum key is always stored at the root of T" (GTG p. 370). The second property is structural — the tree must be complete — and completeness is what turns the tree into an array:

> "The array-based representation of a binary tree (Section 8.3.2) is especially suitable for a complete binary tree T." (GTG p. 376)

L13 measured that representation on a chain and found it ruinous: 21 nodes needing 1,048,576 slots. Here, the completeness guarantee makes it exact, and the probe checks it:

```console
$ python3 docs/level-05-data-structures/probes/L16-heaps.py
== the heap property and the packing, checked on a random array
   heap-order violations among 10000 nodes: 0
   nodes stored in indices 0..9999: exactly 10000 slots, no gaps (compare L13's 1,048,576)
   root is the minimum: True
   last index 9999 is a leaf: its children would be at 19999 and 20000, both past the end
```

Zero gaps, zero violations, no pointers. A heap is the one place in this level where the array representation of a tree is unambiguously correct — and it is correct *because* the structure is constrained, not because arrays are generally better.

One terminology note the book makes explicitly: "the heap data structure defined here has nothing to do with the memory heap" (GTG p. 370). L31 covers the memory heap; they share a name and nothing else.

## Three implementations, one workload

```console
== three implementations, one mixed workload (n inserts + n extract-mins)
       n   unsorted list    sorted list    heap (heapq)
    5000        243.3 ms         4.2 ms         1.24 ms
   10000        989.5 ms        16.2 ms         2.73 ms
   20000       3957.3 ms        68.7 ms         6.11 ms
```

All three are correct — the probe asserts their outputs are equal — and they are **648×** apart at n = 20,000.

Read the doubling ratios. The unsorted list goes 243 → 989 → 3,957 ms: a factor of **4.1 and 4.0**, quadratic, because each extract-min scans n items (L07's `min` row). The sorted list goes 4.2 → 16.2 → 68.7: a factor of **3.9 and 4.2**, *also* quadratic — even though its minimum is at index 0, because `bisect.insort` shifts and `pop(0)` shifts again.

That second column is worth dwelling on, because it is the answer to a natural objection. GTG notes that a sorted list can be stored in reverse so the minimum sits at the end, and the probe tests that variant:

```console
== keeping the smallest at the end does not rescue the sorted list
   n=  5000: descending list with pop()      3.3 ms (the insort is still O(n))
   n= 10000: descending list with pop()     12.7 ms (the insort is still O(n))
```

**3.3 → 12.7 ms** — still a factor of 3.8, still quadratic. Removing the shift on removal does not help, because the insertion is the shift. A sorted list cannot do better than O(n) per insertion, so a workload with n insertions is Θ(n²) whatever direction it is stored in.

The heap's column is 1.24 → 2.73 → 6.11 ms, ratios of **2.2 and 2.2** — that is n log n behaving like n over this range, and it is the only column that is not quadratic.

## Bottom-up construction: O(n) that is hard to see

Elementary theory says building a heap by n successive insertions is Θ(n log n) worst case, while bottom-up heapification is Θ(n). "there is an alternative bottom-up construction method that runs in O(n) time" (GTG p. 380). The measurement on random input is deflating:

```console
== bottom-up construction versus n pushes
        n     heapify    n pushes   ratio
   200000     6.82 ms    13.57 ms    2.0x
   400000     16.07 ms    28.87 ms    1.8x
   800000     32.69 ms    55.72 ms    1.7x

== counting the sifts, not just the seconds
       n    bottom-up comparisons   push comparisons   ratio
    1023                 1,932              2,304    1.2x
   16383                30,864             37,425    1.2x
   65535               123,356            149,914    1.2x
```

Counting comparisons rather than seconds gives the reason the time ratio is only ~1.8×: **1.2×**, not log n. On *random* input, a newly appended element usually satisfies the heap property immediately, so each insertion costs about 1.6 comparisons instead of log n. Building by insertion is Θ(n) in expectation on random data — the Θ(n log n) bound is a worst case, and random data does not reach it.

The adversarial input does:

```console
== the same comparison, on the input that makes pushing expensive
   (keys arriving in decreasing order: every insertion sifts to the root)
       n    bottom-up comparisons   push comparisons   ratio
    1023                 2,026              8,192    4.0x
   16383                32,738            196,578    6.0x
   65535               131,038            917,413    7.0x
```

Descending keys make every insertion sift all the way to the root: **917,413** comparisons against **131,038**, and the ratio climbing 4.0 → 6.0 → 7.0 toward log n. Bottom-up stays at ~1.88n comparisons per element (123,356 for 65,535 nodes at random, 131,038 at worst) — it does not care about input order at all.

Two lessons, both of which have appeared before in this level. First, an asymptotic bound is a statement about a family of inputs; if your data is random, the worst case may be unreachable and the "better" algorithm may only be 20% better. Second, the difference between Θ(n) and Θ(n log n) is invisible at n = 10⁵ and obvious at n = 10⁹ — and the comparison count is the honest way to see it at small n.

## heapq: functions over your list, not a class

> "That module does not provide any priority queue class; instead it provides functions that allow a standard Python list to be managed as a heap." (GTG p. 384)

So the heap property lives in a plain list, and you are responsible for not breaking it. The consequence that bites everyone is that `heapq` compares the *whole element*, not a key:

```console
== heapq takes elements as their own keys
   two equal priorities with dict payloads: TypeError: '<' not supported between instances of 'dict' and 'dict'
   popped: (0, 2, 'call back the client')
   popped: (1, 0, 'pay rent')
   popped: (1, 1, 'buy milk')
```

Two jobs with equal priority and dict payloads raise `TypeError`, because the tuple comparison falls through to the second element. The fix is a monotonic counter as the middle element of a three-tuple: it breaks ties deterministically, makes every comparison total, and preserves FIFO order within a priority class — the same ordering discipline L09 measured for queues.

## Heapsort is a heap plus n removals

```console
== heapsort is a heap plus n removals
   n= 200000: heapsort    141.3 ms | sorted()   42.9 ms | 3.3x
   n= 400000: heapsort    325.4 ms | sorted()   96.7 ms | 3.4x
```

Heapsort is **3.3–3.4×** slower than Timsort at both sizes, with both growing by about 2.3× per doubling. Heapsort's O(n log n) is honest but its constant is bad: every extraction sifts down the whole height, and the memory access pattern jumps around the array. Timsort exploits runs and near-sortedness; heapsort exploits nothing about the data.

This is a case where the theoretically-optimal algorithm is not the practical one, and the same sentence will appear in L30 when quicksort is measured against `sorted()`.

## Divergences and caveats

| The book | Here |
| --- | --- |
| Bottom-up construction claimed O(n) with a full-tree assumption (n = 2^\{h+1\} − 1) | Measured at four sizes including non-full trees; ~1.88n comparisons every time |
| Proof that n insertions are O(n log n) | True, and unreached on random input: 1.2× against bottom-up, not 16× |
| Sorted list as a "trivial" O(1) min | Measured: extraction from the front shifts, and the insertion shifts anyway — Θ(n²) total |
| `heapq` described as functions on a list | The no-class design shown to be the source of the tuple-tie `TypeError` |
| Heapsort presented in 9.4 | Measured against Timsort: 3.4× behind |

## Limits of this lesson

- **No decrease-key or meldable heaps**, which matter for L27's shortest paths; GTG defers them and so does this lesson.
- **No k-way merge application** — that is the natural use of `heapq` in an external sort and appears in L30.
- **Comparison counts come from a hand-written heap**, not from `heapq`'s C code; the asymptotics transfer, the exact constants do not.
- **Random and descending inputs only** — no sweep over input orderings.
- **Heap height assumed ⌊log₂ n⌋**; verified by assertion on one size rather than exhaustively.

## Connections

- **L07** measured the list operations whose asymmetry forces the heap's design.
- **L13** showed the array representation failing on a chain; completeness is the condition that saves it.
- **L06** is the amortised argument the heap avoids needing — every heap operation is worst-case logarithmic.
- **L17** builds an adaptable priority queue, which is where `update`/`remove` on an arbitrary entry appears.
- **L19** implements a map with a hash table; **L22** implements one with a tree — the heap is the third answer, for when you only need the minimum.
- **L27** uses heaps in Dijkstra and Prim.
- **L30** compares heapsort, quicksort and Timsort with a growth fit.

## Questions this lesson should let you answer

1. What two properties define a heap, and which is structural?
2. Why is the array representation exact for a heap but ruinous for an arbitrary tree?
3. Why are both list-based priority queues quadratic on an interleaved workload?
4. Why is `min` free on a heap, and what does it cost on an unsorted list?
5. What is bottom-up heap construction, and why is it O(n)?
6. Why is building a heap by insertion only ~1.2× worse on random data?
7. Which input makes inserting n elements cost Θ(n log n)?
8. Why does `heapq` raise on equal priorities with dict payloads, and what is the standard fix?
9. Why is heapsort 3.4× behind Timsort at the same asymptotics?
10. What does a heap give up, compared with a sorted list or a balanced tree?

## Exercises

1. Run the three implementations on the interleaved workload and reproduce the 648× gap.
2. Store the sorted list in descending order with `pop()` and show it is still quadratic.
3. Measure `heapify` against n pushes at three sizes and report the time ratio.
4. Count comparisons for both constructions on random input and explain the 1.2×.
5. Repeat with descending keys and explain the 7×.
6. Verify zero heap-order violations after `heapify` on a random array of 10,000 keys.
7. Show that a heap of n entries occupies exactly n array slots.
8. Trigger the `heapq` tuple `TypeError` and fix it with a counter.
9. Measure heapsort against `sorted()` at two sizes.
10. Implement `sift_down` and count comparisons for a 65,535-node heap.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| The ADT beats sorting | TADM p. 88 | "The priority queue is an abstract data type that provides more flexibility than simple sorting, because it allows new elements to enter a system at arbitrary intervals." |
| Why it is cheaper | TADM p. 88 | "It can be much more cost-effective to insert a new job into a priority queue than to re-sort everything on each such arrival." |
| The compromise | GTG p. 370 | "use the structure of a binary tree to find a compromise between elements being entirely unsorted and perfectly sorted" |
| Logarithmic both ways | GTG p. 370 | "This data structure allows us to perform both insertions and removals in logarithmic time" |
| Heap-order property | GTG p. 370 | "In a heap T, for every position p other than the root, the key stored at p is greater than or equal to the key stored at p's parent." |
| Minimum at the root | GTG p. 370 | "a minimum key is always stored at the root of T" |
| Not the memory heap | GTG p. 370 | "the heap data structure defined here has nothing to do with the memory heap" |
| Arrays suit complete trees | GTG p. 376 | "The array-based representation of a binary tree (Section 8.3.2) is especially suitable for a complete binary tree T." |
| Bottom-up is O(n) | GTG p. 380 | "there is an alternative bottom-up construction method that runs in O(n) time" |
| `heapq` is functions | GTG p. 384 | "That module does not provide any priority queue class; instead it provides functions that allow a standard Python list to be managed as a heap." |

All ten quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L16-heaps.py`.
