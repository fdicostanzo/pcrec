# COMMON brief: critic round r115, topic predfold1131 (design mode)

Read this whole file first. You are ONE read-only critic of a blinded, adversarial review. Your lens brief (a
separate short prompt) gives you ONE question; stay inside it.

## Scope mandate (binding)

- Touch only the pcrec repository, and in practice only the frozen copies named below. Never pcrec-bench.
- WRITE only under your own lens directory `R=/var/tmp/pcrec-pcrec/scratch/crit-predfold1131/<LENS>/` (scratch
  scripts, outputs). Never edit anything in `/home/pcrec/projects/pcrec` (the repository), in `R/subject/` or
  `R/ctree/` (shared, read-only inputs), or another lens's directory.
- Never run `make`, never queue box jobs. Run python only as single-process `timeout 900 python3 -I ...` in the
  foreground. Never `rm -rf`. Never `cd X && ...` in a chained command (a hook blocks it): use absolute paths,
  `git -C DIR`, or a `(cd X && ...)` subshell.
- Pass patterns in single quotes or via a file; shell quoting eats backslashes.
- Your `deliver.txt` and anything under `R/subject/` are INPUTS: never write them.

## The subject (frozen)

The predicate-language design documents `docs/design/predicates/` (core.md, library.md, parked.md and their
`_details.md` partners; their format: `R/subject/doc_format.md`). DESIGN ONLY: no product code exists. Changed by
TWO folds of the owner's 2026-11-28 rulings:
- BEFORE = 0e9b4366c; FOLD 1 tip (lane predfold1130: group-over-hole, gate-beside-direct-branch,
  reference-placed-twice, argument-level-names, caller-reads-placed-part, last-placement-warning) = 10cc6fde1;
  AFTER = FREEZE = 1afeaa30ca73f5eddbb8830300cb066ffeff3426 (lane predfold1131: argument-kinds, symbol-two-names,
  chain-setting parked).

Read-only copies, all under `/var/tmp/pcrec-pcrec/scratch/crit-predfold1131/R/subject/`:
- `before/*.md`, `after/*.md` (the six documents at BEFORE and FREEZE)
- `predicates.diff` (BEFORE..FREEZE, 1,721 lines), `predicates_fold1130_only.diff`, `predicates_fold1131_only.diff`
- `record_rulings_range.md`: THE REQUIREMENTS. The record of the owner's words
  (`docs/design/plan_row_bodies/COND-FAMILY.md` at the freeze), from "### 2026-11-28 OWNER RULING —
  group-over-hole" to the end (356 lines). `COND-FAMILY_at_freeze.md` is the whole record (13,350 lines) for the
  EARLIER rulings these revise: 2026-11-27 param-reference, caller-label-export, label-needs-mark, group-node,
  one-path, gate-beside-direct; 2026-11-28 morning label-names-gate, argument-is-gate, part-of-argument,
  last-placement, same-path-last, the stacked-labels correction (sent-over-body-label), list-opens-one-step. Find
  them with `grep -n '^### 2026-11-2[78]' R/subject/COND-FAMILY_at_freeze.md`.

How to read the record (binding):
- The ONLY source of a ruling is an entry classed RULING: the statement AS ASKED that it quotes, and his verbatim
  words. Entries classed LEAN, DISCUSSION or PROPOSAL are his words but NOT rulings; their stated principles and
  proposed spellings may be quoted as his.
- Text marked "the manager's reading" (or "for the lane/fold to test") is NOT a ruling. A document that states one
  as ruled is a finding; a document that states one as a reading, tested, is correct.
