# u4verdict: unit 4's timing instrument and its losing pattern

Branch `lane/u4verdict` (from `lane/u4tri3` 345f7b1b7). Measurement only: no edit under `src/`, `cli/`, `lib/`,
`memfn/`; no cycles:u reading taken; no narrowing, cap or fallback designed or proposed.

## Summary

- V1 INVALID was an instrument fault: a distance-only check reads no byte, and `timing.py` demanded one. Fixed.
- The invalid population key `d4059661f3` is now measured: NEUTRAL in all 8 cells (B/A 0.977 to 1.000).
- Still unmeasured: `lookflip/reach-dense` (cycles:u, scalar and simd), which needs a window the owner clears.
- The one losing pattern, `0f5cf166da` `(?<=é)x`: arm A's engine searches for `é`'s first byte and finds none;
  arm B visits every `x`. It is the only one of 555 whose engine searches for a byte other than the landmark.
- The merged verdict today still prints V1 INVALID (the two reach-dense rows). Its regimes already hold the
  population LOSE cells, so it will read V2 OWNER once those rows are measured, unless that run fails.

## Instrument fix

`docs/dev/lanes/unit4_evidence/timing.py`. This is an instrument correction made after the data was seen. No
threshold, floor, regime or verdict line of the frozen rule moved.

- Old V1: every changed line of B must read a context byte (`[cursor - k]`). `(?<=(?s).{3})x` renders
  `rx_mf1_c >= 3 && 1 && 1 && 1`, which is the arm's named axis and reads nothing.
- New V1 (`v1_line`): B's line must be exactly A's line with a context check added, in one of the two forms the
  kit emits (a filter loop around the same `memchr`; an added conjunct on a run search's accept test), and the
  check must be a distance test followed by constants `1` and compares of earlier bytes. It is also stricter than
  the old test, which passed any changed line that read a context byte.
- Planted controls: `python3 -I timing.py --v1-selftest` gives 10 controls, 0 failed (3 accepted renderings;
  rejected: landmark byte moved with and without a byte read, forward read, side effect in the check, run literal
  moved, unrelated line reading a context byte, added line).
- On the real artifacts: all 141 differing A/B pairs (population and representatives) are accepted, and a plant
  in each (landmark byte or returned position moved) is rejected, 141 of 141.
- New flags: `--pop-keys`, `--rep-cells` (run only the named ones) and `--base DIR` (merge with an earlier run's
  rows and compute the verdict). Without `--base` a partial run prints no verdict.

Re-run of the invalid key (instructions:u): rows in `unit4_evidence/d4059661f3_pop.tsv`; both arms' `rx.c`
hashes equal the 01:00 run's; answers identical.

To measure the missing representative and get the whole verdict (about 10 s with builds; the measurement alone is
about 6 s, estimated from instructions:u wall time; the whole 01:00 run took 84 s):

    scripts/boxlock run -- python3 -I docs/dev/lanes/unit4_evidence/timing.py TREE OUT \
      --pop-keys d4059661f3 --rep-cells lookflip/reach-dense \
      --base /var/tmp/pcrec-pcrec/scratch/unit4fix/timing

`TREE` is a built tree at this branch (this worktree is built). `--base` is another lane's scratch: keep it until
then.

## Losing pattern

`(?<=é)x`, `-e utf8`. Both arms have the same engine. Its start state searches for byte 0xC3, the first byte of
`é`. The pre-check searches for `x` (the landmark).

- Arm A: the pre-check stops at the first `x` and hands over. The engine searches for 0xC3, finds none, returns.
- Arm B: the pre-check loop rejects every `x` not preceded by `é`, one `memchr` call plus a test each.

`unit4_evidence/losing_pattern.py TREE OUT` (rows in `losing_pattern.tsv`; its arm files are byte-identical to the
timed ones). `hits` = `x` positions the pre-check stopped at; `skipped` = bytes the engine's 0xC3 search passed
over; `net` subtracts the one-byte-subject run (process start-up).

| subject (200 KB unless noted) | A hits / skipped / steps | B hits / skipped / steps | B/A raw | B/A net |
|---|---|---|---|---|
| rare (census) | 1 / 199747 / 0 | 755 / 0 / 0 | 1.30 | 3.3 |
| dense (census) | 1 / 200000 / 0 | 99848 / 0 / 0 | 25.7 | 186 |
| lit (census) | 1 / 199998 / 0 | 100097 / 0 / 0 | 25.7 | 186 |
| random (census) | 1 / 198085 / 1580 | 749 / 0 / 0 | 0.89 | 0.72 |
| é common, x rare, no match (≈150 KB) | 1 / 25469 / 124228 | 418 / 0 / 0 | 0.057 | 0.015 |
| é common, x rare, every x after é (≈150 KB) | 385 / 0 / 770 | 385 / 0 / 770 | 1.00 | 1.00 |
| é common, x common, never adjacent (250 KB) | 1 / 100004 / 149994 | 50002 / 0 / 0 | 0.47 | 0.45 |

About 35 instructions per rejected hit on dense (3,479,683 extra over 99,847). The reverse case goes the other way
because there arm A's engine stops at every `é` and steps through it, while B's `memchr` for the rare `x` skips
those bytes and, finding no hit that passes, never enters the engine.

Why this pattern's engine searches another byte: the compiler gives the engine's loop the landmark only where the
landmark is rarer, by its byte-frequency table, than the engine's own start byte (the `handoff` prefilter row's
description, `src/gen/emit_dfa.c`; read from the row text, the selection was not traced). 0xC3 rates rarer than
`x`, so the engine kept its own search. The pre-check's context filter is added without that comparison. Observed
with compiles outside the census: `(?<=é)x` and `(?<=é)z` search 0xC3 in both encodings; `(?<=ab)x` searches `a`
under `-e utf8` (no frequency table there) and re-finds the landmark under the byte default.

