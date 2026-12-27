# Knowledge Map — Module 01 → 02 Boundary (Pilot Slice)

**Status:** P1 pilot artifact (Round 13, 2026-12-27) — boundary slice only,
built exclusively from inspected evidence
([`INSPECTION_STATUS.md`](book-analysis/INSPECTION_STATUS.md)).
**Companion artifacts:** per-book analyses in [`docs/book-analysis/`](book-analysis/) ·
[`SOURCE_TO_CONCEPT_MATRIX.md`](sources/SOURCE_TO_CONCEPT_MATRIX.md) (chapter-verified contributions) ·
audit baseline [`CONTENT_AUDIT.md`](reviews/CONTENT_AUDIT.md).
**No lesson text was changed to produce this map.** Coverage statuses below
describe the *current* lessons (per the Round 10 audit) against the concepts
the sources actually teach — the gap list is the pilot's main output.

Mastery levels refer to Directive Part 5.3 (1 Recognition · 2 Understanding ·
3 Mechanistic understanding · 4 Application · 5 Analysis · 6 Professional
competence). "Depth" uses the approved standards §4 vocabulary (foundational ·
intermediate practical · advanced conceptual · professional engineering ·
specialized implementation). Coverage statuses use standards §3 taxonomy:
**Fully taught · Introduced · Deferred (named destination) · Optional
advanced · Not applicable (justified) · Missing; investigation required.**
Mentioning ≠ teaching throughout.

## Boundary definition

Module 01 (`foundations`, 3 lessons: running programs · names & objects ·
mutable vs immutable) ends where *values and their types* begin in earnest.
The boundary slice therefore covers: execution/evaluation/errors (inside
M01), the name–object model and mutability (M01 core), and the first
type-system concepts (numbers, strings-as-values, `None`, conversions) that
M02 must open with. Concepts whose natural home is later (scope, parameters,
hashing, GC, special methods) are mapped as **explicit deferrals**, which is
what the Round 10 audit found missing.

## Concept inventory

### A. Execution cluster (M01, Lesson 1.1 territory)

| ID | Concept | One-line content | Mastery | Depth | Coverage now |
|----|---------|------------------|---------|-------|--------------|
| K1 | Program & sequential execution | A script is executed statement-by-statement, top to bottom; execution ends when statements run out; an unhandled error stops the run | 3 | Foundational | Fully taught |
| K2 | Expression evaluation | Every expression evaluates/reduces to exactly one value; evaluation proceeds inside-out by precedence; step traces show intermediate values | 4 | Foundational→intermediate | Fully taught (trace technique can be strengthened — see §Gaps) |
| K3 | Statement vs expression | Assignment is a statement (binds, returns nothing usable); a bare expression evaluates a value that is then discarded; they are not interchangeable | 4 | Intermediate practical | Fully taught |
| K4 | Output & the evaluation driver (REPL vs script) | `print()` displays a value; REPL echoes expression values, scripts do not; same language, two drivers | 3 | Foundational | Fully taught |
| K5 | Errors & traceback reading | SyntaxError (parse-time, caret at fault) vs runtime exceptions (NameError/TypeError/ValueError…); read: location → code line → exception name → explanation; errors are normal debugging input | 4 | Intermediate practical | Fully taught |
| K6 | Compile-then-run mechanism (bytecode, PVM) | Source is compiled to bytecode, then interpreted instruction-by-instruction; the "line-by-line" model is a simplification of this | 2 | Foundational (mental model only) | Introduced; mechanism depth **Missing** (see G6) |

### B. Names & objects cluster (M01, Lesson 1.2 territory)

| ID | Concept | One-line content | Mastery | Depth | Coverage now |
|----|---------|------------------|---------|-------|--------------|
| K7 | Objects & values; type belongs to values | Objects exist independently of names; every value belongs to exactly one type; the type is a property of the object, never of the name | 3 | Foundational | Fully taught |
| K8 | Name binding & assignment | Assignment evaluates the right-hand side **first**, then binds the name to the resulting object; rebinding a name does not modify the previously bound object; simple assignment copies no object | 4 | Intermediate practical | Fully taught |
| K9 | Names are labels, not boxes | The container/box model is false for Python: names refer to objects; one object may carry many names; "variables store values" is shorthand that breaks under aliasing | 4 | Intermediate practical | Fully taught |
| K10 | Aliasing | Two or more names bound to one mutable object: mutation through any alias is visible through all | 5 | Intermediate practical | Fully taught |
| K11 | Identity vs equality | `is` compares identity (same object); `==` compares value (equal-valued distinct objects exist); `id()` exposes identity for debugging; equal ≠ same, same ⇒ equal for built-in value semantics | 5 | Intermediate practical | Fully taught |
| K12 | Dynamic typing of names | A name may be rebound to objects of different types in succession; type errors are runtime events, not compile declarations | 3 | Foundational→intermediate | Fully taught |

