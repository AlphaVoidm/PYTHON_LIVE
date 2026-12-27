# B2 — *Fluent Python*, Second Edition (Luciano Ramalho) — Early Release local copy

**Pilot analysis (Round 13, Module 01→02 boundary).** Inspection levels:
L0 ✅ (Early Release status verified) · L1 ⚠️ partial (no TOC pages in local
front matter; chapter openings located by scan) · L2 ✅ · L3 ✅ (Ch.6) · L4 ❌.
See [`INSPECTION_STATUS.md`](INSPECTION_STATUS.md).

## Bibliographic identity (copy of record)

- Author: Luciano Ramalho. Publisher: O'Reilly Media.
- **Approved edition:** *Fluent Python* 2nd ed. final (Apr 2022,
  ISBN 9781492056355). **Local copy:** Early Release chunks
  (`Fluent.Python.2nd.Edition/`, 10 × 139 PDF pp.); front matter: ©2021,
  "Fourth release 2020-08-20 / Fifth release 2020-11-05", preface warns it
  "has not been updated from the First Edition" — **pre-final text**.
  Chapter 6 carries the notice "This will be the 6th chapter of the final
  book" (global PDF p.324). Every B2 claim below is therefore *Early-Release
  evidence*, to be re-verified against the final edition before lesson use
  (user decision on B2 edition still open).
- Page citations below are **global PDF pages of the local chunks**
  (chunk3 local p. + 278), not print pagination — print pages were not
  extracted and are not guessed.
- Intended audience per preface (global PDF p.8–9): "practicing Python
  programmers"; "If you are just learning Python, this book is going to be
  hard to follow." B2 is a depth/mechanism source for us, never a
  beginner-narrative source.

## Inspection record (this analysis)

| Sections | Local-copy pages | Depth |
|---|---|---|
| Front matter scan (structure, audience) | global PDF pp.1–20 | Scanned (L1-partial) |
| Ch.1 "The Python Data Model" | global PDF pp.21–47 | Inspected (skim-level for pilot; not L3) |
| Ch.3 "Dictionaries and Sets", opening incl. "What is Hashable" | global PDF pp.141–169 (section at p.150) | Inspected (targeted) |
| Ch.6 "Object References, Mutability, and Recycling" | global PDF pp.324–359 (§§: Variables Are Not Boxes; Identity, Equality, and Aliases; Choosing Between == and is; The Relative Immutability of Tuples; Copies Are Shallow by Default; Deep and Shallow Copies; Function Parameters as References; Mutable Types as Parameter Defaults; Defensive Programming; del and Garbage Collection; Tricks Python Plays with Immutables; Chapter Summary; soapboxes) | Read in full; **analyzed (L3)** |

Chapter-opening scan also located Ch.2 (chunk1), Ch.4 "Text Versus Bytes"
(chunk2 local p.63), Ch.5 "Data Class Builders" (chunk2 local p.127),
Ch.7 "Functions as First-Class Objects" (chunk3 local p.83) — headings only,
**not inspected**.

## Chapter 6 analysis (the boundary core)

Theme stated by the author (global PDF p.325): "the distinction between
objects and their names. A name is not the object; a name is a separate
thing." Written-up section by section:

1. **Variables Are Not Boxes (PDF pp.326–328).** "Let's start by unlearning
   that a variable is like a box" — box metaphor credited to hindering
   understanding (Lynn Stein, MIT 1997); replacement metaphor: **sticky
   notes / labels**. Example 6-1 (`a=[1,2,3]; b=a; a.append(4)` → `b` shows
   appended list) presented as inexplicable under boxes, trivial under
   labels. Precise verb choice taught: variable *is assigned to* an object;
   preferred term **bind** (assignment binds the name to the RHS object).
   Example 6-2 *proves* RHS-first evaluation: `y = Gizmo() * 10` raises
   TypeError after the object is created; `y` does not exist in `dir()` —
   objects exist before names bind to them. TIP: "read the right-hand side
   first… Just forget about the boxes."
2. **Identity, Equality, and Aliases (PDF pp.329–331).** Alias defined
   (two variables, one object); `is`/`id()` as identity tests; equal-but-
   distinct replica (`alex` vs `charles` dicts) separates `==` (value)
   from `is` (identity). Language Reference quoted: identity never changes
   after creation; `id()` meaning implementation-dependent.
3. **Choosing Between == and is (PDF pp.331–333).** `==` compares values
   (via `__eq__`); `is` compares identity; legitimate `is` uses: `None`
   checks, sentinels. **Warning (boxed):** "Checking for None is the only
   common use case for the is operator. Most other uses I see while
   reviewing code are wrong. If you are not sure, use ==."
4. **The Relative Immutability of Tuples (PDF pp.333–334).** Tuple fixes
   the *identities* of items, not their values; `t1=(1,2,[30,40])` changes
   when the inner list is appended to; explicitly linked to why some
   tuples are unhashable. "A copy is an equal object with a different ID."
