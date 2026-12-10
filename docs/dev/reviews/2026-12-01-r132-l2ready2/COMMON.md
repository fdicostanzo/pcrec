# COMMON brief — critic round r132 "l2ready2" (design mode, a SMALL READINESS re-check), 2026-12-01

## Scope mandate (binding)
Touch ONLY the pcrec and pcrec-bench repos (/home/pcrec/projects/{pcrec,pcrec-bench}) and the temp root.
You are READ-ONLY on both repos: no edits, no commits, no `make` in any repo tree, no `git worktree`, no `cd` into
worktrees/ in a compound command (use absolute paths / `git -C`; a `(cd X && ...)` subshell is fine). Your scratch goes
ONLY under your own lens dir `/var/tmp/pcrec-pcrec/scratch/crit-l2ready2/<lens>/`. Never `rm` over a glob. Generated
families / loops over many patterns run under
`/home/pcrec/projects/pcrec/scripts/watchdog -s WALL -m 2g -c CPU -S label -- cmd` (`-m` needs the suffix; never bare
`timeout` around a family). Patterns in SINGLE quotes or from a file; before citing any emitted file, check its
`Pattern:` header. Your deliver/lanes files are INPUTS, never written.

## Subject (frozen)
- Design: `docs/design/span_arms.md` REV 3.6 at commit 32a34750d73f8c274a478f83492f7cff834801d5 (merged on main
  1c27455f7). READ THE COPIES in `/var/tmp/pcrec-pcrec/scratch/crit-l2ready2/R/subject/` (read-only):
  `span_arms_rev3.6.md` (subject), `span_arms_rev3.5.md` (the previous reviewed text, commit 9753d0e8f),
  `diff_3.5_to_3.6.diff` (THE CHANGE: ~370 lines; start here), and `2026-12-01-r131-l2ready.md` (review r131 with its
  "Manager rulings (2026-12-01)", which rev 3.6 answers). r131's critic files are in the repo at
  `docs/dev/reviews/2026-12-01-r131-l2ready/` (readable).
- Scope: UNIT L2 at rev 3.6: every `[r131 ...]` and `[REV 3.6]` marker (status line, §5.2 TOP row, §8 ordering,
  §14.0 GO-10, §14.2 table rows, §14.3 D-4 table + "AHEAD's displaces cell" block, D-6 EMPTY-4, D-13's L2 row, §14.4 L2
  whole unit). L1/L3 text is unchanged and out of scope except where L2 reads it.
