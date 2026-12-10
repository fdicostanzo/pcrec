# CRITIC checks: u2c1 (r158)

## Findings

### CHECKS-1 — CONFIRMED — S3797's plant does not compile at SUBJECT: mech scores it BUILD-FAILED ANOMALY, CHARGE-UNTESTED is unmeasured
- Where: tests/mech/sabotages/S3797_charge_untested.sh (SAB_BEFORE2 anchor) vs src/ir/dfa.c:751 (new forward declaration) and :833 (idtab_intern, first planted call site, now ABOVE the definition at :1003).
- Repro: `$R/plants/S3797/build.log`: `src/ir/dfa.c:833:11: error: implicit declaration of function 'SABOTAGE_S3797_ADD_ONLY'`, make rc=2. The row's SAB_BEFORE2 anchor (`static bool subset_charge(Ctx *cx, const Dfa *d, long long n)\n`) matches only the DEFINITION (the new prototype at :751 ends in `;`), so the `#define` lands at :1003, after the planted uses at :833 and :950 (BASE had every use after the definition at :901, so the same row built there).
- Observed vs expected: run_sabotage_matrix.sh:1821-1833 -- with no SAB_EXPECT=BUILD-REFUSED a failing build prints `BUILD-FAILED ... ANOMALY`: the row measures nothing; expected DETECTED by product_check's k=26 decline row. The lane re-aimed the COUNT (4 -> 3) but not the define's anchor; its own commit line claims "REACH_ONLY 12/12 probed rows reached", so S3797 was evidently not built.
- Class coverage: CHARGE-UNTESTED (r153) now has NO working row at SUBJECT -- no other moved row plants an add-only charge.
- Fix shape: anchor SAB_BEFORE2 on the prototype line `static bool subset_charge(Ctx *cx, const Dfa *d, long long n);` (count 1), or on a line above :751. Sibling sites: grep of moved rows for a SAB_BEFORE2 that `#define`s a macro anchored on a function definition: S3797 only (see PROBED-AND-HELD).
- Severity: maintenance (a check silently off; an ANOMALY at the next mech run, not a red). Effort: one line. Blast radius: one row.
- Note: `scripts/m6read_check_sab_anchors.py` (the standing anchor tripwire) is GREEN on the review tree ("all anchors resolve", 1518 rows): it counts anchors and cannot see an ordering defect, so only the next mech run would surface this.

### CHECKS-2 — CONFIRMED — S3821's SAB_REACH is a static grep of the suite file: it prints identically on the plant, proving nothing about the raise path
- Where: tests/mech/sabotages/S3821_limit_value_ignores_raise.sh, `SAB_REACH='grep -q -- "--max-auto-dfa-elems=100000000" "$TREE/tests/codegen/run_search_pinned.sh" && echo REACH-RAISED-WITNESS'`.
- Repro: the row's REACH with TREE=subject and TREE=$R/plants/S3821/tree: `REACH-RAISED-WITNESS` on BOTH. The witness itself DOES reach the site: `pcrec -p rx --features all --max-auto-dfa-elems=100000000 --pattern '(?:[a-z]{0,8192})\z'` gives `RX_ENGINE "dfa"`/`selected` on subject and `RX_ENGINE "vm"`/`declined-nullable` + the "exceeded the work budget" note on plant:S3821 (rc 0 both: SILENT-MOVE at compile; run_search_pinned's `reverse-pass` nomove row reads it red).
- Expected: a reach probe that exercises `pcrec_limit_value`'s raise branch, e.g. compile that witness on the clean tree and require `RX_ENGINE "dfa"` (it flips on the plant). As written the probe stays green if the raise is moved out of the accessor or the witness line keeps its flag but changes route.
- Same weakness, milder: S3728's REACH (`--emit-facts ... form=one-seed`) prints on both plant and subject (the plant changes the seed, not the form); it does prove `formw` is true at the planted assignment, so it is adequate reach, not plant-sensitive.
- Severity: maintenance. Effort: one line. Blast radius: one row.

