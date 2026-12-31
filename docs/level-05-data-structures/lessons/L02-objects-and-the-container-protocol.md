# Objects, inheritance and copying: the protocol a container must honour

Chapter 2 of Goodrich is a chapter about software design. This lesson is not. It takes the same chapter and asks the question a data-structure level has to ask: **which parts of Python's object model are load-bearing when you build a container, and what do they cost?**

Three answers, each measured below. A container is only a container because the interpreter calls particular methods on it — `len`, `iter`, `in`, `[]`, `==`, `hash` — and getting one of them wrong produces a silently wrong structure rather than an error. Inheritance decides which implementation of those methods runs. And every instance carries a namespace, which on a large structure is the difference between 88 and 128 bytes per node.

The design vocabulary still matters, because it names the boundary this level works on:

> "Each class presents to the outside world a concise and consistent view of the objects that are instances of this class" (GTG p. 57)

and the goals that motivates — robustness, adaptability, reusability (GTG p. 57) — are the reason a structure exposes `append` and hides its head pointer. This lesson takes encapsulation as a given and spends its budget on mechanism and cost.

## A class is a protocol, and `len()` proves it

> "A class serves as the primary means for abstraction in object-oriented programming." (GTG p. 69)

The abstraction is not a metaphor: Python's syntax dispatches to specially named methods, and the book is explicit that "the top-level `len` function relies on a call to a specially named `len` method of that class" (GTG p. 76). What is easy to miss is how much the interpreter derives from the few methods you do define.

```console
$ python3 docs/level-05-data-structures/probes/L02-protocol.py
== __len__ drives len(), bool() and truthiness
len(bag): 3 | bool(bag): True | bool(Bag([])): False
no __iter__, yet the for-loop works: a b c

== membership without __contains__ iterates
   __getitem__(0)    __getitem__(1) result: True

== __len__ must return an int
len(BadLen()) -> TypeError 'float' object cannot be interpreted as an integer
```

Four behaviours from one method pair. `__len__` supplies `len()`, supplies `bool()`, and therefore supplies truthiness — an empty container is false without any `__bool__` existing. And with only `__getitem__`, iteration works: the `for` loop falls back to calling `__getitem__(0)`, `__getitem__(1)`, … until `IndexError`. The trace shows membership stopping at index 1, because `"b"` was found at index 1 and iteration did not continue to the end.

That fallback is why the book can define a `Range` class with just `__len__` and `__getitem__` and still have it work in a `for` loop. It is also why a container that defines both `__iter__` and `__getitem__` must keep them consistent — the fallback hides an inconsistency until someone iterates a structure whose `__getitem__` skips.

The exception rule is stated plainly: "if a particular special method is not implemented in a user-defined class, the standard syntax that relies upon that method will raise an exception" (GTG p. 76). The converse is the interesting half — a wrong return type is worse than a missing method, because `len(BadLen())` fails inside the interpreter with a message that never mentions your class.

## Overloading, `NotImplemented`, and in-place operators

> "By default, the + operator is undefined for a new class." (GTG p. 74)

and it becomes defined by implementing specially named methods — "a technique known as operator overloading" (GTG p. 74), tabulated across the book's Table 2.1 as `a + b` → `__add__`, `v in a` → `__contains__`, `a[k]` → `__getitem__` and so on (GTG p. 75). The table is the checklist every structure in this level implements.

Three behaviours in it decide whether arithmetic on your structure behaves:

```console
== __add__, __radd__, __iadd__
   __add__ called
a + b: Money(350)
   __radd__ called 0 + a: Money(100)
unsupported a + 5:    __add__ called -> TypeError unsupported operand type(s) for +: 'Money' and 'int'
   __iadd__ called
after alias += Money(50): Money(150) | same object: True
```

- `0 + a` reaches `__radd__` because `int.__add__` cannot handle a `Money`, so Python offers the right operand a chance. Without `__radd__`, that expression raises.
- `a + 5` calls `__add__` and then raises — because the method returned `NotImplemented`, the interpreter converted the failed dispatch into the standard `TypeError`. Returning `NotImplemented` instead of raising is what keeps the reflected operation possible.
- `alias += Money(50)` mutated the object and returned `self`, so `original`, which is the same object, also reads 150. Had `__iadd__` been absent, `+=` would have fallen back to `__add__` and **rebound** `alias` to a new object, leaving `original` at 100.

