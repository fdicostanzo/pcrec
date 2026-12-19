# COMMON brief — critic round r252 `memfn-landctx2-design` (DESIGN mode, a RE-CHECK)

Read this whole file first, then your own lens brief.

## Scope mandate (binding)
- This is the Mac (aarch64, M1 Max). Touch ONLY the pcrec repo (/Users/claude/pcrec) and pcrec-bench
  (/Users/claude/pcrec-bench), both READ-ONLY. No edits, no commits, no `make`, no suites, no `git checkout`/`worktree`/
  `stash`/`reset` in either repo.
- Scratch ONLY under YOUR lens dir: /var/tmp/pcrec-claude/scratch/crit-memfn-landctx2-design/<lens>/ . Never /tmp,
  $HOME, /Users/fdicostanzo, or another lens's dir. `export PCREC_TMPDIR=<your lens dir>` and `export S=<your lens dir>`
  before running anything from the kit.
- `gcc-16` is GNU gcc (plain `gcc` is clang). Bare `timeout` is GNU. Every pcrec compile runs under `timeout 60`; a
  generated/growth family runs under `/Users/claude/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...`. Mac timings
  are DIRECTIONAL only, never a verdict. The coordinator holds the Mac suite lock for the round; do not touch the lock.
- A hook blocks `cd worktrees/...` chained with other commands: use absolute paths, `git -C`, or a `( cd X && ... )`
  subshell. In zsh a variable holding "git -C dir" does not word-split: use `bash -c` or a shell function.
- COMPILE BUDGET (pcrec compiles + gcc builds of emitted C, total for the round 800): sound 450, checks 150,
  premise 80, fixind 80, ruling 40. A matrix you plan states its PRODUCT next to your cap before you run it.
- Pass patterns in single quotes or via a file; check the `Pattern:` header (first lines) of every emitted file you cite.

## Subject (frozen)
- The design: docs/design/memfn/landctx_design.md, PROPOSED **rev 1**, commit b63117048 (branch lane/memfn-landctx).
  READ IT ONLY from the read-only copy R/subject/landctx_design.md (all paths here are relative to the round dir
  /var/tmp/pcrec-claude/scratch/crit-memfn-landctx2-design/). Line numbers in briefs refer to that copy.
- The previously REVIEWED revision is rev 0 (03a7f61ef): R/subject/landctx_design_rev0.md. The rev 0 -> rev 1 diff:
  R/subject/rev0_to_rev1.diff. Rev 1's own map of r251 findings to sections is its "REVISION 1" table (lines 34-69).
- It answers kit request R-55: a reject-only LEFT CONTEXT check on PRE presence entries ([FLIP-LOSSES] unit 3). It is a
  DESIGN: no code exists for it. The subject branch has NO code change against the build tree.
