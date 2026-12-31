# Trees: hierarchy, and the shape that decides the cost

Everything so far in this level has been linear: an array, a chain of nodes, a queue. A tree breaks that in one specific way, and the definition is almost a sentence:

> "A tree is an abstract data type that stores elements hierarchically." (GTG p. 301)

> "With the exception of the top element, each element in a tree has a parent element and zero or more children elements." (GTG p. 301)

That is all. No order among siblings, no limit on how many children, no balance requirement. Everything interesting about trees — and every cost in this unit — follows from the *shape* that a particular sequence of insertions produces, which is why this lesson is mostly about measuring shapes rather than defining terms.

## Depth and height

> "The depth of p is the number of ancestors of p, excluding p itself." (GTG p. 308)

Height is defined the same recursive way, from the bottom up: "If p is a leaf, then the height of p is 0." and "the height of p is one more than the maximum of the heights of p's children" (GTG p. 309). The two are related by GTG's Proposition 8.4 — the height of a tree is the maximum depth among its leaves — and that proposition is the setup for the book's first performance mistake.

The book gives two implementations. `height1` computes the maximum depth over all leaves, and GTG does not soften the verdict: "Unfortunately, algorithm height1 is not very efficient." (GTG p. 309) The repair is the top-down recursion: "The algorithm is recursive, and it progresses in a top-down fashion." (GTG p. 310) — and "it will eventually be called once for each position of T" (GTG p. 310), which is what makes it O(n).

## Which shape exposes the quadratic

Here is where a measurement changes the lesson. `height1` is O(n²) in the worst case, but *which* trees are worst is counter-intuitive:

```console
$ python3 docs/level-05-data-structures/probes/L13-trees.py
== the book's two height algorithms (GTG Code Fragments 8.4 and 8.5)
     shape      n   height1: max depth of leaves   height2: one pass   ratio
     chain   1000                   0.15 ms (h=  999)         0.100 ms (h=  999)      2x
     chain   2000                   0.26 ms (h= 1999)         0.221 ms (h= 1999)      1x
     chain   4000                   0.48 ms (h= 3999)         0.382 ms (h= 3999)      1x
  balanced   1000                   0.28 ms (h=    9)         0.216 ms (h=    9)      1x
  balanced   2000                   0.50 ms (h=   10)         0.235 ms (h=   10)      2x
  balanced   4000                   0.94 ms (h=   11)         0.434 ms (h=   11)      2x
caterpillar   1000                   2.57 ms (h=  499)         0.117 ms (h=  499)     22x
caterpillar   2000                  10.87 ms (h=  999)         0.318 ms (h=  999)     34x
caterpillar   4000                  45.66 ms (h= 1999)         0.618 ms (h= 1999)     74x
```

A **chain** of 4,000 nodes is not the bad case. A chain has exactly one leaf, so `height1` walks to the root once, from the bottom — one O(n) walk, not n². A **balanced** tree is not the bad case either: its leaves are all at depth ≈ log n, so n/2 leaves × log n is n log n.

The bad case is the **caterpillar**: a spine with a leaf hanging off every spine node. Now there are n/2 leaves and their depths run from 1 to n/2, so the sum of the walks is Θ(n²)/8. The timings show it — **2.57 → 10.87 → 45.66 ms**, a factor of 4.2 and 4.2 for each doubling, while the one-pass version stays linear and the ratio climbs 22× → 34× → 74×.

This is the level's most useful methodological result so far: "worst case" is a claim about an *adversary*, and the adversary here is not the tree shape that looks most degenerate. If you had tested only chains and balanced trees — the two shapes everyone draws — you would have concluded the two algorithms were equivalent.

## The recursion ceiling arrives at the worst possible moment

L04 measured CPython's default recursion limit as a chain depth of 995. Trees are where that bites, because a tree's depth is exactly the recursion depth of any recursive traversal:

