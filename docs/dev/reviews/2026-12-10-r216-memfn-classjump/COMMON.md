# COMMON brief: critic round r216 memfn-classjump (DESIGN mode, first round on this subject)

You are a READ-ONLY critic in an adversarial design review. Read this whole file first, then your own lens prompt.
RD = /var/tmp/pcrec-claude/scratch/crit-memfn-classjump (the round dir). W = /Users/claude/pcrec/worktrees/crit-memfn-classjump.

## Scope mandate (inherited; binding)
- Touch only the pcrec repository (/Users/claude/pcrec) and pcrec-bench (read-only, if at all). Nothing else on this machine.
- Write ONLY under your own lens dir `RD/<lens>/` (your findings file is there). Set `PCREC_TMPDIR=RD/<lens>` and
  `TMPDIR=RD/<lens>/tmp` (absolute) for anything that writes temp files. Never /tmp.
- Never edit either repo (W included). Never run `make` or a test suite. Never commit. Never `cd` into a `worktrees/`
  path in a chained command (a hook blocks it): use absolute paths, `git -C`, or a `( cd X && ... )` subshell.
- You MAY: run `W/build/pcrec` on single patterns (COMPILE BUDGET: 80 pcrec compiles per lens, 400 for the round;
  a BASE/SUBJECT-style compare pair counts 2); run `gcc-16` / `gcc` (Apple clang) on small probe files in your lens
  dir; run `python3 -I`; run the subject's evidence scripts ONLY with their output/scratch argument pointing into
  your lens dir (they write only to their argument and stdout). Every script run: `timeout 600`.
- TIMING: only the MEASUREMENT lens times anything (the coordinator holds the Mac suite lock for it). Every other lens
  uses COUNTS (the kit's count binaries, or your own instrumented copy), never clocks.
- Never kill processes with pkill/pgrep -f. Do not launch subagents. Your DELIVER file, PROMPT and this COMMON are
  INPUTS: never write them.

## Box
Mac: aarch64, Apple M1 Max. `gcc-16` = GNU gcc 16.2; plain `gcc` = Apple clang. `bash` = GNU bash 5; bare `timeout` is
GNU. No `taskset`. `clang -arch x86_64 -mavx2` binaries run under Rosetta 2: CORRECTNESS ONLY, never timing.
Every timing on this box is DIRECTIONAL (D144 addendum 1): verdicts are Linux's (Zen 4).

## Subject (frozen)
- `docs/design/memfn/class_jump.md` **rev 1 (PROPOSED)**, commit `72ac356ead4a50ae793ba9bb41a4779ba516201c` (branch
  lane/classjump = origin lane/memfn-classjump). READ-ONLY COPY: `RD/R/subject/docs/design/memfn/class_jump.md`.
  It is the memfn kit's design for request R-52 [KIT-CLASSJUMP]: the class-run JUMP as the cover site's scan form,
  four arms. Its header says "Read §0, then §3 and §8.3 first".
- Its evidence dir: `RD/R/subject/docs/design/memfn/class_jump/` (its `CLAUDE.md` lists every source/output).
- Its study input: `RD/R/subject/docs/design/memfn/classscan.md` + `classscan/` (NON-BINDING study; same branch).
- Client/served design docs at the subject commit (same text as main for the first three): `RD/R/subject/docs/design/
  memfn/block_span.md` (x86 V), `.../neon_v.md` (NEON V rev 2.2; NOT on main), `RD/R/subject/docs/design/cover_cap.md`
  (§11.4 the width timing), `RD/R/subject/memfn/tests/span_forms/c6_rule.md` (the C6 card rule).
- The subject's own run-from-root commands (§1) work in W (W is at the subject commit).

## Trees
- **Review tree W** = the subject commit, built `make CC=gcc-16` (`W/build/pcrec`). Read code there or with
  `git -C /Users/claude/pcrec show 72ac356ea:path`. It contains the kit's window split (memfn/src/window_*.c).
- **Main at the freeze** = origin/main `cc07c9479`. A build of this design lands on the KIT's branches, not main
  directly. FREEZE NOTE (not a finding): main does NOT yet have the window split (memfn/src/window_*.c do not exist
  there; main has the pre-split window.c) nor neon_v.md; that is expected. For every cited site OUTSIDE memfn/src
  (src/gen/known.c, src/core/limits.def, tests/, scripts/, docs/spec/) check it ALSO at main:
  `git -C /Users/claude/pcrec diff 72ac356ea cc07c9479 -- <path>`; a cited non-kit site that moved is a finding.

## Rulings in force (frozen; read the copies)
- `RD/R/subject/RULINGS.md`: (A) R-52 and amendments 1-3 as the lane's rulings file quotes them VERBATIM (R-1..R-8;
  main's requests.md copy is local-only: there is NO committed record of R-52; FREEZE NOTE, not a finding); (B) main's
  rulings on the subject's Q-3 (NO), Q-4 (YES), Q-10 (YES), Q-2 (for the owner with L0's numbers), made by message
  AFTER the subject's commit; (C) the D-rows; (D) the one denied-journal entry the subject cites (job 711), quoted.
