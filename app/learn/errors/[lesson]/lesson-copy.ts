export const ERRORS_COPY: Record<
  string,
  { objectives: string[]; prerequisites: { label: string; detail: string }[] }
> = {
  "exceptions-and-try-except": {
    objectives: [
      "Use try/except/else/finally with specific exception types",
      "Explain why bare except: and empty pass blocks hide real bugs",
      "Compare EAFP and LBYL idioms",
    ],
    prerequisites: [
      { label: "Module 05", detail: "Functions and scope" },
    ],
  },
  "custom-exceptions-and-validation": {
    objectives: [
      "Validate inputs at system boundaries and fail fast",
      "Define custom domain exception classes inheriting from Exception/ValueError",
      "Guard against bool passing isinstance(x, int)",
    ],
    prerequisites: [
      { label: "Lesson 6.1", detail: "Exceptions and try/except" },
    ],
  },
  "traceback-debugging-workflow": {
    objectives: [
      "Read Python tracebacks bottom-up to locate root causes",
      "Apply the five-step reproduce-isolate-locate-fix-prove loop",
      "Distinguish dev assertions from production input validation",
    ],
    prerequisites: [
      { label: "Lesson 6.2", detail: "Custom exceptions and validation" },
    ],
  },
};
