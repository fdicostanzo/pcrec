# COMMON brief — critic round r253 `memfn-landctx3-design` (DESIGN mode, a SIZED RE-CHECK)

Read this whole file first, then your own lens brief. Round dir (all relative paths below are from it):
/var/tmp/pcrec-claude/scratch/crit-memfn-landctx3-design/

## Scope mandate (binding)
- This is the Mac (aarch64, M1 Max). Touch ONLY the pcrec repo (/Users/claude/pcrec) and pcrec-bench
  (/Users/claude/pcrec-bench), both READ-ONLY. No edits, no commits, no `make`, no suites, no `git checkout`/`worktree`/
  `stash`/`reset` in either repo.
- Scratch ONLY under YOUR lens dir: <round>/<lens>/ . Never /tmp, $HOME, /Users/fdicostanzo, or another lens's dir.
  `export PCREC_TMPDIR=<your lens dir>` and `export S=<your lens dir>` before running anything from the kit.
- `gcc-16` is GNU gcc (plain `gcc` is clang). Bare `timeout` is GNU. Every pcrec compile runs under `timeout 60`; a
  generated/growth family runs under `/Users/claude/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...`. Mac timings
  are DIRECTIONAL only, never a verdict. The COORDINATOR holds the Mac suite lock for the whole round; never touch
  /Users/claude/pcrec/worktrees/.mac-suite.lock.
- A hook blocks `cd worktrees/...` chained with other commands: use absolute paths, `git -C`, or a `( cd X && ... )`
  subshell. In zsh a variable holding "git -C dir" does not word-split: use `bash -c` or a shell function.
- COMPILE BUDGET (pcrec compiles + gcc builds of emitted C or harness copies; total for the round 700): premise-fixind
  400, checks 300. A matrix you plan states its PRODUCT next to your cap before you run it (e.g. `40 patterns x 2 trees
  x 2 encodings = 160; cap 400`).
- Pass patterns in single quotes or via a file; check the `Pattern:` header (first lines) of every emitted file you cite.

## Subject (frozen)
- The design: docs/design/memfn/landctx_design.md, PROPOSED **rev 2**, commit 1e27bbf70 (branch lane/memfn-landctx).
  READ IT ONLY from the read-only copy R/subject/landctx_design.rev2.md. Line numbers in briefs refer to that copy.
- The previously REVIEWED revision is rev 1 (b63117048): R/subject/landctx_design.rev1.md. THE REV 1 -> REV 2 DIFF:
  R/subject/rev1_to_rev2.diff (scope your reading with it). Rev 2's own map of r252 findings to sections is its
  "REVISION 2" table (lines 43-73); every rev 2 correction is marked inline `[r252 Fn]`.
- It answers kit request R-55: a reject-only LEFT CONTEXT check on PRE presence entries ([FLIP-LOSSES] unit 3). It is a
  DESIGN: no code exists for it. The subject branch has NO code change against the build tree.
- PREVIOUS ROUNDS: R/subject/r252_review.md (r252's draft: findings F1-F19 with critic ids, and the KIT MANAGER'S
  RULING at its end) and R/subject/r251_review.md. You MAY read their critic texts:
  `git -C /Users/claude/pcrec show lane/memfn-landctx:docs/dev/reviews/2026-12-19-r252-memfn-landctx2-design/<lens>.md`
  (lens = premise, fixind, sound, checks, ruling; the r251 dir likewise).
- BUILD TREE (what a build would land on; every "today" claim is about it): main = 6c2473822. A built review tree of
  it: /Users/claude/pcrec/worktrees/crit-memfn-landctx3-design (build/pcrec, build/libpcrec.a, build/pcrec-harness,
  built with gcc-16). Read code THERE (or `git -C /Users/claude/pcrec show 6c2473822:path`). The subject's commands
  name `worktrees/landctx3` / `worktrees/landctx2` and `$SC/...`: re-run them in the REVIEW tree with your own lens dir
  instead (those worktrees are DENIED). origin/main has since gained one dev_journal line (ea27ee01c, no code); ignore it.
- Rulings/ledgers: read ONLY at the freeze. Copies: R/subject/docs_dev_decisions.md, docs_dev_plan.md,
  memfn_docs_requests.md, memfn_docs_responses.md, docs_dev_dev_journal.md (all = 6c2473822, identical at the subject
  commit). Or `git -C /Users/claude/pcrec show 6c2473822:<path>`. Never the live tree.

