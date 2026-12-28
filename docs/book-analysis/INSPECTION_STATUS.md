# Source-Inspection Status Registry (L0–L4)

**Established:** 2026-12-27 (Round 13, P1 pilot), per the user's approval
adjustment 2 and [`EDUCATIONAL_STANDARDS.md` §1](../EDUCATIONAL_STANDARDS.md).
**Companion:** [`SOURCE_INVENTORY.md`](../sources/SOURCE_INVENTORY.md)
(bibliographic identity, edition verification, provenance) — this registry
records *inspection depth only* and never upgrades a claim beyond evidence.

## Level definitions

| Level | Meaning (evidence required) |
|---|---|
| **L0** | Identity and edition verified against the copy of record (title/copyright pages read in the local file) |
| **L1** | Table of contents / structural outline inspected in the copy of record |
| **L2** | Individual chapters inspected — read in context in the copy of record (exact chapters/sections listed) |
| **L3** | Individual chapters analyzed in sufficient depth — concept-level written analysis exists (exact chapters/sections listed) |
| **L4** | Full book reviewed — complete read of the copy of record (only where actually possible) |

Rules: levels are recorded only with supporting evidence (printed pages of
the edition and/or PDF pages of the local copy, which are file mechanics and
are always labelled as such). "Analyzed" is chapter-scoped unless every
chapter is at L3. L4 is never inferred from sampling.

## Books B1–B10 — current status

| ID | Work (copy of record) | L0 | L1 | L2 chapters inspected | L3 chapters analyzed | L4 |
|----|------------------------|----|----|----------------------|---------------------|----|
| B5 | *The Quick Python Book*, 4th ed. (2025) — **matches approved edition** | ✅ (inventory) | ✅ Contents PDF pp.8–19 + outline | ✅ Ch.2 (§2.1–2.5), Ch.3 (§3.1–3.6 headings + §3.2 skim), Ch.4 (§4.1–4.11 full), §5.6–5.8 | ✅ Ch.2, Ch.4, §5.6–5.8 (analysis file) | ❌ |
| B2 | *Fluent Python*, 2nd ed. **Early Release** local chunks (approved = final 2nd ed.) | ✅ (inventory; Early Release status verified) | ⚠️ Partial — no TOC pages in local front matter (PDF pp.1–20 scanned); chapter openings located by scan (Ch.1–8) | ✅ Ch.1 (PDF pp.21–47), Ch.3 opening incl. "What is Hashable" (global PDF pp.141–169 skim; section at global PDF p.150), Ch.6 (global PDF pp.324–359, full) | ✅ Ch.6 (analysis file); Ch.1/Ch.3 passages cited as inspected evidence only | ❌ |
| B7 | *Automate the Boring Stuff*, 2nd ed. — **matches** | ✅ (inventory) | ✅ Brief + detailed contents (PDF pp.9–22) | ✅ Ch.1 "Python Basics" full (printed pp.1–20 / PDF pp.45–64), Ch.2 opening (printed pp.21–22) | ✅ Ch.1 (analysis file) | ❌ |
| B1 | *Python Crash Course* — local copy is **1st ed.** despite filename (approved = 3rd ed.) | ✅ (inventory; mismatch verified from copyright page) | ✅ Brief contents (PDF pp.10–11) + detailed contents start (PDF p.12) | ✅ Ch.1 "Getting Started" (printed pp.1–18 / PDF pp.36–51), Ch.2 "Variables and Simple Data Types" (printed pp.19–36 / PDF pp.52–69) | ✅ Ch.1–2 (analysis file) | ❌ |
| B9 | *Learning Python*, 5th ed. (2013) — **user-authorized working source (2026-12-27)** | ✅ (inventory: edition/ISBN match) | ✅ **Full 9-Part + Index PDF outline across all 11 chunks** (1,594 PDF pp., Round 33) | ⏳ Ready for L2 inspection | ❌ | ❌ |
| B3 | *Effective Python* — local copy is **2nd ed.** (approved = 3rd ed.) | ✅ (inventory; mismatch verified) | ✅ **Full 10-chapter, 90-item PDF outline** (469 PDF pp., Round 28 — Ch.10 Collaboration added!) | ❌ (chapter-text L2 pending) | ❌ | ❌ |
| B4 | *Python Cookbook*, 3rd ed. (2013) — matches, Python-3.3-era | ✅ (inventory) | ✅ **Full 15-chapter + App. A PDF outline** (706 PDF pp., Round 29 — Ch.12–15 added!) | ❌ (chapter-text L2 pending) | ❌ | ❌ |
| B6 | *Learning Scientific Programming with Python*, 2nd ed. — matches | ✅ (inventory) | ✅ **Full 10-chapter + App. A–C + Glossary PDF outline** (571 PDF pp., Round 30) | ❌ (chapter-text L2 pending) | ❌ | ❌ |
| B8 | *Python Programming for the Absolute Beginner*, 3rd ed. (2010) — matches, Python-3.1-era | ✅ (inventory) | ✅ **Full 12-chapter + App. A–B + Index PDF outline** (480 PDF pp., Round 31) | ❌ (chapter-text L2 pending) | ❌ | ❌ |
| B10 | *Introduction to Scientific Computing in Python* (Johansson lecture notes, 2016) — **user-authorized working source (2026-12-27)** | ✅ (inventory) | ✅ **Full 9-lecture PDF outline** (177 PDF pp., Round 32) | ⏳ Ready for L2 inspection | ❌ | ❌ |

## Documentation sources D1–D7

Documentation is used under Directive Part 4 (verification authority), not
book analysis. Status: identity/role recorded in `SOURCE_INVENTORY.md`;
version-specific claims must cite the docs version consulted at time of use.
No L2/L3 claim is made for D-sources in this registry; lesson-level
traceability reports record the exact docs pages used per claim.

## Pilot inspection record (Round 13, 2026-12-27)

Scope: Module 01 → 02 boundary concepts (execution model; names/objects;
identity/equality; mutability; copying; types/numbers/strings frontier).

| Source | Sections inspected (copy of record) | Sections analyzed (written) |
|---|---|---|
| B5 | Ch.2 PDF pp.43–55; Ch.3 PDF pp.56–74; Ch.4 PDF pp.77–92; §5.6–5.8 PDF pp.107–115; contents PDF pp.8–19 | Ch.2 §2.3–2.4; Ch.4 §4.3, §4.5–4.9; §5.6 |
| B2 | Ch.1 global PDF pp.21–47; Ch.3 "What is Hashable" chunk2 PDF pp.151–153 region (global ≈150–152 within pp.141–169 skim); Ch.6 global PDF pp.324–359 (chunk3 local pp.46–81) | Ch.6 in full |
| B7 | Ch.1 printed pp.1–20 (PDF pp.45–64); Ch.2 opening printed pp.21–22 | Ch.1 |
| B1 | Ch.1 printed pp.1–18 (PDF pp.36–51); Ch.2 printed pp.19–36 (PDF pp.52–69); brief contents PDF pp.10–11 | Ch.1–2 relevant sections |

No other chapters of any book are claimed inspected or analyzed. Full-book
review (L4) has been completed for **no** source.

## Maintenance rules

1. A level tick requires the evidence listed beside it; when in doubt, lower.
2. Chapter-level entries name exact sections (e.g. "§4.3"), never "early chapters".
3. Provenance/licence holds (B9, B10) freeze L2+ until resolved by the user.
4. Edition mismatches (B1, B2, B3) stay visible in every claim drawn from those copies.
5. This registry is updated in the same commit as any analysis that relies on it.
