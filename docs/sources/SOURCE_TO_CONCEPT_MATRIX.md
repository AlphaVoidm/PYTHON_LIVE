# Source-to-Concept Matrix — Pilot Slice (Module 01 → 02 Boundary)

**Status:** P1 pilot (Round 13, 2026-12-27). Concept IDs (K1–K29) refer to
[`KNOWLEDGE_MAP.md`](../KNOWLEDGE_MAP.md). Every row below is **chapter-verified**:
the chapter/section was inspected in the copy of record during the pilot
(see [`INSPECTION_STATUS.md`](../book-analysis/INSPECTION_STATUS.md) for exact
pages). Rows marked *not inspected* or *blocked* assert no content claim.
**This matrix authorises no lesson writing** — it is evidence for the pilot
review gate.

Column key (per `EDUCATIONAL_STANDARDS.md` §2): Depth = explanation depth in
that source (Deep / Moderate / Thin / Absent / Contra). "Verification" names
the authoritative check required before any teaching use (D1 Tutorial · D2
Language Reference · D3 Builtins · D5 Data Model — URLs in
`SOURCE_INVENTORY.md`).

## A. Execution cluster

| Concept | Source & edition (copy of record) | Chapter / section (verified) | Relevant contribution | Depth | Practical examples | Advanced details | Source limitations | Verification source | Planned use |
|---|---|---|---|---|---|---|---|---|---|
| K2 Evaluation | B7 *Automate* 2nd ✔ match | Ch.1, printed pp.4–6, 18 | Expression = values+operators reducing to one value; **step-reduction traces** of nested expressions | Deep (technique) | `(5-1)*((7+1)/(3-1))` trace; conversion-chain trace p.18 | Precedence table 1-1 | No object model behind values | D2 Expressions | Signature 1.1 visualisation/experiment pattern |
| K2 Evaluation | B5 *Quick Python* 4th ✔ match | Ch.4 §4.5 (printed p.52) | Precedence + `/`→float, `//`→int rules | Thin | `(x+y)/2` | — | No reduction traces | D2 Expressions | Rule source only |
| K5 Errors | B5 4th ✔ | Ch.2 §2.3.2 (p.18); Ch.4 §4.3 `del` passage (pp.48–50) | Error anatomy (location, exception name, explanation); traceback dissection in two formats; auto-fix scepticism | Deep | Deliberate syntax error; NameError after `del` | Full call-structure note | Colab/Jupyter framing | D2 (exceptions); run experiments | 1.1 error-reading spine |
| K5 Errors | B1 *PCC* **1st ed. local** ⚠️ | Ch.2 (printed pp.22–23); Ch.1 traceback note | Deliberate-error pedagogy; traceback walkthrough; valid-typo exercise | Moderate | `mesage` NameError | Syntax-vs-name distinction | 2016 edition; Py2 bridging | D2; run experiments | Exercise patterns only (edition decision pending) |
| K5 Errors | B7 2nd ✔ | Ch.1 (pp.4, 8, 15–17) | "Errors are okay"; full TypeError quoted + paraphrased; fault localisation (expression, not `print()`) | Moderate | `'Alice'+42` etc. | — | 3.7-era messages (EOL wording stale) | D2; re-run on current Python | Tone + paraphrase technique |
| K3 Statement vs expression | B7 2nd ✔ | Ch.1 (pp.9–13, Q5 p.19) | Assignment as storing statement; expression/statement distinction tested (Q5) — but under box model | Moderate | `spam=40…spam=spam+2` | — | Box model contaminates (see K9 contra-row) | D2 Statements/Expressions | Concept + Q5-style probe; box language discarded |
| K1 Sequential execution | B7 2nd ✔ | Ch.1 (printed p.13) | "When there are no more lines… program terminates" — clean sequential model statement | Thin | `hello.py` run | — | Simplified (no compile story) | D5 Execution model | 1.1 wording seed |
| K6/K29 Compile-then-run mechanism | B5 4th ✔ | Ch.1 §1.3.2 heading only (contents) | — | **Not inspected** | — | — | Pilot did not open §1.3.2 | D5 Execution model; D6 Dev Guide | Deferred; inspect before any mechanism claim |
| K6/K29 | B9 *Learning Python* 5th ⛔ hold | — | — | **Blocked** (provenance hold) | — | — | Legitimate copy required | D5 | No use until hold resolved |

