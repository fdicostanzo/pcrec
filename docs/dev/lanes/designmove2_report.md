# designmove2 — r182 fixes to scripts/design_move ([DESIGN-DIRS])

## Summary

All "Manager rulings" of review r182 are applied to `scripts/design_move` on branch lane/designmove2 (cut from lane/designmove). `scripts/tests/design_move.test` went from 22 to 102 checks; the new `scripts/tests/design_move_adequacy.py` is the tool's mutation drill: 134 mutants, 96 killed, 38 allowed survivors (each with a one-line reason), 0 failing, `DONE rc=0`. Acceptance dry-runs on the next three real families (checkers, kit_notes, inline_c): no repo-root path was rewritten; kit_notes is REFUSED (rc 3, two real C-string paths, plus a CLAUDE.md size refusal); checkers and inline_c would exit 4 (hand list only). Validation run: self-test 102/102, adequacy rc 0, `check_claudemd_size.sh --all` 488 files within limits, plan-lint 0 violations, `make strict` rc 0.

One finding for the manager (not a defect of the tool): the owner table's generator `scripts/doc_census.py --emit` exits 1 at base (id-less markers without rulings, the same red as `doc_census --check`). Any family whose entries the generated tables name (endmark, start_table, span_arms, doc_index_format ...) will therefore refuse with exit 5 at the rehearsal until the census is green. That is the ruled behaviour ("re-run the generator or refuse"); the census fix is the small separate item already noted.

## Fixes

