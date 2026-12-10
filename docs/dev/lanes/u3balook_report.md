# u3balook report

## Summary
Job 310-main-u3ba-lookdiff failed only §4's lever site-floor pin: primed-forward
measured 40, pinned 41. Cause: pattern `(?<=a)(?<=ab)c` (tests/lookaround/lookbehind.rxt:257).
Intended effect, not 3d-A's: re-pinned 41 -> 40.

## Diagnosis
Ran the gate's own classification (artifact contains `forward_primed_seed_state[`) over the
156 §4 patterns with `--harness=product` on three binaries: pin commit 88e813a64 (41 hits),
main 1b1c5594f (40), lane/u3ba 6700fc13f (40). The hit sets of main and lane are identical;
the only pattern in the 88e813a64 set and not in the others is `(?<=a)(?<=ab)c`. The byte
before `c` cannot be both `a` and `b`, so it never matches; K178's fix (d5bf65ea0, abi
113 -> 114) moves such artifacts to the empty engine (RX_DFA_SCAN "empty", RX_REQ_WHY
"dominated"), which carries no priming tables. The pin predates K178 and no lookdiff run
covered it since. Answers unchanged (0 disagreements with libpcre2).

## Fix
SITES_WANT primed-forward=41 -> 40 in tests/lookaround/run_lookaround_diff.sh, with a comment
naming the pattern and cause.

## STATE AT HANDOFF
Committed on lane/u3ba. Owed: queue key 310-main-u3balook-lookdiff (the gate re-run, same
job as 310-main-u3ba-lookdiff). Scratch: /var/tmp/pcrec-pcrec/scratch/u3balook/.