### CHECKS-3 — SUSPECTED — the new IdTab/Memo identity compare (one site for lctx, payload, gchk and both memos) has no sabotage row; a single-member plant would be largely hash-masked
- Where: src/ir/dfa.c idtab_slot (`while (j < len && e[j] == v[j])`, hash over len + every cell) and memo_slot (`m->key[i] != k || m->pid[i] != p`, hash over k ^ p*φ).
- Grep: no row under tests/mech/sabotages plants idtab_slot, memo_slot, the FNV mix or hash_slot (only S3784, unrelated minimizer). The INTERN-FAMILY refactor made this ONE compare serve three interned tables, so a defect there is the highest-blast site of the change, and S3815 plants only a read accessor (`lctx_parent`).
- Why masked: a compare plant that ignores a cell (say `j < len - 1`, or drops `pid[i] != p`) only merges two tuples when their probe sequences meet; with the hash still covering every cell and load <= 0.5, that is rare and table-size-dependent, so product_check would catch it intermittently if at all. A row must plant compare AND hash together (e.g. both ignore the last cell / the payload) to be deterministic.
- What would confirm: build one plant tree with both members planted and one with the compare only; run kit/pc.sh on each (not done: building trees is outside this lens's mandate).
- Severity: maintenance (coverage gap, pre-existing in kind for the three old tables; concentrated by the refactor). Effort: one row (two edits). Blast radius: every DFA build with a loop context or a checker product.

## PROBED-AND-HELD

Per-row table (REACH run on subject AND plant from the row's own SAB_REACH; detector witness run on the plant; 16 of 17 plants built rc=0):

| row | REACH subject / plant | detector witness on plant | verdict |
|---|---|---|---|
| S3815 | REACH / MISS (internal error "open loop that is not the ... stack top" on `(?:(?:a*)*)*b`) | same compile LOUD; harness corpus has `(?:(?:(?:(?:a*)*)*)*)*`, k18_deep_nesting.rxt et al. | LOUD, held |
| S3816 | POP (static) | kit/pc.sh plant: 116 pass / 113 FAIL; `a(?=bc)b?` search/match-here/retry FAIL | LOUD, held |
| S3817 | none (S1307's detector) | `a*`, `b*\|ab`: rc 0, retry machine accepts at start (`rx_retry_accepts` returns 1), bytes identical to plant:S1307 | SILENT-MOVE at compile, findall reads it; held |
| S3818 | REACH / MISS (internal error "product build kind reached a build that opened no checker product" on `a+b`) | every DFA compile LOUD | LOUD, held |
| S3819 | POP | pc: 300/9 FAIL incl. `(?<!ab)c reverse` | LOUD, held |
| S3820 | REACH / MISS (`RX_DFA_SCAN_EDGE "none"` on `\b\w+\b`, scan2 table gone) | rc 0; scanedge census reads the stamp | SILENT-MOVE, census-detected; held |
| S3821 | REACH / REACH (static grep) | witness moves dfa -> vm | SILENT-MOVE, detected; REACH weak (CHECKS-2) |
| S3822 | REACH / MISS (internal error naming PCREC_MAX_AUTO_DFA_ELEMS on `a+b`) | every auto DFA compile LOUD | LOUD, held |
| S189 | none | `a\|ab`: rc 0, search form moves (SCAN cover -> unanchored, START attempt-start -> landing) | SILENT-MOVE, anchdiff; held |
| S1307 | none | as S3817 | SILENT-MOVE, findall; held |
| S3728 | REACH / REACH (form unchanged by design) | `\B$`: seed_state refs 2 -> 3; `gcc -Wall -Wextra -Werror` on the plant's rx.c: `unused variable 'rx_reverse_seed_state'` rc 2; subject rc 0. endmark runs harness (default -Werror GENCFLAGS) over b3_rows.rxt, which holds `\B$` (line 31) | LOUD at the harness compile; held |
| S3783 | POP | pc: 196/113 FAIL incl. 5 `a(?=bc)b?` lines | LOUD, held |
| S3786 | POP | pc: 269/40 FAIL incl. `(?<=ab)c search` | LOUD, held |
| S3788 | POP | pc: 307/2 FAIL: `(?=ab)\|a retry` (the POP witness) + one more | LOUD, narrow (2 cases), held |
| S3792 | POP | pc: 1/51 FAIL, "build-site row 'retry' has a decline (`next`) iff it is optional" | LOUD, held |
| S3797 | POP | plant does not build | CHECKS-1 |
| S3801 | POP | pc: 303/6 FAIL incl. `(?<!ab)c reverse` | LOUD, held |

- Subject control: kit/pc.sh subject 309 PASS / 0 FAIL / 49 notes.
- Re-aimed rows keep their class: S189/S3792 same build-site row (new LIM_* columns), S1307 same reader (now via acc_admit[].zero_after), S3783 same ADMIT cell, S3786 same statement moved into step_prod, S3788 same value moved into build_kinds' notempty column, S3801 same read via pay_dist. S3728's old class (by-name AXIS D lookup) no longer exists in code (`DFA_CAND_NAMED`/`dfa_cand_named`/`dfa_seeds[` positional reads: 0 hits outside the table definition at emit_dfa.c:6640); the row now guards its replacement (the formw selection fact). S3797's class: see CHECKS-1.
- Anchor drift beyond the moved rows: every row targeting dfa.c, dfamemo.c, emit_dfa.c, compile.c, internal.h compared anchor counts BASE vs SUBJECT: only the 15 moved rows differ (and S3797 4 -> 3); no unmoved row lost or gained a site. No row was deleted or renamed (git diff --diff-filter=DR empty).
- Macro-defining rows on touched files (sibling of CHECKS-1): grep of all rows for `#define SAB*` in an AFTER: S3797 only.
- m6read_check_sab_anchors.py on the review tree (it derives its root from its own path): rc 0, 1518 rows / 1584 anchor sites resolve; 81 runner plants apply.
- (b) limit accessor DELETION shapes, mutated copies only ($R/checks/tmp/lim): (1) deleting `READ(PCREC_ANCHORED_MAX_STATES, ...)` compiles clean under -Wall -Wextra (a missing designated initializer is silent) but the row's `declared` is then false and `pcrec_limit_value` refuses with the internal error at the first read; match-here is built on every DFA artifact (`a+b`, `abc`, `a|ab` traces all show site=match-here), so the harness corpus goes red at once: caught. An undeclared NEW row read by ID takes the same refusal on first execution: caught wherever a test reaches it. (2) Swapping a raisable row's offset (AUTO reading max_subset_elems) compiles clean and passes the agreement check: not a deletion, but only run_search_pinned's raised witness (S3821's) would see it. (3) Hash-masked pair: no row plants IdTab/Memo compare or hash at all (CHECKS-3).
- Compiles spent: ~40 (17 REACH pairs, 9 product_check runs, ~14 witness compiles/traces).

## End

CRITIC COMPLETE
