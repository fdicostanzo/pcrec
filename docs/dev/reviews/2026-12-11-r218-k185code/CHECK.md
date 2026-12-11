# CHECK findings — r218 k185code

## Findings
### CHECK-1 (maintenance, CONFIRMED) run_recursion_identity.sh FILEPIN b8e566f6d is unreachable and is not the subject's src
FILEPIN (tests/codegen/run_recursion_identity.sh:1261) names b8e566f6d, a commit on the pre-rebase base 537d1af22. `git branch -a --contains b8e566f6d` and `git for-each-ref --contains b8e566f6d` print nothing: no ref reaches it (gc-able; the gate's rev-parse then goes bad, line 1346). It is also not the subject's src state: `git diff --stat b8e566f6d 0377f0d38 -- src lib cli` = emit_dfa.c 38+/25- (u3bbcol's cand_row_declined etc.), whereas the rebased twin 73ec856f7 has an EMPTY src diff against SUBJECT and is on lane/k185. Expected pin: 73ec856f7 (or the landing merge). Gate (B) at SUBJECT compares against a tree that differs from it by u3bbcol's refactor, so its "same" figure is only as good as that refactor being emit-neutral. Effort: one-line re-pin. Blast: the (B) identity gate (make test-codegen) only.

### CHECK-2 (design, CONFIRMED) opt_werror manifest has no floor: deleting witnesses stays green
Plant: manifest with the `(?<=ab)c+` line deleted -> rc=0, "3 passed" ("2 witnesses x 4 arms ... compile clean"). Only an EMPTY manifest fails (run_opt_werror.sh:40, K35). The three witnesses are the whole guard for a 15-of-225 population; nothing pins the count or names, so a quiet shrink to one witness passes. Minimum: a floor (e.g. >=3) or the three patterns named in the script. Invented non-reaching line `abc`: correctly FAIL (reach check, rc=1). Empty / blank-only manifest: correctly FAIL rc=1.

### CHECK-3 (design, CONFIRMED) a non-GNU CC passes with the label "(clang)"
`CC=clang bash run_opt_werror.sh` -> rc=0, "PASS: ... compile clean ... (clang)", 0 failures. -Warray-bounds at -O2 is gcc's; the header says so but the check does not refuse or SKIP loudly, so a box whose cc_resolve yields clang gets a green that cannot see K185. Suggest: require `$CC --version` to say gcc, else SKIP loudly (like PC-3).

### CHECK-4 (design, CONFIRMED) a refused arm is only fatal when ALL patterns in the arm are refused
Wrapper harness exiting 3 whenever `-e utf8` is passed: sweep prints "arm utf8: emitted 0 ... (K35)" and rc=2 -> FAIL (good). But refusal of SOME witnesses on the byte/utf8/product-utf8 arms (emit timeout, crash) is just counted "refused N" and rc stays 0 with the arm-count line still 4; only product-byte is protected by the reach pass. Suggest: in this script (manifest known good) any refusal is a FAIL. Low risk today (all 12 emit).

### CHECK-5 (doc, SUSPECTED) reach check covers product-byte only
Step 1 greps only the product-byte artifact for the seeded entry; the utf8 arms and the default-route arms are compiled but not reach-checked (the base run shows product-utf8 failing 2/3, so the (?<=(?s).{3})x witness does not even reach red in product-utf8). Acceptable (the unfixed site is shared) but unstated.

## PROBED-AND-HELD
- run_opt_werror.sh on SUBJECT: rc=0, 4 passed (3 reach + 1 compile), 2.2 s, 12 distinct artifacts = 3 patterns x 4 arms (arms are genuinely distinct artifacts). On BASE harness (PCREC_HARNESS=base/build/pcrec-harness): rc=1, FAIL on 3 of 3 product-byte and 2 of 3 product-utf8 at both -O2 and -O3 (array subscript 65535 -Werror=array-bounds); byte/utf8 arms clean; reach lines PASS on both trees (as intended). Parallelism: PROCS default 4, thread pool for emit and compile, fine for 24 compiles.
- Invented non-reaching witness: FAIL (rc=1). Empty and blank-only manifest: FAIL (K35). Arm that emits nothing: rc=2 -> FAIL. Dead gcc timeout reports TIMEOUT -> FAIL. Placement: in make test-codegen only (Makefile:771), not in `make`, so R5-Q1 holds. Registered: Makefile, san_excluded.txt (OWN-TIER row), tests/codegen CLAUDE.md/NOTES.md; the other lists that name run_skip_pins (run_sabotage_matrix.sh) are runner-specific, no analog needed.
- scripts/m6read_check_sab_anchors.py: 1708 sabotages / 1787 anchor sites, all resolve, runner plants 89 apply, rc=0. BEFORE count at SUBJECT src/gen/emit_dfa.c: S227 = 1, S4002 = 1 (SAB_COUNT=1 each).
- S227: SAB_REACH prints REACH-SEEDED-HEAD-ENTRY-PRESENT on unplanted SUBJECT build, absent on plant (the plant removes the grepped text). Answer witness foo\B on xfoofoox (--features all -fno-start-width --memfn=no-window-search): SUBJECT match 1 4; plant:S227 nomatch; oracle (1,4)(4,7): red on plant. Census grep (`if (rx_reverse_is_stop(reverse_state)) goto ...`): count 1 on subject, 0 on plant: red.
- S4002: start_readers_check.py <tree>: SUBJECT all PASS; plant tree FAIL `column reads 0 (want 1: -)`; SAB_REACH_POP line (colreads[.]append[(]f[)] min 1) matches at start_readers_check.py:189 on the unplanted tree.
- Population reached: 3 witnesses x 4 arms x 2 levels = 24 compiles per run, 6 extra tampered runs; total well under budget.

## End
CRITIC COMPLETE