- Rulings rev 3.6 applies: r131 "Manager rulings" (DISPLACES-1 RULED (c): AHEAD displaces only when its K is bounded,
  signature widened); PLUS a later manager ruling R-1 (2026-12-01, given by message; its only written record is the
  subject's own `[R-1]` markers): "AHEAD's `displaces` cell is `cand K bounded || BACK(1) || BACK(2)` on EVERY route, the
  `!fwd_reentry` disjunct dropped" (BACK's cell keeps `!fwd_reentry`, unchanged).
- BUILD tree = main HEAD 1c27455f781ef74a21642270143be637fb9ff3fb, checked out read-only and BUILT at
  `/home/pcrec/projects/pcrec/worktrees/crit-l2ready2` (build/pcrec, build/pcrec-harness). `src/ cli/ lib/ memfn/
  tests/ scripts/` are byte-identical to r131's build tree ad8297a11 and to the rev 3.6 base 9753d0e8f. Read code THERE.
  The design cites req.c / emit_dfa.c / facts.c line numbers: a cite that does not land is a FINDING.
- Rulings files: `git -C /home/pcrec/projects/pcrec show 1c27455f7:docs/dev/decisions.md` (D191 and its addenda,
  ~line 10170-10190) and `...:docs/dev/plan.md` (`grep -n '^- \[REQ-LOOKAROUND\]'`, ~line 404, and its indented lines;
  also rows [L3-CONS-REENTRY], [L3-BOUNDED-RUN-REFINE], [L3-BYTE-LANDMARK-WIN] by the same grep form). Never the live
  tree.

## Run kit (in /var/tmp/pcrec-pcrec/scratch/crit-l2ready2/kit/; reused from r131, repointed, sanity-run)
- `kit/tri.sh 'PAT' 'SUBJECT' START [pcrec flags]` — answers of pcrec default engine, pcrec `--engine=vm` and
  libpcre2 10.46 from offset START, plus RX_ENGINE / RX_REQ_WHY / RX_DFA_PREFILTER of the default compile. 2 compiles
  per call. `TREE=harness` uses build/pcrec-harness. `KEEP=1` keeps the emitted C. Set `TRI_DIR=<your lens dir>`.
  To point it at another build, copy it into your lens dir and edit its `B=` line.
- `kit/facts.sh 'PAT' [flags]` — req_*/run_pin/landmark/never rows of `--emit-facts` (stdout; it takes no `-o`;
  1 compile). `FULL=1` for all rows. RX_* stamps (RX_REQ_HANDOFF, RX_REQ_RUN, RX_DFA_SCAN, RX_ENGINE) are read from the
  emitted C: `build/pcrec -p rx --features all -o X.c [flags] --pattern 'P'` then `grep '^#define RX_' X.c`.
- `kit/pcre2_oracle 'PAT' FILE [start]` — libpcre2 answer.
- `kit/anchor_map.tsv` (from `kit/anchor_map.py TREE FILE..` over req.c, kset.c, facts.c, facts.h, facts_derive.h,
  emit_dfa.c at the build tree): every sabotage row anchored there with line and enclosing function.
- r131's emulation material, readable for reuse: `/var/tmp/pcrec-pcrec/scratch/crit-l2ready/premise/emu/`
  (patch.py, diff.py: the emitted-matcher run patch with its shifted-run control) and
  `/var/tmp/pcrec-pcrec/scratch/crit-l2ready/readiness/` (emu_wl9.py, emu_wt2a.py, dfa_ah_emu.c). Those were built
  against ad8297a11, whose src is identical to this build tree.
COMPILE BUDGET: 1,000 pcrec compiles for the whole round, 500 per critic (a tri.sh call = 2; an emulation subject loop
over one emitted matcher is ONE compile). State any matrix as a product next to your cap.

## Denylist (never read, grep or diff these; exclude them from EVERY grep/diff)
docs/dev/lanes/l2rev36_report.md and docs/dev/lanes/l2rev36_* (the rev 3.6 lane's report and files);
docs/dev/lanes/spanarms*, docs/dev/lanes/l3*, docs/dev/lanes/l1*; /var/tmp/pcrec-pcrec/scratch/l2rev36/ (the lane's
scratch: the subject cites `l2rev36/premise.out` etc.; RE-MEASURE, never read them); this round's `.coord/` dir and the
OTHER lens's dir; job logs and the box queue; other worktrees than crit-l2ready2; `git log` BODIES (subject lines
fine). Git pathspec form: `':!docs/dev/lanes/l2rev36*' ':!docs/dev/lanes/spanarms*' ':!docs/dev/lanes/l3*' ':!docs/dev/lanes/l1*'`.
Plain grep form: `--exclude-dir=lanes` (or `--exclude='l2rev36*' --exclude='spanarms*' --exclude='l3*' --exclude='l1*'`).
The review tree and the proto tree hold the repo's docs/dev/lanes: same denylist applies there.

## Drill ownership (one lens each)
- readiness: every binding check, sabotage ROW's mechanics (anchor text at HEAD, count, REACH command, shard tsv
  rows, `WIT` tuples, ids, which gate executes it), census columns and gate commands; the design's own reader greps
  re-run and diffed; text-level fix-induced (does a rev 3.6 sentence break a rev 3.5 sentence that was right?).
- simulate: the forward re-entry emulation vs libpcre2 with a red control; the widened `displaces` cell applied on
  every route (default, `--engine=vm`, `--engine=vm -fprefilter`, `-fno-req-handoff`); hand-execution of TOP with the
  AHEAD row and every kept guard; whether each NEW plant's witness goes RED (executed on its prototype); answer-level
  fix-induced (does R-1's dropped disjunct or the widened cell move something rev 3.5 had right).
- Standing questions (sibling of a family; general form + unlocks with triggers): readiness.

## Output (binding)
Your findings file ALREADY EXISTS (pre-created with headings): `<lens>/findings.md`. APPEND to it (Edit or a shell
`>>`); NEVER overwrite it with Write. Append each finding THE MOMENT you have it, one append per finding.
Each finding, under `## Findings` (ABOVE `## PROBED-AND-HELD`): id `<LENS>-n`; CONFIRMED (repro: input, command,
observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc /
design); effort; blast radius; file:line or §. A finding against a ruled item (DISPLACES-1 (c), R-1) cites it and
argues, or drops. Under `## PROBED-AND-HELD`: what you probed that held, with case counts. State the MINIMUM WITNESS
LENGTH your probe pool reached. End with a line `CRITIC COMPLETE` and then run
`/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-l2ready2 --deliver <lens>/deliver.txt <lens>`
— it passes only on "lanecheck: DONE rc=0" ("DONE rc=1" is a failure). Final reply <= 150 words; a failed final reply
is EXPECTED for a nested agent and needs no escalation: the CRITIC COMPLETE line is the delivery. If a write to your
findings file is REFUSED, SendMessage your findings to the coordinator at once, marked relayed.
