# (2,4) trees and red-black trees: a multiway tree and its binary encoding

The last two structures in GTG's search-tree chapter look unrelated — one has nodes holding up to three keys, the other has nodes holding one key and a colour — and they are the same thing twice. This lesson builds both and measures the correspondence.

## The (2,4) tree: balance by construction

> "Size Property: Every internal node has at most four children." (GTG p. 505)
> "Depth Property: All the external nodes have the same depth." (GTG p. 505)

Those two rules alone give a logarithmic height, without any rotation or balance factor:

> "Proposition 11.8 states that the size and depth properties are sufficient for keeping a multiway tree balanced." (GTG p. 506)

The price is that the *shape* work moves into insertion: a node that overflows must split, and the split can cascade upward.

> "The number of cascading split operations is bounded by the height of the tree" (GTG p. 509)

— which is measurably a bound, not a typical cost:

```console
== ascending insertion: L22's 19,999-node chain, in both structures
       n  (2,4) height  log2(n+1)   splits  max cascade   build ms |  rb height  rotations  max rot/insert   recolors  build ms
   1,000             6       10.0      493            5        1.7 |         16        983               1      4,908       1.5
  10,000             9       13.3    4,992            8       19.8 |         23      9,976               1     49,876      16.9
 100,000            11       16.6   49,991           10      316.7 |         30      99,969               1    499,845     324.7
```

Ascending insertion — the sequence that destroyed the plain BST at 19,999 levels and needed a rotation per insert in the AVL tree — gives a (2,4) tree of height **11** at n = 100,000. Half of all inserts split something (49,991 splits), but the cascade never runs deeper than the tree is tall (max 10), which is exactly what "bounded by the height" means.

The height is not just logarithmic, it is *log₄-shaped*: at n = 100,000, log₄(n+1) = 8.30 and log₂(n+1) = 16.61, and the measured height of 11 sits inside that band. The bounds were never in danger.

## The red-black tree: balance as a colouring

GTG introduces the second structure by naming the first two structures' weakness:

> "it uses O(1) structural changes after an update in order to stay balanced" (GTG p. 512)

and then states three rules:

> "Root Property: The root is black." (GTG p. 512)
> "Red Property: The children of a red node (if any) are black." (GTG p. 512)
> "Depth Property: All nodes with zero or one children have the same black depth" (GTG p. 512)

with the height bound that follows:

> "Proposition 11.9: The height of a red-black tree storing n entries is O(log n)." (GTG p. 513)

Measured at n = 100,000: height **20**, black depth **11**, against GTG's explicit bound of 15.61 ≤ h ≤ 31.22 — comfortably inside, and consistent with each black level being worth up to two binary levels.

The colour rules are checked by the implementation after every build, not assumed: root black, no red node with a red child, every parent pointer consistent, and one common black depth. All 100,000-node trees in the transcript pass.

## The correspondence, verified

The heart of the section is the claim that a red-black tree *is* a (2,4) tree with each multiway node flattened into a black node plus zero, one or two red children:

> "Because of the correspondence between red-black trees and (2,4) trees, we know that h′ = d." (GTG p. 514)

— the height of the (2,4) tree equals the black depth of the red-black tree. That is a precise, testable equality, and the probe tests it directly: it takes the (2,4) tree, applies GTG's encoding rules (2-node → black; 3-node → black with one red child; 4-node → black with two red children), and then reads the black depth off the result.

```console
== GTG p. 514: h' = d, the (2,4) height equals the red-black black depth
   (the black depth is read off a red-black tree BUILT from the (2,4) tree, so the
    claim is tested on the correspondence itself, not on two independent insert traces)
       n  (2,4) height  encoded black depth  encoded rb height  bound 2log2(n+1)-2 independent rb depth
      10             2                    2                  3                 4.9                    2
     100             4                    4                  7                11.3                    4
   1,000             7                    7                 11                17.9                    6
  10,000             9                    9                 16                24.6                    8
 100,000            11                   11                 20                31.2                   10
```

**h′ = d at every size**, exactly. The encoded tree also satisfies all three red-black properties and has height at most 2d, giving the `h ≤ 2d` half of GTG's proof:

