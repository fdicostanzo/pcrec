# CHECK findings, round keep-code

## Findings

### CHECK-1 CONFIRMED (maintenance, check design). S4863's text and its reach probe name a pattern the plant does not move
- `tests/mech/sabotages/S4863_lone_test_hands_start_over.sh`, SAB_DESC: "`foo\d*,` and `(?<=ab|b)a` stamp REQ_HANDOFF 0". SAB_REACH compiles `foo\d*,` and greps `RX_REQ_HANDOFF "none"`.
- Observed (kit/plantrun_S4863.log, whole arm on the plant): ONE red line, `(?<=ab|b)a (byte): REQ_HANDOFF 0, expected none`. The lone_byte.py row `foo\d*,` (expects emitted / none) stays green, so on the plant `foo\d*,` still stamps "none". Expected by the text: both red.
- BASE also stamps "none" there (dominated), so the probe is true with or without KEEP, and with or without the plant: it does not show that the site is reached. If `(?<=ab|b)a` stops being a lone test, the probe still prints REACH.
- The design's plant table makes the same false claim ("`foo\d*,` stamps it too").
- Fix: probe `(?<=ab|b)a` for REQ_WHY "emitted" and REQ_HANDOFF "none"; drop `foo\d*,` from SAB_DESC. Effort: minutes. Blast radius: one row file (the design sentence as well).

