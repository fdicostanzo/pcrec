# Lane k262: report

## Summary

A search gave up where the answer is no match, because two readers dropped the needed-byte test behind a scan that does not prove those bytes. Both now ask the scan's machine. The test they keep stands behind the scan, before the first attempt, once a call.
Review r377 found a third reader; the section "Repairs of r377" has it. Review r379 found two faults of the repair; the last section, "Repairs of r379", is the CURRENT state. The sections before are the earlier hand-offs, kept as written but for one corrected table cell.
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
| `req_set_rest_members` 13310 | asks the proof for each byte. CORRECTED by review r379 A: a scan can prove some single bytes and not others (`Z(\w+)(?<=(s))`: the `Z`, not the `s`). My "0 of 1,743" was a generator without such a pattern |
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

## Repairs of r379

Both findings are fixed with one table row; no third special condition was needed. No generated legal pattern is refused by the branch only, and r379's patterns cost what they cost on the base. The long sweep and the gate jobs are owed.
Lane k262fix2. Last ruling applied: r379's A and B. lane/k263 is merged in (55d9bf6a8). "Base" is this tree's source without K262. All figures are RUN on this box; texts are generated prose, no real logs.

**The design.** A test in FRONT of the scan is a speed choice; a test BEHIND it is only the proof. The row `behind-scan` (second in the pre-check table, `cand_rows[]` PRESENCE) says which: in front of the VM, the scan does not prove every needed byte and run, and one of `one-attempt`, `dominated`, `untestable` declines the test as no saving. Those three predicates are the base's again, word for word; each asks for the COST alone. Behind the scan the test states only what the scan leaves unproven, and reads from the first start the scan leaves.

- **A follows from it.** The refusal came from proven and unproven bytes stated in one test: the kit let the proven `Z` lead, then dropped it. The two no longer mix.
- **B follows from it.** The base's own verdict decides the place. The start it reads from matters too: read from the search's start, `\b(\d{4})\b` collapsed lost 2.28 times on a text that ends in the run; now 1.00.
- One sibling fault, not in r379: `untestable` read "no leading byte" as "nothing to test", so an unproven run of wide classes was dropped (`([a-z]+)+[0-9]{3}(?=(\d))` gave up). Same row, S5484.

### Readers that assume "all proven or none"

By grep of every use of the links' head and rest, `scan_proves_*` and the presence ask, in `src/gen/emit_dfa.c` and `memfn/src/`.

| reader | verdict |
|---|---|
| `req_site_define`, "verifies nothing" stop | WRONG for a mixed set: the refusal of A. Behind the scan only unproven members reach it now |
| `req_site_define`, leading byte equals the pick | right in front; not asked behind, where the pick can be a proven byte |
| kit `pres_layout_check` (a verified member needs a leader) | right; the caller broke it. Kit not changed |
| `req_untestable_applies` | WRONG, silent: see above |
| `req_landmark_k`, `req_landmark_hit_ppm` | right: they serve the handoff, which a test behind the scan never has |
| `req_parts_in_whole`, `req_run_at` | right: they read which parts the links hold |
| `req_pick_shadow`, `req_rest_own_sig` | trace only; the shadow is told when the test is behind |
| `ofs_test_verifies_run`, `dominated`, `lone-test`, `set-leads` | right: they ask the COST or the FRONT form, where the pick or run is always stated |
| `req_note_rest` | comment text only; a text of its own beside a scan |

### Movers against the base

6,820 distinct corpus patterns, four streams (`k262_evidence/movers.py`). None is refused by the branch only, and none whose test stood on the base has moved place: every such mover keeps its test in front, every new test stands behind.

| stream | moved | of these, new case file | already tested, run now whole | newly tested, behind |
|---|---|---|---|---|
| byte, default | 83 | 81 | 3 | 80 |
| byte, `-fprefilter-collapse` | 105 | 81 | 19 | 86 |
| utf8, default | 24 | 22 | 3 | 21 |
| utf8, `-fprefilter-collapse` | 46 | 22 | 19 | 27 |