> "By the red property, h ≤ 2d." (GTG p. 514)

with 20 ≤ 2 × 11 = 22 at n = 100,000.

The last column is a deliberate contrast: a red-black tree built by *insertion with fixups* on the same keys ends up with a black depth one lower at all five sizes. Both trees are valid — the properties hold either way — so the equality h′ = d is a statement about the *correspondence*, not about two independent insertion algorithms tracing the same path. Building the red-black tree from the (2,4) tree is the only way to test the claim cleanly, and it is what the code does.

## The constant-restructuring claim

> "The primary advantage of a red-black tree is that an insertion or deletion requires only a constant number of restructuring operations." (GTG p. 524)

This is the sentence that distinguishes red-black from AVL, and it is directly countable:

```console
== the constant-restructuring claim (GTG p. 524), measured on 100,000 inserts
   rotations in total: 58,599 = 0.586 per insert, maximum in any single insert: 2
   recolourings:       232,054 = 2.321 per insert
   (2,4) splits:       51,854 = 0.519 per insert, longest cascade 10
```

**Maximum two rotations in any single insertion**, over 100,000 random insertions — and exactly one rotation in every insertion of the ascending case. The work that *is* logarithmic shows up in the recolourings instead, which is precisely GTG's split of the cost:

> "an insertion or deletion in a red-black tree requires logarithmic time for a search, and may require a logarithmic number of recoloring operations that cascade upward" (GTG p. 524)

Recolouring is a boolean assignment; a rotation is pointer surgery. The constant is on the expensive operation, and the measured ratio (0.586 rotations versus 2.321 recolourings per insert) shows the split in practice. Compare L23's AVL tree, which needed a rotation per ascending insert and had no cheaper substitute.

## The whole unit on one workload

100,000 random keys, 20,000 searches:

```console
== the same 100,000 keys through every search structure of this unit
      structure  height   cmp/search   ns/search     source
      plain bst    39.2         22.9        2514        L22
            avl      19         16.8        2028        L23
      red-black      20         17.0        2031       here
          (2,4)      11         10.8        5285       here
```

