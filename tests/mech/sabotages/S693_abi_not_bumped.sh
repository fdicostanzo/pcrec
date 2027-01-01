#!/usr/bin/env bash
# S693 ([MEMFN] R4e'.0b, lane r4e0b) -- THE ROUTING SHIPS WITHOUT ITS ABI BUMP.
#
# WHAT IT BREAKS. A kit change that moves an emitted byte is a pcrec abi
# event in the same commit (memfn/CLAUDE.md, D76/D94): R4e'.0b moved every
# offset-skip/pre-check function's text and bumped PCREC_ARTIFACT_ABI 69 ->
# 70 (69 is decattr's event, landed first). The plant puts the number back to
# the parent's, so a routed artifact claims the parent's abi. RE-ANCHORED
# 2026-10-09 (lane rq3land): [MEMFN] RQ-3 landed on top as 70 -> 71, so the
# number is 71 and the plant reverts it to 70; the intent (the latest event's
# bump is missing, the artifact names its parent's abi) and the detector are
# unchanged.
#
# WHERE IT IS SEEN. tests/codegen/run_codegen_tests.sh's [DD-14.FB] check
# reads rx_info.abi off a VM and a DFA artifact against ABI_EXPECT (arm
# codegen); an artifact's own shared-block guard reads the same number.
#
# RE-AIMED 2026-10-09 (lane vmlazy, R-12's VMLAZY normalization, abi 70 -> 72;
# 71 is RQ-3's): the row now plants the number this tree's own bump left behind
# (72 back to 70). Same detector, same arm. The manager re-aims it at merge
# if RQ-3's 71 lands in between (the AFTER value is then 71).
#
# RE-AIMED 2026-10-09 (lane vmlmerge, the merge of main's RQ-3 71 under this
# branch's 72): AFTER is 71, the parent's number, so the plant again names
# the latest event's parent (the row's convention); same detector, same arm.
#
# RE-AIMED 2026-10-10 (lane revbuild, [OPT-REVEND] L2, abi 72 -> 73, landed
# on R-12's 72): AFTER is 72, the parent's number; same detector, same arm.
#
# RE-AIMED 2026-10-10 (lane slbuild, [START-LANDING] SL2, abi 73 -> 74): AFTER
# is 73, the parent's number; same detector, same arm.
#
# RE-AIMED 2026-10-11 (lane rlhbuild, [REQ-HANDOFF-L1], abi 74 -> 75): AFTER
# is 74, the parent's number; same detector, same arm.
#
# RE-AIMED 2026-10-11 (lane seambuild, [LOSS-REVIEW] candidate 1, abi 75 ->
# 76): AFTER is 75, the parent's number; same detector, same arm.
#
# RE-AIMED 2026-10-12 (lane cpb4, [COMPOUND] B4, abi 76 -> 77): AFTER is 76,
# the parent's number; same detector, same arm.
#
# RE-AIMED 2026-10-12 (lane b3build/b3land, D164 B3, abi 77 -> 78): AFTER is 77, the
# parent's number; same detector, same arm.
#
# RE-AIMED 2026-10-17 (lane rpunion, [WINDOW-E1] the knowledge-stamp union,
# abi 78 -> 79): AFTER is 78, the parent's number; same detector, same arm.
#
# RE-AIMED 2026-10-18 (lane e1, [ENTRY-TABLE] E1 the part-layout controls,
# abi 79 -> 80): AFTER is 79, the parent's number; same detector, same arm.
#
# RE-AIMED 2026-10-19 (lane ctxbuild, [DD-11.5] P2c the (?m) fold, abi 80 -> 81):
# AFTER is 80, the parent's number; same detector, same arm.
# RE-AIMED 2026-10-21 (lane m0build, [MEASURE-SET] M0, abi 81 -> 82): AFTER is
# 81, the parent's number; same detector, same arm.
# RE-AIMED 2026-10-22 (lane corefix, K128/K129, abi 82 -> 83): AFTER is 82,
# the parent's number; same detector, same arm.
# RE-AIMED 2026-10-22 (lane iterland, [FINDALL-NEXT] I1+I4 as one event, abi
# 83 -> 84): AFTER is 83, the parent's number; same detector, same arm.
# RE-AIMED 2026-10-25 (lane emitbidi, [EMIT-BIDI], abi 84 -> 86; 85 is the kit
# S3 branch's): AFTER is 84, the parent's number; same detector, same arm.
# RE-AIMED 2026-10-26 (lane scanset, [SCANEDGE-SET], abi 86 -> 87): AFTER is
# 86, the parent's number; same detector, same arm.
# RE-AIMED 2026-10-26 (lane ic0, [INLINE-C] stage 0, abi 87 -> 88): AFTER is
# 87, the parent's number; same detector, same arm.
# RE-AIMED 2026-10-26 (lane ic1b/ic1bfix, [INLINE-C] stage 1b, abi 88 -> 89):
# AFTER is 88, the parent's number; same detector, same arm.
# RE-AIMED 2026-10-27 (lane ic2, [INLINE-C] stage 2, abi 89 -> 90): AFTER is
# 89, the parent's number; same detector, same arm.
# RE-AIMED 2026-10-24 (lane s3pair, [MEMFN] D172 S3 over the iterators, abi
# 84 -> 85): AFTER is 84, the parent's number; same detector, same arm.
# RE-AIMED 2026-10-29 (lane s3m, [MEMFN] D172 S3 renumbered at landing order,
# abi 91 -> 92 over main b05ccfc0b): AFTER is 91, the parent's number; same
# detector, same arm.
# RE-AIMED 2026-10-29 (lane r30b, [MEMFN] R-30, abi 93 -> 94 in landing order:
# main's trailgc takes 93 first): AFTER is 93, the parent's number at landing;
# same detector, same arm.
# RE-AIMED 2026-10-29 (lane p1build, [LANDWALK] stage 1, abi 92 -> 95
# PROVISIONAL, 93/94 reserved on main): AFTER is 92, this branch's parent's
# number; same detector, same arm.
# RE-AIMED 2026-10-30 (lane p1tri, main merged into lane/p1build: main's abi is
# 93, [K134]): AFTER is 93, the parent's number; same detector, same arm.
# RE-AIMED 2026-11-02 (lane p1land, P1 landed in landing order over main's R-30
# abi 94: 94 -> 95): AFTER is 94, the parent's number at landing; same
# detector, same arm.
# RE-AIMED 2026-11-06 (lane altfix, [RUN-POS-SET] abi 95 -> 96, review r5
# altcode CHK-5): AFTER is 95, the parent's number (lane altbuild's bump left
# it at 94, still a different number, so still detected); SAB_DESC no longer
# names a fixed parent number.
# RE-AIMED 2026-11-07 (lane altcatch, [RUN-POS-SET] renumbered 96 -> 97 over
# main's [VLOOKBEHIND] 96 at the catch-up merge): AFTER is 96, the parent's
# number; same detector, same arm.
# RE-AIMED 2026-11-08 (lane u3tgt, [XARCH-DEV] U2+U3 abi 97 -> 98): AFTER is
# 97, the parent's number; same detector, same arm.
# RE-AIMED 2026-11-10 (lane famdef2, [FEAT-FAMILIES] abi 98 -> 99): AFTER is
# 98, the parent's number; same detector, same arm.
# RE-AIMED 2026-11-11 (lane pffix, [PFFIX] abi 99 -> 100): AFTER is 99, the
# parent's number; same detector, same arm.
# RE-AIMED 2026-11-12 (lane nevermatch, [NEVER-MATCH] abi 100 -> 102): AFTER is
# 100, the parent's number; same detector, same arm.
# RE-AIMED 2026-11-12 (lane minw, [FIND-MINW] abi 100 -> 103): AFTER is 100,
# main's number at the lane's base; same detector, same arm.
# RE-AIMED 2026-11-12 (lane k382n, [MEMFN] R-38 K38-2 re-bumped 103 -> 104
# over main's s1land 103 at the catch-up merge; lane k382m's 100 -> 101 aim
# never landed): AFTER is 100, main's number at the lane's base; same
# detector, same arm.
# RE-AIMED 2026-11-13 (lane rpport, [REQ-PAST-LAST] abi 104 -> 105, reqpast
# ported onto K38-2): AFTER is 104, main's number at the lane's base; same
# detector, same arm.
# RE-AIMED 2026-11-13 (lane s2land, [RUN-POS-SET] stage 3 + memfn Part D,
# abi 105 -> 106): AFTER is 105, main's number at the lane's base; same
# detector, same arm.
# RE-AIMED 2026-11-14 (lane r1on, [RUN-POS-SET] stage 2a rule (1) on,
# abi 106 -> 107): AFTER is 106, main's number at the lane's base; same
# detector, same arm.
# RE-AIMED 2026-11-15 (lane covs1, [COVER-CAP] stage 1, abi 107 -> 108):
# AFTER is 107, main's number at the lane's base; same detector, same arm.
# RE-AIMED 2026-11-16 (lane covs2b, [COVER-CAP] stage 2 combined branch, abi 108 -> 109):
# AFTER is 108, main's number at the lane's base; same detector, same arm.
# RE-AIMED 2026-11-21 (lane bsu2, R-47 U2, the vector span's wrapper, abi 109 -> 110 (the kit
# stamped 111 while L3 held 110; U2 landed first and took 110, L3 re-pins to 111 later; lane
# u2land 2026-11-21): AFTER is 109, main's number at the base; same detector, same arm.
# RE-AIMED 2026-11-21 (lane bsu3, R-47 U3, the vector span's w32 level block, abi 110 -> 111
# (the kit stamped 112; U3 lands first at 111, L3 re-pins to 112 later; lane u3land 2026-11-22),
# bsu3_rulings.md R-2): AFTER is 110, main's number at the base; same detector, same arm.
# RE-AIMED 2026-11-22 (lane l3land, [REQ-LOOKAROUND] span_arms L3 landing, abi 111 -> 112
# (L3 stamped 110 on its lane; U2 and U3 landed first at 110 and 111, so L3 re-pins to 112)):
# AFTER is 111, main's number at the base; same detector, same arm.
# RE-AIMED 2026-12-04 (lane rxtcomp, [K175], abi 112 -> 113): AFTER is 112, main's number at the base;
# same detector, same arm.
# RE-AIMED 2026-12-06 (lane k178fix, K178, abi 113 -> 114, provisional: the manager assigns the number
# at landing): AFTER is 113, main's number at the base; same detector, same arm.
# RE-AIMED 2026-12-09 (lane u3bc, [CHECKERS] U3 step 3d-C, abi 114 -> 115): AFTER is 114, main's
# number at the base; same detector, same arm.
# RE-AIMED 2026-12-11 (lane neonn2, R-48 unit N2, abi 115 -> 116, provisional: the manager
# assigns the number at landing): AFTER is 115, main's number at the base; same detector, same arm.
# RE-AIMED 2026-12-20 (lane unit4, [FLIP-LOSSES] unit 4, abi 116 -> 117, provisional: the manager
# assigns the number at landing): AFTER is 116, main's number at the base; same detector, same arm.
# RE-AIMED 2026-12-23 (lane stampabi, K36/K209/K233, abi 117 -> 118, provisional: the manager
# assigns the number at landing): AFTER is 117, main's number at the base; same detector, same arm.
# RE-AIMED 2026-12-24 (lane bugset3land, K248, abi 118 -> 119): AFTER is 118, main's number at the
# base; same detector, same arm.
# RE-AIMED 2026-12-24 (lane needbyte5, K249, abi 119 -> 120): AFTER is 119, main's number; same
# detector, same arm.
# RE-AIMED 2026-12-26 (lane capu4d3, [ENG-TDFA] U4d-iii, abi 120 -> 121): AFTER is 120, main's
# number; same detector, same arm.
# RE-AIMED 2026-12-30 (lane r64u3, [MEMFN] R-64 U3, abi 121 -> 122): AFTER is 121, main's
# number; same detector, same arm.
# RE-AIMED 2026-12-31 (lane k290, K290, abi 122 -> 123): AFTER is 122, main's number; same
# detector, same arm.
# RE-AIMED 2027-01-01 (lanes r72fix and r72merge, [MEMFN] R-72 and review r454 F1, abi 123 -> 124; 123 is
# K290's, merged in by r72merge): AFTER is 123, main's number; same detector, same arm.
SAB_ID="S693-abi-not-bumped"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="codegen"
SAB_DESC="PCREC_ARTIFACT_ABI stays at the parent's number while the emitted bytes move (the row's founding case: the VMLAZY normalization at 71), so rx_info.abi misnames the artifact"
SAB_DOC_FIGURE="HAND-MEASURED by lane r4e0b 2026-10-09 (one mech row, solo): see docs/dev/lanes/r4e0b_report.md §5. Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S693."
SAB_EXPECT=DETECTED
SAB_COUNT=1
# RE-AIMED 2027-01-01 (lane r69build, [MEMFN] R-69, abi 124 -> 126, main's number R-6; 125 is main's unit C's): the
# plant writes the number before the bump, 124, as it wrote 123 at R-72.
SAB_BEFORE='#define PCREC_ARTIFACT_ABI 126'
SAB_AFTER='#define PCREC_ARTIFACT_ABI 124   /* SABOTAGE S693 */'
