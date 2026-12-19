# COMMON brief — critic round r250 `flipref3-code` (CODE mode), 2026-12-18

Read this whole file first, then your own lens brief. You are a READ-ONLY critic.

## Scope mandate (binding)
- Touch ONLY the pcrec and pcrec-bench repos (/home/pcrec/projects/{pcrec,pcrec-bench}), and you EDIT NEITHER.
- Scratch ONLY under your own lens dir `/var/tmp/pcrec-pcrec/scratch/crit-flipref3-code/<lens>/` (never /tmp, never the repo).
- NEVER run `make`, any test suite, `scripts/boxlock`, `scripts/boxqueue`, or anything under `worktrees/.boxqueue`.
  You MAY run the built binaries (`build/pcrec`, `build/pcrec-harness`) and `gcc -S`/`gcc -O1` on single emitted files,
  and read-only scripts named below.
- The box is shared and loaded: prefix any loop with `nice`, at most 4 parallel processes.
- COMPILE BUDGET: a TOTAL of 1,500 pcrec invocations per critic (a BASE/SUBJECT compare pair = 2). Any matrix you
  plan states its product beside this cap first.
- Any compile of a GENERATED or growth family runs under `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...`
  (the kit's facts.sh/emit.sh already do); never detach (`&`, setsid) a child.
- Pass patterns in SINGLE QUOTES or via a file; before citing an emitted file, check its `Pattern:` header.

## Subject
- Branch `lane/flipref3`, SUBJECT = 8b2faf12d4e48d92cf354a71ab7ce286bbf9e733. BASE = f45805433ac31b538d47bf12bf66576b091a45a7
  (the lane's parent on main = merge-base). Main HEAD at the freeze: eca580a7c.
- What it claims: [FLIP-LOSSES] unit 2d of `docs/design/dfa_engine/flipcand_design.md` (rev 2.4): a BYTE-IDENTICAL
  refactor (no emitted byte, no facts-listing row moves; D207: no abi event). The piece description's PER-KIND RULE
  (`pcrec_pd_node`, its repeat decision `pcrec_pd_rep_form`/`pcrec_pd_of_rep`) and the byte alphabet
  (`pcrec_pd_bytes`) move into `src/facts/desc.c`/`desc.h`; the run walk in `src/facts/req.c` reads them; the RESTORED
  test arms (`--harness=restore=<arm>`, `src/facts/walk_arms.def`) keep their old writes ("overrides").
- The design text that specifies 2d: `git show 8b2faf12d:docs/design/dfa_engine/flipcand_design.md`, section
  "THE LOOKBEHIND DESCRIPTIONS AND RM-7" part (1) "THE RULE, in desc.c (UNIT 2d)" incl. "HOW THE RUN WALK READS IT",
  and the "Units" list item "- 2d. ARCH RM-7 AS REVISED" (incl. its GATE and CHECKS THAT BIND). Grep for those headings.
- The diff: `git -C /home/pcrec/projects/pcrec diff f45805433 8b2faf12d -- . ':!docs/dev/lanes/flipref3_*' ':!docs/dev/history/claude_md/docs__dev__lanes.md'`
  (src: desc.c, desc.h, req.c, src/facts/CLAUDE.md; tests: run_facts_checks.sh, rxtsource, spanarms.rxt, 7 sabotage
  rows S451 S1653 S1905 S1906 S1926 S1927 + NEW S4640, mech shard weights, d3 census/floor pins, startset manifests).

## Trees and the run kit (all built; do not build anything)
- SUBJECT review tree (built): `/home/pcrec/projects/pcrec/worktrees/crit-flipref3-code` (read code here).
- BASE tree (built, git archive of f45805433): `/var/tmp/pcrec-pcrec/scratch/crit-flipref3-code/base`.
- DUAL tree (built): `.../crit-flipref3-code/dual/tree` = SUBJECT with abort-on-disagreement checks at every changed
  decision site in req.c: it aborts (rc 134, a `DUAL-DIFF <site> kind=N` line on stderr) where SUBJECT's new description
  write or T2-row-1 predicate differs from BASE's literal one at the DEFAULT arms; under a restored arm it checks the
  description choice only. With env `DUAL_REP_ALL=1` it also prints `DUAL-NOTE rep-pred-differs restored=<mask>` where
  the rule's repeat decision and `runs.maxw == 0` disagree under ANY arm (a note, no abort). Patch:
  `.../crit-flipref3-code/kit/dual_patch.py`.
- PLANTED compilers (built, `plants/<ID>/tree/build/pcrec{,-harness}`): one per moved/new sabotage row with every
  edit the row declares: S451 S1653 S1905 S1906 S1926 S1927 S4640; plus coordinator plants: OLD1905 / OLD1906 (the
  rows' OLD pre-2d shape re-planted at the walk's default predicate in req.c), RESTOVR (the restored-arm override of
  row 1's predicate removed), DESCOVR (the restored-arm override of the repeat's description removed). Each plant's
  edit: `plants/<ID>/plant.log` and the row file. `kit/reach.txt` = each row's SAB_REACH run on plant and on SUBJECT.
- Kit (dir `/var/tmp/pcrec-pcrec/scratch/crit-flipref3-code/kit/`), tree SELECTOR = base | subject | dual | plant:<ID>:
  - `facts.sh SEL 'PAT' [args]` — `--emit-facts` (byte; add `-e utf8` for utf8) via build/pcrec-harness, `--features all`.
    A restore arm: `--harness=restore=zero` (arms joined by `+`). Note `--emit-facts` prints to stdout, no `-o`.
  - `factsdiff.sh 'PAT' [args]` — BASE vs SUBJECT facts diff (prints IDENTICAL when equal). 2 compiles.
  - `emit.sh SEL OUTDIR 'PAT' [args]` — emitted C as OUTDIR/rx.c (same basename both trees; diff two dirs).
  - `match.sh SEL 'PAT' 'SUBJ' [args]` — runs the emitted matcher (`match S E`/`nomatch`).
  - `oracle.py 'PAT' 'SUBJ' [utf]` — libpcre2-8 first match (`python3 -I kit/oracle.py ...`).
  - `corpus.json` — the 6,229 unique corpus patterns (tests/**/*.rxt via --list-source), as latin-1 strings.
  - `dual_census.py` — runs a binary over corpus x arms recording rc/DUAL lines (for small populations only; the
    corpus-wide dual census is the COORDINATOR's own job, already done: do NOT re-run it over the whole corpus;
    spend your budget on inputs and configurations the corpus does not contain).
- Rulings: read via the FREEZE commit, never the live tree: `git -C /home/pcrec/projects/pcrec show eca580a7c:docs/dev/decisions.md`
  (D168 addendum 5 "item-home"; D212 addenda 1 and 2; D207; D76/D94), and the review records that hold the rulings
  the design cites: `docs/dev/reviews/2026-12-18-r248-fliprev-design.md` and `docs/dev/reviews/2026-12-18-r249-fliprev2-sound.md`
  ("Manager's ruling" sections: R-a = the rule lives in desc.c and desc.c stays a carve-out of the facts checks;
  R-b = unit 2d is byte-identical only, the lookbehind-descriptions fact lands in unit 4; F7 (B) with its overrides
  under `empty`, `zero`, `rep`). Plan rows by tag only: `grep -n '^\s*- \[FLIP-LOSSES\]' docs/dev/plan.md` at eca580a7c.
- Guide (the rules you review against): `docs/dev/guide/README.md`, `coding.md`, `style.md`, `architecture.md`,
  `critics.md`; `src/facts/CLAUDE.md` (+ NOTES.md); `src/CLAUDE.md`.

## DENYLIST (never open, grep, diff or cat; exclude from EVERY git diff/grep)
- `docs/dev/lanes/flipref3_report.md`, `docs/dev/lanes/flipref3_deliver.txt`, `docs/dev/lanes/flipref3_rulings.md`
  (pathspec `':!docs/dev/lanes/flipref3_*'`; plain grep `--exclude='flipref3_*'`).
- `docs/dev/history/claude_md/docs__dev__lanes.md` (pathspec `':!docs/dev/history/claude_md/docs__dev__lanes.md'`;
  plain grep `--exclude=docs__dev__lanes.md`).
- `/var/tmp/pcrec-pcrec/scratch/flipref3/` (the lane's scratch), any job log, `worktrees/.boxqueue`, other worktrees
  under `worktrees/` (except crit-flipref3-code), `git log` bodies beyond subject lines (use `--format=%h %s`).
- `/var/tmp/pcrec-pcrec/scratch/crit-flipref3-code/.coord/` (coordinator notes) and other lenses' dirs.
- Your lens's deliver file is an INPUT: never write it.

## Output (each critic)
- Your findings file `/var/tmp/pcrec-pcrec/scratch/crit-flipref3-code/<lens>/findings.md` is PRE-CREATED with its
  headings. APPEND to it (Edit, or a shell `>>`/heredoc append); NEVER overwrite it with Write (the harness refuses a
  subagent's whole-file Write and the file stays empty). Append each finding THE MOMENT you have it, one append per finding.
- Each finding: id `<LENS>-n`; CONFIRMED (repro: input, exact command, observed vs expected) or SUSPECTED (what would
  confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; file:line or §.
  A finding against a ruled D-row or ruling cites it and argues, or drops. Findings go under `## Findings`, ABOVE
  `## PROBED-AND-HELD`. PROBED-AND-HELD lists what you probed that held, WITH case counts, and the MINIMUM/maximum
  witness length your pool reached.
- Last line under `## End`: `CRITIC COMPLETE`. Then run
  `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-flipref3-code --deliver /var/tmp/pcrec-pcrec/scratch/crit-flipref3-code/<lens>/deliver.txt <lens>`
  until it prints `lanecheck: DONE rc=0` ("DONE rc=1" is a FAILURE: fix and re-run).
- Final reply: at most 150 words. A failed final reply is EXPECTED for a nested agent; the findings file plus the
  CRITIC COMPLETE line is the delivery. If your findings-file write is REFUSED, SendMessage your findings to the
  coordinator at once, marked relayed.
- A claim that a row/arm IS or IS NOT taken cites the deciding function's inputs from the code (file:line).
