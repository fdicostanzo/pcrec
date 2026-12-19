# COMMON brief — critic round r254 `memfn-landctx4-design` (DESIGN mode, a SIZED ONE-CRITIC RE-CHECK)

Read this whole file first, then your lens brief. Round dir (relative paths below are from it):
/var/tmp/pcrec-claude/scratch/crit-memfn-landctx4-design/

## Scope mandate (binding)
- This is the Mac (aarch64). Touch ONLY the pcrec repo (/Users/claude/pcrec) and pcrec-bench
  (/Users/claude/pcrec-bench), both READ-ONLY. No edits, no commits, no `make` in either repo, no suites, no
  `git checkout`/`worktree`/`stash`/`reset`. You never run `make` anywhere except as stated under "Run kit" (you may
  `gcc-16` single files and link probes).
- Scratch ONLY under YOUR lens dir: <round>/fixind/ . Never /tmp, $HOME, /Users/fdicostanzo, or another dir.
  `export PCREC_TMPDIR=<round>/fixind` and `export S=<round>/fixind` before running anything from the kit.
- `gcc-16` is GNU gcc (plain `gcc` is clang). Bare `timeout` is GNU. Every pcrec compile runs under `timeout 60`; a
  generated/growth family under `/Users/claude/pcrec/scripts/watchdog -s 120 -m 4g -S fixind -- ...`. Mac timings are
  directional only. The COORDINATOR holds the Mac suite lock for the round; never touch
  /Users/claude/pcrec/worktrees/.mac-suite.lock.
- A hook blocks `cd worktrees/...` chained with other commands: use absolute paths, `git -C`, or a `( cd X && ... )`
  subshell. In zsh a variable holding "git -C dir" does not word-split: use `bash -c` or a function.
- COMPILE BUDGET (pcrec compiles + gcc builds of emitted C or probes): 300 for the round. A matrix you plan states its
  PRODUCT next to the cap before you run it (e.g. `20 patterns x 3 trees x 2 flags = 120; cap 300`). The coordinator
  runs the corpus-wide identity sweeps itself (below); do not repeat them.
- Pass patterns in single quotes or via a file; check the `Pattern:` header (first line) of every emitted file you
  cite. Compare two compilers' C under the SAME basename in two dirs (the C names its own basename in an #include).

## Subject (frozen)
- docs/design/memfn/landctx_design.md, PROPOSED **rev 3**, commit 81d4bbb50 (branch lane/memfn-landctx). READ IT ONLY
  from R/subject/landctx_design.rev3.md. Line numbers you cite refer to that copy.
- Previously reviewed: rev 2 (1e27bbf70), R/subject/landctx_design.rev2.md. THE REV 2 -> REV 3 DIFF:
  R/subject/rev2_to_rev3.diff (scope your reading with it). Rev 3's map of r253 findings to sections is its
  "REVISION 3" table near the top; every rev 3 correction is marked inline `[r253 ID]`.
- It answers kit request R-55: a reject-only LEFT CONTEXT check on PRE presence entries ([FLIP-LOSSES] unit 3). It is
  a DESIGN: no code exists for it. The subject branch has NO code change against the build tree.
