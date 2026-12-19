# COMMON brief — critic round r251 `memfn-landctx-design` (DESIGN mode)

Read this whole file first, then your own lens brief.

## Scope mandate (binding)
- This is the Mac (aarch64, M1 Max). Touch ONLY the pcrec repo (/Users/claude/pcrec) and pcrec-bench
  (/Users/claude/pcrec-bench), both READ-ONLY. No edits, no commits, no `make`, no suites, no `git checkout`/`worktree` in
  either repo.
- Scratch ONLY under YOUR lens dir: /var/tmp/pcrec-claude/scratch/crit-memfn-landctx-design/<lens>/ . Never /tmp, $HOME,
  /Users/fdicostanzo, or another lens's dir. Set `PCREC_TMPDIR` to your lens dir for anything that reads it.
- `gcc-16` is GNU gcc (plain `gcc` is clang). Bare `timeout` is GNU. Every pcrec compile runs under `timeout 60` (a
  generated/growth family: `/Users/claude/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...`). Mac timings are
  DIRECTIONAL only, never a verdict. The coordinator holds the Mac suite lock for you; do not touch the lock file.
- A hook blocks `cd worktrees/...` chained with other commands: use absolute paths, `git -C`, or a `( cd X && ... )` subshell.
- COMPILE BUDGET (pcrec compiles + gcc builds of emitted C, total for the whole round 700): premise 60, slots 60,
  sound 400, ruling 40, evidence 140. A matrix you plan states its PRODUCT before you run it.
- Pass patterns in single quotes or via a file; check the `Pattern:` header (first lines) of every emitted file you cite.

## Subject (frozen)
- The design: docs/design/memfn/landctx_design.md, PROPOSED rev 0, commit 03a7f61ef (branch lane/memfn-landctx).
  READ IT ONLY from the read-only copy: /var/tmp/pcrec-claude/scratch/crit-memfn-landctx-design/R/subject/landctx_design.md
  (line numbers below refer to it). It answers kit request R-55: a reject-only LEFT CONTEXT check on PRE presence
  entries ([FLIP-LOSSES] unit 3). It is a DESIGN: no code exists for it.
