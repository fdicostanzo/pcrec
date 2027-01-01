# COMMON brief — critic round r448 memfn-walkbound-code (CODE mode), kit request R-69

## Scope mandate (binding; root CLAUDE.md)
- Touch ONLY the pcrec and pcrec-bench repositories, and both are READ-ONLY to you. You write ONLY under your own
  dir `/var/tmp/pcrec-claude/scratch/crit-memfn-walkbound-code/<LENS>/` (the coordinator made it). In EVERY shell:
  `export TMPDIR=/var/tmp/pcrec-claude/scratch/crit-memfn-walkbound-code/<LENS>/tmp PCREC_TMPDIR=/var/tmp/pcrec-claude`
  (mkdir the tmp dir first). BSD `mktemp -d` needs a template: `mktemp -d "$TMPDIR/x.XXXXXX"`.
  Never /tmp, never /var/folders, never /Users/fdicostanzo, no home/system config.
- Never run `make`. Never take or touch any lock (the Mac suite lock is the coordinator's), never queue a box job.
  Run NO `tests/codegen/*` script on the Mac (K287). If you run `scripts/emit_sweep.py`, set `PCREC_BOXLOCK=0` and
  `--jobs 2`. No `cd X && ...` (use `(cd X; ...)` subshells or absolute paths, `git -C`). Kill only via
  `/Users/claude/pcrec/scripts/safekill PID`. Never `rm` a path holding a variable or glob. Never read PCRE2 source.
  Spawn no subagents. Never edit a file in any tree the coordinator built (copy what you want to mutate into your dir).
- The deliver/lanes files are INPUTS, never written. The cloud is already running `make test`, recidentity and
  mechrows at the SUBJECT: do not try to run or re-create those.

## Subject (frozen 2027-01-01 08:26)
- SUBJECT = branch `lane/memfn-r69` at `2e68a0b40c663c46a77ba02384b51b9dadfe6788`. BASE for the round = main
  `c51bc6c0a` (origin/main). The lane's history in three UNITS, each with its own base:
  - **B0** = `c51bc6c0a..8d8f652e1`: walk_bound.md rev 1-3 (design, already reviewed as r447: not your subject) and
    R-67's 33 commits cherry-picked onto it (R-67's code had its own rounds). IN SCOPE from B0: its CONFLICT
    RESOLUTIONS, and the B0 merge defect that unit B found and fixed (wrap_shape_check's walk-vector form: two
    `--memfn=` flags, the later won, the level denies were lost).
  - **A** = `8d8f652e1..cfb49dfdf`: `kit_compiler_block`, the one writer of a compiler block's `#define` lines, claimed
    to move NO emitted byte (3,870 pairs, BASE = 8d8f652e1), its proof `docs/dev/lanes/r69build_evidence/cblock_identity.{py,txt}`.
  - **B** = `cfb49dfdf..2e68a0b40`: the mend (wf_loop_define: LIM from the stop byte's offset d; `if (!(BOUND)) break;`
    on the stop path; the owner's comment; bit test deleted; the PLACE CLAUSE's one-arm WL pair), checks, rows, spec,
    evidence, and the abi readers 124 -> 126 in their own commit `2449bb2f3`.
  - Diff a unit: `git -C /Users/claude/pcrec diff <from> <to> -- <paths> $EXCL` with `$EXCL` below.
    `tests/ci/cloud_*_shards.tsv` are regenerated tables (skim only).
- THE DESIGN it builds: `docs/design/memfn/walk_bound.md` rev 3 (commit b100ce22b) — §12 is the build plan (units B0, A,
  B), §2.2/§2.3 the loop and its place (with the "rev 3.1 note (build)" in §2.3, commit 62494c45d), §4.1 the writer and
  its proof, §5 rows/abi/spec, §6 comment/check/row/LIMIT. Read it at the SUBJECT tree.
- RULINGS: `R/r69d_rulings.md` (a read-only copy of docs/dev/lanes/r69d_rulings.md at the subject; R-0..R-9; there is
  no R-4). R-7 and R-9 are the kit manager's build rulings, agreed by main. THE REQUEST: `R/R69_request.md` (memfn/docs/
  requests.md's three R-69 sections, verbatim). Read decisions.md / plan.md ONLY via
  `git -C /Users/claude/pcrec show c51bc6c0a:docs/dev/decisions.md` (D252, D258, D207, D76, D94, D155, D80, D77, D233).
  The design's own review, for looking up an id it cites (F-n, FI-n) and NOTHING else: `R/2027-01-01-r447-memfn-walkbound-design.md`.
