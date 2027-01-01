#!/usr/bin/env bash
# S4890 ([FACTS-POSMASS], lane posmass) -- the content row scans two equal positions for their cubes before it passes over them.
# Same answers, so no answer-level check can see it. Detector: tests/resource Section 1f, which counts the work (WALKWORK runpos) and needs no clock.
SAB_ID='S4890-run_content_scans_equal_positions'
SAB_FILE='src/facts/req.c'
SAB_SUITES='resource'
SAB_GROUPS="resource:walk"
SAB_DESC='rn_content builds the covering cubes of positions whose sets are equal before passing over them: correct answers, up to 64 set scans per comparison; tests/resource Section 1f counts them'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4890.'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case runpos '"'"'|2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (a->pos[i] == b->pos[i] || (c = memcmp(a->pos[i], b->pos[i], 32)) == 0) continue;'
SAB_AFTER='        if ((c = memcmp(a->pos[i], b->pos[i], 32)) == 0) {   /* SABOTAGE S4890 */
            w->postab->scans += 2;
            pcrec_req_cube(a->pos[i], &ta, &ka);
            pcrec_req_cube(b->pos[i], &tb, &kb);
            continue;
        }'
