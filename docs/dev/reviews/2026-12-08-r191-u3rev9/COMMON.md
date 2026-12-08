# COMMON brief, review r191 crit-u3rev9 (DESIGN mode, RE-CHECK, LIGHT, 3 critics)

`<round>` below = /var/tmp/pcrec-pcrec/scratch/crit-u3rev9 (absolute paths everywhere).

## Scope mandate (read first)
Work touches ONLY the pcrec repo at /home/pcrec/projects/pcrec and this round dir (temp root /var/tmp/pcrec-pcrec;
/tmp is not used). NOTHING in pcrec-bench (/home/pcrec/projects/pcrec-bench), not even reads. You are READ-ONLY on the
repo: no edits, no commits, NEVER run `make` or any suite, never `cd` into `worktrees/` (use absolute paths,
`git -C`, or a `( cd X && ... )` subshell). Write scratch ONLY under your own `<round>/<lens>/` subdirectory. No
process kills. Your deliver file and findings file are INPUTS you append to; never delete or overwrite them.

## Subject (frozen)
- docs/design/checkers.md REVISION 9, section "U3: the default flip (REVISION 9; ...)", commit 6b446ef16 on branch
  lane/u3plan. READ THE COPY `<round>/R/subject/checkers.md` (the U3 section is lines 1146-1326; `grep -n` it).
- This is a RE-CHECK. The previous reviewed revision is REVISION 8 (commit e6ea9a5e6), reviewed in round r190.
  `<round>/R/subject/rev8_to_rev9.diff` is exactly what rev 9 changed: scope your reading with it. Rev 8's whole file:
  `<round>/R/prev/checkers_rev8.md`. The rest of checkers.md (Part 3, 6.1-6.3, U2e-2) is CONTEXT, reviewed earlier.
