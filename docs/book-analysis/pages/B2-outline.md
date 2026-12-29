# B2 — Fluent Python, 2nd ed. (Early Release chunks)

Pages scanned: **1390**  
Pages with extractable text: **1316**  
Image-only / near-blank pages: **74**

## Embedded PDF outline (authoritative structure)

| level | title | PDF page |
|---:|---|---:|
| 1 | Preface | 6 |
| 2 | Who This Book Is For | 7 |
| 2 | Who This Book Is Not For | 8 |
| 2 | How This Book Is Organized | 9 |
| 2 | Hands-On Approach | 12 |
| 2 | Hardware Used for Timings | 13 |
| 2 | Soapbox: My Personal Perspective | 13 |
| 2 | Python Jargon | 14 |
| 2 | Python Version Covered | 14 |
| 2 | Conventions Used in This Book | 14 |
| 2 | Using Code Examples | 15 |
| 2 | How to Contact Us | 16 |
| 2 | Acknowledgments | 17 |
| 1 | I. Prologue | 20 |
| 1 | 1. The Python Data Model | 21 |
| 2 | What’s new in this chapter | 23 |
| 2 | A Pythonic Card Deck | 24 |
| 2 | How Special Methods Are Used | 28 |
| 3 | Emulating Numeric Types | 29 |
| 3 | String Representation | 33 |
| 3 | Boolean Value of a Custom Type | 35 |
| 3 | Collection API | 35 |
| 2 | Overview of Special Methods | 39 |
| 2 | Why len Is Not a Method | 45 |
| 2 | Chapter Summary | 46 |
| 2 | Further Reading | 47 |
| 1 | II. Data Structures | 51 |
| 1 | 2. An Array of Sequences | 52 |
| 2 | What’s new in this chapter | 53 |
| 2 | Overview of Built-In Sequences | 54 |
| 2 | List Comprehensions and Generator Expressions | 58 |
| 3 | List Comprehensions and Readability | 58 |
| 3 | Listcomps Versus map and filter | 62 |
| 3 | Cartesian Products | 62 |
| 3 | Generator Expressions | 65 |
| 2 | Tuples Are Not Just Immutable Lists | 66 |
| 3 | Tuples as Records | 67 |
| 3 | Tuples as Immutable Lists | 69 |
| 3 | Comparing Tuple and List Methods | 73 |
| 2 | Unpacking sequences and iterables | 78 |
| 3 | Using * to grab excess items | 79 |
| 3 | Unpacking with * in function calls and sequence literals | 80 |
| 3 | Nested Unpacking | 81 |
| 2 | Pattern Matching with Sequences | 82 |
| 3 | Pattern Matching Sequences in an Interpreter | 85 |
| 2 | Slicing | 92 |
| 3 | Why Slices and Range Exclude the Last Item | 92 |
| 3 | Slice Objects | 93 |
| 3 | Multidimensional Slicing and Ellipsis | 95 |
| 3 | Assigning to Slices | 96 |
| 2 | Using + and * with Sequences | 97 |
| 3 | Building Lists of Lists | 98 |
| 3 | Augmented Assignment with Sequences | 99 |
| 3 | A += Assignment Puzzler | 101 |
| 2 | list.sort versus the sorted Built-In | 104 |
| 2 | When a List Is Not the Answer | 107 |
| 3 | Arrays | 108 |
| 3 | Memory Views | 117 |
| 3 | NumPy | 119 |
| 3 | Deques and Other Queues | 123 |
| 2 | Chapter Summary | 131 |
| 2 | Further Reading | 133 |

## Detected headings, page by page

