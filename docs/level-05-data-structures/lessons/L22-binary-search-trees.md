# Binary search trees: everything is O(h), and h is the whole question

The search tree is the first structure in this level whose cost is stated in terms of a quantity the structure does not control. GTG says it plainly at the end of the section:

> "A binary search tree T is therefore an efficient implementation of a map with n entries only if its height is small." (GTG p. 474)

Every operation is O(h), and h depends on the *order in which the keys arrived*. That single sentence is the lesson, and everything below is the measurement of it.

## The structure

> "Binary trees are an excellent data structure for storing items of a map" (GTG p. 460)

because the ordering rule does all the work: at each node, everything smaller is left and everything larger is right. Search follows it:

> "the overall search runs in O(h) time, where h is the height of the binary search tree T" (GTG p. 464)

— one node per level, exactly as L13's height analysis and L14's traversal costs predicted. TADM's list of operations is the same three: "The basic operations supported by binary trees are searching, traversal, insertion, and deletion." (TADM p. 82)

Deletion is the only one with cases: "Deleting an item from a binary search tree T is a bit more complex than inserting a new item because the location of the deletion might be anywhere in the tree." (GTG p. 466) The probe implements all three — leaf, one child, two children with successor replacement — and checks the ordering invariant after each:

```console
$ python3 docs/level-05-data-structures/probes/L22-bst.py
== the three deletion cases, and the invariant that must survive them
   before: [20, 30, 40, 50, 60, 70, 80]
   after deleting leaf 20:       [30, 40, 50, 60, 70, 80]
   after deleting one-child 30:  [40, 50, 60, 70, 80]
   after deleting two-child 50:  [40, 60, 70, 80]
```

After deleting 50 — a node with two children — the inorder walk still returns a sorted sequence, with 60 promoted into its place. That is the whole test.

## Random insertion: what h turns out to be

```console
== height after random insertion: the number that decides every cost
       n  mean height (5 trees)   log2 n  height/log2 n   cmp/search  1.39 log2 n
   1,000                   20.4     10.0           2.05         12.9         13.9
  10,000                   32.2     13.3           2.42         18.6         18.5
 100,000                   39.2     16.6           2.36         22.9         23.1
```

The **comparison** column is the striking one: 12.9, 18.6, 22.9 against the classical average-case prediction of 1.39 log₂ n = 13.9, 18.5, 23.1. At n = 10⁴ and 10⁵ it matches to within 2%. Randomly built search trees do behave as the theory says.

The **height** column is more subtle than the textbook constant suggests. The measured mean height is 2.05–2.42 × log₂ n, and the ratio is still climbing at n = 10⁵; the asymptotic constant for a random BST is larger again (≈ 2.99 log₂ n). Random insertion gives a tree roughly 2–3× the balanced minimum, not a constant multiple of it — which is why the comparison count, not the height, is the number to trust.

## Sorted insertion: the degenerate case

```console
== the same keys inserted in sorted order
       n   height   cmp/search   build ms   search us
   1,000      999        494.5       31.1        25.1
   4,000     3999       1995.8      445.1       100.1
  16,000    15999       8326.9     8271.7       473.1
```

Height is **exactly n − 1** at every size. Comparisons per search are 494.5, 1,995.8, 8,326.9 — that is n/2, growing linearly. Build time goes 31.1 → 445.1 → 8,271.7 ms: **14× per 4× n**, quadratic. Search time goes 25.1 → 100.1 → 473.1 µs, also quadratic per operation.

This is precisely what both books warn about. TADM: inserting in order "will produce a skinny, linear-height tree where only right pointers are used" (TADM p. 86), and "Thus, binary trees can have heights ranging from lg n to n." (TADM p. 86) GTG: "In the worst case, however, T has height n, in which case it would look and feel like an ordered list implementation of a map." (GTG p. 474) and "Such a worst-case configuration arises, for example, if we insert items with keys in increasing or decreasing order." (GTG p. 474)

The last summary line of the probe is the comparison in one place:

```console
== insertion order decides the shape, so measure both ends
       random insertion: height     32, build    38.2 ms
    ascending insertion: height  19999, build 13753.9 ms
```

Same 20,000 keys, same algorithm, same structure: **38 ms versus 13,754 ms**, a factor of **360**, decided entirely by the input order. This is the level's starkest example of a data structure whose performance is a property of its *history* rather than its type.

## And the recursion ceiling lands on it

A recursive search descends one frame per level, so a degenerate tree crashes the recursion before it finishes:

```console
== a degenerate tree turns search into a list scan, and a recursive search into a crash
   recursive search of a 2,000-deep chain at the default limit: RecursionError
   iterative search of the same tree: found
```

GTG's own `TreeSearch` is recursive, and its cost is O(h) *frames*. At CPython's default limit (L04 measured 995 frames, L13 and L15 met the same wall), any tree deeper than about 995 nodes breaks it. An iterative search has no such limit, which is why production search-tree code is written with a loop even when the chapter's pseudocode recurses.

## The invariant, tested rather than asserted

One deletion case executed by hand proves nothing about a structure whose failure mode is a silently corrupted tree. The probe runs 5,000 random insertions and deletions and checks the inorder sequences and the size counter against a reference set every 100 operations:

