# u3mech2 report -- two more mech rows red on the lookaround default flip

## Rows
Cloud run 49337226092 (still in progress at the last check; failed shards 22, 38, 39, 50, 51 (handled by u3mech) plus 72 and 84, the two rows below: tests/ci/cloud_mech_shards.tsv maps S484 to shard 72 and S1986 to shard 84). No further red shard.

| row | red state | class | fixed |
|---|---|---|---|
| S484-dfahat-memchr-clamp-reseed-deleted | UNDETECTED, 0 checks failed (reproduced locally, dfahat 0fail/3pass) | (a) STALE | y, now DETECTED (dfahat 1fail/3pass) |
| S1986-lb-tail-possessified | UNDETECTED, 0 checks failed (reproduced, corpus 0fail/54pass) | (a) STALE | y, now DETECTED (corpus 1fail/53pass) |

## Cause per row
S484: the plant is the kit's `first-memchr-bounded` re-seed (memfn/src/pffind.c). Its non-vacuous witnesses are the hybrid cells in tests/startset/reseed.rxt (`\B(?<=bc)d`, edge M1). By default the DFA now hosts that lookbehind with the lookaround DFA's own `memchr-bounded` prefilter (a different emitter, src/gen/emit_dfa.c), and `\B(?<!a)d` has prefilter `none`; only under `-fno-long-lookaround-dfa` does the VM hybrid carry the kit's first-memchr-bounded hat. Evidence: with the plant applied (scratch only, reverted), the five dfahat fixture files pass 2091/0 under the default, but fail 4 cases under the deny (6 with `--memfn=no-window-search` added). The planted site is no longer on the default route of any witness: `\Bd`, `\Bd\B`, `x\Bd`, `\B(?<!a)d` all compile prefilter `none` by default.
S1986: parse-time plant (possessifying the lookbehind tail); the witness file is hosted by the DFA by default, which does not read the possessive mark. Under the deny (VM route) the plant is caught (1 failing case).

## Verdict
Both (a) STALE, no (b) hole. The "DFA plant undetected after more patterns move onto the DFA" worry was checked for S484: the sibling default-route emitter (`memchr-bounded` in emit_dfa.c, the lookaround DFA's prefilter) is a different site that is not the planted one; no plant of the planted text is reachable on the default route by a restrictive-stale-start-state witness, so nothing was hidden by re-aiming.

## Fixes
- tests/startset/run_dfahat_checks.sh: the answers part also runs the five fixture files under `-fno-long-lookaround-dfa` (`dfa-fix-nolad`, floor 1045, same as the sibling runs). A real added check, not a row-only hint, so the make test dfahat section covers it as well.
- tests/mech/sabotages/S1986_lb_tail_possessified.sh: `SAB_HARNESS_RXTFLAGS="-fno-long-lookaround-dfa"` (the knob u3mech added).
- No row added or retired; no src/ edit.

## Defect class
Stale witness routing after a default-route change (same class as u3mech). Sibling note: a mech arm other than `harness` has no RXTFLAGS knob, hence the check-side fix for S484; other dfahat/vmhat-arm rows whose witnesses are lookaround hybrids (grep `SAB_SUITES=.*\(dfahat\|vmhat\)`) may sit behind the same shift, none was red in the cloud.

## Checks run
- Build `make -j8` clean. `bash tests/mech/run_sabotage_matrix.sh S484` before: UNDETECTED; after the fix (committed): DETECTED. S1986 before: UNDETECTED; after: DETECTED.
- Clean (unplanted) `dfa-fix-nolad` passes inside the S484 run (dfahat 3 pass with the plant removed is the arm's own count; the planted run shows 1 fail).
- Pre-commit staged checks: 52 passed, 0 failed.

## Owed runs
none (the manager reruns the rows in the cloud; `make test` startset section also exercises the new `dfa-fix-nolad` check).

## STATE AT HANDOFF
Last ruling applied: none (rulings file empty). Branch lane/u3mech2, all edits committed. OWED: none.