5. **Copies Are Shallow by Default (PDF pp.334–337).** `list(l1)`, `l1[:]`
   duplicate the outer container, share inner objects; Example 6-6/6-7
   shows inner-list surprise vs tuple-slot `+=` rebinding — the `+=`
   asymmetry (in-place for list, rebind for tuple) demonstrated, with
   Online Python Tutor figures.
6. **Deep and Shallow Copies (PDF pp.338–339).** `copy.copy`/`deepcopy`;
   identity of shared `passengers` list as the test; cyclic references
   handled by `deepcopy`; "too deep" caution (external resources,
   singletons must not be copied); `__copy__`/`__deepcopy__` hooks.
7. **Function Parameters as References (PDF pp.340–341)** — *deferred
   destination for us (functions module)*: call by sharing; parameter =
   alias of argument; `f(a,b)` with `a+=b` mutates lists, not ints/tuples.
8. **Mutable Defaults (PDF pp.341–344)** — *deferred*: HauntedBus example;
   defaults evaluated once at definition, stored on the function object
   (`__defaults__` inspected); `None`-sentinel pattern.
9. **Defensive Programming (PDF pp.344–346)** — *deferred (API design)*:
   TwilightBus aliasing a caller's list violates least astonishment; copy
   arguments you intend to own; copy cost acknowledged honestly.
10. **del and Garbage Collection (PDF pp.347–350)** — *advanced/optional*:
    `del` deletes references, not objects; CPython refcounting + generational
    cycle GC; `weakref.finalize` demonstration; implementation-dependence
    stated (Language Reference quote).
11. **Tricks Python Plays with Immutables (PDF pp.350–352)** — explicitly
    **optional** ("not really important… may not apply to other
    implementations"): `tuple(t) is t`, `t[:] is t`, frozenset.copy() cheat,
    string/int interning; boxed "Never depend on str or int interning!
    Always use == instead of is…"
12. **Chapter Summary (PDF pp.353–354)** — canonical restatements: identity/
    type/value triad; only value may change; simple assignment does not
    copy; `+=` rebinds immutables, may mutate mutables in place; rebinding
    ≠ changing the previously bound object; parameters are aliases;
    frozenset immune to the tuple problem because elements must be hashable
    and "the value of hashable objects cannot ever change, by definition."

## Ch.1 / Ch.3 targeted evidence (inspected, not L3)

- **Ch.1 (PDF pp.21–47):** data model = special-method protocol; operators
  dispatch to methods (`__getitem__`, `__len__`, `__add__`…). Boundary use:
  the *mechanism* behind "operator meaning depends on operand type"
  (B7's rule) — a deferred **why**, not M01 teaching material.
- **Ch.3 "What is Hashable" (global PDF p.150):** adapted Glossary
  definition — hash code never changes during lifetime, `__eq__` contract;
  tuples hashable iff all items are; frozenset always hashable. This is
  the named destination that gives M01's immutability lesson its
  consequence (dict keys/set members) — deferred to the collections module.

## Author's particular strengths

1. **Mechanism-grade precision:** RHS-first *proved* by side-effect +
   `dir()` (Ex. 6-2), not asserted; identity defined against the Language
   Reference with implementation-dependence flagged.
2. **Calibrated `is` guidance:** legitimate uses enumerated, misuse warned
   against in a box — professional judgement, not just semantics.
3. **Graduated depth with honest labelling:** optional trivia section
   labelled optional; GC section implementation-scoped; footnotes carry
   the caveats (tuple-copy surprise, `__class__` "pure evil").
4. **Consequence-chaining:** immutability → hashability → frozenset safety
   stated as definitions, not analogies (Summary).

## Limitations / outdated material

- Early Release text (see identity note) — final-edition wording may differ;
  chapter numbering confirmed only for Ch.6 ("6th chapter of the final book").
- Beginner-hostile by design (audience warning, PDF p.9): assumes classes,
  `__init__`, `__eq__` before explaining identity — unusable as a first
  narrative for M01 learners without heavy scaffolding.
- `id()` values shown are illustrative addresses from the author's machine;
  the book says so implicitly via the implementation-dependence discussion.

## Contribution beyond the other pilot sources

B2 is the **only** pilot source that defines identity/equality/aliasing
precisely, *proves* binding order, demonstrates `+=` asymmetry, and states
the hashability consequence of immutability. It is also the only one that
warns against `is` misuse and interning dependence. Conversely it
contributes **no** beginner sequencing: its Ch.6 sits inside Part II
(Data Structures) after dicts/sets and text/bytes — as a *reference
owner* for deferred M01 concepts (hashing, copying-depth, call-by-sharing),
not as M01's teaching order.

## Prerequisites / relationships (as the author presents them)

Ch.6 assumes Ch.1 (data model/special methods), Ch.2–3 (sequences,
dicts/sets incl. hashing), Ch.4 (str/bytes immutables). Within Ch.6:
labels → aliases → identity/equality → relative immutability → copying →
parameters/defaults → lifetime (`del`/GC) → interning tricks. For our
curriculum this maps to: labels+aliasing+identity (M01, scaffolded) →
copying (introduced M01, deepened with lists) → hashing (collections
module) → call-by-sharing & mutable defaults (functions module) → GC/del
mechanism (advanced/optional).
