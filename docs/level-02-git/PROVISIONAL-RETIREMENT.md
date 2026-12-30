# Retiring the twelve provisional lessons

The twelve lessons under `docs/level-02-git/provisional/` were written before the
audit. They are short, cited, and useful as an overview, but they are not the
course: the authoritative curriculum is the 38 core lessons plus appendix A1 in
`docs/level-02-git/lessons/`.

This file is the checklist and the mapping. A provisional lesson is **deleted**
only when every condition below is met for every new lesson it maps to. Git
history is the archive; nothing needs to be kept "just in case".

## Which new lessons replace which provisional lesson

| Provisional lesson | Replaced by | Notes on what must survive |
| --- | --- | --- |
| 02-1 · What version control is | L01, L02 | PG's three generations and the four properties of Git; the snapshot model with its diagram |
| 02-2 · The three areas | L05, L06 | The four-area picture, `status`/`diff` decoding, partial staging via patch mode |
| 02-3 · First repository | L03, L04 | Config levels and precedence, `.gitignore` semantics, the first `git log` |
| 02-4 · Objects and hashes | L36 | `hash-object`, `cat-file`, tree modes, the 41-byte header, packfiles |
| 02-5 · The index and amend | L05, L07 | The index as a real file, `--amend` semantics, what Git refuses to store |
| 02-6 · Reading history | L08, L22 | Log formats and filters, pickaxe `-S`, `-L`, `blame`, `bisect` |
| 02-7 · Branches are pointers | L11 | The 41-byte branch file, detached HEAD, what a switch rewrites |
| 02-8 · Merges and conflicts | L12, L13, L14 | Fast-forward versus three-way, the common ancestor, conflict markers, `rerere` |
| 02-9 · Rebase and cherry-pick | L17, L18, L19 | Replay and new hashes, the golden rule, interactive rebase, cherry-pick |
| 02-10 · Remotes and sync | L16, L28 | `refs/remotes`, tracking branches, fetch/pull/push in terms of refs, rejected push |
| 02-11 · Pull requests and review | L25, L27 | Forks versus branches, the PR lifecycle, merge strategies, the platform API |
| 02-12 · Recovery and hygiene | L22, L30, L34, L38 | Reflog recovery, `revert` versus `reset`, hooks, `force-with-lease`, maintenance |

The mapping is one-way on purpose: several provisional lessons collapse into one
new lesson (02-8 → L12–L14), and several new lessons absorb material from more
than one provisional lesson (L05 ← 02-2 and 02-5). Nothing maps to nothing.

## The checklist, per provisional lesson

Run these in order. Any "no" blocks deletion.

1. **Content transfer.** Every concept, example, command and citation in the
   provisional lesson appears in a new lesson, or is deliberately dropped with a
   reason recorded here.
2. **Missing-concept check.** Walk the provisional lesson's claims table row by
   row against the new lesson; walk the new lesson's source sections against the
   provisional lesson. Both directions, because the new lessons are longer.
3. **Source coverage.** The new lessons' rows in `inventory.json` cover every
   section the provisional lesson cited. `python3 scripts/audit/verify-inventory.py`
   passes.
4. **Reference verification.** Every page citation in the new lessons is
   re-checked against the PDF (PG printed page = PDF page − 6; LG cited by PDF
   page). Any citation the checker cannot confirm is quoted in the ledger, not
   guessed.
5. **Depth standard.** The new lesson passes the nine-point gate recorded in
   `LEDGER.json`: sources examined, every concept found, explained rather than
   mentioned, details preserved, both books used, commands and formulas
   explained, citations verified, omissions listed, standalone.
6. **Then, and only then:** remove the file, remove its entry from
   `lib/git-curriculum.ts` and the import map in
   `app/git/[module]/[lesson]/page.tsx`, and re-run `npm run build`,
   `npm run verify:lessons` and the route check.

## Status

Nothing has been retired yet. Every provisional lesson stays live until the
lessons that replace it exist and have passed the six steps above.
