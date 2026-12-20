# COMMON brief, critic round r257 crit-memfn-lc1b (CODE mode, the memfn kit)

## Scope mandate (binding)
Touch only the pcrec and pcrec-bench repositories; on this Mac stay inside /Users/claude (never
/Users/fdicostanzo). You are READ-ONLY on both repositories: no edits, no commits, no `git stash`, no
`make` (ever). All your scratch goes ONLY under YOUR lens dir `R/<lens>/` where
R=/var/tmp/pcrec-claude/scratch/crit-memfn-lc1b. Set `TMPDIR=R/<lens>/tmp` for every command; /tmp is not
used. Kill a process only with `/Users/claude/pcrec/scripts/safekill PID`, never `pkill -f`. A hook blocks
`cd worktrees/...` chained with other commands: use `(cd X && ...)` subshells, absolute paths or `git -C`.
Any pcrec compile of a generated or growth family runs under
`/Users/claude/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- cmd`, never bare.

## Subject
- SUBJECT: branch lane/lc1b at **eef2a121e** (the lane tip has since moved one report-only commit,
  0375bded9, touching only a denied file; code identical). R-55 ([FLIP-LOSSES] unit 3), unit **LC-1b** of the
  kit: the landmark context on PRE presence entries.
- BASE: **c08ceec40** (the lane's parent, unit LC-1a). The subject also merges branch lcg2 (171c87899, the
  D27 oracle memfn/tests/g2/pctx_oracle/, IN scope) and origin/main f742bb66d (main's own commits; NOT in
  scope, and it touches no code under src/ lib/ cli/ memfn/src/). The lane's own change is therefore
  `git -C /Users/claude/pcrec diff f742bb66d eef2a121e -- <paths>` (plus `c08ceec40..eef2a121e -- memfn/src`
  for the kit code, which main did not touch). pcrec's own src/ lib/ cli/ are byte-identical BASE vs SUBJECT.
- What it adds: the `pc` choice table (PC1 `ctx-check` / PC2 `ctx-skip`, presence.c), `site_rec.pc`
  (kit.h `kit_pc_rec`), `kit_ctx_chain` (ofsskip.c) and its two renders (precheck.c `landmark()` member
  loop; verify_chain's tail for the run FUNC), `run_comment`'s PC1 form, the deny `--memfn=no-pres-ctx`
  (options.def), `kit_pc_close` + the PCTX trace writer (compose.c), reach pass 5 (gate.c `reach_print`), the
  G2 pctx family (memfn/tests/run_g2_pctx.sh, g2/g2_pctx_{gen,run,card}.c, g2_pctx_join.py, g2_pctx.h),
  the kit card (run_pctx_card.sh), mech rows S4670-S4679 (tests/mech/sabotages/) and re-anchored
  S4651/S800/S801, rows.tsv/row_floors.tsv/arms.tsv/decider_census, cloud shard reweights, spec hunks
  (docs/spec/registry.md, tuning.md), integration.md §14.0, memfn/docs/trace_format.md (PCTX).
- Nothing in the corpus states a context before pcrec's unit 4: the corpus must be byte-identical, and
  every PC1 behaviour is reachable ONLY through the G2 pctx family (synthetic sites).

## Design of record and rulings
- docs/design/memfn/landctx_design.md rev 3.1 (in the review tree): read "Goals", "The design" (from
  "The landmark, the order and the decision" to "Units"), especially THE EVALUATION ORDER, THE ASK
  POPULATION, THE RULES of `pc` (P1-P4), THE RECORD, "The ASSIGN semantics and the read bound", "The render
  at the scalar layer" (TEXT FACTS), "What moves bytes, abi and spec", "The enumerating checks the deny row
  meets" (a)-(f), "G2 tests and sabotage rows" and the Units table's LC-1b row (its gate column).
- docs/design/memfn/integration.md §14.0; memfn/docs/trace_format.md (PCTX); memfn/CLAUDE.md; memfn/NOTES.md.
- Owner rulings in force (read via `git -C /Users/claude/pcrec show f742bb66d:docs/dev/decisions.md`, never
  the live tree): **D207** (a program-byte move is a (B) re-pin; only an interface or scaffolding move is a
  pcrec abi event; MF_SITE_ABI is a kit seam number), **D212 addendum 1** `flip-build-go`, **D212 addendum 3**
  `flip-deny-public`: reading **A** (the deny is a caller-facing `--memfn=` row). Also D80 (spec in the same
  change), D195, D147, D77.
- The lane's rulings record (NOT denied; its only copy is untracked in the lane's worktree, so it is copied
  read-only to `R/R/lc1b_rulings.md`): R1 merge lcg2 and wire the exact check to the D27 oracle, never edit
  the oracle body, a kit/oracle disagreement is a finding to REPORT; the oracle's accepted open readings
  (quoted from R1): "(1) a verified run position c+j >= n does not hold; (2) ver_len 0 means no own-position
  constraint; (3) count mode counts every hit in [cfloor,n) whose own positions hold and whose context
  fails, ignoring the rest gate; (4) the rest gate window is [lo,n); (5) NOMATCH = n." Set representation:
  `uint8_t[32]`, byte b at bit (b & 7) of byte b >> 3. R2: merge origin/main before final validation.
