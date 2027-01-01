# Splay trees: no height rule, amortised cost, and move-to-front in a tree

Every tree so far in this unit has been defined by a *shape* invariant: L22 had none, L23 kept every balance factor within 1. The splay tree has no shape invariant at all, and GTG is explicit that this is not an oversight:

> "for a splay tree does not strictly enforce a logarithmic upper bound on the height of the tree. In fact, there are no additional height, balance, or other auxiliary data associated with the nodes of this tree." (GTG p. 490)

There is no height field, no balance factor, no colour. The tree can be as tall as n. What replaces the invariant is a *policy*:

> "The efficiency of splay trees is due to a certain move-to-root operation, called splaying" (GTG p. 490)

— performed on every search, successful or not, and after every insert and delete. The result is a guarantee that is amortised rather than worst-case.

GTG also names the idea's ancestry, which connects directly to L11:

> "this is a tree variant of the move-to-front heuristic that we explored for lists" (GTG p. 490)

L11 measured move-to-front on a linked list (1,204,511 hops against 1,682,134 for the transpose heuristic). This lesson measures the same heuristic on a tree.

## The three cases

> "zig-zig: The node x and its parent y are both left children or both right children." (GTG p. 490)

plus zig-zag (x and y on opposite sides) and zig (no grandparent). The probe counts them:

```console
== insertion: the tree has no height rule at all
   20,000 random insertions:    98.4 ms, zigs 9,871, zig-zigs 85,204, zig-zags 86,711
   structure valid (ordering + parent pointers + root): True (20000 nodes)
```

Roughly **9 rotations per insertion**, with zig-zig and zig-zag almost exactly balanced (85,204 vs 86,711 — as they should be for random keys, since the two cases are mirror images). A plain BST insert does zero rotations; an AVL insert averaged 0.47 (L23). Splaying is the most expensive of the three to *build* and the only one whose cost depends on what happens afterwards.

The validity check is worth noting: it walks the whole tree verifying the ordering invariant, that every `parent` pointer points back at the node it came from, and that the root pointer agrees. A splay tree's rotations are exactly the operations that break parent pointers silently, so the check is not optional.

## The height can be anything

Insert 2,000 ascending keys and the tree is a chain, exactly like L22's degenerate case:

```console
   2,000 ascending insertions: valid True, root is 1999 (the last key inserted, not the middle)
   first access to key 0 in that tree costs 2,000 visits
```

The root is the last key inserted because every insertion splays to the root. The tree of 2,000 nodes has height 1,999, and the first access to the smallest key walks all of it: **2,000 visits**. GTG gives the matching bound:

> "splaying a position p in a binary search tree T takes time O(d), where d is the depth of p in T" (GTG p. 497)

and, for the structure, "the overall running time of a search, insertion, or deletion in a splay tree of height h is O(h)" (GTG p. 497). A single operation can be linear. The claim is about sequences.

## Three access patterns, measured

20,000 keys, 200,000 accesses each, the same keys and the same insertion order — only the access distribution changes. The 100 hottest keys carry **73.5%** of the zipf weight.

```console
     pattern   splay ms    avl ms  splay/avl time  splay visits  avl visits      zig   zig-zig   zig-zag
        zipf      419.1     169.0             2.5           8.4        14.2   97,411   362,490   333,539
     uniform      960.5     206.2             4.7          18.7        13.6   99,926   844,668   874,138
  sequential      318.7     180.0             1.8           5.2        13.6  140,389   292,755    59,610
```

Read the **visits** columns first, because they are the algorithmic signal:

- Under **uniform** access the splay tree is *worse* than AVL (18.7 visits against 13.6) — as it must be, since with no skew there is nothing to exploit and the splay work is pure overhead.
- Under **zipf** access it is *better*: **8.4 visits against AVL's 14.2**, a factor of 1.7. The tree has rearranged itself around the hot keys.
- Under **sequential** access it is better still: **5.2 visits against 13.6**. This is the dynamic-finger effect — once the access path is a scan, the node you want next is almost always a descendant of where you just splayed.