```console
== the book's recursive depth() meets L04's ceiling
   chain of   900 nodes: depth_recursive(deepest) = 899
   chain of  1100 nodes: depth_recursive(deepest) raised RecursionError

== the recursive height2 runs out of stack before it runs out of tree
   longest chain height2 survives: 333 nodes (recursion limit 1000)
   plain depth_recursive survived 899 in the same process, and L04 measured 995 for a
   one-frame-per-level recursion, so height2's generator expression costs ~3 frames per level

== height by iteration has no such limit
   chain of 20,000 nodes: iterative height 19999 in 2.2 ms
```

Two separate ceilings, and the second one is the surprise. GTG's `depth` is recursive at one frame per level and dies between 900 and 1,100 — consistent with L04's 995. But `height2` dies at **333**, three times shallower, because its `max(... for c in p.children)` generator costs a frame per element *in addition to* the call frame.

So the algorithm the book recommends for its efficiency is the one that fails first on a degenerate tree. On a balanced tree neither matters (depth ≈ log n); on the unbalanced tree where you most need the linear algorithm, the iterative form is the only one that runs. The probe uses an explicit stack for `height2` in the timing table for exactly this reason, and says so.

## Binary-tree properties, checked rather than assumed

GTG's Proposition 8.8 lists the identities relating n, n_E, n_I and h. Two of them are cheap to verify, and verifying them is the difference between knowing the statement and knowing the structure:

```console
== binary-tree properties, checked rather than assumed
 leaves  internal  external   external == internal + 1
      7         6         7                       True
     63        62        63                       True
    255       254       255                       True
```

Every proper binary tree built by splitting a leaf into two satisfies **n_E = n_I + 1**, exactly, at every size — a consequence of counting edges two ways. And the level bound "In general, level d has at most 2d nodes." (GTG p. 315) is achieved exactly by the complete tree:

```console
== level d holds at most 2^d nodes
   level 0:     1 nodes, 2^0 =     1
   ...
   level 10:  1024 nodes, 2^10 =  1024
   level 11:  2048 nodes, 2^11 =  2048
```

The exponential growth in that table is the reason trees are useful *and* the reason the array representation is dangerous.

## The two implementations of a binary tree

GTG gives both: one node per position with left/right links, or level numbering where the root is 0, a left child is `2f(q)+1` and a right child is `2f(q)+2`. The numbering is exact and arithmetic — no pointers at all — and the book is careful about the catch:

> "Note well that the level numbering is based on potential positions within the tree, not actual positions of a given tree, so they are not necessarily consecutive." (GTG p. 325)

"Potential positions" is where the storage goes:

```console
== array-based level numbering: fine when balanced, absurd when not
   balanced, 1,023 nodes  needs level numbering up to     1,022 ->      1,023 array slots
   chain, 21 nodes        needs level numbering up to 1,048,575 ->  1,048,576 array slots
   allocating that array: 8.39 MB to store 21 elements

== what 21 nodes cost as objects instead
   21 linked nodes: 3.0 KB
```

A complete tree of 1,023 nodes needs exactly 1,023 slots — perfect packing, no pointers, and index arithmetic that is a single multiply-and-add. A chain of **21** nodes needs **1,048,576** slots, because the level numbering of a right-leaning chain runs to 2²⁰. The allocation is **8.39 MB** to store 21 values; the linked structure is **3.0 KB** — a factor of about **2,800**.

This is the cleanest illustration in the level of why "the array is faster" is not a law. The array representation of a tree is faster *when the tree is complete*, which is precisely the condition heapq (L16) and segment trees arrange to guarantee. On an arbitrary tree the same representation can waste four orders of magnitude of memory for a handful of nodes.

## Divergences and caveats

