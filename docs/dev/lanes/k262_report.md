# Lane k262: report

## Summary

A search gave up where the answer is no match, because two readers dropped the needed-byte test behind a scan that does not prove those bytes. Both now ask the scan's machine. The test they keep stands behind the scan, before the first attempt, once a call.
Review r377 found a third reader; the section "Repairs of r377" has it and is the CURRENT state. The sections before it are lane k262's hand-off at 2da932fe6, kept as written.
Last ruling applied: R-3, R-4 (r377) and the BOX line of 16:01. Figures are RUN on this box, base f5dd18d2d against this branch.

- **Give-up sweep, 110,000 generated patterns** (`k262_giveup_sweep.py`, every start, libpcre2 with a raised limit): 0 wrong answers, 0 new give-ups, 3,688 patterns cured, 3,756 still give up. No remaining give-up is on a text that lacks the needed byte or run the artifact stamps.
- **Movers**: none on main's corpus, both encodings. Ten patterns moved, all in the new witness file.
- **What remains**: the text holds the needed bytes, or there are none. `(?=([a-z]+)+@)a`, with or without `^`, needs only `a` ([REQ-LOOKAHEAD-BYTE]).

Instructions for one call on 64 KB, `gcc -O2`, generated texts, no real logs:

| pattern | text | main | branch |
|---|---|---|---|
| `^(?=([a-z]+)+@)a(?=(@))` | prose, no-match | 127 | 129 |
| same | dense, a match | 466 | 510 |
| same | packed (18 `a`, then `#`) | 47,317,011, gives up | 6,351 |
| `^(?!([a-z]+)+#)a(?=(@))` | packed | 556 | 6,351 |
| `([a-z]+)+@{3}$` `-fprefilter-collapse` | prose, dense | 152 | 153 |

The packed row at 556 is the loss R-3 accepts: the scan accepts, the attempt would fail at once, and the test reads the text first. Small texts pay the test on each match: 466 to 510 is that. Find-all on `\G(?!([a-z]+)+#)a@(?=(a))`: 1,000 to 64,000 matches, four times the matches cost four times the instructions, about 46 more a match than main.

## Decisions

"Exact" is two facts: (A) the scan's SPAN is the match's (`pcrec_cand_lang_exact`); (B) the scan refuses by itself a text without the needed bytes or run (new `scan_proves_needed`, by `pcrec_nfa_needs_run`). R-1's "count widened / lookaround erased" says how the scan was made and decides neither: an erased atomic group usually keeps B (`^(?>([a-z]+)+)@`).

| reader (base line) | asks | verdict |
|---|---|---|
| emit_dfa.c:10160 one-attempt | not count-collapsed | WRONG, needs B: `^(?=([a-z]+)+@)a(?=(@))`, also `(?!`, `\A`, `\G`. Fixed |
| emit_dfa.c:10282 dominated | the scan's row only | WRONG, needs B: `([a-z]+)+@$(?=(\n))`; `([a-z]+)+@{3}$` collapsed. Fixed |
| emit_dfa.c:10547 req_handoff | not count-collapsed | Right, kept (R-1): on `(?!([a-z]+)+#)a(?=(@))`, 40 `a` and `@`, the jump answers and `-fno-req-handoff` gives up |
| compile.c:924, 1449 | not collapsed | Right: they ask whether the collapse was tried |
| emit_vm.c:4316, 11605; emit_dfa.c:14083, 16461; compile.c:800; known.c:336; lmwalk.c:216; dfamemo.c:347 | `erased` | Right, need A |
| emit_vm.c:10792 `--emit-ir`; compile.c:4629 warning | count-collapsed | Text only: both say "exact" for an erased scan. Not changed |
| memfn/src | none found by grep | |

- `\b` under a limit and callouts: read as covered by B, which asks the machine; no witness of their own.
- `RX_VM_PREFILTER_LANG` is true by its spec text (the count axis only). No `abi` step (D207).
- One clause about how the scan was made is left, in `pcrec_req_test_after_scan`: a count-collapsed one-start scan keeps its test in front, because R-3 leaves every other text as main has it. Cost only. Dropping it would simplify.

## Checks run

- `make strict` clean on the tip's source.
- `k262_needed_proof.rxt`: 341 of 341; main's compiler fails 28. Shortening the test's window by one byte in emitted C turned a match into no match on that shape.
- `run_prechecks.sh` 431 of 431 on the tip's source, by hand. `--engine=dfa` axis on the new file: 0 undocumented refusals.
- The give-up sweep ran on the build before 4debcc6e8; the two builds emit the same text on its first 30,000 patterns. The mover sweeps ran on 4debcc6e8's build.
- Pins job green after a first red: my placement check read a slot the traced compiler forbids. Fixed in 4debcc6e8.

## State at handoff