### C. Mutability cluster (M01, Lesson 1.3 territory)

| ID | Concept | One-line content | Mastery | Depth | Coverage now |
|----|---------|------------------|---------|-------|--------------|
| K13 | Mutable vs immutable types | Some types' objects can be changed in place (list, dict, set); others cannot (int, float, str, bool, tuple-as-container); immutability is a property of the type's objects | 4 | Intermediate practical | Fully taught |
| K14 | Mutation vs rebinding | Changing an object's contents (visible to all aliases) vs binding a name to a different object (visible only through that name); conflating them is the central beginner bug class of M01 | 5 | Intermediate practical | Fully taught |
| K15 | Augmented assignment (`+=`) asymmetry | `+=` mutates mutable operands in place but rebinds for immutable operands; on a list slot holding a tuple it rebinds the slot, on a list it extends the same object | 4 | Intermediate practical | Fully taught (core rule: list/int/str, Lesson 1.3 + Lab 1.3a); tuple-slot case = Optional advanced (B2 Ex. 6-6), formalised with sequences |
| K16 | Copying objects | Assignment never copies; a copy is an equal object with a different identity; shallow copies duplicate the outer container and share inner objects; deep copies duplicate reachable structure | 4 | Intermediate practical | **Fully taught (shallow)** in 1.3 (`list(x)`/`x.copy()`, Lab 1.3b, debugging procedure); deep copy deferred to collections (destination named in 1.3). *Corrected in validation — Round 10 audit's "pointer unfulfilled" was inaccurate* |
| K17 | Hashability as immutability's consequence | Hashable = usable as dict key/set member; requires hash code stable for the object's lifetime + consistent with equality; tuples hashable iff all items are; frozenset always | 3 | Intermediate practical | **Missing in lessons, deferral unstated** (audit G1). Destination: collections (dict/set) module |
| K18 | `is` discipline & singletons | `is`/`is not` reserved for singletons (`None`, sentinels); never for value comparison (interning makes `is` on strings/small ints *sometimes* true — implementation detail, never to be depended on) | 4 | Intermediate practical | Introduced; explicit rule recommended (B2 boxed warning) |
| K28 | Relative immutability of tuples | A tuple's *contents' identities* never change, but a contained mutable object's value can; hence a tuple's value can change and may be unhashable | 3 | Advanced conceptual (note-level in M01) | Optional advanced note at M01; full treatment with tuples/hashability |

### D. Type-system frontier (M02 opening)

| ID | Concept | One-line content | Mastery | Depth | Coverage now |
|----|---------|------------------|---------|-------|--------------|
| K19 | Core value types taxonomy | int, float, str, bool, NoneType (and containers introduced by use); each literal/value has exactly one type; `type(x)` inspects it | 3 | Foundational | Introduced (M01 uses them before formal taxonomy) |
| K20 | Numbers: int & float | Integers are arbitrary-precision (no overflow); floats are binary approximations (0.1+0.2 ≠ 0.3 exactly); `/` yields float, `//` floors to int; float contagion in mixed arithmetic | 4 | Intermediate practical | Introduced (division rules in M01; representation surprise **Missing** — G7) |
| K21 | Strings as immutable sequences | A str is an immutable sequence of characters: indexing/slicing read, concatenation/replication create new strings, item assignment is impossible | 3 | Foundational→intermediate | Introduced; full treatment is M02's first topic |
| K22 | `None` | The singleton "no value" object: one instance only, test with `is None`; placeholder/sentinel uses; functions without explicit `return` yield it (return semantics belong to functions module) | 3 | Foundational | Introduced |
| K23 | Explicit conversions | `int()`, `float()`, `str()` build **new** objects of the target type from a value (truncation, parsing, formatting rules); rebinding the name to the conversion result is the standard idiom | 4 | Intermediate practical | Introduced (M01 experiments); formalised in M02 |

