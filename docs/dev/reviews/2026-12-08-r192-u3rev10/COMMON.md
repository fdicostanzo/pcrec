# COMMON brief, review r192 crit-u3rev10 (DESIGN mode, RE-CHECK, LIGHT, 2 critics)

`<round>` below = /var/tmp/pcrec-pcrec/scratch/crit-u3rev10 (absolute paths everywhere).

## Scope mandate (read first)
Work touches ONLY the pcrec repo at /home/pcrec/projects/pcrec and this round dir (temp root /var/tmp/pcrec-pcrec;
/tmp is not used). NOTHING in pcrec-bench (/home/pcrec/projects/pcrec-bench), not even reads. You are READ-ONLY on the
repo: no edits, no commits, NEVER run `make` or any suite, never `cd` into `worktrees/` (use absolute paths,
`git -C`, or a `( cd X && ... )` subshell). Write scratch ONLY under your own `<round>/<lens>/` subdirectory. No
process kills. Your deliver file and findings file are INPUTS you append to; never delete or overwrite them.

## Subject (frozen)
- docs/design/checkers.md REVISION 10, section "U3: the default flip (REVISION 10; ...)", commit 8a8f17cfe on branch
  lane/u3plan. READ THE COPY `<round>/R/subject/checkers.md` (the U3 section is lines 1151-1386; `grep -n` it).
- This is a RE-CHECK. The previous reviewed revision is REVISION 9 (commit 6b446ef16), reviewed in round r191.
  `<round>/R/subject/rev9_to_rev10.diff` is exactly what rev 10 changed in checkers.md: scope your reading with it.
  `<round>/R/subject/evidence_rev9_to_rev10.diff` is what changed in the evidence. Rev 9's whole file:
  `<round>/R/prev/checkers_rev9.md`. The rest of checkers.md is CONTEXT, reviewed earlier.
- r191's review and its manager rulings are your requirements: `<round>/R/req/2026-12-08-r191-u3rev9.md` (findings
  F1-F20 and "## Manager rulings (2026-12-08)" 1-4 at its end: the RULINGS WIN over the draft's proposals) and the
  critic texts in `<round>/R/req/2026-12-08-r191-u3rev9/`. Allowed in full. Manager ruling 1 in brief: rev 10 re-scores
  P4 at site B's own unit (interned pre-minimization cells, counted by the counter's own instrument) and DERIVES the
  budget there, not adopting 16,384 by quote. Ruling 2: `cells-lever` = (a) an observable now (WHY text + stamp name
  the budget), (b) a test-only lever now (registry `harness-only:`), (c) a public raise-only lever deferred to
  [IFACE-PUSH]. Ruling 3: owner questions put only with every fact RUN and quoted. Ruling 4: fidelity, not reproduction.
