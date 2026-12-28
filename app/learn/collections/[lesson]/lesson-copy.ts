export const COLLECTIONS_COPY: Record<
  string,
  { objectives: string[]; prerequisites: { label: string; detail: string }[] }
> = {
  "lists-and-copying": {
    objectives: [
      "Distinguish in-place list methods (returning None) from new-list expressions",
      "Explain why shallow copies share inner mutable objects",
      "Use copy.deepcopy() to clone nested mutable structures safely",
    ],
    prerequisites: [
      { label: "Module 01 & 02", detail: "Foundations, values, and types" },
    ],
  },
  "tuples-and-immutability": {
    objectives: [
      "Pack and unpack tuples cleanly, including starred unpacking and 1-tuples",
      "Explain relative immutability for tuples containing mutable objects",
      "Trace the dual-effect tuple[i] += [...] TypeError edge case",
    ],
    prerequisites: [
      { label: "Lesson 3.1", detail: "Lists and copying" },
    ],
  },
  "dicts-sets-and-hashability": {
    objectives: [
      "Perform safe dict lookups with .get() and set algebra with |, &, -",
      "Distinguish empty dict {} from empty set set()",
      "Explain hashability and predict which types can be dict keys or set members",
    ],
    prerequisites: [
      { label: "Lesson 3.2", detail: "Tuples and immutability" },
    ],
  },
};
