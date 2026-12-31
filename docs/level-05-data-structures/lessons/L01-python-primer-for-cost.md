# The Python these books assume, read for cost

Level 05 starts where Goodrich, Tamassia and Goldwasser start: with a Python primer. This is not a language tutorial — levels 01 to 03 already did that — and it is not a re-reading of the primer for its own sake. It is the primer read for the one question the rest of this level asks: **what does this cost, and why?**

The answer to that question lives almost entirely in the object model. Every structure in the following thirty lessons is a container of references to objects, and every complexity claim about it is a claim about how many references you touch and how far apart they sit in memory. That is why the chapter's opening pages, which read like beginner material, are the load-bearing ones.

> "Each identifier is implicitly associated with the memory address of the object to which it refers." (GTG p. 5)

Everything here is Python 3.11.2 on 64-bit CPython, the same interpreter the book's 2013 examples are being translated into. Where 3.11 disagrees with the 2013 text — and it does, twice, in ways that matter — the disagreement is recorded rather than smoothed over.

## Names are not boxes

The book's first figure is an identifier pointing at an object, and it is careful about what assignment means: a name is bound to an object, not filled with a copy of its value. Aliasing follows directly.

> "A programmer can establish an alias by assigning a second identifier to an existing object." (GTG p. 5)

Two aliases are two names for one object, so a mutation through either is visible through both — and rebinding one name does not touch the object at all:

```console
$ python3 docs/level-05-data-structures/probes/L01-references.py
== names are references
a after b.append(4): [1, 2, 3, 4] | same object: True | id equal: True
after rebinding b = b + [5]: a: [1, 2, 3, 4] | b: [1, 2, 3, 4, 5] | same object: False
```

`b.append(4)` reached the object both names pointed at; `b = b + [5]` built a **new** list and rebound `b`, leaving `a` on the old one. The book states the second half of that explicitly — "that does not affect the aliased object, rather it breaks the alias" (GTG p. 5) — and it is the sentence that explains why `+=` and `+` are not interchangeable on a mutable container, a trap this level meets again when lists are used as nodes.

This is not an abstraction. It decides the behaviour of every container built out of references:

```console
$ python3 docs/level-05-data-structures/probes/L01-containers.py
== the same objects reachable twice
rows built by repetition: [[99, 0, 0], [99, 0, 0]] | shared row: True
rows built by comprehension: [[99, 0, 0], [0, 0, 0]] | shared row: False

== copy depth
shallow sees the change: [[1, 2, 3]] | deep does not: [[1, 2]]
```

`[[0] * 3] * 2` is two pointers to one row, so mutating "one" row mutates both. The comprehension builds two objects and therefore two rows. And a shallow copy copies the outer list of pointers but not the objects they point at, which is why the shallow copy followed the later `append` while the deep copy did not. Chapter 2 of the book covers copying properly; it is previewed here because every structure in this level is built the same way.

## Identity, equality, and two caches that lie to you

Objects have identity and value, and Python offers an operator for each: `is` for identity, `==` for value. The book introduces classes as the basis of all data types (GTG p. 4), and integers are a class like any other, so identity questions about them are answerable — and surprising.

```console
== identity vs equality
1 == 1.0: True | 1 is 1.0: False
256 cached: True
257 cached: True
small int cache bounds: -6:False  -5:True  0:True  256:True  257:False
```

Line two and line three contradict each other if read naively: `x = 256; y = 256` and `x = 257; y = 257` both report `True`, yet the boundary table reports `257:False`. Neither result is wrong. CPython keeps a cache of small integers from −5 to 256, so those are genuinely shared objects; but in a single code object, two identical **literals** can also be folded into one constant, whatever their size. The table avoids the fold by building each value at runtime with `int(str(v))`, and only then does the real boundary appear: −5 through 256 are shared, −6 and 257 are not.

The practical rule survives both effects: use `==` for values, `is` only for singletons (`None`, `True`, `False`) and for identity checks you actually mean. CPython 3.11 enforces this advice by warning at compile time:

```console
$ python3 docs/level-05-data-structures/probes/L01-references.py 2>&1 | head -2
...L01-references.py:15: SyntaxWarning: "is" with a literal. Did you mean "=="?
```

Strings have their own version of the same illusion. Literals that look identical are the same object because they are compile-time constants; strings built at runtime are not, unless interned:

```console
== string interning
literal literals: True
built at runtime: False
interned on request: True
```

