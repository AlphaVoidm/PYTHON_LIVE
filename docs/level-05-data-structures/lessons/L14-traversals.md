# Traversal: four orders, one tree, three different constants

> "A traversal of a tree T is a systematic way of accessing, or "visiting," all the positions of T." (GTG p. 328)

The word *systematic* is doing a lot of work. A tree has no inherent order among siblings, so any traversal is a choice, and the choice is what makes a tree useful: the same structure answers "who is above whom", "what is inside what", and "what is the sorted order" depending on which direction you walk it. This lesson runs all four orders on the same trees and measures what each costs.

## The four orders

**Preorder** visits a node before its descendants: "In a preorder traversal of a tree T, the root of T is visited first and then the subtrees rooted at its children are traversed recursively." (GTG p. 328)

**Postorder** is the mirror: "it recursively traverses the subtrees rooted at the children of the root first, and then visits the root" (GTG p. 329). That is the order for computing something *up* the tree — a directory's total size, an expression's value (L15).

**Breadth-first** ignores depth-first nesting entirely: "we visit all the positions at depth d before we visit the positions at depth d + 1" (GTG p. 330).

**Inorder** exists only for binary trees: "During an inorder traversal, we visit a position between the recursive traversals of its left and right subtrees." (GTG p. 331) and consequently "the inorder traversal visits p after all the positions in the left subtree of p and before all the positions in the right subtree of p" (GTG p. 331).

On one nine-node tree, all four:

```console
$ python3 docs/level-05-data-structures/probes/L14-traversals.py
== the same nine-node tree, four orders
   preorder : [0, 1, 3, 7, 8, 4, 2, 5, 6]
   postorder: [7, 8, 3, 4, 1, 5, 6, 2, 0]
   breadth  : [0, 1, 2, 3, 4, 5, 6, 7, 8]
   inorder  : [7, 3, 8, 1, 4, 0, 5, 2, 6]
   preorder of the same binary tree: [0, 1, 3, 7, 8, 4, 2, 5, 6]
```

Four different sequences from one shape. Note that breadth-first is the level order — `[0,1,2,3,...]` — because the tree was built level by level; on an unbalanced tree the two would diverge sharply.

## The claim that survives every test: exactly once

Whatever the order, a traversal must visit each position exactly once, and the probe checks it rather than trusting it:

```console
== each order visits every position exactly once
   n=  1023: {'preorder': 1023, 'postorder': 1023, 'preorder_iter': 1023, 'breadth': 1023}
   n= 65535: {'preorder': 65535, 'postorder': 65535, 'preorder_iter': 65535, 'breadth': 65535}
```

This is the invariant that makes all four O(n), and the invariant that a buggy traversal breaks first — a duplicate visit or a missed subtree shows up as a count that disagrees.

## Inorder is the sorted order, for free

The reason inorder matters is a theorem, not a convention: "The above properties assure that an inorder traversal of a binary search tree T visits the elements in nondecreasing order." (GTG p. 332)

```console
== inorder of a binary search tree is sorted
   visited 1000 of 1000 keys; sorted: True
   first five: [2109, 3006, 5607, 6764, 7292]
```

A thousand random keys, inserted into a plain BST, come out sorted from an inorder walk — `sorted: True`. That single line is the foundation of L22–L25: a search tree's *only* structural promise is that its traversal order matches its sort order, and every operation is a way of exploiting that.

## Recursive generators versus explicit stacks

GTG implements traversals as generators: "We rely on Python's generator syntax as the mechanism for producing iterations." (GTG p. 333) That is the readable version. It is not the fast one:

```console
== recursive generators versus explicit stacks
   n=  10000: recursive    5.11 ms | stack    1.97 ms | breadth-first    1.20 ms
   n= 100000: recursive   62.63 ms | stack   23.16 ms | breadth-first    12.09 ms
```

At 100,000 nodes the recursive generator takes **62.63 ms**, the explicit stack **23.16 ms**, and breadth-first with a deque **12.09 ms** — a spread of more than **5×** for four implementations that all do O(n) work and all visit the same nodes. The recursive version pays for a generator frame per node and a `yield from` per child; the explicit stack pays a list append/pop per node.

L13's lesson applies again: the constant factor is a design decision, not a detail. A traversal that runs in 62 ms inside a compiler pass and a traversal that runs in 12 ms are the same algorithm and different products.

## Depth decides whether recursion survives — not size

```console
== depth, not size, decides whether recursion survives
   chain of   900 nodes: recursive preorder visited 900
                          iterative preorder visited 900
   chain of  1100 nodes: RecursionError (limit 1000)
                          iterative preorder visited 1100
```

A **balanced** tree of 100,000 nodes traverses recursively without complaint, because its depth is 17. A **chain** of 1,100 nodes does not, because the recursion depth equals the tree's depth. Size is irrelevant; shape is everything. This is the third appearance of the ceiling (L04, L13) and the reason Python's own `json`, `ast` and XML parsers all carry recursion limits rather than assuming trees are shallow.

The fix is mechanical — an explicit stack, which the probe runs on the same 1,100-node chain without error.

