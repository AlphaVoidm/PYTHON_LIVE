# Choosing the container: the decision map

Twenty-nine lessons have built the containers. This one is about picking one, and it is built from TADM's exercise set (§3.10), which is a catalogue of *design* questions rather than implementation questions — "give an algorithm", "design a data structure" — where the interesting decision is which container to reach for.

The frame comes from GTG's own admissions that there is no universal answer:

> "using a variety of data structures demonstrating a trade-off of advantages and disadvantages" (GTG p. 407)

> "There are trade-offs involving efficiency, memory usage, and stability." (GTG p. 567)

> "The sorting algorithm best suited for a particular application depends on the properties of that application." (GTG p. 567)

Each of the eight problems below is implemented **two ways** and timed on a workload that exercises it. The margins are the decision map.

## The eight problems, each decided by measurement

```console
                  problem                    A                    B               winner   margin
      3-1 balanced parens                stack              counter              counter     1.3x
        3-10 anagram test            sort both          count array            sort both     1.3x
     3-10 anagram classes           sorted key            count key           sorted key     1.6x
         3-11 member test            bytearray                  set            bytearray     5.0x
      3-22 running median            two heaps          insort list           two heaps    10.3x
      3-23 prefix print      sorted + bisect          linear scan      sorted + bisect    84.1x
            3-24 k-unique dict of last positions   sliding window set   sliding window set     1.7x
      3-25 best-fit packing  linear scan of bins    sorted free space    sorted free space   147.7x
```

Four of the eight are decided by more than 10×, and three by more than 80×. The small margins are as instructive as the large ones.

### 3-1 Balanced parentheses — the counter wins by 1.3× and is still the wrong answer

> "A common problem for compilers and text editors is determining whether the parentheses in a string are balanced and properly nested." (TADM p. 103)

```console
   3-1 balanced parens: stack    19.53 ms | counter    15.54 ms -> counter by 1.3x
      both accept the valid string; on a string with an extra ')' at index 100,000 the stack
      reports index 100,000 while the counter only says False
```

On 400,000 characters a single integer counter is **1.3× faster** than a stack of indices, because it allocates nothing. But TADM's problem asks for the *position* of the offending parenthesis, and a counter cannot produce one. A 1.3× speed-up that loses the answer is not a trade — it is a different problem.

### 3-4 A stack that reports its minimum

> "Design a stack S that supports S.push(x), S.pop(), and S.findmin(), which returns the minimum element of S. All operations should run in constant time." (TADM p. 103)

```console
   build (push 200,000, keeping a parallel minimum stack): 36.9 ms
   findmin with the auxiliary stack: 0.058 us per call
   findmin by rescanning:            1438.2 us per call (24591x)
```

The fix is a second stack: **one extra pointer per element** buys 24,591×. This is L17's locator pattern in miniature — pay a little on update to make a query O(1) — and it is the cheapest deal in the whole level.

### 3-10 Anagrams — the asymptotically better algorithm loses

> "Two strings X and Y are anagrams if the letters of X can be rearranged to form Y." (TADM p. 104)

```console
   3-10 anagram test: sort both    16.48 ms | count array    20.63 ms -> sort both by 1.3x
      per pair: 0.82 us vs 1.03 us over 20,000 pairs
   3-10 anagram classes: sorted key    61.00 ms | count key    96.16 ms -> sorted key by 1.6x
```

Sorting is O(m log m) and the counting array is O(m), and **sorting wins by 1.3×** — because `sorted` on an 8-character string runs in C while the counting loop is 8 Python iterations of `ord` arithmetic. For anagram *classes* the same holds: hashing a `bytes` key built by C-level sorting beats hashing a 26-element tuple.

The lesson is not "asymptotics don't matter". It is that the asymptotics of the alphabet here are constants (m ≤ 9), and at m = 9 the constant factor is the whole story.

### 3-11 An O(1) worst-case dictionary

> "Design a dictionary data structure in which search, insertion, and deletion can all be processed in O(1) time in the worst case." (TADM p. 104)

```console
   3-11 member test: bytearray    43.37 ms | set   217.21 ms -> bytearray by 5.0x
      builds: bytearray 47.1 ms vs set 89.0 ms; the bytearray is a flat 1 MB whatever the occupancy
      the bytearray is O(1) worst case; the set is O(1) expected and needs 500,000 entries of space
```

A direct-address bytearray over a universe of 10⁶ answers a million membership tests **5× faster** than `set`, with a **worst-case** O(1) rather than L18's expected O(1). The price is stated in TADM's own problem ("integers drawn from a finite set 1, 2, …, n") — the universe must be known and small enough to allocate. When it is, the hash table is strictly dominated.