## Immutable, mutable, and what makes a key a key

The book draws the line that the whole level depends on: "A class is immutable if each object of that class has a fixed value upon instantiation that cannot subsequently be changed" (GTG p. 7), and its Table 1.2 marks `bool`, `int`, `float`, `str`, `tuple` and `frozenset` immutable, with `list`, `set` and `dict` mutable.

Mutability is what makes an object usable as a dictionary key or set member, because a container indexes by hash and hash must not change while the object is stored:

```console
== hashability
hash((1,2)): -3550055125485641917
hash([1,2]) -> TypeError unhashable type: 'list'

== hashability is recursive
hash((1, [2])) -> TypeError unhashable type: 'list'
tuple as dict key: ok
d[[1]] = ... -> TypeError unhashable type: 'list'
```

Note the middle case: a tuple is immutable, but a tuple *containing* a list is not hashable, because hashing recurses into the contents. "Immutable" is a property of the whole object graph, not of the outermost type.

And when equality and hash agree, containers merge keys you thought were distinct:

```console
== equality and hash decide membership
dict with 1, 1.0, True: {1: 'bool'} | it kept 1 key
1 in weird: True | 1.0 in weird: True | True in weird: True
hash(1) == hash(1.0) == hash(True): True
```

Three dict literals, one key, because `1 == 1.0 == True` and their hashes match. This is the same mechanism that will make open addressing and chaining work in L19 — and the same mechanism that silently collapses a key type you did not expect.

## Iterables, iterators, and the protocol a for-loop hides

The chapter separates two ideas that beginners merge, and the separation is what makes laziness possible:

> "An iterator is an object that manages an iteration through a series of values." (GTG p. 39)

and, crucially, "an instance of a list is an iterable, but not itself an iterator" (GTG p. 39). A list can produce an iterator; it is not one. Calling `next()` on it is an error, not a shortcut:

```console
== iterable vs iterator
next(data) -> TypeError 'list' object is not an iterator
iter(data): list_iterator | next: 1 2
iter(i) is i: True
```

`iter(i) is i` is the formal test: an iterator returns itself from `iter`. The `for` loop is nothing more than this protocol with the exception handled:

```console
== the for-loop protocol, by hand
consumed 1; consumed 2; consumed 4; consumed 8; done
```

Every structure in this level will be asked to supply `__iter__` (be iterable) and sometimes `__next__` (be an iterator). The difference decides whether traversing it twice works.

## Generators, views and comprehensions

A generator is the cheapest way to be an iterator: "A generator is implemented with a syntax that is very similar to a function, but instead of returning values, a `yield` statement is executed to indicate each element of the series" (GTG p. 40). Its cost is the point — the generator holds one element at a time, so memory stops scaling with `n`:

```console
== laziness, measured
list comprehension peak: 40.4 MB
generator peak: 0.001 MB, sum = 333332833333500000
getsizeof(generator): 200
```

Same computation, same answer, 40.4 MB against 1 KB, because `tracemalloc` was watching the whole list exist at once. The dictionary's `keys()`, `values()` and `items()` get the same treatment in the book: "None of these methods produces an explicit list of results." (GTG p. 40) They return views, and views are live:

```console
== views are live
before: ['apples', 'pears'] [3, 1] | type: dict_keys
after mutating the dict: ['apples', 'pears', 'plums'] [3, 1, 7]
```

The view was taken before `plums` was added and shows it afterwards, because it reads the dict rather than a snapshot.

Comprehensions are the readable form of the same loop — "The evaluation of the comprehension is logically equivalent to the following traditional control structure" (GTG p. 43) — with one distinction that matters for cost: a comprehension with brackets builds the whole thing, a comprehension with parentheses does not.

```console
== comprehension flavours
list: [0, 1, 4, 9, 16]
set: {0, 1, 4, 9, 16}
dict: {0: 0, 1: 1, 2: 4, 3: 9, 4: 16}
generator: <generator object <genexpr> at 0x...>
types: list set dict generator
```

## Scopes, namespaces, and the one place Python is unhelpful

> "The process of determining the value associated with an identifier is known as name resolution." (GTG p. 46)

The book's model is a search outward from the innermost scope: "the most locally enclosing scope is searched for a given name", and "If not found there, the next outer scope is searched, and so on." (GTG p. 47). A namespace is "its own dictionary" mapping names to objects (GTG p. 46). That model predicts almost everything, including the one error message that confuses everyone the first time:

