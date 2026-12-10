# qkeyfix2 report

## Summary
r203 fixes QKEY-1/2/3 applied to scripts/boxqueue and section 33 of scripts/tests/boxqueue.test.

## Fixes
- QKEY-1: valid_name requires OWNER to hold a non-digit (header grammar line states it; the norm_key comment is now true). cmd_after normalises once (norm_key on the caller key; cmd_state gets the caller key).
- QKEY-2: section 33b: key 150-k_1-kk.x-y (dashed+dotted REST, non-main owner) through state/after/retry/cancel, short and full, then run green.
- QKEY-3: header clause: the PRIO of a full key is not checked; test case with 777- prio.

## Tests
Full scripts/tests/boxqueue.test: 199 passed, 0 failed (scratch PCREC_BOXQUEUE_DIR; live queue untouched).
RED on the 6fad3d0b4 script: only the digit-owner refusal case (section 33b alone: 7 passed, 1 failed on the pre-fix copy, 8/0 after). The dotted-REST, non-main-owner and PRIO cases are regression coverage and are green on the pre-fix script (it already handled them). A full-suite run of the pre-fix copy through BQX did not go red on that case (BQX not honoured on that path); the red was shown by running section 33b alone against both scripts.

## STATE AT HANDOFF
Committed on lane/qkeyfix; no open items.