| PDF page | printed | detected headings |
|---:|---|---|
| 2 | — | Fluent Python (h1) / Luciano Ramalho (h1) |
| 6 | 1 | Preface (h1) |
| 8 | — | Who This Book Is For (h1) |
| 9 | — | Who This Book Is Not For (h1) |
| 10 | — | How This Book Is Organized (h1) |
| 12 | — | Hands-On Approach (h1) |
| 13 | — | Hardware Used for Timings (h1) / Soapbox: My Personal Perspective (h1) |
| 14 | — | Python Jargon (h1) / Python Version Covered (h1) / Conventions Used in This Book (h1) |
| 15 | — | Using Code Examples (h1) |
| 16 | — | How to Contact Us (h1) |
| 17 | — | Acknowledgments (h1) |
| 21 | 1 | Chapter 1. The Python Data (h1) / Model (h1) |
| 23 | — | MAGIC AND DUNDER (h2) / What’s new in this chapter (h1) / This chapter had few changes from the first edition because it is an (h2) / introduction to the Python Data Model, which is quite stable. The most (h2) / significant changes are: (h2) / Special methods supporting asynchronous programming and other (h2) |
| 24 | — | A Pythonic Card Deck (h1) |
| 26 | — | Just by implementing the __getitem__ special method, our deck is also (h2) / iterable: (h2) / We can also iterate over the deck in reverse: (h2) / ELLIPSIS IN DOCTESTS (h2) / Iteration is often implicit. If a collection has no __contains__ metho (h2) / the in operator does a sequential scan. Case in point: in works with o (h2) |
| 28 | 2 | How Special Methods Are Used (h1) |
| 29 | — | Emulating Numeric Types (h3) |
| 32 | — | Example 1-2. A simple two-dimensional vector class (h2) |
| 33 | — | String Representation (h3) |
| 35 | — | Boolean Value of a Custom Type (h3) / Collection API (h3) |
| 37 | — | Each of the top ABCs has a single special method. The Collection (h2) / ABC (new in Python 3.6) unifies the three essential interfaces that ev (h2) / collection should implement: (h2) |
| 39 | — | Overview of Special Methods (h1) |
| 41 | — | r (h2) / a (h2) / t (h2) / o (h2) / r (h2) / s (h2) |
| 42 | — | Infix and numerical operators are supported by the special methods in  (h2) / Here the most recent names are __matmul__, __rmatmul__, and (h2) / __imatmul__, added in Python 3.5 to support the use of @ as an infix (h2) / operator for matrix multiplication, as we’ll see in Chapter 16. (h2) |
| 44 | l | o (h2) / l (h2) / s (h2) / f (h2) / o (h2) / r (h2) |
| 45 | — | Why len Is Not a Method (h1) |
| 46 | — | NOTE (h2) |
| 47 | — | Chapter Summary (h1) / Further Reading (h1) |
| 52 | 1 | Chapter 2. An Array of (h1) / Sequences (h1) |
| 53 | — | What’s new in this chapter (h1) |
| 54 | — | Overview of Built-In Sequences (h1) |
| 56 | — | Thus, flat sequences are more compact, but they are limited to holding (h2) / primitive machine values like bytes, integers, and floats. (h2) / NOTE (h2) / Another way of grouping sequence types is by mutability: (h2) / Mutable sequences (h2) / E.g. list, bytearray, array.array, and (h2) |
| 57 | — | subclasses registered with those ABCs—as we’ll see in Chapter 13. Bein (h2) / virtual subclasses, tuple and list pass these tests: (h2) |
| 58 | — | List Comprehensions and Generator (h1) / Expressions (h1) / List Comprehensions and Readability (h3) |
| 60 | — | SYNTAX TIP (h2) |
| 62 | — | Listcomps Versus map and filter (h3) / Cartesian Products (h3) |
| 63 | — | This generates a list of tuples arranged by color, then size. (h2) / Note how the resulting list is arranged as if the for loops were neste (h2) / in the same order as they appear in the listcomp. (h2) / To get items arranged by size, then color, just rearrange the for (h2) / clauses; adding a line break to the listcomp makes it easier to see ho (h2) / the result will be ordered. (h2) |
| 65 | — | Generator Expressions (h3) |
| 66 | — | Tuples Are Not Just Immutable Lists (h1) |
| 67 | — | Tuples as Records (h3) |
| 69 | — | Tuples as Immutable Lists (h3) |
| 73 | — | Comparing Tuple and List Methods (h3) |
| 76 | — | j (h2) / e (h2) / c (h2) / t (h2) / a (h2) / r (h2) |
| 78 | — | Unpacking sequences and iterables (h1) |
| 79 | — | Using * to grab excess items (h3) |
| 80 | — | In the context of parallel assignment, the * prefix can be applied to  (h2) / one variable, but it can appear in any position: (h2) / Unpacking with * in function calls and sequence literals (h1) / PEP 448—Additional Unpacking Generalizations introduced more flexible (h2) / syntax for iterable unpacking, best summarized in What’s New In Python (h2) / 3.5. (h2) |
| 81 | — | Nested Unpacking (h3) |
| 82 | 3 | Pattern Matching with Sequences (h1) |
| 85 | — | Pattern Matching Sequences in an Interpreter (h3) |
| 91 | d | n (h2) / d (h2) / t (h2) / h (h2) / e (h2) / p (h2) |
| 92 | — | Slicing (h1) / Why Slices and Range Exclude the Last Item (h3) |
| 93 | — | Slice Objects (h3) |
| 95 | 6 | Multidimensional Slicing and Ellipsis (h3) |
| 96 | — | Assigning to Slices (h3) |
| 97 | — | Using + and * with Sequences (h1) |
| 98 | — | Building Lists of Lists (h3) |
| 99 | — | Augmented Assignment with Sequences (h3) |
| 101 | 8 | A += Assignment Puzzler (h3) |
| 103 | — | If you look at the bytecode Python generates for the expression s[a] + (h2) / b (Example 2-17), it becomes clear how that happens. (h2) / Example 2-17. Bytecode for the expression s[a] += b (h2) / Put the value of s[a] on TOS (Top Of Stack). (h2) |
| 104 | 11 | list.sort versus the sorted Built-In (h1) |
| 107 | 14 | When a List Is Not the Answer (h1) |
| 108 | — | Arrays (h3) |
| 114 | m | m (h2) / i (h2) / t (h2) / t (h2) / e (h2) / d (h2) |
| 117 | — | Memory Views (h3) |
| 119 | 5 | NumPy (h3) |
| 123 | — | Deques and Other Queues (h3) |
| 128 | — | t (h2) / y (h2) / ) (h2) |
| 132 | — | Chapter Summary (h1) |
| 133 | — | Further Reading (h1) |
| 139 | — | became widely known when Oracle used some of the code related to (h2) / Timsort as evidence of Google infringement of Sun’s intellectual (h2) / property. See Oracle v. Google - Day 14 Filings. (h2) / Timsort was invented by Tim Peters, a Python core developer so (h2) / prolific that he is believed to be an AI, the Timbot. You can read abo (h2) / that conspiracy theory in Python Humor. Tim also wrote The Zen of (h2) |
| 141 | — | Chapter 3. Dictionaries and Sets (h1) |
| 142 | — | What’s new in this chapter (h1) |
| 143 | — | NOTE (h2) / Modern dict Syntax (h1) / The next sections decribes advanced syntax features to build, unpack,  (h2) / process mappings. Some of these features are not new in the language,  (h2) / may be new to you. Others require Python 3.9 (like the | operator) or  (h2) / 3.10 (like match/case). Let’s start with one of the best and oldest of (h2) |
| 144 | — | Unpacking Mappings (h3) |
| 145 | — | Merging Mappings with | (h3) |
| 146 | 1 | Pattern Matching with Mappings (h3) |
| 148 | — | Standard API of Mapping Types (h1) |
| 150 | 2 | What is Hashable (h3) |
| 151 | 3 | Overview of Common Mapping Methods (h3) |
| 153 | m | m (h2) / mo (h2) / n (h2) / obj (h2) / ect (h2) / me (h2) |
| 156 | — | Inserting or Updating Mutable Values (h3) |
| 157 | 4 | Example 3-4, a suboptimal script written to show one case where dict.g (h2) / is not the best way to handle a missing key. I adapted it from an exam (h2) / Alex Martelli. (h2) / Example 3-4. index0.py uses dict.get to fetch and update a list of wor (h2) / occurrences from the index (a better solution is in Example 3-5) (h2) / Get the list of occurrences for word, or [] if not found. (h2) |
| 159 | — | Automatic Handling of Missing Keys (h1) / defaultdict: Another Take on Missing Keys (h3) |
| 161 | 6 | The __missing__ Method (h3) |
| 162 | — | my_arduino.pin[13], so that beginners are not tripped when they want t (h2) / blink the LED on pin 13 of their Arduinos. Example 3-7 shows how such  (h2) / mapping would work. (h2) / Example 3-7. When searching for a nonstring key, StrKeyDict0 converts  (h2) / str when it is not found (h2) / Example 3-8 implements a class StrKeyDict0 that passes the preceding (h2) |
| 164 | — | Variations of dict (h1) / collections.OrderedDict (h3) |
| 165 | 1 | collections.ChainMap (h3) |
| 166 | 6 | collections.Counter (h3) |
| 167 | — | shelve.Shelf (h3) |
| 168 | 7 | Subclassing UserDict Instead of dict (h3) |
| 170 | — | Immutable Mappings (h1) |
| 171 | — | Dictionary views (h1) |
| 173 | — | Practical Consequences of How dict Works (h1) |
| 174 | 8 | Set Theory (h1) |
| 176 | — | Set Literals (h3) |
| 177 | 10 | Set Comprehensions (h3) |
| 178 | — | Practical Consequences of How Sets Work (h1) |
| 179 | — | Set Operations (h3) |
| 183 | — | a (h2) / t (h2) / e (h2) / t (h2) / h (h2) / e (h2) |
| 185 | — | Table 3-3 lists set predicates: operators and methods that return True (h2) / False. (h2) |
| 187 | — | t (h2) / h (h2) / o (h2) / d (h2) / s (h2) / t (h2) |
| 189 | — | T (h2) / a (h2) / b (h2) / l (h2) / e (h2) / 3 (h2) |
| 190 | — | This completes our overview of the features of sets. As promised in (h2) / “Dictionary views”, we’ll now see how two of the dictionary view types (h2) / behave very much like a frozenset. (h2) / Set operations on dict views (h1) / Table 3-5 shows that the view objects returned by the dict methods (h2) / .keys() and .items() are remarkably similar to frozenset. (h2) |
| 192 | — | t, (h2) / s, (h2) / a (h2) / n (h2) / d (h2) / s. (h2) |
| 194 | — | In particular, dict_keys and dict_items implement the special methods (h2) / to support the powerful set operators & (intersection), | (union), - ( (h2) / and ^ (symmetric difference). (h2) / For example, using & is easy to get the keys that appear in two dictio (h2) / Note that the return value of & is a set. Even better: the set operato (h2) / dictionary views are compatible with set instances. Check this out: (h2) |
| 196 | — | Chapter Summary (h1) |
| 197 | — | Further Reading (h1) |
| 200 | — | The syntax everybody now uses for exchanging data is Python’s dict and (h2) / list syntax. Now we have the nice syntax with the convenience of (h2) / preserved insertion order. (h2) / Simple and correct. (h2) |
| 202 | 1 | Chapter 4. Text Versus Bytes (h1) |
| 203 | — | What’s new in this chapter (h1) |
| 204 | — | Character Issues (h1) |
| 206 | 2 | Byte Essentials (h1) |
| 209 | — | Basic Encoders/Decoders (h1) |
| 211 | — | All those asterisks in Figure 4-1 make clear that some encodings, like (h2) / ASCII and even the multibyte GB2312, cannot represent every Unicode (h2) |
| 213 | — | Understanding Encode/Decode Problems (h1) / Coping with UnicodeEncodeError (h3) |
| 214 | — | method or function. The behavior of the error handlers is shown in (h2) / Example 4-5. (h2) / Example 4-5. Encoding to bytes: success and error handling (h2) / The UTF encodings handle any str. (h2) / iso8859_1 also works for the 'São Paulo' string. (h2) / cp437 can’t encode the 'ã' (“a” with tilde). The default error handler (h2) |
| 215 | — | Coping with UnicodeDecodeError (h3) |
| 216 | — | SyntaxError When Loading Modules with Unexpected (h3) / Encoding (h3) |
| 217 | — | How to Discover the Encoding of a Byte Sequence (h3) |
| 219 | — | BOM: A Useful Gremlin (h3) |
| 221 | 5 | Handling Text Files (h1) |
| 224 | — | By default, open uses text mode and returns a TextIOWrapper (h2) / object with a specific encoding. (h2) / The write method on a TextIOWrapper returns the number of (h2) / Unicode characters written. (h2) / os.stat says the file has 5 bytes; UTF-8 encodes 'é' as 2 bytes, (h2) / 0xc3 and 0xa9. (h2) |
| 225 | — | Beware of Encoding Defaults (h3) |
| 226 | — | The output of Example 4-10 on GNU/Linux (Ubuntu 14.04 to 19.10) and (h2) / MacOS (10.9 to 10.14) is identical, showing that UTF-8 is used (h2) / everywhere in these systems: (h2) / On Windows, however, the output is Example 4-11. (h2) / Example 4-11. Default encodings on Windows 10 PowerShell (output is th (h2) / same on cmd.exe) (h2) |
| 228 | — | Another change was PEP 529: Change Windows filesystem encoding to (h2) / UTF-8, also implemented in Python 3.6, which changed the file system (h2) / encoding (used to represent names of directories and files) from Micro (h2) / proprietary MBCS to UTF-8. (h2) / However, if the output of Example 4-10 is redirected to a file, like t (h2) / Then, the value of sys.stdout.isatty() becomes False, and (h2) |
| 233 | — | Normalizing Unicode for Reliable (h1) / Comparisons (h1) |
| 237 | — | Case Folding (h3) |
| 238 | — | Utility Functions for Normalized Text Matching (h3) |
| 239 | — | Extreme “Normalization”: Taking Out Diacritics (h3) |
| 244 | 11 | Sorting Unicode Text (h1) |
| 246 | — | Sorting with the Unicode Collation Algorithm (h3) |
| 247 | — | The Unicode Database (h1) / Finding characters by name (h3) |
| 249 | — | WARNING (h2) / In Example 4-21, note the if statement in the find function using the (h2) / .issubset() method to quickly test whether all the words in the query (h2) / set appear in the list of words built from the character’s name. Thank (h2) / Python’s rich set API, we don’t need a nested for loop and another if  (h2) / implement this check. (h2) |
| 250 | — | Numeric meaning of characters (h3) |
| 253 | 14 | Dual-Mode str and bytes APIs (h1) / str Versus bytes in Regular Expressions (h3) |
| 255 | — | str Versus bytes in os Functions (h3) |
| 258 | — | Chapter Summary (h1) |
| 259 | — | Further Reading (h1) |
| 266 | 1 | Chapter 5. Data Class Builders (h1) |
| 267 | — | What’s new in this chapter (h1) / Overview of data class builders (h1) |
| 269 | — | Useful __repr__. (h2) / Meaningful __eq__. (h2) / The newer typing.NamedTuple provides the same functionality, (h2) / adding a type annotation to each field: (h2) / TIP (h2) / Since Python 3.6, typing.NamedTuple can also be used in a class (h2) |
| 271 | 3 | Main features (h3) |
| 275 | i | i (h2) / n (h2) / d (h2) / . (h2) / WARNING (h2) / Now let’s discuss those main features. (h2) |
| 277 | — | Classic Named Tuples (h1) |
| 279 | — | class attribute, the class method _make(iterable), and the (h2) / _asdict() instance method. (h2) / Example 5-5. Named tuple attributes and methods (continued from the (h2) / previous example) (h2) / ._fields is a tuple with the field names of the class. (h2) / ._make() builds City from an iterable; City(*delhi_data) (h2) |
| 282 | 4 | Typed Named Tuples (h1) |
| 283 | — | Type hints 101 (h1) / No runtime effect (h3) |
| 284 | 5 | Variable annotation syntax (h3) |
| 285 | — | The meaning of variable annotations (h3) |
| 290 | 7 | More about @dataclass (h1) |
| 292 | d | d (h2) / b (h2) / y (h2) / t (h2) / h (h2) / e (h2) |
| 294 | — | Field options (h3) |
| 296 | — | WARNING (h2) / If you browse the dataclasses module documentation, you’ll see a (h2) / list field defined with a novel syntax, as in Example 5-15. (h2) / Example 5-15. dataclass/club_generic.py: this ClubMember (h2) / definition is more precise (h2) / list[str] means “a list of str”. (h2) |
| 299 | — | b (h2) / y (h2) / t (h2) / h (h2) / e (h2) / f (h2) |
| 300 | — | Post-init processing (h3) |
| 301 | — | Note that we must provide handle as a keyword argument, because (h2) / HackerClubMember inherits name and guests from ClubMember, (h2) / and adds the handle field. The generated docstring for (h2) / HackerClubMember shows the order of the fields in the constructor call (h2) / Here, <factory> is a short way of saying that some callable will produ (h2) / the default value for guests (in our case, the factory is the list cla (h2) |
| 302 | — | The point is: to provide a handle but no guests, we must pass handle (h2) / as a keyword argument. (h2) / The Inheritance section of the dataclasses module documentation (h2) / explains how the order of the fields is computed when there are severa (h2) / levels of inheritance. (h2) / NOTE (h2) |
| 303 | — | Typed class attributes (h3) |
| 304 | — | Initialization variables that are not fields (h3) |
| 305 | 8 | @dataclass Example: Dublin Core Resource Record (h3) |
| 307 | — | The __repr__ generated by @dataclass is OK, but we can make it (h2) / more readable. This is the format we want from repr(book): (h2) / Example 5-21 is the code of __repr__ to produce the format above. This (h2) / example uses dataclass.fields to get the names of the data class (h2) / fields. (h2) / Example 5-21. dataclass/resource_repr.py: code for (h2) |
| 308 | — | Data class as a code smell (h1) |
| 311 | — | Data class as scaffolding (h3) / Data class as intermediate representation (h3) |
| 312 | 10 | Pattern Matching Class Instances (h1) / Simple Class Patterns (h3) |
| 313 | — | Keyword Class Patterns (h3) |
| 315 | — | Positional Class Patterns (h3) |
| 317 | — | Chapter Summary (h1) |
| 318 | — | Further Reading (h1) |
| 322 | — | I did not take part in the discussions leading to PEP 526 or PEP 557— (h2) / Data Classes, but here is an alternative syntax that I’d like to see: (h2) / Instance attributes must be declared with a . prefix. (h2) / Any attribute name that doesn’t have a . prefix is a class attribute (h2) / (as they always have been). (h2) / The language grammar would have to change to accept that. I find this (h2) |
| 324 | — | Chapter 6. Object References, (h1) / Mutability, and Recycling (h1) |
| 325 | — | What’s new in this chapter (h1) |
| 326 | 1 | Variables Are Not Boxes (h1) |
| 328 | — | object created or referenced on the right-hand side. And the object mu (h2) / exist before a name can be bound to it, as Example 6-2 proves. (h2) / Example 6-2. Variables are bound to objects only after the objects are (h2) / created. (h2) / The output Gizmo id: … is a side effect of creating a Gizmo (h2) / instance. (h2) |
| 329 | — | Identity, Equality, and Aliases (h1) |
| 332 | — | Choosing Between == and is (h3) |
| 333 | 2 | The Relative Immutability of Tuples (h3) |
| 334 | — | Copies Are Shallow by Default (h1) |
| 336 | — | Example 6-6. Making a shallow copy of a list containing another list;  (h2) / and paste this code to see it animated at the Online Python Tutor (h2) / l2 is a shallow copy of l1. This state is depicted in Figure 6-3. (h2) / Appending 100 to l1 has no effect on l2. (h2) / Here we remove 55 from the inner list l1[1]. This affects l2 because (h2) / l2[1] is bound to the same list as l1[1]. (h2) |
| 338 | — | Deep and Shallow Copies of Arbitrary Objects (h3) |
| 340 | — | Function Parameters as References (h1) |
| 341 | — | Mutable Types as Parameter Defaults: Bad Idea (h3) |
| 344 | — | Defensive Programming with Mutable Parameters (h3) |
| 347 | — | del and Garbage Collection (h1) |
| 350 | 4 | Tricks Python Plays with Immutables (h1) |
| 353 | 7 | Chapter Summary (h1) |
| 354 | — | Further Reading (h1) |
| 359 | — | by Michael L. Scott (Morgan Kaufmann), section “8.3.1: Parameter (h2) / Modes.” (h2) |
| 361 | 1 | Chapter 7. Functions as First- (h1) / Class Objects (h1) |
| 362 | — | What’s new in this chapter (h1) |
| 363 | — | Treating a Function Like an Object (h1) |
| 364 | — | Higher-Order Functions (h1) |
| 365 | — | Modern Replacements for map, filter, and reduce (h3) |
| 368 | — | Anonymous Functions (h1) |
| 369 | — | The Nine Flavors of Callable Objects (h1) |
| 371 | 3 | User-Defined Callable Types (h1) |
| 373 | — | From Positional to Keyword-Only (h1) / Parameters (h1) |
| 375 | — | Positional-only parameters (h3) |
| 376 | — | Packages for Functional Programming (h1) / The operator Module (h3) |
| 379 | — | Use namedtuple to define LatLon. (h2) / Also define Metropolis. (h2) / Build metro_areas list with Metropolis instances; note the (h2) / nested tuple unpacking to extract (lat, lon) and use them to build (h2) / the LatLon for the coord attribute of Metropolis. (h2) / Reach into element metro_areas[0] to get its latitude. (h2) |
| 381 | — | Freezing Arguments with functools.partial (h3) |
| 384 | — | Chapter Summary (h1) / Further Reading (h1) |
| 388 | — | anonymous functions, like JavaScript on Node.js do. Lots of nested (h2) / anonymous functions make debugging and error handling hard. (h2) / Asynchronous programming in Python is more structured, perhaps (h2) / because the limited lambda syntax prevents its abuse and forces a (h2) / more explicit approach. Promises, futures, and deferreds are concepts (h2) / used in modern asynchronous APIs. Along with coroutines, they (h2) |
| 389 | 1 | Chapter 8. Type Hints in (h1) / Functions (h1) |
| 390 | — | What’s new in this chapter (h1) |
| 391 | 2 | About gradual typing (h1) |
| 392 | 3 | Gradual typing in practice (h1) |
| 393 | — | Example 8-1 shows the source code of show_count, without annotations. (h2) / Example 8-1. show_count from messages.py without type hints. (h2) / Starting with Mypy (h1) / To begin type checking, I run the mypy command on the messages.py (h2) / module: (h2) / Mypy with default settings finds no problem with Example 8-2: (h2) |
| 394 | — | For this example, I also have pytest unit tests. This is the code in (h2) / messages_test.py. (h2) / Example 8-2. messages_test.py without type hints. (h2) / Now let’s add type hints, guided by Mypy. (h2) / Making Mypy More Strict (h1) / The command-line option --disallow-untyped-defs makes Mypy (h2) |
| 395 | — | Now I can add just the return type to show_count in messages.py: (h2) / This is enough to make Mypy look at it. Using the same command line as (h2) / before to check messages_test.py, will lead Mypy to look at (h2) / messages.py again: (h2) / Now I can gradually add type hints function by function, without getti (h2) / warnings about functions that I haven’t annotated. This is a fully ann (h2) |
| 397 | — | WARNING (h2) / The following details are considered good style for type hints: (h2) / There should be no space between the parameter name and the :, (h2) / and one space after the :. (h2) / There should be spaces on both sides of the = that precedes a (h2) / default parameter value. (h2) |
| 398 | — | Using None as a default (h3) |
| 399 | — | Types are defined by supported operations (h1) |
| 406 | — | Types usable in annotations (h1) |
| 407 | — | The Any type (h3) |
| 410 | — | Every gradual type system needs a wildcard type like Any. (h2) / TIP (h2) / Now we can explore the rest of the types used in annotations. (h2) / Simple types and classes (h1) / Simple types like int, float, str, bytes may be used directly in type (h2) / hints. Concrete classes from the standard library, external packages,  (h2) |
| 411 | 8 | Optional and Union types (h3) |
| 413 | 9 | Generic collections (h3) |
| 417 | i | i (h2) / r (h2) / t (h2) / y (h2) / p (h2) / e (h2) |
| 418 | 10 | Tuple types (h3) |
| 422 | — | Generic mappings (h3) |
| 423 | 11 | tokenize is a generator function. Chapter 17 is about generators. (h2) / The local variable index is annotated. Without the hint, Mypy says: (h2) / Need type annotation for 'index' (hint: "index: (h2) / dict[<type>, <type>] = ..."). (h2) / I used the walrus operator := in the if condition. It assigns the resu (h2) / of the unicodedata.name() call to name, and the whole (h2) |
| 426 | — | Iterable (h3) |
| 427 | — | STUB FILES AND THE TYPESHED PROJECT. (h2) / Example 8-15 is another example using an Iterable parameter that (h2) / produces items that are tuple[str, str]. Here is how the function is (h2) / used: (h2) / And here is how it’s implemented: (h2) / Example 8-15. replacer.py (h2) |
| 428 | — | Parameterized generics and TypeVar (h3) |
| 430 | 13 | WHY IS TYPEVAR NEEDED? (h2) / Another example is the statistics.mode function from the standard (h2) / library, which returns the most common data point from a series. (h2) / Here is one usage example from the documentation: (h2) / Without using a TypeVar, mode could have this signature: (h2) / Example 8-17. mode_float.py: mode that operates on float and (h2) |
| 434 | — | Static Protocols (h3) |
| 437 | 16 | tuple[int, str], and then with a list of object. With the list of (h2) / object, we expect to get a TypeError exception. (h2) / Example 8-22. top_test.py: partial listing of the test suite for top (h2) / The typing.TYPE_CHECKING constant is always False at (h2) / runtime, but type checkers pretend it is True when they are type (h2) / checking. (h2) |
| 438 | — | reveal_type() cannot be called at runtime, because it is not a (h2) / regular function but a Mypy debugging facility—that’s why there is no (h2) / import for it. Mypy will output one debugging message for each (h2) / reveal_type() pseudo function call, showing the inferred type of (h2) / the argument. (h2) / This line will be flagged as an error by Mypy. (h2) |
| 440 | 17 | Callable (h3) |
| 442 | — | 'Order' is not defined—because the Order class is not defined (h2) / until Python reads the whole body of the class—an issue we’ll discuss  (h2) / Chapter 25: Class Metaprogramming. (h2) / TIP (h2) / There is no syntax to annotate optional or keyword arguments in (h2) / Callable[]. The documentation says “such function types are rarely (h2) |
| 443 | — | Annotating positional-only and variadic (h1) / parameters (h1) |
| 444 | — | Flawed Typing and Strong Testing (h1) |
| 446 | — | NOTE (h2) / This wraps up our coverage of Python’s type hints for now. They are al (h2) / the main focus of Chapter 15, which covers generic classes, variance, (h2) / overloaded signatures, type casting, and more. Meanwhile, type hints w (h2) / make guest appearances in several examples throughout the book. (h2) |
| 447 | — | Chapter summary (h1) |
| 448 | 21 | Further Reading (h1) |
| 455 | — | The term makes sense in Java, though. Before Java 1.5, all Java (h2) / collections (except the magic array) were “specific”: they could only (h2) / hold Object references, so we had to cast the items that came out of a (h2) / collection to use them. With Java 1.5, collections got type parameters (h2) / and became “generic.” (h2) |
| 457 | 1 | Chapter 9. Decorators and (h1) / Closures (h1) |
| 458 | — | What’s new in this chapter (h1) |
| 459 | 2 | Decorators 101 (h1) |
| 461 | — | When Python Executes Decorators (h1) |
| 463 | — | Registration decorators (h1) |
| 464 | 3 | Variable Scope Rules (h1) |
| 468 | — | Closures (h1) |
| 472 | — | The nonlocal Declaration (h1) |
| 475 | — | Implementing a Simple Decorator (h1) |
| 476 | — | The output of running Example 9-15 looks like this: (h2) / How It Works (h1) / Remember that this code: (h2) / Actually does this: (h2) |
| 478 | — | TIP (h2) / The clock decorator implemented in Example 9-14 has a few (h2) / shortcomings: it does not support keyword arguments, and it masks the (h2) / __name__ and __doc__ of the decorated function. Example 9-16 uses (h2) / the functools.wraps decorator to copy the relevant attributes from (h2) / func to clocked. Also, in this new version, keyword arguments are (h2) |
| 479 | 5 | Memoization with functools.cache (h3) |
| 480 | — | Here is the result of running fibo_demo.py. Except for the last line,  (h2) / output is generated by the clock decorator: (h2) / The waste is obvious: fibonacci(1) is called eight times, (h2) / fibonacci(2) five times, etc. But adding just two lines to use cache, (h2) / performance is much improved. See Example 9-18. (h2) / Example 9-18. Faster implementation using caching (h2) |
| 481 | — | This line works with Python 3.9 or later. See “Using lru_cache” for (h2) / alternatives supporting earlier versions of Python. (h2) / This is an example of stacked decorators: @cache is applied on the (h2) / function returned by @clock. (h2) / STACKED DECORATORS (h2) / Using cache in Example 9-18, the fibonacci function is called only (h2) |
| 482 | — | Using lru_cache (h3) |
| 484 | — | Single Dispatch Generic Functions (h3) |
| 487 | — | @singledispatch marks the base function that handles the (h2) / object type. (h2) / Each specialized function is decorated with @«base».register (h2) / The type of the first argument given at runtime determines when this (h2) / particular function definition will be used. The name of the specializ (h2) |
| 489 | — | Parameterized Decorators (h1) |
| 490 | — | A Parameterized Registration Decorator (h3) |
| 493 | — | The Parameterized Clock Decorator (h3) |
| 494 | — | clock is our parameterized decorator factory. (h2) / decorate is the actual decorator. (h2) / clocked wraps the decorated function. (h2) / _result is the actual result of the decorated function. (h2) / _args holds the actual arguments of clocked, while args is str (h2) / used for display. (h2) |
| 496 | — | Example 9-26. clockdeco_param_demo2.py (h2) / Output of Example 9-26: (h2) / NOTE (h2) / The next section shows an example in the style recommended by (h2) / Dumpleton and Regebro. (h2) / A class-based clock decorator (h1) |
| 498 | — | Chapter Summary (h1) / Further Reading (h1) |
| 504 | — | say that “Transparency lets you stack decorators, thereby allowing an (h2) / unlimited number of added behaviors.” (h2) / Note that I am not suggesting that function decorators should be used  (h2) / implement the Decorator pattern in Python programs. Although this can (h2) / be done in specific situations, in general the Decorator pattern is be (h2) / implemented with classes to represent the Decorator and the (h2) |
| 505 | 1 | Chapter 10. Design Patterns (h1) / with First-Class Functions (h1) |
| 506 | 2 | What’s new in this chapter (h1) |
| 507 | — | Case Study: Refactoring Strategy (h1) / Classic Strategy (h3) |
| 512 | — | Note that in Example 10-1, I coded Promotion as an abstract base class (h2) / (ABC), to use the @abstractmethod decorator and make the pattern (h2) / more explicit. (h2) / Example 10-2 shows doctests used to demonstrate and verify the operati (h2) / of a module implementing the rules described earlier. (h2) / Example 10-2. Sample usage of Order class with different promotions (h2) |
| 513 | 3 | Function-Oriented Strategy (h3) |
| 515 | — | This type hint says: promotion may be None, or it may be a callable (h2) / that takes an Order argument and returns a Decimal. (h2) / To compute a discount, call the self.promotion callable, passing (h2) / self as an argument. See below for the reason. (h2) / No abstract class. (h2) / Each strategy is a function. (h2) |
| 517 | — | Choosing the Best Strategy: Simple Approach (h3) |
| 518 | — | Finding Strategies in a Module (h3) |
| 521 | — | Decorator-Enhanced Strategy Pattern (h1) |
| 523 | — | The Command Pattern (h1) |
| 527 | 7 | Chapter Summary (h1) / Further Reading (h1) |
| 531 | — | evolve, so must our understanding of how to apply the classic design (h2) / patterns. (h2) / The __call__ of the wild (h2) / As we collaborated to put the final touches to this book, tech reviewe (h2) / Leonardo Rochael wondered… (h2) / If functions have a __call__ method, and methods are also callable, (h2) |
| 534 | 1 | Chapter 11. A Pythonic Object (h1) |
| 535 | — | What’s new in this chapter (h1) |
| 536 | — | Object Representations (h1) |
| 537 | — | using special formatting codes. We’ll cover __bytes__ in the next (h2) / example, and __format__ after that. (h2) / WARNING (h2) / Vector Class Redux (h1) / In order to demonstrate the many methods used to generate object (h2) / representations, we’ll use a Vector2d class similar to the one we saw  (h2) |
| 539 | 3 | typecode is a class attribute we’ll use when converting Vector2d (h2) / instances to/from bytes. (h2) / Converting x and y to float in __init__ catches errors early, (h2) / which is helpful in case Vector2d is called with unsuitable (h2) / arguments. (h2) / __iter__ makes a Vector2d iterable; this is what makes unpacking (h2) |
| 541 | 4 | An Alternative Constructor (h1) |
| 542 | — | classmethod Versus staticmethod (h1) |
| 543 | 5 | Formatted Displays (h1) |
| 544 | — | Formatting specifier is '0.4f'. (h2) / Formatting specifier is '0.2f'. The rate part in the replacement (h2) / field is not part of the formatting specifier. It determines which key (h2) / argument of .format() goes into that replacement field. (h2) / Again, the formatting specifier is '0.2f'. The 1 / brl expression (h2) / is not part of it. (h2) |
| 547 | — | TIP (h2) / To generate polar coordinates we already have the __abs__ method for (h2) / the magnitude, and we’ll code a simple angle method using the (h2) / math.atan2() function to get the angle. This is the code: (h2) / With that, we can enhance our __format__ to produce polar coordinates. (h2) / See Example 11-6. (h2) |
| 548 | — | A Hashable Vector2d (h1) |
| 551 | — | Supporting Positional Patterns (h1) |
| 552 | — | However, if you try to use a positional pattern like this: (h2) / You get: (h2) / To make Vector2d work with positional patterns, we need to add a class (h2) / attribute named __match_args__ , listing the instance attributes in th (h2) / order they will be used for positional pattern matching: (h2) / Now we can save a few keystrokes when writing patterns to match (h2) |
| 553 | — | Complete Listing of Vector2d, version 3 (h1) |
| 556 | — | To recap, in this and the previous sections, we saw some essential spe (h2) / methods that you may want to implement to have a full-fledged object. (h2) |
| 557 | — | Private and “Protected” Attributes in Python (h1) |
| 561 | — | Saving Memory with __slots__ (h1) |
| 564 | — | Simple Measure of __slot__ Savings (h3) |
| 566 | — | Summarizing The Issues with __slots__ (h3) / Overriding Class Attributes (h1) |
| 570 | — | Chapter Summary (h1) |
| 571 | — | Further Reading (h1) |
| 577 | — | running under the supervision of a SecurityManager. But in the real (h2) / world, Java applications are rarely deployed with a SecurityManager— (h2) / except for Java applets when they were still supported by browsers. (h2) / My point is: in Java too, access control modifiers are mostly about (h2) / safety and not security, at least in practice. So relax and enjoy the  (h2) / Python gives you. Use it responsibly. (h2) |
| 578 | — | Chapter 12. Writing Special (h1) / Methods for Sequences (h1) |
| 579 | — | What’s new in this chapter (h1) / Vector: A User-Defined Sequence Type (h1) |
| 580 | — | Vector Take #1: Vector2d Compatible (h1) |
| 581 | — | types do. Example 12-1 shows some ways of instantiating our new (h2) / Vector objects. (h2) / Example 12-1. Tests of Vector.__init__ and Vector.__repr__ (h2) / Apart from new constructor signature, I made sure every test I did wit (h2) / Vector2d (e.g., Vector2d(3, 4)) passed and produced the same (h2) / result with a two-component Vector([3, 4]). (h2) |
| 582 | 1 | The self._components instance “protected” attribute will hold an (h2) / array with the Vector components. (h2) / To allow iteration, we return an iterator over self._components. (h2) / Use reprlib.repr() to get a limited-length representation of (h2) / self._components (e.g., array('d', [0.0, 1.0, 2.0, (h2) / 3.0, 4.0, ...])). (h2) |
| 584 | — | Protocols and Duck Typing (h1) |
| 586 | — | Vector Take #2: A Sliceable Sequence (h1) |
| 587 | — | How Slicing Works (h3) |
| 589 | — | A Slice-Aware __getitem__ (h3) |
| 591 | 2 | Vector Take #3: Dynamic Attribute Access (h1) |
| 596 | 4 | Vector Take #4: Hashing and a Faster == (h1) |
| 600 | — | WARNING (h2) / As implemented, the __hash__ method in Example 12-12 is a perfect (h2) / example of a map-reduce computation (Figure 12-2). (h2) |
| 601 | — | The mapping step produces one hash for each component, and the reduce (h2) / step aggregates all hashes with the xor operator. Using map instead of (h2) / genexp makes the mapping step even more visible: (h2) |
| 605 | — | NEW ZIP() OPTION IN PYTHON 3.10. (h2) / The zip function can also be used to transpose a matrix represented as (h2) / nested iterables. For example: (h2) / If you want to grok zip, spend some time figuring out how these (h2) / examples work. (h2) / The enumerate built-in is another generator function often used in (h2) |
| 607 | — | spherical coordinates from the Cartesian coordinates in the Vector (h2) / components array. (h2) / Example 12-16 is a full listing of vector_v5.py consolidating all we’v (h2) / implemented since “Vector Take #1: Vector2d Compatible” and introducin (h2) / custom formatting. (h2) / Example 12-16. vector_v5.py: doctests and all code for final Vector cl (h2) |
| 614 | — | NOTE (h2) / This concludes our mission for this chapter. The Vector class will be (h2) / enhanced with infix operators in Chapter 16, but our goal here was to (h2) / explore techniques for coding special methods that are useful in a wid (h2) / variety of collection classes. (h2) |
| 615 | — | Chapter Summary (h1) |
| 616 | — | Further Reading (h1) |
| 623 | 1 | Chapter 13. Interfaces, (h1) / Protocols, and ABCs (h1) |
| 624 | — | The Typing Map (h1) |
| 626 | — | What’s new in this chapter (h1) |
| 627 | — | Two kinds of protocols (h1) |
| 630 | — | Programming ducks (h1) / Python Digs Sequences (h3) |
| 631 | — | TIP (h2) / Studying Figure 13-2, we see that a correct subclass of Sequence must (h2) / implement __getitem__ and __len__ (from Sized). All the other (h2) |
| 633 | 2 | Monkey-Patching: Implementing a Protocol at Runtime (h3) |
| 634 | — | TIP (h2) / However, if we try to shuffle a FrenchDeck instance, we get an (h2) / exception, as in Example 13-3. (h2) / Example 13-3. random.shuffle cannot handle FrenchDeck (h2) / The error message is clear: “'FrenchDeck' object does not support item (h2) / assignment.” The problem is that shuffle operates in place, by swappin (h2) |
| 636 | 3 | Defensive programming and “fail fast” (h3) |
| 639 | 4 | Goose typing (h1) |
| 645 | — | Subclassing an ABC (h3) |
| 648 | — | and __iadd__—which supports the += operator for in-place (h2) / concatenation. (h2) / The concrete methods in each collections.abc ABC are implemented (h2) / in terms of the public interface of the class, so they work without an (h2) / knowledge of the internal structure of instances. (h2) / TIP (h2) |
| 653 | — | Defining and Using an ABC (h3) |
| 657 | 9 | Example 13-7 shows the definition of the Tombola ABC. (h2) / Example 13-7. tombola.py: Tombola is an ABC with two abstract methods (h2) / and two concrete methods (h2) / To define an ABC, subclass abc.ABC. (h2) |
| 662 | 12 | ABC Syntax Details (h3) / Subclassing an ABC (h3) |
| 666 | — | A Virtual Subclass of an ABC (h3) |
| 668 | — | Example 13-11. tombolist.py: class TomboList is a virtual subclass of (h2) / Tombola (h2) / Tombolist is registered as a virtual subclass of Tombola. (h2) / Tombolist extends list. (h2) / Tombolist inherits its boolean behavior from list, and that returns (h2) / True if the list is not empty. (h2) |
| 669 | 15 | Usage of register in Practice (h3) |
| 670 | 16 | Structural typing with ABCs (h3) |
| 673 | — | could also check method signatures and other features, but I just don’ (h2) / it’s worthwhile. (h2) / Static protocols (h1) / NOTE (h2) / We will wrap up this chapter illustrating static protocols with two si (h2) / examples, and a discussion of numeric ABCs and protocols. Let’s start  (h2) |
| 675 | — | Runtime checkable static protocols (h3) |
| 678 | — | In this section I wanted to demonstrate that a runtime checkable proto (h2) / works with isinstance, but it turns out this is example not a particul (h2) / good use case of isinstance, as the sidebar “Duck typing is your (h2) / friend” explains. (h2) / TIP (h2) |
| 680 | — | Supporting a static protocol (h3) |
| 683 | 20 | Designing a static protocol (h3) |
| 684 | — | protocol. The code for that protocol is in Example 13-18 and its use i (h2) / demonstrated by tests in Example 13-19. (h2) / Example 13-18. randompick.py: definition of RandomPicker. (h2) / NOTE (h2) / Example 13-19. randompick_test.py: RandomPicker in use. (h2) |
| 686 | 21 | Extending a protocol (h3) |
| 687 | — | Protocol naming conventions (h3) / The numbers ABCs and numeric protocols (h3) |
| 692 | — | Chapter Summary (h1) |
| 693 | — | Further Reading (h1) |
| 702 | — | Chapter 14. Inheritance: For (h1) / Good or For Worse (h1) |
| 703 | — | What’s new in this chapter (h1) / Subclassing Built-In Types Is Tricky (h1) |
| 705 | — | methods. Example 14-2 is an example adapted from the PyPy (h2) / documentation. (h2) / Example 14-2. The __getitem__ of AnswerDict is bypassed by dict.update (h2) / AnswerDict.__getitem__ always returns 42, no matter what the (h2) / key. (h2) / ad is an AnswerDict loaded with the key-value pair ('a', (h2) |
| 707 | 1 | Multiple Inheritance and Method Resolution (h1) / Order (h1) |
| 716 | 4 | Multiple Inheritance in the Real World (h1) |
| 719 | — | Coping with Multiple Inheritance (h1) |
| 720 | — | 1. Distinguish Interface Inheritance from Implementation (h3) / Inheritance (h3) / 2. Make Interfaces Explicit with ABCs (h3) / 3. Use Mixins for Code Reuse (h3) |
| 721 | 5 | 4. Make Mixins Explicit by Naming (h3) / 5. An ABC May Also Be a Mixin; The Reverse Is Not True (h3) / 6. Don’t Subclass from More Than One Concrete Class (h3) / 7. Provide Aggregate Classes to Users (h3) |
| 722 | 6 | 8. “Favor Object Composition Over Class Inheritance.” (h3) |
| 723 | — | Tkinter: The Good, the Bad, and the Ugly (h3) |
| 724 | — | A Modern Example: Mixins in Django (h1) / Generic Views (h1) |
| 732 | — | Chapter Summary (h1) |
| 733 | — | Further Reading (h1) |
| 737 | — | Ruby offers an original take on multiple inheritance: it does not supp (h2) / it, but introduces mixins as a language feature. A Ruby class can (h2) / include a module in its body, so the methods defined in the module (h2) / become part of the class implementation. This is a “pure” form of (h2) / mixin, with no inheritance involved, and it’s clear that a Ruby mixin (h2) / has no influence on the type of the class where it’s used. This provid (h2) |
| 739 | 1 | Chapter 15. More About Type (h1) / Hints (h1) |
| 740 | — | What’s new in this chapter (h1) / Overloaded signatures (h1) |
| 742 | — | Max Overload (h3) |
| 744 | — | Example 15-2. (h2) / My Python implementation of max is about the same length as all those (h2) / typing imports and declarations. Thanks to duck typing, my code has no (h2) / isinstance checks, and provides the same error checking as those type (h2) / hints—but only at runtime, of course. (h2) / The double underscore prefix in some arguments is a convention used on (h2) |
| 747 | — | Takeaways from Overloading max (h3) / TypedDict (h1) |
| 755 | — | WARNING (h2) / Static type checking is unable to prevent errors with code that is inh (h2) / dynamic, such as json.loads(), which builds a Python objects of (h2) / different types at runtime. Example 15-10, Example 15-11, and (h2) / Example 15-12 demonstrate. (h2) / Example 15-10. demo_not_book.py: from_json returns an invalid (h2) |
| 758 | — | Type Casting (h1) |
| 761 | — | Reading Type Hints at Runtime (h1) / Problems with Annotations at Runtime (h3) |
| 765 | — | Dealing with the Problem (h3) / Implementing a generic class (h1) |
| 766 | — | is a concrete implementation. Now we’ll study a generic version of (h2) / LottoBlower used like this: (h2) / Example 15-14. generic_lotto_demo.py: using a generic lottery blower (h2) / class (h2) / To instantiate a generic class we give it a actual type parameter, lik (h2) / int here. (h2) |
| 767 | — | Upon instantiation of LottoBlower[int], Mypy flags the float. (h2) / When calling .load('ABC'), Mypy explains why a str won’t do: (h2) / str.__iter__ returns an Iterator[str], but (h2) / LottoBlower[int] requires an Iterator[int]. (h2) / Example 15-16 is the implementation. (h2) / Example 15-16. generic_lotto.py: a generic lottery blower class (h2) |
| 768 | 13 | Basic Jargon for Generic Types (h3) |
| 769 | 14 | Variance (h1) / An Invariant Dispenser (h3) |
| 770 | — | Beverage, Juice and OrangeJuice form a type hierarchy. (h2) / Simple TypeVar declaration. (h2) / BeverageDispenser is parameterized on the type of beverage. (h2) / install is a module-global function. Its type hint enforces the rule (h2) / that only a juice dispenser is acceptable. (h2) / Given the definitions in Example 15-17, the following code is legal: (h2) |
| 771 | — | A Covariant Dispenser (h3) |
| 772 | — | A Contravariant Trash Can (h3) |
| 773 | — | A type hierarchy for refuse: Refuse is the most general type, (h2) / Compostable is the most specific. (h2) / T_contra is a conventional name for a contravariant type variable. (h2) / TrashCan is contravariant on the type of refuse. (h2) / Given those definitions, these types of trash cans are acceptable: (h2) / The more general TrashCan[Refuse] is acceptable because it can take (h2) |
| 774 | — | Variance Review (h3) |
| 777 | — | Implementing a generic static protocol (h1) |
| 778 | — | Example 15-20. abs_demo.py: use of the generic SupportsAbs (h2) / protocol. (h2) / Defining __abs__ makes Vector2dconsistent-with (h2) / SupportsAbs. (h2) / Parameterizing SupportsAbs with float ensures… (h2) / …that Mypy accepts abs(v) as the first argument for (h2) |
| 781 | — | Chapter summary (h1) |
| 782 | — | Further Reading (h1) |
| 789 | m | e (h2) / m (h2) / e (h2) / n (h2) / t (h2) / e (h2) |
| 796 | — | for each false negative. (h2) / In the typeshed sample, type hints are strongly biased to raise false (h2) / alarms. I don’t know what causes this. It may be because it’s easier t (h2) / write type hints that are overly restrictive, either due to limitation (h2) / Python’s type system or due to our collective experience with (h2) / traditional nominally typed languages that provide less flexible APIs (h2) |
| 798 | 1 | Chapter 16. Operator (h1) / Overloading: Doing It Right (h1) |
| 799 | 2 | What’s new in this chapter (h1) / Operator Overloading 101 (h1) |
| 800 | — | Unary Operators (h1) |
| 804 | — | Overloading + for Vector Addition (h1) |
| 811 | — | Example 16-10. vector_v6.py: operator + methods added to vector_v5.py (h2) / (Example 12-16) (h2) / WARNING (h2) / At this point, we have safely overloaded the + operator by writing __a (h2) / and __radd__. We will now tackle another infix operator: *. (h2) / Overloading * for Scalar Multiplication (h1) |
| 812 | — | NOTE (h2) / Back to our scalar product, again we start with the simplest __mul__ a (h2) / __rmul__ methods that could possibly work: (h2) / Those methods do work, except when provided with incompatible operands (h2) / The scalar argument has to be a number that when multiplied by a float (h2) / produces another float (because our Vector class uses an array of floa (h2) |
| 813 | — | Example 16-11. vector_v7.py: operator * methods added (h2) / If scalar cannot be converted to float… (h2) / …return NotImplemented, to let Python try __rmul__ on the (h2) / scalar operand. (h2) / In this example, __rmul__ works fine by just performing self * (h2) / scalar, delegating to the __mul__ method. (h2) |
| 814 | 4 | Using @ as an infix operator (h1) |
| 815 | — | Wrapping-up arithmetic operators (h1) |
| 818 | — | ri (h2) / s (h2) / o (h2) / n (h2) / o (h2) / p (h2) |
| 819 | — | Rich Comparison Operators (h1) |
| 823 | — | NEW BEHAVIOR IN PYTHON 3 (h2) / Given these rules, let’s review and improve the behavior of the (h2) / Vector.__eq__ method, which was coded as follows in vector_v5.py (h2) / (Example 12-16): (h2) / That method produces the results in Example 16-13. (h2) |
| 827 | — | Augmented Assignment Operators (h1) |
| 833 | — | Chapter Summary (h1) |
| 834 | — | Further Reading (h1) |
| 841 | 1 | Chapter 17. Iterables, Iterators, (h1) / and Generators (h1) |
| 843 | — | What’s new in this chapter (h1) / A Sequence of Words (h1) |
| 845 | — | Why Sequences Are Iterable: The iter (h1) / Function (h1) |
| 847 | — | Iterables Versus Iterators (h1) |
| 850 | — | The Iterator ABC implements __iter__ by doing return self. (h2) / This allows an iterator to be used wherever an iterable is required. T (h2) / source code for abc.Iterator is in Example 17-3. (h2) / Example 17-3. abc.Iterator class; extracted from Lib/_collections_abc. (h2) |
| 851 | — | WARNING (h2) / The Lib/types.py module source code in Python 3.9 has a comment that (h2) / says: (h2) / In fact, that’s exactly what the __subclasshook__ method of the (h2) / abc.Iterator ABC does (see Example 17-3). (h2) / TIP (h2) |
| 853 | — | Sentence classes with __iter__ (h1) / Sentence Take #2: A Classic Iterator (h3) |
| 854 | — | We are doing it this way here just to make clear the crucial distincti (h2) / between an iterable and an iterator and how they are connected. (h2) / Example 17-4. sentence_iter.py: Sentence implemented using the Iterato (h2) / pattern (h2) / The __iter__ method is the only addition to the previous (h2) / Sentence implementation. This version has no __getitem__, to (h2) |
| 856 | 4 | Don’t make the iterable an iterator for itself (h3) |
| 857 | — | WARNING (h2) / Now that the classic Iterator pattern is properly demonstrated, we can (h2) / go. The next section presents a more idiomatic implementation of (h2) / Sentence. (h2) / Sentence Take #3: A Generator Function (h1) / A Pythonic implementation of the same functionality uses a generator, (h2) |
| 858 | 5 | How a Generator Works (h3) |
| 862 | — | Lazy sentences (h1) |
| 863 | — | Sentence Take #4: Lazy Generator (h3) |
| 864 | — | Sentence Take #5: Lazy Generator Expression (h3) |
| 866 | — | Generator Expressions: When to Use Them (h1) |
| 867 | — | Another Example: Arithmetic Progression (h1) / Generator (h1) |
| 871 | — | Arithmetic Progression with itertools (h3) |
| 872 | — | Generator Functions in the Standard Library (h1) |
| 875 | c | c (h2) / t (h2) / i (h2) / o (h2) / n (h2) / s (h2) |
| 876 | 11 | The next group are the mapping generators: they yield items computed f (h2) / each individual item in the input iterable—or iterables, in the case o (h2) / and starmap. (h2) / The generators in Table 17-2 yield one result per item in (h2) / the input iterables. If the input comes from more than one iterable, t (h2) / output stops as soon as the first input iterable is exhausted. (h2) |
| 878 | i | i (h2) / o (h2) / n (h2) / s (h2) / Example 17-15 demonstrates some uses of itertools.accumulate. (h2) / Example 17-15. itertools.accumulate generator function examples (h2) |
| 879 | — | Running sum. (h2) / Running minimum. (h2) / Running maximum. (h2) / Running product. (h2) / Factorials from 1! to 10!. (h2) / The remaining functions of Table 17-2 are shown in Example 17-16. (h2) |
| 882 | m | t (h2) / m (h2) / e (h2) / r (h2) / g (h2) / e (h2) |
| 883 | — | Example 17-17 shows the use of the itertools.chain and zip (h2) / generator functions and their siblings. Recall that the zip function i (h2) / named after the zip fastener or zipper (no relation with compression). (h2) / zip and itertools.zip_longest were introduced in “The Awesome (h2) / zip”. (h2) / Example 17-17. Merging generator function examples (h2) |
| 888 | — | u (h2) / t (h2) / p (h2) / u (h2) / t (h2) / i (h2) |
| 893 | — | u (h2) / n (h2) / c (h2) / t (h2) / i (h2) / o (h2) |
| 895 | — | Subgenerators with yield from (h1) |
| 897 | 12 | Reinventing chain. (h3) / Traversing a tree (h3) |
| 901 | — | This is the result of running step3/tree.py from Example 17-28: (h2) / You may already know where this is going, but I will stick to baby ste (h2) / one more time: let’s reach level 3 by adding yet another nested for lo (h2) / The rest of the program is unchanged, so Example 17-29 shows only the (h2) / sub_tree generator. (h2) / Example 17-29. sub_tree generator from tree/step4/tree.py. (h2) |
| 904 | — | Iterable Reducing Functions (h1) |
| 906 | d | d (h2) / i (h2) / t (h2) / e (h2) / r (h2) / a (h2) |
| 907 | — | The operation of all and any is exemplified in Example 17-32. (h2) / Example 17-32. Results of all and any for some sequences (h2) |
| 908 | — | A Closer Look at the iter Function (h1) |
| 910 | — | Case Study: Generators in a Database (h1) / Conversion Utility (h1) |
| 912 | — | Generators as Coroutines (h1) |
| 914 | xxx | Generic Iterable Types (h1) / XXX (h2) |
| 915 | 16 | Chapter Summary (h1) / Further Reading (h1) |
| 924 | 1 | Chapter 18. Context Managers (h1) / and else Blocks (h1) |
| 925 | — | What’s new in this chapter (h1) / Do This, Then That: else Blocks Beyond if (h1) |
| 928 | — | Context Managers and with Blocks (h1) |
| 934 | — | The contextlib Utilities (h1) |
| 936 | — | Using @contextmanager (h1) |
| 941 | 8 | Pattern Matching: a Case Study (h1) / Scheme Syntax (h3) |
| 942 | m | The Parser (h3) |
| 943 | — | An Expression Evaluator (h3) |
| 944 | — | The two arguments of evaluate are: (h2) / exp (h2) / numbers, symbols or lists returned by parse; (h2) / env (h2) / an envirnoment—a mapping of names to values. (h2) / When the interpreter makes the initial call to evaluate, env gets a di (h2) |
| 947 | — | OR-patterns (h3) |
| 950 | — | Chapter Summary (h1) / Further Reading (h1) |
| 954 | 1 | Chapter 19. Classic Coroutines (h1) |
| 956 | — | What’s new in this chapter (h1) |
| 957 | — | How Coroutines Evolved from Generators (h1) |
| 958 | — | Basic Behavior of a Generator Used as a (h1) / Coroutine (h1) |
| 963 | — | Example: Coroutine to Compute a Running (h1) / Average (h1) |
| 965 | 4 | Decorators for Coroutine Priming (h1) |
| 966 | — | The decorated generator function is replaced by this primer function (h2) / which, when invoked, returns the primed generator. (h2) / Call the decorated function to get a generator object. (h2) / Prime the generator. (h2) / Return it. (h2) / Example 19-6 shows the @coroutine decorator in use. Contrast with (h2) |
| 968 | — | Coroutine Termination and Exception (h1) / Handling (h1) |
| 972 | — | Returning a Value from a Coroutine (h1) |
| 975 | — | Using yield from (h1) |
| 978 | — | The coroaverager3.py script reads a dict with weights and heights from (h2) / girls and boys in an imaginary seventh grade class. For example, the k (h2) / 'boys;m' maps to the heights of 9 boys, in meters; 'girls;kg' are the (h2) / weights of 10 girls in kilograms. The script feeds the data for each g (h2) / into the averager coroutine we’ve seen before, and produces a report l (h2) / this one: (h2) |
| 979 | — | The code in Example 19-17 is certainly not the most straightforward (h2) / solution to the problem, but it serves to show yield from in action. T (h2) / example is inspired by the one given in What’s New in Python 3.3. (h2) / Example 19-17. coroaverager3.py: using yield from to drive averager an (h2) / report statistics (h2) |
| 980 | — | Same averager coroutine from Example 19-13. Here it is the (h2) / subgenerator. (h2) / Each value sent by the client code in main will be bound to term here. (h2) / The crucial terminating condition. Without it, a yield from calling (h2) / this coroutine will block forever. (h2) / The returned Result will be the value of the yield from (h2) |
| 983 | 7 | Pipelines of coroutines (h3) / The Meaning of yield from (h1) |
| 984 | 8 | Basic behavior of yield from (h3) |
| 988 | — | Exception handling in yield from (h3) |
| 992 | 10 | Use Case: Coroutines for Discrete Event (h1) / Simulation (h1) |
| 993 | — | About Discrete Event Simulations (h3) |
| 994 | 11 | The Taxi Fleet Simulation (h3) |
| 1003 | — | e. Send the time to the coroutine identified by the proc (h2) / attribute of the current_event. The coroutine will (h2) / yield the next_event. (h2) / f. Schedule next_event by adding it to the (h2) / self.events queue. (h2) / The complete Simulator class is Example 19-23. (h2) |
| 1006 | 16 | Generic Type Hints for Classic Coroutines (h1) |
| 1008 | 17 | Chapter Summary (h1) |
| 1009 | — | Further Reading (h1) |
| 1015 | — | o (h2) / g (h2) / r (h2) / a (h2) / m (h2) / m (h2) |
| 1020 | 1 | Chapter 20. Concurrency (h1) / Models in Python (h1) |
| 1021 | — | What’s new in this chapter (h1) |
| 1022 | — | A Bit of Jargon (h1) |
| 1023 | — | Processes, threads, and Python’s Infamous GIL (h3) |
| 1026 | 8 | A Concurrent Hello World (h1) / Spinner with threading (h3) |
| 1027 | — | Let’s review the spinner_thread.py script first. Example 20-1 lists th (h2) / two functions in the script, and Example 20-2 shows the rest. (h2) / Example 20-1. spinner_thread.py: the spin and slow functions. (h2) |
| 1030 | — | Spinner with multiprocessing (h3) |
| 1032 | — | Spinner with asyncio (h3) |
| 1035 | — | Called from a coroutine to schedule another coroutine to execute (h2) / eventually. This call does not suspend the current coroutine. It retur (h2) / Task instance, an object that wraps the coroutine object and provides (h2) / methods to control and query its state. (h2) / await coro() (h2) / Called from a coroutine to transfer control to the coroutine object (h2) |
| 1038 | — | WARNING (h2) / Supervisors Side-by-side (h1) / The line count of spinner_thread.py and spinner_async.py is nearly the (h2) / same. The supervisor functions are the heart of these examples. Let’s (h2) / compare them in detail. Example 20-8 lists only the supervisor from (h2) / Example 20-2. (h2) |
| 1040 | — | The Real Impact of the GIL (h1) |
| 1041 | 9 | Quick Quiz (h3) |
| 1045 | 16 | A Homegrown Process Pool (h1) |
| 1046 | — | The results are shown in three columns: (h2) / 1. the number to be checked; (h2) / 2. P if it’s a prime number, blank if not; (h2) / 3. elapsed time for checking the primality for that specific number. (h2) / In this example, the total time is approximately the sum of the times  (h2) / each check—but it is computed separately, as you can see in Example 20 (h2) |
| 1047 | — | The check function (below) returns a Result tuple with the boolean (h2) / value of the is_prime call and the elapsed time. (h2) / check(n) calls is_prime(n) and computes the elapsed time to (h2) / return a Result. (h2) / For each number in the sample, we call check and display the result. (h2) / Compute and display the total elapsed time. (h2) |
| 1048 | — | Understanding the Elapsed Times (h3) |
| 1049 | — | Code for the Multi-core Prime Checker (h3) |
| 1051 | 11 | A second SimpleQueue will collect the results. The values in the (h2) / queue will be tuples made of the number to be tested for primality, an (h2) / Result tuple. (h2) / This is similar to sequential.py. (h2) / worker gets a queue with the numbers to be checked, and another to (h2) / put results. (h2) |
| 1055 | 14 | Thread-based Non-solution (h3) / The Big Picture (h1) |
| 1056 | 16 | System Administration (h3) |
| 1057 | — | Data Science (h3) |
| 1058 | — | Server-side Web/Mobile Development (h3) |
| 1061 | 20 | WSGI Application servers (h3) |
| 1064 | — | Distributed task queues (h3) |
| 1066 | — | Chapter Summary (h1) |
| 1067 | — | Further Reading (h1) / Concurrency with threads and processes (h3) |
| 1069 | 25 | The GIL (h3) / Concurrency beyond the standard library (h3) |
| 1071 | 26 | Concurrency and scalability beyond Python (h3) |
| 1080 | 1 | Chapter 21. Concurrency with (h1) / Futures (h1) |
| 1081 | — | What’s new in this chapter (h1) / Concurrent Web Downloads (h1) |
| 1084 | 2 | A Sequential Download Script (h3) |
| 1086 | — | Downloading with concurrent.futures (h3) |
| 1089 | — | Where Are the Futures? (h3) |
| 1094 | — | Launching Processes with (h1) / concurrent.futures (h1) / Multi-core Prime Checker Redux (h3) |
| 1095 | — | multiprocessing. In Example 21-6 we solve the same problem in the (h2) / proc_pool.py program using a ProcessPoolExecutor. From the first (h2) / import to the main() call at the end, procs.py has 43 non-blank lines  (h2) / code, and proc_pool.py has 31—28% shorter. (h2) / Example 21-6. proc_pool.py: procs.py rewritten with (h2) / ProcessPoolExecutor (h2) |
| 1099 | — | Experimenting with Executor.map (h1) / Let’s investigate Executor.map`, now using a ThreadPoolExecutor (h2) / with three workers running five callables that output timestamped (h2) / messages. The code is in Example 21-8, the out put in Example 21-9. (h2) / Example 21-8. demo_executor_map.py: Simple demonstration of the map (h2) / method of ThreadPoolExecutor (h2) |
| 1102 | — | Downloads with Progress Display and Error (h1) / Handling (h1) |
| 1105 | — | TQDM is very easy to use, the simplest example appears in an animated  (h2) / in the project’s README.md. If you type the following code in the Pyth (h2) / console after installing the tqdm package, you’ll see an animated prog (h2) / bar were the comment is: (h2) |
| 1110 | — | Error Handling in the flags2 Examples (h3) |
| 1112 | — | with the concurrent versions coming up. Focus on how it reports progre (h2) / handles errors, and tallies downloads. (h2) / Example 21-15. flags2_sequential.py: the sequential implementation of (h2) / download_many (h2) / This Counter will tally the different download outcomes: (h2) / HTTPStatus.ok, HTTPStatus.not_found, or (h2) |
| 1113 | — | Using futures.as_completed (h3) |
| 1114 | — | futures.as_completed function we’ve already seen. Example 21-16 (h2) / is the full listing of flags2_threadpool.py. Only the download_many (h2) / function is implemented; the other functions are reused from (h2) / flags2_common.py and flags2_sequential.py. (h2) / Example 21-16. flags2_threadpool.py: full listing (h2) |
| 1118 | — | Chapter Summary (h1) / Further Reading (h1) |
| 1123 | 1 | Chapter 22. Asynchronous (h1) / Programming (h1) |
| 1124 | 2 | What’s New in this Chapter (h1) |
| 1125 | 3 | A few definitions (h1) |
| 1126 | 4 | In this chapter, we focus on native coroutines. (h2) / @ASYNCIO.COROUTINE HAS NO FUTURE (h2) / Example: Probing Domains (h1) / Imagine you are about to start a new blog on Python, and you plan to (h2) / register a domain using a Python keyword and the .DEV suffix—for (h2) / example: AWAIT.DEV. Example 22-1 is a script using asyncio to check (h2) |
| 1129 | — | Guido’s trick to read asynchronous code (h3) |
| 1130 | — | New concept: awaitable (h1) |
| 1131 | — | Downloading with asyncio and aiohttp (h1) |
| 1134 | — | The Secret of Native Coroutines: Humble Generators (h3) |
| 1137 | — | The all-or-nothing problem (h3) |
| 1138 | — | Asynchronous Context Managers (h1) |
| 1140 | — | NOTE (h2) / We’ll now enhance the asyncio flag download example with a progress (h2) / bar, which will lead us to explore a bit more of the asyncio API. (h2) / Enhancing the asyncio downloader (h1) / Recall from “Downloads with Progress Display and Error Handling” that (h2) / the flags2 set of examples share the same command-line interface, and  (h2) |
| 1141 | — | Using asyncio.as_completed and a semaphore (h3) |
| 1146 | 6 | That snippet guarantees that no more than concur_req instances of (h2) / get_flags coroutines will be active at any time. (h2) / Each of the Semaphore classes in the standard library has a (h2) / BoundedSemaphore subclass that enforces an additional constraint: (h2) / the internal counter can never become larger than the initial value wh (h2) / there are more .release() than .acquire() operations. (h2) |
| 1149 | — | Using an Executor to Avoid Blocking the Event Loop (h3) |
| 1152 | — | Making Multiple Requests for Each Download (h3) |
| 1153 | — | Example 22-9. flags3_asyncio.py: get_country coroutine (h2) / This coroutine returns a string with the country name—if all goes well (h2) / metadata will get a Python dict built from the JSON contents of the (h2) / response. (h2) / Get the country name or 'no name' if it is missing. (h2) / Now the modified download_one, which has only a few lines changed (h2) |
| 1155 | — | Writing asyncio Servers (h1) |
| 1158 | — | A FastAPI Web Service (h3) |
| 1163 | — | An asyncio TCP Server (h3) |
| 1168 | — | While the event loop is alive, a new instance of the finder coroutine  (h2) / be started for each client that connects to the server. In this way, m (h2) / clients can be handled concurrently by this simple server. This contin (h2) / until a KeyboardInterrupt occurs on the server or its process is kille (h2) / by the OS. (h2) / Now let’s see the top of tcp_mojifinder.py, with the finder coroutine. (h2) |
| 1171 | — | Asynchronous iteration and asynchronous (h1) / iterables (h1) |
| 1172 | — | Asynchronous Generator Functions (h3) |
| 1177 | — | Yield result. This is the line that makes multi_probe an (h2) / asynchronous generator. (h2) / NOTE (h2) / Given domainlib.py, we can demonstrate the use of the multi_probe (h2) / asynchronous generator in domaincheck.py: a script that takes a domain (h2) / suffix and searches for domais made from short Python keywords. Here i (h2) |
| 1178 | — | Thanks to domainlib, the code for domaincheck.py is straightforward. (h2) / Example 22-19. domaincheck.py: utility for probing domains using (h2) / domainlib (h2) / Generate keywords with length up to 4. (h2) / Generate domain names with the given suffix as TLD. (h2) / Format a header for the tabular output. (h2) |
| 1181 | — | Async Comprehensions and Async Generator (h3) / Expressions (h3) |
| 1183 | — | Using await in a list comprehension does the same job as (h2) / asyncio.gather. Back to the magic asynchronous console: (h2) / Note that I sorted the list of names to show that the results come out (h2) / order they were submitted, in both cases. (h2) / PEP 530 allows the use of async for and await in list comprehensions (h2) / as well as in dict and set comprehensions. For example, here is a dict (h2) |
| 1184 | — | Generic Asynchronous Types (h1) |
| 1185 | 13 | Async beyond asyncio: Curio (h1) |
| 1186 | — | else that the async/await keywords made possible. As a result, Curio (h2) / has a cleaner API and a simpler implementation, compared to asyncio. (h2) / Example 22-22 shows the blogdom.py script (Example 22-1) rewritten to (h2) / use Curio. (h2) / Example 22-22. blogdom.py: Example 22-1, now using Curio. (h2) / probe doesn’t need to get the event loop, because… (h2) |
| 1189 | 14 | How Async Works and How It Doesn’t (h1) / Running Circles Around Blocking Calls (h3) |
| 1194 | — | The Myth of I/O Bound Systems (h3) |
| 1195 | — | Avoiding CPU-bound Traps (h3) |
| 1196 | — | Chapter Summary (h1) |
| 1197 | — | Further Reading (h1) |
| 1204 | 1 | Chapter 23. Dynamic Attributes (h1) / and Properties (h1) |
| 1205 | — | What’s new in this chapter (h1) / Data Wrangling with Dynamic Attributes (h1) |
| 1206 | — | Example 23-1. Sample records from osconfeed.json; some field contents (h2) / abbreviated (h2) / Example 23-1 shows 4 of the 895 records in the JSON file. The entire (h2) / dataset is a single JSON object with the key "Schedule", and its value (h2) / another mapping with four keys: "conferences", "events", (h2) / "speakers", and "venues". Each of those four keys maps to a list of (h2) |
| 1208 | 4 | Exploring JSON-Like Data with Dynamic Attributes (h3) |
| 1212 | — | The Invalid Attribute Name Problem (h3) |
| 1214 | — | Flexible Object Creation with __new__ (h3) |
| 1216 | — | Computed Properties (h1) |
| 1217 | — | We will implement an Event class with venue and speakers (h2) / properties to return the linked data automatically—in other words, (h2) / “dereferencing” the serial number. Given an Event instance, this is th (h2) / desired behavior: (h2) / Example 23-7. (h2) / Given an Event instance… (h2) |
| 1218 | — | Step 1: Data-driven Attribute Creation (h3) |
| 1220 | — | Step 2: Property to Retrieve a Linked Record (h3) |
| 1222 | — | inspect will be used in load, listed in Example 23-13. (h2) / The __index private class attribute will eventually hold a reference t (h2) / the dict returned by load. (h2) / fetch is a staticmethod to make it explicit that its effect is always (h2) / exactly the same, no matter how it’s called. (h2) / Populate the Record.__index if needed. (h2) |
| 1224 | — | WARNING (h2) / If the Record class behaved more like a mapping, implementing a (h2) / dynamic __getitem__ instead of a dynamic __getattr__, there (h2) / would be no risk of bugs from overwriting or shadowing. A custom (h2) / mapping is probably the Pythonic way to implement Record. But if I too (h2) / that road, we’d not be studying the tricks and traps of dynamic attrib (h2) |
| 1225 | — | Step 3: Property Overriding an Existing Attribute (h3) |
| 1227 | 8 | Step 4: Bespoke Property Cache (h3) |
| 1228 | — | Step 5: Caching Properties with functools (h3) |
| 1231 | — | Using a Property for Attribute Validation (h1) / LineItem Take #1: Class for an Item in an Order (h3) |
| 1232 | 10 | LineItem Take #2: A Validating Property (h3) |
| 1234 | — | A Proper Look at Properties (h1) |
| 1236 | — | Properties Override Instance Attributes (h3) |
| 1239 | — | Property Documentation (h3) |
| 1240 | — | Example 23-26. Documentation for a property (h2) |
| 1241 | — | Coding a Property Factory (h1) |
| 1245 | — | Handling Attribute Deletion (h1) |
| 1246 | — | Essential Attributes and Functions for (h1) / Attribute Handling (h1) |
| 1247 | 12 | Special Attributes that Affect Attribute Handling (h3) / Built-In Functions for Attribute Handling (h3) |
| 1248 | — | Special Methods for Attribute Handling (h3) |
| 1251 | — | Chapter Summary (h1) |
| 1252 | — | Further Reading (h1) |
| 1259 | 1 | Chapter 24. Attribute (h1) / Descriptors (h1) |
| 1260 | — | What’s new in this chapter (h1) / Descriptor Example: Attribute Validation (h1) |
| 1261 | — | LineItem Take #3: A Simple Descriptor (h3) |
| 1264 | — | It’s important to realize that Quantity instances are class attributes (h2) / LineItem. This crucial point is highlighted by the mills and gizmos in (h2) / Figure 24-2. (h2) |
| 1270 | 4 | LineItem Take #4: Automatic Storage Attribute Names (h3) |
| 1272 | — | LineItem Take #5: A New Descriptor Type (h3) |
| 1275 | — | Overriding Versus Non-Overriding (h1) / Descriptors (h1) |
| 1276 | — | otherwise, it is a non-overriding descriptor. These terms will make se (h2) / we study descriptor behaviors in the next examples. (h2) / Observing the different descriptor categories requires a few classes,  (h2) / use the code in Example 24-8 as our testbed for the following sections (h2) / TIP (h2) / Example 24-8. descriptorkinds.py: simple classes for studying descript (h2) |
| 1277 | — | An overriding descriptor class with __get__ and __set__. (h2) / The print_args function is called by every descriptor method in this (h2) / example. (h2) / An overriding descriptor without a __get__ method. (h2) / No __set__ method here, so this is a non-overriding descriptor. (h2) / The managed class, using one instance of each of the descriptor classe (h2) |
| 1278 | — | Overriding Descriptors (h3) |
| 1279 | — | Overriding Descriptor Without __get__ (h3) |
| 1281 | — | Non-overriding Descriptor (h3) |
| 1282 | — | Overwriting a Descriptor in the Class (h3) |
| 1283 | — | Methods Are Descriptors (h1) |
| 1285 | — | Now let’s investigate the Text.reverse method. See Example 24-15. (h2) / Example 24-15. Experiments with a method (h2) / The repr of a Text instance looks like a Text constructor call that (h2) / would make an equal instance. (h2) / The reverse method returns the text spelled backward. (h2) / A method called on the class works as a function. (h2) |
| 1286 | — | Descriptor Usage Tips (h1) |
| 1289 | — | Descriptor docstring and Overriding Deletion (h1) |
| 1292 | — | Chapter Summary (h1) |
| 1293 | — | Further Reading (h1) |
| 1296 | — | distinguish local variables from attributes. My issue is with the use  (h2) / self in the def statement. But I got used to it. (h2) / Anyone who is unhappy about the explicit self in Python can feel a (h2) / lot better by considering the baffling semantics of the implicit this  (h2) / JavaScript. Guido had some good reasons to make self work as it (h2) / does, and he wrote about them in “Adding Support for User-Defined (h2) |
| 1297 | 1 | Chapter 25. Class (h1) / Metaprogramming (h1) |
| 1298 | 2 | What’s new in this chapter (h1) |
| 1299 | — | Classes as Objects (h1) |
| 1300 | — | type: The Built-in Class Factory (h1) |
| 1302 | — | A Class Factory Function (h1) |
| 1303 | 3 | Example 25-1. Testing record_factory, a simple class factory (h2) / Factory can be called like namedtuple: class name, followed by (h2) / attribute names separated by spaces in a single strings. (h2) / Nice repr. (h2) / Instances are iterable, so they can be conveniently unpacked on (h2) / assignment… (h2) |
| 1304 | — | User can provide field names as a single string or an iterable of stri (h2) / Accept arguments like the first two of collections.namedtuple; (h2) / return a type—i.e. a class—that behaves like a tuple. (h2) / Build a tuple of attribute names, this will be the __slots__ attribute (h2) / of the new class. (h2) |
| 1306 | — | Introducing __init_subclass__ (h1) |
| 1308 | — | The constructors are used for validation during instantiation and when (h2) / attribute is set directly on an instance: (h2) / CHECKED SUBCLASSES AND STATIC TYPE (h2) / CHECKING (h2) / Now let’s look at the implementation of checkedlib.py. The first class (h2) / is the Field descriptor: (h2) |
| 1309 | 6 | Recall that since Python 3.9, the Callable type for annotations is the (h2) / ABC in collections.abc, and not the deprecated (h2) / typing.Callable. (h2) / This is a minimal Callable type hint; the constructor parameter (h2) / type and return type are Any, so we can omit them. (h2) / For runtime checking, we use the callable built-in. The test against (h2) |
| 1313 | — | collections.namedtuple API does: to reduce the chance of name (h2) / clashes with user-defined field names. (h2) / Example 25-6. initsub/checkedlib.py: remaining methods of the Checked (h2) / class. (h2) / Intercept all attempts to set an instance attribute. This is needed to (h2) / prevent setting an unknown attribute. (h2) |
| 1314 | 8 | Why __init_subclass__ cannot configure __slots__ (h3) |
| 1315 | 9 | Enhancing Classes with a Class Decorator (h1) |
| 1318 | — | Note that the _fields function does double duty in checkeddeco.py. It  (h2) / used as a regular function in the first line of the checked decorator, (h2) / will also be injected as a class method of the decorated class. (h2) / Example 25-9. checkeddeco.py: the methods to be injected in the decora (h2) / class. (h2) |
| 1319 | 10 | What Happens When: Import Time Versus (h1) / Runtime (h1) |
| 1320 | 11 | Evaluation Time Experiments (h3) |
| 1321 | — | This is a class builder to implement… (h2) / __init_subclass__. (h2) / Define a function to be added to the subclass in the assignment below. (h2) / A class decorator. (h2) / Function to be added to the decorated class. (h2) / Return the class received as argument. (h2) |
| 1323 | — | Apply decorator. (h2) / Subclass Builder to trigger its __init_subclass__. (h2) / Instantiate descriptor. (h2) / This will only be called if the module is run as the main program. (h2) / The print calls in evaldemo.py show a # prefix. If you open the consol (h2) / again and import evaldemo.py, this is the output: (h2) |
| 1326 | 12 | Metaclasses 101 (h1) |
| 1330 | — | The important takeaway here is that metaclasses are subclasses of type (h2) / and that’s what makes them work as class factories. A metaclass can (h2) |
| 1331 | — | How a Metaclass Customizes a Class (h3) |
| 1332 | 13 | A Nice Metaclass Example (h3) |
| 1334 | — | To create a new metaclass, inherit from type. (h2) / __new__ works as a class method, but the class is a metaclass, so I li (h2) / to name the first argument meta_cls (mcs is a common alternative). (h2) / The remaining three arguments are the same as the three-argument (h2) / signature for calling type() directly to create a class. (h2) / defaults will hold a mapping of attribute names and their default (h2) |
| 1335 | — | Metaclass Evaluation Time Experiment (h3) |
| 1336 | — | This is a variation of “Evaluation Time Experiments”, adding a metacla (h2) / the mix. The builderlib.py module is the same as before, but the main  (h2) / is now evaldemo_meta.py, listed in Example 25-16. (h2) / Example 25-16. evaldemo_meta.py: experimenting with a metaclass. (h2) / Import MetaKlass. (h2) / Declare Klass as subclass of Builder and instance of MetaKlass. (h2) |
| 1338 | — | TIP (h2) / Example 25-18. metalib.py: the MetaKlass (h2) / __prepare__ should be declared as a class method. It is not an (h2) / instance method because the class under construction does not exist ye (h2) |
| 1340 | — | Example 25-19. Console experiment with evaldemo_meta.py. (h2) / The lines before this are the result of importing builderlib.py and (h2) / metalib.py. (h2) / Python invokes __prepare__ to start processing a class statement. (h2) / Before parsing the class body, Python adds the __module__ and (h2) / __qualname__ entries to the namespace of the class under (h2) |
| 1342 | — | A Metaclass solution for Checked (h1) |
| 1346 | — | Compute storage_name from the name argument. (h2) / Implement __get__… (h2) / Using getattr and the storage_name. (h2) / __set__ now uses setattr to set or update the managed attribute. (h2) / Next is the code for the metaclass that drives this example. (h2) / Example 25-22. metaclass/checkedlib.py: the CheckedMeta metaclass. (h2) |
| 1348 | — | 2. Removed __init_subclass__. Its job is now done by (h2) / CheckedMeta.__new__. (h2) / 3. Removed __setattr__. It became redundant because adding (h2) / __slots__ to the user defined class prevents setting undeclared (h2) / attributes. (h2) / Example 25-23 is a complete listing of the final version of Checked. (h2) |
| 1349 | 14 | Metaclasses in the Real world (h1) / Modern Features Simplify or Replace Metaclasses (h3) |
| 1350 | — | Metaclasses are Stable Language Features (h3) / A Class Can Only Have One Metaclass (h3) |
| 1351 | 15 | Metaclasses Should be Implementation Details (h3) |
| 1352 | — | A Metaclass Hack with __prepare__ (h1) |
| 1354 | — | Wrapping up (h1) |
| 1357 | — | Chapter Summary (h1) |
| 1358 | — | Further Reading (h1) |

## Pages without extractable text (need OCR / are blank)

1, 5, 20, 40, 43, 51, 55, 70, 71, 74, 75, 90, 111, 112, 113, 125, 126, 127, 181, 182, 186, 191, 195, 272, 273, 274, 291, 298, 360, 416, 508, 524, 533, 625, 650, 656, 660, 667, 697, 708, 715, 717, 727, 729, 780, 783, 784, 785, 786, 787, 788, 816, 817, 820, 821, 822, 874, 877, 881, 886, 887, 892, 905, 996, 1014, 1060, 1062, 1136, 1190, 1191, 1192, 1193, 1290, 1344