That last distinction is the same one L01 measured for lists. For a mutable container it decides whether `a += b` is an in-place update or an alias-breaking rebind, and it is a common source of "why did my structure change / not change".

## `__eq__` quietly takes `__hash__` away

```console
== __eq__ silently removes __hash__
Point.__hash__ is None: True
hash(Point(1,2)) -> TypeError unhashable type: 'Point'
in a set: TypeError unhashable type: 'Point'
reinstated hash: True | set size: 1
```

Defining `__eq__` sets `__hash__` to `None` at class-creation time unless you define `__hash__` too. This is correct, not punitive: equal objects must hash equally, and the interpreter cannot invent a hash consistent with an equality you just redefined. The consequence for this level is direct — **any structure used as a dict key or set member must define both**, which is why L18's map implementation spends a paragraph on it and why a mutable node type must not be hashable at all.

`__repr__` and `__str__` have a comparable fallback with less risk:

```console
== repr, str and the fallback between them
repr(Silent()): Silent() | str(Silent()): Silent() (fell back to __repr__)
str(Chatty()): chatty | repr(Chatty()): Silent()
```

`str` falls back to `__repr__`, never the other way. A container with a debugging-friendly `__repr__` and no `__str__` behaves sensibly in f-strings and in the interpreter.

## Inheritance is a lookup order

> "In object-oriented programming, the mechanism for a modular and hierarchical organization is a technique known as inheritance." (GTG p. 82)

Hierarchy is the mental picture; a linearised list is the implementation. Python resolves methods along the C3 linearisation, and printing it makes cooperative `super()` predictable rather than magical:

```console
== the MRO decides which method wins
MRO: ['Both', 'Tagged', 'Cached', 'Node', 'object']
Both().describe(): Both(Tagged(Cached(Node)))
super() inside Both goes to: Tagged
```

`Both(Tagged, Cached)` reaches `Tagged` first, and each `super()` call continues **along the MRO**, not up to "the parent" — which is why the chain runs `Both → Tagged → Cached → Node` and each layer wraps the next. A structure that inherits from a mapping and a sequence gets one merged order, and knowing it is how you predict which `__getitem__` you actually get.

Abstract base classes add a second meaning to `isinstance` that changes how containers are checked:

```console
== isinstance follows the MRO, and ABCs check structure
Both() is a Node: True | both bases: True
a plain class registered as Sequence?  False
after Sequence.register(Deck):        True
but issubclass(Deck, list): False
MutableSequence gave append/remove/__contains__ for free: [1, 2, 3, 4] | 3 in real: True
```

`Sequence.register(Deck)` makes `isinstance` true **without any inheritance**, which is how `collections.abc` lets duck-typed containers pass type checks. And `MutableSequence` is the opposite deal: inherit it, implement five methods, and receive `append`, `remove`, `__contains__`, `index` and `count` for free. Both mechanisms appear in later lessons — registration when a structure must satisfy an interface it cannot inherit, and the ABC when the mixin methods are exactly the ones you would have written.

## Namespaces: the instance dict is where the memory goes

> "A namespace is an abstraction that manages all of the identifiers that are defined in a particular scope" (GTG p. 96)

and for objects there are two: "the instance namespace, which manages attributes specific to an individual object" (GTG p. 96), plus a class namespace for everything shared.

```console
== attributes an instance does not have cost a class lookup
c.__dict__ before any lookup: {'name': 'prod'} | vars(c): {'name': 'prod'}
c.retries: 3 | 'retries' in c.__dict__: False
after c.retries = 5 -> c.__dict__: {'name': 'prod', 'retries': 5} | class value intact: 3
namespace types: instance dict | class mappingproxy
```

Reading `c.retries` found the class attribute and did not create an instance entry; assigning it did. That asymmetry is the whole of "shared default" versus "per-instance override", and it is why a mutable class attribute used as a default is a bug generator across instances.

The cost of that namespace is the part the book does not dwell on, and it is significant for a structure with a million nodes:

```console
== __slots__ versus a per-instance dict
instance size, dict: 56 | slots: 48
instance __dict__ size: 288 | slots has no __dict__: True
with __dict__: 200000 instances, peak 25.6 MB, 128 bytes each
with __slots__: 200000 instances, peak 17.6 MB, 88 bytes each

== slots refuse attributes nobody declared
s.z = 3 -> AttributeError 'WithSlots' object has no attribute 'z'
```

