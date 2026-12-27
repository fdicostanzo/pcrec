# COMMON brief: critic round r396 memfn-walkvector-rev3 (DESIGN mode, SIZED re-check, the last check before the build go under D239)

Read this whole file first, then your own lens prompt.

## Scope mandate (binding)
- ONLY the pcrec repo (/Users/claude/pcrec) and pcrec-bench, both READ-ONLY to you. No commits, merges, pushes, branch or worktree operations. Never run `make` or any suite. Never touch /Users/fdicostanzo or anything else on the machine.
- Write ONLY under your own dir `RD/<lens>/` (RD = /var/tmp/pcrec-claude/scratch/crit-memfn-walkvector-rev3). Export `PCREC_TMPDIR=/var/tmp/pcrec-claude TMPDIR=RD/<lens>/tmp` (mkdir it) before any tool run.
- A hook blocks `cd` into worktrees/: use absolute paths, `git -C`, or a `( cd X && ... )` subshell.
- Mac facts: arm64 M1 Max. Plain `gcc` is clang; `gcc-16` is GNU gcc. Bare `timeout` is GNU. Any pcrec compile of a generated or growth family runs under `/Users/claude/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...`.
- QUIET WINDOW: the kit owes main a 15-minute Mac TIMING run, likely 01:30-02:00. **Before every heavy command (a gcc-16 build of a C file, a loop of more than ~20 compiles, a cell sweep), check `ls RD/.coord/PAUSE`; while it exists, run nothing heavy (reading and grepping are fine) and re-check every few minutes.** (You may `ls` that one path; reading anything else in `.coord/` is denied.)
- Compile budget: at most 300 `build/pcrec` compiles per critic in total; a BASE/PROTO compare pair counts 2. State the product next to any matrix you run.
- Pass patterns in single quotes or via a file; check the `Pattern:` header of an emitted file before citing it.