- PREVIOUS ROUND r251: R/subject/r251_review.md (the draft, the consolidated findings A-X with their critic ids, and the
  KIT MANAGER'S RULING at its end). You MAY also read r251's critic texts:
  `git -C /Users/claude/pcrec show lane/memfn-landctx:docs/dev/reviews/2026-12-19-r251-memfn-landctx-design/<lens>.md`
  (lens = premise, slots, sound, ruling, evidence).
- BUILD TREE (what a build would land on; the tree every "today" claim is about): main = 6c2473822. A built review tree
  of it: /Users/claude/pcrec/worktrees/crit-memfn-landctx2-design (build/pcrec, build/libpcrec.a, build/pcrec-harness,
  gcc-16). Read code THERE (or `git -C /Users/claude/pcrec show 6c2473822:path`). The subject's commands name
  `worktrees/landctx2` and `$SC/...`: re-run them in the REVIEW tree with your own lens dir instead (that worktree is
  DENIED).
- Rulings/ledgers: read ONLY at the freeze: `git -C /Users/claude/pcrec show 6c2473822:docs/dev/decisions.md` (same for
  docs/dev/plan.md, memfn/docs/requests.md, memfn/docs/responses.md, docs/dev/dev_journal.md). Never the live tree.

## Run kit (kit/ — READ-ONLY; copy what you modify into your lens dir). Reused from r251 (same build tree), repointed.
- `kit/rk emit 'PAT' OUTDIR [pcrec flags]` -> OUTDIR/m.c (the emitted matcher, library form) + OUTDIR/fa (find-all).
- `kit/rk fa OUTDIR SUBJECT_FILE [START]` -> rebuilds OUTDIR/fa from OUTDIR/m.c (so a HAND-EDITED m.c is what runs) and
  prints every match "S E" of a find-all loop from START (default 0), then `end`.
- `kit/rk oracle 'PAT' SUBJECT_FILE [START]` -> libpcre2 (the ORACLE) with the same loop.
- `kit/rk cmp 'PAT' OUTDIR SUBJECT_FILE [START]` -> SAME / DIFF (+diff) of fa vs oracle.
- TRACE compiler (built -DPCREC_CAND_TRACE -DMF_TRACE at the build tree): kit/trb/pcrec. `PCREC=<round>/kit/trb/pcrec
  kit/rk emit ...` uses it. `PCREC_MF_ROUTE_TRACE=1 kit/trb/pcrec --features all -p rx -o X.c --pattern 'P'` prints
  MFTRACE/MFPRES lines on stderr (e.g. `(?<=item )done`: `MFPRES PRE DFA_SCAN 4 4 OPTIONAL 0`).
- SPLICE KIT (r251's soundness tools, kit/splice/; `export S=<your lens dir>` first; outputs go to $S/p/<NAME>/):
  - `kit/splice/mk.sh NAME 'PAT' member|run 'CTX'` emits PAT with the review tree, writes the UNSPLICED build `u` and a
    SPLICED build `s` where splice.py applied the context check at EVERY landmark site. CTX = the sets for offsets
    -w..-1, left to right, '|'-separated, each a string of bytes; '*' = all-256 (e.g. `(?<=abc)z` -> 'a|b|c').
    MEMBER: rewrites each `landmark()` memchr statement expression into the loop form; RUN: appends the test to the
    FUNC body's `return cand` condition (or, for a multi-line chain, after the upper-bound line).
  - `kit/splice/sab.sh BASE NEW member|run 'CTX' MODE [ONLY]`: a sabotage splice reusing BASE's m.c. MODE: ok, nobound,
    off1, floorlo; ONLY=k splices only the k-th site. Copy splice.py into your dir to add modes.
  - `python3 -I kit/splice/drill.py NAME NSUBJ [extra subjects...]`: random + biased subjects, START in {0, rand, n},
    `u` and `s` vs the oracle. The driver fag.c runs every subject TWICE, against a PROT_NONE page directly below index
    0 and directly above index n (a read outside [0, n) faults). drill2.py is a variant. kit/splice/plist is r251's
    18-pattern list (ID, pattern, kind, CTX).
  - Sanity at setup: M1 `(?<=abc)z` ok 302 runs 0 diffs; `nobound` sabotage faults (19 crashes, e.g. subject "xz");
    R1 `(?<=item )done` ok 290 runs 0 diffs. These tools are the r251 lens's, not the design's: a mismatch between
    splice.py and the design's text is a finding about the TOOL only if you say which.
- `kit/premise_probe` (+ .c): the r251 COORDINATOR's premise probe (builds presence entries by hand, asks the built kit's
  `kit_presence_check` and `mf_pres_ports`). Output at the build tree (re-run at setup, unchanged):
    M0 control member z omin 0: ACCEPTED rc=0 | M1 member omin -3: refused (`omin` below the attempt start) rc=-1
    M2 member widened terms -3..0: refused ("a member presence span is ONE term") | M3 member one term at offset -1:
    refused ("a presence span's term sits at offset 0") | R0 control run 'done': ACCEPTED | R1 run 'item done' start -5:
    refused ("occurrence-relative (`start` 0)").
  Re-build a modified copy in your dir: `gcc-16 -O1 -std=gnu11 -I<W>/memfn/include -I<W>/memfn/src -o X X.c
  <W>/build/libpcrec.a` (W = the review tree). The same recipe links any probe of kit internals (kit.h).
- FREEZE NOTE: the subject's PREMISE TEST 1 cites docs/dev/lanes/landctx_evidence/premise.c, which is DENIED. Use
  kit/premise_probe instead (it covers the same five arms).

## Documents you MAY read (beyond the review tree's code)
docs/design/memfn/integration.md (§14.5, §14.7, §15.3-15.5, §17, §18, §20), memfn/include/memfn.h, memfn/docs/trace_format.md,
docs/design/dfa_engine/flipcand_design.md (rev 2.4) and flipcand_arch.md rev 3, docs/dev/lanes/flipspike_report.md,
docs/dev/lanes/flipcen_report.md (+ their *_evidence dirs), docs/design/memfn/flag_demote_map.md, the kit's spans_arch.md
rev 3 via `git -C /Users/claude/pcrec show lane/memfn-spans:docs/design/spans_arch.md`, any D-row of decisions.md,
memfn/docs/requests.md and responses.md (at the freeze), docs/design/plan_row_bodies/, docs/dev/guide/ (coding.md,
architecture.md, critics.md), docs/design/CLAUDE.md (standing questions), docs/dev/learnings.md, memfn/CLAUDE.md +
memfn/NOTES.md, .claude/skills/pcrec-memfn-manager/SKILL.md, docs/spec/, tests/ and memfn/tests/ (G2 lives in memfn/tests/g2/).

## DENYLIST (never open, grep, diff or list; exclude from EVERY grep and git diff)
- docs/dev/lanes/landctx2_report.md, landctx2_deliver.txt, landctx2_evidence/ (the fix lane's report)
- docs/dev/lanes/landctx_report.md, landctx_deliver.txt, landctx_evidence/ (rev 0's lane report and probe)
- memfn/docs/journal.md, memfn/docs/wake.md (manager records)
- any `*_rulings.md` of the landctx / landctx2 lanes
- `git log` bodies beyond subject lines; job logs; the box queue; OTHER worktrees under /Users/claude/pcrec/worktrees/
  (above all worktrees/landctx and worktrees/landctx2) except the review tree named above
- the round's coordinator notes: <round>/.coord/ ; other lenses' dirs
Ready excludes: `git grep ... -- ':!memfn/docs/journal.md' ':!memfn/docs/wake.md' ':!docs/dev/lanes/landctx*'`;
plain grep: `--exclude=journal.md --exclude=wake.md --exclude='landctx*' --exclude-dir=landctx_evidence
--exclude-dir=landctx2_evidence --exclude-dir=worktrees --exclude-dir=.coord`.
Your lens's `deliver.txt` is an INPUT: never edit it.

## RULINGS IN FORCE (records at the freeze, 6c2473822)
- `flip-verify-home: agree with lean` — D212 (decisions.md ~10475-10483): (b) is a FILTER (reject only, no proof, no
  search-is-over, no verify request); a union (hull) position crosses marked NOT exact (D168).
- `context-producer-home` — docs/design/plan_row_bodies/REQ-LOOKAROUND.md (top, "2026-11-18 OWNER RULING"), quoted in
  R-55 (requests.md "R-55 (main, 2026-12-15)"): one span widened left, "foobar" with starting index -3.
- `flip-build-go` — D212 addendum 1; census verdict C-b1 PROCEED in docs/dev/dev_journal.md (2026-12-18, "flipcen
  DONE").
- `flip-recovery-bar` — D212 (and its D186 addendum): a losing regime is DISCUSSED with the owner before any narrowing.
- `flip-flag-budget` — D212.
- D211 + addendum 1 (decisions.md ~10462-10473).
- "kit-start: go" (2026-12-19): its ONLY record is main's "Priority note (main, 2026-12-19)" in requests.md. It started
  the kit's session; it is NOT a build go.
- The KIT MANAGER's r251 ruling (end of R/subject/r251_review.md). Its five points: every disposition accepted as
  drafted; W drops the `b0` threshold form; Q-5 withdrawn as an OWED rewording; units renamed LC-0/LC-1a/LC-1b/LC-2;
  the spec hunks are owned by pcrec's unit 4 ("The design names them; the kit writes the kit-side ones").
- Main rules the subject's owner questions Q-1, Q-2, Q-3, Q-4, Q-6, Q-7 after this round: review each recommendation
  on its MERITS (the ruling lens owns them).
The RULING lens alone verifies owner and record quotes word for word; the others cite them without re-checking.

## Interim facts the subject states (do not rediscover as findings)
- No build go; this round precedes any build. pcrec states no context today (unit 4 is main's, later), so before unit
  4 every site is PC2 and no corpus byte moves.
- Mac numbers are directional; the verdict regime is pcrec's (b)1 on Linux.

## RE-CHECK STATUS LINES (binding)
r251's consolidated findings are A-X (critic ids in R/subject/r251_review.md, "By-id completeness"). Your lens brief
names the ids IN YOUR SCOPE. For EACH, write one line in your file's `## Status of r251 findings` section:
`<id> (<critic ids>): FIXED | PARTLY | OPEN — <one-line reason, with the rev 1 line(s)>`. PARTLY/OPEN also gets a
finding. A NEW defect that rev 1's fix introduced is a finding of your lens, not a status.

## Output format (binding)
- Your findings file `<lens>/findings.md` is PRE-CREATED (headings only): APPEND to it (Edit, or `cat >>`); NEVER
  overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty). Append each
  finding THE MOMENT you have it, one append per finding.
- Each finding: id `<LENS>-n` (PREMISE-, FIXIND-, SOUND-, CHECKS-, RULING-); CONFIRMED (with repro: input, command,
  observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc /
  design); effort; blast radius; the subject's line or section AND the code file:line. A finding against a ruled D-row
  cites the row and argues, or is dropped.
- Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD`. PROBED-AND-HELD lists what you checked that held, with
  case counts. State the MINIMUM/MAXIMUM witness length (w, subject length) your probes reached.
- LAST: append the line `CRITIC COMPLETE` under the `## End` heading, then run
  `/Users/claude/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-claude/scratch/crit-memfn-landctx2-design --deliver /var/tmp/pcrec-claude/scratch/crit-memfn-landctx2-design/<lens>/deliver.txt <lens>`
  It PASSES only on "lanecheck: DONE rc=0" ("DONE rc=1" is a failure: fix the form and re-run).
- Final reply: at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the
  CRITIC COMPLETE line in your file is the delivery. If your findings-file append is REFUSED, SendMessage your findings
  to the coordinator at once, marked "relayed".
