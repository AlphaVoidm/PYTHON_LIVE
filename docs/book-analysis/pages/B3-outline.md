# B3 — Effective Python, 2nd ed.

Pages scanned: **469**  
Pages with extractable text: **453**  
Image-only / near-blank pages: **16**

## Embedded PDF outline (authoritative structure)

| level | title | PDF page |
|---:|---|---:|
| 1 | Half Title | 4 |
| 1 | Title Page | 6 |
| 1 | Copyright Page | 7 |
| 1 | Dedication | 8 |
| 1 | Contents | 10 |
| 1 | Preface | 16 |
| 1 | Acknowledgments | 20 |
| 1 | About the Author | 22 |
| 1 | Chapter 1 Pythonic Thinking | 24 |
| 2 | Item 1: Know Which Version of Python You’re Using | 24 |
| 2 | Item 2: Follow the PEP 8 Style Guide | 25 |
| 2 | Item 3: Know the Differences Between bytes and str | 28 |
| 2 | Item 4: Prefer Interpolated F-Strings Over C-style Format Strings and str.format | 34 |
| 2 | Item 5: Write Helper Functions Instead of Complex Expressions | 44 |
| 2 | Item 6: Prefer Multiple Assignment Unpacking Over Indexing | 47 |
| 2 | Item 7: Prefer enumerate Over range | 51 |
| 2 | Item 8: Use zip to Process Iterators in Parallel | 53 |
| 2 | Item 9: Avoid else Blocks After for and while Loops | 55 |
| 2 | Item 10: Prevent Repetition with Assignment Expressions | 58 |
| 1 | Chapter 2 Lists and Dictionaries | 66 |
| 2 | Item 11: Know How to Slice Sequences | 66 |
| 2 | Item 12: Avoid Striding and Slicing in a Single Expression | 69 |
| 2 | Item 13: Prefer Catch-All Unpacking Over Slicing | 71 |
| 2 | Item 14: Sort by Complex Criteria Using the key Parameter | 75 |
| 2 | Item 15: Be Cautious When Relying on dict Insertion Ordering | 81 |
| 2 | Item 16: Prefer get Over in and KeyError to Handle Missing Dictionary Keys | 88 |
| 2 | Item 17: Prefer defaultdict Over setdefault to Handle Missing Items in Internal State | 93 |
| 2 | Item 18: Know How to Construct Key-Dependent Default Values with __missing__ | 96 |
| 1 | Chapter 3 Functions | 100 |
| 2 | Item 19: Never Unpack More Than Three Variables When Functions Return Multiple Values | 100 |
| 2 | Item 20: Prefer Raising Exceptions to Returning None | 103 |
| 2 | Item 21: Know How Closures Interact with Variable Scope | 106 |
| 2 | Item 22: Reduce Visual Noise with Variable Positional Arguments | 110 |
| 2 | Item 23: Provide Optional Behavior with Keyword Arguments | 113 |
| 2 | Item 24: Use None and Docstrings to Specify Dynamic Default Arguments | 117 |
| 2 | Item 25: Enforce Clarity with Keyword-Only and Positional-Only Arguments | 120 |
| 2 | Item 26: Define Function Decorators with functools.wraps | 125 |
| 1 | Chapter 4 Comprehensions and Generators | 130 |
| 2 | Item 27: Use Comprehensions Instead of map and filter | 130 |
| 2 | Item 28: Avoid More Than Two Control Subexpressions in Comprehensions | 132 |
| 2 | Item 29: Avoid Repeated Work in Comprehensions by Using Assignment Expressions | 134 |
| 2 | Item 30: Consider Generators Instead of Returning Lists | 137 |
| 2 | Item 31: Be Defensive When Iterating Over Arguments | 140 |
| 2 | Item 32: Consider Generator Expressions for Large List Comprehensions | 145 |
| 2 | Item 33: Compose Multiple Generators with yield from | 147 |
| 2 | Item 34: Avoid Injecting Data into Generators with send | 150 |
| 2 | Item 35: Avoid Causing State Transitions in Generators with throw | 156 |
| 2 | Item 36: Consider itertools for Working with Iterators and Generators | 161 |
| 1 | Chapter 5 Classes and Interfaces | 168 |
| 2 | Item 37: Compose Classes Instead of Nesting Many Levels of Built-in Types | 168 |
| 2 | Item 38: Accept Functions Instead of Classes for Simple Interfaces | 175 |
| 2 | Item 39: Use @classmethod Polymorphism to Construct Objects Generically | 178 |
| 2 | Item 40: Initialize Parent Classes with super | 183 |
| 2 | Item 41: Consider Composing Functionality with Mix-in Classes | 188 |
| 2 | Item 42: Prefer Public Attributes Over Private Ones | 193 |
| 2 | Item 43: Inherit from collections.abc for Custom Container Types | 198 |
| 1 | Chapter 6 Metaclasses and Attributes | 204 |
| 2 | Item 44: Use Plain Attributes Instead of Setter and Getter Methods | 204 |
| 2 | Item 45: Consider @property Instead of Refactoring Attributes | 209 |
| 2 | Item 46: Use Descriptors for Reusable @property Methods | 213 |
| 2 | Item 47: Use__getattr__, __getattribute__, and __setattr__ for Lazy Attributes | 218 |
| 2 | Item 48: Validate Subclasses with __init_subclass__ | 224 |
| 2 | Item 49: Register Class Existence with __init_subclass__ | 231 |
| 2 | Item 50: Annotate Class Attributes with __set_name__ | 237 |
| 2 | Item 51: Prefer Class Decorators Over Metaclasses for Composable Class Extensions | 241 |
| 1 | Chapter 7 Concurrency and Parallelism | 248 |
| 2 | Item 52: Use subprocess to Manage Child Processes | 249 |
| 2 | Item 53: Use Threads for Blocking I/O, Avoid for Parallelism | 253 |
| 2 | Item 54: Use Lock to Prevent Data Races in Threads | 258 |
| 2 | Item 55: Use Queue to Coordinate Work Between Threads | 261 |
| 2 | Item 56: Know How to Recognize When Concurrency Is Necessary | 271 |
| 2 | Item 57: Avoid Creating New Thread Instances for On-demand Fan-out | 275 |
| 2 | Item 58: Understand How Using Queue for Concurrency Requires Refactoring | 280 |
| 2 | Item 59: Consider ThreadPoolExecutor When Threads Are Necessary for Concurrency | 287 |
| 2 | Item 60: Achieve Highly Concurrent I/O with Coroutines | 289 |
| 2 | Item 61: Know How to Port Threaded I/O to asyncio | 294 |
| 2 | Item 62: Mix Threads and Coroutines to Ease the Transition to asyncio | 305 |
| 2 | Item 63: Avoid Blocking the asyncio Event Loop to Maximize Responsiveness | 312 |
| 2 | Item 64: Consider concurrent.futures for True Parallelism | 315 |
| 1 | Chapter 8 Robustness and Performance | 322 |
| 2 | Item 65: Take Advantage of Each Block in try/except /else/finally | 322 |
| 2 | Item 66: Consider contextlib and with Statements for Reusable try/finally Behavior | 327 |
| 2 | Item 67: Use datetime Instead of time for Local Clocks | 331 |
| 2 | Item 68: Make pickle Reliable with copyreg | 335 |
| 2 | Item 69: Use decimal When Precision Is Paramount | 342 |
| 2 | Item 70: Profile Before Optimizing | 345 |
| 2 | Item 71: Prefer deque for Producer–Consumer Queues | 349 |
| 2 | Item 72: Consider Searching Sorted Sequences with bisect | 357 |
| 2 | Item 73: Know How to Use heapq for Priority Queues | 359 |
| 2 | Item 74: Consider memoryview and bytearray for Zero-Copy Interactions with bytes | 369 |
| 1 | Chapter 9 Testing and Debugging | 376 |
| 2 | Item 75: Use repr Strings for Debugging Output | 377 |
| 2 | Item 76: Verify Related Behaviors in TestCase Subclasses | 380 |
| 2 | Item 77: Isolate Tests from Each Other with setUp, tearDown, setUpModule, and tearDownModu | 388 |
| 2 | Item 78: Use Mocks to Test Code with Complex Dependencies | 390 |
| 2 | Item 79: Encapsulate Dependencies to Facilitate Mocking and Testing | 398 |
| 2 | Item 80: Consider Interactive Debugging with pdb | 402 |
| 2 | Item 81: Use tracemalloc to Understand Memory Usage and Leaks | 407 |
| 1 | Chapter 10 Collaboration | 412 |
| 2 | Item 82: Know Where to Find Community-Built Modules | 412 |
| 2 | Item 83: Use Virtual Environments for Isolated and Reproducible Dependencies | 413 |
| 2 | Item 84: Write Docstrings for Every Function, Class, and Module | 419 |
| 2 | Item 85: Use Packages to Organize Modules and Provide Stable APIs | 424 |
| 2 | Item 86: Consider Module-Scoped Code to Configure Deployment Environments | 429 |
| 2 | Item 87: Define a Root Exception to Insulate Callers from APIs | 431 |
| 2 | Item 88: Know How to Break Circular Dependencies | 436 |
| 2 | Item 89: Consider warnings to Refactor and Migrate Usage | 441 |
| 2 | Item 90: Consider Static Analysis via typing to Obviate Bugs | 448 |
| 1 | Index | 458 |
| 2 | A | 458 |
| 2 | B | 459 |
| 2 | C | 459 |
| 2 | D | 460 |
| 2 | E | 461 |
| 2 | F | 461 |
| 2 | G | 462 |
| 2 | H | 462 |
| 2 | I | 462 |
| 2 | J | 463 |
| 2 | K | 463 |
| 2 | L | 463 |
| 2 | M | 463 |
| 2 | N | 464 |
| 2 | O | 464 |
| 2 | P | 464 |
| 2 | Q | 465 |
| 2 | R | 465 |
| 2 | S | 465 |
| 2 | T | 466 |
| 2 | U | 467 |
| 2 | V | 467 |
| 2 | W | 467 |
| 2 | Y | 467 |
| 2 | Z | 467 |

