# Stacks, queues and deques: one ADT, three implementations

Skiena supplies the definition this lesson works from, and it is the cleanest one in either book:

> "I use the term container to denote an abstract data type that permits storage and retrieval of data items independent of content." (TADM p. 75)

A container is defined by its **retrieval order**, not by its storage: "Containers are distinguished by the particular retrieval order they support." (TADM p. 75) That is why the same three operations — put, get, inspect — produce three different structures, and why Python can implement all three on top of an array and still have them behave differently.

The measurements below are the reason this matters: two implementations of the *same* queue ADT differ by **40×** on a realistic workload, and one of them is the one everybody writes first.

## The stack: last in, first out

> "Stacks are the simplest of all data structures, yet they are also among the most important." (GTG p. 230)

Formally, "a stack is an abstract data type (ADT) such that an instance S supports the following two methods" — `push` and `pop` — with `top`, `is_empty` and `len` as accessors (GTG p. 230). Skiena's one-line version: "Stacks support retrieval by last-in, first-out (LIFO) order." (TADM p. 75)

Python's `list` already satisfies the ADT, because its cheap end is the right one:

```console
$ python3 docs/level-05-data-structures/probes/L09-stacks-queues.py
== a list is already a stack
200,000 pushes:   13.63 ms ( 68.2 ns each)
200,000 pops:      7.90 ms ( 39.5 ns each)
```

Sub-100-nanosecond push and pop, with `pop` faster because it does not have to consider a resize. This is L06's amortised append paying off: the stack ADT costs nothing to implement on an array whose growth is geometric.

The book's flagship stack application is bracket matching, and it is worth running because it is the pattern every later algorithm reuses:

```console
== bracket matching, the book's stack example
   '( )(( )){([( )])}'    balanced: True
   '((( )))'              balanced: True
   ')(()){([()])}'        balanced: False
   '('                    balanced: False
   '( ))(( ){}'           balanced: False
```

The stack works here because balance is a **nesting** property: each closer must match the most recent unmatched opener, which is exactly LIFO. A queue would answer a different question (whether the counts agree) and get `)(())` wrong — it counts three openers and three closers.

## The queue: first in, first out — and the implementation everybody gets wrong

> "a queue is a collection of objects that are inserted and removed according to the first-in, first-out (FIFO) principle" (GTG p. 239)

and the operation set follows: "elements can be inserted at any time, but only the element that has been in the queue the longest can be next removed" (GTG p. 239).

The natural Python attempt is `append` to enqueue and `pop(0)` to dequeue. It is correct, and it is quadratic, because `pop(0)` shifts every remaining element — L07 measured that row.

```console
== and a list is a bad queue
      n    list pop(0)   deque popleft   ratio   expected
   2000        0.33 ms         0.11 ms      3x   for 2x n
   4000        0.87 ms         0.18 ms      5x    2.6x for 2x n
   8000        3.65 ms         0.37 ms     10x    4.2x for 2x n
  16000       16.59 ms         0.80 ms     21x    4.5x for 2x n
```

Read the last column: doubling `n` multiplied the list queue's time by **2.6, 4.2 and 4.5** — trending to the 4× of a quadratic — while `deque` stayed flat. At n = 16,000 the ratio is already **21×**, and it grows without bound.

This is the level's clearest example of a structure that is right by the ADT and wrong by the implementation. The queue ADT says "remove from the front"; the array says "removing from the front costs n". Only a representation that does not shift can satisfy both.

## The deque: O(1) at both ends, and not a drop-in for a list

> "An implementation of a deque class is available in Python's standard collections module." (GTG p. 249)

and the book's Table 6.4 maps its own ADT names onto the module's (`add_first` → `appendleft`, `delete_first` → `popleft`, and so on).

```console
== deque is fast at both ends and slow in the middle
100,000 appendleft:     4.41 ms ( 44.1 ns each)
100,000 popleft:        3.59 ms ( 35.9 ns each)
10,000 middle reads: deque  345.9 ms | list    0.3 ms | deque is 1195x slower
```

Both ends are constant time — 44 and 36 ns — so the queue problem is solved by changing one type. But the third line is the warning: reading a middle index from a `deque` is **1,195× slower** than from a `list`, because a deque is a doubly linked list of blocks and reaching index 500,000 means walking half a million elements. (It walks from the nearer end, which is why the cost is about `n/2` rather than `n`.)

So `deque` is not "a faster list". It is a different structure with a different cost profile: O(1) at the ends, O(n) in the middle. Using one where the other belongs trades a constant for an asymptotic.

## Bounded buffers, for free

```console
== a bounded deque drops from the far end
   append 3 -> [1, 2, 3]
   append 4 -> [2, 3, 4]
   append 5 -> [3, 4, 5]
appendleft with maxlen drops the rightmost:
   appendleft 3 -> [3, 2, 1]
   appendleft 4 -> [4, 3, 2]
   appendleft 5 -> [5, 4, 3]
```

