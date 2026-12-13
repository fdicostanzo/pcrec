# fixu1fix report: review r231's FIX-NOW items on [ENG-TDFA] stage 1 U1

Branch lane/fixu1fix, cut from lane/fixu1 848d1c110, then main merged. Review: docs/dev/reviews/2026-12-13-r231-fixu1.md (its "Manager rulings" section). Premise held at 848d1c110: `caps_verdict_of` sat at src/opt/select_engine.c beside `forces_captures` and re-spelled the row's first guard (`!cx->want_caps || cx->ncap == 0`).

## Fixes by id

- **F1 (FIX-NOW), done.** `forces_captures` now writes its verdict at each of its three exits (NONE: no slots promised; DEAD: slots promised, no live group; LIVE: the row excludes the DFA) into `Ctx.caps_verdict`, the row's out-record. `pcrec_select_engine` sets that field to `CAPV_UNWRITTEN` before its row loop and takes it in the loop beside `forces_island`'s `IslandVerdict`, then copies it to `EngineFit.caps_verdict`. `caps_verdict_of` and the re-spelled guard are deleted (grep of src/ for `caps_verdict_of`: 0). U4's third exit (fixcap_design.md §4.2 site 1) writes its own value at the row; the comment above the row says so.
  **The zero value: a distinct UNWRITTEN state, refused loudly.** `CAPV_UNWRITTEN` is 0 (internal.h). Two readers refuse it as an internal error: `pcrec_select_engine` after its loop, ahead of `island_refuse` and the override, and the `--emit-ir` refusal in compile.c, which reads the Job's fit. Why this option and not "documented as never read": the owner's no-silent-defaults rule. With NONE as zero, a skipped write or a zeroed fit would tell a live pattern "no capture slots", which is K188's defect class. A comment saying the zero is never read cannot stop that. A refusal can, and it costs nothing on any path that writes the verdict. Every path does: the row table is static, the row runs on every attempt, and each of its exits writes. Nothing emitted reads the field, so no artifact moves. The sweep job below checks this.
- **F2 (FIX-NOW), done.** The DEAD text's parenthetical is now "(every group is under a zero-count repeat or in a DEFINE group; calls set none)". It holds for the whole class `pcrec_has_live_capture` declares dead: `A_REP` with rmax 0 covers `(a){0}b`, DEFINE is lowered the same way, and a call is capture-transparent. The same words appear in compile.c and in docs/spec/cli.md §2.10¶1. The message is 246 bytes, under the 256-byte budget (measured on `(a){0}b`, `(?(DEFINE)(a))b` and `(?(DEFINE)(?<w>a))(?&w)b`). The RF-2 row's `permanently UNSET` substring still matches.
- **F3 (FIX-NOW, kept in U1), done.** The `--emit-ir` refusal has a fourth arm keyed on the recorded island route (`cx.island_route`): "...compiles to the character-stepped DFA because it has a word boundary over the Unicode word set, which the VM cannot read yet. Restrict the word set with (?aW) and pass --engine=vm for the VM program" (241 bytes). I put it FIRST, ahead of the never-matches arm as well as the captures arms. `--engine=vm` is refused on every island-route pattern (`island_refuse`), so on that route the never-matches arm's "Pass --engine=vm" advice would be false too. The advice works: `(*UCP)(?aW)\bx --emit-ir --engine=vm -e utf8` prints the VM listing (probed). On an admitted island route the row's cause is always `ISLAND_WHY`, because the anchor and product rows admit no engine and are refused earlier, so a fixed cause phrase is true. Spec clause: cli.md §2.10¶1. New row: tests/core/run_core_tests.sh "RF-2 F3: --emit-ir on an island-route pattern names the word set and (?aW)", witness `--emit-ir --features all -e utf8 --pattern '(*UCP)\bx'`. On the 848d1c110 build the same argv prints the NONE text, so the row is red there.
- **F5, done.** The internal.h reader description of `forces_captures` (under `pcrec_ngport_declare`) now says ENGM_VM when a promised group is LIVE (verdict CAPV_LIVE). It no longer says `want_caps && ncap > 0`.
- **F6, done.** cli.md §1.13¶1 drops the mechanism clause ("one recorded verdict decides this") and states the precedence in caller terms. When the pattern also holds a construct only the VM runs, such as `\K`, the refusal names that construct instead of the captures advice.
- **F7, done.** RF-2 row 5 is relabelled "precedence (D67 note 1): a node-derived exclusion's text beats the captures advice".
- **F9, done.** The RF-2 rows' header comment now says which readers the rows cover. It points `island_refuse`'s captures test at tests/reject/run_reject_tests.sh's row "the leftmost Unicode word context named".
- **F4 (NOTED), register row written.** docs/dev/guide/architecture.md, the ride-along register, row 54: an `EngineAnalysis` recorded-value column. Where: the loop's two function-pointer tests, `IslandVerdict`, `Ctx.caps_verdict`, `Ctx.look_decline_why`. TRIGGER: a third row whose recorded value has a reader, or [ENG-TDFA] U4 adding a captures state. Size S, no-mover. Status open.
- **F8 (NOTED), nothing to do,** per the ruling.