### E. Explicit deferrals (named destinations — the audit's main repair)

| ID | Concept | Home module (destination) | Pilot source owner |
|----|---------|---------------------------|--------------------|
| K24 | Scope & namespaces depth (local/global/enclosing, LEGB) | Functions / modules | B5 Ch.9 §9.4, Ch.10 §10.7 (TOC-level only — **not inspected**) |
| K25 | Parameters as aliases (call by sharing); mutable-default trap; defensive copying of arguments | Functions / API design | B2 Ch.6 (inspected, L3) |
| K26 | Object lifetime: `del`, reachability, garbage collection/refcounting | Advanced / implementation awareness | B2 Ch.6 (inspected, L3) — Optional advanced |
| K27 | Operator dispatch & special methods (why `+` behaves per type) | OOP / data-model module | B2 Ch.1 (inspected, skim) |
| K29 | Bytecode/PVM mechanism detail | Implementation-awareness interlude (optional) | Blocked: B9 provenance hold (G6) |

## Dependency graph (boundary slice)

```
K6 compile-then-run (simplified model) ──supports──► K1 sequential execution
K2 evaluation ──► K3 statement/expression ──► K5 errors (syntax vs runtime)
K2 ──► K4 REPL/script drivers
K19 value types (light) ──► K2 (operators act on typed values)
K7 objects/types ──► K8 binding ──► K9 labels-not-boxes ──► K10 aliasing
K8 ──► K12 dynamic typing          K10 ──► K14 mutation vs rebinding
K11 identity/equality ──► K18 `is` discipline     K13 mutability ──► K14
K13 ──► K15 `+=` asymmetry ──► K16 copying (needs K10+K11)
K13 ──► K17 hashability (deferred: collections) ──► K28 tuple nuance
K20 numbers ──► K23 conversions        K21 strings ──► K13 (first immutable sequence, fully worked)
K22 None ──► K18 (singleton rule)      K23 ──► K8 (rebind-to-conversion idiom)
Deferred branches: K8+K10 ──► K25 parameters;  K9 ──► K24 scope; K10+K16 ──► K26 lifetime; K2 ──► K27 special methods
```

Prerequisite rule enforced by the graph: nothing in C uses a term before B
defines it; K16 (copying) is the first concept that *requires* K10+K11+K13
together. Validation finding: the existing lessons already honour this —
1.2's forward pointer ("Lesson 1.3 shows how to make an actual copy") is
fulfilled inside 1.3 after K11/K13 are established there, so the pointer
stands; P2 only names the deep-copy destination explicitly.

## Cross-source disagreements found (and pilot resolutions)

1. **Box vs label (K9).** B7 teaches boxes (printed pp.9–10); B5 §4.3 and
   B2 Ch.6 teach labels and refute boxes experimentally. **Resolution:
   labels.** B7's experiment-free analogy loses to B5/B2's runnable
   counter-examples. B1's association language is compatible but develops
   nothing. *Source-selection consequence: B7 boxes language must never
   be adapted; B7 remains usable for evaluation traces and error pedagogy.*
2. **Where copying lives (K16).** B5 teaches it in the lists chapter
   (§5.6, after variables); B2 in the references chapter after identity/
   equality. Both agree it needs aliasing+identity first. **Resolution:
   teach at M01 close (shallow, with lists), deepen later** — and repair
   the 1.2 pointer accordingly (P2, not done in pilot).
3. **Sequencing of operations vs objects.** B7/B1 run operations-first
   (types as operator operands, Ch.1–2) and never formalise the object
   model in inspected chapters; B5/B2 formalise names/objects early.
   **Resolution: keep the project's objects-early order** (already in
   M01 lessons); borrow B7's evaluation traces and B1's error exercises
   as techniques, not as sequence.
4. **`is` guidance.** Only B2 gives a usage rule (None/sentinels only;
   boxed warning). B5 uses "all references point to the same object"
   for `None` without naming `is`. **Resolution: adopt B2's rule** at
   K18; verify exact lesson wording in P2.

## Knowledge gaps & missing concepts

