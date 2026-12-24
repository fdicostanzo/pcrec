# S152 ([DD-14] wave B+C, design SS9.3 S-SR6d) -- `W` INCLUDES THE RUNG (SPAN_LOW / REVDET / COUNTER) FAMILY.
#
# THE ROW THIS DESIGN HAD REFUTED TWICE, and this file is one of the five it
# was split into. `W` is the ACTIVATION-PRIVATE RESTORE SET: every slot
# instance the emitted callee region can write, saved at the call and put back
# at the return. The first version of the design restored the captures
# REACHABLE FROM the callee's body; the second restored the capture SLOTS; and
# R34's C2 panel refuted the second with TWO EXECUTED PROTOTYPES showing SIX
# MORE FAMILIES missing.
#
# WHY EVERY FAMILY, in one sentence: each is written at a construct's ENTRY
# and read at that construct's EXIT, and two ACTIVATIONS of one construct are
# NESTED rather than sequential -- so the inner activation's write is still in
# the slot when the outer activation reads it. That sentence is true of all
# seven families and is the reason the rule is "every family" rather than a
# list somebody curated.
#
# FIVE ROWS AND NOT ONE, deliberately. A single row deleting the whole builder
# would prove the RULE and nothing about any PARTICULAR family; each of these
# deletes exactly one family's slot range from `W` and leaves the other six.
#
# ARGUED, NOT MEASURED, like S151 -- and THREE families in one row rather than
# three rows, because they are one claim: rung state is per EMITTED COPY, and
# a call re-enters a copy rather than running a second one.
#
# THE ARGUMENT IS ALREADY IN THIS TREE, one construct over.
# `counterk_design.md` RULED the iteration counter a TRAILED slot rather than a
# C local, and its stated reason is "a body-internal frame from iteration 1
# resumes reading a stale local". A nested ACTIVATION is that argument with a
# second index: same copy, same slot, two live readers.
#
# TWO SITES, and they are two because the builder writes the three ranges in
# two adjacent statements -- SPAN_LOW alone, then REVDET and COUNTER together.
# Splitting them across `SAB_FILE`/`SAB_FILE2` is what lets `replace.py` keep
# `SAB_COUNT=1` honest at both.
#
# WHICH RUNG A BODY GETS IS A COMPILE-TIME CHOICE THIS ROW CANNOT FIX, which
# design SS9.3 records: the cell has to be written against the LANDED rung
# selection rather than against a rung the design picked.
SAB_ID="S152-w-drops-rungs"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="harness recursion"
# DETECTED since c53face81 (K196, 2026-12-22): that change counts each region's
# save list before it builds it, and the compiler refuses a pattern whose list
# holds another number ("a region's save list was counted as N slots and holds
# M"). The catch is that refusal: no cell shows a wrong ANSWER, which is what
# this row expected and SAB_DOC_FIGURE records as never measured.
SAB_EXPECT=DETECTED
SAB_HARNESS_TARGET="tests/recursion"
SAB_DESC="the compiler refuses its own save list, one family short of its count: W drops the three RUNG families (SPAN_LOW, REVDET, COUNTER). No wrong answer is held by any check. As designed, before the count: a callee containing a quantifier called at two depths shares its rung state across activations -- counterk_design's own reason for making the counter TRAILED, with a second index"
SAB_DOC_FIGURE="MEASURED DETECTED 2026-12-23: corpus 88fail/2181pass, recdiff 53fail/10pass, the clean tree green on both; the failures are the compiler's own save-list refusal. Before c53face81: ARGUED, not measured (design 5.3b). counterk_design.md's OWN reason for making the counter a TRAILED slot rather than a local -- \"a body-internal frame from iteration 1 resumes reading a stale local\" -- is this argument with a second index. The detector is a callee containing an {n,m} loop called at two depths; WHICH RUNG that body gets is a compile-time choice this row cannot fix, so the cell is written against the LANDED rung selection and quantified.rxt is the population. || MEASURED UNDETECTED: corpus 0fail/346pass, recdiff 0fail/7pass, after the wave added TWO cells that allocate the family -- ^(?:(?<g>a{1,3}b(?&g)?)){0}(?&g)\\$ (legend: RX_SLOT_SPAN_LOW0, no guard) and the EMPTY_GUARD cell above, both re-entered at two depths. ARGUED and still argued; counterk_design.md's own reason for making the counter TRAILED rather than a local is this argument with a second index, and it remains reasoning rather than a cell. Same disposition as S151."
#
# RE-AIMED 2026-09-18 (lane w2a, [REVW.2] wave 2 step P3). This text used to
# sit inside `pcrec_emit_vm`; EP2's P3 lifted the whole `W` save-set build into
# `vm_build_region_saves`, so it is dedented by four and the interleaved
# counting pass's snapshots arrive as PARAMETERS (`snap_before`/`snap_after`
# -> `before`/`after`) instead of as locals. The plant and its intent are
# UNCHANGED; the row was re-driven solo after the re-aim rather than assumed.
SAB_COUNT=1
SAB_BEFORE='                vm_w_range(v, &w, vm_slot_low(v, before[j].low),
                                  vm_slot_low(v, after[j].low));'
SAB_AFTER='        /* SABOTAGE S152: the SPAN_LOW family leaves W (and so do
         * REVDET and COUNTER, at the second site) */'
SAB_FILE2="src/gen/emit_vm.c"
SAB_COUNT2=1
SAB_BEFORE2='                vm_w_range(v, &w, vm_slot_rev(v, before[j].rev, 0),
                                  vm_slot_rev(v, after[j].rev, 0));
                vm_w_range(v, &w, vm_slot_ctr(v, before[j].ctr),
                                  vm_slot_ctr(v, after[j].ctr));'
SAB_AFTER2='        /* SABOTAGE S152 (second site): REVDET and COUNTER too */'