The movers that are not in the new case file:

- Default, both encodings: `[ac]{17}[bc]{17}(?<=(?<=ca{16})b{17}).` and the nested `{41}` pattern of size_term.rxt.
- Collapsed, both encodings, test in front as before, now of the whole run: `[ac]{17}..`, `(?>(?>a){8,}?)c`, `(?>a){8,30}?c`, `(?>a){8,}?c`, `(?>aa){8,}?c`, `^(?>aa){8,}?c`, `(x)?(?>ab|aa){9,}?[cd]`, `(\d{4})-(\d{2})-(\d{2})`, `\[(\d\d)/(\w{3})/(\d{4})`, `(ab){300}`, `(a{10,20}){10,50}`, `(b)(a){200,}?b`, `(a|bc)[a-z]{8}.q`, `(a|bd)[a-z]{8}.q`, `(a|bc|de)[a-z]{8}.q`, `(a|bc)\d{3}-\d{4}`, `(a|bc|de)\d{3}-\d{4}`.
- Collapsed, both encodings, new test behind the scan: the `{41}` pattern, `((a)|(b)){3}`, `(a{3})$`, `(a|bc|de)[a-z]{8}`, `q(a|bc|de)[a-z]{8}`, `\b(\d{4})\b`, and the `{2,3}` pattern of clspack_atoms.rxt.

### Price

Instructions of one call, `gcc -O2`, byte, 64 K (4 K has the same ratios except where said). `lack`: no needed run; `first`: the pattern's first byte once; `cuts`: the run without its last position, repeated; `held`: the run at the end.

| pattern | text | base | r379's tip | now |
|---|---|---|---|---|
| `"(\w+)[a-z]{3}(?=([.!]))` | lack | 6,332 | 1,305,790 | 6,330 |
| `Z(\w+)\s[A-Z]{3}(?=(\d))` | lack | 6,317 | 1,171,183 | 6,315 |
| `Z(a\|bc\|de)+[a-z]{8}(?=([0-9]))` | lack | 6,338 | 769,537 | 6,336 |
| `q(a\|bc\|de)[a-z]{8}`, collapsed | lack | 6,319 | 769,528 | 6,319 |
| same | cuts | 6,318 | 1,820,316 | 6,318 |
| `\b(\d{4})\b`, collapsed | lack | 458,902 | 589,873 | 458,900 |
| same | cuts | 3,220,631 | 999,461 | 1,016,018 |
| `(a\|bc\|de)[a-z]{8}`, collapsed | lack | 1,261,460 | 769,526 | 769,679 |

The first four patterns are within 3 instructions of the base on all five texts and both sizes.

**What still loses.** Each cause was read in the emitted C and checked by changing only that line or function: the base's count comes back exactly. All but the `{17}` row need `-fprefilter-collapse`.

| pattern | text | base | now | the emitted line that costs it |
|---|---|---|---|---|
| `(a\|bc\|de)[a-z]{8}` | held (a match) | 1,261,584 | 2,033,247 (1.61) | `if (rx_reqrun(subject, subject_length, attempt_position) >= subject_length) return 0;`, behind the scan: the test's one pass up to the run |
| `((a)\|(b)){3}` | held (a match) | 1,934,826 | 2,552,762 (1.32) | the same line |
| `(a{3})$` | held (a match) | 226 | 270 (1.19) | the same line; 44 instructions at both sizes |
| `(a\|bc\|de)[a-z]{8}.q` | prose, one `q` at the end | 618,762 | 775,735 (1.25) | the same call in FRONT, from `search_from`. The base tests the `q` alone there; the run is not proven and is tested too |
| `(a\|bd)[a-z]{8}.q` | same | 587,776 | 712,318 (1.21) | the same |
| `(a{10,20}){10,50}` | lack | 161,337 | 186,707 (1.16) | the compare inside `rx_reqrun__body`: 32 bytes where the base compares 8 |
| `(ab){300}` | lack | 61,282 | 69,735 (1.14) | the same |
| `(x)?(?>ab\|aa){9,}?[cd]` | cuts | 3,554,173 | 4,002,574 (1.13) | the same |
| `(a\|bc\|de)\d{3}-\d{4}` | cuts | 473,774 | 524,742 (1.11) | the same |
| `(b)(a){200,}?b` | lack | 62,728 | 68,334 (1.09) | the same |
| `[ac]{17}[bc]{17}(?<=(?<=ca{16})b{17}).`, default and collapsed | lack | 62,742 | 66,967 (1.07) | the same |

