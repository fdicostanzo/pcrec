# r233 tdfau2 verify (coordinator inline; every CONFIRMED finding is a quote claim or a one-call repro)

## CHECK-1  HOLDS
Re-ran independently: drv.c (check/v1drv/drv.c) linked against `-p rx --features all '(x){0}(?:|a)'` from base, subject, plant:V1, subject "aa".
base/subject: next_n [0,0 -1,-1] [0,1 -1,-1] [1,1 -1,-1] [1,2 -1,-1]; plant:V1: [0,1 1229782938247303441,...] and [1,2 1229...] (caps[1] unwritten on the retry successes).
Nets run on plant:V1 by the coordinator (in the plant tree): tests/findall/run_findall_tests.sh -> PASS (rc 0, 200 ok); tests/codegen/run_nomatch_caps.sh -> 7/7 PASS (rc 0, 43 DFA dead-group artifacts driven). `grep -cE '\{0\}|DEFINE' tests/findall/cells.tsv` = 0.
NOT run: the .rxt corpus harness, the mech matrix (no row plants it). So: undetected by both suites that drive the relevant entries.

## CHECK-3  HOLDS
`pc.sh subject -- --features all -p rx --no-captures -fno-start-pinned -o np.c --pattern 'a*'`: RX_DFA_START "reverse-pass"; the S221 reach grep count = 1 (the retry writer's line).

## CHECK-4  HOLDS
plant:S510 `-p rx --features all --pattern 'ab'` emits rc 0; `gcc -c` fails: rx.c:151:22 error: 'subject' undeclared.

## EMIT-1 / CONF-3  HOLDS
grep `dfa_select\b` (lowercase) at SUBJECT: src/dump/axes_dump.c:7, src/core/internal.h:9670, docs/spec/registry.md §6¶4.

## CONF-1  HOLDS
S190 lines 46-48 (moved verbatim to emit_comb.c) and 51-58 (anchor carries the preceding line) beside SAB_FILE=src/gen/emit_dfa.c and a one-printf SAB_BEFORE.

## EMIT-4 / CONF-2  PARTLY
`DFA_SELECT(` has SIX call sites (6785, 14224, 14514-14517) over FIVE arrays (dfa_reprs twice). "six lists" (architecture.md row 19) is false; "six axes" is arguable (six walks). CONF-2's "exactly five call sites" is wrong; EMIT-4's count is right.

## STRUCT-4  HOLDS (by quote)
emit_dfa.c GUARD_EACH arm prints its own `A[0][0] = (ptrdiff_t)%s; A[0][1] = (ptrdiff_t)%s;` one-liner; GUARD_FILL/BLOCK use emit_group0_lines. Two spellings of the group-0 write inside the one writer.

## STRUCT-6(b)  REFUTED as a code defect, kept as a DOC nit
The comment names `fit.chosen == ENGM_DFA`; the code tests `cand_finish_of(cx) == CAND_ROUTE_VM`. CONF's PROBED-AND-HELD reads cand_finish_of (emit_dfa.c:4105-4107) as that fact; the sentence is true by indirection, but names a predicate the reader cannot find at the site.

## Sweeps (coordinator, the U2 gate re-run)
emit_sweep.py --ref-bin BASE --bin SUBJECT --tree review-tree --jobs 3 --no-self-check: plain DONE rc=0, every stream movers=0 asymmetric=0 (argv 8088, composition 488/39 producing, dumps 7); --extra=-fcomments --no-differ-floor DONE rc=0, every stream movers=0. Self-check skipped (BASE vs BASE) to save time.
VERIFY COMPLETE
