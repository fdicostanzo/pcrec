# COMMON brief: critic round r124 vlb5 (DESIGN mode, re-check / readiness)

Read this whole file first, then your own lens prompt.

## Scope mandate (binding)
- Touch ONLY the pcrec and pcrec-bench repos at /home/pcrec/projects/{pcrec,pcrec-bench}, and
  scratch under /var/tmp/pcrec-pcrec/scratch/crit-vlb5/. You are READ-ONLY on both repos:
  no edits, no commits, no `make` (the review tree is already built), no `git checkout`.
- Write ONLY: your findings file (APPEND to it; see Output) and scratch under your OWN dir
  `/var/tmp/pcrec-pcrec/scratch/crit-vlb5/<lens>/`. Export `PCREC_LENS_DIR=<that dir>` before
  using the kit. Never `rm` over a glob. Never `cd` into worktrees/ in a compound command: use
  absolute paths or a `( cd X && ... )` subshell.
- Your DELIVER file is an INPUT; never write it.
- The box is shared: no timing runs, no `make`, no test suites. Wrap anything that could hang in
  `timeout 120`.

## The subject (frozen)
- `docs/design/vlookbehind.md`, STAGE 2 ONLY (backreferences in a lookbehind body), status
  "stage 2 PROPOSED rev 5.2", at commit a1488f59d (2026-11-10). Its companion
  `docs/design/vlookbehind_pieces.md` at a96aaffc4. Read-only copies:
  `/var/tmp/pcrec-pcrec/scratch/crit-vlb5/R/subject/` (vlookbehind.md, vlookbehind_pieces.md, and
  the context note graph_form_arch.md). The design text is byte-identical at main HEAD.
- Read the REVISION 5.2 block (lines 28-80) first, then §6.2 (lines 2094-3117: 6.2.1 width,
  6.2.2 refusals, 6.2.3 scoping, 6.2.4 shape-5 split, 6.2.5 acceptance table, 6.2.6 gates,
  6.2.7 sabotage rows, 6.2.8 spec hunks, 6.2.9 build units V1-V7). Read §0 Goals (line 460).
  Earlier sections are stage 1's (BUILT, D189) and context only.
- BUILD commit: main HEAD 2930c53ba (2026-12-01). 4,850 commits landed since the design.
  The review tree is `/home/pcrec/projects/pcrec/worktrees/crit-vlb5` (detached at 2930c53ba,
  BUILT: `build/pcrec`, `build/pcrec-harness`). Read code THERE (or `git -C
  /home/pcrec/projects/pcrec show 2930c53ba:path`). The design's own reader greps were run at
  main eb83f0902 / 3a190b8d7 / d600e06fc.