- The guide: `docs/dev/guide/README.md`, `coding.md`, `style.md`, `critics.md`; `memfn/CLAUDE.md`, `memfn/src/CLAUDE.md`.
- STAGED SUBJECT (accepted interim states; do not file them as such):
  - Unit T (the TIMING) has NOT run and is out of scope; files it will write (e.g. `docs/dev/lanes/r69time_result/`)
    do not exist yet. Unit L (the draw) is a separate blinded lane you must not read. Unit P (object check verdict,
    stop-path listing on Linux gcc 15.2) is OWED.
  - Linux-only legs are OWED by the lane to the cloud/Linux (x86 gcc answers, `tests/codegen/run_landmark_walk.sh` §5,
    S5990's cloud run, identity pins needing a Linux sha). Whether each OWED item is NAMED with an exact command is in
    scope; running them is not.
  - The abi number 126 is main's (R-6: 125 is unit C's, which may land first; main renumbers at landing otherwise).

## DENYLIST (D27) — never open, grep, diff or cat these
- `docs/dev/lanes/r69build_report.md`, `docs/dev/lanes/r69d_report.md`, `r69d2_report.md`, `r69d3_report.md`,
  `docs/dev/lanes/*_deliver.txt`, `memfn/docs/journal.md`, `memfn/docs/wake.md`, `docs/dev/lanes/r69time_rule.md`,
  anything under `docs/dev/lanes/r69list_evidence/`, the branch `lane/memfn-r69list`; also any review file on this
  subject, `git log` BODIES (subject lines only: `git log --format='%h %s'`), job logs of the lane, OTHER worktrees
  under /Users/claude/pcrec/worktrees/ (only crit-memfn-walkbound-code is yours), the box queue, and in the round dir
  `.coord/` and other lenses' dirs.
- These files are DELETED from every tree the coordinator built. For git, always append
  `EXCL=(':!docs/dev/lanes/r69build_report.md' ':!docs/dev/lanes/r69d_report.md' ':!docs/dev/lanes/r69d2_report.md' ':!docs/dev/lanes/r69d3_report.md' ':!docs/dev/lanes/*_deliver.txt' ':!memfn/docs/journal.md' ':!memfn/docs/wake.md' ':!docs/dev/lanes/r69time_rule.md' ':!docs/dev/lanes/r69list_evidence')`
  to every `git diff`/`git grep`/`git show` over a directory. For plain grep:
  `--exclude=r69build_report.md --exclude=r69d_report.md --exclude=r69d2_report.md --exclude=r69d3_report.md --exclude='*_deliver.txt' --exclude=journal.md --exclude=wake.md --exclude=r69time_rule.md --exclude-dir=r69list_evidence --exclude-dir=.coord`.
- Everything else under `docs/dev/lanes/r69build_evidence/`, `r69why_evidence/`, `r69why_report.md`, `r69d*_evidence/`
  IS subject evidence: read it. R-67's lane reports (`docs/dev/lanes/r67*_report.md`) are an earlier lane's CLAIMS;
  read code and evidence first.

## Trees (all built once with `make CC=gcc-16`; selectors for the kit)
| selector | commit | path |
|---|---|---|
| `subject` | 2e68a0b40 | `/Users/claude/pcrec/worktrees/crit-memfn-walkbound-code` (review worktree) |
| `base` | c51bc6c0a (main) | `$RD/trees/base` |
| `b0` | 8d8f652e1 (B0 tip = unit A's BASE) | `$RD/trees/b0` |
| `unitA` | cfb49dfdf (unit A) | `$RD/trees/unitA` |
| `plant:S6075` `plant:S5992` `plant:S5990` | 2e68a0b40 + that row's edits (exact SAB_COUNT) | `$RD/plants/<ROW>/tree` |
| `plant:S5990_at_A` | cfb49dfdf + S5990's edit | |
| `plant:V1_pair_before_block` | 2e68a0b40, wf_loop_define writes the PLACE CLAUSE's one-arm pair BEFORE the WL block (R-8 (a)'s feared order) | |
| `plant:V2_place_clause_dropped` | 2e68a0b40, wf_loop_define never writes the PLACE CLAUSE's pair | |
`$RD` = `/var/tmp/pcrec-claude/scratch/crit-memfn-walkbound-code`. Each tree has `build/pcrec`, `build/pcrec-harness`,
`build/libpcrec.a`.

## Run kit (`$RD/kit/`)
- `kit/tree.sh SEL` prints the tree root. `kit/emit.sh SEL OUTDIR PATFILE [pcrec flags]` compiles the pattern in
  PATFILE (exact bytes: `printf '%s' '\d{8}' > f`) as `-p rx [flags] -o OUTDIR/rx.c` under watchdog; OUTDIR must not
  exist. Use `--features all` (and `--no-captures` as the witnesses do). Compare two trees in TWO dirs (same basename).