- ADEQ-1 (root-resolving tokens): in docs/design files a bare dir token (`memfn/src`) is shifted to `../` only when it resolves under docs/design and not from the repo root; resolving both ways is left and listed as "ambiguous"; resolving nowhere is left. Premise test: the checkers dry-run in a scratch clone used to show `memfn/src` -> `../memfn/src`; now `lib memfn/src` is intact in the moved checkers.md (2 hits, 0 shifted) and the full applied diff adds 0 lines with `../memfn|src|cli|lib|tests|scripts`.
- ADEQ-2 (size): after planning, every CLAUDE.md the move would grow past its limit (limits as scripts/check_claudemd_size.sh) is listed and the move exits 5. kit_notes trips it on src/core/CLAUDE.md (12292 vs 12288, was 12282).
- COMPLETENESS-1 (generated files): GENERATED declares the three doc_index tables and their generators; they are never edited, listed when they name an entry, and their generator is run after the move (scratch first). A failing generator refuses, exit 5.
- ADEQ-4 (byte-identical refusal): the plan, size and writability pre-flights and a REHEARSAL (the whole move applied and verified in a scratch `git clone --shared` under the temp root, generators included) all run before the first `git mv`; a dry run rehearses too, so its printed exit code is what --apply gives (`--no-rehearse` skips, dry run only). Duplicate entries are deduplicated. A real-apply I/O failure resets the tree to HEAD and removes a family dir it created. Drills hash every file and every directory before and after each refusal: dirty tree, family == entry, untracked entry, slash in entry/family, target exists, family is a file, exit 4 without --allow-hand, injected leftover/deadlink (2), rehearsal verify failure, reader planted in a moved file, rehearsal I/O failure, real-apply I/O failure (rolled back), unwritable file, CLAUDE.md size, failing generator, generator fault, C string in lib/*.h, memfn/include/*.def and after a string holding `/*` (rc 3).
- ADEQ-6: `check()` re-reads `git ls-files`, so the in-apply and rehearsal verify scan moved files (drill: a reader planted in a moved file is caught).
- ADEQ-8: a family named like an entry exits 1 with "collides".
- ADEQ-7: glob/brace references (`docs/design/{a,b}.md`, `design/foo*`, a bare `*_x.md` inside a docs/design file) and `./ENTRY` that could match an entry are listed among the hand edits; the glob scan is a linear tokenizer (a first regex backtracked quadratically and made the rehearsal take minutes).
- ADEQ-3 and COMPLETENESS-3 noted in the tool header (KNOWN LIMITS); C-4 per ruling NO.
- Also fixed: `decide()` no longer takes --allow-hand (a dry run with --allow-hand now reports the exit --apply really gives, 4 while hand edits remain).

## Adequacy

Harness: `python3 -I scripts/tests/design_move_adequacy.py [-j N] [-k SUBSTR]` (copy of the critic's mutate.py, rewritten for the fixed tool; every mutant is MUST or carries a reason; a MUST survivor or a stale search text exits 1; the unmutated tool must pass first). Score on the final tree: 134 mutants, 96 killed, 38 allowed survivors, 0 failing (the critic's harness on r182's subject: 29 of 91 killed).

Every refusal gate (exit 1/2/3/4/5, dirty tree, collisions, writability, rehearsal, rollback), the dir-vs-same-stem-file check, prefix-sharing names, the `"design" / "x"` form, the history classes, the C_ROOTS/C_SUFFIX tuples, the bare-name/memfn rules and the rewrite core are MUST and killed. Allowed survivors by reason:
- equivalent mutants (7): `-rc 1 never...` style: family '.', unchanged-token shortcut, dir-vs-file guard in bare pass (falt never holds a dir), deadlink detection (a resolving link always resolves after; reachable only by the injected fault), unbalanced-brace guard, rehearsal plan-refusal check (same plan on same HEAD), MOVES.tsv writability (same code as the texts check), parent CLAUDE.md in cand (parent text is rebuilt from the file itself).
- fixture does not contain the shape (about 20): sub-path bullet heads, a variable path join, `..` in code of a moved file, lookalike `xdocs/design/`, an escaping `../../..`, worktrees/ files, a second move into an existing family, a bullet-less entry, the root and 4 KB CLAUDE.md limits, leftover scan of a2/a3/bare forms (they need a planner miss; the fault drills cover rc 2), growth condition of the size check.
- not observed by the self-test (6): `git add` staging of the move and of a regenerated file, the MOVES.tsv header, report wording, summary kind label, `--apply --no-rehearse`.

## STATE AT HANDOFF

Branch lane/designmove2, committed (WIP commits then the final one); lanecheck result below. Last ruling applied: R-1 (the only one). Not applied to the real tree: no family was moved; the acceptance runs were scratch clones under /var/tmp/pcrec-pcrec/scratch/designmove2/ (acc_checkers.txt, acc_kit_notes.txt, acc_inline_c.txt hold the dry-run outputs; ap_checkers/ap_inline_c are scratch applies used for the diff spot-check).

Acceptance (dry-run of the fixed tool, clone of this branch; run time 35 s each under load):
| family | files moved | refs rewritten | hand list (137 / 7) | refusals | spot-check |
|---|---|---|---|---|---|
| checkers | 150 | 92 in 176 files | 137: 117 `..` in moved code/data, 5 path joins in sabotage figure text, 4 glob/brace (`*_d27_extract.md` rule), 3 ambiguous `memfn/` tokens left | none; would exit 4 | scratch apply: 177 files, 0 added `../memfn|src|cli|lib|tests|scripts` lines; `docs/design/CLAUDE.md` 12265 B |
| kit_notes | 83 | 205 in 156 files | 51 | exit 3: `src/core/limits.def` (cover_cap.md) and `src/parse/parse.c` (ctx_span.md) name a path in a C string (abi question); exit 5 size: src/core/CLAUDE.md 12292 > 12288 | not applicable (refused) |
| inline_c | 2 | 69 in 43 files | 7: 4 ambiguous `memfn/`, 2 glob, 1 wrapped path (src/core/compile.c) | none; would exit 4 | scratch apply: 44 files, 0 added repo-root `../` lines |

Open for the manager: (1) the three families' hand lists still need `--allow-hand` (ADEQ-3 PLAN: a data-suffix filter would cut checkers' 117 `..` lines); (2) kit_notes needs a ruling on the two C strings (emitted-text/abi) and 6+ bytes freed from src/core/CLAUDE.md before it can move; (3) the generator-red-at-base item above gates every family the owner tables name; (4) `design_move_adequacy.py` is opt-in (scripts/tests are not run by any suite today, [SCRIPT-TESTS-RUN]).

Owed runs: none. Last R-n applied: R-1.