- It is a BUILD PLAN for a MOVER: step 4 makes the `product` row (a capture-free, bounded, multi-character lookaround
  hosted in the DFA as a checker product, today reached only by `build/pcrec-harness --harness=product`) the DEFAULT.
  Rev 10's size policy: a lower bound at site A (read off the first mandatory NFA's checker entries), then a running
  budget of 16,384 cells (states interned by mandatory machines x their row's classes, plus priming rows) at site B,
  every overflow exit declining to today's artifact.
- BUILD commit (what a build lands on) = main HEAD 628cdb9fd. src/, cli/, lib/, tests/ are IDENTICAL to the subject's
  base 4a887001c, so every code cite in the subject should hold there. A cite that does not hold is a finding.
- Rulings: read decisions.md / plan.md / architecture.md ONLY as the frozen copies `<round>/R/req/{decisions,plan,
  architecture}.md`, or `git show 628cdb9fd:path`; never the live tree. Cite plan rows by [TAG], NEVER `plan.md:N`.

## The subject's committed evidence, and the coordinator's re-run
- Read-only copies: `<round>/R/evidence/`: rev10.py, patch_counter.py (+ counter.patch, its diff), cost10.py,
  score10.py, rev10_spot.sh, and their outputs rev10_4a887001c.tsv (580 rows), cost10_16384.tsv, cost10_8192.tsv,
  score10_4a887001c.txt, rev10_spot.txt; plus rev 9's and rev 8's scripts and TSVs. READ EACH SCRIPT'S HEADER AND
  CODE for what it really computes; a header's own claim ("this is the formula the design states") is not evidence.
- Coordinator re-run at 628cdb9fd, the counter build rebuilt from patch_counter.py (verdicts read from the outputs,
  never an exit code): rev10.py REPRODUCES (580 rows, 0 diffs on every non-instruction column, instructions within
  0.011%); cost10.py at 16,384 and 8,192 REPRODUCES (only pre_ins moves, within 0.04%); score10.py is byte-identical on
  both the committed and the re-run TSVs; rev10_spot.sh reproduces (instruction counts only, < 0.01%). Reproduction is
  NOT fidelity: that is this round's question.
- A runnable copy for the scripts: `W=<round>/runW` (build/ = the review tree's; docs/dev/lanes/u3plan_evidence/ =
  the evidence). `CNT=<round>/cnt/tree/build` (the counter build). Subset re-run: `W=<round>/runW CNT=<round>/cnt/tree/build
  OUTDIR=<round>/<lens>/out ONLY='regex-on-tag' PROCS=4 python3 -I <round>/runW/docs/dev/lanes/u3plan_evidence/rev10.py
  > <round>/<lens>/x.tsv` (count each row's compiles in your budget). Never run a script with OUTDIR outside your dir.
  The counter tree's patched source is readable at `<round>/cnt/tree/src/` (diff it against the review tree's src/).

## Trees, binaries and the run kit (built once; never build)
- Review tree: /home/pcrec/projects/pcrec/worktrees/crit-u3rev10 (at 628cdb9fd): build/pcrec (default) and
  build/pcrec-harness (accepts `--harness=product`, `--list-axes`, `--list-limits`).
- `bash <round>/kit/arms.sh -p 'PATTERN' -o <round>/<lens>/NAME [--perf] [--trace] [--cnt] [--budget B] [--stop]
  [-- extra flags for every arm]` (or `-f FILE`): compiles D (default, NAME/D/art.c) and L (lever, NAME/L/art.c), ONE
  basename, so bytes compare. Prints rc, bytes, instructions:u (--perf), the EMITTED table cells (post hoc: NOT site
  B's unit), RX_ENGINE/_SEL/_WHY/_DFA_START/_DFA_SCAN, stderr head, `CMP D==L`. `--trace`: L's PCREC_DFA_BUILD_TRACE.
  `--cnt`: also the COUNTER build (arm C), trace on: its DFABUILD lines carry `ncell`, `opt`, `acells` (the running
  mandatory-cells total of the attempt: site B's quantity), `DFABUILD attempt=N` markers, and `DFACHK bmin=..` lines;
  `--budget B` runs C with the site-B exit probe (PCREC_U3_BUDGET=B: rc 8 and a `decline=product site=cells` line when
  a product-bearing attempt interns its (B+1)-th cell); `--stop` runs C with the site-A probe (PCREC_U3_STOP=1: rc 7 in
  the first checker_build after its width walk). With --perf, C's instructions:u too. Checked spellings: `-- -e utf8`,
  `-- -e utf8 --ucp`, `-- -i`, `-- --engine=dfa`, `-- -fno-ctx-node`. Each arm runs under scripts/watchdog (300 s, 4 GB).
- `--emit-facts` prints to stdout and takes no `-o`: `build/pcrec --features all --emit-facts --pattern 'P'`.
- Any compile of a GENERATED or growth family you write yourself runs under
  `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- cmd`, never bare `timeout`.
- BUDGET: total 1,300 pcrec compiles for the round: fidelity 800, rulings 500 (one kit call = 2 compiles, +1 with
  --trace, +1 with --cnt/--budget/--stop). State any matrix as a product beside your cap. Pass patterns in single quotes
  or via a file; check the `Pattern:` header of an emitted file before citing a byte or route claim.
- `perf stat -e instructions:u` is fine (load-insensitive). Do NOT run wall-clock timing; do NOT run pcrec-bench.
- STATE THE MINIMUM WITNESS LENGTH / SIZE YOUR PROBES REACHED: a clean result below a witness's size is not evidence.

## Guide files and documents to read against
docs/dev/guide/architecture.md (goals), docs/design/CLAUDE.md (standing questions), docs/dev/learnings.md §3;
docs/spec/limits.md (§3.3 compile budgets, §8.4 the fit ladder), docs/spec/tuning.md §2.32; src/limits.def;
src/ir/dfa.c (`intern`, `prime_walk_body`, `subset_charge`, the state cap), src/opt/dfamemo.c (`PcrecBuildSite`,
`checker_build`, the build trace, `nfa->chks[]`), src/core/compile.c (`fit_rungs[]`, `fit_attempt_bound`,
`fit_tables_selfcheck`, `decline-dfa-size`, the attempt seed), src/ir/ctxnode.c (`pcrec_look_rows[]`); find each with
`git -C /home/pcrec/projects/pcrec/worktrees/crit-u3rev10 grep -n`.

## Denylist (D27): never read, grep or diff these
- docs/dev/lanes/u3plan_report.md, docs/dev/lanes/u3plan_rulings.md and every docs/dev/lanes/u3plan_*.md /
  u3plan_*.txt (the lane's report, its REVISION 9/10 disposition tables and rulings: find the answers IN THE DESIGN).
  docs/dev/lanes/u3plan_evidence/ IS ALLOWED (use the R/evidence copies).
- commit message BODIES (subject lines only: `git log --format=%s`).
- docs/dev/dev_journal.md (all of it, for this round).
- job logs, the box queue, other worktrees under worktrees/ (only crit-u3rev10 is yours), `<round>/.coord/`, the
  other critic's dir, other rounds' and lanes' dirs under the temp root (scratch/u3rev10, scratch/u3plan,
  scratch/crit-u3rev9 above all). r191's review and critic texts ARE allowed, as the copies under R/req/.
- Exclude in every git diff/grep: `':!docs/dev/lanes/u3plan_*.md' ':!docs/dev/lanes/u3plan_*.txt' ':!docs/dev/dev_journal.md'`;
  plain grep -r: `--exclude='u3plan_*.md' --exclude='u3plan_*.txt' --exclude=dev_journal.md --exclude-dir=.coord --exclude-dir=worktrees`

## Output format
- Your findings file `<round>/<lens>/findings.md` is PRE-CREATED with headings. APPEND to it (Edit, or `cat >>`),
  NEVER Write over it (the harness refuses a subagent's whole-file Write and the file stays empty). Append each
  finding THE MOMENT YOU HAVE IT, one append per finding, under `## Findings` (above `## PROBED-AND-HELD`).
- Finding: id `<LENS>-n`; CONFIRMED (repro: input, command, observed vs expected) or SUSPECTED (what would confirm);
  severity (answer / speed / size / maintenance / doc / design); effort; blast radius; the subject's step/section name
  plus R/subject line numbers. A finding against an r191 manager ruling or a D-row cites it and argues, or drops. For
  each finding: what the design should say or do instead and, where you see one, the GENERAL FORM and what it unlocks
  (with a trigger).
- `## PROBED-AND-HELD`: what you probed that held, with case counts.
- End: write `CRITIC COMPLETE` under `## End`, then run
  `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-u3rev10 --deliver <round>/<lens>/deliver.txt <lens>`
  until it prints `lanecheck: DONE rc=0` ("DONE rc=1" is a failure: fix and re-run).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation; the
  file is the delivery. If an append to your file is REFUSED, SendMessage your findings to the coordinator at once,
  marked relayed, or put them in your final reply.

## Assignments (one owner per topic; do not cross)
- FIDELITY of every formula and figure the size policy states, against the script that computes it, and the BUDGET
  scored by the counter's own instrument at its own site: the lower bound (its counting rule "read off the first
  mandatory NFA's checker entries", what rev10.py's `lb` column sums, premise (1) `lb <= chk_states`), the counter
  build vs site B's text (its two increments, mandatory-only, product-bearing test, reset point), the per-witness
  table and the derivation of 16,384 (the gap's endpoints, the rule, the margins), the decline costs (x1.51 / x1.46,
  the site-B and site-C costs, x61.9, "never by an upper bound"), the population compile total x0.85, and the two
  standing questions SIBLING OF A FAMILY and GENERAL FORM + UNLOCKS for the cells row: the **fidelity** lens only.
- r191 COVERAGE (every finding F1-F20 answered as dispositioned, and manager rulings 1-4 as RULED), the fit row /
  site C / steps 3b, 3c, 4a-4c text (fix-induced: does any fix add a read, a row or a check that today's code
  contradicts; cites at 628cdb9fd), every FACTUAL sentence of the four owner questions (`size-policy`, `deny-tier`,
  `deny-spelling`, `island-wording`) RUN and quoted, each option stated fairly and answerable in one line, and
  verbatim checks of quoted rulings (D119 items 4/5, the r191 rulings): the **rulings** lens only. Where an owner
  fact restates a size-policy figure, the rulings lens checks the sentence matches the design's own figure; the
  figure's fidelity to its script is the fidelity lens's.
