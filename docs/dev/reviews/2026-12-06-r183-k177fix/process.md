# r183 k177 — process log (coordinator)
- 13:57 freeze: SUBJECT e9e9ec5ee, BASE 390c57f49 (lane parent = merge-base), main/rulings at 0df3a79eb. Review tree worktrees/crit-k177 built unlocked (nice -j2); BASE, ASan(+POISON) subject pcrec, plants S4390/S238 built in the round dir (~5 min total, parallel). Plant edits applied with exact SAB_COUNT (1, 7); REACH checked planted vs unplanted: both discriminate.
- Kit: pc/stamps/cmp/ans/oracle (libpcre2 10.46 C oracle) + HARNESS=1 switch for --harness=product. Caps are raise-only, so the boundary is walked by pattern growth or raising a cap (stated in COMMON).
- Coordinator identity sample: 400 corpus patterns, kit/cmp, NO --features flag: 131 SAME, 269 both refused (feature gates) — weak; the predicate critic's 100-pattern sample WITH --features all (94 SAME, 6 both-rc1) is the better one. Lesson: identity samples pass --features all.
- Critics (all launched 13:59, background, unnamed): predicate (opus) file complete 14:11; contract (opus) 14:13; memchk (sonnet) 14:09. All three final replies undeliverable (expected); files complete with CRITIC COMPLETE. No resends or nudges.
- Verified inline (no verifier agent; every CONFIRMED is a one-call repro): PRED-1 (N=13 plain VM 25,086 B vs N=14 collapsed hybrid 31,182 B) HOLDS; CON-3 (frames give-up vs libpcre2 match 0 2 / 0 3; DFA control with cap raised 2/2; BASE refused; BASE --engine=vm gives the same give-up) HOLDS; CON-1 (BASE quotes DFA 1,085,626 B total, SUBJECT quotes VM 832,928 B code) HOLDS; CHK-1 (string only in S4390) HOLDS.
- Overlaps: CON-4 = PRED-2 (one root, emit-ir reason); CON-1 = CHK-3 (both-over refusal figures).
- Blinding: no leak noticed; critics cited no lane file except memchk noting S4390's SAB_DOC_FIGURE path (in the subject's own text).
- Draft written 14:20 (~23 min after freeze).

## Process observations
- Three narrow critics finished in 10-14 min with no tool-building: the shared kit with a HARNESS switch covered the product lever without per-critic setup.
- The memchk critic's findings file carried a spec LINE cite (a spec file:line cite), which the pre-commit hook rejects; the copy under docs/dev/reviews was edited to the § form.
## Proposed changes
- COMMON template: "cite spec by §, never file:line, in findings (the review copy is committed)". Motivation: memchk CHK-1.
- Skill §6/identity: a coordinator identity sample over corpus `pattern` lines passes `--features all` (269 of 400 were both-refused without it).
## Framework notes
- A size-row fix round fits LIGHT-to-STANDARD with three critics; inline verification sufficed because every CONFIRMED finding was a single kit call.
