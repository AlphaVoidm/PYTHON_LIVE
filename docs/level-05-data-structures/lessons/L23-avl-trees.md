# AVL trees: making the height a guarantee

L22 ended with a tree whose height was decided by the order its keys arrived in — 20,000 ascending inserts built a 19,999-deep chain and took 13.7 seconds. GTG frames the problem exactly that way:

> "However, we may only claim O(n) worst-case time, because some sequences of operations may lead to an unbalanced tree with height proportional to n." (GTG p. 475)

This lesson is about the fix. Two facts organise it: the repair operation is a **rotation**, and the rule that decides when to rotate is a **local** one — it looks only at the heights of a node's two children.

> "The primary operation to rebalance a binary search tree is known as a rotation." (GTG p. 475)

## The rule

> "Height-Balance Property: For every position p of T, the heights of the children of p differ by at most 1." (GTG p. 481)

Every node carries its height, so the test is two subtractions. That is the entire AVL invariant, and it is what makes the structure work: a local condition that nonetheless bounds the global height.

> "Proposition 11.2: The height of an AVL tree storing n entries is O(log n)." (GTG p. 482)

with the explicit constant from the proof: "which implies that an AVL tree storing n entries has height at most 2log n + 2" (GTG p. 483).

## Ascending insertion: L22's worst case, repaired

Same keys, same order, one extra rule:

```console
== ascending insertion: L22's worst case, with rotations
       n  height  log2 n  2log2 n+2  rotations  rot/insert   build ms
   1,000       9    10.0       21.9        990        0.99        5.3
   4,000      11    12.0       25.9      3,988        1.00       26.2
  16,000      13    14.0       29.9     15,986        1.00      125.5
 100,000      16    16.6       35.2     99,983        1.00      938.2
```

Height is **9, 11, 13, 16** where the unbalanced tree gave 999, 3,999, 15,999 and (extrapolating) 99,999. Note how close to optimal that is: log₂ n is 10.0, 12.0, 14.0, 16.6, so the AVL tree is within one level of the perfectly balanced height at every size. The 2 log₂ n + 2 bound is never approached — it is a bound for the worst AVL shape, not the shape that ascending inserts produce.

The rotation column is the striking one: **0.99, 1.00, 1.00, 1.00 rotations per insertion**. Ascending insertion is AVL's most demanding input, and it triggers *exactly one* rotation per insert — a constant amount of work on top of a single root-to-leaf descent.

Head to head at the three sizes L22 could finish:

```console
== the same table from L22 (unbalanced) for the two sizes it could finish
   n= 1,000  unbalanced: height    999, build     31.1 ms, cmp/search   494.5  |  AVL: height  9, build    5.3 ms, cmp/search   9.0
   n= 4,000  unbalanced: height   3999, build    445.1 ms, cmp/search  1995.8  |  AVL: height 11, build   24.5 ms, cmp/search  11.0
   n=16,000  unbalanced: height  15999, build   8271.7 ms, cmp/search  8326.9  |  AVL: height 13, build  119.1 ms, cmp/search  13.0
```

At n = 16,000 the search cost drops from **8,326.9 comparisons to 13.0** — a factor of 640 — and the build from **8.3 s to 0.12 s**. And at 20,000, where L22 recorded the full disaster:

```console
== build cost, ascending, AVL against the unbalanced tree at 20,000
   AVL        ascending build:    174.2 ms, height 14
   unbalanced ascending build:  13753.9 ms, height 19999   (L22, same 20,000 keys)
   speed-up: 79x
```

**79× on the build, and the height goes from 19,999 to 14.**

## Random insertion: flatter than the bound

```console
== random insertion: AVL's upper bound is 1.4405 log2(n+2), and reality is flatter
       n  mean height  1.4405 log2(n+2)  mean rotations  rot/insert
   1,000         11.0              14.4             466       0.466
  10,000         15.0              19.1           4,676       0.468
 100,000         19.0              23.9          46,622       0.466
```

Random inputs need **0.466 rotations per insertion** — under half of what ascending input demands — and produce trees of height 11.0, 15.0, 19.0 against the 14.4 / 19.1 / 23.9 upper bound. AVL under random insertion is consistently *flatter* than its own worst case, which is the usual situation: the bound describes the Fibonacci-shaped tree that the worst possible insertion sequence can produce, not the tree you get by accident.

The comparison worth carrying forward: L22's *randomly built* unbalanced tree had height 39.2 at n = 10⁵; the AVL tree on the same sort of input has height 19.0. Balancing halves the height on random input and collapses it on adversarial input.

## Deletion, and a claim worth testing

Deletion is where AVL and the plain BST differ most. GTG makes a precise structural claim:

> "In fact, there can be at most one such unbalanced node." (GTG p. 486)

— at most one node on the path from the removed node's parent to the root can violate the balance property, before any repair. That is a testable statement, and the probe measures it directly: it recomputes the true heights up the retrace path, counts violations *before* applying any rotation, and only then repairs.

```console
== deletion: GTG says at most one node on the repaired path is unbalanced
   2,500 deletions in 26.0 ms, tree now 2500 nodes, invariants hold: True
   unbalanced nodes found on the retrace path: {0: 1914, 1: 586}
   maximum over all deletions: 1  (GTG's bound: 1)
```

2,500 random deletions from a 5,000-node tree: **1,914 of them unbalanced nothing at all**, 586 unbalanced exactly one node, and none unbalanced two. The maximum observed is 1, matching the bound exactly. The tree that survived is verified node by node — stored heights, balance factors, and the ordering invariant all checked — and holds.

Insertion repairs at most one node for a different reason (the first unbalanced node on the way up is fixed by a single trinode restructuring, and no ancestor above it can then be unbalanced); deletion is the case where the fix can *shrink* a subtree and pass the problem upward, and even then GTG's argument says only one node is ever out of balance at a time.

