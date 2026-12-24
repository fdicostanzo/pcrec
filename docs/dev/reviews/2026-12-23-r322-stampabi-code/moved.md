# Critic moved

## Findings

### MOVED-1 CONFIRMED (check gap). The [K36] awk check counts the restores only; the return's own read is not held
Severity: maintenance (no answer, no caller-visible effect today). Effort: small. Blast radius: tests/codegen/run_codegen_tests.sh, one sabotage row. Made by the change: in BASE the return block carried its own test, so it needed no order check; now it relies on the hoisted one.
Where: tests/codegen/run_codegen_tests.sh, the `k36=` awk. It matches `resume_stack\[run->call_top\]`. The return reads through a local copy (`const size_t rx_call_frame = run->call_top;` then `run->resume_stack[rx_call_frame]`, src/gen/vm_stmt.c vm_r_return), which that expression does not match. The one witness is `^(a(?1)?b)$`, whose region has 3 restores.
Regions with NO restore exist: `a(?R)?b`, where the return is the only read the test protects.
Repro (the check's awk is copied in moved/k36.awk):
`python3 -B R/kit.py emit plant:S5256 'a(?R)?b' --engine=vm | awk -f R/moved/k36.awk` prints `0 0`, that is, 0 reads and 0 bad, though the text holds `rx_L3: RX_TRAIL_CHECK(); { rx_call_frame = run->call_top; run->call_top = run->resume_stack[rx_call_frame].call_top; ..}` with no test. SUBJECT also prints `0 0`.
Near variant it would miss: the test emitted only where `rgn_nw[i] > 0` ("nothing to restore, nothing to guard"). The witness text is then unchanged, so [K36] and the [DD-14.FB] count (4) both stay green, and `a(?R)?b` returns through `resume_stack[(size_t)-1]` if the invariant ever breaks. This variant was argued from the texts, not built. No subject reaches the state, so no answer suite would show it.
The base form of the defect IS caught: the awk gives `3 3` on BASE and on plant S5256, `3 0` on SUBJECT.
Possible cure: also count `call_frame = run->call_top` as a read, and add `a(?R)?b` as a second witness.

### MOVED-2 CONFIRMED (doc). `--list-axes` still gives the old condition for `RX_DFA_TABLE "none"`
Severity: doc. Effort: trivial. Blast radius: one string (+ its comment). BASE prints the same text; the change widened the spec and left this reader behind.
Where: src/dump/axes_dump.c emit_table_composite_rows, and the block comment above it. The change added to match_api.md 6.3.4 and tuning.md 2.13¶3 a third case for "none" (a `cover` scan with no anchored machine). The dump still says the value means "a proven-empty engine (dfa_engine_is_empty), or the ENG_ATTEMPT label-dispatch engine".
Repro: `R/subject/build/pcrec --list-axes | grep '^table.*none'`.

### MOVED-3 CONFIRMED (comment). Two source comments keep the old reading of ceiling 0
Severity: maintenance. Effort: trivial. BASE the same.
- src/core/compile.c, above cap_or_inf: "`subject_ceiling` 0 is unset". internal.h's twin of this sentence was updated. The code is right (0 compares as infinity, 1 as a limit).
- src/gen/emit_vm.c about line 2771: "Stamping subject_ceiling = 0 ("not applicable")". The argument still holds; the quoted meaning is the old one.

## PROBED-AND-HELD

- Paths to a return or restore. Read: vm_region, vm_restore, vm_r_restore, vm_r_return, vm_trail_check, the splice exit. pcrec_vm_b_return and vm_restore have one caller each (vm_region). The only writers of call_top are RX_CALL, the fail label, the per-attempt reset and the return itself; none sits between the test and the return. The test is emitted directly after the region's exit label.
- Text scan for a read through call_top with no test since the last label, the return's local copy included: 0 in 423 region tests over 119 linked corpus call patterns, each under default, --no-captures and --trace (357 texts); 0 in 962 region tests over 662 generated texts.
- Answers, generated: 1,000 patterns tried (seed 1; `(?1) (?2) (?R) (?&n) (?P>n) (?+1) (?-1)`, forward, nested, mutual, in lookaheads, lookbehinds, atomic groups, repeats; default or --engine=vm), 236 refused by PCRE2, 764 compiled on both trees, 662 with a linked region, 24,448 cells, longest subject 28 bytes (nesting 12; the speed runs below compare SUBJECT with BASE to nesting 80, 320 bytes, equal): SUBJECT = BASE on every cell; SUBJECT = libpcre2 (all captures) on every cell where neither side gave up. 3,584 cells had a give-up on one side (PCRE2's recursion-loop or match limit, or pcrec's frames or steps) and were not compared with PCRE2; BASE gives up on the same cells.
- Answers, corpus: 494 call patterns, 119 linked and moved, default and --no-captures, 5,950 cells, longest subject 30 bytes: SUBJECT = BASE on all. 2,372 cells equal to libpcre2 (458 matches), 446 give-ups not compared, 6 patterns refused by the oracle. One pattern differs, BASE identically: `(?:b(?R)a|a+)` on `baa` is (0,3) in pcrec and (1,3) in libpcre2. By hand (0,3) is the leftmost match (b, recursion takes one a, a). Older than the change; I did not look for a ledger entry.
- Speed: 7 call-heavy patterns, 2,000 subjects per run, n = 40 and 80, -O2, `perf stat -e instructions:u`, taskset -c 7, same file names, driver included in the count: ratio 0.999 to 1.000, worst 1.0000; growth n to 2n the same on both trees.
- Text size (`size`, -O2, the matcher's object): -26 to +17 bytes (8,591 -> 8,608 the worst, +0.2%).
- abi number: no reader left at 117 in src, lib, cli, docs/spec, docs/guide, docs/summary, docs/testing.md, examples, README; the 117 left in tests are history notes and S693's AFTER, which is right. pcrec-bench: its testee pin is at abi 116 by its own pin procedure, and nothing found there reads the ceiling's meaning or the old "none" list.
- `subject_ceiling` readers: ir_listing.md, limits.md 8a, tuning.md 2.10, size_term_capacity_holds and the IR listing row are all consistent with 0 = no ceiling.
- S5256: plant gives awk `3 3` and guard count 3 of 4, as its header predicts. S5257: the k209onearm cell stamps 3 (want 1), the other two still 1. S5258: only the --backtrack-frames=2 cell stamps 0. S5259: table_stamp_check.py exits with the two walk witnesses not compiling and 0 walks (floor 20). S5260: exactly the RX__Q and RX__F witnesses. SUBJECT: 0 disagree over 104 scans; BASE: red.
- S146: `^(?:(?<g>a(?&g)?b|x|xy)){0}(?&g)$` on `axyb` is (0,4) on SUBJECT and PCRE2, no match on the plant. Its header names an older discriminator, `^(?:(?<g>a|ab)){0}(?&g)c$`, which is now spliced and does not reach the plant; atomicity.rxt holds the reaching one too, so the row stays live (older than the change).
- S168: `(a(?1)?b)(c(?2)?d)(?1)(?2)` has 3 `goto *` on SUBJECT, 2 on the plant; a single-region artifact has 2 on both, so of the check's rows only the two-region DEFINE one (`3|..`) can go red. The figure in its header, `(a)(b)(c)(?1)(?2)(?3)` 4 against 2, is old: that pattern is spliced and has 0 (older than the change). S145 and S182, not re-aimed: S145's BEFORE text is still there once.
- tests/ci/cloud_mech_shards.tsv: 2,128 rows, no duplicate, S5256 to S5260 once each (shards 38, 39, 36, 35, 6), none lost against BASE's 2,123, no weight changed, 2,128 row files. Its setup figure 70 -> 35 agrees with cloud_kinds.tsv's mech row.
- Not run: whole suites, --emit-ir comparison, -e utf8 call patterns with answers, ASan builds.

## End
CRITIC COMPLETE
