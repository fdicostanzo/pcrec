# k179fix: the NFA state cap declines to the VM under --engine=auto (K179)

## Summary

K179 is fixed on branch lane/k179fix. Before the fix, under `--engine=auto`, a pattern whose NFA crossed `PCREC_MAX_NFA_STATES` (131,072) was refused, although the VM does not build that NFA and compiles it. The K179 repro `(?:(?:(?:(?:(?:(?:a|b){41}){41}){41}){41}){41}){41}` now compiles under auto, stamped `ENGINE_SEL "overflowed-dfa"`, `ENGINE_WHY "dfa overflowed: >131072 NFA states at pattern offset 0"`. `--engine=dfa` and `-fprefilter` still refuse with the NFA text.

The STOP RULE's general-form question: the NFA cap does NOT fire inside the size ladder. `nst` (src/ir/nfa.c) raises it with a bare `pcrec_ctx_fail`, which arrives at `fit_walk` as label `other` (neither `dfa_overflowed` nor `size_cap_refused`). The general form is the OVERFLOW label, not a size row: the NFA exists only for the DFA (as the engine or as the VM prefilter), so the crossing is the same fact `dfa_decline`'s mandatory arm already labels. I did not add a row (a second row beside `sel1-collapse`/`sel1-drop` would be a parallel mechanism): the crossing now writes [SEL-1]'s overflow record and the existing overflow rows decline it. This is a place K177 did not have to touch, and it is smaller than the brief expected; I proceeded rather than stop because it is the same table and no new mechanism.

## Change

- src/ir/nfa.c: `cx_note_nfa_overflow` (new, 6 lines) sets `dfa_overflowed` and writes `dfa_overflow_why` = "dfa overflowed: >N NFA states", called by `nst` just before its existing refusal. The refusal text is unchanged. Added `#include <stdio.h>`.
- Eligibility is the overflow rows' own (`fit_sel1_eligible`): `--engine=dfa`, a forced `-fprefilter` and an island route still refuse; `--size-cap=refuse` does not apply (overflow rows are not size rows), exactly as for a DFA state cap.
- Sequence on `a{0,65535}b`: `sel1-collapse@overflow > sel1-drop@overflow` (the count-collapsed prefilter's NFA is still over the cap, then the prefilter is dropped; one wasted attempt, existing row semantics).
- Siblings: `git grep -n "pcrec_ctx_fail" src/ir/nfa.c` has other fails, none a cap. Every NFA build site (`grep -n pcrec_build_nfa src`: compile.c x4, dfamemo.c, lmwalk.c) shares `nst`, so the revend/landmark/checker NFAs are labelled too; they refused before and now decline like any overflow.
- No abi event: no artifact that compiled before changes (the cap is crossed only on a refusal).
- Stale tests re-aimed: tests/resource/run_resource_tests.sh (`a{0,65535}` NFA check now `--engine=dfa`, comment corrected); tests/growth/run_growth.py (a stability cell whose limit is PCREC_MAX_NFA_STATES forces the DFA engine; run: `--only spine` 209 passed, 0 failed, 5 known-red K148 as on main); tests/size/size_term.rxt comment.

## Spec

- limits.md §3.3.3¶1: NFA cap joins the auto-overflow list; the false "no fallback engine" premise now names only `PCREC_MAX_VM_NODES`; states the record text and that a VM also over a cap is refused with the VM's text.
- match_api.md §6.3.3¶2: the NFA overflow text beside the state-cap example. tuning.md §2.11¶3: NFA state count in the cap list and the `">N NFA states"` text. pattern_language.md §5.6¶3: `a{0,65535}` under auto.
- known_issues.md K179 marked FIXED.

## Tests

- tests/size/size_decline_nfa.rxt: 6 answer cells for `a{0,65535}b`, libpcre2 10.46 verified through its C API (ctypes); harness 6/0.
- tests/codegen/run_fallback_table.sh (176/0): `seq-nfaovf` (the sequence and `dd=1`), `seq-nfadfa` (`--engine=dfa`: refuse@overflow), `seq-nfapf` (`--engine=vm -fprefilter`: refuse@overflow), `fwhy seq-nfaovf` (the ENGINE_WHY text), `att-nfaovf`, and `nfaboth`: a 40,000-word alternation (an .rxt, over one argv) over BOTH the NFA and the VM node cap refuses with "VM exceeds 131072 emitted nodes", never the NFA text. The ladder-order witness is the K177 `seq-declboth` (the size-side decline then handoff/islands); this fix adds no size row, so no new order exists. Give-up witness: none new (the VM artifact is the ordinary VM; K177's `gu frames` block covers the class).
- Probes: `--engine=vm` and auto agree on the repro; `a{0,65535}`, `(?:ab){2,5}` compile under auto.

## Plants

- S4410 (nfa.c: `dfa_overflowed = false`; detector fallbacktable seq-nfaovf/att-nfaovf; REACH 1 expected: the NFA ENGINE_WHY on the unplanted tree).
- S4411 (record text reads "states" not "NFA states"; detector `fwhy seq-nfaovf`).
- Both field-validated with VALIDATE_ONLY (3 definitions valid with S4390). Plant runs OWED: queue job 662-k179fix-mech (key k179fix-mech), `S4410 S4411 S4390`.

## Identity

- The NFA cap fires only on a refusal; a pattern that compiled on main never reaches the new code, so no compiled artifact can move. Expected movers: patterns main refuses on `NFA exceeds` under auto, now VM artifacts; the registry/axes dumps are untouched (no table row).
- OWED: emit_sweep vs main 37f47e4aa, queue job 663-k179fix-ident; movers to /var/tmp/pcrec-pcrec/scratch/k179fix/ident/movers.tsv. Any mover that compiled on main is a STOP (abi event not covered by the go). Classify the movers against main's refusals there.
- OWED: 660-k179fix-pins (regen_pins; commits its diff), 661-k179fix-test (make test, after pins; expect stale tests beyond the three re-aimed here, e.g. tests/axes run_axes.sh's NFA-substring entries, which I read but could not run: `-fprefilter` and `--engine=dfa` still refuse, so they should hold).
- Passed so far: make (clean), test-fallback-table 176/0, size_decline_nfa.rxt 6/0, growth spine 209/0.

## STATE AT HANDOFF

STATE: delivered, validation OWED: keys 660-k179fix-pins, 661-k179fix-test, 662-k179fix-mech, 663-k179fix-ident (scratch jobs in /var/tmp/pcrec-pcrec/scratch/k179fix/jobs). The REACH_ONLY matrix was not requested (no row added). Rulings file: empty at every read, no R-n applied. No `make strict` run yet (the nfa.c edit built warning-free under `make`).