- r190's review and its manager rulings are your requirements: `<round>/R/req/2026-12-07-r190-u3design.md`
  (findings F1-F26, "Coordinator note", and "## Manager rulings (2026-12-07)" 1-4 at its end: the RULINGS WIN over the
  draft's proposals) and the critic texts in `<round>/R/req/2026-12-07-r190-u3design/`. Allowed in full.
- It is a BUILD PLAN for a MOVER: step 4 makes the `product` row (a capture-free, bounded, multi-character lookaround
  hosted in the DFA as a checker product, today reached only by `build/pcrec-harness --harness=product`) the
  DEFAULT, so ~520 patterns move VM -> DFA. Rev 9 adds a SIZE POLICY ("LB + P4": a pre-build lower bound, then a
  running budget of 8,192 table cells per product-bearing attempt, every overflow exit declining to today's artifact).
- BUILD commit (what a build lands on) = main HEAD aec6158e2. src/, cli/, lib/, tests/ are IDENTICAL to the subject's
  base 4a887001c, so every code cite in the subject should hold at aec6158e2. A cite that does not hold is a finding.
- Rulings: read decisions.md / plan.md / architecture.md ONLY as the frozen copies `<round>/R/req/{decisions,plan,
  architecture}.md` (= main df191d3f8), or `git show aec6158e2:path`; never the live tree.

## The subject's committed evidence, and the coordinator's re-run
- Committed evidence (read-only copies): `<round>/R/evidence/` = rev9.py, cells.py, composed.py, score.py and their
  outputs rev9_4a887001c.tsv (546 rows: 522 movers + 24 witnesses; columns tag, minw, maxw, LB, D_/L_/N_ ins,bytes,
  eng,sel, L_cells_*, L_max_interned, L_charge_sum, L_refused, pattern), cells_4a887001c.tsv (L's emitted table cells,
  bytes breakdown), composed_4a887001c.tsv, score_4a887001c.txt; plus rev 8's movers/cost/charge scripts + TSVs.
- Coordinator re-run at aec6158e2 (verdicts, each read from the outputs, never an exit code): rev9.py REPRODUCES
  (546 rows, 0 diffs on every non-instruction column, instructions within 0.08%); cells.py REPRODUCES (0 diffs);
  composed.py REPRODUCES (engines/bytes 0 diffs); score.py on the committed TSVs is byte-identical to
  score_4a887001c.txt, and on the re-run TSVs differs only by two 0.01 roundings. Re-run score outputs:
  `<round>/R/rerun/`.
- A runnable copy for the scripts: `W=<round>/runW` (its build/ is the review tree's; its
  docs/dev/lanes/u3plan_evidence/ is a copy of the evidence). To re-run a SUBSET: `W=<round>/runW
  N1M=<round>/build-n1m OUTDIR=<round>/<lens>/out ONLY='regex-on-tag' PROCS=4 python3 -I
  <round>/runW/docs/dev/lanes/u3plan_evidence/rev9.py > <round>/<lens>/x.tsv` (each row = 4 compiles: count them).
  Never run a script with OUTDIR outside your own dir. Read a script's HEADER and code for what it really computes.

## Trees, binaries and the run kit (built once; never build)
- Review tree: /home/pcrec/projects/pcrec/worktrees/crit-u3rev9 (at aec6158e2): build/pcrec (default) and
  build/pcrec-harness (accepts `--harness=product`, `--list-axes`, `--list-limits`). N reference build (R9-1:
  -DPCREC_MAX_AUTO_DFA_ELEMS=1000000): `<round>/build-n1m/pcrec-harness`.
- `bash <round>/kit/arms.sh -p 'PATTERN' -o <round>/<lens>/NAME [--perf] [--trace] [--n] [-- extra flags for every arm]`
  (or `-f FILE`): compiles D (default, `NAME/D/art.c`) and L (lever, `NAME/L/art.c`) (and N with --n): two dirs, ONE
  basename, so bytes compare. Prints rc, bytes, `instructions:u` (--perf), the emitted table CELLS (sum/max over every
  `rx_*next_state[N]` and `rx_prime_*_next[N]`, cells.py's unit), RX_ENGINE/_SEL/_WHY/_DFA_START/_DFA_SCAN, the stderr
  head per arm, `CMP D==L`, and with --trace L's `PCREC_DFA_BUILD_TRACE` lines (site, interned, charged, refused).
  Checked spellings: `-- -e utf8`, `-- -e utf8 --ucp`, `-- -i`, `-- --engine=dfa`, `-- -fno-ctx-node`. Each arm runs
  under scripts/watchdog (300 s, 4 GB).
- `--emit-facts` prints to stdout and takes no `-o`: `build/pcrec --features all --emit-facts --pattern 'P'`.
- Any compile of a GENERATED or growth family you write yourself runs under
  `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- cmd`, never bare `timeout`.
- BUDGET: total 2,100 pcrec compiles for the round: bound 800, budget 1,000, rulings 300 (one kit call = 2 compiles,
  3 with --n, +1 with --trace). State any matrix as a product beside your cap. Pass patterns in single quotes or via a
  file; check the `Pattern:` header of an emitted file before citing a byte or route claim.
- `perf stat -e instructions:u` (via --perf) is fine; it is load-insensitive. Do NOT run wall-clock timing and do
  NOT run pcrec-bench.
- STATE THE MINIMUM WITNESS LENGTH / SIZE YOUR PROBES REACHED: a clean result below a witness's size is not evidence.

## Guide files and documents to read against
docs/dev/guide/architecture.md (goals), docs/design/CLAUDE.md (standing questions), docs/dev/learnings.md §3;
docs/spec/limits.md (§3.3 compile budgets, §8.4 the fit ladder / `fit_rungs[]`, §8.7 `--warn-emit-bytes`),
docs/spec/tuning.md §2.32; src/limits.def; src/ir/dfa.c (`subset_charge`, the state cap, the build trace),
src/compile*.c (`fit_rungs[]`, `decline_kinds[]`, `fit_record`, `COMPILE_MAX_ATTEMPTS`, `job_cleanup`), src/ir/ctxnode.c
(`pcrec_look_rows[]`, `pcrec_look_product_body_ok`); find each with `git -C <tree> grep -n`.

## Denylist (D27): never read, grep or diff these
- docs/dev/lanes/u3plan_report.md, docs/dev/lanes/u3plan_rulings.md and every docs/dev/lanes/u3plan_*.md /
  u3plan_*.txt (the lane's report, its REVISION 9 disposition table and its rulings: find the answers IN THE DESIGN).
  docs/dev/lanes/u3plan_evidence/ IS ALLOWED (use the R/evidence copies).
- commit message BODIES (subject lines only: `git log --format=%s`)
- docs/dev/dev_journal.md (all of it, for this round)
- job logs, the box queue, other worktrees under worktrees/ (only crit-u3rev9 is yours), `<round>/.coord/`, other
  critics' dirs, other rounds' and lanes' dirs under the temp root (scratch/crit-u3design, scratch/u3plan,
  scratch/u3rev9 above all: the subject's "scratch" runs are cited, but their committed extracts are your evidence).
- Exclude in every git diff/grep: `':!docs/dev/lanes/u3plan_*.md' ':!docs/dev/lanes/u3plan_*.txt' ':!docs/dev/dev_journal.md'`;
  plain grep -r: `--exclude='u3plan_*.md' --exclude='u3plan_*.txt' --exclude=dev_journal.md --exclude-dir=.coord --exclude-dir=worktrees`

## Output format
- Your findings file `<round>/<lens>/findings.md` is PRE-CREATED with headings. APPEND to it (Edit, or `cat >>`),
  NEVER Write over it (the harness refuses a subagent's whole-file Write and the file stays empty). Append each
  finding THE MOMENT YOU HAVE IT, one append per finding, under `## Findings`.
- Finding: id `<LENS>-n`; CONFIRMED (repro: input, command, observed vs expected) or SUSPECTED (what would confirm);
  severity (answer / speed / size / maintenance / doc / design); effort; blast radius; the subject's step/section name
  plus R/subject line numbers. A finding against an r190 manager ruling or a D-row cites it and argues, or drops. For
  each finding: what the design should say or do instead and, where you see one, the GENERAL FORM and what it unlocks
  (with a trigger).
- `## PROBED-AND-HELD` (below Findings): what you probed that held, with case counts.
- End: write `CRITIC COMPLETE` under `## End`, then run
  `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-u3rev9 --deliver <round>/<lens>/deliver.txt <lens>`
  until it prints `lanecheck: DONE rc=0` ("DONE rc=1" is a failure: fix and re-run).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation; the
  file is the delivery. If an append to your file is REFUSED, SendMessage your findings to the coordinator at once,
  marked relayed, or put them in your final reply.

## Assignments (one owner per topic; do not cross)
- THE LOWER BOUND (its formula, proof, side condition, which lookarounds it counts, its unit, the width-fact
  saturation claim R9-6 (a), what the evidence computes for LB, and its interaction with step 1's NESTED-LOOP-GROWTH
  R1): the **bound** lens only.
- THE CELLS BUDGET (8,192; the gap; the unit measured vs the unit site B counts), THE DECLINE SITES B and C and the
  `decline-product` fit row ("every overflow exit declines to today's artifact, byte for byte"), the score table's
  numbers and GU3's ratios, and the two standing questions SIBLING OF A FAMILY and GENERAL FORM + UNLOCKS for the
  policy row: the **budget** lens only.
- r190 COVERAGE (every finding F1-F26, the coordinator note, and manager rulings 1-4, answered as RULED), every
  FACTUAL sentence of the owner questions (`size-policy`, `deny-tier`, `deny-spelling`, `island-wording`) and the
  manager's `projection-clause`, RUN, not hand-worked; new code cites in steps 1-4 (fix-induced reads/rows); verbatim
  checks of quoted rulings: the **rulings** lens only.
