# land1205c report

## Merges
`git merge --no-ff lane/u2e2b6fix` (03f749aaf) into lane/land1205c (cut from main e1554cf8e): clean, NO conflicts (not even FILEPIN: main's land1205b re-pin merged without a hunk clash); merge commit e5133ca53. Premise: `log lane/u2e2b6fix..main` showed the land1205b merge (250287db0) plus its re-pin/report and docs only. First commit after the merge: 9cf2e218e, r175b CHECKS-A: S4251's header red list replaced by the actual reds of a KEEP=1 plant run at e5133ca53 (`tests/mech/run_sabotage_matrix.sh S4251`: prodemit 16 FAIL lines, 14 distinct, incl. `(?<!ab)c*\z`; log in scratch).

## Pins
- abi 113 unchanged (src/gen/emit_dfa.c:55).
- FILEPIN 250287db0 -> e5133ca53 (the merge; src/lib/cli/memfn/shared tree identical to my head: `git diff e5133ca53 HEAD -- src lib cli memfn shared` is empty, 0 bytes).
- ABASEPIN stays 354daf172: the step deleted lever-only code (`product-unemitted`, the second lever) and added plants/pins; the branch reports byte-identical default emitted bytes. The cloud recid run is the verdict.

## Local gates
Niced, -j2, logs under /var/tmp/pcrec-pcrec/scratch/land1205c/. make rc 0; make strict rc 0; test-codegen 0; test-lookaround 0; test-core 0; test-rxtsource 0; test-startset 0; test-memfn-arch 0; test-compound 0; `make -s test-plan-lint` 0 (passed 2, failed 0); `PCREC=build/pcrec-harness LOOK_FLAGS=--harness=product bash tests/lookaround/run_lookaround_diff.sh` rc 0 (checks passed 13, failed 0). No `*** [test-` lines in any log.

## Cloud runs
Dispatched at the head sha named below: kinds test, recidentity, mech. Verdicts owed via monread main. Last ruling applied: R-1 (the cloud axes run on lane/u2e2b6fix went RED; lane u2e2b6axtri triages; its fix, if any, merges on top of this branch; I did not wait).

## STATE AT HANDOFF
Branch lane/land1205c committed. Last ruling applied: R-1.
OWED: none (box); cloud verdicts owed via monread main.
Cloud runs dispatched at 3ed09f627 (each cloudrun DONE rc=0); proof, `git ls-remote origin 'refs/heads/cloud/main/*/land1205c*'`:
3ed09f627426d005ac566573866be8c45d81de21 refs/heads/cloud/main/mech/land1205c-mech
3ed09f627426d005ac566573866be8c45d81de21 refs/heads/cloud/main/recidentity/land1205c-recid
3ed09f627426d005ac566573866be8c45d81de21 refs/heads/cloud/main/test/land1205c-test
(The head is the commit that carries this report; the report commit itself is the pushed sha, a later report-only edit is docs.)
