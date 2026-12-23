#!/usr/bin/env bash
# S5061 (lane stackfix, review r302 F2c) -- the polarity of a class against a gate is given one interval of the gate early, so a character inside the gate reads as outside it
SAB_ID='S5061-poss_polarity_leaves_early'
SAB_FILE='src/opt/possessify.c'
SAB_SUITES='harness'
SAB_HARNESS_TARGET='tests/possessify/k206.rxt'
SAB_REACH_POP='tests/possessify/k206.rxt|^pattern \(z\)\[,a\]|1'
SAB_DESC='the polarity of a class against a gate is given one interval of the gate early, so a character inside the gate reads as outside it'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5061.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                if (j == n) return m;'
SAB_AFTER='                if (j >= n - 1) return m;   /* SABOTAGE S5061 */'
