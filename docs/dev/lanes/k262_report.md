# Lane k262: report (stopped: the cost rule, and a design question)

## Summary

The defect is fixed on the branch and the witnesses answer, but the fix breaks the brief's cost rule, so it is not finished.
Last ruling applied: R-2. All figures are RUN on this box, base f5dd18d2d against this branch.

- **Why stopped.** The test put back runs BEFORE the scan and reads the whole text. The anchored scan stopped after a few bytes, and the backward scan read only the tail.
- **The question for main.** Put the test after the scan, before the first attempt. A text the scan refuses then never pays for it. I tried this only by moving the line in emitted C, for the instruction counts; its answers are not checked beyond the return codes shown.

Instructions for one call on 65536 bytes (65535 for dense), `gcc -O2`; "after" is the hand-moved line:

| pattern | text | base | branch | after |
|---|---|---|---|---|
| `^(?=([a-z]+)+@)a(?=(@))` | prose | 127 | 6262 | 129 |
| same | no-match (`zyx `) | 127 | 6309 | 129 |
| same | dense (`a@ `), a match | 466 | 511 | 510 |
| same | packed (18 `a`, then `#`) | 47317011, gives up | 6309 | 6351 |
| `^(?!([a-z]+)+#)a(?=(@))` | packed, no give-up at base | 556 | 6309 | 6351 |
| `([a-z]+)+@{3}$` `-fprefilter-collapse` | prose | 152 | 6263 | 153 |
| same | dense | 152 | 852980 | 153 |
| `([a-z]+)+@$(?=(\n))` | dense | 152 | 896686 | 152 |

Cause: one pass over the text for the needed run; on dense, every `@` is a stop. The fifth row stays a loss either way: the scan accepts, the attempt would have failed quickly, and the test reads the text first. Texts are generated, not real logs.

## Decisions

"Exact" is two facts. (A) The scan's SPAN is the match's (`pcrec_cand_lang_exact`). (B) The scan itself refuses a text without the needed bytes or run (new `scan_proves_needed`, asking the machine through `pcrec_nfa_needs_run`). R-1's "count widened / lookaround erased" says how the scan was made; neither one decides B: an erased atomic group usually keeps it (`^(?>([a-z]+)+)@`).

| reader (base line) | asks | verdict |
|---|---|---|
| emit_dfa.c:10160 one-attempt | not count-collapsed | WRONG, needs B: `^(?=([a-z]+)+@)a(?=(@))`, same with `(?!`, `\A`, `\G`. Fixed |
| emit_dfa.c:10282 dominated (`CLP_SELF`) | the scan's row only | WRONG, needs B: `([a-z]+)+@$(?=(\n))`; `([a-z]+)+@{3}$` collapsed. Fixed |
| emit_dfa.c:10547 req_handoff | not count-collapsed | Right, keep (R-1): on `(?!([a-z]+)+#)a(?=(@))`, 40 `a` and `@`, the jump answers; `-fno-req-handoff` gives up |
| compile.c:924, 1449 | not collapsed | Right: they ask whether the collapse was tried; other erasures are checked at :800 |
| emit_vm.c:4316, 11605; emit_dfa.c:14083, 16461; known.c:336; lmwalk.c:216; dfamemo.c:347 | `erased` | Right, need A |
| emit_vm.c:10792 `--emit-ir`; compile.c:4629 warning | count-collapsed | Text only: both say "exact" for an erased scan. Not changed |
| memfn/src | none found by grep | |

I read `\b` under a limit and callouts as covered by B, which asks the machine and not the construct; neither has its own witness.
`RX_VM_PREFILTER_LANG` is true by its spec text (tuning.md 2.17 p15, match_api.md 6.3.5 p4-5: the count axis only). No abi question from it.
tuning.md 2.41 p9 ("give-up-preserving on every route") looks untrue for erased scans: the jump can also cure a give-up. Not edited.

## Checks run

- `make CC=gcc` and `make strict`: clean.
- emit_sweep, byte encoding, streams c-default, c-vm, facts, 8369 patterns: 0 movers. Run before the comment and row-text edits.
- New `tests/lookaround/k262_needed_proof.rxt` (libpcre2 answers, step budget 10000): 291 of 291 pass. An earlier version (one cell different) gave 27 give-ups with the base compiler.
- Give-up sweep, 4000 patterns: 388 differ from base, 0 wrong, 0 new give-ups, 705 calls cured in 123 patterns, 1245 calls left in 170.
- What remains: the needed byte is in the text, or there is none. `(?=([a-z]+)+@)a` and `^(?=([a-z]+)+@)a` need only `a` ([REQ-LOOKAHEAD-BYTE]).

## State at handoff

- NOT finished: the 110000-pattern sweep (started 14:45, 3 processes under nice, log `/var/tmp/pcrec-pcrec/scratch/k262/gsbig.log`, ends with `DONE rc=`). It tests the code before the row-text edits.
- NOT run: every `make test-*` section, identity gate, asan, ubsan, emit_sweep at utf8 and for the other streams, rows S5464-S5466 and the six re-aimed rows through the matrix (their anchors only pass the pre-commit check).
- NOT written: K262, changelog, spec (tuning.md 2.29 p2, p5, p9), ledger line, pins. Two row descriptions changed, so `--list-axes` pins will move.
- `tests/lib/p2gen.py` gained a `bg` key (the budget line). If the test moves after the scan, the counts, the give-up sweep and the movers must be run again.
