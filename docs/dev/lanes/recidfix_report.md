# recidfix (2026-12-04) — triage of cloud recidentity run 47463760433: STOPPED at the third-patch rule

## Premise test
Run 47463760433 (sha f183e9023, name land1204-recid) VERDICT RED, shard 1/1 rc=2. The only FAIL lines, on each of the
four axes (default, vm, noprefilter, nocaptures):
`(A) the base 8f1cdbe10 REFUSED 10 pattern(s) this build accepts, so the region comparison did not cover them (the base is post-module: a refusal is a grammar the base predates, and the pin has to move past it)`
then `make: *** [Makefile:1312: test-recursion-identity] Error 2`. No (B) FAIL, no "(A) N call-free patterns emit a DIFFERENT
PROGRAM REGION" FAIL: the FILEPIN re-pin (e716b870a) is right and the step-1 stack moved no call-free program region.

## Diagnosis
A stale ABASEPIN, not a mover. 8f1cdbe10 is vlbbuild's lane self-pin (2026-12-01) and predates vlbfix2 ef797d927
(zero-count-accept: a {0} section is width 0 inside a lookbehind), which flips 10 call-free corpus patterns from refused to
compiled (the same 10 the suitefix FILEPIN comment names). run_recursion_identity.sh:2013 hard-fails a base refusal. The
landing left ABASEPIN alone on the premise "(A) 0 differing"; that premise held for differing, not for base-refused.
Candidate right value: 354daf172 (on main; contains ef797d927 and L2 4084ac6ef, L2's program region unchanged per the
suitefix note). NOT verified by a run.

## Defect class
Pin-follows-the-wrong-event. (A) needs a ruled MAIN commit that accepts everything the subject accepts; the pin was moved to a
lane self-pin and left, so any later grammar-widening commit makes it stale (ABASEPIN: b2d73b6b1 -> 60e2078b8 -> 8f1cdbe10,
both moves 2026-12-01, each a lane's own last commit; a re-pin now is the third in 14 days). Rule broken: the gate's own header
(:35-39, :1268-1272) says ABASEPIN is a ruled MAIN commit moved when a landing moves a program region; the landing/self-pin
workflow only audits FILEPIN. Sibling count: 10 FILEPIN edits in 14 days (git log -G'^FILEPIN='); 2 ABASEPIN edits.
Class-level fix shape: a landing checklist/check that re-derives "does ABASEPIN accept every corpus pattern the subject
accepts" (the (A) refusal count at 0) as part of any landing that flips a refusal, and ABASEPIN only ever set to a main
commit, never a lane self-pin.

## Fix
APPLIED per R-1 (main ruled the third-patch rule targets allowlist accretion): ABASEPIN 8f1cdbe10 -> 354daf172 with history clause. Original stop note: Brief's STOP rule: before a third patch to the same pin in 14 days, stop and report the scope defect. The
proposed patch is one line: ABASEPIN default 8f1cdbe10 -> 354daf172 (and its comment), then cloud rerun. Needs the manager's
ruling on that, and on whether to add the class-level check above. Nothing committed to the gate.

## Cloud runs
land1204-recid2, dispatched at the head sha below; ls-remote proof below.

## STATE AT HANDOFF
OWED: none
Branch lane/recidfix at 9f26261df plus this report only. Last ruling applied: none (rulings file empty).

Proof: git ls-remote origin refs/heads/cloud/main/*/land1204-recid2*: b4559a1fed816e7ab9fa317d76e63e882de76a3f refs/heads/cloud/main/recidentity/land1204-recid2 (dispatched at b4559a1fe).