- decisions.md at main: `RD/R/subject/decisions_at_main_cc07c9479.md`. Relevant: D147 (+ addenda 8, 8.1, 8.2), D149,
  D155, D204 (+ addendum 1), D207, D77, D144 addendum 1, D174, D176. D147 add. 8.1/8.2 and D204 add. 1 are dated
  2026-12-10 and are NOT in the subject commit's own decisions.md (they postdate or race it); they are in force.
- plan.md at main: `git -C /Users/claude/pcrec show cc07c9479:docs/dev/plan.md`; locate a row ONLY by
  `grep -n '^- \[TAG\]'` (e.g. [COVER-CAP]); never print its neighbours. There is no [KIT-CLASSJUMP] row on main.
- Guide: `W/docs/dev/guide/architecture.md` (goals; "Decisions are declared tables", "One table per slot", "One
  question, one primitive"), `W/docs/dev/guide/critics.md`, `W/docs/dev/learnings.md` §3 (check design),
  `W/docs/design/CLAUDE.md` (the three standing measurement questions), `W/memfn/CLAUDE.md` (K-1 and the kit rules),
  `W/memfn/docs/requests.md` (R-48 and earlier requests; R-52 is NOT in it).

## Evidence re-runs (coordinator, before briefing; a model's exit code is not evidence, the LAST LINE is)
- `classscan/oracle_gen.py`: 390,195 cases.
- `class_jump/oracle.sh` (NEON; versions B B4 B4b B4f B4h C4a C4b C4c at heads default, 0, 1, 4, 7; then mutants):
  every versions line `mismatches 0`; its mutant lines are IDENTICAL to the committed `oracle_run.txt`'s.
- `class_jump/oracle_x86.sh` (Rosetta AVX2, heads 0, 2, 4): `5462730` runs each, `mismatches 0`.
- `count.c` (42 cells) and `cjcount.c` (heads 0 and 4, 70 committed cells): output identical to `count_run.txt` /
  `cjcount_run.txt`, cell for cell.
- Timing (`time.sh`) was NOT re-run by the coordinator. Whether each evidence script and committed record can FAIL,
  and what it does not cover, is part of your lens's question; the ORDER/SWAP switches the evidence has (oracle's two
  guard layouts; tables.py's match-count agreement check): can each actually fail?

## The run kit (prebuilt; read-only for you)
- `RD/kit/r/` — the lane's Mac pipeline re-run by the coordinator with W's `build/pcrec` (classscan/render.sh, then
  class_jump/splice.py per cell, splice.sh, build.sh gcc-16, plus the `c4*` arms with build.sh's flags): the rendered
  artifacts `dflt_ a_ hors_ b0t_ b_ bt_ bf_ bu_ bft_ but_ c2_ b4*_ c4*_` + CELL `.c` (CELLs d16 d20 d32 d64 d1000 h32
  w40; d = `\d`, h = `[0-9a-f]`, w = `\w`; `a_` = today's cover at width 4095 with D-hors denied; `dflt_` = default
  flags; `hors_` = width 4095 with D-hors allowed). Binaries in `RD/kit/r/g16/`: `t_ARM_CELL MODE CLASS K` (csdrv
  driver; MODE rand|eng|dlog|hitdense|nearmiss|nmi_short), `t2_ARM_CELL MODE CLASS K` (cjdrv: + exactk, solid),
  `k_ARM_CELL CASES ID K` (oracle check; ID 0 d, 1 h, 2 w). `RD/kit/cases.bin`; `RD/kit/artcheck_kit.txt` (241 arms,
  all `mismatches 0`). A t2 run prints ns/B (TIMING: MEASUREMENT lens only) AND the match count (anyone may use the
  match count, e.g. as an answer comparison between arms).
- `RD/kit/bin/count MODE CLASS K`, `RD/kit/bin/cjcount_h0|cjcount_h4 MODE CLASS K` — the subject's count programs
  (box-independent counts).
- `RD/kit/anchor_map_touched.tsv` — every mech sabotage row anchored in the kit files the design touches, with the
  enclosing function (heuristic; `tools/review/anchor_map.py`; 0 STALE rows over memfn/).
- `-o FILE` writes FILE.c and FILE.h; `-o -` streams both. Regime spellings checked: `--window-search-width=4095`,
  `--memfn=no-window-skip`.

## Denylist (never open, grep, diff or list these)
- `docs/dev/lanes/classjump*` and `docs/dev/lanes/classscan*` (the lanes' reports and rulings, on any ref);
- `memfn/docs/journal.md`, `memfn/docs/responses.md` (RULINGS.md quotes the one journal entry you need);
- every worktree other than W; every scratch dir other than RD (in particular `/var/tmp/pcrec-claude/scratch/classjump*`
  and `classscan*`); `RD/.coord/`; other lenses' dirs; `git log` bodies beyond subject lines; job logs; the box queue.
- Exclude them from EVERY grep/diff. git: `-- . ':!docs/dev/lanes/classjump*' ':!docs/dev/lanes/classscan*'
  ':!memfn/docs/journal.md' ':!memfn/docs/responses.md'`. plain grep: `--exclude=journal.md --exclude=responses.md
  --exclude='classjump_*' --exclude='classscan_*' --exclude-dir=worktrees --exclude-dir=.coord`.

## Method rules
- Pass patterns in single quotes or via a file; check the `Pattern:` header of every emitted file you cite.
- Quote the subject's own sentence (with its §) when you test a claim; never test a paraphrase (including this
  brief's). Read the subject's own definition of each term before building a counter-model.
- Re-run the subject's own commands/greps for your question in W and diff against the quoted output.
- A drill, check or plant you cite: say whether it can FAIL (mutate one arm of it; a check no mutation can move shares
  its source).
- State the MINIMUM WITNESS LENGTH / population your probes reached; a 0 below the witness's reach is not evidence.
- Owner quotes are verified word for word against RULINGS.md by the SLOT lens only; others cite without re-checking.
- Single owners (do not duplicate): hand-execution of the design's text shapes and proofs with every kept guard,
  and the bytes-read bound of each spelling -> SOUND; recomputing every derived constant/rule/ratio from the doc's own
  formula and drilling every selection rule -> SIM; timing, the cards (§4.3), the L0 job, the harness, and the §5
  checks and sabotage rows -> MEAS; every table/row/column/fact/constant's home, the rulings, and owner quotes ->
  SLOT; every factual claim about today's tree, the goals, and unit costs/overlaps -> PREMISE.
- Each lens ends with a verdict line: `VERDICT: ready for a build go per unit | ready with listed text fixes | not ready`
  naming the units (R0, L0, U1, U2, U3, U4) it judges and the finding ids it rests on.

## Output format
- Your findings file is PRE-CREATED: `RD/<lens>/findings.md`. APPEND to it (Edit, or a shell `>>`); NEVER overwrite
  it with Write (the harness refuses whole-file Writes from subagents). Scratch ONLY under `RD/<lens>/`.
- Append each finding the moment you have it, one append per finding, under `## Findings` (ABOVE PROBED-AND-HELD).
- Each finding: id `<LENS>-n`; CONFIRMED (with a repro: input, command, observed vs expected) or SUSPECTED (what
  would confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; the
  subject's § (and file:line in code). A finding against a ruled D-row or ruling cites it and argues, or drops.
- Under `## PROBED-AND-HELD`: what you tested that held, with counts.
- Under `## End`: the VERDICT line, then a last line `CRITIC COMPLETE`.
- Then run `/Users/claude/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-claude/scratch/crit-memfn-classjump --deliver
  /var/tmp/pcrec-claude/scratch/crit-memfn-classjump/<lens>/DELIVER <lens>` (ABSOLUTE paths) until it prints
  `lanecheck: DONE rc=0` ("DONE rc=1" is a failure: fix and re-run).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the
  `CRITIC COMPLETE` line is the delivery. If your file append is refused, SendMessage your findings to the
  coordinator (`to: "crit-memfn-classjump"`) at once, marked relayed.