## Detected headings, page by page

| PDF page | printed | detected headings |
|---:|---|---|
| 2 | — | Praise for Effective Python (h2) |
| 6 | — | Effective Python (h1) |
| 7 | — | ScoutAutomatedPrintCode (h3) |
| 9 | 435 | Contents at a Glance (h1) |
| 10 | 52 | Contents (h1) / Preface (h3) / xvii (h3) / Acknowledgments (h3) / xxi (h3) / About the Author (h3) |
| 11 | xii | Chapter 3 Functions (h3) / 77 (h3) / Chapter 4 Comprehensions and Generators (h3) / 107 (h3) |
| 12 | xiii | Chapter 5 Classes and Interfaces (h3) / 145 (h3) / Chapter 6 Metaclasses and Attributes (h3) / 181 (h3) / Chapter 7 Concurrency and Parallelism (h3) / 225 (h3) |
| 13 | xiv | Chapter 8 Robustness and Performance (h3) / 299 (h3) / Chapter 9 Testing and Debugging (h3) / 353 (h3) |
| 14 | xv | Chapter 10 Collaboration (h3) / 389 (h3) / Index (h3) / 435 (h3) |
| 16 | — | Preface (h1) / What This Book Covers (h3) |
| 18 | xix | Conventions Used in This Book (h3) |
| 20 | — | Acknowledgments (h1) |
| 22 | — | About the Author (h1) |
| 24 | 1 | 1 (h1) / Pythonic Thinking (h1) / Item 1: Know Which Version of Python You’re Using (h3) |
| 25 | 2 | Item 2: Follow the PEP 8 Style Guide (h3) |
| 28 | 5 | Item 3: Know the Differences Between bytes and str (h3) |
| 34 | 11 | Item 4:  Prefer Interpolated F-Strings Over C-style (h3) / Format Strings and str.format (h3) |
| 44 | 21 | Item 5:  Write Helper Functions Instead of Complex (h3) / Expressions (h3) |
| 47 | 24 | Item 6:  Prefer Multiple Assignment Unpacking Over (h3) / Indexing (h3) |
| 51 | 28 | Item 7: Prefer enumerate Over range (h3) |
| 53 | 30 | Item 8: Use zip to Process Iterators in Parallel (h3) |
| 55 | 32 | Item 9: Avoid else Blocks After for and while Loops (h3) |
| 58 | 35 | Item 10:  Prevent Repetition with Assignment (h3) / Expressions (h3) |
| 66 | 2 | 2 (h1) / Lists and (h1) / Dictionaries (h1) / Item 11: Know How to Slice Sequences (h3) |
| 69 | 46 | Item 12:  Avoid Striding and Slicing in (h3) / a Single Expression (h3) |
| 71 | 48 | Item 13: Prefer Catch-All Unpacking Over Slicing (h3) |
| 75 | 52 | Item 14:  Sort by Complex Criteria Using the key (h3) / Parameter (h3) |
| 81 | 58 | Item 15:  Be Cautious When Relying on dict Insertion (h3) / Ordering (h3) |
| 88 | — | Item 16:  Prefer get Over in and KeyError to Handle (h3) / Missing Dictionary Keys (h3) |
| 93 | 70 | Item 17:  Prefer defaultdict Over setdefault to (h3) / Handle Missing Items in Internal State (h3) |
| 96 | 73 | Item 18:  Know How to Construct Key-Dependent (h3) / Default Values with __missing__ (h3) |
| 100 | 3 | 3 (h1) / Functions (h1) / Item 19:  Never Unpack More Than Three Variables (h3) / When Functions Return Multiple Values (h3) |
| 103 | 80 | Item 20: Prefer Raising Exceptions to Returning None (h3) |
| 106 | 83 | Item 21:  Know How Closures Interact with (h3) / Variable Scope (h3) |
| 110 | 87 | Item 22:  Reduce Visual Noise with Variable Positional (h3) / Arguments (h3) |
| 113 | 90 | Item 23:  Provide Optional Behavior with (h3) / Keyword Arguments (h3) |
| 117 | 94 | Item 24:  Use None and Docstrings to Specify Dynamic (h3) / Default Arguments (h3) |
| 120 | 97 | Item 25:  Enforce Clarity with Keyword-Only and (h3) / Positional-Only Arguments (h3) |
| 125 | 102 | Item 26:  Define Function Decorators with (h3) |
| 130 | 4 | 4 (h1) / Comprehensions (h1) / and Generators (h1) / Item 27:  Use Comprehensions Instead of map (h3) / and filter (h3) |
| 132 | 109 | Item 28:  Avoid More Than Two Control (h3) / Subexpressions in Comprehensions (h3) |
| 134 | 111 | Item 29:  Avoid Repeated Work in Comprehensions by (h3) / Using Assignment Expressions (h3) |
| 137 | 114 | Item 30:  Consider Generators Instead of Returning (h3) / Lists (h3) |
| 140 | 117 | Item 31: Be Defensive When Iterating Over Arguments (h3) |
| 145 | 122 | Item 32:  Consider Generator Expressions for Large (h3) / List Comprehensions (h3) |
| 147 | 124 | Item 33: Compose Multiple Generators with yield from (h3) |
| 150 | 127 | Item 34:  Avoid Injecting Data into Generators (h3) / with send (h3) |
| 156 | 133 | Item 35:  Avoid Causing State Transitions in (h3) / Generators with throw (h3) |
| 161 | 138 | Item 36:  Consider itertools for Working with Iterators (h3) / and Generators (h3) |
| 163 | 140 | islice (h3) / takewhile (h3) / dropwhile (h3) |
| 164 | 141 | filterfalse (h3) / Producing Combinations of Items from Iterators (h3) / accumulate (h3) |
| 165 | 142 | product (h3) / permutations (h3) / combinations (h3) |
| 168 | 5 | 5 (h1) / Classes and (h1) / Interfaces (h1) / Item 37:  Compose Classes Instead of Nesting Many (h3) / Levels of Built-in Types (h3) |
| 173 | 150 | Limitations of namedtuple (h3) |
| 175 | 152 | Item 38:  Accept Functions Instead of Classes for (h3) / Simple Interfaces (h3) |
| 178 | 155 | Item 39:  Use @classmethod Polymorphism to Construct (h3) / Objects Generically (h3) |
| 183 | 160 | Item 40: Initialize Parent Classes with super (h3) |
| 188 | 165 | Item 41:  Consider Composing Functionality with (h3) / Mix-in Classes (h3) |
| 192 | 169 | Things to Remember (h3) |
| 193 | 170 | Item 42: Prefer Public Attributes Over Private Ones (h3) |
| 198 | 175 | Item 43:  Inherit from collections.abc for Custom (h3) / Container Types (h3) |
| 204 | 6 | 6 (h1) / Metaclasses and (h1) / Attributes (h1) / Item 44:  Use Plain Attributes Instead of Setter and (h3) / Getter Methods (h3) |
| 209 | 186 | Item 45:  Consider @property Instead of Refactoring (h3) / Attributes (h3) |
| 213 | 190 | Item 46:  Use Descriptors for Reusable @property (h3) / Methods (h3) |
| 218 | 195 | Item 47:  Use __getattr__, __getattribute__, (h3) / and __setattr__ for Lazy Attributes (h3) |
| 223 | 200 | Things to Remember (h3) |
| 224 | 201 | Item 48: Validate Subclasses with __init_subclass__ (h3) |
| 231 | 208 | Item 49:  Register Class Existence with (h3) |
| 237 | 214 | Item 50: Annotate Class Attributes with __set_name__ (h3) |
| 241 | 218 | Item 51:  Prefer Class Decorators Over Metaclasses for (h3) / Composable Class Extensions (h3) |
| 248 | 7 | 7 (h1) / Concurrency and (h1) / Parallelism (h1) |
| 249 | 226 | Item 52: Use subprocess to Manage Child Processes (h3) |
| 253 | 230 | Item 53:  Use Threads for Blocking I/O, Avoid for (h3) / Parallelism (h3) |
| 258 | 235 | Item 54: Use Lock to Prevent Data Races in Threads (h3) |
| 261 | 238 | Item 55:  Use Queue to Coordinate Work Between (h3) / Threads (h3) |
| 271 | 248 | Item 56:  Know How to Recognize When Concurrency (h3) / Is Necessary (h3) |
| 275 | 252 | Item 57:  Avoid Creating New Thread Instances for (h3) / On-demand Fan-out (h3) |
| 280 | 257 | Item 58:  Understand How Using Queue for Concurrency (h3) / Requires Refactoring (h3) |
| 287 | 264 | Item 59:  Consider ThreadPoolExecutor When Threads (h3) / Are Necessary for Concurrency (h3) |
| 289 | 266 | Item 60:  Achieve Highly Concurrent I/O with (h3) / Coroutines (h3) |
| 294 | 271 | Item 61: Know How to Port Threaded I/O to asyncio (h3) |
| 305 | 282 | Item 62:  Mix Threads and Coroutines to Ease the (h3) / Transition to asyncio (h3) |
| 312 | 289 | Item 63:  Avoid Blocking the asyncio Event Loop to (h3) / Maximize Responsiveness (h3) |
| 315 | 292 | Item 64:  Consider concurrent.futures for True (h3) / Parallelism (h3) |
| 322 | 8 | 8 (h1) / Robustness and (h1) / Performance (h1) / Item 65:  Take Advantage of Each Block in try/except (h3) / /else/finally (h3) |
| 323 | 300 | else Blocks (h3) |
| 325 | 302 | Everything Together (h3) |
| 327 | 304 | Item 66:  Consider contextlib and with Statements for (h3) / Reusable try/finally Behavior (h3) |
| 331 | 308 | Item 67: Use datetime Instead of time for Local Clocks (h3) |
| 335 | 312 | Item 68: Make pickle Reliable with copyreg (h3) |
| 342 | 319 | Item 69: Use decimal When Precision Is Paramount (h3) |
| 345 | 322 | Item 70: Profile Before Optimizing (h3) |
| 348 | 325 | Item 70: Profile Before Optimizing (h3) / 325 (h3) / Sometimes when you’re profiling an entire program, you might find (h2) / that a common utility function is responsible for the majority of exe- (h2) / cution time. The default output from the profiler makes such a situ- (h2) / ation difficult to understand because it doesn’t show that the utility (h2) |
| 349 | 326 | Item 71: Prefer deque for Producer–Consumer Queues (h3) |
| 357 | 334 | Item 72:  Consider Searching Sorted Sequences (h3) / with bisect (h3) |
| 359 | 336 | Item 73: Know How to Use heapq for Priority Queues (h3) |
| 369 | 346 | Item 74:  Consider memoryview and bytearray for (h3) / Zero-Copy Interactions with bytes (h3) |
| 376 | 9 | 9 (h1) / Testing and (h1) / Debugging (h1) |
| 377 | 354 | Item 75: Use repr Strings for Debugging Output (h3) |
| 380 | 357 | Item 76:  Verify Related Behaviors in TestCase (h3) / Subclasses (h3) |
| 387 | 364 | Note (h3) / Things to Remember (h3) |
| 388 | 365 | Item 77:  Isolate Tests from Each Other with setUp, (h3) / tearDown, setUpModule, and tearDownModule (h3) |
| 390 | 367 | Item 78:  Use Mocks to Test Code with Complex (h3) / Dependencies (h3) |
| 398 | 375 | Item 79:  Encapsulate Dependencies to Facilitate (h3) / Mocking and Testing (h3) |
| 402 | 379 | Item 80: Consider Interactive Debugging with pdb (h3) |
| 407 | 384 | Item 81:  Use tracemalloc to Understand Memory (h3) / Usage and Leaks (h3) |
| 412 | 10 | 10 (h1) / Collaboration (h1) / Item 82:  Know Where to Find Community-Built (h3) / Modules (h3) |
| 413 | 390 | Item 83:  Use Virtual Environments for Isolated and (h3) / Reproducible Dependencies (h3) |
| 419 | 396 | Item 84:  Write Docstrings for Every Function, (h3) / Class, and Module (h3) |
| 424 | 401 | Item 85:  Use Packages to Organize Modules and (h3) / Provide Stable APIs (h3) |
| 428 | — | Beware of import * (h3) |
| 429 | 406 | Item 86:  Consider Module-Scoped Code to Configure (h3) / Deployment Environments (h3) |
| 431 | 408 | Item 87:  Define a Root Exception to Insulate Callers (h3) / from APIs (h3) |
| 436 | 413 | Item 88: Know How to Break Circular Dependencies (h3) |
| 441 | 418 | Item 89:  Consider warnings to Refactor and (h3) / Migrate Usage (h3) |
| 448 | 425 | Item 90:  Consider Static Analysis via typing to (h3) / Obviate Bugs (h3) |
| 458 | — | Index (h1) / Symbols (h3) / A (h3) |
| 459 | 436 | B (h3) / C (h3) |
| 460 | 437 | D (h3) |
| 461 | 438 | E (h3) / F (h3) |
| 462 | 439 | G (h3) / H (h3) / I (h3) |
| 463 | 440 | J (h3) / K (h3) / L (h3) / M (h3) |
| 464 | 441 | N (h3) / O (h3) / P (h3) |
| 465 | 442 | Q (h3) / R (h3) / S (h3) |
| 466 | 443 | T (h3) |
| 467 | 444 | U (h3) / V (h3) / W (h3) / Y (h3) / Z (h3) |

## Pages without extractable text (need OCR / are blank)

1, 4, 5, 8, 15, 23, 65, 99, 129, 167, 203, 321, 375, 411, 468, 469
