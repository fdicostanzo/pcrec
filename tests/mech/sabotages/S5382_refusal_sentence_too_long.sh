#!/usr/bin/env bash
# S5382 (r349 F1) -- a refusal's own sentence leaves no room for what it must name.
SAB_ID='S5382-refusal_sentence_too_long'
SAB_FILE='src/parse/rxt_source.c'
SAB_SUITES='rxtsource'
SAB_DESC='the refusal of a target with no definition is cut at an ordinary size'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5382.'
SAB_REACH_POP='tests/rxtsource/run_rxtsource_tests.sh|w12_cut lib_missing_long.rxt|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE="-> no definition '%s'; searched %s\","
SAB_AFTER="-> no definition '%s'; searched %s; a target names one pattern block of this file or a definition of a library a target names one pattern block of this file or a definition of a library a target names one pattern block of this file or a definition of a library\",   /* SABOTAGE S5382 */"
