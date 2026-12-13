# [U3-REBENCH] — what each cell of the post-flip lookaround re-bench is about

Filed 2026-12-13 at the owner's ask ("Create an item for tracking the rebench so you will know what they are
about when it happens"). Request: pcrec-bench inbox I-188 (acked as bench plan [B159]). Baseline: bench O-127,
ledger pcrec-bench `docs/dev/ledgers/2026-12-13-b156-8ebbb8813.md` (pin 8ebbb8813, moved arm
`pcrec-auto-lookprod`, twin default `pcrec`). Triage: docs/dev/lanes/u3untri_report.md. Ruling: D206 add. 5.

## The population

Every bench pattern whose emitted C differs between the two arms: 24 at 8ebbb8813 (pcrec's both-arms compile;
the bench re-derives it at the window's pin and reports disagreements). After U3 step 4 the moved arm is the
DEFAULT and the twin is the public deny.

## How to read each cell (O-127 ratio, moved / twin)

| cell | O-127 | what it is | expected |
|---|---|---|---|
| lookflip grow-nlb-x300 short | x2.53 | named, outcome (i): residue on two subjects (grow-x299-c 17 -> 895 ns) | stays; named |
| syntax lka-pos throughput | x1.18 | named, outcome (i) | stays; named |
| syntax lka-nonatomic match | x1.51 | named: fixed +2.6 ns per 3.6 ns call | stays; named |
| lookflip grow-lb-alnum36 short | x1.13 | predicted (x1.14), outcome (ii-p) | stays; named |
| syntax lka-verb throughput | x1.16 | accepted 12-13: same code as lka-pos | stays; named |
| syntax lkb-pos throughput / match | x1.15 / x1.28 | accepted 12-13: 3d-B's primed entry, +22 instructions per call | stays; named |
| lookflip end-alt-z-lb `-fno-rev-end` large | x1.08 | UNRESOLVED: 3d-A's entry walk or drift (arm ran 3 h after its twin) | the INTERLEAVED three-arm cell decides: pcrec-auto @8ebbb8813, lookprod-norevend @8ebbb8813 and @6a59f8296 |
| utf8 asr-lb-fixed `(?<=é)x` throughput | x4.12 (x18 on t-64k-lat) | K189: scans UTF-8 lead byte 0xC3 | STAYS slow until [UTF8-RATE]; a change here means something else moved |
| utf8 asr-lb-class, syntax lka-verb, lkb-pos, asr-lb-fixed | first full reading | the four movers outside the 12-09 acceptance | read every regime |

Anything else SLOWER (above the x1.044 floor, D206 add. 4) is the flip's own regression: triage lane, then the owner.