A two-attribute instance costs **128 bytes** with a dict and **88** with `__slots__` — a 31% saving on every node in a linked structure, measured on 200,000 instances rather than asserted. The price is the flexibility the previous two sections depended on: no new attributes, no instance namespace.

## Copying: shallow, deep, and why the difference is a graph question

> "we consider the task of making a copy of an object, rather than an alias" (GTG p. 101)

and the distinction between the two copies is about how far the duplication reaches: "In a deep copy, the new copy references its own copies of those objects referenced by the original version." (GTG p. 102)

```console
== shallow copy shares the elements
warmtones: [['red', 'crimson'], ['orange']] | palette: [['red', 'crimson'], ['orange'], ['brown']]
same outer object: False | same inner object: True

== deepcopy copies the graph, and keeps sharing inside it
deep copy shares with the original: False | but preserves sharing inside the copy: True
cycle copied: True | and is not the original: True
```

Three results worth keeping. The shallow copy diverged when a **new row** was appended and did not diverge when an existing row was mutated — it shares elements but not structure. The deep copy preserved *internal* sharing (`deep["a"] is deep["b"]`) while cutting all ties to the original, because `deepcopy` memoises what it has already copied; that memo is also what lets it survive a cycle instead of recursing forever.

Both behaviours are overridable, which matters for structures with internal invariants:

```console
== the hooks a class can define
   __copy__ used    __deepcopy__ used
copy.copy: Box([1, 2]) | copy.deepcopy: Box([1, 2])
```

And copying is not free, which is the reason the book recommends a copy constructor or a purpose-built `clone` on large structures:

```console
== what a copy costs
shallow copy of 20000 rows: 99.8 us
deep copy of 20000 rows:    21.1 ms  (211x slower)
```

The exact microsecond figure moves run to run; the ratio does not. A deep copy of a container of 20,000 small rows allocates 20,000 new objects and visits each one, which is why "just copy it before mutating" is a design decision rather than a one-liner.

## The `range` story, which is this level's thesis in one page

The book ends the class-definition section with its own `Range` class, justified by what Python 2's `range` cost:

> "That was an unnecessarily expensive step, in terms of both time and memory usage." (GTG p. 80)

`range(10000000)` used to build a ten-million-element list to support a loop that needed one element at a time. The 3.x replacement is lazy, and the book's own class reproduces it with `__len__`, `__getitem__` and arithmetic — no list, no per-element storage.

That is L01's generator result, this lesson's protocol result, and L05's array discussion pointing at the same conclusion: **the interface you expose decides whether the implementation may be lazy**, and laziness is the largest single lever on memory in this level.

## Divergences from the 2013 text

| The book (2013) | Python 3.11.2 here |
| --- | --- |
| No `dataclasses`, no `__slots__` discussion in this chapter | `@dataclass` generates `__init__`/`__eq__`/`__repr__` and removes `__hash__` by default — the same rule measured above, applied automatically |
| ABCs used by inheritance | `Sequence.register(Deck)` shows structural registration, which the chapter's examples do not use |
| Instance sizes not given | 56 bytes for an empty-dict instance, 288 for a two-attribute dict, 128 versus 88 bytes per instance measured at 200,000 |

## Limits of this lesson

- **Design principles are named, not taught.** Robustness, adaptability and reusability (GTG p. 57) are quoted to justify encapsulation; the chapter's software-development section is not summarised, because this level is about structures and their costs.
- **`__slots__` is measured but not recommended universally.** It is the right tool for a million fixed-shape nodes and the wrong one for anything that needs per-instance flexibility; L10's linked-list nodes are the case where the trade-off is made explicitly.
- **Deep-copy internals beyond the memo are not read.** `copy.deepcopy`'s dispatch table, `__reduce_ex__` and pickling are out of scope.
- **Timings are single-machine observations** (Python 3.11.2, this sandbox). Ratios are the durable part; absolute microseconds are not.
- **Multiple inheritance is limited to one diamond.** Cooperative `super()` with unrelated mixins and metaclass conflicts are not explored here.

## Connections