```console
== scopes
reads_global: global
rebinds_locally: local | global still: global
declares_global: changed | global now: changed
before_assignment -> UnboundLocalError cannot access local variable 'x' where it is not associated with a value
undefined -> NameError name 'undefined_name' is not defined
```

`before_assignment()` prints the global `x` and then assigns to `x`, and fails on the **print**. Assignment anywhere in a function makes the name local for the whole function, so the earlier read has nothing to read. Python 3.11's message says exactly that ("cannot access local variable ... where it is not associated with a value"); the 2013 text could not have quoted it, because the wording came later.

Closures need one keyword to escape the same rule:

```console
== closures and nonlocal
closure cells: [0]
bump three times: 1 2 3
freevars: ('n',) | varnames: ()
```

The counter's state lives in a closure cell, visible in `co_freevars` and in `__closure__`, and `nonlocal` is what lets the inner function write to it.

Class bodies add a scope that does not behave like the others, which is worth seeing once because it produces a `NameError` in code that looks correct:

```console
== the class-body scope quirk
Box.doubled: [2, 4, 6] | Box2.bad: NameError: name 'size' is not defined
```

A comprehension inside a class body gets its iterable from the class scope but cannot see other class-level names inside its own expression, because comprehensions introduce a function scope that skips the class namespace. `[v * 2 for v in values]` works; `[size for _ in range(3)]` does not.

Functions are values here, not only definitions — "first-class objects are instances of a type that can be assigned to an identifier, passed as a parameter, or returned by a function" (GTG p. 47) — which is why `sorted(key=...)`, and every comparator this level writes, can be built from ordinary functions.

## The cost lens: everything is eight bytes and a pointer

Now the reason this primer is lesson one. A Python list holds **pointers**, not objects, and `sys.getsizeof` reports the shallow size of the container only:

```console
== pointers per element
empty list: 56 | 100-element list: 856 | per slot: 8.0
array('q', 1000): 8320 | per item: 8.256 | itemsize: 8
list of 1000 distinct ints: 8856
bytearray(1000): 1057

== shallow size vs real memory
list slots: 8856 | one int: 36 | slots + ints: 44856
empty array: 80 | 1000 via bytes: 8600 | 1000 appended: 8320 | itemsize: 8
list of 1000 small ints: 8056  (slots only; the int is shared)
```

Read the two blocks together and the arithmetic of every later lesson appears:

- a list slot is **8 bytes** on this platform — one pointer — so an empty list is 56 bytes of bookkeeping and a 100-element list is 856;
- the 1000-element list of *distinct* large integers reports 8856 bytes, which is slots only; each integer object adds 36 bytes, for a real 44,856;
- the same 1000 small integers report **8056**, because they are the shared cached objects and no per-element object exists at all;
- `array('q')` pays 8 bytes per element with **no pointers and no objects** — the `8.256` overhead falls to exactly `itemsize` once you allocate from bytes instead of growing by `append`.

That last contrast is the entire argument of L05 through L09 in miniature: contiguous storage of values versus scattered storage of references. The complexity of every operation in this level is a story about which of those two layouts the operation respects.

## Where the interpreter disagrees with the book

Two divergences, both measured above rather than assumed:

| The 2013 text says | Python 3.11.2 here |
| --- | --- |
| "33 specially reserved words" (GTG p. 4) | **35** in `keyword.kwlist`, plus 3 soft keywords: `_`, `case`, `match` |
| `UnboundLocalError` with the older generic wording | names the variable and says it is not associated with a value |

`async` and `await` became reserved words in Python 3.7, and `match`/`case` arrived as *soft* keywords in 3.10 — reserved only in a `match` statement, which is why `keyword.kwlist` and `keyword.softkwlist` disagree. The book's count was right for its interpreter.

Sizes are the other quiet divergence: 56-byte empty lists, 36-byte large integers and 8-byte slots are 64-bit CPython 3.11 numbers. Any number in this lesson is a measurement on this machine, not a constant of the language.

## Limits of this lesson

- **No interpreter internals by reading.** Everything above is measured through `sys`, `keyword`, `tracemalloc` and `id`; the CPython C source is not opened, and PyPy or a 32-bit build would report different numbers for every size in the last section.
- **The primer's I/O, exception and module sections are covered by use, not by lesson.** Files and exceptions belong to the data-loading work of level 04; modules are imported as needed.
- **`id` values are not reproducible** and are therefore never printed here — the probe compares identity instead of dumping addresses.
- **This lesson does not teach Python.** If names, functions or loops are new, this level will be unreadable and level 01 is the prerequisite.

