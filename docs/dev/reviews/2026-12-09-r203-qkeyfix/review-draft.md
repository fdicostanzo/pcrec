# Review r203: qkeyfix (code) — DRAFT with proposed dispositions

- Subject: branch lane/qkeyfix frozen at 6fad3d0b451ae4d01b4fbc474b826bb15c51b609 (one commit,
  "boxqueue: one key normaliser (full or short key) for state/after/retry/cancel"); BASE = main 5f8da2315
  (main unchanged during the round). Files: scripts/boxqueue (+norm_key, 4 call sites, header line),
  scripts/tests/boxqueue.test (section 33).
- Promise (launcher): every key-taking subcommand accepts full PRIO-OWNER-REST and short OWNER-REST;
  `after` on a finished job is satisfied; nothing else about the queue changes.
- Size: SMALL. Coordinator + 2 sonnet critics; verification inline (one scratch-queue call per claim).
- Denylist honoured: docs/dev/lanes/qkeyfix_* (lane report) not read by coordinator or critics.

## Lenses as run

| lens | model | one question | why chosen |
|---|---|---|---|
| keys (general form, bug fix + key-shape correctness) | sonnet | Is norm_key right for every key shape a caller can pass (real census + what valid_name admits), and does any sibling still read keys its own way? | launcher's named lens; D203 general-form lens runs on every bug fix |
| checks (check adequacy) | sonnet | Can section 33 fail on a wrong normaliser? (11 mutants incl. BASE) | launcher's "whether the tests can fail" |

Coordinator job: the full boxqueue.test on SUBJECT and on BASE copies (scratch, PCREC_TMPDIR under .coord):
SUBJECT `boxqueue.test: 191 passed, 0 failed`; BASE (pre-fix script, same test file) `183 passed, 8 failed`, and the 8 FAILs are exactly the qkey cases of section 33 (state pending, cancel full, requeued, cancel short, after cancelled, green, after done `1 0`, chain). So the new section goes red on the old script, and no other section moves. Logs: .coord/test-subj.log, .coord/test-base.log.

## Findings (proposed dispositions)

### QKEY-1 (keys-1 + keys-2; CHK-2 tail) — answer, latent regression — PROPOSED FIX-NOW
norm_key's rule "a leading all-digit field followed by two more fields is a PRIO" is false for a job whose
OWNER is all digits, which `valid_name` (boxqueue:266) admits and `add --owner 123` therefore accepts. The
comment at boxqueue:268-270 asserts "an OWNER is a name, never numeric", but nothing enforces it.
- Short key of such a job is misread (keys-1): `300-123-foo-bar` pending, `state 123-foo-bar` -> `none`
  (BASE: `pending`); `after 123-foo-bar` rc 1 (BASE 75); same for retry/cancel.
- cmd_after normalises TWICE (keys-2): boxqueue:1142 `k=$(norm_key "$1"); s=$(cmd_state "$k")` and cmd_state
  normalises again, so the FULL key `300-77-mid-end` of a green job -> `mid-end`: `state` says green but
  `after` exits 1 "no job ... (a typo?)". `batch --owner 123` chains `after PREV` with the short key
  (boxqueue:1126), so such a chain would never start.
- Verified (coordinator, .coord/verify, planted pending/ and done/ entries):
  SUBJECT `123-foo-bar` none/after 1; `300-123-foo-bar` pending/after 1; `77-mid-end` none/after 1;
  `300-77-mid-end` green/after 1. BASE: `123-foo-bar` pending/75; `77-mid-end` green/0. HOLDS.
- Live exposure today: none. Census of the real queue (ls only, 1,971 names: 1,605 done, 362 failed,
  4 pending): every OWNER is alphabetic (kit 663, main 328, ...); no short key starts with digits.