- Two rulings changed the same day: argument-kinds line 3 ("A body does not read the symbol it sets") is WITHDRAWN
  by symbol-two-names; chain-setting (`[a = b = A]`) was ruled and then DROPPED by him ("Drop chain until we find a
  use case": parked). His proposed spellings `a=`, `=date`, `=(=year)` replace `a:` and `((=year))` in every
  CURRENT statement and printed program; quotes of his older words and history entries keep the old spelling.

A runnable tree: `R/ctree/` is a git clone checked out at the FREEZE (branch `lane/pred-rev28` set to it), with the
denied files deleted from its working tree. Its `.git` still holds every object: never `git show`/`git log -p` a
denied path. Use it to run the evidence and the lint, e.g.
`(cd /var/tmp/pcrec-pcrec/scratch/crit-predfold1131/R/ctree && PREDFOLD1131_LIGHT=1 PREDFOLD1131_SUCCDIR=<an EMPTY dir under your lens dir> timeout 900 python3 -I -B docs/dev/lanes/predfold1131_evidence/predfold1131_model.py)`.
Read `R/ctree/docs/dev/lanes/predfold1130_evidence/CLAUDE.md` and `.../predfold1131_evidence/CLAUDE.md` for the
models' switches (CENSUS, SABOTAGE, LIGHT) and their known limits.

## The evidence, as re-run by the coordinator at the freeze

A model's verdict is its LAST LINE (`<model>: N checks, F failed`); an exit code is not evidence.
- `predfold1131_model.py` LIGHT at the freeze: `predfold1131_model: 8 checks, 0 failed` (RULE1131 26 programs;
  CENSUS1131 586 printed programs, 162 the evidence reader cannot parse; SWEEP1131 498 lines: DIFF 7, REFUSED 52,
  same 438; ERRSWEEP1131 157 error lines, 51 FALLBACK refusals; SPELL1131 old spellings now 0, control 68;
  QUOTES1131 9 bullets 20 spans; TAGS1131; READINGS1131 12 readings). The full run (with SUCCESSOR) is the
  coordinator's.
- `predfold1130_model.py` LIGHT at its own tip 10cc6fde1: `8 checks, 0 failed`; at the FREEZE it reads 2 failed
  (SWEEP1130, ERRSWEEP1130), both declared by predfold1131's `predfold1131_succ_decl.tsv` (the respelling).
- `python3 -I scripts/pred_doc_lint.py` at the freeze: `pred_doc_lint: checks passed 11141, failed 0`.
Note what the evidence does NOT judge: REFUSED/unparsed/FALLBACK lines were never run by any model; a printed line
there is checked only by your hand derivation. The writers' stated limits to test AGAINST THE DOCUMENTS, not the
model: the walker cannot judge `pair.x.d` (it reads it legal; the ruling makes it an error); `hits`' `hit` is
checked by verdict only; a path through a symbol's call (`S.a`) and `$a` on a symbol are not modelled; TWO1131's
shared-name case is modelled for a `[a = X]` placement only. Ask of any check you lean on whether it can fail:
the models' ORDER/control switches (`X1130[0]`, `X1131[0]` off = the previous model) guard only what they reverse.

## Your method

- To run a printed program's answer, translate it to python `re` by hand (labels to named groups) and run it with
  `timeout 900 python3 -I`; the documents' three modes are WHOLE (fullmatch), SEARCHED (first match by search,
  leftmost) and FIND-ALL (every non-overlapping match); quote the document's own sentence for each mode rule you
  apply (core.md states them) rather than this paraphrase.
- Re-derive each verdict FROM THE RULED WORDS before reading the document's verdict or the model; then compare.
- State the MINIMUM WITNESS LENGTH your probes reached where it matters (a 0/0/0 below a witness's length is not
  evidence).
- Only the RULING lens verifies the owner's quotes word for word against the record; the other lenses cite them
  without re-checking.

## Denylist (never read, never grep into, never `git show`)

`docs/dev/lanes/predfold1130_report.md`, `predfold1131_report.md`, `predfix114_report.md`, `predfold1129_report.md`;
every file under `docs/dev/reviews/` whose name contains `pred`; `docs/dev/pred/wake.md`, `journal.md`,
`owner.md`, `to_main.md`; git log bodies beyond subject lines (`git log --format=%s` only); other worktrees; the
box queue; the coordinator's notes `/var/tmp/pcrec-pcrec/scratch/crit-predfold1131/.coord/` and `R/tree/`
(coordinator-only). Other lenses' directories while the round runs. In a plain `grep -r` over `R/ctree`, add
`--exclude-dir=.git --exclude-dir=reviews`.

## Output format (binding)

Your findings file `<LENS>/findings.md` ALREADY EXISTS (pre-created with its headings). APPEND to it (the Edit tool
inserting above `## PROBED-AND-HELD`, or a shell `cat >> ` heredoc for the held section); NEVER overwrite it with
Write (the harness refuses a subagent's whole-file Write and the file stays empty). Append each finding THE MOMENT
you have it, one append per finding.

Each finding, under `## Findings` (ABOVE `## PROBED-AND-HELD`, never under it):
- id `<LENS>-n`; CONFIRMED (with a repro: the input, the command or the quoted lines, observed vs expected) or
  SUSPECTED (what would confirm it);
- severity: answer (a printed answer or legality is wrong) / design (a rule is wrong, missing, contradicts a ruling
  or another rule) / doc (text, cite, quote, marking) / maintenance;
- effort; blast radius (how many sites; give the grep count); file:line in `R/subject/after/` or the § slug.
- A finding against a RULED entry cites the entry and argues, or is dropped.
The file ends with `## PROBED-AND-HELD` (what you checked and found right, with case counts), then the single line
`CRITIC COMPLETE` as your LAST write.

Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-predfold1131 --deliver /var/tmp/pcrec-pcrec/scratch/crit-predfold1131/<LENS>/deliver.txt <LENS>`
and fix your file until it prints `lanecheck: DONE rc=0` (it prints `DONE rc=1` on a failure). Then end.
Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the
`CRITIC COMPLETE` line in your file is the delivery. If a write to your findings file is REFUSED, do not route
around the refusal: return your findings as your final text, marked "relayed".