## Subject (frozen; rev-parsed by the coordinator at 00:44, 2026-12-27)
- `docs/design/memfn/walk_vector.md` **rev 3**, doc commit b648d0d55, on branch `lane/memfn-r64` @ 2e22f02c9.
  Read-only copy: `RD/R/subject/walk_vector_rev3.md`. Rev 2 (cac03afbe, r395's subject): `RD/R/subject/walk_vector_rev2.md`. **The diff to review:** `RD/R/subject/rev2_to_rev3.diff` (761 lines).
- Previous round (NOT denied): r395, `RD/R/subject/r395_review.md` (finding ids R1-R32). Its critic files: `git -C /Users/claude/pcrec show 2e22f02c9:docs/dev/reviews/2026-12-27-r395-memfn-walkvector-recheck/<lens>.md` (ready-u1, ready-u2, ready-u3, aggregation, ruling).
- BUILD TREE: lane/memfn-r64 @ 2e22f02c9, whose code (`src cli lib memfn/src memfn/tests tests scripts Makefile`) is byte-identical to origin/main 40db0b691 (checked: empty diff). The review tree is a worktree of it, BUILT (gcc-16): **`W=/Users/claude/pcrec/worktrees/crit-memfn-walkvector-rev3`** (`$W/build/pcrec`, `$W/build/libpcrec.a`). Read code there or by `git -C /Users/claude/pcrec show 2e22f02c9:path`. Line cites in the doc are "at 0137a36a1"; that commit's code equals the build tree's for memfn/src (check any cite you rely on).
- Client in force: R-62's `docs/design/memfn/walk_table.md` at origin/lane/loopmend a7144654c (not landed): `git -C /Users/claude/pcrec show a7144654c:docs/design/memfn/walk_table.md`.
- Rulings: `git show 40db0b691:docs/dev/decisions.md` (copy `RD/R/subject/decisions_freeze.md`; identical at 2e22f02c9), plan.md at 40db0b691 (blob 89d574d97, same at 2e22f02c9), `memfn/docs/requests.md` at 2e22f02c9 (copy `RD/R/subject/requests.md`). Read rulings from these frozen copies, never the live tree. Find plan rows ONLY by `git show 40db0b691:docs/dev/plan.md | grep -n '^\s*- \[TAG\]'`; never print a row's neighbours.

## Rulings in force that have NO written record at the freeze (quoted verbatim by the launcher)
Main, message of 2026-12-27 ~00:25 (its requests.md record is pushed only in the morning; at the freeze requests.md and architecture.md row 61 do NOT yet carry it):
> "1. vector-loop-wrapper-abi: no step; row 61 corrected. 2. vector-loop-critic-before-timing: critic r391 first, then the timing. 3. vector-loop-r62-order: R-62 first if the timings say yes, then the wrapper, then the vector rows; if R-62 is dropped, the wrapper is first. Building may overlap, landing may not. 4. walk-apart-closure: re-scoped. It stays open and closes only if the wrapper's own numbers on the patterns with two or three compares show the repair. 5. Plan row updated. Re-check of rev 3: r396, sized to the text fixes."

Main, 2026-12-26, vector-loop-wrapper-abi: "NO abi step ... a new always-inline function that carries search code is program text. Precedent: K262 ... the wrapper lands as a (B) re-pin at 121 plus the pins its bytes move, with no changelog entry; the step comes with the vector rows' new MEMFN_FORMS values."

The kit manager's r395 ruling R0: every proposed r395 disposition is accepted. **R5 takes option (a)**, the wrapper as a slot or column over the CHOSEN search row, with its deny as that slot's `opt` and the plan holding both rows. **R6 prefers one shared level-block / token / fit writer if it holds at 0 bytes for FUNC/V/vany, and otherwise keeps them per form with row 44's half and its trigger.**

These rulings are not this round's to re-litigate; check the subject AGAINST them.

## Evidence prepared by the coordinator (re-run at setup; read-only inputs)
- **wv_cand.sh re-run** (rev 3's candidate-terms model): reproduces the committed `docs/dev/lanes/r64rev3_evidence/wv_cand.out` line for line (columns 1-4). Its output: `RD/rerun/wv_cand/wv_cand.out`; the binary `RD/rerun/wv_cand/wv_cand` (usage: `wv_cand LAYOUT PLANT`, LAYOUT U/L/P, PLANT 0,1,50,51,54,55,59). An exit code is not evidence; read the line.
- **Prototype trees** (the two U1 patches the lane could not run; each a `git archive 2e22f02c9` + seeded build + `patch -p1`, then rebuilt with gcc-16; denylisted lane files deleted):
  - `RD/proto/r6/tree` = H6's `r6_shared_writers.patch` (kit_level_block / kit_note_form called by FUNC, vany, V). Built: `RD/proto/r6/tree/build/pcrec`, `.../libpcrec.a`.
  - `RD/proto/r3/tree` = §6's reach plant `r3_reach_plant.patch`.
- **The render diff** (`g2_gen_render.sh TREE OUT`, run on each tree): outputs `RD/render/{parent,r6,r3}/`. `diff -r -x bin parent r6` is **EMPTY**; `parent vs r3` is 7,079 lines over any-x86-64, any-x86-64-v3, mfind-{generic,x86-64,x86-64-v3}-1, simd-x86-64, simd-x86-64-v3 (diffs at `RD/render/parent_vs_{r6,r3}.diff`). Not moved by r3: any-generic, mfind lever 0, v/ (V's witnesses).
- **The R6 identity sweep** (coordinator's job, running): `scripts/emit_sweep.py --ref-bin $W/build/pcrec --bin RD/proto/r6/tree/build/pcrec`, streams c-default, c-vm, composition, at arms default, `-fmemfn-simd=x86-64-v3`, `armv8-a`, `x86-64`. Its verdicts land in `RD/sweep_r6/STATUS` as each arm finishes (logs `RD/sweep_r6/<arm>.log`). Do not run your own corpus sweep; read STATUS. If it is not DONE when you are otherwise finished, record its state and finish.

## Denylist (never read, grep or diff these; exclude them from EVERY git diff/grep)
- `docs/dev/lanes/r64rev3_report.md`, `docs/dev/lanes/r64cut_report.md`, `docs/dev/lanes/r64des*_report.md`, every `*_rulings.md` and `*_deliver.txt`; `memfn/docs/journal.md`, `memfn/docs/responses.md`, `memfn/docs/wake.md`; `worktrees/.mgr/`; other worktrees; `git log` bodies beyond subject lines; job logs; the box queue; `RD/.coord/` (except `ls RD/.coord/PAUSE`); other critics' dirs.
- NOT denied (cited evidence): `docs/dev/lanes/r64rev3_evidence/`, `r64cut_evidence/`, `r64des2_evidence/`, `r64des_evidence/`.
- git pathspec excludes: `':!docs/dev/lanes/*_report.md' ':!docs/dev/lanes/*_rulings.md' ':!docs/dev/lanes/*_deliver.txt' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md' ':!memfn/docs/wake.md'`. Plain grep: `--exclude='*_report.md' --exclude='*_rulings.md' --exclude='*_deliver.txt' --exclude=journal.md --exclude=responses.md --exclude=wake.md --exclude-dir=worktrees`.
- Your deliver file is an INPUT; never write it.

## Output (your findings file EXISTS, pre-created with headings: APPEND to it, never overwrite it with Write)
- File `RD/<lens>/findings.md`. Append with Edit or a shell `cat >> FILE <<'EOF'`. A whole-file Write is refused for subagents and leaves it empty.
- **First, under `## Per-id status`, one line per r395 id in your list: `Rn: FIXED | PARTLY | OPEN | MOOT — <one line, with the rev 3 § and the evidence>`.** Write each line as you settle it.
- Then `## Findings`: append each finding the moment you have it, one append per finding. Id `<LENS>-n`; CONFIRMED (repro: input, command, observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; file:line or §. A finding against a ruled item cites the ruling and argues, or drops. Findings go ABOVE `## PROBED-AND-HELD`.
- `## PROBED-AND-HELD`: what you probed that held, with case counts. State the minimum witness length/size your probes reached.
- Last, under `## End`, the line `CRITIC COMPLETE`.
- Then run `/Users/claude/pcrec/scripts/lanecheck --dir RD --deliver RD/<lens>/deliver.txt <lens>`; it PASSES only on "lanecheck: DONE rc=0". Fix the form and re-run until it does.
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the CRITIC COMPLETE line is the delivery.

## Lens split (one owner per topic; cite the owner instead of repeating)
- **ready-u1** owns: can U1 be BUILT as §3.2/§9.1 write it, at 0 bytes, with true cites and a complete reader list; the prototypes and their runs; U1's checks can fail.
- **aggregation** owns: is each home ONE home (no second mechanism, private copy, narrowed table, look-down walk); the register rows the changed homes touch; the two standing questions.
- **ready-u3** owns: §3.4.4, §4.2's rows/rungs/tokens, §4.3, and §6's U3 rows on them; it is the round's ONLY plant owner (wv_cand variants, plants of the level body).
- R2, R6 and R10 appear in both ready-u1 and aggregation: ready-u1 judges buildability/0 bytes/readers, aggregation judges one-home shape. Each gives its own status line for its half.