- Proposed fix (one rule, makes the comment true, makes norm_key idempotent on valid keys so the double call
  is harmless): valid_name requires OWNER to contain a non-digit (`[A-Za-z0-9_]*[A-Za-z_][A-Za-z0-9_]*`),
  stated in the header grammar line; a case in section 33 that `add --name 300-123-x` is REFUSED. Optionally
  drop the second normalisation (pass `$1` through, or have cmd_after call the state helpers on `$k` without
  re-normalising). Rejected alternative: a queue-lookup normaliser trying both readings (two mechanisms for
  one grammar fact).

### QKEY-2 (CHK-1) — maintenance (test gap) — PROPOSED FIX-NOW
Section 33's keys are `kk` / `kdep` only: no dash or dot in REST, owner `main` only. A normaliser whose REST
class drops `-` (mutant M10) or that leaves a dashed REST unstripped (M11) passes 10/10, while real keys are
mostly dashed (`200-main-k182rows-test`, `310-main-u3ba-lookdiff`). Fix: use a dashed+dotted REST and a
non-`main` owner in at least one key of the section (e.g. `150-k_1-kk.x-y`), plus QKEY-1's refusal case.

### QKEY-3 (keys-3) — doc — PROPOSED DOC
A full key with the WRONG prio is accepted and the prio ignored: `cancel 999-main-x.y-z` cancels
`200-main-x.y-z`; `state 9-4-5-6` answers for `100-4-5-6`. This follows from KEY = OWNER-REST (one job per key,
"a requeue changes PRIO, never KEY") and is the right behaviour for `after` across a reorder, but the header
line (boxqueue:20) does not say the PRIO of a full key is not checked. One clause there.

### CHK-2 (loosened regex, no `--` exclusion) — PROPOSED REJECTED
Mutant M9 survives but is behaviourally equivalent on every name `valid_name` can create (a `--` name is
refused at add); only the echoed text of an invalid key differs. Not worth a case.

## PROBED-AND-HELD
- Normaliser on alphabetic owners: 14 of 19 shapes x short/full/wrong-prio in a scratch queue correct
  (REST with dots, underscored owner `a_b`, dashed REST); the 5 failures are QKEY-1.
- Mutation (checks): pre-fix BASE 2 pass / 8 fail (section detects the original bug); identity 2/8;
  always-strip 2/8; norm removed from state 7/3, after 9/1, retry 8/2, cancel 9/1; after's `set --` dropped 9/1:
  all killed. Survivors: M9 (equivalent, CHK-2), M10/M11 (QKEY-2).
- No vacuous assertion: expected values are literals or observed via a sibling (state, the pending/ file);
  the `> /dev/null; [ $? = 77 ] && ...; [ $? = 77 ]` chain fails correctly; the --no-start jobs are run (run1)
  and asserted green.
- Siblings (D203 general form): 0 other caller-key parsers in scripts/ or .claude/skills/ (lanecheck:296 asks
  through `boxqueue state`; boxqueue_window/queuewatch read the runner's own BQ_KEY; ~25 internal key_of
  calls take runner-owned names). 0 stale "short key only" texts. The fix IS the general form (one reader).
- "Nothing else changes": the diff touches only the four caller-key entries and adds one helper; add/batch/
  runner paths unchanged.

## By-id completeness
keys-1 -> QKEY-1; keys-2 -> QKEY-1; keys-3 -> QKEY-3; keys-4 -> held (siblings); CHK-1 -> QKEY-2;
CHK-2 -> REJECTED (equivalent) and its untested-digit-owner tail -> QKEY-1.

## Lessons for the guide
- A normaliser over a grammar is tested against every shape the grammar's VALIDATOR admits, not only the
  shapes the live data holds (the census had 0 digit owners; valid_name admits them). And when callers chain
  it (after -> state), it must be idempotent on valid input.

## Verifier
Inline (coordinator): QKEY-1 by one scratch-queue call per key on SUBJECT and BASE (.coord/verify);
QKEY-2 by reading section 33 (scripts/tests/boxqueue.test:1046-1063) and the critic's mutant counts.
