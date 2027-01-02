# Memory hierarchies, caching, B-trees, external sorting and kd-trees

Every structure in this level has been analysed as if a memory access cost the same as any other. This lesson drops that assumption, and the structures change accordingly.

> "The amount of data can be so large that the overall performance of algorithms and data structures sometimes depends more on the time to access the data than on the speed of the CPU." (GTG p. 705)

Four consequences are measured here: locality inside one process, the cache policies that exploit it, the B-tree that exploits it across a disk boundary, the external merge sort that follows from B-trees' assumptions, and the kd-tree that applies the same "skip what you can prove irrelevant" logic to space instead of keys.

## Locality, measured in one process

Two properties justify every cache in the hierarchy:

> "Temporal locality: If a program accesses a certain memory location, then there is increased likelihood that it accesses that same location again in the near future." (GTG p. 707)
> "Spatial locality: If a program accesses a certain memory location, then there is increased likelihood that it soon accesses other locations that are near this one." (GTG p. 707)

The second is measurable with nothing but a large array and two access orders:

```console
== spatial locality: the same number of reads, two access orders
   buffer: 8,000,000 int64 = 64 MB, 1,000,000 reads each
   sequential:   56.53 ms ( 56.5 ns per read)
   random:      173.70 ms (173.7 ns per read)
   ratio: 3.1x slower when nothing is adjacent
```

The same million reads, the same array, the same interpreter — **3.1×** apart, purely because one order walks forward through cache lines and the other jumps. Note also that Python's per-element boxing hides much of the effect (a `list` of ints would show more); 3.1× is a *floor* for a locality penalty, not a ceiling.

## Cache replacement policies

> "First-in, first-out (FIFO): Evict the page that has been in the cache the longest" (GTG p. 709)
> "Least recently used (LRU): Evict the page whose last request occurred furthest in the past." (GTG p. 709)
> "Random: Choose a page at random to evict from the cache." (GTG p. 709)

One skewed trace (200,000 accesses over 20,000 items, Zipf weights, s = 1), a cache holding 500 items — 2.5% of the key space:

```console
       policy     hits  hit rate   time ms
          LRU  106,945     53.5%      55.5
         FIFO   97,732     48.9%      35.7
          LFU  123,620     61.8%     925.8
       Random   97,968     49.0%      69.1
   an infinite cache would hit 180,000 times (90.0%)
```

Three separate lessons in one table.

**Hit rate:** LFU (61.8%) beats LRU (53.5%) beats FIFO and Random (48.9%, 49.0%). On a *stationary* Zipf trace, frequency is the right signal — the popular items are popular forever, and LFU never forgets them.

**Cost:** the same LFU is **17× slower** (925.8 ms against 55.5 ms). Exact LFU has to find the least-frequent entry on every eviction, which is a scan; the O(1) policies are all within 2× of each other. An 8-point hit-rate gain over LRU, bought with a 17× slowdown, is a losing trade in memory.

**Gap to ideal:** an infinite cache would hit 90% of the time. With 2.5% of the key space, no policy gets past 62% — the cache size dominates the policy choice, which is why real systems tune capacity first and replacement second.

## B-trees: the same tree, with the node sized to the block

> "the main goal of maintaining such a collection in external memory is to minimize the number of disk transfers needed to perform a query or update. We refer to this count as the **I/O complexity** of the algorithm involved." (GTG p. 711)

That reframing produces the (a,b) tree, of which L25's (2,4) tree is the smallest case:

> "An (a,b) tree is a multiway search tree such that each node has between a and b children and stores between a−1 and b−1 entries." (GTG p. 712)
> "A B-tree of order d is an (a,b) tree with a = ⌈d/2⌉ and b = d." (GTG p. 714)

and the parameter is chosen from the hardware, not from theory:

> "we can choose d so that the d children references and the d−1 keys stored at a node can fit compactly into a single disk block" (GTG p. 714)

Measured with order 256 on 300,000 keys:

```console
   300,000 keys: B-tree of order 256 has height 3 (build 329 ms)
   search: 3.00 node visits per lookup, 1.326 us
   sorted array + bisect: 18.2 probes per lookup, 0.722 us
   a binary search visits one node per comparison (about 18 nodes for these keys),
   so the B-tree needs 6x fewer node accesses; if each node access were a disk
   seek, that factor would be the whole story. In memory it is not: bisect is 1.8x faster.
```