## Merge of main

`git merge --no-edit main` ran alone. CONFLICT in two docs only, as the review predicted; src/core/internal.h auto-merged; nothing under src/ conflicted, so the stop rule did not fire.
- docs/dev/known_issues.md: kept main's new K189 block, then this branch's "K188 — FIXED" header; dropped main's "K188 — OPEN" header. Added r231 F1/F3 to K188's Fixed line.
- docs/dev/history/claude_md/docs__dev__lanes.md: kept both sides' entries (fixu1, then neonn3 and u3untri), and added this report's entry.
After resolving: `make -j4` clean, then `make strict` green ("whole tree compiles clean with -Werror -Wshadow"). Merge commit b65777da2.

## Checks run

- `make strict` at the merge: green (above). `make -j4`: no warnings.
- RF-2 rows, run standalone from the rows' own lines of tests/core/run_core_tests.sh against this tree's build/pcrec-harness: 6 of 6 PASS, before and after the merge. The suite file itself runs in the owed make test.
- tests/reject/run_reject_tests.sh (this worktree, pre-merge tip 5f41ba4c2): "checks passed: 722, checks failed: 0", so `island_refuse`'s texts are unchanged.
- `python3 scripts/m6read_check_sab_anchors.py`: "all runner plants apply". No sabotage row anchored the deleted helper.
- Emit-ir-auto census, a lane instrument run under `scripts/boxlock run`; its log is $PCREC_TMPDIR/scratch/fixu1fix/irauto_census.log. It compared the 848d1c110 build with this tree's build over emit_sweep's own 8088 corpus rows (its `enumerate_corpus`) at all four IR_AUTO_ARMS. Movers: 58 in each of `<base>`, `-fno-prefilter` and `-fno-prefilter-collapse`, every one carrying the F2 text; 0 under `-fprefilter`; 0 of class OTHER. F3 has 0 movers there because those arms are byte-only; its row covers it. These counts are the sweep job's expectations.
- Probes (this build): `abc` NONE text; `(a){0}b`, `(?(DEFINE)(a))b` F2 text; `(*UCP)\bx -e utf8` F3 text; `(a)b` and `a(?!)` still list the VM program.

## Owed runs

Both are queued with `scripts/boxqueue add`. Their `--ready` holds any start inside the owner's 20:00-01:00 evening hold.
- `100-main-fixu1fix-test`: `make -C worktrees/fixu1fix test`. Green means boxqueue's verdict reads GREEN.
- `100-main-fixu1fix-sweep`: `python3 scripts/emit_sweep.py --ref 848d1c110 --movers-out build/fixu1fix_sweep.movers`. The raw log goes to worktrees/fixu1fix/build/fixu1fix_sweep.log, not job.log, because its expected closing "emit_sweep: DONE rc=1" is a red line to scripts/verdict. A count check then sets the job's rc. Green requires exactly: movers=58, asymmetric=0 in each of emit-ir-auto, emit-ir-auto[-fno-prefilter] and emit-ir-auto[-fno-prefilter-collapse]; movers=0, asymmetric=0 in emit-ir-auto[-fprefilter], c-default, c-vm, emit-ir-vm, facts, stderr, composition and dumps; and a movers list of exactly 174 mover rows, 58 in each of those three streams. Its job.log ends "FIXU1FIX-SWEEP GREEN: every stream count as named", or prints one "FIXU1FIX-SWEEP RED:" line per miss. The check was controlled against the fixu1 sweep's log (3,568 movers per arm), where it read RED on all four conditions.

## STATE AT HANDOFF

STATE: done (validation OWED: the two queued jobs). Branch lane/fixu1fix: the fixes (5f41ba4c2), register row 54 (a2631dcf3), main merged (b65777da2), and this report. Rulings file fixu1fix_rulings.md: empty at every read, so no R-n applied. Owed keys: 100-main-fixu1fix-test, 100-main-fixu1fix-sweep. No abi bump, no flag bit, no sabotage id used (S4515-S4517 untouched).