```console
== randomised property test: 5,000 operations, invariant checked every 100
   final size 612, reference 612, inorder sorted: True
   invariant violations at checkpoints: 0
```

Zero violations. This is the cheapest insurance in the level: a BST bug shows up as an unsorted inorder walk, and the check is one line. L15's parse-print-reparse test is the same idea for expression trees.

## What the ordering buys

Against a hash map, on a 100,000-node tree:

```console
== ordered operations a hash map cannot do, timed on a 100,000-node tree
   495 keys in [500,000, 505,000): tree    147.9 us | dict scan  16677.6 us | 113x
```

A range query restricted to the subtree it needs costs **147.9 µs**; scanning all 100,000 keys costs **16.7 ms** — **113×**. L21 measured the same query as 228× on a skip list; the tree is in the same regime, and both are O(log n + s) against O(n).

And plain search, five ways on the same data:

```console
== search on the same data, five ways
   bst   2514 ns | dict   80 ns | bisect   766 ns | tree height 37
```

`dict` is **31× faster** than the tree. That is not a failure of the tree — it is the price of maintaining order: every insertion walks a path and updates pointers, while a hash table computes an index. The tree exists to answer the questions a hash table cannot, and on exact search alone it loses by an order of magnitude. L21's `bisect` result (766 ns) sits between them, which is the sorted array's familiar profile: fast reads, terrible updates.

## Divergences and caveats

| The book | Here |
| --- | --- |
| Recursive `TreeSearch` | Implemented iteratively, with the recursive version shown breaking at depth 2,000 |
| Random-tree height given as a constant multiple | Measured at 2.05–2.42 log₂ n with the ratio still climbing; the comparison count matches 1.39 log₂ n |
| Deletion described in three cases | All three implemented and verified by inorder walk |
| `TreeMap` built on `LinkedBinaryTree` positions | Plain nodes with `left`/`right`, so the measurement is of the structure, not the position layer |
| Table 11.1 lists every operation as O(h) | Confirmed for search, insert, delete and range query |

## Limits of this lesson

- **No balancing** — that is L23's subject, and every number here would improve.
- **Deletion is implemented iteratively only**; GTG's position-based `delete(p)` is described but not built.
- **No comparison against L17's or L21's structures on mixed workloads**, only on exact search and range query.
- **The height statistics come from five trees per size**, enough to show the ratio but not to fit the asymptotic constant.
- **Duplicate keys are overwritten**, not counted; multimap semantics are out of scope.

## Connections

- **L13** defined height and showed how a tree's shape decides its cost; this is the same measurement with a purpose.
- **L14** established that inorder of a BST is sorted, which is the invariant the property test checks.
- **L18–L21** are the hash and skip-list alternatives this lesson competes with.
- **L23** adds the rotation that keeps h = O(log n) regardless of insertion order.
- **L24** adds the multi-way variant; **L25** the tree that survives unbalanced access patterns.
- **L27** uses search trees for the graph structures in BFS.

## Questions this lesson should let you answer

1. Why is every BST operation O(h) rather than O(n) or O(log n)?
2. What are the three deletion cases, and what does the two-child case do?
3. How tall is a randomly built BST of n nodes, in units of log₂ n?
4. How many comparisons does a random BST search take, and why is that the better number?
5. What insertion order gives height n − 1, and what does that cost?
6. Why does a recursive search fail on a degenerate tree, and what is the fix?
7. How would you test a BST implementation for corruption?
8. What does a BST do that a hash map cannot, and at what price?
9. Why is `bisect` faster than a BST for search but worse for updates?
10. What has to change for the height to be guaranteed logarithmic?

## Exercises

1. Insert 1,000 random keys and report the height.
2. Repeat for 10,000 and 100,000 and compute height/log₂ n.
3. Insert ascending keys and show height = n − 1.
4. Count comparisons per search in both cases.
5. Implement the three deletion cases and check the inorder walk after each.
6. Run 5,000 random operations with an invariant check every 100.
7. Break the recursion with a deep tree and repair it with a loop.
8. Measure a range query against a dict scan.
9. Compare search cost with `dict`, `bisect` and L21's skip list.
10. Argue which structure a read-mostly sorted index should use, from these numbers.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Trees suit maps | GTG p. 460 | "Binary trees are an excellent data structure for storing items of a map" |
| Search is O(h) | GTG p. 464 | "the overall search runs in O(h) time, where h is the height of the binary search tree T" |
| Deletion is the hard case | GTG p. 466 | "Deleting an item from a binary search tree T is a bit more complex than inserting a new item because the location of the deletion might be anywhere in the tree." |
| Height decides everything | GTG p. 474 | "A binary search tree T is therefore an efficient implementation of a map with n entries only if its height is small." |
| Worst case is a list | GTG p. 474 | "In the worst case, however, T has height n, in which case it would look and feel like an ordered list implementation of a map." |
| Sorted input does it | GTG p. 474 | "Such a worst-case configuration arises, for example, if we insert items with keys in increasing or decreasing order." |
| The four tree operations | TADM p. 82 | "The basic operations supported by binary trees are searching, traversal, insertion, and deletion." |
| The skinny tree | TADM p. 86 | "will produce a skinny, linear-height tree where only right pointers are used" |
| Heights range from lg n to n | TADM p. 86 | "Thus, binary trees can have heights ranging from lg n to n." |

All nine quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L22-bst.py`.
