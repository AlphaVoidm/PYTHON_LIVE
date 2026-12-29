export const WEB_COPY: Record<
  string,
  { objectives: string[]; prerequisites: { label: string; detail: string }[] }
> = {
  "http-from-first-principles": {
    objectives: [
      "Read a raw HTTP request/response off a socket and parse it",
      "Choose status codes deliberately and handle 4xx/5xx on the client",
      "Frame bodies with Content-Length and keep str/bytes at the boundary",
      "Register routes on http.server and understand what a framework adds",
    ],
    prerequisites: [
      { label: "Module 07", detail: "Files, text and binary I/O" },
      { label: "Module 12", detail: "Concurrency and asyncio basics" },
    ],
  },
  "wsgi-and-sync-frameworks": {
    objectives: [
      "Implement the WSGI contract: environ, start_response, an iterable of bytes",
      "Compose middleware and see why ordering matters",
      "Build a typed router, escape templates, and map Flask/Django onto the same seam",
    ],
    prerequisites: [{ label: "Lesson 15.1", detail: "HTTP from first principles" }],
  },
  "asgi-and-async-frameworks": {
    objectives: [
      "Drive an ASGI app by hand with scope, receive and send",
      "Show one worker overlapping many waits, and spot blocking calls",
      "Read 422 validation as signature inspection, and know the framework layers",
    ],
    prerequisites: [{ label: "Lesson 15.2", detail: "WSGI and the synchronous frameworks" }],
  },
};
