export const ALGORITHMS_COPY: Record<
  string,
  { objectives: string[]; prerequisites: { label: string; detail: string }[] }
> = {
  "arrays-deques-and-queues": {
    objectives: [
      "Pick list, deque, array or heap by the operations you actually call",
      "Build stacks, FIFO queues and priority queues and know each one's cost",
      "Use heapq for top-N and scheduling instead of re-sorting on every insert",
    ],
    prerequisites: [
      { label: "Module 03", detail: "Collections: lists, tuples, dicts and sets" },
      { label: "Module 10", detail: "Iteration and generators" },
    ],
  },
  "hash-tables-trees-and-recursion": {
    objectives: [
      "Explain how dict and set find a key in O(1) average time, and what breaks that",
      "Search a sorted sequence with bisect and choose it over a hand-written tree",
      "Write recursion with a reachable base case, and convert it to an explicit stack",
    ],
    prerequisites: [{ label: "Lesson 13.1", detail: "Arrays, deques and queues" }],
  },
  "sorting-and-complexity": {
    objectives: [
      "Sort with key functions, keep stability, and know what sorted() guarantees",
      "Pair 'sort once' with bisect, and use a heap for top-N",
      "Read a complexity table and measure the difference with timeit",
    ],
    prerequisites: [{ label: "Lesson 13.2", detail: "Hash tables, trees and recursion" }],
  },
};