OWED, queued on this tree (owner main), none has run yet:
- before 20:00 if it surely ends by then, on two cores, else after 02:50: `k262w-codegen` (test-codegen, test-prechecks); `k262w-rows` (S5464, S5465, S5466, S5469 and the six re-aimed S269, S274, S276, S5224, S5276, S775).
- not before 2026-12-26 02:50: `k262w-san` (asan and ubsan on the new file and the prechecks), `k262w-sections` (registry, rxtsource, prefilter, startset, lookaround, assertions, core, lints), `k262w-recid` (the identity gate).

The four new rows are so far checked for their anchors only. `make test` waits for main. Stopping or changing this tree changes what the jobs read.

## Repairs of r377

A search gives up no longer where a needed run is missing and the scan in front does not see that: the run is now tested whole there. The 110,000 sweep and the gate jobs are owed.
Lane k262fix. Base of the comparisons: lane/landstack10, which is merged in. Compiler code last changed at 2c06f4e38; c6a7407d8 changes one comment in it, the rest is pins, tests and text.

| finding | what was done |
|---|---|
| F1 and its sibling | FIXED. `req_pres_spans` stated the needed run OPTIONAL wherever a DFA scan runs, so the kit tested 8 bytes of it, which can be the 8 the scan proves. Each needed byte and the run now has its own need: REQUIRED unless the scan proves it (`scan_proves_byte`, `scan_proves_run`), in front of the scan and behind it. A REQUIRED run is tested whole |
| F2 | FIXED. S5466 has the review's witness; planted by hand, 1 case fails |
| F3 | FIXED. The one-attempt row asks "not count-collapsed" again, beside the proof. Movers: see below |
| F4 | Cost named in K262, `tuning.md` 2.29 and K249. Whether it lands is the owner's (give-up-price) |
| F5 | The word is in the spec |
| F6 | WITHDRAWN by main after my run (R-4): `([a-z]+@{3})$` collapsed on 200,000 `a` and `@` gave up again. The sentence stands at `req_route_one_attempt`; four answer cases on a work budget, `run_prechecks.sh` 5.6w (landstack10's compiler fails three; the fourth, `([a-z]+@{3})`, is right there too) |

The review's witnesses, main at f5dd18d2d / 2da932fe6 / now: `([a-z]+)+qxjzqxj@eeeee$(?=(\n))` gives up / gives up / no match; `(?=([a-z]+)+%)[a-z]*zqxjzqxjeeeeeeee(?=(ee))`, with and without `^`, the same. A program that never backtracks had it too, on the default work budget: `([a-z]+Zxjzqxj@eeeee)(?=(\n))` on 200,000 `a` and the literal, -4 / -4 / no match. R-4's question: F1's fix cures it with and without `$`, also with `-fno-rev-end`; nothing of it is left under "what remains".

My first form stated every needed byte REQUIRED where the scan leaves anything unproven. It cost one read of the text for each far byte: 12,936 instructions became 36,289 on `(?!(a+)+#)A[0-9]{1,3}B...F(?=(;))`, 61 KB. With a need for each entry it is 12,936 again. On the five other pattern and text pairs measured with it the difference is 0 to 14 instructions a call.

### Further readers that assume a scan proves the bytes

Every use of `pcrec_artifact_has_dfa_scan`, `prefilter_collapsed` and the proving scan in `src/`, by grep; line numbers of this tip.

| reader | verdict |
|---|---|
| emit_dfa.c `req_pres_spans` 1674, 1692 | WAS WRONG, fixed (F1) |
| `req_route_one_attempt` 10241 | WAS WRONG, fixed by the first lane; F3 here |
| `req_dominated_applies` 10387, with `req_proving_scan` 10342 | WAS WRONG, fixed by the first lane; asks the proof |
| `req_set_rest_members` 13310 | asks the proof for each byte. No scan was found that leaves a single byte unproven: 0 of 1,743 generated hybrids tests a rest byte |
| `req_handoff_applies` 10649-10655 | right: it moves the start to the found run, it claims no absence |
| `req_handoff_vm_run` 10711, `req_reentered` 11048, `pcrec_emit_req_attempt_reentry` 9463 | right: only for a route with no scan |
| `site_kind_of` 1577 | right: which consumer the text is for. The need no longer follows from it |
| `req_run_at` 18791 | right: which position is scanned |
| trace records 1945-1958; stamps 3934, 4013, emit_vm.c 12674 | text only |
| `dfa_cand_scan` 10088, `req_scan_reentered` 11032, `pcrec_dfa_landing_guard` 11830, 13444, 14488, 16566, 16585, 17371, 18546, 18854, emit_vm.c 11606, 15470, compile.c 4114 | right: they ask whether a scan body exists, or read its span |
| compile.c 927, 1456, 4274, 4669; emit_vm.c 10792, 15362; emit_dfa.c 14614 | right: whether the collapse was tried, or text only |

### Give-up sweep, final source

| run | wrong | new give-ups | give-ups on a text without the needed bytes, before / now |
|---|---|---|---|
| long runs of 9 to 20 bytes (`--long`), 5,000 patterns, seed 7 | 0 | 0 | 753 calls / 0 |
| all 110,000, seed 1, in 4 parts | OWED, queued | | |
| 4,000 patterns with a work budget of 300, seed 3 | OWED, queued | | |

A give-up is any negative code, so -4 was counted before too, but no short text can spend the default work budget; `--work N` sets a small one. In the long run 266 patterns are cured and 104 still give up; their texts hold every needed byte.

### Movers

Base lane/landstack10, 8,634 corpus patterns, stream c-default; the counts are the same in byte and utf8. Every mover GAINS a test of its run or has it widened to the whole run; none loses a test. All are the fix's reason, a scan that does not prove the run.

- Default flags, 21 blocks: 16 in the new case file and 5 of main's corpus, two patterns. `[ac]{17}[bc]{17}(?<=(?<=ca{16})b{17}).` (4 blocks, tests/litscan): the scan has no lookbehind; 32 bytes compared where 8 were; -5% to +6% instructions on four texts of 61 KB. The nested `{41}` pattern of tests/size/size_term.rxt: its count-collapsed scan accepts any row of `a` and `b`; it was `untestable`, now `emitted`; 2.7 KB more text, no more than one instruction a call at 64 KB or less.
- `-fprefilter-collapse`, 50 blocks: the same 16, and 34 of main's corpus, 24 distinct patterns, all count-collapsed. F3's lost tests are back: none of `(^a){1,3}` and the other three is a mover. `(a{3})$` gains one (F6, rejected). The others: the six counted atomic groups of lazy_open_tail.rxt; `((a)|(b)){3}`, `(ab){300}`, `(a{10,20}){10,50}`, `(b)(a){200,}?b`, the clspack_atoms.rxt pattern; `(a|bc|de)[a-z]{8}` with and without `.q` or a leading `q`, `(a|bd)[a-z]{8}.q`, `(a|bc)[a-z]{8}.q`, `(a|bc)\d{3}-\d{4}`, `(a|bc|de)\d{3}-\d{4}`; `(\d{4})-(\d{2})-(\d{2})`, `\[(\d\d)/(\w{3})/(\d{4})`, `\b(\d{4})\b`; the two default-flag patterns.
- The cost there is real for a run made only of classes, which had no test before: `\b(\d{4})\b` with the flag, 61 KB of prose without a digit, 428,523 to 550,822 instructions. Without the flag a scan is collapsed only where the exact one is too large.

Floors of the deny arms (`emit_sweep.py`, DIFFER_PINS), since a default text that already tests the whole run no longer differs from the denied one: all hold. `no-fd-pres-pick` 170 in byte and 202 in utf8 (floors 87, 139), `no-fd-pres-g1` 911 and 809 (859, 762), `-fprefilter-collapse` 293 and 292 (213, 213). I passed `-e utf8` twice in the utf8 runs, so the tool found no floor for them and ended red; the counts are compared by hand.

### Checks run

- `make strict` clean on the merged tree at 0e1bd89a8. The later source change built with no warning; strict on it is clean too.
- `k262_needed_proof.rxt` 490 of 490; `run_prechecks.sh` 437 of 437, both on the final code.
- Planted by hand on the new cases: S5474 9 fail, S1102 9 fail (final source); S5464 14 fail, S5466 1 fails (before the need was split by entry).
- `--engine=dfa` and `--engine=vm` on the new file: 0 mismatches, 0 undocumented refusals. The driver ends red because its population floors are for the whole corpus.
- Pins re-made by the tool: 0 lost, 0 problems. By hand: `run_lookaround_diff.sh` 119 to 138, from its own extractor; the diff against landstack10 is exactly the 19 blocks of the new file. `run_expansion_diff.sh`'s `exp_pop` counts tests/assertions, which this branch does not touch: unchanged. Neither script has run on this tip.
- `summary_lint.py --drift`: `docs/summary/testing.md` because of the ledger line here; two others are not from this lane. Not edited.

### Owed

Queued on this tree, none has run, not before 2026-12-26 02:50: `201-main-k262x-codegen` (test-codegen, test-prechecks), `202-main-k262x-rows` (S5464 S5465 S5466 S5469 S5474 S1102 and the six re-aimed), `203-main-k262x-sections` (with test-memfn-deleg), `204-main-k262x-san`, `205-main-k262x-recid` (identity gate). They read this worktree: changing it changes what they test. They replace the five `k262w` jobs, which I cancelled.
Queued at priority 95, own windows: `301-main-k262y-lookdiff` (the script with the new pin; not from 20:00 to 02:50), `302` to `305-main-k262y-sweep1..4` (the 110,000) and `306-main-k262y-work`. Logs: /var/tmp/pcrec-pcrec/scratch/k262fix/sp1.log to sp4.log and spw.log, each ending `k262_giveup_sweep: DONE rc=0`; WRONG, NEW and ABSENT-new must be 0. I stopped my earlier by-hand run of it, unread. `make test` in the cloud is main's.
