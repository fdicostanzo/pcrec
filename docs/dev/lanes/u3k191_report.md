# u3k191 report: the byte/utf8 REQ_RUN divergence on a DFA-hosted lookbehind

STATE: stopped (premise failed; brief's STOP RULE). No code, no K191 entry, no sabotage row.

## Cause

The premise holds as an observation and fails as a diagnosis. Built at 57eb1ab73 (lane/u3red tip),
`(?:cat|bat)(?<=[cb]at|a{1,3}t)s` reproduces the brief's four-line probe exactly: byte default
`RX_REQ_RUN "62617473@0/feffffff"`, DFA, `rx_mf1_ofsskip__body` emitted; utf8 default `@3`, DFA, no
ofsskip body; under `-fno-long-lookaround-dfa` both read `@3` (vm).

No lookbehind width or run-offset derivation consults the encoding. The whole difference is the
BYTE-ONLY default byte-rate prior, which the spec states: findings.md §2¶7 says the default analysis
"serves byte-rate when byte", so "under `-e utf8` the `byte-rate` answer is NONE". The two artifacts announce
it: `RX_FINDINGS "byte-rate=default:1822fb973b95a4da"` under byte and `"byte-rate=none"` under utf8. The
run (`[bc]ats` at K 0) is the same on both encodings. Only the scan member the kit's run decision picks
differs: byte's least mass is the `[bc]` position at 0, and utf8 has no rates, so the tie goes to the
rightmost exact position, 3 (findings.md §4's PICK row, tuning.md §2.28¶5). The ofsskip body follows that pick.

Three controls:
1. Same byte-rate on both encodings (`--analysis weblog`, both stamp `byte-rate=weblog:6b85ed6b33993164`):
   both read `@3` and neither emits an ofsskip body. The divergence goes away when the prior is the same.
2. The lookbehind-free twin `(?:cat|bat)s` already diverges the same way, on main (301f6dc5d's build) and on
   this branch: byte `@0` with 2 `ofsskip__body` lines, utf8 `@3` with 0. `xx(?:cat|bat)s`: byte `@1`, utf8 `@5`.
3. Main's byte VM artifact for the lookbehind pattern also carries `byte-rate=default`, but there `@3` comes from
   a different reader (match_api.md §6.3.7¶7 table row 1, the pre-check's run part, rather than the DFA cover
   site). So on main the two encodings agreed only because the pattern was VM-routed.

The flip did not introduce an encoding-keyed derivation. It moved this pattern onto the plain DFA route,
where it behaves exactly as its lookbehind-free twin always has.

## Defect class

No compiler defect, because the difference is one the spec declares. The defect is a CHECK coverage gap in
tests/codegen/run_encoding_checks.sh DD12a(i). Its "prior-keyed" admission (`prior_form`, block (iv)
[silentred]) declares the byte-only prior's selections by stamp in three shapes:
- run-pinned/memchr versus offset-set;
- handoff versus a start-byte form;
- [RUN-POS-SET] stage 3: the same run-pinned form with only the `*` pin moved.

It has no row for a fourth shape: the same `cover` scan where only REQ_RUN's `@` moves, with the kit's
ofsskip body on the byte side. That is the same class as the [l3chk] `#UNDECLARED` rows
(`(?<=a)(b)\1x`, `(?i)(?<=ab)(b)\1x`: "run pick breaks a TIE on the byte-rate prior, which is BYTE-ONLY").
`(?:cat|bat)s` never tripped the check because it is not among the corpus blocks DD12a(i) compiles. The
lookbehind pattern is, and the flip moved it into the shape.

The K50 manifest row (tests/codegen/manifests/k50_gate_refinement.txt, the [alttri2] block) is STALE for a
real reason: the pattern no longer differs in the K50 gate's table data. It now differs in the prior's pick.

## Fix

Not applied. Each possible fix needs a ruling I do not have:
- (A, recommended) Re-derive the K50 row away (remove it from [alttri2] with a dated note), and add the
  fourth shape to `prior_form` as a counted, floored, declared-by-stamp admission. A pair would qualify when
  both sides take the same DFA_SCAN/DFA_PREFILTER form, FINDINGS says byte has a prior and utf8 none, REQ_RUN's
  bytes and mask are equal, only `@` differs, and the extra text is the kit's ofsskip block keyed on that pick.
  This "declares the difference benign", which the manager's 2026-12-14 ruling rules out. That ruling rests on
  the premise this lane found false.
- (B) List the pattern as `#UNDECLARED` beside the [l3chk] rows. This is the smaller change and the
  precedent, but it is an exception list rather than a class.
- (C) Make the compiler agree across encodings, for example by having utf8 read the default prior's ASCII rows.
  That is a findings-design change (findings.md §2¶7, D123-4), far outside "the width/offset derivation
  class", and it would also move `(?:cat|bat)s` and every prior-keyed pair the check already declares.

## Siblings

No compiler-side siblings, since no encoding-keyed width derivation exists to count. On the check side, the
same-prior class has three admissions in `prior_form`, the [l3chk] one-sided-run bucket, and 2 `#UNDECLARED`
rows. The red log reports 11 prior-keyed prefilter-form pairs in its 250-block slice. The same log's other
STRICT FINDINGs (`ab|abc|ad`, `(?:ab\b|ad\b)`, `\b`, `\B`, `(?<=a)(b)\1x`, `(?i)(?<=ab)(b)\1x`) were not
examined. They are outside this brief.

## Checks run

- `make -j16` in the worktree: rc 0 (log $PCREC_TMPDIR/scratch/u3k191/build.log).
- Premise probe, `build/pcrec --features all -e {byte,utf8} [-fno-long-lookaround-dfa] -p rx --emit-facts`:
  @0/@3/@3/@3, reproduced.
- Control 1 (`--analysis weblog`, both encodings): @3/@3, no ofsskip body.
- Control 2 (`(?:cat|bat)s`, `xx(?:cat|bat)s` on main's build and this branch): the same encoding divergence
  exists without the lookbehind.
- Read the red log (.boxqueue/failed/20261214T022837...-main-u3fix-test/job.log) DD12a lines and
  run_encoding_checks.sh's `prior_form`.
- Not run: test-encoding-checks, or any stage (nothing changed).

## Owed runs

None.

## STATE AT HANDOFF

Stopped on the STOP RULE ("a premise fails"). Last ruling applied: none (u3k191_rulings.md was empty when
read just before this report). Branch lane/u3k191 carries only this report and its history line. No
docs/dev/known_issues.md entry was filed: K191 as briefed ("encoding-keyed width derivation") does not exist.
The manager's choice is A, B or C above. A fresh lane can apply A or B from this report alone.
