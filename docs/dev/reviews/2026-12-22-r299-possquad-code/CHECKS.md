# CHECKS

Method: my own replay (R/CHECKS/sw.py, go.py, wit*.py, s4974.py, steps*.sh; outputs quoted here), one process under kit.sh. Each planted compiler was compared with SUBJECT on the C text (so marks and arm stamps count) of every pattern of the checks' populations: k206.rxt 3, k210.rxt 6, k93.rxt 25, possessify.rxt 177, patterns.txt 155, calls.txt 23, arms_*.txt 116, arms_manifest.tsv 38, section 11's 13 synthetic, section 12's 2. All with `--engine=vm --features all`. Where text moved, both artifacts were compiled and run on the .rxt cases or on all short subjects over the pattern's letters. "possdiff" for S4972/S4974 was replayed with each file's exact flags. No suite was run.
41 own plants were built with relink.sh; sources are R/CHECKS/src/<name>.c, trees R/variants/<name>.

## Findings

### CHECKS-1 CONFIRMED: S4974 names a suite that never runs its detector, so the row would score UNDETECTED; S4972 has the same wrong pointer (severity: maintenance; effort: small; blast radius: 2 mech rows; tests/mech/sabotages/S4974_poss_literal_does_not_cut_dep.sh, S4972_*.sh `SAB_SUITES='possdiff'`)
- Input: both headers say "run_possessify_tests.sh section 12 reads the stamp". The `possdiff` arm runs only tests/possessify/run_possdiff.sh (tests/mech/run_sabotage_matrix.sh:2942-2955). `grep run_possessify_tests tests/mech/run_sabotage_matrix.sh` has no hit: no mech arm runs that script. Only the Makefile (line 1016) does.
- Command: `kit.sh run -- python3 -I R/CHECKS/s4974.py` (both builds of every pattern file with its own flags, and the manifest under both deny flags; 1,480 configurations over the two plants).
- Observed: S4974 moved 0 outputs of the arm's whole population. The arm stays green and the row, `SAB_EXPECT=DETECTED`, fails. S4972 moved 1 pattern, manifest row `mover/bench/wild-logparse-syslogbase-expanded` (arm stamp 0x3 -> 0x1, the manifest pins 3), so S4972 is DETECTED, but by that row, not by the check it names.
- Expected: the arm runs the check named. Section 12 itself does see both plants (`(x+)y(?:a*a)*` 0x3 -> 0x2, `(a+)b((?1)c)d(?2)a` 0x1 -> 0x2).
- Neither row carries a SAB_REACH/SAB_REACH_POP, so scripts/check_sab_reach_arms.py (green on SUBJECT) cannot flag them.
- Fix: a `possessify` arm that runs run_possessify_tests.sh, both rows moved to it, each with a SAB_REACH_POP on the section 12 line. Siblings: 1 further row cites that script, S1156 ("run_possessify_tests.sh section 10", suites `possdiff harness`); its recorded detection came from possdiff.

### CHECKS-2 CONFIRMED: half of the rewritten overlap test in gk_link has no witness, and losing it changes answers (severity: answer, as a test gap; effort: small; src/opt/possessify.c `gk_link`)
- BASE had one test (each successor against `funion`). SUBJECT splits it: successors of one link against each other (`overlap`, S4979), and the link's union against what the position already had (`bs_intersects(u, g->funion[p])`). Only the first half has a plant and a corpus file.
- Plant `link_funion` (`if (overlap)`): 0 texts moved over the whole pool, so make test's possessify, k206, k210, k93 and possdiff populations are all blind to it.
- Witness: `(z)(?:ba+?a)+c` on `zbaaac`: libpcre2 (0,6), SUBJECT 0 6, plant nomatch. On 350 generated patterns (14 bodies x 5 counts x 5 tails, 9,841 subjects) the plant moved 240 verdicts, and 81 patterns lost or shortened a match. Shape: an inner loop's back edge and its exit both reach the same byte.
- Fix: two blocks in k206.gen.py (`(z)(?:ba+?a)+c`, `(z)(?:b(?:a|c)+a)+c`) and a sibling row of S4979.

