# S174 — [DD-14 wave G] THE DEAD-CAPTURE ELISION CALLS A LIVE GROUP DEAD.
#
# `pcrec_has_live_capture` (src/opt/atomic.c) answers "can any emitted code
# WRITE a capture slot", and `src/opt/select_engine.c`'s `forces_captures`
# reads it: a pattern with no live capture does not need the capture-recording
# engine and may compile to the DFA. The whole rule rests on ONE structural
# fact — `A_REP{0,0}` EMITS NOTHING, so a group under it has no instruction
# anywhere that assigns its slot pair — plus §3.1's measured capture
# transparency for the call half.
#
# THE POLARITY IS WHY THIS ROW EXISTS. Over-reporting liveness costs an engine
# and never a wrong answer, so the failure that matters is the OTHER
# direction, and it is silent in the worst way: a group that a match CAN set is
# declared dead, the pattern is handed to an engine that cannot record it, and
# every span the user asked for comes back UNSET on a match that is otherwise
# correct. The sabotage widens the prune from `rmax == 0` to "or `rmin == 0`",
# which is the near-miss a reader would actually write — `(a)?` is optional,
# not absent.
#
# ITS DETECTOR IS A `g` LINE AGAIN, for S173's reason, and this time the whole
# `captures/` corpus is the population rather than one module's: `^(a)?b$` on
# "ab" must report g1 = (0,1), and under this row it reports UNSET.
SAB_ID="S174-elision-marks-live-group-dead"
SAB_FILE="src/opt/atomic.c"
SAB_SUITES="harness codegen facts"
SAB_HARNESS_TARGET="tests/captures/basic.rxt"
SAB_DESC="pcrec_has_live_capture prunes at rmin == 0 as well as rmax == 0, so every group under an OPTIONAL repeat is declared dead. '(a)?b' then has no live capture, engine selection hands it to the DFA, and group 1 comes back permanently UNSET on a match that is otherwise correct -- the elision's unsound direction, where over-reporting liveness would only have cost an engine."
SAB_DOC_FIGURE="PREDICTED: tests/captures/basic.rxt RED on the group-span lines of every optional-group case, with its m/n spans unchanged; the codegen suite's engine-selection rules RED where a capture-bearing pattern is expected on the VM. The four NAMED elision patterns in run_recursion_identity.sh stay as they are -- this row widens the rule, it does not narrow it -- so that check is NOT the detector and its silence here is the evidence the two are asking different questions. Canonical figure owed from run_sabotage_matrix.sh S174. MEASURED BY HAND at the wave: tests/captures/basic.rxt 43 passed / 2 FAILED."
SAB_COUNT=1
# [DD-14 wave G, RE-ANCHORED 2026-08-25] The prune is spelled
# `rmin == 0 && rmax == 0` now, matching `vm_count_slots`' guard exactly — one
# predicate, two passes, and two spellings of one question are two chances to
# disagree. THE SABOTAGE IS UNCHANGED IN MEANING: it still widens the prune so
# that an OPTIONAL group is declared dead, and it now does so by DROPPING THE
# `rmax` CONJUNCT rather than by adding an `rmin` disjunct. `(a)?` has
# `rmin == 0` and `rmax == 1`, so the sabotaged predicate prunes it and group 1
# comes back permanently UNSET on a match that is otherwise correct.
# [ENG-TDFA] U3 (lane tdfau3, RE-ANCHORED 2026-12-15): the walk's arms moved
# into the per-node `pcrec_live_arm`, which BOTH `pcrec_has_live_capture` and
# the `group_offsets` fact walk (src/facts/groups.c), and the kind mask's
# `live_capture` bit is now derived from that fact. The plant is the same
# widened prune, now on the one shared arm, so it reaches engine selection
# through the derived bit exactly as before (and callout.c's reader too).
SAB_BEFORE='        if (a->u.rep.rmin == 0 && a->u.rep.rmax == 0) return PCREC_LIVE_PRUNE;'
SAB_AFTER='        if (a->u.rep.rmin == 0) return PCREC_LIVE_PRUNE;   /* SABOTAGE S174 */'