| # | Gap | Evidence | Severity / disposition |
|---|-----|----------------|------------------------|
| G1 | Hashability (K17) absent from lessons; matrix Topic 2 named it, no deferral stated | Audit Q8; B2 Ch.3 p.150 + Ch.6 summary | **Missing** → explicit deferral note to collections module (P2) |
| G2 | Copying (K16) promised by 1.2 pointer, not taught in 1.3 | Audit Q8; B5 §5.6 + B2 Ch.6 as owners | **Missing** → teach shallow copying at M01 close with lists; fix pointer (P2) |
| G3 | Scope depth (K24) neither taught nor deferred (1.2 says "current scope") | Audit Q8 | **Missing deferral** → name functions/modules destination (P2) |
| G4 | Float representation surprise (0.1+0.2) taught by *no* pilot beginner source (B5/B7/B1 qualitative only) | B5 §4.7; B1 Ch.2 numbers | **Missing concept in sources** → build from docs (D2/D3) + executable experiment in M02 (K20); do not invent a book citation |
| G5 | Compile-then-run mechanism (K6/K29) depth unverifiable: B9 Ch.1–2 is the deep owner but under provenance hold; B5 §1.3.2 only skimmed (heading-level) | INSPECTION_STATUS B9; B5 contents | **Blocked** → user decision: legitimate B9 copy or lawful-possession record; until then K6 stays at simplified-model depth, honestly labelled |
| G6 | B2 evidence is Early Release; B1 is 1st ed.; B3 is 2nd ed. — depth claims for K11/K16/K17/K27 rest on pre-final/Old text | SOURCE_INVENTORY edition table | **Version risk** → re-verify B2 Ch.6 passages against final 2nd ed. before lesson derivation; B1 used only for exercise patterns |
| G7 | `+=` slot asymmetry (K15) and tuple relative immutability (K28) exceed current 1.3 treatment; B2 Ex. 6-6 is the owner example | B2 Ch.6 PDF pp.336–337 | Introduced → formalise with sequences in M02; K28 as advanced note |
| G8 | Editorial (non-knowledge) gaps carried from audit: no Part 6K professional sections, no comparison tables, docs-only citations in 1.2/1.3 | Audit Q-settings; rubric scores | Out of pilot scope (P2 lesson revision); recorded so the knowledge work doesn't silently inherit them |

## Proposed teaching sequence for the boundary (for approval — not implemented)

1. **Run & evaluate** (K1, K2, K4, K6-simplified) — B7-style step traces as the signature visualisation.
2. **Errors as reading skill** (K5) — interleaved from the first lesson (B1 deliberate-error pattern, B5 §2.3.2 anatomy).
3. **Statements vs expressions** (K3) — after evaluation is fluent.
4. **Values have types** (K19-light, K23 as experiment) — enough to make "operator behaviour depends on the value's type" observable.
5. **Names bind to objects** (K7, K9, K8, K12) — B5 §4.3 contrast-pair structure (list aliasing, then immutable rebinding).
6. **Aliasing, identity, equality** (K10, K11, K18-rule) — B2's charles/alex pattern, beginner-scaffolded.
7. **Mutability** (K13, K14; K15 introduced; K28 as marked advanced note).
8. **Copying introduced** (K16-shallow) — *"assignment never copies; here is the shallow copy and its inner-sharing surprise"*; deep copy named, taught with nested structures.
9. **M02 opens:** numbers deepened (K20 incl. representation surprise from docs+experiment), strings as first immutable sequence fully worked (K21), `None` formalised (K22), conversions formalised (K23); collections module later discharges K17 (hashing) and K28 fully.

Mastery honesty: M01 targets Levels 2–5 by concept as tabled above. Nothing
in the boundary slice claims Level 6 (professional competence); K5/K14 come
closest (analysis-level debugging judgement) and are still lesson-scoped.

## What this map does NOT claim

- No concept beyond the boundary slice is mapped (functions, control flow,
  classes… uninspected except as named deferral destinations).
- B9 contributes **no** rows: provenance hold (G5). B4/B6/B8/B10 contribute
  no rows: L0(/L1) only. B3 contributes no rows: L0 only, wrong edition.
- Coverage statuses describe lessons as audited in Round 10; the map does
  not assert the lessons were re-audited line-by-line in this pilot.