### CHECK-2 CONFIRMED that no script run here sees it; reachability SUSPECTED (maintenance). "The start scan proves the run: all positions count" has no plant and no witness
- memfn/src/finder.c, fd_pres, `else if (!member && k.proven_by) fd_run_bytes(rs, 0, rs->len, held);`. Plant R/plants/CHECK-scanheld empties that branch (one line of the rule's three-line table).
- Green on the plant: lone_byte.py 21 rows; run_prechecks.sh 404/0; run_rows.sh 280/0; run_finder.sh 28981/0. Also 30 patterns x byte and utf8: 0 C differences. NOT completed: run_g2_pres.sh (see limits). Not run: a corpus sweep on the plant.
- By reading: P2 proves a run only when `proof->byte == lead`, the run's own scan byte, and pick and run scan share the rate and the "later position" tie. So a pick held by a proven run is normally the scan's byte, which `scanned` already implies. The branch then matters only where the two ties part (a repeated byte, or the test-only lever run-tie-left).
- What would settle it: the coordinator's corpus sweep, subject against CHECK-scanheld. 0 movers: say in the comment that `scanned` covers it, or drop the branch. A mover: make it the witness and add a row. Effort: small.

### CHECK-3 CONFIRMED (maintenance). rows.tsv: P3's pattern witness no longer shows P3 testing anything
- tests/memfn/rows.tsv row `fd P3`, `a.{1,5}z`: signature moved from `link=v1p0m1o0` (the pick, TESTED) to `link=v0p0m1o0` (a member left untested), because PL now takes the pick. P3's job, the pick's `verify = !trun && pick`, is no longer read through pcrec by this row.
- What is left: the kit fixture `fd-P3` in finder_check.py (v1p0m1o0 under `no-lone-byte`).
- Fix: give the P3 line the flag column `--memfn=no-lone-byte` and keep the old signature, as the P9 line does with its own flag. Effort: minutes; whether the row's deny column takes the pair of switches was not tried.

### CHECK-4 SUSPECTED (maintenance, low). Kit floors of rows PL takes choices from were not re-read
- tests/memfn/row_floors.tsv: PL is PLACEHOLDER (as PAIR and D-hors are); P3 218956 and P4 3994 stand from the census of 2026-10-18, before PL. PL now decides picks that P3 or P4 decided. Nothing in `make test` that I found compares these with a corpus count, so a P4 below its floor would surface only at the next N2 census.
- Would confirm: that census (header of row_floors.tsv) on the subject. Name it as owed.

### CHECK-5 SUSPECTED (doc, low). The `rlead` comment says more than the code does
- src/gen/emit_dfa.c, req_pick_shadow: "so this one is compared with PL denied". The code compares `rlead` on every trace compile; only the witness line `x.*abc` in pres_pick_witnesses.tsv carries the switch. By the design's count 9 utf8 corpus patterns (half the corpus) would then print a disagreement in a corpus census without the switch.
- Would confirm: pick_census_b3b.py on a trace build, utf8, default arm. Fix: say that the CALLER must deny PL.

## PROBED-AND-HELD
- PLANTRUN read: S4857-S4865 all red in arm memfnreach, clean subject 0 FAIL (9 plants). SAB_REACH runs on the CLEAN tree before the plant (run_sabotage_matrix.sh:44), so probes that would be false on the plant are right.

- Rows S4857-S4865, reasons read against the logs: each red for the reason its text gives, except S4863 (CHECK-1). S4857 (default side loses the test) and S4865 (switched side keeps it) redden many of the same rows with opposite numbers: not the same evidence. S4860 is red only on `no-lone-byte` lines, S4864 on a `no-fd-pres-g1` line, the alpha line and gate_growth: distinct. S4858, S4859, S4861, S4862 each have their own line. S4859 has one witness only. SAB_REACH commands were read, not run one by one.
- Old rows on the subject, planted with --sab and run on their own detector: run_prechecks.sh clean 404/0; S265 7 failed, S270 11, S286 22, S288 1, S317 24, S457 5, S458 5. run_cand_oracle.sh clean 168/0; S1097 8. S3114 RED by its own runner (`dom_noscan: 0 < 7`). None of the nine is hidden by PL. The design expected S458 and S1097 to go silent: they do not. S265, S270, S286, S317, S457 were run on prechecks only, not on their other suites.
- S288: red only on the added `--memfn=no-lone-byte` line; the older default line can no longer see it, as its new text says. Its probe carries the switch. S452: anchor moved into fd_run_bytes and resolves; its suites were not run.
- Decision points with no mech row that a suite does catch: `(int)i != lone` left out of the P4 ask (plant CHECK-lonep4): run_rows.sh red (fd/PL signature absent); `hush.quiet` (CHECK-quiet): run_rows.sh red (P2 asked=152, 114 records); the trace's rdom line (CHECK-rdom): run_cand_oracle.sh red on `foo\d*,`. lone_byte.py and prechecks do not see the first two.
- Plants green everywhere they were run (lone_byte, prechecks, rows), judged equivalent by reading: `trun &&` in the coverage rule (CHECK-trunand: `held` is filled without trun only under a proven run, where P2 proves every span but PL's pick, and that pick is the head); PL on the SIMD-off layer only (CHECK-simdoff: the slot is asked with layer OFF; 30 patterns with and without -fmemfn-simd, 0 C differences); `pres_lone = 0` dropped (CHECK-stale: pcrec's ask hands an arena-allocated reply).
- The run DECLINED: by reading, a declined run has no one-member position, so `held` is empty whichever branch runs. No plant built.
- SIMD: lone_byte.py runs the plain layer only; the axes arm floors lone-byte at 29 byte / 51 utf8 under `simd` too (memfn_arm.py, read, not run).
- Moved floors: pres-set-lead keeps 6 and 3; utf8 now has exactly 3, the third a pattern added to the corpus for it (disclosed in place, no margin). RATE_SITES_FLOOR rose 1 to 3. The pctx floors keep their values and gain two keys (compared by eye on the lines printed, not by script). The one-sided pairs in run_encoding_checks.sh are re-compared under the switch only if the deny turns that side to "dominated", floor 1 at `(?m)^a` (read, not run).
- CI shards: cloud_mech_shards.tsv holds S4857-S4865 once each; cloud_axes_shards.tsv holds `--memfn=no-lone-byte`.
- m6read_check_sab_anchors.py in a private git copy (R/CHECK/anc/tree): 1860 sabotages, 1944 sites, all resolve; 117 runner plants apply.

### Limits
- OVER THE COMPILE CAP: my comparison script made 966 pcrec compiles (cap 900), 216 of them wasted on a file-name mistake. I stopped there; the suites' own compiles are extra.
- run_g2_pres.sh on the clean subject hit my 420 s limit with no FAIL line up to there, so it has no verdict from me; on CHECK-scanheld I stopped it.
- I ran some light reads and greps beside a running suite.
- Not run: run_encoding_checks, run_presence, run_g2_pctx, emit_sweep, memfn_arm, rxtsource, startset, lookaround, VM and corpus suites.

## End
CRITIC COMPLETE