The open owner question "does a limit N apply to this filter" bears on this case.

## Sibling count

    python3 -I docs/dev/lanes/unit4_evidence/engine_skip_count.py \
      /var/tmp/pcrec-pcrec/scratch/unit4fix/timing /var/tmp/pcrec-pcrec/scratch/u4verdict/poprerun

| of 555 population keys | count |
|---|---|
| both arms the same bytes (cannot differ) | 436 |
| engine re-finds the landmark itself (its loop carries the same filter in B) | 117 |
| engine searches `x` then tests `xa`, a narrower form of the landmark byte (`1591081eb5`; its handoff is a longer run again) | 1 |
| engine searches a different byte: 0xC3, landmark `x` (`0f5cf166da`) | 1 |

So one key has the shape, and it is the one that lost. In the other 117, arm A's engine visits the same landmark
positions anyway, so B's filter replaces work rather than adding a pass. "Rarer" depends on the subject; the count
is of the static shape (a different byte). The count does not cover the same patterns under another encoding: the
`(?<=ab)x` compile above shows the shape can appear under `-e utf8` with ASCII text. That was not timed.

## Owner write-up

The new filter checks the bytes before each place the required byte is found, before starting the engine.
Cost below is instructions executed; over 1.00 is worse than today.

Result on 555 test patterns, five kinds of input:
- 436 compile to the same code as today.
- On the 119 that changed, the typical (median) ratio is 0.94 on sparse input, 0.67 on dense, 0.74 on
  input made of the pattern's letters, 0.83 on random bytes and 0.83 on 512-byte pieces. Best about 0.37.
- One pattern lost: "an x preceded by é".
    sparse input            1.30
    dense / letters         25.1 and 25.2  (about 186 once program start-up is removed)
    512-byte pieces         16.7 (dense and letters)
    random bytes            0.89
- One pattern whose check is only "at least 3 bytes before here" came out 1.00: no cost, no gain.
- Hand-picked patterns on the clock: 80 cells faster, 45 unchanged, none slower (default build).
  With the vector option on, one cell was 1.05; that build does not decide.
- Still missing: one benchmark pattern's clock reading. It needs a quiet window from you, about 10 seconds.

Why that one lost. The engine already has its own quick search, for é. On input with no é it looks once
and stops. The filter runs first and searches for x instead: with 100,000 x's in the input it stops at
every one, looks behind, finds no é and goes on.

The other side, same pattern, when é is common:
    x rare, never after é          0.06  (17 times faster)
    x and é both common, apart     0.47  (twice as fast)
    every x follows é              1.00
So neither way of searching is better on all input. Which byte is rarer in the text decides it, and the
compiler cannot see the text.

Only this pattern of the 555 has the engine searching for a different byte from the one the filter uses.
The count is for the patterns as compiled; in UTF-8 mode at least one plain-letter pattern has the
same arrangement, and it was not timed.

Under the agreed rule a loss comes to you for discussion before anything lands. The open question of
whether a limit applies to this filter bears on this case.

## Checks

- `timing.py --v1-selftest`: 10 controls, 0 failed. Replay on real artifacts: 141/141 accepted, 141/141 plants
  rejected.
- Partial-mode selection checked with `rep_cell` stubbed (no reading): only the named key and cell run. The
  representative path itself was not executed, since it reads cycles:u. `--dry-run` was not run for the same reason.
- `losing_pattern.py`: counted binaries give the same output as the uncounted ones, and A equals B in answers.
- `(?<=(?s).{3})x`, what `&& 1 && 1 && 1` costs: nothing. `gcc -O2` object code of B's `rx.c` with and without
  the three terms disassembles identically. They are source noise, one per byte position that admits any value.
  The compiled loop keeps the distance test (`cmp $0x2`); that test can reject only hits in the first 3 bytes of
  the subject, so the loop shape does the work of a start offset. Population B/A is 1.000 there.
  `reach-dense` is `(?<=(?s).{64})x` and renders `>= 8` with eight `1`s: the check covers 8 bytes, not 64, which
  is weaker but changes no answer (the engine still decides). Report only.
- `summary_lint.py --drift`: 2 summaries drift (`search_kit.md` on [FLIP-LOSSES] among them). This lane changed
  only files under `docs/dev/lanes/`; not caused here, not edited.

## STATE AT HANDOFF

- Rulings file `u4verdict_rulings.md`: empty at the last read; none applied.
- Committed on `lane/u4verdict`. OWED runs: none for this lane. The reach-dense cycles:u run above is the
  manager's, in an owner-cleared window.
- Scratch: `/var/tmp/pcrec-pcrec/scratch/u4verdict/` (disposable).