## Run kit (kit/ — READ-ONLY; copy what you modify into your lens dir). Reused from r252 (same build tree), repointed.
- `kit/rk emit 'PAT' OUTDIR [pcrec flags]` -> OUTDIR/m.c (matcher, library form) + OUTDIR/fa (find-all binary).
  `kit/rk fa OUTDIR SUBJECT_FILE [START]` rebuilds fa from OUTDIR/m.c (a HAND-EDITED m.c is what runs) and prints
  every match "S E", then `end`. `kit/rk oracle 'PAT' SUBJECT_FILE [START]` = libpcre2, same loop.
  `kit/rk cmp 'PAT' OUTDIR SUBJECT_FILE [START]` -> SAME / DIFF.
- TRACE compiler (-DPCREC_CAND_TRACE -DMF_TRACE at the build tree): kit/trb/pcrec (`PCREC=<round>/kit/trb/pcrec kit/rk
  emit ...`). `PCREC_CAND_TRACE=1 PCREC_MF_ROUTE_TRACE=1 kit/trb/pcrec --features all -p rx -o X.c --pattern 'P'`
  prints CANDTRACE / MFTRACE / FD ... slot=PRES / MFPRES lines on stderr. A trace kit library to link probes:
  kit/trb/libpcrec.a.
- SPLICE KIT (kit/splice/; `export S=<your lens dir>` first; outputs in $S/p/<NAME>/): `kit/splice/mk.sh NAME 'PAT'
  member|run 'CTX'` (unspliced `u`, spliced `s`; CTX = sets for offsets -w..-1, '|'-separated, '*' = all-256);
  `kit/splice/sab.sh BASE NEW member|run 'CTX' MODE [ONLY]` (MODE ok|nobound|off1|floorlo);
  `python3 -I kit/splice/drill.py NAME NSUBJ` (random+biased subjects, START in {0,rand,n}, guard pages below 0 and
  above n; u and s vs the oracle). kit/splice/plist = 18 patterns. These are r251/r252 lens tools, not the design's.
- kit/checks_r252/: r252's CHECKS lens tools (its own splice.py with sabotage modes, fag.c, drill.py, sab.sh, and
  kexact.c, the kit-level EXACT vs ONE-SIDED harness that calls a run FUNC directly). Copy into your dir to use.
- `kit/premise_probe` (+ .c): hand-built presence entries against the built kit (`kit_presence_check`,
  `mf_pres_ports`). Re-build a modified copy: `gcc-16 -O1 -std=gnu11 -I<W>/memfn/include -I<W>/memfn/src -o X X.c
  <W>/build/libpcrec.a` (W = the review tree). The same recipe links any probe of kit internals (kit.h).
- SANITY at setup (coordinator, this round): M1 `(?<=abc)z` ok 2216 runs 0 diffs 0 faults; `nobound` sabotage faults;
  R1 `(?<=item )done` ok 2270 runs 0 diffs; premise_probe's six arms unchanged.

## Committed evidence the subject cites (re-run by the coordinator at setup)
- docs/dev/lanes/landctx3_evidence/ (the F1 PREMISE TEST 3 kit): read-only copies in R/evidence/ (f1_premise.sh,
  f1_premise.out, f1_rev1sub.py). RE-RUN at the build tree: output IDENTICAL to the committed f1_premise.out (T compiles
  all five witnesses; the `rev1sub` plant fails `mf_define` on 4 of 5, `(?<=abc)z` compiles). A built rev1sub plant
  exists for the premise-fixind lens only (named in its brief). Re-run command: `SC=<dir holding trb/ and rev1sub/>
  TREE=<review tree> sh R/evidence/f1_premise.sh`. Its exit code is not evidence; its per-witness lines are.

## Documents you MAY read (beyond the review tree's code)
docs/design/memfn/integration.md, memfn/include/memfn.h, memfn/docs/trace_format.md, docs/design/dfa_engine/
flipcand_design.md and flipcand_arch.md, docs/dev/lanes/flipspike_report.md, docs/dev/lanes/flipcen_report.md (+ their
*_evidence dirs), docs/design/memfn/flag_demote_map.md, any D-row of decisions.md, requests.md/responses.md (at the
freeze), docs/design/plan_row_bodies/, docs/dev/guide/ (coding.md, architecture.md incl. its register, critics.md),
docs/design/CLAUDE.md, docs/dev/learnings.md, memfn/CLAUDE.md + memfn/NOTES.md, docs/spec/, tests/, memfn/tests/
(G2: memfn/tests/g2/), scripts/ (read only).

