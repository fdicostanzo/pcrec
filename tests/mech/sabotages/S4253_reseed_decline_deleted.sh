#!/usr/bin/env bash
# S4253 -- [CHECKERS] U2e-2 (i) (lane u2e2b6, 2026-12-05): the `reseed` decline site's DELETION plant: `cand_rows[]`' NEXT rows' `reseed` decline role emptied (CAND_DECLINE_RESEED's role CDR_NONE): a re-seeding prefilter on a primed machine
# Detector: tests/lookaround/run_product_emit.sh's DECLINE section (one libpcre2 cell per decline site, under the lever).
# The structural census (start_readers_check.py) stays GREEN on this plant: the site is still NAMED, only its read is gone,
# so the answer cell is the net (checkers.md (i), r164 R-14).
# ACTUAL red cell on the plant (lane u2e2b6, a planted harness through the DECLINE cells): `(?<=ab)c\b` on `acabc` from 0: got - (nomatch), libpcre2 4,5. DELTA: RX_DFA_PREFILTER "memchr-bounded" -> "handoff" (15 lines)
# r175 CHECKS-4 ACTUAL red cells (KEEP=1 plant run, lane u2e2b6fix, at aa546f00d), prodemit: the DECLINE cell above AND product_prime.rxt `passed 77 failed 3` under the levers.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4253
SAB_ID='S4253-reseed-decline-deleted'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='(i) the reseed decline site deleted: `cand_rows[]` NEXT rows `reseed` decline role emptied (CAND_DECLINE_RESEEDs role CDR_NONE): a re-seeding prefilter on a primed machine'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4253.'
# RE-AIMED 2026-12-10 (lane u3bbfix, review r208 CHECK-2): the plant empties the ROW's decline role only;
# `pcrec_dfa_reseed_writes` (src/ir/dfa.c) still reads the RESEED row, which declines on a fact-FAILS machine,
# so the re-seeding row that now serves the witness emits NO reseed: the restart keeps a STALE state (ADMIT's
# `move, STALE`), not a fresh one, and that drops the in-flight match. The red cells are the DECLINE section's
# `reseed` zq and YZQW cells: `(?<=zq)(?<!bzq)X(?:bzqX)*c` on `?zqXbzqXc` from 0 (got -, libpcre2 3,9) and
# `(?<=YZQW)(?<!bYZQW)(?:bYZQW)*[^b]` on `?YZQWbYZQWx` (got -, libpcre2 5,11). F-4's c1 `(?<!bc)XYZ(?:bcXYZ)*d`
# (the earlier REACH) stamps `handoff` under the plant and answers 0,9 like libpcre2: not a red cell (K35).
# REACH: the zq cell, today `byte-class` (RESEED declines the re-seeding rows) on a primed machine.
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa -p rx --features all -o r.c --pattern "(?<=zq)(?<!bzq)X(?:bzqX)*c" && grep -qF "RX_DFA_PREFILTER \"byte-class\"" r.c && grep -q primed_seed_state r.c && echo REACH-RESEED'
SAB_REACH_EXPECT='REACH-RESEED'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='#define CAND_DECLINE_RESEED .decline = { PCREC_DSITE_RESEED, CDR_SEL }'
SAB_AFTER='#define CAND_DECLINE_RESEED .decline = { PCREC_DSITE_RESEED, CDR_NONE }   /* SABOTAGE S4253 */'