AVL's visit count is essentially constant across all three columns (14.2, 13.6, 13.6) because its shape does not depend on access patterns at all. That contrast — a fixed cost against an adaptive one — is the entire argument for splay trees.

The wall-clock column is the deflating half of the story: the splay tree is **2.5× to 4.7× slower** than the AVL tree on every pattern, including the two where it visits half as many nodes. Each access performs a rotation per level of depth (about 7.4 rotations under zipf, 9.1 under uniform), and in pure Python a rotation is several pointer assignments plus bookkeeping in the interpreter. The visits saved do not pay for the rotations performed. In a language where a pointer write costs a cycle this trade-off flips; in CPython it does not.

## What the splaying actually accomplishes

GTG states the intent, and it is measurable after the fact:

> "Intuitively, a splay operation causes more frequently accessed elements to remain nearer to the root, thereby reducing the typical search times." (GTG p. 490)

After 200,000 zipf accesses, the keys are not evenly distributed in depth:

```console
== GTG's intuition, measured: after a skewed run, hot keys sit near the root
   100 hottest keys:  mean depth   7.54, max 15
   middle 100 keys:   mean depth  16.73
   100 coldest keys:  mean depth  17.64
   coldest / hottest: 2.3x
```

The hottest 100 keys sit at mean depth **7.54**; the coldest at **17.64** — **2.3× deeper**. The middle band matches the cold band, which tells you the effect is concentrated: splaying promotes what is accessed *recently*, and only the genuinely hot set stays promoted. It is not a global rebalancing; it is a bet on locality.

## Amortised, not per-operation

The distribution of a single access cost is the point of the amortised analysis:

```console
   100,000 zipf accesses: mean 8.5, median 7, p99 25, max 39
   visits/access against log2 n = 14.3
```

Median 7, p99 25, max 39 — a heavy tail, but a tail that stays bounded in aggregate. On a 20,000-node tree log₂ n is 14.3, so the *average* sits below the logarithmic prediction while the maximum is 2.7× it. GTG's balance proposition is exactly this trade:

> "the amortized running time of performing a search, insertion, or deletion in a splay tree is O(log n), where n is the size of the splay tree at the time" (GTG p. 501)

and it "matches the worst-case performance of AVL trees" (GTG p. 501) — a strong statement: the *amortised* bound of the unbalanced-looking tree equals the *worst-case* bound of the balanced one.

The sequential case is where the gap between "worst case" and "amortised" is widest. Six consecutive ascending passes over all 20,000 keys:

```console
   visits per access, six consecutive ascending passes over all 20,000 keys:
   pass 1:   3.5  pass 2:   5.4  pass 3:   5.4  pass 4:   5.4  pass 5:   5.4  pass 6:   5.4
   first pass 3.5 -> last pass 5.4 visits per access
```

**5.4 visits per access** on a tree whose depth is around 20 — a third of log₂ n, and a per-access cost that does not grow with n. That is Tarjan's sequential-access theorem showing up in a measurement: scanning a splay tree in order is linear in the number of keys, not n log n. Note that the first pass is *cheaper* than the rest (3.5), which is this particular tree's starting shape rather than a general property; the stable 5.4 across passes 2–6 is the reliable number.

## Divergences and caveats

| The book | Here |
| --- | --- |
| `SplayTreeMap` built on `LinkedBinaryTree` positions with `rebalance_access` hooks | Plain nodes with `parent` pointers; splaying is called directly |
| Splaying described case by case in figures | Implemented as three explicit cases with counters, so the case mix is visible |
| Amortised analysis via rank and cyber-dollars (Proof of Prop. 11.5) | Not reproduced; the distribution of access costs is measured instead |
| The theory promises an amortised win | The wall-clock measurement shows a loss in CPython on every pattern — reported rather than smoothed over |
| Zig-zig and zig-zag are the standard cases | Confirmed balanced in the counts for random keys |

## Limits of this lesson