## Connections

- **L02** turns the object model into the class protocol a container must honour — `__len__`, `__iter__`, `__getitem__`, `__eq__`, `__hash__`.
- **L05** shows what a real array is, and why the 8-byte slot is both the list's virtue and its cost.
- **L19** builds hash tables, where the `1 == 1.0 == True` collapse stops being trivia and becomes the load factor's worst case.
- **L27** returns to pointers, per-edge, when graph representations are measured for memory.

## Questions this lesson should let you answer

1. Why does `b = b + [5]` leave `a` untouched while `b.append(5)` does not?
2. Why is `x = 257; y = 257; x is y` sometimes `True`, and why is that not the small-integer cache?
3. Why is a tuple containing a list unhashable when the tuple itself is immutable?
4. What does `iter(i) is i` tell you about an object?
5. Why does a function that prints a name and then assigns to it fail on the print?
6. Why can a comprehension inside a class body see `values` but not `size`?
7. What does `sys.getsizeof([...])` leave out, and by how much in the measured case?

## Exercises

1. Reproduce the alias demonstration and then make the rebinding version share the object with `b[:] = ...` instead of `b = b + ...`. Explain the difference.
2. Find the exact boundary of CPython's small-integer cache on this machine by testing −6 to 257 with values built at runtime.
3. Show that a literal-folded 257 is the same object as another literal 257, and that a runtime-built 257 is not.
4. Make a dictionary with keys `1`, `1.0` and `True` and explain the resulting size.
5. Interning: produce a string at runtime, intern it, and show identity with a literal both before and after.
6. Time `sum()` over a list and over a generator for n = 10⁶ and record both the time and the `tracemalloc` peak. Explain why the faster one is not automatically the better one.
7. Build a two-row matrix with `*` and with a comprehension, mutate one cell, and show the difference.
8. Trigger `UnboundLocalError` and then fix it twice: with `global` and by passing the value as a parameter.
9. Write a closure counter with `nonlocal` and print `co_freevars` and `__closure__`.
10. Measure the real cost of a 1000-element list of distinct integers versus an `array('q')` of the same values, counting objects as well as slots.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Classes underlie all types | GTG p. 4 | "Python is an object-oriented language and classes form the basis for all data types." |
| Reserved-word count | GTG p. 4 | "there are 33 specially reserved words that cannot be used as identifiers" |
| Names hold addresses | GTG p. 5 | "Each identifier is implicitly associated with the memory address of the object to which it refers." |
| Aliasing | GTG p. 5 | "A programmer can establish an alias by assigning a second identifier to an existing object." |
| Mutation through an alias | GTG p. 5 | "changes enacted through one alias will be apparent when using the other alias" |
| Rebinding breaks the alias | GTG p. 5 | "that does not affect the aliased object, rather it breaks the alias" |
| Immutability defined | GTG p. 7 | "A class is immutable if each object of that class has a fixed value upon instantiation that cannot subsequently be changed." |
| Iterator defined | GTG p. 39 | "An iterator is an object that manages an iteration through a series of values." |
| List is iterable, not iterator | GTG p. 39 | "an instance of a list is an iterable, but not itself an iterator" |
| Views, not lists | GTG p. 40 | "None of these methods produces an explicit list of results." |
| Generator syntax | GTG p. 40 | "A generator is implemented with a syntax that is very similar to a function" |
| Comprehension equivalence | GTG p. 43 | "The evaluation of the comprehension is logically equivalent to the following traditional control structure" |
| Name resolution | GTG p. 46 | "The process of determining the value associated with an identifier is known as name resolution." |
| Namespace as dictionary | GTG p. 46 | "Python implements a namespace with its own dictionary" |
| Search outward | GTG p. 47 | "the most locally enclosing scope is searched for a given name" |
| Continue outward | GTG p. 47 | "If not found there, the next outer scope is searched, and so on." |
| First-class objects | GTG p. 47 | "first-class objects are instances of a type that can be assigned to an identifier, passed as a parameter, or returned by a function." |

All sixteen quotes are verified against the PDF's own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The three transcripts come from `docs/level-05-data-structures/probes/L01-references.py`, `L01-scopes.py` and `L01-containers.py`, which are committed with this lesson and re-runnable; the `SyntaxWarning` lines the first one prints on stderr are part of the point and are quoted rather than suppressed.