- BUILD TREE (what a build would land on, and the tree the design's "today" claims are about): main = 6c2473822
  (= the kit's branch lane/memfn-r51; no code difference). A built review tree of it:
  /Users/claude/pcrec/worktrees/crit-memfn-landctx-design (build/pcrec, build/libpcrec.a, build/pcrec-harness). Read code
  THERE (or `git -C /Users/claude/pcrec show 6c2473822:path`).
- Rulings/ledgers: read ONLY at the freeze: `git -C /Users/claude/pcrec show 6c2473822:docs/dev/decisions.md` (same for
  docs/dev/plan.md, memfn/docs/requests.md, memfn/docs/responses.md, docs/dev/dev_journal.md). Never the live tree.

## Run kit (/var/tmp/pcrec-claude/scratch/crit-memfn-landctx-design/kit/ — READ-ONLY; copy what you modify into your lens dir)
- `kit/rk emit 'PAT' OUTDIR [pcrec flags]` -> OUTDIR/m.c (the emitted matcher, library form) + OUTDIR/fa (find-all).
- `kit/rk fa OUTDIR SUBJECT_FILE [START]` -> rebuilds OUTDIR/fa from OUTDIR/m.c (so a HAND-EDITED m.c is what runs) and
  prints every match "S E" of a find-all loop from START (default 0), then `end`.
- `kit/rk oracle 'PAT' SUBJECT_FILE [START]` -> libpcre2 (the ORACLE) with the same loop.
- `kit/rk cmp 'PAT' OUTDIR SUBJECT_FILE [START]` -> SAME / DIFF (+diff) of fa vs oracle.
- `PCREC=/var/tmp/pcrec-claude/scratch/crit-memfn-landctx-design/kit/trb/pcrec kit/rk emit ...` uses the TRACE compiler
  (built -DPCREC_CAND_TRACE -DMF_TRACE). `PCREC_MF_ROUTE_TRACE=1 kit/trb/pcrec --features all -p rx -o X.c --pattern 'P'`
  prints MFPRES/MFROUTED lines on stderr, e.g. for `(?<=item )done`: `MFPRES PRE DFA_SCAN 4 4 OPTIONAL 0`.
- `kit/premise_probe.c` (+ binary `kit/premise_probe`): the COORDINATOR's own premise probe (the lane's own probe is
  denied). It builds presence entries by hand and asks the built kit's `kit_presence_check` and `mf_pres_ports`.
  Its output at the build tree:
    M0 control member z omin 0: ACCEPTED rc=0 | M1 member z omin -3: refused (omin below the attempt start) rc=-1
    M2 member widened terms -3..0: refused ("a member presence span is ONE term") rc=-1
    M3 member one term at offset -1: refused ("a presence span's term sits at offset 0") rc=-1
    R0 control run 'done' start 0: ACCEPTED rc=0 | R1 run 'item done' start -5: refused ("occurrence-relative (`start` 0)") rc=-1
  Re-build a modified copy in your dir with: `gcc-16 -O1 -std=gnu11 -I<W>/memfn/include -I<W>/memfn/src -o X X.c
  <W>/build/libpcrec.a` (W = the review tree). The same recipe links any probe of kit internals (kit.h).
- Sample outputs exist in kit/t/ (abcz/, itemdone/): read-only.

## Documents you MAY read (beyond the review tree's code)
docs/design/memfn/integration.md (§14.5, §14.7, §15.3-15.5, §17, §18, §20), memfn/include/memfn.h, memfn/docs/trace_format.md,
docs/design/dfa_engine/flipcand_design.md (rev 2.4 at the freeze; STATUS line reads PROPOSED rev 2.4) and flipcand_arch.md
rev 3, docs/dev/lanes/flipspike_report.md, docs/dev/lanes/flipcen_report.md (+ their *_evidence dirs), the kit's
spans_arch.md rev 3 via `git -C /Users/claude/pcrec show lane/memfn-spans:docs/design/spans_arch.md` (ACCEPTED; reviews
r238/r239 in docs/dev/reviews/), decisions D146 D147 D157 D168 D186 D195 D198 D207 D210 D211 D212 (and any other D-row),
memfn/docs/responses.md and requests.md (at the freeze), docs/dev/guide/ (coding.md, architecture.md, critics.md),
docs/design/CLAUDE.md (standing questions), memfn/CLAUDE.md + memfn/NOTES.md, docs/spec/.

## DENYLIST (never open, grep, diff or list; exclude from EVERY grep and git diff)
- docs/dev/lanes/landctx_report.md, docs/dev/lanes/landctx_deliver.txt, docs/dev/lanes/landctx_evidence/ (the lane's
  report and premise probe; use kit/premise_probe instead)
- memfn/docs/journal.md, memfn/docs/wake.md
- any docs/dev/reviews/ file on this subject (none exists), any `*_rulings.md` of the landctx lane
- `git log` bodies beyond subject lines; job logs; the box queue; OTHER worktrees under /Users/claude/pcrec/worktrees/
  (above all worktrees/landctx) except the review tree named above
- the round's coordinator notes: /var/tmp/pcrec-claude/scratch/crit-memfn-landctx-design/.coord/ ; other lenses' dirs
Ready excludes: `git grep ... -- ':!memfn/docs/journal.md' ':!memfn/docs/wake.md' ':!docs/dev/lanes/landctx*'`;
plain grep: `--exclude=journal.md --exclude=wake.md --exclude='landctx_*' --exclude-dir=landctx_evidence --exclude-dir=worktrees`.

## RULINGS IN FORCE that the subject rests on (records at the freeze)
- `flip-verify-home: agree with lean` — D212 (decisions.md ~line 10478, and its "Decision (D161 add. 16 addendum)"):
  (b) is a FILTER (reject only, no proof, no search-is-over, no verify request); "A union (hull) position (b) states
  crosses marked NOT exact (D168), so a later proof reader cannot misread it."
- `context-producer-home` — record docs/design/plan_row_bodies/REQ-LOOKAROUND.md (top, "2026-11-18 OWNER RULING"),
  quoted in R-55 (requests.md ~line 1137): one span widened left, "foobar" with starting index -3.
- `flip-build-go` — D212 addendum 1; the census verdict C-b1 PROCEED is in docs/dev/dev_journal.md (2026-12-18,
  "flipcen DONE"). Its item 3 / the owner's "kit work is not held" scope ruling are in the same addendum.
- `flip-recovery-bar` — D212 (and its D186 addendum): a losing regime is DISCUSSED with the owner before any narrowing.
- `flip-flag-budget` — D212: no public flag bit at design time.
- D211 + addendum 1 (the class-run STAY seam rulings; DIS-5 walker kind on the ADVANCE site at RM-1).
- The owner's "kit-start: go" (2026-12-19): its ONLY record is main's priority note in requests.md ("Priority note
  (main, 2026-12-19)"). It started the kit's session; it is NOT a build go.
- R-55 itself: requests.md "R-55 (main, 2026-12-15)" incl. its **Gate** paragraph, and the priority note.
The RULING lens alone verifies owner quotes word for word against the record; the others cite them without re-checking.

## Interim facts the subject states (do not rediscover as findings)
- No build go; this round precedes any build. pcrec states no context today (unit 4 is main's, later).
- Mac numbers are directional; the verdict regime is pcrec's (b)1 on Linux.

## Output format (binding)
- Your findings file is PRE-CREATED (headings only): APPEND to it (Edit, or `cat >>`); NEVER overwrite it with Write
  (the harness refuses a subagent's whole-file Write and the file stays empty). Append each finding THE MOMENT you have
  it, one append per finding.
- Each finding: id `<LENS>-n`; CONFIRMED (with repro: input, command, observed vs expected) or SUSPECTED (what would
  confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; the subject's line
  or section AND the code file:line. A finding against a ruled D-row cites the row and argues, or is dropped.
- Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD`. PROBED-AND-HELD lists what you checked that held, with
  case counts. State the MINIMUM/MAXIMUM witness length (w, subject length) your probes reached.
- Write your scratch only in your lens dir. The deliver file `<lens>/deliver.txt` is an INPUT: never edit it.
- LAST: append the line `CRITIC COMPLETE` under the `## End` heading, then run
  `/Users/claude/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-claude/scratch/crit-memfn-landctx-design --deliver /var/tmp/pcrec-claude/scratch/crit-memfn-landctx-design/<lens>/deliver.txt <lens>`
  It PASSES only on "lanecheck: DONE rc=0" ("DONE rc=1" is a failure: fix the form and re-run).
- Final reply: at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the
  CRITIC COMPLETE line in your file is the delivery. If your findings-file append is REFUSED, SendMessage your findings
  to the coordinator at once, marked "relayed".