## DENYLIST (never open, grep, diff or list; exclude from EVERY grep and git diff)
- docs/dev/lanes/landctx3_report.md, landctx3_deliver.txt (this revision's lane report)
- docs/dev/lanes/landctx2_*, landctx_* (report, deliver), landctx_evidence/ and landctx2_evidence/ (earlier lanes).
  docs/dev/lanes/landctx3_evidence/ is ALLOWED only via R/evidence/.
- memfn/docs/journal.md, memfn/docs/wake.md (manager records); any `*_rulings.md` of the landctx lanes
- `git log` bodies beyond subject lines; job logs; the box queue; OTHER worktrees under /Users/claude/pcrec/worktrees/
  (above all worktrees/landctx, landctx2, landctx3) except the review tree named above
- the round's coordinator notes <round>/.coord/ ; other lenses' dirs
Ready excludes: `git grep ... -- ':!memfn/docs/journal.md' ':!memfn/docs/wake.md' ':!docs/dev/lanes/landctx*'`;
plain grep: `--exclude=journal.md --exclude=wake.md --exclude='landctx*' --exclude-dir='landctx*'
--exclude-dir=worktrees --exclude-dir=.coord`.
Your lens's `deliver.txt` is an INPUT: never edit it.

## RULINGS IN FORCE (records at the freeze, 6c2473822)
- `flip-verify-home` — D212 (decisions.md, the D212 row): (b) is a FILTER (reject only, no proof, no search-is-over,
  no verify request).
- `context-producer-home` — docs/design/plan_row_bodies/REQ-LOOKAROUND.md ("2026-11-18 OWNER RULING"), quoted in R-55
  (requests.md "R-55 (main, 2026-12-15)"): one span widened left, "foobar" with starting index -3.
- `flip-build-go` — D212 addendum 1; C-b1 PROCEED in docs/dev/dev_journal.md (2026-12-18, "flipcen DONE").
- `flip-recovery-bar` — D212: a losing regime is DISCUSSED with the owner before any narrowing.
- D211 + addendum 1.
- "kit-start: go" is NOT a build go (record: main's "Priority note (main, 2026-12-19)" in requests.md).
- The KIT MANAGER's rulings at the end of R/subject/r251_review.md and R/subject/r252_review.md bind as written there.
- A reading by the kit manager made AFTER the subject's commit (record: the launch message of this round): "the
  subject's F11 reading is CONFIRMED. Kit-side spec hunks for the deny ROW land at LC-1b, where the row first becomes
  caller-observable (D80). EFFECT hunks (match_api §6.3.7¶11 and the like) land with pcrec's unit 4. This refines r251
  ruling K; it does not reverse it." (The coordinator maps it onto the subject; not your scope.)
- Main rules the owner questions Q-1/2/3/4/7/8/9/10 after this round: review a recommendation on its MERITS only where
  your lens's question reaches it.

## Interim facts the subject states (do not rediscover as findings)
- No build go; this round precedes any build. pcrec states no context today (unit 4 is main's, later), so before unit 4
  every site is PC2 and no corpus byte moves.
- Mac numbers are directional; the verdict regime is pcrec's (b)1 on Linux.

## RE-CHECK STATUS LINES (binding)
r252's consolidated findings are F1-F19 (critic ids in R/subject/r252_review.md). Your lens brief names the ids IN
YOUR SCOPE. For EACH, write one line in your file's `## Status of r252 findings` section:
`<id> (<critic ids>): FIXED | PARTLY | OPEN — <one-line reason, with the rev 2 line(s)>`. PARTLY/OPEN also gets a
finding. A NEW defect that rev 2's fix introduced is a finding of your lens, not a status.

## Output format (binding)
- Your findings file `<lens>/findings.md` is PRE-CREATED (headings only): APPEND to it (Edit, or `cat >>`); NEVER
  overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty). Append each
  finding THE MOMENT you have it, one append per finding.
- Each finding: id `<LENS>-n` (PFX- for premise-fixind, CHECKS- for checks); CONFIRMED (with repro: input, command,
  observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc /
  design); effort; blast radius; the subject's line or section AND the code file:line. A finding against a ruled D-row
  or a kit-manager ruling cites it and argues, or is dropped.
- Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD`. PROBED-AND-HELD lists what you checked that held, with
  case counts. State the MINIMUM/MAXIMUM witness length (w, subject length) your probes reached.
- LAST: append the line `CRITIC COMPLETE` under the `## End` heading, then run
  `/Users/claude/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-claude/scratch/crit-memfn-landctx3-design --deliver /var/tmp/pcrec-claude/scratch/crit-memfn-landctx3-design/<lens>/deliver.txt <lens>`
  It PASSES only on "lanecheck: DONE rc=0" ("DONE rc=1" is a failure: fix the form and re-run).
- Final reply: at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the
  CRITIC COMPLETE line in your file is the delivery. If your findings-file append is REFUSED, SendMessage your findings
  to the coordinator at once, marked "relayed".
