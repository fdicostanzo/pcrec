# k182f2 report: review r200 fixes on lane/k182fix

## Summary
All r200 FIX-NOW and DOC dispositions applied; no emitted byte moved. Compiler-side comment + one fail-loud check, one test awk, doc text, and the (B) self-pin re-pointed to the new last src commit.

## Fixes
- SOUNDA-1 (e948c3bb1, src/gen/emit_dfa.c): the proof comment above `pf_emit_ofs_land` gains the PREMISE (candidate test context-free: offsets >= 0 from `cand`) plus the two held side premises (match fixed by accept position; "no accept pending"). `ofs_test_of` now fails loud (`pcrec_ctx_fail`, "internal error") on any plan offset < 0 and on a run term whose `run_lo` < 0. The assert did not fire on any of the 704 corpus patterns below.
- SOUNDB-1 (same commit, and docs/dev/known_issues.md K182 sibling bullet): the fall-back interval is [sp, n-W]; soundness rests on every match word reading its W window bytes inside the subject.
- CHECK-3 (tests/codegen/run_offset_skip.sh `k182_witness`): awk now requires, for every `scan_position = cand;`, the guard line above, a `forward_state = ` reseed line below, and the closing brace at the guard's indent two lines below. Proof: a test-local plant (wrapper script `$PCREC_TMPDIR/scratch/k182f2/plant.sh` that swaps the reseed and the closing brace in the emitted file) turns all 3 §2b K182 rows red; unplanted, 27 checks pass, 0 fail. The old awk would have passed that emission. No sabotage id used.
- DOC, K182 entry: CHECK-1 (handoff guard witnessed only by test-axes' -fno-offset-skip arm), CHECK-2 (hat probes never reached the hat; guard witness is S485), EMITTED-1 (cost is layout noise, -4.6..+1.1% on 4 witnesses; the old "+0.34/0.47%" figure, also in docs/dev/lanes/k182fix_report.md lines ~107-110, is register-allocation noise: that file is the earlier lane's voice and left unedited, this report corrects it).
- Self-pin: tests/codegen/run_recursion_identity.sh FILEPIN -> e948c3bb1 (last src commit); ABASEPIN untouched.

## Validation
- `make strict`: clean.
- tests/codegen/run_offset_skip.sh: 27 passed, 0 failed (planted: 3 K182 FAILs).
- `python3 -I scripts/m6read_check_sab_anchors.py`: all runner plants apply (S4443/S4444 not moved).
- Byte identity: reference compiler built from `git archive cc3fadc97`, vs the worktree build, over every distinct `pattern` line of tests/offsetskip, tests/lookaround and tests/assertions (704 patterns, `-p rx --features all`, same output name): 0 byte diffs, 0 exit-code diffs. This is a cmp over those patterns (which contain the 10 movers), NOT the full emit_sweep.
- Full `scripts/emit_sweep.py --ref-bin ref --bin build/pcrec --jobs 2` was started detached (log `$PCREC_TMPDIR/scratch/k182f2/sweep.log`, out `.../sweep`); it yielded to queue job 300-main-k182tri-mech on the box lock and was still waiting at handoff. OWED (optional; the 704-pattern cmp is the evidence offered).
- Not run: make test, test-codegen, regen pins (no .rxt touched). The manager decides whether a make test is owed; the FILEPIN gate (B) was not run.

## STATE AT HANDOFF
- Branch lane/k182fix; src commit e948c3bb1, then test+doc commit, then the FILEPIN re-pin and this report. Rulings file empty at last read.
- Stray: the sweep process may still be queued; kill by PID with scripts/safekill if unwanted. Scratch under `$PCREC_TMPDIR/scratch/k182f2/`.