## B. Names & objects

| Concept | Source & edition | Chapter / section (verified) | Relevant contribution | Depth | Practical examples | Advanced details | Source limitations | Verification source | Planned use |
|---|---|---|---|---|---|---|---|---|---|
| K9 Labels-not-boxes | B5 4th ✔ | Ch.4 §4.3 "Buckets or labels?" (printed pp.47–48) | Names refute box model; labels/tags on objects in a namespace; change-to-object visible via every label | Deep | `a=[1,2,3]; b=a; c=b; b[1]=5` | Namespace word introduced | No identity vocabulary | D5 § Objects/values/types | **Primary beginner treatment for 1.2** |
| K9 Labels-not-boxes | B2 *Fluent* 2nd **Early Release** ⚠️ | Ch.6 opening (global PDF pp.325–328) | "Unlearn boxes"; sticky-notes metaphor; name≠object theme | Deep | Ex. 6-1 | Stein/MIT attribution | ER text; practitioner audience | D5 §3.1 | Teacher reference + figure pattern; re-verify vs final ed. |
| K9 Labels-not-boxes | B7 2nd ✔ | Ch.1 (printed pp.9–10, Figs 1-1/1-2) | **Contra-row:** teaches labeled-box storage; "old value forgotten" | Contra | `spam=42` box figure | — | False for aliasing; no counter-case given | B5/B2 counter-experiments | **Do not adapt** this language; disagreement resolved for labels |
| K8 Binding (RHS first) | B2 ER ⚠️ | Ch.6 "Variables Are Not Boxes" (PDF pp.327–328) | **Proof**: RHS object created before binding (`Gizmo()*10` TypeError, `y` absent from `dir()`); "bind" terminology | Deep | Ex. 6-2 | Read-RHS-first TIP | Uses class syntax (post-M01) | D2 Assignment semantics | Mechanism truth; beginner form via B5 experiment |
| K8 Binding | B5 4th ✔ | Ch.4 §4.3 (pp.47–49) | Created-on-first-assignment; new assignment overrides; `del` deletes name not (necessarily) object | Moderate | `x="Hello"`→`x=5`; `del x` NameError | — | — | D2 | 1.2 core procedure |
| K10 Aliasing | B5 4th ✔ | Ch.4 §4.3; Ch.5 §5.6 (pp.75–76) | List aliasing; nested-list aliasing via two names; rebinding breaks link | Deep | `nested=[0]; original=[nested,1]` | — | — | Run experiments; D2 | 1.2→1.3 bridge examples |
| K10 Aliasing | B2 ER ⚠️ | Ch.6 (PDF pp.326, 329–331) | Alias defined; mutation-through-alias demonstration | Deep | Ex. 6-1, 6-3 (dict) | — | ER text | D5 | Reference owner |
| K11 Identity vs equality | B2 ER ⚠️ | Ch.6 "Identity, Equality, and Aliases" + "Choosing Between == and is" (PDF pp.329–333) | `is`/`id()` identity tests; equal-but-distinct replica; LR quote on identity | Deep | Ex. 6-3 charles/lewis; 6-4 alex | `__eq__` dispatch note | ER text; `__eq__` is post-M01 | D5 §3.1; D2 `is` | **Sole pilot owner — scaffold for 1.3** |
| K11 Identity vs equality | B7 2nd ✔ | Ch.1 (printed p.17) | Equality seed only: `42==42.0` True, `42=='42'` False | Thin | REPL checks | — | No identity concept | D2 Comparisons; D3 numeric | M02 numbers teaser |
| K11/K18 | B5 4th ✔ | Ch.4 §4.8 (printed p.57) | `None` singleton: "only one instance… all references point to the same object" (no `is` requested) | Moderate (for None) | Placeholder use | Implicit `None` return | Identity vocab absent | D2 `is`; D5 | K22 source; K18 rule needs B2 |
| K12 Dynamic typing | B5 4th ✔ | Ch.4 §4.3 (p.48–49) | Name rebinds across types legally; abuse warned | Moderate | `"Hello"`→`5` | §4.4 hints contrast (static tools) | — | D2 | 1.2 professional note |

## C. Mutability & consequences