- Linux-only legs (x86 driver execution of the x86 passes, timing, the kit card's instructions:u) cannot run
  on this Mac: note them as LINUX LEGS, not findings. The G2 x86 passes here are TEXT-ONLY by design.

## Trees, binaries, kit
- Review tree (SUBJECT, built, READ-ONLY): `/Users/claude/pcrec/worktrees/crit-memfn-lc1b` (build/pcrec,
  build/pcrec-harness, build/libpcrec.a). BASE tree (built): `R/base` (a `git archive c08ceec40`).
- Run kit: `R/kit/kit.sh` (read its header). Every call needs `LENSDIR=R/<lens>`. Commands:
  `pcrec base|subject ARGS`, `pair NAME 'PAT' [FLAGS]` (both trees, same basename, cmp; pass patterns in
  SINGLE quotes or via a file, and check the `Pattern:` header of any emitted file you cite),
  `g2 [--plant ID|--plants|--reach]` (the subject's run_g2_pctx.sh with your TMPDIR and G2PC_KEEP=1: the
  work dir holds every pass's generated site file `p/g2c_sites.c`, the stated table, the trace, join and
  driver logs), `pcre2 'PAT' 'SUBJECT'`.
- A full `kit.sh g2` run takes about 1 minute on this Mac (11 passes); it was GREEN at setup
  ("checks failed: 0"). The work dir it keeps is your PC1 emitted-text source: the corpus has none.
- Plants: the PLANT tree `R/ptree` (a writable `git archive` of the subject, denied files removed, the review
  build's libpcrec.a copied) belongs to the CHECK-ADEQUACY lens ONLY. Other lenses plant nothing.
- Compile budget: at most 400 pcrec compiles per lens (a `pair` = 2), and at most 15 full `kit.sh g2` runs
  (plant runs included) per lens. State your matrix's product next to this cap before running it.
- `--emit-facts` prints to stdout and takes no `-o`.

## Denylist (D27 applied to review: never read, never grep, exclude from EVERY diff and grep)
docs/dev/lanes/lc1b* (the lane report and deliver; EXCEPT R/R/lc1b_rulings.md, which you may read),
docs/dev/lanes/lc0*, docs/dev/lanes/lc1a*, docs/dev/lanes/lcg2*, memfn/tests/g2/pctx_oracle/REPORT.md,
memfn/docs/journal.md, memfn/docs/responses.md, memfn/docs/wake.md, docs/dev/reviews/*memfn-lc0* and
*memfn-lc1a* (files and dirs) and their lines in docs/dev/reviews/INDEX.md, `git log` bodies beyond subject
lines, every other worktree under /Users/claude/pcrec/worktrees/ (except the review tree), R/.coord/, other
lenses' dirs, and /var/tmp/pcrec-claude/scratch/{lc1b,lcg2,kit,crit-memfn-lc0,crit-memfn-lc1a}/.
Git pathspec excludes to append to EVERY git diff/grep:
`':!docs/dev/lanes/lc1b*' ':!docs/dev/lanes/lc0*' ':!docs/dev/lanes/lc1a*' ':!docs/dev/lanes/lcg2*' ':!memfn/tests/g2/pctx_oracle/REPORT.md' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md' ':!memfn/docs/wake.md' ':!docs/dev/reviews'`
PLAIN grep -r ignores pathspecs: add `--exclude=lc1b_report.md --exclude='lc0*' --exclude='lc1a*' --exclude='lcg2*' --exclude=REPORT.md --exclude=journal.md --exclude=responses.md --exclude=wake.md --exclude-dir=reviews --exclude-dir=lc0_evidence`, and never grep under worktrees/ other than the review tree.
Comments in the subject's code that POINT at the lane report (e.g. "docs/dev/lanes/lc1b_report.md 'Plants
and mech'") are not an invitation: do not open it. The lane's deliver/report files are INPUTS, never written.

## Output format
- Your findings file `R/<lens>/findings.md` does NOT exist yet: CREATE it as your FIRST action with headings
  `# <LENS> findings`, `## Findings`, `## PROBED-AND-HELD`, `## End`, then APPEND each finding the moment you
  have it, one append per finding (shell `cat >>` or Edit; a whole-file Write may be refused for a subagent:
  if a write is refused, SendMessage the finding to the coordinator at once marked "relayed").
- Each finding under `## Findings` (never under PROBED-AND-HELD): id `<LENS>-n`; CONFIRMED (with a repro:
  input, exact command, observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed /
  size / maintenance / doc / design); effort; blast radius; file:line or §. A finding against a ruled D-row
  cites it and argues, or drops. A claim that a row IS or IS NOT admitted cites the admission function's
  inputs from the code (file:line), never from stamps alone.
- `## PROBED-AND-HELD`: what you probed that held, with case counts. State the minimum witness size your
  pool reached (a 0-diff below a witness's size is not evidence).
- Last, under `## End`: the line `CRITIC COMPLETE <lens>`.
- Then run `/Users/claude/pcrec/scripts/lanecheck --dir R --deliver R/<lens>/deliver <lens>` and end only after
  it prints `lanecheck: DONE rc=0` (it prints `DONE rc=1` on a failure: fix the file and re-run).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation:
  the CRITIC COMPLETE line in your file is the delivery.
- Long runs (a g2 run is ~1 min): run them in the background and poll their log; never block for minutes.
