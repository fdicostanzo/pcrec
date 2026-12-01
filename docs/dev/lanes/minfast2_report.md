# minfast2: [DFA-MIN-FAST] design rev 1 (review r128 applied)

Lane minfast2 (opus), 2026-12-01. Branch `lane/minfast2`, cut from main d8fb0df66. This lane changed design text plus committed evidence only. Nothing under src/, cli/, lib/, memfn/src/ or tests/ was edited.

## STATE AT HANDOFF

- **Done.** `docs/design/min_fast.md` is PROPOSED rev 1. Every disposition in r128's "Manager rulings" is applied and marked `[r128 <ID>]`, and the note opens with a REVISION 1 block.
- **Evidence** (new, in `docs/design/min_fast/`, listed in its CLAUDE.md):
  - `retime_r1.tsv`: every tests/resource compile under K7_CPU/SIZECAP_CPU, today's build vs the prototype;
  - `wit_r1.tsv`: the witnesses at 30000 for base, prototype and the S-b plant.
- **Rulings file** `docs/dev/lanes/minfast2_rulings.md`: empty at launch and at every re-read (before each commit and before this report). Last R-n applied: none.
- **Owed runs**: none.
- **Next**: the B1+B2 build lane (owner's go: 2026-12-01 min-fast-go), then the CODE round with a soundness lens on the primitive's contract. No further design round.

## FINDINGS APPLIED

Each finding is marked `[r128 ID]` at its place in `docs/design/min_fast.md`.

**Scope and contract**

- **Rulings (B3 split)**: B3 is kept as quoted text marked "NOT IN THIS BUILD; see [REFINE-BY-PRIM]".
  - Its prerequisites are stated, not designed: the dedupe shape (COMPLEXITY-2, with the `[^a]{0,16384}`/`{0,31000}` wide-set witness), the `isl_na`/`rep` read after canon plus a sweep that sees island machines plus a sabotage row (SOUNDNESS-1/-2), S-c's net (READINESS-5), and the wordctx readers.
  - Goal 3 and the non-goals were restated for B1+B2.
- **SIMULATE-1, -2, -3, READINESS-4**: the contract now has clauses (a) through (e), and each one has a B1 drill:
  - (a) an all-marked block does not split, so `nb <= n`;
  - (b) a cord is a nonempty label class, so `nb <= m`;
  - (c) `mark` is idempotent (one compare), the function precondition is stated, and the primitive is memory-safe on any input;
  - (d) the tie rule (SIMULATE-4);
  - (e) lowest-element canon.
  - S-a is reworded to the mechanism it actually plants: with (c), under-refinement and answers move.
- **READINESS-6**: the allocation shape is stated. Scope results go into plain locals, never `p->f = pcrec_scope_*(`. No `malloc(` text appears in partition.c, comments included.
- **COMPLEXITY-5**:
  - `pcrec_clskit_atoms` is added to the refiner table, as NO (its signatures are needed for the masks);
  - goal 3's count is 3 -> 2 (B2) -> 1 ([REFINE-BY-PRIM]), with clskit excluded by name;
  - the ctx_atoms reason is corrected (16 bounds blocks, not elements).

**Budgets and witnesses**

- **READINESS-2**: every cell was RE-TIMED, on a build of today's tree and on the prototype.
  - Command: `PCREC=twrap.sh bash tests/resource/run_resource_tests.sh` under `scripts/boxlock run`, where the wrapper is `/usr/bin/time` around the real binary.
  - Both runs: 42 PASS, 0 failed.
  - The REFCAP cell was timed separately: today 2.13-2.15 s, prototype 0.02 s.
  - K7_CPU, 33 cells: slowest today 20.45 s; slowest after 0.43 s (`a{65535} --engine=dfa`, not minimization).
  - SIZECAP_CPU, 4 cells: slowest today 13.55 s; slowest after 0.11 s.
  - **Decision**: K7_CPU 45 -> 10 s, landing in B2's commit. That is 23x over the dev box, ~9x on ubuntubudu, and it is the file's own "~10 s" target. SIZECAP_CPU/SIZECAP_SECS are DELETED: their reason was Moore's two minimizations. Every reader is listed. The STOP rule did not fire.
- **READINESS-3**: the witnesses are now `[a-z]{0,30000}` and `(?:a|b){1,30000}`, `--engine=dfa`, medians of 3:
  - base 20.76 / 13.60 s;
  - prototype 0.05 / 0.05 s;
  - S-b plant 8.64 / 5.66 s (one-line plant relinked against this tree).
  - At a 1 s bound that is 20x below, and 8.6x above on the row that binds the section. At 16384, S-b took 1.71-1.80 s.
- **READINESS-11**: the reach probe is now `RX_ENGINE_SEL "forced"`. Measured: `[a-z]{0,30000}` has 0 `rx_forward_next_state` hits on all three binaries, and stamps "forced".

**Gate**

- **READINESS-7**: the gate is now two emit_sweep invocations on committed tips (`--ref <B1> --tree-rev <B2>`, the default eight streams, then `--variant all`). The population over-claim is corrected: input population vs compared subset.
- **READINESS-10**: the gate RUNS S-a/S-c (B1), then S-a + S3599 and S-b solo (B2), and reads DETECTED. REACH_ONLY is kept for S3595 only. The §"Pins" cite is gone. Cite drift fixed: minimize.c :84 and :214-218; the graph_form.md rev 1 :357 quote is now verbatim.
- **READINESS-9, -8**: new gate-table rows for:
  - K25 (closed by B2) and the entry riding it;
  - alloc_check W7;
  - the stale comments (each cited);
  - dfa.c's own `has_end`/S1159 (do not touch);
  - src/opt/CLAUDE.md's 7 bytes (B2 shortens it, detail to NOTES.md);
  - wordctx/S71 (for [REFINE-BY-PRIM]).

**DOC items**

- COMPLEXITY-1: goal 2 is now O(n·ncls + m log m), and fact 2 is reworded.
- COMPLEXITY-3: the share criterion is pinned to B2, plus an absolute bound and a growth form.
- COMPLEXITY-4: kset's non-merging quadratic is noted under [KSET-QUAD].
- COMPLEXITY-6: Unlocks have triggers; [AUTOMATON-KIT] is a cross-reference.
- READINESS-1: the owner's real words replace the paraphrase, and goal 5's source is the plan row body.
- COORD-1: a Readings T1-T6 table, with each reading's status after r128.

**Premise test**: `(*UCP)\bé\b`, compiled `-p rx --features all -e utf8 --engine=dfa --emit-main` on this worktree's build, gives `match 1 3` on " é" and `nomatch` on "xé". SOUNDNESS-1 is a hazard of the B3 TEXT only.

## OPEN QUESTIONS

- **sizecap-fold**: rev 1 DELETES SIZECAP_CPU/SIZECAP_SECS rather than lowering them. The measurement shows the special budget's reason is gone, and deleting it is a simplification. If the manager prefers to keep the loop's separate runaway budget, the alternative is SIZECAP_CPU = K7_CPU = 10 s; it is answer-free and has the same margins. Recommendation: delete.
- **ci-runner**: the CI runner's single-core speed is unmeasured. 10 s tolerates a runner up to ~8x slower than the 7700X before the ~3x convention breaks. The build lane's first CI run of tests/resource shows the margin.
- **sb-row-margin**: on `(?:a|b){1,30000}` the S-b plant is only 5.7x over the bound (`[a-z]` gives 8.6x). The section reds on either row, so reach holds. If the build wants 6x per row, `(?:a|b){1,31000}` (under the 32000 state cap) gives about 6.0x by quadratic scaling. This is unmeasured; it is the build's call.

## SELF-CHECK

- Every number carries its command: the `retime_r1.tsv`/`wit_r1.tsv` headers, the note's §"Budgets, re-timed" and §"Witnesses", and the REVISION 1 block for the premise test. All are CPU (user+sys), never wall, with box load noted (2.1-4.2 on 16 cores).
- Text only plus re-timing runs. `git diff --stat d8fb0df66` touches only `docs/design/min_fast.md`, `docs/design/min_fast/{CLAUDE.md,retime_r1.tsv,wit_r1.tsv}`, this report and the lanes history index.
- No spec or plan line cites (`grep -n "plan.md:[0-9]\|docs/spec/[a-z_]*\.md:[0-9]"` is empty on the note). The plan rows are cited by tag.
- No sabotage ids taken (S-a/S-b/S-c). No build go was used.
- Scratch is only under `$PCREC_TMPDIR/scratch/minfast2/`. It holds the build log, the prototype and S-b plant binaries, the REFCAP builds, `twrap.sh`/`retime.sh`/`wit.sh`, and the raw cell logs.
