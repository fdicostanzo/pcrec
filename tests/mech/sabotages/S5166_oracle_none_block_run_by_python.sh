# S5166 — [K145] verify_rxt.py runs a block that says `oracle none`.
#
# The skip is what keeps the python leg off a pattern `re` cannot finish. With
# it gone the rxtsource K145 check's witness file does not return inside its
# 30 s bound (and the control, which needs the hang, still holds).
SAB_ID="S5166-oracle-none-block-run-by-python"
SAB_FILE="tests/harness/verify_rxt.py"
SAB_SUITES="rxtsource"
SAB_DESC="verify_rxt.py ignores a block's 'oracle none' line and runs its pattern in python re, which never finishes on the K145 witness"
SAB_REACH_POP="tests/rxtsource/fixtures/oracle_none_hang.rxtin|^oracle none |2"
SAB_COUNT=1
SAB_BEFORE='                cur_oracle_none = lineno in oracle_none_blocks'
SAB_AFTER='                cur_oracle_none = False   # SABOTAGE S5166'