| Concept | Source & edition | Chapter / section (verified) | Relevant contribution | Depth | Practical examples | Advanced details | Source limitations | Verification source | Planned use |
|---|---|---|---|---|---|---|---|---|---|
| K13/K14 Mutability vs rebinding | B5 4th ✔ | Ch.4 §4.3 contrast pair (printed p.48) | Mutable: change visible via all labels. Immutable: `b=5` rebinds, others unchanged — taught as adjacent experiments | Deep | `[1,5,3]×3` vs `1 5 1` | — | Tuple containment nuance absent | Run experiments; D5 | **1.3 spine** |
| K13/K14 | B2 ER ⚠️ | Ch.6 Summary (PDF pp.353–354) | Canonical statements: only value may change; rebinding ≠ changing prior object; assignment copies nothing | Deep | — (summary) | GC consequence of last-ref rebinding | ER text | D5 | Teacher reference |
| K15 `+=` asymmetry | B2 ER ⚠️ | Ch.6 (PDF pp.336–337, 340–341) | `+=` in-place on lists; rebinds on int/tuple; slot case `l2[2]+=(10,11)` | Deep | Ex. 6-6, 6-11 (`f(a,b)` int/list/tuple) | — | Function example post-M01 | D2 augmented assignment; run | Introduced M01; formalise M02 |
| K16 Copying | B5 4th ✔ | Ch.5 §5.6 (printed pp.75–76) | `original[:]` shallow ("probably what you want"); `deepcopy` for nested; inner-sharing surprise | Deep (beginner) | Nested-list shallow-copy leak | — | Copy import mechanics assumed | D4 copy module | **Shallow-copy teaching at M01 close** |
| K16 Copying | B2 ER ⚠️ | Ch.6 (PDF pp.334–339) | Copy = equal, different ID; shallow-by-default; deep copy incl. cycles; "too deep" caution | Deep | Ex. 6-6–6-10 (Bus, cyclic) | `__copy__` hooks | ER text; class-based examples | D4 copy | Depth owner; beginner form from B5 |
| K17 Hashability | B2 ER ⚠️ | Ch.3 "What is Hashable" (global PDF p.150); Ch.6 (PDF pp.333, 354) | Glossary definition; tuple iff items hashable; frozenset always; hash⇒value-stable link | Deep | `hash(tt/tl/tf)` incl. TypeError | `__eq__`/`__hash__` contract | ER text | D2 Glossary (per B2); D3 dict/set | Deferred → collections module (named) |
| K17 Hashability | B5 4th ✔ | Ch.7 §7.4 "What can be used as a key?" — **TOC only, not inspected** | — (destination located, content unverified) | Not inspected | — | — | Requires L2 pass before use | D3 dict | Destination candidate; inspect in next phase |
| K18 `is` discipline | B2 ER ⚠️ | Ch.6 (PDF pp.332–333, 350–352) | Legal `is`: None, sentinels; boxed misuse warning; interning "never depend" warning | Deep | `END_OF_DATA` sentinel | `t[:] is t`, str/int interning (marked optional) | ER text | D2; CPython docs caution | **Rule source for 1.3** |
| K28 Tuple relative immutability | B2 ER ⚠️ | Ch.6 (PDF pp.333–334) | Tuple fixes item identities, not values; `t1[-1].append(99)` changes tuple's value; unhashable-tuple link | Deep | Ex. 6-5 | frozenset contrast | ER text | Run experiments | Advanced note M01; full with tuples |
| K26 Lifetime / `del` / GC | B2 ER ⚠️ | Ch.6 (PDF pp.347–350) | `del` deletes references; refcount + generational GC; implementation-dependence | Deep (advanced) | Ex. 6-16 `weakref.finalize` | Cycles, `__del__` warning | CPython-specific parts flagged by author | D5; D7 CPython docs | Optional advanced only |
| K25 Parameters as aliases | B2 ER ⚠️ | Ch.6 (PDF pp.340–346) | Call by sharing; mutable-default trap (`__defaults__` inspected); defensive copying (TwilightBus) | Deep | Ex. 6-11–6-15 | Least-astonishment principle | Functions module territory | D2 function defs | Deferred → functions module (named) |
| K24 Scope depth | B5 4th ✔ | Ch.9 §9.4; Ch.10 §10.7 — **TOC/headings only, not inspected** | Destination located only | Not inspected | — | — | L2 pass required | D2 Naming/attribute lookup | Deferred → functions/modules (named) |
| K27 Operator dispatch | B2 ER ⚠️ | Ch.1 (global PDF pp.21–47, skim) | Operators call special methods; data-model protocol | Moderate (skim) | FrenchDeck, Vector | 80+ special methods overview | ER; skim-level evidence | D5 Data Model | Deferred → OOP/data-model module |