`deque(maxlen=k)` silently discards from the opposite end when full, which is the standard implementation of a sliding window (L10's moving average, L30's benchmark harness) with no code to write. The direction is worth noting: `append` drops the *leftmost*, `appendleft` drops the *rightmost*.

## The workload that decides it

```console
== the same workload, two implementations
deque traversal visits: 200001 nodes
list traversal visits:  200001 nodes
deque:   38.16 ms | list: 1533.08 ms | 40x
```

A breadth-first walk of 200,001 nodes — the shape of every graph traversal in L27 — takes 38 ms with a deque and **1.53 seconds** with a list used as a queue. Same algorithm, same ADT, same node count. The only difference is that one removes from the front in constant time and the other shifts.

That 40× is the answer to "does the choice of container matter?" in this level's terms: not in the textbook's abstract operation table, where both are "a queue", but in the workload, where one is 40× the other.

## Divergences and caveats

| The book | Here |
| --- | --- |
| A circular-array deque implemented in Python (6.3.2) | `collections.deque` is a C implementation over blocks; the interface is the same, the constant factors are not |
| Queue implemented on a circular array (6.2.2) | The circular array is the right idea, and the probe shows why: it is the only array-based queue that avoids shifting |
| Table 6.4's ADT naming | `collections.deque` uses list-like names; the mapping is in the table |
| `deque` indexed access as an ADT operation | Recorded as O(n) here, with the 1,195× measurement |

## Limits of this lesson

- **No implementation of the circular array** beyond what the measurements imply; L10–L11 build linked structures explicitly, and the circular queue is described rather than coded.
- **No thread-safety discussion.** `deque`'s atomic appends and `queue.Queue`'s locking are concurrency topics outside this level.
- **Bracket matching handles three bracket types only**; the book's HTML-tag version (GTG 6.1.4) is described but not implemented.
- **Timings are single-machine**; the scaling ratios (2.6 → 4.5) and the 1,195× are the durable results.
- **`deque`'s block size is not exposed**, so the 44 ns per-append figure is a constant of this implementation, not of the ADT.

## Connections

- **L06–L07** explain why `list.pop()` is O(1) and `list.pop(0)` is O(n); this lesson is the consequence.
- **L04** used the interpreter's frame stack; here the stack becomes explicit.
- **L10** builds linked lists — the representation `deque` uses internally, at the block level.
- **L14** implements tree traversals with a stack and a queue, and will use both structures deliberately.
- **L27** runs BFS over graphs, where this lesson's 40× is the difference between interactive and unusable.

## Questions this lesson should let you answer

1. What defines a container, according to Skiena, and why is that definition about order rather than storage?
2. Which `list` operations implement the stack ADT, and at what cost?
3. Why is bracket matching a stack problem rather than a counting problem?
4. Why is a list a correct but quadratic queue?
5. What is the asymptotic difference between `list.pop(0)` and `deque.popleft()`?
6. Why is `deque` index access O(n), and what does that rule out?
7. What does `deque(maxlen=k)` do when full, and in which direction?
8. How big is the gap on a 200,001-node breadth-first walk?

## Exercises

1. Implement a stack on a list and measure push/pop at 200,000 operations.
2. Use a list as a queue for n = 2,000…16,000 and show the doubling ratios approaching 4.
3. Replace the list with a `deque` and show the times stay flat.
4. Measure `deque[k]` for k near the front, the middle and the end, and explain the pattern.
5. Use `deque(maxlen=5)` to keep the last five items of a stream.
6. Write bracket matching with a stack and test it on five strings including unbalanced ones.
7. Write the same checker with a counter and show which inputs it gets wrong.
8. Implement a breadth-first walk with a list and with a deque, and report both times.
9. Implement a circular-array queue of fixed capacity and compare with `deque`.
10. State one workload where a list is the better queue and one where a deque is worse than a list.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Container defined | TADM p. 75 | "I use the term container to denote an abstract data type that permits storage and retrieval of data items independent of content." |
| Order distinguishes containers | TADM p. 75 | "Containers are distinguished by the particular retrieval order they support." |
| Stacks are LIFO | TADM p. 75 | "Stacks support retrieval by last-in, first-out (LIFO) order." |
| Stacks are fundamental | GTG p. 230 | "Stacks are the simplest of all data structures, yet they are also among the most important." |
| The stack ADT | GTG p. 230 | "a stack is an abstract data type (ADT) such that an instance S supports the following two methods" |
| Queues are FIFO | GTG p. 239 | "a queue is a collection of objects that are inserted and removed according to the first-in, first-out (FIFO) principle" |
| What a queue permits | GTG p. 239 | "elements can be inserted at any time, but only the element that has been in the queue the longest can be next removed" |
| The deque module | GTG p. 249 | "An implementation of a deque class is available in Python's standard collections module." |

All eight quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L09-stacks-queues.py`; the scaling ratios and the 40× are stable, the nanosecond figures are not.