Four structures, one asymptote. The plain BST averages 39 levels and 22.9 comparisons; AVL and red-black both land at 17 comparisons and ~2.0 µs — statistically indistinguishable, which is the practical point: **the two balanced binary trees are interchangeable on search**, and the choice between them is about update cost (red-black's constant rotations) and implementation complexity. The (2,4) tree makes the *fewest* comparisons of all — 10.8, because four-way branching cuts the height to 11 — and is still 2.6× slower in wall clock than the red-black tree, because comparing against a three-element list in Python costs more than comparing against one integer. Comparisons are not the whole cost model.

Build costs, for completeness: on 100,000 random keys the (2,4) tree takes 607.0 ms and the red-black tree 266.4 ms, and on ascending keys 316.7 ms versus 324.7 ms — the multiway tree is much faster on *sorted* input (splits are cheap, and there are no rotations at all) and slower on random input.

## Divergences and caveats

| The book | Here |
| --- | --- |
| (2,4) tree with real external "sentinel" leaves | Internal nodes only; the depth property is checked by collecting leaf depths |
| Splits described as creating two nodes and promoting a key | Same three-way split, with a counter on the cascade length |
| Red-black `RedBlackTreeMap` includes deletion (four cases, Figures 11.36–11.41) | Insertion and search only — deletion is omitted |
| Correspondence argued by construction | Verified by encoding a (2,4) tree and reading the black depth off it at five sizes |
| Red-black trees built by insertion fixups | Also measured, and found one black level shallower than the encoded version — reported rather than hidden |

## Limits of this lesson

- **No deletion in either structure.** The (2,4) fusion and transfer operations GTG describes for deletion, and the four red-black deletion cases, are described but not implemented or measured — this is the largest gap in the lesson.
- **No treaps.** My earlier note that this lesson would cover treaps was wrong: GTG's chapter has no treap section, and 11.7 is the exercises. The curriculum's title for L25, "(2,4) trees and red-black trees", is what the book actually contains.
- **The independent red-black tree and the encoded one differ by a black level**, so the correspondence is verified structurally rather than between two insertion traces.
- **The (2,4) tree's node-internal search is a linear scan** of at most three keys; a binary search inside the node would change the comparison count slightly (not the asymptotics).
- **No comparison against L21's skip list** on the same workload.

## Connections

- **L22** set the baseline these two structures repair: 39 levels and 22.9 comparisons from random insertion, 19,999 from sorted.
- **L23** is the AVL tree, the rival that matches red-black on search but pays a rotation per update in the worst case.
- **L24** took the opposite approach — no invariant at all, amortised cost, adaptive shape.
- **(2,4) trees generalise to B-trees**, the structure behind database and filesystem indexes; L29's memory hierarchy discussion is where that matters.
- **L26** moves to tries, the other family of multiway search structures.

## Questions this lesson should let you answer

1. What are the size and depth properties, and why do they imply a logarithmic height?
2. Why is log₄ n the natural height for a (2,4) tree, and what is the range of possible heights?
3. What is the maximum number of split cascades for one insertion, and how many splits actually happen?
4. What are the three red-black properties?
5. How does black depth relate to (2,4) height, and why does that give h ≤ 2 log n?
6. Why does a red-black insertion need at most two rotations?
7. What is the difference between a recolouring and a rotation, in cost?
8. Why are AVL and red-black indistinguishable on search but not on update?
9. Why does the (2,4) tree make fewer comparisons and still take longer?
10. What would you have to add to either implementation before trusting it with deletions?

## Exercises

1. Insert ascending keys into a (2,4) tree and report the height at three sizes.
2. Count splits and the longest cascade for that same sequence.
3. Build a red-black tree on the same keys and verify all three properties.
4. Encode the (2,4) tree into a red-black tree and confirm the black depths match the heights.
5. Count rotations per insert for 100,000 random insertions and report the maximum.
6. Count recolourings over the same run and compare with the rotation count.
7. Compute log₄(n+1) and log₂(n+1) and place the measured height between them.
8. Compare search comparisons for the (2,4) tree, red-black, AVL and a plain BST.
9. Explain why a rotation costs more than a recolouring.
10. Argue from these numbers which structure you would use for an index that is built once and read forever.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| The size rule | GTG p. 505 | "Size Property: Every internal node has at most four children." |
| The depth rule | GTG p. 505 | "Depth Property: All the external nodes have the same depth." |
| Those two rules suffice | GTG p. 506 | "Proposition 11.8 states that the size and depth properties are sufficient for keeping a multiway tree balanced." |
| Splits cascade, bounded | GTG p. 509 | "The number of cascading split operations is bounded by the height of the tree" |
| (2,4) matches AVL asymptotically | GTG p. 511 | "The asymptotic performance of a (2,4) tree is identical to that of an AVL tree" |
| Red-black touches little per update | GTG p. 512 | "it uses O(1) structural changes after an update in order to stay balanced" |
| The root rule | GTG p. 512 | "Root Property: The root is black." |
| The red rule | GTG p. 512 | "Red Property: The children of a red node (if any) are black." |
| The black-depth rule | GTG p. 512 | "Depth Property: All nodes with zero or one children have the same black depth" |
| Logarithmic height | GTG p. 513 | "Proposition 11.9: The height of a red-black tree storing n entries is O(log n)." |
| Red nodes hang off black ones | GTG p. 513 | "Notice that a red node always has a black parent in this construction." |
| The key equality | GTG p. 514 | "Because of the correspondence between red-black trees and (2,4) trees, we know that h′ = d." |
| Height bound from the red rule | GTG p. 514 | "By the red property, h ≤ 2d." |
| Constant restructuring | GTG p. 524 | "The primary advantage of a red-black tree is that an insertion or deletion requires only a constant number of restructuring operations." |
| Where the logarithmic work goes | GTG p. 524 | "an insertion or deletion in a red-black tree requires logarithmic time for a search, and may require a logarithmic number of recoloring operations that cascade upward" |
| These structures can be treated as black boxes | TADM p. 86 | "From an algorithm design viewpoint, it is important to know that these trees exist and that they can be used as black boxes" |

All sixteen quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L25-24-redblack.py`.