### 3-22 Running median — three structures, three regimes

> "Design a data structure that supports the following two operations: insert(x) … median() … All operations must take O(log n) time on an n-element set." (TADM p. 105)

```console
   3-22 running median: two heaps    83.72 ms | insort list   861.02 ms -> two heaps by 10.3x
      sorting on demand on the first 12,500 items:    905.0 ms, (11x the two-heap version on the full 100,000)
      all three produce identical medians for all 10,000 queries
```

L17's double-heap is **10.3× faster than `bisect.insort`** into a sorted list, because the list pays O(n) per insert to move elements while a heap pays O(log n). Sorting on demand is worse still: **905 ms for the first 12,500 items alone**, more than the heap spends on all 100,000. Three containers for one problem, a factor of 11 between the best and the worst on a workload of only 100,000 inserts.

### 3-23 Printing every string with a prefix

> "We seek to print out all strings beginning with a particular prefix p." (TADM p. 105)

```console
   3-23 prefix print: sorted + bisect     10.57 ms | linear scan   889.03 ms -> sorted + bisect by 84.1x
```

TADM's own hint is to use the balanced dictionary, and it works: `bisect` to the first candidate, then walk forward while the prefix matches. **84×** over scanning 120,000 words. L26's trie would be in the same regime; the sorted array gets there with no extra structure at all, which is why it is usually the first thing to try.

### 3-24 k-uniqueness — the window beats the dictionary

> "An array A is called k-unique if it does not contain a pair of duplicate elements within k positions of each other" (TADM p. 105)

```console
   3-24 k-unique: dict of last positions    79.02 ms | sliding window set    47.36 ms -> sliding window set by 1.7x
      naive O(nk) scan on the first 40,000 elements:     62.8 ms, against 7.9 ms for the dict version on the same slice (8x)
```

The dictionary of last positions is O(n) and the sliding window is O(nk) *in the worst case*, yet the window wins by 1.7×: it holds at most k entries (50) so its touches are always in cache, while the dictionary grows to 400,000 entries and pays L28's 52 bytes each. **The smaller working set beats the better bound** — this is the only case in the eight where the theoretically worse structure is the right container.

### 3-25 Best-fit bin packing — the same algorithm, 148× apart

> "The best-fit heuristic for bin packing is as follows." (TADM p. 105)

```console
   3-25 best-fit packing: linear scan of bins  2757.76 ms | sorted free space    18.67 ms -> sorted free space by 147.7x (10042 bins both ways, identical count)
```

Both programs implement best-fit exactly — the bin counts are identical (10,042) and the probe asserts it. One finds the smallest bin that fits by scanning every bin in Python; the other keeps the free space sorted and binary-searches. **147.7×** for the same output.

This is the level's most repeated lesson in its purest form: it was never about the algorithm. L27's adjacency map against the matrix, L26's trie against the scan, and this are the same finding — the container determines the constant, and the constant can be two orders of magnitude.

## The decision map

What the eight measurements and the previous twenty-nine lessons jointly imply:

| If the dominant operation is… | Use | Because | Measured |
| --- | --- | --- | --- |
| append/pop at the end | list (L02, L05) | amortised O(1), 8 bytes per pointer | L02: 86 resizes per million appends |
| insert/remove at both ends | deque (L09) | O(1) both ends | L09: 21× over a list-based queue |
| index by integer in a dense range | list or bytearray (here) | direct addressing, O(1) worst case | 5× over `set` |
| membership / mapping by arbitrary key | dict, set (L18–L20) | O(1) expected, 50 bytes per entry | L18: 463× over a sorted list for counting |
| ordered iteration, range queries | sorted array + bisect (here, L23) | O(log n) search, poor updates | 84× over a scan |
| ordered iteration with updates | AVL, red-black, skip list (L21–L25) | O(log n) both | L23: 79× over an unbalanced BST |
| prefix / text queries | trie, sorted array (L26, here) | O(\|p\| + s) | L26: 40×; here 84× |
| extremes and priority order | heap (L16, L17) | O(1) min, O(log n) update | L17: 280× over sorting |
| a query that a second structure makes O(1) | augment (3-4 here, L17) | one pointer per element | 24,591× |
| small working set, hot loop | whatever is smallest (here) | cache, not complexity | 1.7× for the "worse" bound |

Three rules that the measurements support:

1. **The operation mix decides, not the data.** Every pair above was the same input, two containers.
2. **Two orders of magnitude is normal** for a container change; 1.3× is not worth an argument unless it changes what the code can compute (3-1).
3. **The asymptotically worse structure sometimes wins** (3-24), and only a measurement tells you when.

