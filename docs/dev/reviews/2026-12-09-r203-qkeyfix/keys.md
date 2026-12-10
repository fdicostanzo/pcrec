## Findings

### keys-1 CONFIRMED (answer, medium effort, low blast radius today / latent)
norm_key misreads the SHORT key of a job whose OWNER is all digits (valid_name admits it; `add --name 200-123-foo-bar` shape). Short key `123-foo-bar` matches the 3-field full-key regex (PRIO=123, OWNER=foo, REST=bar) and is stripped to `foo-bar`. REGRESSION vs BASE (BASE found the job by the short key).
Repro (scratch queue, planted files): pending/300-123-foo-bar; `boxqueue state 123-foo-bar` -> none (BASE: pending); `cancel 123-foo-bar` -> "foo-bar is not pending" rc=65; done 300-77-mid-end green: `state 77-mid-end` -> none (BASE green), `retry 77-mid-end` -> "no ended run of mid-end"; `after 77-mid-end` -> "no job mid-end", rc=1. Also 5-5-5, 4-5-6 (owner 4/5).
Real queue census (ls only): 1605 done + failed + 5 pending, owners main/kit/... all alphabetic, no digit owner exists, so no live job is affected today. 2-field short keys (123-foo) are safe.
file: scripts/boxqueue:271 (comment 268-270 claims "an OWNER is a name, never numeric" but valid_name:266 and key grammar admit numeric owners; promise "accepts the short form" not met for them).
Fix shapes: forbid all-digit owners in valid_name (one rule, consistent with the comment), or make norm_key try both readings against the queue (exists as pending/running/ended key) rather than guess syntactically.

### keys-2 CONFIRMED (answer, small effort)
norm_key is not idempotent and cmd_after normalises twice: cmd_after does k=$(norm_key "$1") then cmd_state "$k", which norm_keys again. For a digit-owner job, FULL key `300-77-mid-end` -> `77-mid-end` -> `mid-end`: `boxqueue after 300-77-mid-end` -> "no job 77-mid-end in the queue", rc=1, although `state 300-77-mid-end` (single normalisation) says green. Non-digit owners are unaffected (idempotent). Same root as keys-1. Also batch chaining: `batch --owner 123` hands `after PREV` the SHORT key (prev=key_of name, boxqueue:1126), e.g. 123-foo-bar, which keys-1 misreads, so a chained stage of a digit-owner batch would never become ready (rc=1). file: scripts/boxqueue:1142-1144, 1126, 1146.

### keys-3 CONFIRMED-as-behaviour (design/doc)
Full key with WRONG prio is accepted and the prio ignored by state/after/cancel/retry: pending 100-4-5-6: `state 9-4-5-6` -> pending; pending 200-main-x.y-z: `cancel 999-main-x.y-z` -> "cancelled 200-main-x.y-z" rc=0; `after 9-main-gr` on done 200-main-gr -> rc 0. Consistent with the promise only if "a full key" means PRIO is decorative (key identity is OWNER-REST, one job per key, so no ambiguity). It is the intended reduction, but the header (boxqueue:20) does not say a stale prio is ignored, and cancel naming the real job in its output is the only signal. Doc nit; design-acceptable. (A job re-queued at a different prio keeps matching its older full key; that is arguably the desired behaviour for `after`.)

### keys-4 CONFIRMED-clean (b) siblings
Other callers of job keys: grep over scripts/ + .claude/skills (excluding boxqueue itself, tests, qkeyfix_*) for key_of/state/after/short-key wording: 0 other parsers. Readers: lanecheck:296 calls `boxqueue state k` (passes through norm_key; its OWED keys are as typed by lane, any form works; it does string-match k in the handoff text first, so the same form must appear there, fine). batch generated jobs call `boxqueue after PREV` (short key; see keys-2). boxqueue_window/queuewatch read BQ_KEY/.state/KEY from the runner's own key_of, never from callers. Docs: pcrec-test SKILL.md:42 `boxqueue state <KEY>` (form-neutral), monitoring.md:99 `boxqueue add --name KEY` (here KEY must be the FULL name, an unrelated use of the word; ok). Stale "short key only" text: 0 hits. Internal key_of calls remain (boxqueue lines 278-279, 284, 391 etc., ~25) but all take runner-owned NAMEs, not caller input.
Tests: scripts/tests/boxqueue.test:1049-1059 cover only owner `main`; no digit-owner case (grep norm_key/digit: 0).


## PROBED-AND-HELD
- state with 19 key shapes x short/full/wrong-prio on scratch queue: alphabetic owners, REST with dots (x.y-z), underscores owner (a_b-7), double-digit REST starts (main-gr): all correct (14 of 19 cases; the 5 failures are keys-1).
- cancel by wrong-prio full key and by full key: works; after on done job by full/short/wrong-prio: 0 (alphabetic owner).
- `--` and non-matching strings pass through unchanged (unknown key -> none / rc=1).

## End

CRITIC COMPLETE
