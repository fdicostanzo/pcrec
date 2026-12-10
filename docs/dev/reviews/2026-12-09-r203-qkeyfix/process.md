# process r203 qkeyfix
- freeze 18:44: SUBJECT 6fad3d0b4 (one commit), BASE = main 5f8da2315; no rulings in force beyond the promise in the launch message (no decisions/plan rows cited by the subject diff).
- review worktree worktrees/crit-qkeyfix (no build: shell-only subject).
- coordinator jobs: full boxqueue.test on SUBJECT and BASE scratch copies (archive of scripts/ + tests/lib, PCREC_TMPDIR under .coord) 18:45.
- critics (sonnet x2, background, unnamed) launched 18:45: keys (normaliser x real key shapes + sibling readers), checks (mutation of norm_key and its 4 call sites against section 33). Both complete with lanecheck .done by ~18:47-18:48 (2-2.5 min each). Final replies not delivered (expected).
- verified inline (no verifier agent): keys-1/keys-2 one scratch-queue call each on SUBJECT and BASE (.coord/verify); CHK-1 by reading section 33's keys (kk, kdep: no dash in REST).
- slip: one early coordinator command wrote /tmp/x (a census helper); removed at once, no content beyond queue names.
## Process observations
- SMALL tooling round: two narrow sonnet briefs, both under 3 minutes, no overlap except the digit-owner untested note (CHK-2 tail = keys-1).
- The launcher's lens hint ("keys with digits or dashes in REST, owners other than main") pointed straight at both real findings; the digit-OWNER shape came from asking what valid_name ADMITS, not what the live queue HOLDS (the census had 0 such owners).
## Proposed changes
- critic skill §4, general form (bug fix) lens: "for a parser or normaliser over a grammar, test every shape the grammar's VALIDATOR admits, not only the shapes the live data holds; and check the normaliser is idempotent where callers chain it" (keys-1, keys-2).
## Framework notes
- A coordinator + 2 sonnet critics for a 14-line shell fix cost ~5 min of critic time; the mutation brief (checks) is a reusable template for any small script fix.
- full test runs: SUBJECT 191/0, BASE 183/8 (all 8 = section 33). Logs done well before 23:53. The coordinator went idle at 18:49 waiting on its own background wait-task and did not hand back until the launcher asked at ~23:53: a repeat of the §8 r53 failure (HANDBACK-PENDING was written, but the hand-back message was not sent). Lesson: with a draft complete except one line, hand back at once with the placeholder named, then send a one-line follow-up.