## D. Type-system frontier (M02 opening)

| Concept | Source & edition | Chapter / section (verified) | Relevant contribution | Depth | Practical examples | Advanced details | Source limitations | Verification source | Planned use |
|---|---|---|---|---|---|---|---|---|---|
| K19 Taxonomy | B7 2nd ✔ | Ch.1 Table 1-2 (printed p.7) | int/float/str beginner taxonomy; every value exactly one type | Moderate | Literal tables | — | Three types only | D3 builtins types | M02 opening table seed |
| K19 Taxonomy | B5 4th ✔ | Ch.3 §3.2 synopsis (skim, printed pp.25–32) | One-page-per-type map incl. containers, file objects | Moderate (skim) | Big-int examples §3.2.1 | Sets/frozensets §3.2.6 | Synopsis, not first teaching | D3 | Consolidation pattern |
| K20 Numbers | B5 4th ✔ | Ch.4 §4.7 (printed pp.53–55) | Arbitrary-precision int; `/`→float vs `//`; float contagion; bool≡1/0 except repr | Deep (rules) | `30000000000*3` big-int | Complex §4.7.4 (defer) | **No representation surprise** (G4) | D3 int/float; experiments | M02 numbers core (rules) |
| K20 Numbers | B7 2nd ✔ | Ch.1 (pp.4–5, 17) | Precedence table; `23/7=3.285714…`, `//`, `%`; `42==42.0` | Moderate | REPL arithmetic | — | No big-int/representation points | D2 operators | Experiment set |
| K20 Numbers | B1 **1st ed.** ⚠️ | Ch.2 numbers (printed pp.30–33) | Float decimal caution (qualitative); underscores; multiple assignment | Thin | — | — | Vague on representation; Py2 notes nearby | D3 | Caution framing only |
| K21 Strings as sequences | B5 4th ✔ | Ch.4 §4.6 (printed pp.52–53) | Quoting/escapes/triple-quote; author defers full treatment to Ch.6 | Thin (by design) | — | — | Indexing not yet | D3 str | M02 seed; deferral modelled |
| K21 Strings as sequences | B7 2nd ✔ | Ch.1 (printed pp.7–8) | Concatenation/replication create **new** string values (immutability by experiment, unnamed) | Moderate | `'Alice'*5` | TypeError cases | Immutability never named | D3 str | M02 immutability bridge |
| K23 Conversions | B7 2nd ✔ | Ch.1 (printed pp.15–17) | `str()/int()/float()` semantics incl. truncation, parse errors (`int('99.99')` ValueError), `input()`-is-str trap + rebind idiom `spam=int(spam)` | Deep (beginner) | Full conversion gallery | int/float equality note | — | D3 builtins | **M01 experiments + M02 formalisation** |
| K23 Conversions | B5 4th ✔ | Ch.4 §4.7 (printed p.55) | `int()` truncates, `float()` adds `.0` — stated in one place | Thin | `int(200.2)` | — | — | D3 | Rule confirmation |
| K22 `None` | B5 4th ✔ | Ch.4 §4.8 (printed p.57) | Singleton semantics; placeholder use; implicit return | Deep (for size) | — | — | Return semantics deferred by nature | D2 `None`; D5 | M02 `None` section seed |

## Explicit non-rows (absence is evidence)

- **B9 (all concepts):** no rows — provenance hold blocks content claims (G5).
- **B3 / B4 / B6 / B8 / B10 (all concepts):** no rows — L0 (B4/B10 L1-partial)
  only in this pilot; wrong-edition (B3) or untouched (B6/B8).
- **B1 identity/aliasing/copying rows:** absent because Ch.2 inspected
  text contains no such treatment — recorded here so the absence is a
  finding, not an oversight.