- **No deletion.** GTG's delete splays the parent of the removed node; the probe stops at search and insert — noted in the omissions.
- **The access-cost metric is node visits**, which excludes rotation work. That is deliberate: wall time already includes it, and the two columns disagree, which is the finding.
- **One zipf exponent** (s = 1.2). A flatter distribution would narrow the win and a steeper one widen it; the crossover is not located.
- **No comparison against L21's skip list or a sorted array with a finger**, only against AVL and dict-style structures.
- **The sequential-access result is one tree's shape**, not an average over starting shapes.

## Connections

- **L11** measured move-to-front on linked lists; GTG names splaying as its tree analogue, and this lesson measures the same heuristic in a different structure.
- **L17** used a similar move-to-front idea in the locator heap via `update`, for the same reason: recent use is a good predictor of future use.
- **L23** is the structure this one trades against: fixed logarithmic cost versus an adaptive one that is cheaper on skew and worse on uniform access.
- **L25** continues GTG's catalogue with (2,4)-trees, red-black trees and treaps — of which treaps are the closest in spirit, achieving balance through randomness rather than restructuring.
- **L30–L31** are where amortised analysis becomes the explicit subject.

## Questions this lesson should let you answer

1. What invariant does a splay tree maintain, if any?
2. What are the three splaying cases, and when does each apply?
3. Why is a splay operation O(d) and not O(log n)?
4. What is the amortised bound, and how does it relate to AVL's worst case?
5. Which access distribution makes splaying pay, and which makes it expensive?
6. Why does a sequential scan of a splay tree cost O(n) rather than O(n log n)?
7. Why does the hottest 100 keys end up 2.3× shallower than the coldest?
8. Why does the splay tree lose on wall clock despite winning on visits?
9. What has to be true about your workload for a splay tree to be the right choice?
10. How would you detect a broken parent pointer after a rotation?

## Exercises

1. Count zigs, zig-zigs and zig-zags for 20,000 random insertions.
2. Build a chain of 2,000 ascending inserts and measure the first access to the smallest key.
3. Run 200,000 uniform accesses and compare visits to an AVL tree.
4. Repeat with a zipf distribution and compare again.
5. Scan six times in order and report visits per access per pass.
6. Measure the depth of the hottest and coldest 100 keys after a skewed run.
7. Report the median, p99 and maximum cost of a single access.
8. Break a rotation deliberately (skip the parent update) and show the checker catches it.
9. Explain why zig-zig is two rotations and zig is one.
10. Decide, from these numbers, whether you would deploy a splay tree in Python.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| No height invariant | GTG p. 490 | "for a splay tree does not strictly enforce a logarithmic upper bound on the height of the tree" |
| No auxiliary data either | GTG p. 490 | "In fact, there are no additional height, balance, or other auxiliary data associated with the nodes of this tree." |
| Splaying is the mechanism | GTG p. 490 | "The efficiency of splay trees is due to a certain move-to-root operation, called splaying" |
| It is move-to-front for trees | GTG p. 490 | "this is a tree variant of the move-to-front heuristic that we explored for lists" |
| Why it helps | GTG p. 490 | "Intuitively, a splay operation causes more frequently accessed elements to remain nearer to the root, thereby reducing the typical search times." |
| The zig-zig case | GTG p. 490 | "zig-zig: The node x and its parent y are both left children or both right children." |
| Splay on failed searches too | GTG p. 494 | "When searching for key k, if k is found at position p, we splay p, else we splay the leaf position at which the search terminates unsuccessfully." |
| Splay cost is the depth | GTG p. 497 | "splaying a position p in a binary search tree T takes time O(d), where d is the depth of p in T" |
| Worst case is the height | GTG p. 497 | "the overall running time of a search, insertion, or deletion in a splay tree of height h is O(h)" |
| The amortised bound | GTG p. 501 | "the amortized running time of performing a search, insertion, or deletion in a splay tree is O(log n), where n is the size of the splay tree at the time" |
| It matches AVL's worst case | GTG p. 501 | "This amortized performance matches the worst-case performance of AVL trees" |

All eleven quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L24-splay.py`.
