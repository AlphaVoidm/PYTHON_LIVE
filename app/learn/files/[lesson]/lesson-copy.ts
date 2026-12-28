export const FILES_COPY: Record<
  string,
  { objectives: string[]; prerequisites: { label: string; detail: string }[] }
> = {
  "files-encodings-and-with": {
    objectives: [
      "Open files safely using with context managers and explicit UTF-8 encoding",
      "Stream large files line by line instead of reading all into memory",
      "Choose file modes (r/w/a/x/rb/wb) deliberately",
    ],
    prerequisites: [
      { label: "Module 06", detail: "Exceptions and debugging" },
    ],
  },
  "paths-with-pathlib": {
    objectives: [
      "Construct and inspect cross-platform paths with pathlib.Path",
      "Swap extensions safely using .with_suffix()",
      "Recognize Pyodide's in-memory filesystem caveat",
    ],
    prerequisites: [
      { label: "Lesson 7.1", detail: "Files, encodings, and with" },
    ],
  },
  "csv-json-and-serialization": {
    objectives: [
      "Serialize and deserialize structured data with json.dumps/loads",
      "Parse quoted CSV rows safely with csv.DictReader",
      "Convert CSV string fields to proper numeric types explicitly",
    ],
    prerequisites: [
      { label: "Lesson 7.2", detail: "Paths with pathlib" },
    ],
  },
};
