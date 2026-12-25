# Lane k262: report

## Summary

A search gave up where the answer is no match, because two readers dropped the needed-byte test behind a scan that does not prove those bytes. Both now ask the scan's machine. The test they keep stands behind the scan, before the first attempt, once a call.
Last ruling applied: R-3 and the BOX line of 16:01. Figures are RUN on this box, base f5dd18d2d against this branch.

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