| The book | Here |
| --- | --- |
| `height1` called "O(n²) worst case" without naming the shape | The caterpillar is the shape: chains and balanced trees do not expose it |
| `height2` recommended as the O(n) fix | It survives only 333 levels of depth here; the probe times an explicit-stack version |
| Book's example tree has height 4, 17 nodes | Random proper trees and complete trees used instead, so the properties are checked at scale |
| Array-based representation praised for arithmetic access | Measured against a 21-node chain: 8.39 MB against 3.0 KB |
| `n_E = n_I + 1` stated as a proposition | Verified on three random proper trees |

## Limits of this lesson

- **Only depth and height measured**; traversal order is L14's subject, even though the probe's walks are iterative traversals.
- **Three shapes, one adversary.** Other trees (bushes, random trees) are not measured; the caterpillar is the constructed worst case.
- **No element-level API** (`children`, `parent`, `positions`) beyond what the measurements need.
- **The array representation is measured only for space**, not for access speed, which is its actual advantage.
- **Recursion ceilings are CPython 3.11's**; the ratios, not the absolute depth, are the durable result.

## Connections

- **L04** established the recursion limit; this lesson shows where it actually costs you an algorithm.
- **L10–L12** built linear chains; a chain is the degenerate tree, so every linked-list cost reappears here as a shape.
- **L14** traverses these structures in all four orders and measures the recursive/iterative split again.
- **L15** builds expression trees from the traversal material.
- **L16** uses the array representation where it is correct: a complete heap.

## Questions this lesson should let you answer

1. What makes something a tree, in GTG's definition?
2. How are depth and height defined recursively, and how are they related?
3. Why is `height1` quadratic on a caterpillar but linear on a chain and on a balanced tree?
4. Why does `height2` hit the recursion limit three times sooner than a plain recursion?
5. When is a recursive traversal the wrong tool, and what replaces it?
6. What does n_E = n_I + 1 say about proper binary trees?
7. How many nodes can level d of a binary tree hold?
8. What is level numbering, and what determines its array size?
9. Why is the array representation perfect for a complete tree and ruinous for a chain?
10. Which measurement in this lesson most surprised you, and why?

## Exercises

1. Build a caterpillar with n nodes and show that `height1` takes four times longer when n doubles.
2. Build a chain and a balanced tree of the same size and show `height1` is linear on both.
3. Find the largest chain `height2` survives and explain the number.
4. Rewrite `height2` with an explicit stack and measure it on a 20,000-node chain.
5. Build random proper binary trees and verify n_E = n_I + 1.
6. Show that a complete tree fills every level to 2^d.
7. Compute the array size a chain of depth 20 needs and allocate it.
8. Compare the memory of the linked and arrayed forms of the same 21-node tree.
9. Argue why the array representation is the right one for a heap.
10. Construct a tree shape where `height1` is worse than the caterpillar.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Trees are hierarchical | GTG p. 301 | "A tree is an abstract data type that stores elements hierarchically." |
| Parent and children | GTG p. 301 | "With the exception of the top element, each element in a tree has a parent element and zero or more children elements." |
| Depth defined | GTG p. 308 | "The depth of p is the number of ancestors of p, excluding p itself." |
| Height base case | GTG p. 309 | "If p is a leaf, then the height of p is 0." |
| Height step | GTG p. 309 | "the height of p is one more than the maximum of the heights of p's children" |
| `height1` is inadequate | GTG p. 309 | "Unfortunately, algorithm height1 is not very efficient." |
| The fix is top-down | GTG p. 310 | "The algorithm is recursive, and it progresses in a top-down fashion." |
| One call per position | GTG p. 310 | "it will eventually be called once for each position of T" |
| Level capacity | GTG p. 315 | "In general, level d has at most 2d nodes." |
| Level numbering is sparse | GTG p. 325 | "Note well that the level numbering is based on potential positions within the tree, not actual positions of a given tree, so they are not necessarily consecutive." |

All ten quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L13-trees.py`. TADM is not quoted: its tree material is in Chapter 3.4 (binary search trees) and the deferred catalog entries, which L22 and L30 use.
