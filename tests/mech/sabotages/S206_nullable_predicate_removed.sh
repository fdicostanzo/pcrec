# S206 (S-OPT41-1) — [OPT-4.1] THE NULLABILITY PREDICATE REMOVED: THE
# COUNT-COLLAPSED RESCUE IS BUILT AGAIN ON EVERY PATTERN THAT CANNOT USE IT,
# AND EVERY ANSWER IN THE TREE IS STILL RIGHT.
#
# WHAT IT BREAKS. The pattern-facts record's E1 `nullable` fact is derived
# once, in `src/facts/widths.c`, as `pcrec_minw(root) == 0` — the one
# derivation both readers of the decision consult (the `fit.prefilter` clause,
# which drops the prefilter on a ladder RUNG, and `src/core/compile.c`'s build
# gate, which declines the collapse under `-fprefilter-collapse`). This plant
# pins it FALSE, which is the shipped compiler of the day before [OPT-4.1]: the
# collapsed prefilter is built for a language that matches the empty string at
# every position, so the filter can never dismiss one and the artifact pays a
# scan whose every answer is "maybe".
#
# **THE COST IS MEASURED AND IT IS NOT SMALL.** pcrec-bench measured this exact
# shape at pin 96e44c2 (its O-10 item 3): `[a-z]{0,32768}` collapses to
# `[a-z]*` and goes 3.57x SLOWER on search, 1.880 -> 6.899 ns/B on throughput,
# and 1.65x slower on `t-digits-016k` — the subject the filter was expected to
# DISMISS and cannot. Three of the bench's ten labelled points lose 1.2-9.9x.
#
# **WHY NO ORACLE, NO DIFFERENTIAL AND NO IDENTITY GATE CAN BE RED FOR IT.**
# The prefilter is a FILTER (docs/spec/match_api.md §6.3, H1/H2/H3): its
# contract is soundness of REJECTION and a lower bound on the match start, and
# a superset supplies both, with the VM re-deriving the answer from every
# candidate it is handed. So the collapsed prefilter answers IDENTICALLY to no
# prefilter at all — the whole `.rxt` corpus, both oracles, `make test-axes`,
# every `*_diff.sh` and every byte-identity gate are green on this plant, and
# the corpus arm below is EXPECTED to read `0fail`. That is this arm working,
# in exactly the sense `sizeterm` and `offsetskip` already document.
#
# **WHAT DOES SEE IT, and each sees a different half.** `pfcollapse` §6b is
# the sharp one: the nullable overflow witness `(?:(?:a|b)*a(?:a|b){15})?` — the
# exponential-DFA shape plus one `?`, three characters from its own
# non-nullable control in the same section — keeps a `count-collapsed`
# prefilter where it must have none, and `RX_ENGINE_SEL` reads
# `collapsed-prefilter` — the stamp naming a rescue that was taken where it
# had to be refused, which is the artifact agreeing with the defect. §7b's
# `declined-nullable` witness then finds that route unreachable, which is the
# K35 half: a closed value set silently losing a member. §2's two
# `exact-nullable` rows fail on the `-fprefilter-collapse` axis, where the
# decline is a POLICY the flag must not override. And `resource`'s nullable
# size-rung cell fails on a THIRD path — the size rung, where the decline's
# benefit is a smaller artifact rather than a faster one.
#
# THE PLANT IS ONE TOKEN AND IT IS THE PREDICATE ITSELF, not one of its two
# readers: a plant at either reader would leave the other one working and this
# row would be reporting a partial removal as a whole one.
SAB_ID="S206-nullable-predicate-removed"
SAB_FILE="src/facts/widths.c"
SAB_SUITES="pfcollapse resource harness"
SAB_GROUPS="resource:k7"
SAB_HARNESS_TARGET="tests/base/bounded_repeats.rxt"
SAB_DESC="[OPT-4.1]'s nullability predicate is pinned false, so the count-collapsed prefilter rescue is built again for languages that match the empty string at every position and can therefore dismiss nothing — the 1.2-9.9x regression pcrec-bench measured at O-10 item 3, with every answer in the tree still right (the prefilter is a FILTER, so a useless one is answer-identical to none)"
SAB_DOC_FIGURE="CANONICAL RUN 2026-08-30 (run_sabotage_matrix.sh S206 at 412eb52): reach:ok(1/1), pfcollapse:5fail/50pass, resource:1fail/28pass, corpus:0fail/51pass -- DETECTED, with all three SAB_REACH_POP floors met (exact-nullable=2, [sel1n]=16, size_rung_cell=2). THE TWO CELLS TO READ: resource:1fail is the NULLABLE size-rung cell ALONE, its non-nullable twin GREEN -- that asymmetry is what says the plant removed a PREDICATE rather than the rung, and a row that reddened both would not distinguish them. corpus:0fail/51pass is the answer-identity this arm exists for: the prefilter is a FILTER, so a useless one is answer-identical to none, and no oracle, differential or identity gate in the tree can be red for this plant. An EARLIER run at 44ad88a (before r47sel finding 1 was fixed) read pfcollapse:5fail/49pass with everything else identical; the one-cell difference is section 6b(2c), which the fix ADDED and which this plant correctly does not redden -- (2c) is about the collapsible-repeat conjunct, not the nullability one."
SAB_REACH='"$PCREC" --features all -p rx -o - --pattern "(?:(?:a|b)*a(?:a|b){15})?"'
SAB_REACH_EXPECT="declined-nullable"
# [OPT-4.2] (2026-09-01): the two `lang_witness exact-nullable` rows this
# probe used to count became `declined_default_witness` rows when the GENERAL
# decline landed (the exact language itself is now declined, so the old rows'
# subject vanished — battery 8c's matrix caught this probe stale as UNREACHED,
# which is [MECH-REACH] doing its job). The sabotaged line is the SHARED
# nullability fact, so this row's detector surface GREW at [OPT-4.2]: the
# declined_default rows red too. Canonical figures in SAB_DOC_FIGURE predate
# [OPT-4.2]; the next solo run re-canonicalizes.
SAB_REACH_POP="tests/codegen/run_prefilter_collapse.sh|^declined_default_witness |2
tests/codegen/run_prefilter_collapse.sh|\[sel1n\]|10
tests/resource/run_resource_tests.sh|^size_rung_cell |2"
SAB_COUNT=1
# [TOUR-5] (2026-09-20) RE-AIMED BY DEDENT, INTENT RE-VERIFIED. The prefilter
# decision moved out of `pcrec_select_engine`'s braced block into its own
# `prefilter_decision` function (r61 F2) as a VERBATIM relocation: every line
# lost exactly four columns of indent and `fit.` became `fit->`. The plant
# still pins `lang_nullable` false at its one derivation, so both
# nullability declines go dead and neither twin can fire. Re-applied through tests/mech/lib/replace.py on a scratch copy at the
# landed tree: 1 occurrence, and the result compiles under -Wall -Wextra
# -Werror.
SAB_BEFORE='    return pcrec_nullable(root);'
SAB_AFTER='    (void)root; return false;   /* SABOTAGE S206 */'
# [PATFACTS] step 3.2 (lane pf32, 2026-09-27) RE-AIMED, INTENT RE-VERIFIED:
# the nullability predicate left `EngineFit.lang_nullable` for the
# pattern-facts record's E1 `nullable` fact, derived once in src/facts/widths.c.
# The plant pins that derivation false: every reader (both prefilter declines,
# compile.c's collapse gate, the K50 start gate) reads the one answer, as they
# read the one field before; the E2 cross-check calls the same derivation, so
# it agrees with the plant and stays silent.
# K69 / [PATFACTS] step 3.5 (lane k69fix, 2026-09-27) RE-ANCHORED, INTENT
# RE-VERIFIED: the E1 `nullable` derivation in src/facts/widths.c is now
# `pcrec_nullable(root)` (the one node-nullability function, which agrees with
# `pcrec_minw(root) == 0` on every kind since K69 moved the call fixpoint).
# Same line, same one derivation every reader consults; the plant still pins it false.
# [NULLABLE-ANCH] (lane nullanch1, 2026-10-08) DETECTOR SURFACE CHANGED, INTENT
# RE-VERIFIED, ANCHOR UNCHANGED: the prefilter declines now read the E1 fact
# `empty_admits` (src/facts/widths.c), not `nullable`, so this plant no longer
# reaches them directly. It is caught LOUDER instead: `pf_check_e1` holds the
# empty-path mask set to bare nullability on every compile (`set != 0` iff
# nullable), so a moved `nullable` refuses with an internal error, and every
# nullable (S206) or non-nullable (S207) witness fails to compile; the collapse
# gate still reads `nullable` too. Solo run 2026-10-08 on lane/nullanch1:
# DETECTED (S206 pfcollapse:18fail/49pass resource:14fail/28pass
# corpus:8fail/43pass; S207 pfcollapse:35fail/8pass resource:38fail/1pass
# corpus:51fail/0pass). The SAB_DOC_FIGURE above predates this.