- **L01** established that names are references; this lesson turned that into copy semantics and the `+=` question.
- **L07** measures `list` operations; the protocol found here (`__len__`, `__getitem__`, `__contains__`) is what those operations dispatch to.
- **L10** builds linked nodes and takes the `__slots__` trade explicitly, at 88 versus 128 bytes per node.
- **L18–L19** depend on the `__eq__`/`__hash__` pair measured above; the `1 == 1.0 == True` collapse from L01 is the same rule seen from the other side.
- **L31** benchmarks containers by timing the methods this lesson showed how to define.

## Questions this lesson should let you answer

1. Which four behaviours come from implementing only `__len__` and `__getitem__`?
2. Why is returning `NotImplemented` different from raising `TypeError`?
3. When does `a += b` mutate, and when does it rebind?
4. Why does defining `__eq__` remove `__hash__`, and what must a dict-friendly class define?
5. In `Both(Tagged, Cached)`, which class does `super()` reach first, and why is that not simply "the parent"?
6. What does `Sequence.register(Deck)` change, and what does it not?
7. What exactly does a shallow copy share with its original, and what does a deep copy preserve internally?
8. Why does `__slots__` save 40 bytes per instance here, and what does it forbid?

## Exercises

1. Implement a `Bag` with `__len__` and `__getitem__` only, iterate it, then add `__iter__` and confirm the fallback is no longer used (print inside `__getitem__`).
2. Make `len()` raise by returning a float, then fix it, and record both messages.
3. Write a class with `__add__` returning `NotImplemented` and one that raises `TypeError` directly; compare what `unsupported + obj` does in each case.
4. Demonstrate `+=` mutating versus rebinding, using a class with and without `__iadd__`.
5. Define `__eq__` without `__hash__`, try to use the object as a dict key, then reinstate `__hash__` and use it.
6. Build the three-class diamond from this lesson and print `__mro__`; then remove one `super()` call and explain the output.
7. Register a duck-typed class with `Sequence` and check `isinstance` before and after; then explain why `issubclass(Deck, list)` is still false.
8. Measure instance size and total memory for 200,000 instances with and without `__slots__`, and compute the percentage saved.
9. Reproduce the shallow-versus-deep difference with a two-level nested list, appending to the outer and mutating the inner.
10. Deep-copy a structure containing a cycle and show that the copy's cycle points at the copy.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Encapsulation's promise | GTG p. 57 | "Each class presents to the outside world a concise and consistent view of the objects that are instances of this class" |
| Correctness as a goal | GTG p. 57 | "Every good programmer wants to develop software that is correct" |
| Class as abstraction | GTG p. 69 | "A class serves as the primary means for abstraction in object-oriented programming." |
| `+` is undefined by default | GTG p. 74 | "By default, the + operator is undefined for a new class." |
| Overloading by special method | GTG p. 74 | "the author of a class may provide a definition using a technique known as operator overloading" |
| The special-method table | GTG p. 75 | "Table 2.1: Overloaded operations, implemented with Python's special methods." |
| `len` dispatches to `__len__` | GTG p. 76 | "the top-level len function relies on a call to a specially named" |
| Missing methods raise | GTG p. 76 | "if a particular special method is not implemented in a user-defined class, the standard syntax that relies upon that method will raise an exception" |
| Why `range` was replaced | GTG p. 80 | "That was an unnecessarily expensive step, in terms of both time and memory usage." |
| Inheritance defined | GTG p. 82 | "In object-oriented programming, the mechanism for a modular and hierarchical organization is a technique known as inheritance." |
| Namespace defined | GTG p. 96 | "A namespace is an abstraction that manages all of the identifiers that are defined in a particular scope" |
| Instance namespace | GTG p. 96 | "the instance namespace, which manages attributes specific to an individual object" |
| Copy versus alias | GTG p. 101 | "we consider the task of making a copy of an object, rather than an alias" |
| Deep copy defined | GTG p. 102 | "In a deep copy, the new copy references its own copies of those objects referenced by the original version." |

All fourteen quotes are verified against the PDF's own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The three transcripts come from `docs/level-05-data-structures/probes/L02-protocol.py`, `L02-inheritance.py` and `L02-copying.py`, committed with this lesson and re-runnable; the interleaved `__radd__ called 0 + a:` line is one print's `end=" "` meeting the next print, not a formatting slip.
