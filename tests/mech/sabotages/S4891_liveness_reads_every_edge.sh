#!/usr/bin/env bash
# S4891 ([FACTS-POSMASS], lane posmass) -- the liveness of the cover machine reads every edge again for every state (the quadratic rescan restored).
# Same answers, so no answer-level check can see it. Detector: tests/resource Section 1f, which counts the work (WALKWORK live) and needs no clock.
SAB_ID='S4891-liveness_reads_every_edge'
SAB_FILE='src/gen/known.c'
SAB_SUITES='resource'
SAB_DESC='kn_liveness reads the whole edge list for every state it pops and keeps the edges into that state: correct answers, states times edges of work; tests/resource Section 1f counts it'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4891.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case live '"'"'|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        for (int e = head[t]; e < head[t + 1]; e++) {
            int s = from[e];
            steps++;'
SAB_AFTER='        for (int e = 0; e < head[n]; e++) {   /* SABOTAGE S4891 */
            int s = from[e];
            steps++;
            if (e < head[t] || e >= head[t + 1]) continue;'
