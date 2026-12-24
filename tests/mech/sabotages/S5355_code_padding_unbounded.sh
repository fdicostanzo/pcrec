#!/usr/bin/env bash
# S5355 (lane bugset3, K248) -- a code segment is padded to any column, so the emitted C grows with the square of the segments on a line.
SAB_ID='S5355-code_padding_unbounded'
SAB_FILE='src/gen/emit_code.c'
SAB_SUITES='resource code'
SAB_DESC='code_segment pads past PCREC_MAX_CODE_PAD_COLUMN: tests/resource Section 1f reads the spaces and the file size, tests/code the column at 1001'
SAB_REACH_POP='tests/resource/run_resource_tests.sh|^walkwork_case codepos|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    const size_t pad = col > 0 && col <= PCREC_MAX_CODE_PAD_COLUMN ? col - 1 : 0;'
SAB_AFTER='    const size_t pad = col > 0 ? col - 1 : 0;   /* SABOTAGE S5355 */'
