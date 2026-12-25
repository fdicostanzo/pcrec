#!/usr/bin/env bash
# S5470 (lane corpwalk, K257) -- a check lists the corpus itself again, outside the shared reader.
SAB_ID='S5470-corpus_private_reader'
SAB_FILE='tests/captures/fixed_check.py'
SAB_SUITES='rxtsource'
SAB_DESC='the captures check runs --list-source on a file of its own, outside the one walk'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5470.'
SAB_REACH_POP='tests/rxtsource/run_rxtsource_tests.sh|corpus_readers_check.sh|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE="    out, lines = collections.OrderedDict(), {}"
SAB_AFTER="    out, lines = collections.OrderedDict(), {}
    subprocess.run([t.pcrec, '--list-source', os.devnull], capture_output=True)   # SABOTAGE S5470"
