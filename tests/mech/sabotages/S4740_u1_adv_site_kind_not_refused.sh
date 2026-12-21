# S4740 (R-54 U1, lane spansu1, 2026-12-20; docs/design/memfn/spans_design.md rev 4.1, U1 PLANTS) -- a stated site_kind on ADVANCE no longer refused
#
# The walker IS an ADVANCE site's kind (F32), so an ADVANCE site stating `site_kind` is refused. No pcrec site states
# one, so no corpus witness can fail: the nets are G2's refusal case `walker: ADVANCE-site_kind-stated` and the
# arm-pins gate case `adv-site_kind-stated` (REFUSE site_kind).
# NET: tests/memfn/run_arm_pins.sh check 6 (gate case adv-site_kind-stated renders instead of refusing).
SAB_ID="S4740-u1-adv-site-kind-not-refused"
SAB_FILE="memfn/src/compose.c"
SAB_SUITES="memfnarms"
SAB_DESC='the refusal of a stated site_kind on an ADVANCE site dropped: such a site renders'
SAB_DOC_FIGURE='HAND-MEASURED by lane spansu1 2026-12-20 (Mac, gcc-16): the gate case adv-site_kind-stated renders; run_arm_pins check 6 red (G2'"'"'s refusal case fails too). The matrix'"'"'s own figure: read it from a run (bash tests/mech/run_sabotage_matrix.sh S4740).'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (s->handoff == MF_H_ADVANCE && s->site_kind != MF_SK_UNSTATED)'
SAB_AFTER='    if (0)   /* SABOTAGE S4740 */'