- PREVIOUS ROUNDS (you MAY read): R/subject/2026-12-19-r253-memfn-landctx3-design.md (r253's draft: findings PFX-1..8,
  CHECKS-1..8, and the KIT MANAGER'S RULING at its end), and the r252 / r251 drafts beside it. Their critic texts:
  `git -C /Users/claude/pcrec show lane/memfn-landctx:docs/dev/reviews/2026-12-19-r253-memfn-landctx3-design/<f>.md`
  (f = pfx, checks, COMMON, process).
- BUILD TREE (what a build lands on; every "today" claim is about it): main 6c2473822. Built review tree:
  /Users/claude/pcrec/worktrees/crit-memfn-landctx4-design (build/pcrec, build/libpcrec.a, build/pcrec-harness; gcc-16).
  Read code THERE, or `git -C /Users/claude/pcrec show 6c2473822:path`. The subject's commands name
  `worktrees/landctx4` and `$SC/...`: re-run them in the REVIEW tree with your own lens dir (those worktrees are DENIED).
  origin/main has one later commit (ea27ee01c, a dev_journal line, no code); ignore it.
- Rulings/ledgers at the freeze (identical at the subject commit): R/subject/docs_dev_decisions.md, docs_dev_plan.md,
  memfn_docs_requests.md, memfn_docs_responses.md, docs_dev_dev_journal.md. Never the live tree.

## Run kit (kit/ — READ-ONLY; copy what you modify into your lens dir). Reused from r253 (same build tree), repointed.
- `kit/rk emit 'PAT' OUTDIR [pcrec flags]` -> OUTDIR/m.c + OUTDIR/fa (find-all binary). `kit/rk fa OUTDIR SUBJ [START]`,
  `kit/rk oracle 'PAT' SUBJ [START]` (libpcre2), `kit/rk cmp 'PAT' OUTDIR SUBJ [START]` -> SAME/DIFF. `PCREC=<bin>`
  selects the compiler (default: the review tree's).
- TRACE compiler (-DPCREC_CAND_TRACE -DMF_TRACE at the build tree): kit/trb/pcrec; trace kit library kit/trb/libpcrec.a.
  `PCREC_CAND_TRACE=1 PCREC_MF_ROUTE_TRACE=1 kit/trb/pcrec --features all -p rx -o X.c --pattern 'P'` prints CANDTRACE /
  MFTRACE / FD lines on stderr. memfn/docs/trace_format.md documents the records.
- SPLICE KIT kit/splice/ and r252's checks tools kit/checks_r252/ (as in r253; see their headers).
- kit/premise_probe(.c): hand-built presence entries against the built kit. Re-build a modified copy:
  `gcc-16 -O1 -std=gnu11 -I<W>/memfn/include -I<W>/memfn/src -o X X.c <W>/build/libpcrec.a` (W = the review tree).
- NEW, the coordinator's PROTOTYPE of rev 3's THE FUNC DEFINE'S TWO HALVES at LC-0 (no `ask`), built from the design
  TEXT by kit/proto/apply_split.py (read it: it is the coordinator's reading of the text, not the design's code, and
  may itself be wrong):
  - kit/proto/split/ : a `git archive` of 6c2473822 with the split applied (`ofs_fn_decide`/`ofs_fn_render`,
    `fn_plan` in kit.h, `fn_define` = decide + render, `precheck_define` = decide; `run_comment`; render).
    Built: kit/proto/split/build/pcrec (+ libpcrec.a).
  - kit/proto/plant/ : the same plus plant `pctx-split-order` (precheck_define = decide; render; run_comment).
    Built: kit/proto/plant/build/pcrec.
  To try a VARIANT of the text (e.g. another split point or another order): copy kit/proto/split's tree into your lens
  dir (`cp -Rp`, it carries build/), edit, then `( cd <copy> && rm -f build/pcrec && nice make -j4 CC=gcc-16 build/pcrec )`
  — that is the ONE `make` you may run, only in a copy under your lens dir. Count each build as 10 compiles.
  The prototype trees contain NO denied file.
- SANITY at setup (coordinator): R1 `(?<=item )done` splice drill 2226 runs 0 diffs; rev 3's PREMISE TEST 4 command
  reproduces at the review tree (comment at line 183, `rx_reqrun__body` 189, `rx_reqrun` 203).
- The COORDINATOR runs, as its own jobs, emit_sweep T vs kit/proto/split (plain; `-fcomments` byte and utf8;
  `-fcomments -fmemfn-simd=x86-64`) and T vs kit/proto/plant (`-fcomments`). Do not repeat them; you may ask the
  coordinator (SendMessage) for their verdicts once you need them.

## Committed evidence the subject cites
- docs/dev/lanes/landctx3_evidence/ (r252/r253's PREMISE TEST 3 kit): read-only copies in R/evidence/. It was re-run
  identical at r253; the build tree has not changed. Its exit code is not evidence; its per-witness lines are.

## Documents you MAY read (beyond the review tree's code)
docs/design/memfn/integration.md, memfn/include/memfn.h, memfn/docs/trace_format.md, docs/design/dfa_engine/
flipcand_design.md and flipcand_arch.md, docs/dev/lanes/flipspike_report.md, flipcen_report.md (+ *_evidence),
any D-row of decisions.md (freeze copy), requests/responses (freeze copies), docs/design/plan_row_bodies/,
docs/dev/guide/ (coding.md, architecture.md, critics.md), docs/dev/learnings.md, memfn/CLAUDE.md + memfn/NOTES.md,
docs/spec/ (cite by SECTION, never by line), tests/, memfn/tests/ (G2: memfn/tests/g2/, memfn/tests/run_g2_pres.sh),
scripts/ (read only).

## DENYLIST (never open, grep, diff or list; exclude from EVERY grep and git diff)
- docs/dev/lanes/landctx4_report.md and landctx4_deliver.txt (this revision's lane report); landctx3_*, landctx2_*,
  landctx_* reports/deliver files; docs/dev/lanes/landctx_evidence/ and landctx2_evidence/. landctx3_evidence/ is
  ALLOWED only via R/evidence/.
- memfn/docs/journal.md, memfn/docs/wake.md; any `*_rulings.md` of the landctx lanes.
- `git log` bodies beyond subject lines; job logs; the box queue; OTHER worktrees under /Users/claude/pcrec/worktrees/
  (above all landctx, landctx2, landctx3, landctx4) except the review tree named above; the earlier rounds' scratch
  dirs (/var/tmp/pcrec-claude/scratch/crit-memfn-landctx*-design other than THIS round's kit/ and R/).
- this round's coordinator notes <round>/.coord/ .
Ready excludes: `git grep ... -- ':!memfn/docs/journal.md' ':!memfn/docs/wake.md' ':!docs/dev/lanes/landctx*'`;
plain grep: `--exclude=journal.md --exclude=wake.md --exclude='landctx*' --exclude-dir='landctx*'
--exclude-dir=worktrees --exclude-dir=.coord`.
Your `deliver.txt` is an INPUT: never edit it.

## RULINGS IN FORCE (records at the freeze, 6c2473822, unless said)
- `flip-verify-home` — D212: (b) is a FILTER (reject only, no proof, no search-is-over, no verify request).
- `context-producer-home` — R-55 (requests.md "R-55 (main, 2026-12-15)"): one span widened left.
- `flip-build-go` — D212 addendum 1; C-b1 PROCEED. `flip-recovery-bar` — D212. D211 + addendum 1.
- "kit-start: go" is NOT a build go.
- The KIT MANAGER's rulings at the end of the r251, r252 and r253 drafts bind as written there. r253's, in short:
  PFX-1 shape (i) CHOSEN (`fn_define` splits into a DECIDE half, called before `run_comment`, and a RENDER half after;
  part of LC-0 under its own byte-identity statement over every caller of `fn_define`; shapes (ii) and (iii)
  REJECTED); CHECKS-2 via the G2SITE trace join, NO reply field; F11: deny-ROW spec hunks at LC-1b, EFFECT hunks at
  unit 4. Do not argue a ruled choice; find defects in how rev 3 carries it out.
- Main rules the owner questions Q-1..Q-10 after this round.

## Interim facts the subject states (do not rediscover as findings)
- No build go; this round precedes any build. pcrec states no context today (unit 4 is main's, later), so before unit 4
  every site is PC2 and no corpus byte moves. Mac numbers are directional.

## RE-CHECK STATUS LINES (binding)
For EACH r253 id your brief names, one line in your file's `## Status of r253 findings` section:
`<id>: FIXED | PARTLY | OPEN — <one-line reason, with the rev 3 line(s)>`. PARTLY/OPEN also gets a finding. A NEW
defect that rev 3's fix introduced is a finding of your lens, not a status.

## Output format (binding)
- Your findings file `fixind/findings.md` is PRE-CREATED (headings only): APPEND to it (Edit, or `cat >>`); NEVER
  overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty). Append each
  finding THE MOMENT you have it, one append per finding.
- Each finding: id `FIXIND-n`; CONFIRMED (with repro: input, command, observed vs expected) or SUSPECTED (what would
  confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; the subject's line
  or section AND the code file:line. A finding against a ruled D-row or a kit-manager ruling cites it and argues, or is
  dropped.
- Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD`. PROBED-AND-HELD lists what you checked that held, with
  case counts. State the MINIMUM/MAXIMUM witness size your probes reached.
- LAST: append `CRITIC COMPLETE` under `## End`, then run
  `/Users/claude/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-claude/scratch/crit-memfn-landctx4-design --deliver /var/tmp/pcrec-claude/scratch/crit-memfn-landctx4-design/fixind/deliver.txt fixind`
  It PASSES only on "lanecheck: DONE rc=0" ("DONE rc=1" is a failure: fix the form and re-run).
- Final reply: at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the
  CRITIC COMPLETE line in your file is the delivery. If your findings-file append is REFUSED, SendMessage your findings
  to the coordinator (`crit-memfn-landctx4-design`) at once, marked "relayed".