**Three node visits against eighteen** — the entire point of the structure, and the number that decides a database index. A search in a B-tree of this order touches 3 blocks where a binary tree touches 18; at a 10 ms disk seek each that is 30 ms against 180 ms, and at a 1,000× in-memory speed ratio it is the other way round. The measurement makes the trade explicit, and it is why `bisect` over a sorted array wins in RAM while B-trees win on disk.

## External-memory sorting

> "The main idea behind this variation is to merge many recursively sorted lists at a time, thereby reducing the number of levels of recursion." (GTG p. 715)

> "we specifically choose d = (M/B)−1 so that we can afford to keep one block from each input sequence in main memory at any given time" (GTG p. 716)

1,000,000 values sorted in chunks of 100,000, then merged ten ways:

```console
   1,000,000 values, chunks of 100,000 -> 10 sorted runs
   external sort:   611.8 ms, 41 block transfers of 800 kB
   sorted() in memory: 276.5 ms, 8.0 MB read once
   ratio: 2.1x slower, which is the price of the merge: 10 input streams and
   n log2 d = 3,321,928 additional comparisons on top of the chunk sorts
```

**41 block transfers** — 10 chunk reads and writes, 10 run reads, one output write, counted the way the theory counts them. The whole point is what those 41 transfers cost: in RAM, 611.8 ms against 276.5 ms (2.1×, all merge overhead); on disk, 41 transfers of 800 kB at 1 ms each is 41 ms against 8 MB of random access to a file that does not fit in memory. The comparison only favours the external sort when the data does not fit — which is exactly the condition GTG states.

The merge's arithmetic is worth checking: `n log₂ d = 3.3M` extra comparisons against a single sort's `n log₂ n = 19.9M` — multiway merging is not doing more comparison work overall, only more *transfers*, and transfers are what the external model counts.

## kd-trees: the same idea in space

> "Kd-trees and related spatial data structures hierarchically decompose space into a small number of cells, each containing only a few representatives from an input set of points." (TADM p. 460)

> "Partitioning stops after lg n levels, with every point in its own leaf cell." (TADM p. 460)

A kd-tree built over 100,000 points in the unit square, splitting on the median and alternating axes:

```console
   100,000 points, kd-tree built in 453 ms (median splits, alternating axis)
   200 box queries returning 18,474 points:
     kd-tree:    12.1 ms, 143 nodes visited per query
     linear scan:   814.2 ms, 100,000 points examined per query (67x)
   200 nearest-neighbour queries, all agreeing with brute force:
     kd-tree:     2.0 ms, 24 nodes visited per query
     brute force:  3704.4 ms (100,000 distances per query, 1829x)
```

Range search visits **143 nodes instead of 100,000 points** and returns the identical answer — the pruning rule is the same one a B-tree uses on keys, applied to a bounding box. Nearest-neighbour search is the more striking case: **24 nodes against 100,000 distances, 1,829×**, and every one of the 200 answers agrees with brute force.

TADM's note on choosing the split dimension is visible in that 24: "select the partition dimension that makes the resulting boxes as square or cube-like as possible" (TADM p. 461). Alternating axes gives boxes whose aspect ratio drifts, which is precisely why the visit count is 24 rather than the theoretical ~17 for a perfectly balanced tree.

## Divergences and caveats

| The book | Here |
| --- | --- |
| Disk blocks, transfers and I/O complexity as physical events | Counted, not performed: node visits play the role of block transfers, and the lesson says so |
| (a,b) trees with parameters chosen from block size B | One order, 256; the height-3 result is specific to it |
| External merge sort with real temporary files | In-memory chunks with the transfer count computed from the model |
| Cache policies as page replacement | Implemented over item ids with a hit/miss counter |
| kd-tree built by repeatedly splitting at medians (O(n log² n) here) | Median splits with alternating axes; TADM's suggested "largest dimension" rule is not implemented |

## Limits of this lesson

- **No real disk I/O.** Every external-memory number is a simulation of the transfer count; the wall-clock times are RAM timings and should not be read as disk times.
- **The locality measurement is Python-level**, where each element access allocates an `int`; a C or NumPy measurement would show a larger penalty.
- **One trace, one cache size, one skew.** LFU's advantage is a property of a stationary Zipf distribution and would narrow under a shifting one.
- **The kd-tree's pruning is measured, not its worst case**; adversarial point sets degrade kd-trees to linear scans, and none are tested.
- **No cache-oblivious structures** and no mention of the many external-memory variants GTG's chapter does not cover.

