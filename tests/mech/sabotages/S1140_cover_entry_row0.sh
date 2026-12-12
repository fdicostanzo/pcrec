#!/usr/bin/env bash
# S1140 ([KIT-VERIFY] Z2, lane z2build; docs/design/kit_notes/kit_proof.md §6.3) -- e(⊥) is read as row 0 on both arms (X0's R1 shipped in the reading): the seeded arm's absent test and the unseeded arm's entry read state 0, not the emitted entry constant
# kit_proof.md §6.3 S1140 (unseeded arm): `\Zx` on "Zx": PCRE2 nomatch, the plant (1,2). The REACH is a cover shape the plant moves (r198 WITNESS-2): `\Zx` is declined at the cover row on the clean tree, so it asked nothing.
SAB_ID='S1140-cover_entry_row0'
SAB_FILE='src/gen/known.c'
SAB_SUITES='kitproof'
SAB_DESC='e(⊥) is read as row 0 on both arms (X0'"'"'s R1 shipped in the reading): the seeded arm'"'"'s absent test and the unseeded arm'"'"'s entry read state 0, not the emitted entry constant'
SAB_DOC_FIGURE='DETECTED by the kitproof arm (tests/kitproof/run_cover.sh), measured 2026-12-08 on lane u3debt: kitproof 75 fail / 180 pass, reach ok (1/1). [U3-CHECKDEBT] 2 (r195 RESPELLED-1) called the plant byte-dead; r198 WITNESS-2 WITHDRAWS that: the plant MOVES an emitted byte on every cover shape (`[0-9a-f]{32}`: RX_DFA_SCAN cover -> unanchored, the artifact no longer takes the cover row); the r195 population (11 patterns) held no cover shape. The REACH asks that shape on the CLEAN tree (REACH-COVER) and the plant flips it to REACH-DECLINE, which the kitproof reading (cover facts and proofs) also reports: that reading is this row'"'"'s declared detector.'
SAB_REACH='bash "$TREE/tests/kitproof/reach.sh" "$TREE" '"'"'-'"'"' '"'"'[0-9a-f]{32}'"'"''
SAB_REACH_EXPECT='REACH-COVER'
SAB_EXPECT=DETECTED
SAB_COUNT=1
# U3 step 1 (r189 F4; lane u3s1 boundary_start): the boundary term reads the seed-fact accessor; the
# plant still writes it as row 0 (`s1u[PLAIN] != 0`), its meaning unchanged.
SAB_BEFORE='        if (!kn_live(&st->w, (KnVs){ d->s0, 0 }) || pcrec_dfa_boundary_start(d)) return false;
        e->r0 = d->s0;'
SAB_AFTER='        /* SABOTAGE S1140: the entry read as row 0 */
        if (!kn_live(&st->w, (KnVs){ 0, 0 }) || d->s1u[UPC_PLAIN] != 0) return false;
        e->r0 = 0;'
