# COMMON brief, review r190 u3design (DESIGN mode, normal size, 4 critics)

`<round>` below = /var/tmp/pcrec-pcrec/scratch/crit-u3design (absolute paths everywhere).

## Scope mandate (read first)
Work touches ONLY the pcrec repo at /home/pcrec/projects/pcrec and this round dir
`/var/tmp/pcrec-pcrec/scratch/crit-u3design/` (temp root /var/tmp/pcrec-pcrec; /tmp is not used). NOTHING in
pcrec-bench (/home/pcrec/projects/pcrec-bench), not even reads. You are READ-ONLY on the repo: no edits, no commits,
NEVER run `make` or any suite (anywhere), never `cd` into `worktrees/` (use absolute paths, `git -C`, or a
`( cd X && ... )` subshell). Write scratch ONLY under your own `<round>/<lens>/` subdirectory. No process kills.
Your deliver file and findings file are INPUTS you append to; never delete or overwrite them.

## Subject (frozen)
- docs/design/checkers.md REVISION 8, the section "U3: the default flip (REVISION 8; ...)" (and the U3 row of "The
  units, in dependency order" it points from), held by commit e6ea9a5e6 on branch lane/u3plan. READ THE COPY:
  `<round>/R/subject/checkers.md` (U3 section starts at the line `## U3: the default flip`; `grep -n` it).
  `<round>/R/subject/rev8.diff` is exactly what rev 8 changed. The rest of checkers.md (Goals ~line 107, Part 3.7,
  3.10, 3.11, Part 6.1-6.3, the U2e-2 section) is CONTEXT the U3 section cites; it was reviewed in earlier rounds.
- It is a BUILD PLAN for a MOVER: step 4 makes the `product` row (a capture-free, bounded, multi-character
  lookaround hosted in the DFA as a checker product, today reached only by `build/pcrec-harness --harness=product`)
  the DEFAULT, so ~520 patterns move VM -> DFA. Steps 0-3 claim default byte-identity; step 4 is "the only mover".
- BUILD commit (what a build lands on) = main HEAD 8b25f9942. src/, cli/, lib/, tests/ are IDENTICAL to the subject's
  base 4a887001c (`git diff --stat 4a887001c 8b25f9942 -- src cli lib tests` is empty), so every code cite in the
  subject should hold at 8b25f9942. A cite that does not hold is a finding.
- Rulings: read decisions.md / plan.md ONLY as frozen copies `<round>/R/req/decisions.md`, `<round>/R/req/plan.md`
  (= main at df191d3f8), or `git show 8b25f9942:path`; never the live tree.

## Requirements the subject must meet (quoted)
1. checkers.md "Goals", "The gate above every goal" (R/subject/checkers.md ~line 109): "every unit that is not a MOVER
   is byte-identical ...; the MOVER units are U3 (the engine move), ...; a mover's non-movers are byte-identical, and
   a moved bench cell slower than its VM-forced twin is RED unless its deny is PUBLIC and the cell is named in the spec
   (D195: a change that "can be SLOWER on real input" gets a public deny) ... "Slower" is the bench's own noise
   criterion on the cell's two sizes, never a hand number."
2. Review r175 GENERAL-4 items 1-7 (`<round>/R/req/r175.md`, the "### GENERAL-4" heading, ~line 137-146; READABLE).
   Its ruling (same file, ~line 206): "GENERAL-4 (the default-flip walk, items 1-7) is carried into the plan's U3 row
   as its prerequisite list, not built now."
3. Owner direction 2026-12-07 (its only record is a DENIED journal entry; quoted here, nobody re-verifies it):
   "Proceed through all steps of U3" and "We should complete u3 and the whole U dev process. My interest in the
   predicate work is that each step in building it provide value to pcrec main (where possible)".
4. The memory rule the launcher names (Frank 2026-10-29, memory `pcrec-flag-follows-caller-effect`), quoted: "A public
   deny flag is for a change that can be SLOWER on real input often enough to matter (one flag per such mechanism ...).
   A change that only removes work and whose risk is a WRONG answer ... gets NO public bit, only a TEST-ONLY lever ...
   Public flag bits are scarce ([IFACE-PUSH] hard trigger at <=4 free)." Scope (Frank 2026-11-10): "this rule governs
   PUBLIC FEATURE switches only. It does NOT limit test-only levers (`--harness=`)". Its ruling of record: D195
   (R/req/decisions.md, `grep -n '^## D195'`).
5. Measurements the subject cites (READABLE copies): `<round>/R/meas/u3_fallback_compile_measurement.md`,
   `<round>/R/meas/lbstudy/report.md`, `<round>/R/meas/lbstudy/davis_counts.md` (+ lbstudy's scripts/TSVs beside them).

## The subject's committed evidence and the coordinator's re-run (READ these, do not re-run the whole census)
- Committed (frozen copies, read-only): `<round>/R/evidence/` = movers.py, cost.py, charge.py, analyze.py and their
  TSVs movers_4a887001c.tsv (522 rows: the 520 vm->dfa movers + 2 artifact movers, corpus AND the 6 bench rows),
  cost_4a887001c.tsv (520 movers + 9 design witnesses; `maxw` = Python sre max lookaround-body width in CHARACTERS,
  -1 unparsable), charge_4a887001c.tsv (sum of `PCREC_DFA_BUILD_TRACE` `charged=` per lever compile).
- Coordinator re-run at 8b25f9942 (verdicts): movers.py CORPUS-only reproduces exactly (514 vm->dfa + the 2 artifact
  movers; every byte/stamp field equal); cost.py and charge.py reproduce exactly (bytes/engines 0 diffs, instructions
  within 0.1%; charge 0 diffs). The 6 BENCH movers cannot be re-derived in this round (pcrec-bench is out of scope);
  their rows in movers_4a887001c.tsv (pattern text included) are the only record. An exit code is not evidence.
- THE POPULATION for your counts: `<round>/R/pop/population_corpus_8b25f9942.tsv` = movers.py's full output over all
  6,145 corpus patterns (D_* = `build/pcrec` default, L_* = `build/pcrec-harness --harness=product`; stamps, bytes,
  `CELLS`, `pattern_esc` = Python unicode_escape of the bytes; decode with
  `.encode().decode('unicode_escape').encode('latin-1')`). Limitation (the subject states it): only the `i` and
  utf8 flags are applied, never `--ucp`, `--no-captures`, `-m`, etc.
- Note: emitted bytes depend on the OUTPUT BASENAME length (the C names its basename); compare byte counts only
  under the same basename (the kit uses D.c / L.c). The subject's byte figures used `<idx>_D.c`, a few bytes longer.

## Trees, binaries and the run kit (built once; never build)
- Review tree: /home/pcrec/projects/pcrec/worktrees/crit-u3design (at 8b25f9942): build/pcrec (default) and
  build/pcrec-harness (accepts `--harness=product`, `--list-axes`). Read code there or with `git show 8b25f9942:path`.
- `bash <round>/kit/arms.sh -p 'PATTERN' [-o DIR] [--perf] [--charge] [-- extra flags for BOTH arms]` (or `-f FILE`):
  compiles D (default) and L (lever) and prints rc, RX_ENGINE / _SEL / _WHY / RX_DFA_START / RX_DFA_SCAN, bytes,
  `instructions:u` with --perf, the L arm's summed `charged=` with --charge, and `CMP D==L identical|differ`.
  Checked spellings: `-- -e utf8 --ucp`, `-- -i`, `-- --no-captures`, `-- --engine=dfa`, `-- -fno-ctx-node`.
  Use `-o <round>/<lens>/x` to keep the artifacts. Every compile already runs under scripts/watchdog (300 s, 4 GB).
- Other facts: `build/pcrec --help`; `build/pcrec-harness --list-axes`; `PCREC_DFA_BUILD_TRACE=1` prints one
  `site=... charged=N` line per DFA build site on stderr. The N1 auto budget is 30,000,000 elements (the overflow
  message `dfa overflowed: subset construction exceeds 30000000 elements (N1 auto budget)`).
- Any compile of a GENERATED or growth family you write yourself runs under
  `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- cmd`, never bare `timeout`.
- BUDGET: total 3,000 pcrec compiles for the round: sizepolicy 1,500, decline 800, steps 400, deny 300 (one kit call =
  2 compiles, +1 with --charge). State any matrix as a product beside your cap. Pass patterns in single quotes or via
  a file; check the `Pattern:` header of an emitted file before citing a byte or route claim.
- `perf stat -e instructions:u` is available; instructions are load-insensitive. Do NOT run timing (wall-clock)
  measurements and do NOT run pcrec-bench.

## Guide files and documents to read against
docs/dev/guide/README.md, docs/dev/guide/architecture.md (goals; "NO EXISTING REGEX GETS SLOWER"),
docs/dev/guide/critics.md, docs/design/CLAUDE.md (the standing questions), docs/dev/learnings.md §3 (check design);
docs/spec/tuning.md §2.32 (the `ctx-node` axis, row 2 = product), docs/spec/limits.md (§8.7 `--warn-emit-bytes`),
docs/spec/registry.md §6, docs/spec/cli.md; src/limits.def (or wherever `git grep -n 'N1' -- src` lands);
scripts/emit_sweep.py (streams); decisions D195, D174, D119, D77, D80, D76/D94, D193 (add. 6), D198 (g) as cited.

## Denylist (D27): never read, grep or diff these
- docs/dev/lanes/u3plan_report.md and every docs/dev/lanes/u3plan_*.md / u3plan_*.txt (the lane's report and rulings).
  The directory docs/dev/lanes/u3plan_evidence/ IS ALLOWED (committed evidence; use the R/evidence copies).
- the subject's commit message BODIES (subject lines only: `git log --format=%s`)
- docs/dev/dev_journal.md entries dated 2026-12-07
- job logs, the box queue, other worktrees under worktrees/ (worktrees/u3plan above all; only crit-u3design is yours),
  `<round>/.coord/`, other critics' dirs, other rounds' dirs under the temp root.
- Exclude in every git diff/grep: `':!docs/dev/lanes/u3plan_*.md' ':!docs/dev/lanes/u3plan_*.txt' ':!docs/dev/dev_journal.md'`;
  plain grep -r: `--exclude='u3plan_*.md' --exclude='u3plan_*.txt' --exclude=dev_journal.md --exclude-dir=.coord --exclude-dir=worktrees`

## Output format
- Your findings file is PRE-CREATED with headings. APPEND to it (Edit or `cat >>`), never Write over it.
  Append each finding the moment you have it, one append per finding.
- Finding: id `<LENS>-n`; CONFIRMED (repro: input, command, observed vs expected) or SUSPECTED (what would confirm);
  severity (answer / speed / size / maintenance / doc / design); effort; blast radius; § or file:line (cite the
  subject by its section/step name plus R/subject line numbers). A finding against a ruled D-row or review ruling
  cites it and argues, or drops. For each finding, say what the design should say or do instead (a proposed fix),
  and, where you see one, the GENERAL FORM it is an instance of and what it unlocks (with a trigger).
- Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD` (what you probed that held, with case counts).
- End: write `CRITIC COMPLETE` under `## End`, then run
  `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-u3design --deliver <round>/<lens>/deliver.txt <lens>`
  until it prints `lanecheck: DONE rc=0` ("DONE rc=1" is a failure: fix and re-run).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent; the file is the delivery.
  If an append to your file is REFUSED, put the findings in your final reply, marked relayed.

## Assignments (one owner per topic; do not cross)
- The three SIZE POLICY options (P1/P2/P3), their decline counts, witness verdicts, cost claims, the "width is the
  wrong proxy" claim, P3's constant, the standing questions SIBLING OF A FAMILY and GENERAL FORM + UNLOCKS for the
  policy row: the **sizepolicy** lens only.
- "DECLINE TO TODAY'S ARTIFACT" (step 3): whether a declined pattern can be (and is designed to be) byte-identical to
  today in every stream and arm, where each option's decision is taken, what a failed product attempt leaves behind,
  and how K35's predicted list treats declines: the **decline** lens only.
- The step ORDER and separability (0-5), default byte-identity of steps 1-3, step 4 as the single output-moving
  commit, completeness of step 4's reader/check/spec lists, the r175 GENERAL-4 items 1-7 coverage map, the carried
  rows' triggers: the **steps** lens only.
- The DENY: its tier (public vs internal) against D195 / the memory rule / the gate / r175 GENERAL-4 item 6, the
  bench design of step 0(c) and its verdict rule (what it can and cannot see), free-bit counts, the deny's spelling
  and the island wording (D174, D26, spec hunks): the **deny** lens only.