## Connections

- **L22–L25** are the in-memory search trees this lesson re-sizes for external memory; the B-tree is L25's (2,4) tree with a bigger node.
- **L21** used a skip list for range queries; a B-tree is the disk-resident answer to the same question.
- **L28** measured the memory *inside* the process; this lesson steps outside it.
- **L26**'s suffix arrays are the other place where preprocessing trades memory for query time.
- **L02** measured the array's contiguous layout and doubling policy; this lesson measures what contiguity is worth at 64 MB.

## Questions this lesson should let you answer

1. What are temporal and spatial locality, and how would you demonstrate each?
2. Why does the same million reads take 3.1× longer in random order?
3. What does LRU guarantee that FIFO does not?
4. Why is LFU rarely the right practical choice despite the best hit rate?
5. What is I/O complexity, and why does it replace comparison counts on disk?
6. Why is a B-tree's order chosen from block size?
7. How many block transfers does a B-tree search need for 300,000 keys?
8. What does the external merge sort save, and what does it cost?
9. Why does a kd-tree visit 24 nodes for a nearest neighbour instead of 100,000?
10. When does the external sort beat an in-memory sort?

## Exercises

1. Measure sequential and random reads over a 64 MB array.
2. Run a Zipf trace through FIFO, LRU, LFU and random caches.
3. Compare hit rates and times, and compute the cost per extra hit point.
4. Build a B-tree of order 256 and count node visits per search.
5. Compare with `bisect` over a sorted array.
6. Sort 1M values in chunks and count the block transfers.
7. Compare the external sort against `sorted()`.
8. Build a kd-tree and answer 200 box queries twice, once by scanning.
9. Add nearest-neighbour queries and verify against brute force.
10. Explain why a database index is a B-tree and not a red-black tree.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Access time can dominate CPU time | GTG p. 705 | "The amount of data can be so large that the overall performance of algorithms and data structures sometimes depends more on the time to access the data than on the speed of the CPU." |
| Temporal locality | GTG p. 707 | "Temporal locality: If a program accesses a certain memory location, then there is increased likelihood that it accesses that same location again in the near future." |
| Spatial locality | GTG p. 707 | "Spatial locality: If a program accesses a certain memory location, then there is increased likelihood that it soon accesses other locations that are near this one." |
| FIFO | GTG p. 709 | "First-in, first-out (FIFO): Evict the page that has been in the cache the longest" |
| LRU | GTG p. 709 | "Least recently used (LRU): Evict the page whose last request occurred furthest in the past." |
| Random replacement | GTG p. 709 | "Random: Choose a page at random to evict from the cache." |
| I/O complexity | GTG p. 711 | "the main goal of maintaining such a collection in external memory is to minimize the number of disk transfers needed to perform a query or update. We refer to this count as the I/O complexity of the algorithm involved." |
| (a,b) tree definition | GTG p. 712 | "An (a,b) tree is a multiway search tree such that each node has between a and b children and stores between a−1 and b−1 entries." |
| B-tree is an (a,b) tree | GTG p. 714 | "A B-tree of order d is an (a,b) tree with a = ⌈d/2⌉ and b = d." |
| Order comes from the block size | GTG p. 714 | "we can choose d so that the d children references and the d−1 keys stored at a node can fit compactly into a single disk block" |
| Why multiway merging | GTG p. 715 | "The main idea behind this variation is to merge many recursively sorted lists at a time, thereby reducing the number of levels of recursion." |
| Choosing d from memory and block size | GTG p. 716 | "we specifically choose d = (M/B)−1 so that we can afford to keep one block from each input sequence in main memory at any given time" |
| What kd-trees do | TADM p. 460 | "Kd-trees and related spatial data structures hierarchically decompose space into a small number of cells, each containing only a few representatives from an input set of points." |
| Depth is logarithmic | TADM p. 460 | "Partitioning stops after lg n levels, with every point in its own leaf cell." |
| Which axis to split | TADM p. 461 | "select the partition dimension that makes the resulting boxes as square or cube-like as possible" |

All fifteen quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L29-hierarchy-caching-btrees.py`.
