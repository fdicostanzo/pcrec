# Lane tagt1fix: review r416's fixes to step T1 of the moving groups on the DFA
2026-12-29, opus. Base fb7f795f9 (lane/tagt1 with main merged). T1 stays dark: over 11 streams of the corpus no emitted byte moved against
da08f85ef, after every source commit. Evidence that must stay: `docs/dev/lanes/tagt1fix_evidence/`.

## Findings
| r416 | done | shown by |
|---|---|---|
| F1 a wrong group | 3a2633b1f: `pcrec_dfa_has_ops` asks every cell, the step over the last newline among them. `dfa_copy` copies every cell of a row, and the memo refuses a machine with origins (internal error) | before: `(?:a$(\n)\|b$\n)` 121 of 242 matches wrong ("b\n": libpcre2 leaves group 1 unset, the finish wrote 1..2), `(?:(a)$\n\|b$(\n))` 121 of 242. After: 0, 0. Rows S5873, S5874 |
| F1's population | random patterns whose branches end by crossing a newline, a quarter as many again as `anchored` and `utf8` have | the build before the fix: 4 wrong in `anchored:61:250`, 1 in `utf8:7:80`; both were green on it |
| F2, F3 eight faults | ten patterns in NAMED; an unwritten register holds 1000000, not -77 | each of the eight: the delivered suite 0 red, now 1 to 8 red (`faults.txt`); rows S5875 to S5882 |
| F4 comma fields | judged by `^(.*),([^,\n]*),..$`, same matches and groups, which libpcre2 finishes. A pattern of `named`, `fields`, `big` without a judged match is red | 12 of 12 judged (6 of 12 before) |
| F5 lost patterns | the exit code and `runtime error:` are read first; a refusal is red everywhere; `big`, `family`, `fields` expect a finish each; a floor of finishes for the random ones | three fake harnesses: 1, 13, 7 red before; 50, 1071, 229 now |
| F6 the `NState` cell | ffbb2f330: the three mark fields share one place | `a{8000}`, instructions: 2,680.2 M before, 2,590.1 M now, 2,590.0 M without T1 |
| F7 the slot analysis | ffbb2f330: loops over live slots only; `loop_of`, the same shape, is linear too | the 48-group pattern: 5,028.4 M before, 2,818.5 M now; 11 populations of listings byte-equal |
| F8, F16 to F19 texts | 2ae4b3cd4, and the row headers in ae6cb870c (S5851's file and id now say `early`) | looks a slot measured again: 4.6 at 8 nested loops, 7.1 at 16, 13.8 at 48 |
| F9 reasons | 6256643ac: a search that passed a limit has a row of its own; it was told "needs the VM". "Of more than one character" was untrue for `(?!)`, `(?=a?)` and one UTF-8 character: now "not a plain test of one byte" | DECLINED has a pattern for each of the eight texts a pattern can reach today (31 patterns). Not reached: "character-stepped DFA" (refused earlier), "only approximates" and the five group reasons (guards: "needs the VM" comes first) |
| F13 constants, early stop | `(.{0,2})😀..[^a]` and `(.(a.\|a)){0,3}b` in UTF-8; `(\w+)=(\d+)` must stop early | four faults that no named pattern saw (23, 24, 27, 29) and the loss of the wider stop (35) are red; row S5883 |
| F15 for `&` | `(a+)b*&\w+` with its options in DECLINED | the fault that drops that row is red |
| two stale counts | 553744c9c: 113 and 180, recounted | test-memfn-manifest, test-memfn-arch green |

All 34 rows (S5850 to S5883) were red here on their own populations, one built plant each (`plants.txt`); the matrix itself runs them in the cloud.
Still without a named pattern: the constant of a copy that goes through the spare register (fault 21) is seen by the default run only, as r416 found.

## Every loop over the cells of a row
`ncls` counts byte classes. A row has more cells in a finish (one, the step over the last newline) and in a character-stepped machine (UCP; one a
character class). No shipped machine is wrong: no pcrec bug.

| site | does the last cell matter there |
|---|---|
| `dfa.c` `pcrec_dfa_has_ops` | yes; was wrong; fixed |
| `dfamemo.c` `dfa_copy` | yes for a finish, which never gets there and is now refused |
| `dfa.c` class building, `ctx_atoms` | no: they make the classes; character atoms are handled beside them |
| `dfa.c` the main worklist, `island_cells`, `origins_build` | the first fills the classes, the other two the extra cells |
| `dfa.c` `dr_reads`, `dist_accept_walk` | no: in an ordinary machine the last newline is a view, not a cell; character machines go elsewhere |
| `dfa.c` `pcrec_dfa_s0_fresh*`, priming and checker tables | no: machines without extra cells, with their own class count |
| `minimize.c`; `mark_finish.c` | yes; they use the full count |
| `mark_regs.c` readings, `loop_of` | yes; the readings count it, `loop_of` sets it by itself |
| `scanedge.c`; `gen/known.c` | no: neither takes a character machine; the first refuses one with operations, the second has a value for the last newline |
| `gen/emit_dfa.c` byte tables, skip states, seeds | no: byte machines; the character machine writes its own tables, all cells |
| `gen/emit_vm.c` | another count, the VM's class table |

Seven character-stepped patterns (`\bé\b`, `\w+\bé`, ...) were run as well; their spans were checked by eye, not against libpcre2.

## Totals
All at 2ae4b3cd4 (`populations.txt`): **0 wrong groups in 227,159,335 matches**, 31,945,570 of them retries, each walked three ways. 39,030 patterns, 9,113
without a finish (31 of them on purpose; nearly all the others have no moving group). libpcre2 gave up on 19,025 matches (limit 300,000); nothing was compared there.

| population | patterns, without a finish | matches |
|---|---|---|
| named; declined; comma fields; the 28; pieces | 51, 0; 31, 31; 4, 0; 28, 0; 2, 0 | 678,484; 0; 12; 282,206; 11,347 |
| the 693; empties; the 70; the 375 | 693, 0; 7,776, 2,016; 70, 17; 375, 10 | 5,529,505; 36,796,776; 1,584,572; 6,058,469 |
| random: small grammar; assertions; UTF-8 | 15,000, 4,557; 12,500, 2,192; 2,500, 290 | 66,526,036; 91,871,919; 17,820,009 |

## Checks run here
Green at 2ae4b3cd4: `make strict`, test-core, test-registry, test-codegen, test-anchored-match (`run_finish.sh` among them, 2,117 checks, 6 s),
test-rxtsource, test-memfn-manifest, test-memfn-arch, test-cloud-population, test-claudemd-size, test-plan-lint, test-spec-history. The commits after it are documents.
Summary drift: five files, none from this lane's meaning; `docs/summary/testing.md` cites `run_sabotage_matrix.sh`, where only a comment changed. Not edited.

## Cloud runs
All at ee6a644e4, the last commit but this section's own; no verdict was waited for. `git ls-remote origin 'refs/heads/cloud/main/*/tagt1fix*'`:
```
ee6a644e43fe7296b6dc50ebbd93757caf9f3b2d refs/heads/cloud/main/asan/tagt1fix
ee6a644e43fe7296b6dc50ebbd93757caf9f3b2d refs/heads/cloud/main/mechrows/tagt1fix.rows.S5850_S5851_S5852_S5853_S5854_S5855_S5856_S5857_S5858_S5859_S5860_S5861_S5862_S5863_S5864_S5865_S5866
ee6a644e43fe7296b6dc50ebbd93757caf9f3b2d refs/heads/cloud/main/mechrows/tagt1fix.rows.S5867_S5868_S5869_S5870_S5871_S5872_S5873_S5874_S5875_S5876_S5877_S5878_S5879_S5880_S5881_S5882_S5883
ee6a644e43fe7296b6dc50ebbd93757caf9f3b2d refs/heads/cloud/main/recidentity/tagt1fix
ee6a644e43fe7296b6dc50ebbd93757caf9f3b2d refs/heads/cloud/main/test/tagt1fix
ee6a644e43fe7296b6dc50ebbd93757caf9f3b2d refs/heads/cloud/main/ubsan/tagt1fix
```

## STATE AT HANDOFF
STATE: done, all six groups. Branch lane/tagt1fix. Last ruling applied: none (the rulings file stayed empty). OWED: none.
Next: T2, which now also owes the forced VM as second witness and the groups of declined patterns under the default (design section 8).