The `{2,3}` clspack_atoms pattern, r379's other loser, is within 1% on every text. Gains on the cuts, the reason for the test, run from 0.03 to 0.6 times. Whether the losses are acceptable is not decided here.

The `.q` pair keeps its test in front because there the `q` does save work, so the base's verdict is "in front". Splitting such a test, the `q` in front and the unproven run behind, would cure it: a second test site in one artifact, so a new mechanism. I did not build it.

### C, not repaired

The needed run is stated up to 32 positions and there is one, chosen without asking what the scan proves. Text in K262 ("what remains") and in plan row [REQ-LOOKAHEAD-BYTE], with the general form.

### Checks run

- `make strict` clean on the final compiler source, which is 156cf0a6d; later commits change tests, pins and text.
- `k262_needed_proof.rxt`: 1,501 of 1,501, answers from libpcre2; it grew by 98 blocks. r379's tip refuses 57 patterns of its 90-pattern grid for A.
- `run_prechecks.sh`: 445 of 445. New: a place check (5.6p) that reads the emitted C for in front or behind, and where the test reads from.
- `k262_giveup_sweep.py`, 1,100 patterns, seed 9: WRONG 0, new give-ups 0, REFUSED-new 0; 33 patterns cured. The new gate is alive: on r379's tip it counts 2 in 300.
- Planted, each red: S5464, S5465, S5466, S5469, S5474, S5482, S5483, S5484, S5485. S5469, S5474, S5482 and S5483 are caught through the refusal of a legal pattern, not through a give-up. S5485 is new for the test's start: a run that begins in a lookbehind must still be found.
- Checked for their anchors only, runs owed: S4938, S4940, S5360, S1102 and the six rows that are back at their older text (S269, S274, S276, S5224, S5276, S775).
- `--engine=dfa` and `--engine=vm` on the case file: 0 mismatches, 0 undocumented refusals; the driver ends red on its whole-corpus floors.
- `run_lookaround_diff.sh`'s pin by its own extractor: 138 to 236, the 98 new blocks. The script itself has not run.
- Pins re-made by the tool: 0 lost, 0 problems. The corpus is 174 blocks larger: the 98 here and 76 of lane k263's file. The cloud shard table is re-made and every kind holds its population.

### Owed

All queued on this tree, owner main, none has run when this was written. The gate jobs read this worktree: changing it changes what they test. Logs of the sweeps: /var/tmp/pcrec-pcrec/scratch/k262fix2/sweep1.log to sweep4.log, long.log, work.log, each ending `k262_giveup_sweep: DONE rc=0`; WRONG, NEW, ABSENT-new and REFUSED-new must be 0.

- Tonight, one process, each ending by 01:00 or starting from 02:50: `302` to `305-main-k262z-sweep1..4` (the 110,000, seed 1), `306-main-k262z-long` (5,000 with long runs), `307-main-k262z-work` (4,000 on a work budget of 300).
- Not before 2026-12-26 02:50: `201-main-k262z-codegen` (test-codegen, test-prechecks); `202-main-k262z-rows` (19 rows: the nine planted by hand and the ten checked for their anchors); `203-main-k262z-sections` (with test-memfn-deleg, test-memfn-reach, test-cand-oracle, test-lookaround); `204-main-k262z-san`; `205-main-k262z-recid` (identity gate).
- Main's, in the cloud: `make test`, and the axes run for the floors of the deny arms, which I did not measure again.