## Breadth-first needs a queue, and the queue choice shows

L09's result reappears inside a traversal:

```console
== breadth-first needs a queue, and the queue choice shows
   200,000 nodes: deque    23.8 ms | list.pop(0)   1393.4 ms | 59x
```

**59×** on a 200,000-node tree. A breadth-first traversal is exactly the workload where a list-as-queue is quadratic and a deque is linear, and this is what that costs in a real traversal rather than a microbenchmark: 1.4 seconds instead of 24 milliseconds.

## The Euler tour, and why it is 2n−1

```console
== an Euler tour visits each edge twice and each node 2n-1 times
   n=     9:      17 tour steps, 2n-1 =      17, equal: True
   n=  1023:   2,045 tour steps, 2n-1 =   2,045, equal: True
   n= 65535: 131,069 tour steps, 2n-1 = 131,069, equal: True
```

Every edge is traversed once downward and once upward, so the tour has 2(n−1) edge traversals and n+... — the count works out to exactly **2n−1** at every size, verified on three trees. The Euler tour is the representation behind L15's expression trees and L17's tree traversals with cursors, and it is the cheapest way to turn a tree into a linear sequence (which is what makes trees serialisable).

## Divergences and caveats

| The book | Here |
| --- | --- |
| Traversals as recursive generators (Code Fragments 8.12–8.15) | Measured against explicit stacks: 2.7× slower at 100k nodes |
| `height2` and traversals assumed to run on any tree | They run on any tree recursion can reach; depth 1,100 breaks them |
| Breadth-first with `ArrayQueue`/deque | Measured with both; 59× apart on 200k nodes |
| Euler tour described in 8.4.5 | Count verified as 2n−1 rather than tabulated |
| Inorder "visits left to right" | Verified as sorted order on a 1,000-key BST |

## Limits of this lesson

- **No tree-modifying traversals** (cursor-based, positional) — those are L17's subject.
- **Recursion measurements use CPython's default limit**; `sys.setrecursionlimit` would move the ceiling and L04 explains why not to.
- **One tree shape per measurement**, not a sweep; the constants are shape-dependent.
- **Iterative inorder is included but only as a correctness check** — its timing is not claimed separately.
- **No parallelism or laziness analysis** beyond noting that generators are frames.

## Connections

- **L09** gives the deque that makes breadth-first linear.
- **L13** gives the trees and establishes the recursion ceiling this lesson trips over.
- **L15** evaluates expression trees in postorder and reads them in preorder.
- **L17** uses Euler tours for cursor-based traversal.
- **L22–L25** are built on the inorder/sort relationship established here.
- **L27** applies breadth-first to graphs, where a visited set joins the queue.

## Questions this lesson should let you answer

1. What defines a traversal, and why is "systematic" the key word?
2. What distinguishes preorder, postorder and breadth-first?
3. Why is inorder defined only for binary trees?
4. Why does inorder of a BST produce sorted output?
5. How much slower is a recursive generator than an explicit stack?
6. Why does a 100,000-node balanced tree traverse fine while a 1,100-node chain does not?
7. Which traversal order would you use to compute a directory's total size?
8. Why is breadth-first 59× slower with a list queue?
9. Why does an Euler tour have exactly 2n−1 steps?
10. Which of the four traversals would you keep if you had to implement only one?

## Exercises

1. Print the four orders of a specific nine-node tree by hand and check them against the probe.
2. Verify that each traversal visits n positions for three sizes.
3. Build a BST from 1,000 random keys and confirm inorder is sorted.
4. Time recursive, stack-based and breadth-first traversals at two sizes.
5. Break a recursive traversal with a deep chain and repair it with a stack.
6. Run breadth-first with a list queue and reproduce the 59× gap.
7. Count Euler tour steps for three trees and prove the 2n−1 formula.
8. Implement inorder iteratively and compare with the recursive version.
9. Implement a traversal that yields *pairs* of (parent, child) for each edge.
10. Explain why a generator is a frame, and what that costs.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Traversal defined | GTG p. 328 | "A traversal of a tree T is a systematic way of accessing, or "visiting," all the positions of T." |
| Preorder | GTG p. 328 | "In a preorder traversal of a tree T, the root of T is visited first and then the subtrees rooted at its children are traversed recursively." |
| Postorder | GTG p. 329 | "it recursively traverses the subtrees rooted at the children of the root first, and then visits the root" |
| Breadth-first | GTG p. 330 | "we visit all the positions at depth d before we visit the positions at depth d + 1" |
| Inorder | GTG p. 331 | "During an inorder traversal, we visit a position between the recursive traversals of its left and right subtrees." |
| Inorder's consequence | GTG p. 331 | "the inorder traversal visits p after all the positions in the left subtree of p and before all the positions in the right subtree of p" |
| Inorder sorts a BST | GTG p. 332 | "The above properties assure that an inorder traversal of a binary search tree T visits the elements in nondecreasing order." |
| Generators as the mechanism | GTG p. 333 | "We rely on Python's generator syntax as the mechanism for producing iterations." |

All eight quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L14-traversals.py`.