- Drift since the design, for orientation: `R/subject/drift_stat_src_tests_spec.txt`
  (`git diff --stat a1488f59d 2930c53ba -- src cli lib tests docs/spec`). Coordinator's
  pre-check: src/opt/callgraph.c, mrl.c, postresolve.c, atomic.c, src/parse/mod_lookaround.c,
  mod_recursion.c, rxt_compose.c, src/facts/endwin.c, startanch.c, widths.c, kinds.c are
  UNCHANGED since a1488f59d. CHANGED: src/core/compile.c (+179/-), src/core/internal.h (+411),
  src/gen/emit_vm.c, src/opt/select_engine.c (+83), src/opt/possessify.c (840 lines),
  src/ir/nfa.c (626), src/facts/{kset,req,facts,desc,startset}.c, and tests/lookaround
  (refused.rxt, gen_corpus.py, d27/refusals.rxt, run_lookaround_diff.sh, new d27_l1/, d27_l3/,
  quantified.rxt), tests/reject/run_reject_tests.sh, tests/recursion/*, and docs/spec (cli.md,
  limits.md, pattern_language.md, match_api.md, facts_listing.md, registry.md, ...).
  ANY cited code, file, comment, row or spec text that MOVED between a1488f59d and 2930c53ba is
  a finding (say what moved and whether the design's claim still holds).
- The question for the round: **is stage 2 READY TO BUILD against today's tree?** The owner
  gave the build go on 2026-11-10; this round decides whether the design as written still holds.

## Rulings and context (read them at the freeze: `git -C /home/pcrec/projects/pcrec show 2930c53ba:<path>`)
- Plan row: `grep -n '^- \[VLOOKBEHIND\]' docs/dev/plan.md` (line 239; read ONLY that row's own
  indented lines, never neighbouring rows). It says: "next: re-check critic round (fix-induced
  on F1/F12 + readiness), then build stage 2 (build go: Frank 2026-11-10)".
- D189 (decisions.md, `## D189`, stage 1). D194 (the sets; S4 = "[VLOOKBEHIND] stage 2, then
  lookaround-as-run").
- `docs/design/graph_form_arch.md` (ACCEPTED 2026-12-01; copy in R/subject). It places stage 2
  "OUTSIDE the product family (no automaton); it touches register row 4's width walks" (its
  table row "[VLOOKBEHIND] stage 2", its P-2, and its register disposition "4 measure library
  below parse ... JOINS: its event is [VLOOKBEHIND] stage 2's note"). A design that grows a
  SECOND lookaround mechanism beside the one that note places is a finding.
- The owner lifted the lookaround pause on 2026-12-01 ("lookaround-pause-lift: confirm"; plan
  commit 9b196cc60).
- `docs/dev/guide/architecture.md` (the goals, the house rules, the ride-along REGISTER; row 4
  at line 614 names stage 2). `docs/dev/guide/coding.md`.
- Owner quotes are verified word-for-word ONLY by the aggregation lens; others cite them.

## Tools (the run kit, /var/tmp/pcrec-pcrec/scratch/crit-vlb5/kit/)
- `python3 -I kit/ora.py 'PATTERN' [SUBJECT...]` — libpcre2 10.46 (byte mode): COMPILE OK or
  `ERR <code>` with offset and message; per subject, leftmost match span and groups.
  `python3 -I kit/ora.py -f FILE` for a pattern list (one per line).
- `kit/pc.sh 'PATTERN' [SUBJECT...]` — pcrec at HEAD (`build/pcrec --features all`): COMPILE OK
  or REFUSED with the sentence and offset; per subject the match span (pcrec's runner prints
  the span only, no groups).
- Or call `/home/pcrec/projects/pcrec/worktrees/crit-vlb5/build/pcrec` directly (e.g.
  `--features all --emit-facts`, which prints to stdout and takes no `-o`).
- Pass patterns in SINGLE quotes or via a file; check the `Pattern:` header of any emitted file
  you cite.
- Compile budget: the ROUND total is 1,500 pcrec compiles. Per lens: readiness-v12 200,
  readiness-v3 300, readiness-tests 400, aggregation 150, complexity 450. State any matrix as a
  product beside your cap. Oracle calls are free.
- STATE THE MINIMUM AND MAXIMUM WITNESS LENGTH your probes reached (a 0-hit below a witness's
  length is not evidence).

## Denylist (never read, grep or diff these; exclude them from every grep)
- `docs/dev/lanes/vlb*`, `docs/dev/lanes/vlookbehind*` (the design lanes' reports AND their
  evidence dirs, e.g. vlbrev52_evidence/). They are DELETED from the review tree; in the main
  repo exclude them: git pathspec `':!docs/dev/lanes/vlb*' ':!docs/dev/lanes/vlookbehind*'`,
  plain grep `--exclude-dir='vlb*' --exclude='vlb*' --exclude='vlookbehind*'` under docs/dev/lanes.
  Where the design cites a cell "from the evidence", re-derive it with the kit instead.
- Every earlier review of this subject: `docs/dev/reviews/2026-11-05-r3-vlookbehind*`,
  `2026-11-05-r6-vlookbehind-recheck*`, `2026-11-06-r2-vlookbehind-recheck*`,
  `2026-11-06-r3-vlookbehind-ready*`, `2026-11-06-r4-vlookbehind-code*`, `2026-11-10-r3-vlb2*`,
  `2026-11-10-r5-vlb3*`, `2026-11-10-r6-vlb4-readiness*` (also deleted from the review tree).
- `git log` bodies beyond subject lines; job logs; the box queue; other worktrees (only
  worktrees/crit-vlb5 is yours); `/var/tmp/pcrec-pcrec/scratch/crit-vlb5/.coord/`; other
  lenses' dirs and findings files until you have finished your own.
- Do NOT open the PCRE2 source copy (D181). libpcre2 is consulted only as a library (the kit).

## Accepted interim states (do not report these as findings)
- Stage 2 is designed with NO abi event and no emission row (§6.2.9); gate 2's re-pin is its
  "moves on purpose" route. A pcrec-only refusal of a libpcre2 accept is ruled acceptable where
  the design declares it a PCRE2 bug (the DEFINE-inside-lookbehind case, rev 5.2 block) per the
  owner's "compatible unless PCRE2 bug" rule. Stage 3 (`reverse-dfa`) is HELD and out of scope.

## Output (format is mandatory)
- Your findings file ALREADY EXISTS (pre-created, with headings): APPEND to it with Edit or a
  shell `>>`; NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write
  and the file stays empty). Append each finding THE MOMENT you have it, one append per finding.
- Each finding under `## Findings`: id `<LENS>-n`; CONFIRMED (with a repro: input, command,
  observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size /
  maintenance / doc / design); effort; blast radius; design § and/or file:line at 2930c53ba.
  A finding against a ruled D-row cites it and argues, or drops.
- `## PROBED-AND-HELD` (BELOW Findings): what you checked that holds, with case counts.
- Per build unit you cover, a one-line verdict: READY / READY WITH LISTED TEXT FIXES / NOT READY.
- Last line of the file: `CRITIC COMPLETE`.
- Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-vlb5 --deliver <your DELIVER file> <lens>`;
  it PASSES only on "lanecheck: DONE rc=0" ("DONE rc=1" is a failure: fix and re-run). Then end.
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs
  no escalation: the CRITIC COMPLETE line in your file is the delivery.