## Divergences and caveats

| The book | Here |
| --- | --- |
| TADM poses these as design exercises, with no measurements | Each is implemented twice and timed on a workload |
| TADM's hints point at the intended structure | Two of the eight hints lose to the alternative (3-10, 3-24) |
| GTG's tables give asymptotics per operation | The decision map adds the constant factor, which is where the decisions actually live |
| Complexity classes assumed to dominate | Python-level constants dominate five of the eight comparisons |

## Limits of this lesson

- **Eight problems, not a survey.** The map omits graphs, text indexes beyond prefixes, and external memory (L27, L26, L29 cover those).
- **The workloads are synthetic** and one size each; a different size moves several of these margins (3-23 and 3-25 shrink at small n, 3-24 grows with k).
- **Wall clock in CPython is a specific cost model.** A C implementation would reverse 3-10 and narrow 3-24.
- **No memory-limited regime is tested** except where noted; L28 is where memory dominates.
- **The problems are TADM's, and the solutions chosen are mine** — other correct solutions would produce different margins.

## Connections

- **L02–L09** settled the contiguous containers; 3-11 and 3-23 here are their direct applications.
- **L16–L17** supplied the heap that wins 3-22 and 3-25's sorted structure.
- **L18–L21** are the hash and skip-list answers behind 3-11, 3-23 and 3-24.
- **L22–L25** are the ordered trees behind 3-23's balanced-dictionary hint.
- **L26** is the trie that 3-23 could also have used.
- **L31** takes this map and applies it to one workload with all five containers, end to end.

## Questions this lesson should let you answer

1. When is the simpler structure the wrong answer despite being faster?
2. What does an auxiliary stack buy in a min-stack, and what does it cost?
3. Why does sorting beat a counting array for anagram detection here?
4. When is a direct-address array strictly better than a hash table?
5. Why do two heaps beat a sorted list for a running median?
6. Why does `bisect` over a sorted array answer prefix queries well?
7. When does a smaller working set beat a better complexity bound?
8. Why does the same algorithm run 148× faster with a different container?
9. What three rules does the decision map reduce to?
10. Which of these margins would you expect to change in C?

## Exercises

1. Implement balanced-parenthesis checking with a stack and with a counter.
2. Show the counter cannot report the offending index.
3. Add a minimum stack and measure `findmin` against a rescan.
4. Compare sorting and counting for anagram detection at alphabet sizes 8 and 64.
5. Compare a bytearray and a set for membership over a known universe.
6. Implement a running median three ways and time them.
7. Answer 100 prefix queries against a sorted list and a scan.
8. Test k-uniqueness with a dictionary and a window; vary k.
9. Implement best-fit packing with a scan and with a sorted structure.
10. Write the decision table for a problem you actually own.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Many implementations, real trade-offs | GTG p. 407 | "using a variety of data structures demonstrating a trade-off of advantages and disadvantages" |
| Trade-offs involve more than speed | GTG p. 567 | "There are trade-offs involving efficiency, memory usage, and stability." |
| Fit the structure to the application | GTG p. 567 | "The sorting algorithm best suited for a particular application depends on the properties of that application." |
| Arrays and lists trade off | GTG p. 256 | "We will demonstrate a trade-off of advantages and disadvantages when contrasting array-based sequences and linked lists." |
| Priority-queue strategies trade off | GTG p. 370 | "The two strategies for implementing a priority queue ADT in the previous section demonstrate an interesting trade-off." |
| Problem 3-1 | TADM p. 103 | "A common problem for compilers and text editors is determining whether the parentheses in a string are balanced and properly nested." |
| Problem 3-4 | TADM p. 103 | "Design a stack S that supports S.push(x), S.pop(), and S.findmin(), which returns the minimum element of S. All operations should run in constant time." |
| Problem 3-11 | TADM p. 104 | "Design a dictionary data structure in which search, insertion, and deletion can all be processed in O(1) time in the worst case." |
| Problem 3-10 | TADM p. 104 | "Two strings X and Y are anagrams if the letters of X can be rearranged to form Y." |
| Problem 3-22 | TADM p. 105 | "Design a data structure that supports the following two operations" |
| Problem 3-22, second operation | TADM p. 105 | "Return the median of all elements so far." |
| Problem 3-23 | TADM p. 105 | "We seek to print out all strings beginning with a particular prefix p." |
| Problem 3-24 | TADM p. 105 | "An array A is called k-unique if it does not contain a pair of duplicate elements within k positions of each other" |
| Problem 3-25 | TADM p. 105 | "The best-fit heuristic for bin packing is as follows." |

All fourteen quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L30-decision-map.py`.