- `kit/ans.sh SEL OUTDIR PATFILE CCWORDS BANK [pcrec flags]`: emit, build `kit/ansdrv.c` (includes rx.c; exact-size
  heap subjects, every start offset, seeded) with CCWORDS (colon-separated: `gcc-16:-O2`, `gcc-16:-O2:-fsanitize=address`,
  `clang:-O3`, `clang:-target:x86_64-apple-macos:-O2` then run under `arch -x86_64` yourself) and compare with libpcre2
  (10.4x, Homebrew). Last line `ans: cases C differ D`. Add `-DP2OPTS=PCRE2_UTF` / `-DNMAX=..` / `-DITERS=..` via CCWORDS.
  (Sanity: subject `\d{8}` ASan 163,003 cases differ 0; plant:S5992 aborts under ASan.)
- `kit/apply_row.sh ROWFILE TREE` applies a mech row's edits (exact count) — for your OWN copies only.
- `kit/anchor_map.txt`: `scripts/anchor_map.py` over wf_loop_define, wl_stop, wv_define, pf_walk_define,
  pf_walk_loop, kit_compiler_block, kb_printf, kb_vput at the SUBJECT (row -> enclosing function).
- `kit/b0/`: B0's conflict census. `threeway_summary.txt` lists each file both R-67 (`09465a29e`, base `a8c7020f0`)
  and main (`c51bc6c0a`) changed; `threeway/<file>.{O,R67,MAIN,AUTO,B0}` are the merge base, R-67's tip, main, git's
  automatic 3-way merge (with conflict markers) and B0's tip; `<file>.resolution.diff` = AUTO vs B0 (the resolution).
- Vector levels: `-fmemfn-simd=armv8-a` (NEON, runs here), `-fmemfn-simd=x86-64`, `-fmemfn-simd=x86-64-v3` (x86: clang
  only on the Mac, run under Rosetta `arch -x86_64`, DIRECTIONAL); `-fno-memfn-simd`; the row's deny `--memfn=no-walk-loop`.
  At a vector level the artifact holds `#undef RX_MF1_WL` + a one-arm define after the WL block (the PLACE CLAUSE).
  NOTE clang always reads the `#else` arm, so only a gcc-16 build exercises the gcc arm.
- Mac facts: `gcc-16` is gcc (plain `gcc` is clang); no x86 gcc. Bare `timeout` is GNU. Any compile of a generated or
  growth family: `/Users/claude/pcrec/scripts/watchdog -s 120 -m 4g -S <LENS> -- cmd`.

## Coordinator's jobs (results in `$RD/jobs/`; do not re-run them; `jobs/STATUS` is updated as each lands)
- `shape_<tree>.log`: `tests/memfn/wrap_shape_check.py --form walk-loop --every 1` (all four targets) on subject and
  each plant. `cloud_population.log`, `sab_anchors.log` (m6read_check_sab_anchors.py), `reach_arms_selftest.log` at the
  subject. More may land (simdfloor on the V plants): read STATUS.

## Budget
- 800 pcrec compiles per critic in TOTAL (a BASE/SUBJECT pair = 2; `ans.sh` = 1 compile + 1 C build). State any
  matrix's product next to the cap (e.g. `20 patterns x 3 levels x 2 trees = 120`). C builds/runs of artifacts: 300.

## Output format
- Your findings file `$RD/<LENS>/findings.md` EXISTS (pre-created with headings `## Findings`, `## PROBED-AND-HELD`,
  `## End`). APPEND to it (shell `cat >> file <<'EOF'`, or Edit) the moment you have each finding, one append per
  finding; NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty).
  If an append is refused, SendMessage the findings to the coordinator (`crit-memfn-walkbound-code`) at once, marked relayed.
- Each finding: id `<LENS>-n`; CONFIRMED (repro: input, exact command, observed vs expected) or SUSPECTED (what would
  confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; file:line or §.
  A finding against a ruled D-row or R-n cites it and argues, or drops. Findings go under `## Findings`, ABOVE
  `## PROBED-AND-HELD` (what you probed and found sound, with case counts; never a finding under the held heading).
- Pass patterns in single quotes or via a file; check the `Pattern:` header of every emitted file you cite before a
  byte-identity or route claim. State the MINIMUM WITNESS LENGTH / population your probes reached.
- `scripts/lanecheck` PASSES only on "lanecheck: DONE rc=0" (it prints "DONE rc=1" on a failure).
- Last: under `## End` write `CRITIC COMPLETE`, then run
  `/Users/claude/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-claude/scratch/crit-memfn-walkbound-code --deliver /var/tmp/pcrec-claude/scratch/crit-memfn-walkbound-code/<LENS>/DELIVER <LENS>`.
  Final reply at most 150 words; a failed final reply is EXPECTED for a nested agent: the CRITIC COMPLETE line is the
  delivery. Target: complete in about 60 minutes.
