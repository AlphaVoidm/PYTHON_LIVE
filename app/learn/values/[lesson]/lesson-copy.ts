export const VALUES_COPY: Record<
  string,
  { objectives: string[]; prerequisites: { label: string; detail: string }[] }
> = {
  "numbers-and-operators": {
    objectives: [
      "Distinguish exact arbitrary-precision ints from 64-bit IEEE 754 binary floats",
      "Predict result types and values of /, //, and % including negative operands",
      "Use math.isclose(), Decimal, and Fraction to avoid binary float drift",
    ],
    prerequisites: [
      { label: "Module 01", detail: "How Python runs and remembers" },
    ],
  },
  "strings-and-conversions": {
    objectives: [
      "Index and slice strings safely, including negative indices and reversed slices",
      "Explain why string methods never mutate in place and require rebinding",
      "Format output with f-strings and convert types explicitly with int(), float(), str()",
    ],
    prerequisites: [
      { label: "Lesson 2.1", detail: "Numbers and operators" },
    ],
  },
  "booleans-and-none": {
    objectives: [
      "Explain the bool/int subclass relationship without treating them as interchangeable",
      "Classify truthy and falsy values accurately, including non-empty strings",
      "Trace short-circuiting and/or expressions and test None with is/is not",
    ],
    prerequisites: [
      { label: "Lesson 2.2", detail: "Strings and conversions" },
    ],
  },
};
