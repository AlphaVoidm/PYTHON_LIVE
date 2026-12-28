export const CONTROL_FLOW_COPY: Record<
  string,
  { objectives: string[]; prerequisites: { label: string; detail: string }[] }
> = {
  "conditionals-and-match": {
    objectives: [
      "Order if/elif/else branches cleanly and flatten nesting with guard clauses",
      "Use chained comparisons and ternary expressions idiomatically",
      "Match tuple/list shapes using Python 3.10+ structural pattern matching (match/case)",
    ],
    prerequisites: [
      { label: "Module 02 & 03", detail: "Booleans, truthiness, and collections" },
    ],
  },
  "loops-and-iteration": {
    objectives: [
      "Choose between for and while loops deliberately",
      "Use range(), enumerate(), and zip(strict=True) instead of manual index counters",
      "Trace break, continue, and the for...else search-loop pattern",
    ],
    prerequisites: [
      { label: "Lesson 4.1", detail: "Conditionals and match" },
    ],
  },
  "comprehensions-and-loop-hazards": {
    objectives: [
      "Write clear list, dict, and set comprehensions and know when to fall back to for loops",
      "Use lazy generator expressions with sum(), any(), and all()",
      "Avoid off-by-one, mutation-while-iterating, and side-effect comprehension bugs",
    ],
    prerequisites: [
      { label: "Lesson 4.2", detail: "Loops and iteration" },
    ],
  },
};