## What it costs

```console
== AVL vs the alternatives, on 100,000 keys
   avl   2028 ns | dict    68 ns | bisect   605 ns | AVL height 19 (log2 n = 16.6)
   average comparisons per search: 16.8
```

16.8 comparisons per search — right at log₂(100,000) = 16.6. The AVL tree delivers the logarithmic bound in practice, not just asymptotically.

And still: `dict` is **30× faster** on exact search, `bisect` is **3.4× faster**. Balancing does not make a tree competitive with a hash table on lookup; it makes the tree's *worst case* logarithmic instead of linear, and it keeps the ordered operations that L22 measured (range queries, min/max, predecessor) at O(log n) instead of degrading with input order. The AVL tree is the structure you choose when you need order **and** a guarantee.

## Divergences and caveats

| The book | Here |
| --- | --- |
| Heights stored as node attributes updated by `_recompute_height` | Same, but heights are also re-verified from scratch after every operation in the test |
| Trinode restructuring generalised over the four a/b/c configurations | Implemented as the two single and two double rotation cases directly |
| Deletion fixed by one `rebalance` walk | Implemented as a height-recompute pass, a violation count, then a repair pass — so the "at most one" claim can be measured |
| Proposition 11.2 gives h ≤ 2 log n + 2 | Measured heights are within one of log₂ n, so the bound is loose by ~2× in practice |
| Red-black trees introduced alongside AVL in the chapter's overview | Not covered here: GTG's red-black section is 11.6 and belongs with L25 |

## Limits of this lesson

- **No red-black trees.** GTG places them in §11.6 (with (2,4)-trees and treaps), which L25 covers. My earlier note that this lesson would compare AVL against red-black was wrong: GTG 11.2–11.3 is AVL only.
- **Deletion uses the two-child successor swap**, like L22; GTG's position-based `delete(p)` on `LinkedBinaryTree` is not built.
- **Rotations are counted, not timed individually** — the build times include the rotations, but no per-rotation cost is isolated.
- **No mixed insert/delete workload**, only a build followed by deletions, so the interaction between the two repair paths is not measured.
- **The AVL tree is not compared against L21's skip list** on the same workload; both are O(log n), and the constants would be the interesting part.

## Connections

- **L22** produced the degenerate tree this lesson repairs; its numbers are the "before" column here.
- **L13** defined height and showed that a tree's cost is a function of its shape.
- **L21** built the probabilistic alternative to balancing: randomised shape instead of enforced shape.
- **L24** splays instead of balancing — no height invariant at all, amortised cost instead.
- **L25** covers (2,4)-trees, red-black trees and treaps, the rest of GTG's four balancing strategies.
- **L27** is where ordered dictionaries start to matter for graph algorithms.

## Questions this lesson should let you answer

1. What is the height-balance property, stated precisely?
2. Why does a local height rule bound the global height?
3. What is the worst-case height of an AVL tree of n nodes, and how loose is that bound in practice?
4. How many rotations does ascending insertion trigger per insert?
5. How many does random insertion trigger?
6. What does a rotation preserve, and what does it change?
7. Why can at most one node be unbalanced after a deletion?
8. Why is deletion's repair harder than insertion's?
9. How do you *verify* an AVL implementation rather than assume it?
10. What does balancing buy over a hash table, and what does it cost?

## Exercises

1. Insert ascending keys into an AVL tree and report the height at four sizes.
2. Count rotations per insertion for that sequence.
3. Repeat with random keys and compare the rotation rate.
4. Check every node's stored height against the recomputed one after a build.
5. Delete half the keys at random and count unbalanced nodes per deletion.
6. Break the balance rule deliberately and show the checker catches it.
7. Compare search comparisons to log₂ n.
8. Compare search time against `dict` and `bisect`.
9. Show a rotation that would violate the ordering invariant if applied to the wrong node.
10. Explain from these numbers why a database index might choose a tree over a hash table.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| The problem is input-dependent height | GTG p. 475 | "However, we may only claim O(n) worst-case time, because some sequences of operations may lead to an unbalanced tree with height proportional to n." |
| Rotation is the repair | GTG p. 475 | "The primary operation to rebalance a binary search tree is known as a rotation." |
| Three balancing strategies sit in this chapter | GTG p. 475 | "Three of the four data structures (AVL trees, splay trees, and red-black trees) are based on augmenting a standard binary search tree with occasional operations to reshape the tree and reduce its height." |
| Rotation keeps the order | GTG p. 476 | "a rotation allows the shape of a tree to be modified while maintaining the search tree property" |
| The invariant | GTG p. 481 | "Height-Balance Property: For every position p of T, the heights of the children of p differ by at most 1." |
| Height is logarithmic | GTG p. 482 | "Proposition 11.2: The height of an AVL tree storing n entries is O(log n)." |
| The explicit bound | GTG p. 483 | "which implies that an AVL tree storing n entries has height at most 2log n + 2" |
| One unbalanced node per deletion | GTG p. 486 | "In fact, there can be at most one such unbalanced node." |
| Worst-case log time | GTG p. 487 | "the traditional map operations run in worst-case logarithmic time with an AVL tree" |
| Why balance at all | TADM p. 86 | "What would be better is an insertion/deletion procedure that adjusts the tree a little after each insertion, keeping it close enough to be balanced that the maximum height is logarithmic." |
| The guarantee that results | TADM p. 86 | "Sophisticated balanced binary search tree data structures have been developed that guarantee the height of the tree always to be O(log n). Therefore, all dictionary operations (insert, delete, query) take O(log n) time each." |

All eleven quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L23-avl.py`.