### CHECKS-3 CONFIRMED: edges and restores of the context walk that no check sees, each with a lost match (severity: answer, as a test gap; effort: small; src/opt/possessify.c `cc_reads_here`, `cc_enter`, `pss_atomic`, `pss_root`)
Each plant below moved nothing in the pool. SUBJECT agrees with libpcre2 on every witness marked (*).

| plant | what is lost | witness | subject | SUBJECT | plant |
|---|---|---|---|---|---|
| rh_encl | `cc_reads_here`'s ENCL edge | `(a+)b((?1))d(?:a(?2)){2}e` (*) | abadaaaae | 0,9 | nomatch |
| en_jencl | `cc_enter`'s ENCL join | the same (*) | abadaaaae | 0,9 | nomatch |
| en_reads | an entered group reads the context around it | `(a+)b(((?1)))d(?2)a` (*) | abadaa | 0,6 | nomatch |
| atom_dep | `P->dep` restored after an atomic group | `(a+)b((?1)\|(?>x))d(?2)a` (*) | abadaa | 0,6 | nomatch |
| root_foll, root_dep | `(?R)`'s context read by the top level's sites | `(a+)b\|c(?1)\|d(?R)a` (*) | dcaaa | 0,5 | 1,5 |

- So ENCL, one of the three cells, has no witness at all in k93/k210/calls.txt, and neither has nesting of groups, an atomic branch, or `(?R)` through a call site.
- Seen by the corpus: rh_follow, en_jfollow, en_jend, S4976, solve_order, solve_first, `top` (cc_top_visit; k93 and calls.txt, `(a+)b(?=(?1)a)`).
- `root_end` (the root's END edge) moved nothing even on a designed witness, `(a+?)b|c(?1)|d(?R)`: the root's may_end is true lexically, so the edge looks redundant. Not a gap.
- Fix: those five witnesses as k210.gen.py blocks, and one row for the ENCL edge and one for atom_dep.

### CHECKS-4 CONFIRMED: no corpus pattern makes the summary's gate handling matter, and several losses there miscompile (severity: answer, as a test gap; effort: small; src/opt/possessify.c `ps_or`, `ps_eval`, `ps_gate`, `pg_add`)
Again each plant moved nothing in the pool, under a plain compile or under section 11's `--emit-ir` check (run on possessify.rxt, k206, k210, k93 and the synthetic list).

| plant | what is lost | witness | subject | SUBJECT | plant |
|---|---|---|---|---|---|
| ev_gu, gate_gu | `gu` in ps_eval / ps_gate | `(z)a+(?=a)a` (*) | zaaa | 0,4 | nomatch |
| or_gu | `gu` in ps_or | `(z)a+(?:(?=a)\|b)a` | zaaa | 0,4 | nomatch |
| or_short | ps_or drops the shorter list | `(z)a+(?:\B\|\b)a` (*) | zaaa | 0,4 | nomatch |
| pg_eq | gates compared by set, not function | the same (*) | zaaa | 0,4 | nomatch |
| or_swap | the kept list replaces the other | `(z)a+(?:(\b\|(?<=[bx]))\|\B)a` (*) | zaaa | 0,4 | nomatch |
| wide_ev | `if (sm->wide) bs_all` | `(z)a+(?:G)a`, G = 4,200 different `(?<=[..])` | zaa | 0,3 | nomatch |
| wide_or | ps_or with a wide right side | `(z)a+x?(?:G)a` | zaa | 0,3 | nomatch |

- The internal cross-check is sound: for the gu, or_short and pg_eq witnesses `--emit-ir` reports "summary disagrees with its fold". What is missing is population: section 11 has no lookahead gate that is followed by the loop's own byte, and no two different gates on one alternation. Adding the first five patterns to its list would close those rows.
- The wide arm is different. `pss_verdict` skips the `--emit-ir` comparison when `ks->wide`, and section 1h reads only steps (wide_ev and wide_or give the same 8,399,067 / 8,401,667 as SUBJECT). So the ANSWER of the new limit has no check. libpcre2 refuses the 4,200-gate pattern (compile error 135), so the expected value there comes from BASE, which has no limit and answers 0,3 on both, not from the oracle.
- Fix: the five patterns in section 11's synthetic list and in k206.rxt; for the limit, compile `(z)a+x?(?:G)a` in section 1h and require no possessive stamp, plus a row planted on the `wide` line.
- `or_a0` is seen everywhere (cont_check), `flat_all` by 69 patterns; `wide_ord` is redundant for the answer.

### CHECKS-5 CONFIRMED: the last block of k210.rxt cannot fail, against its header (severity: maintenance; effort: trivial; tests/recursion/k210.gen.py, block 6)
- `(?(DEFINE)(b(?2))(b(?3))(b(?4))(a+))(?1)a`. The header says each block's `a+` depends on a follow that arrives through another group's context, and that one missing edge loses the match. None of 15 plants moves this block, S4973 and S587 (which break the other five) included. Cause: `(b(?4))` is written directly before `(a+)`, so the site `(?4)` itself is followed by `a`, and the verdict is already false with no edge at all.
- Fix, run: `(?(DEFINE)c(b(?2))c(b(?3))c(b(?4))c(a+))x(?1)a` on `xbbbaa`: libpcre2 (0,6), SUBJECT the same, nomatch under S4973, S587 and rh_follow.

### CHECKS-6 CONFIRMED: lost verdicts and an arm stamp nobody sees (severity: speed; effort: small; src/opt/possessify.c)
Same answers, one mark or stamp lost, nothing in the pool moved:
- hard_uniq (`P->hard = !uniq`: a nullable or not-prefix-free inner body also stops the outer one): `(z)(?:(?:ab?)*c)+d`.
- atom_hard0 (`hard` not cleared in pss_atomic, so a sibling's ambiguity blocks the survey's verdict): `(z)(?>b+)c(?:a*a)*`.
- cap_dep (`P->dep` not restored in pss_cap): `(a+)b((?1)(x)?)c(?3)a`, 0x1 -> 0x3.
- atom_cut (an atomic body's follow not cut): `(a+)b((?>(?1)))d(?2)a`, 0x1 -> 0x2.
- cut_end (a literal does not cut END): `(a+?)b((?1)c)d(?2)`, 0x1 -> 0x2.
- elast (the empty-LAST return): `(z)(?:a[^\s\S])+\ba`, 0x1 -> 0x2; `--emit-ir` would report it, had section 11 the pattern.
- sh_brows (arm B's shadow walk only when rows 1-3 fired): `(a|)x+\1\b`, arms 0x6 -> 0x2. The other shadow conditions (sh_a0, sh_b) are seen by the manifest.
- Fix: these as further patterns of section 12's loop, which needs an exact mark count rather than "has a possessive loop": hard_uniq, atom_hard0 keep the bit through another loop.

### CHECKS-7 CONFIRMED: section 1h does not count the new solve, and its comment has a wrong figure (severity: maintenance; effort: small; tests/resource/run_resource_tests.sh section 1h)
- The counter has no increment between `cc_edge` and `cc_solve`. Plant `quad_solve` (re-read every edge once per component) gives the same steps, 197 and 373, while a chain of n = 8,000 took 7,327 ms against 5,501 (one run each, busy box). The comment names FIRST as uncounted, not this. Fix: count edges read in `cc_solve`.
- "without the fixes (S4971, S4977) 34 and 28" steps a node: measured S4971 2,297 (N=100) and 8,167 (N=200), S4977 18.8 (N=16) and 34.8 (N=32). SUBJECT's 1.4 and 2.8 hold.
- The chain's ceiling is tight: 2.81 steps a node at N=16 against a cap of 3, so one more counted read per call turns it red. That fails safe.
- One nest is not covered: atom_hard1 (`P->hard` not passed out of an atomic group) costs 182,305 steps at 50 levels and 1,394,605 at 100 on a nest of `(?>(?:a*..c?)*)`, SUBJECT 449 and 849. The section has no atomic nest, so that K206 shape could return unseen.

## PROBED-AND-HELD

- **Rows.** DETECTED by hand replay, by the check each names: S4973 (5 of k210's 6 blocks, first `abadaa`), S4975 (block 2, `abadaa`), S4976 (block 3, `abadaa` 0,5 -> 0,6), S4979 (all 3 blocks of k206), S4980 (block 4, `abaxaa`), S587 (k93: `(a+)b((?1))c(?2)a` on `abacaa`, `(?1)a((?2))c(a+)b` on `aaacab`). S4971: 1,389,655 steps over 605 nodes, over 3 a node. S4977: 1,317 over 70 nodes and 4,661 over 134. S4978: 8,830,511 -> 15,138,761, x1.71 against the x1.1 bound. S4972: detected, see CHECKS-1. S4974: NOT by its arm.
- **"Same verdicts" / "no answer moves".** S4971, S4977 and S4978 moved no text of the pool; S4972 and S4974 moved no answer on the subjects run.
- **Section 1h's bounds.** N=16 and 32 are long enough for work the counter sees: SUBJECT grows x1.89 (x1.94 and x1.97 up to N=128), S4977 x3.54, and the 3-a-node cap fails it first. The third shape needs its own test because its work is quadratic up to the limit on purpose. SUBJECT is 8,399,067 / 8,401,667; the 8,000,000 floor sits under 4,096 x 4,095 / 2 = 8,386,560, so a gate list that shrank goes red.
- **Reach populations.** The three SAB_REACH_POP rows (S4971, S4977, S4978) name lines of run_resource_tests.sh, which the `resource` rows run; the reach-arm lint is green on SUBJECT. S4973-S4976, S4979 and S4980 declare none.
- **Cloud shards.** 1,878 sabotage files; cloud_mech_shards.tsv holds exactly their ids (cloud_mech_check.sh's own derivation, difference 0). All 11 rows of this change are present once (S4971-S4980 as estimates, S587 measured).
- **Oracle.** All 35 m/n cases (k206 11, k210 24), captures included, equal libpcre2 through ctypes: 0 mismatches.
- **Pins.** The corpus census moves +2 files, +9 blocks, +105 lines = the two new files exactly (20 + 85 m/n/g lines). The d3 census gains the same 3 k206 patterns in each of 4 cells and its floors move +3; compiles +9 = 9 patterns. Its records +7 I did not re-derive. The startset manifests gain only k206/k210 rows (1 auto, 7 forced), none gone. `--list-limits` prints 84 rows.
- **BASE.** BASE and SUBJECT gave identical C on all 558 pool entries and on all 30 first-round witnesses, so every gap above is a missing check, not a wrong verdict in the change.
- **Cost-only plants.** rep_hard1 (`hard` not passed out of pss_rep) and flat_none (every item folded again) are caught by section 1h's nest: 1,389,655 and 30,847 steps over 605 nodes. hard_nook costs 830 against 812 on a nest around a backreference: harmless.
- **Reach and length.** 77 pool entries hold a call. Longest witnesses: 4,200 and 5,500 gates; nests of 200 loops; call chains of 128 (steps) and 8,000 (time; refused later for size).
- **Not done.** The populations of other suites (codegen, startset, axes) were not replayed against my plants, so "nothing sees it" means the checks' own patterns named at the top. My plants' trees (R/variants, about 11 GB) are left in place.

## End
CRITIC COMPLETE
