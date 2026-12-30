# verify: r416 tagt1, run by the coordinator, inline

Two private copies of the subject: A = `pcrec_dfa_has_ops` to `pcrec_dfa_ncell(d)` (fix_cell.diff); ALL = A, the two scans of COST-1/-2 gone, and `chk`, `opens`, `capmark` in one union (fix_all.diff).

| id | verdict | how |
|---|---|---|
| CHECKS-1 | HOLDS | `(?:a$(\n)\|b$\n)` on `b\n`: libpcre2 (kit/oracle.py) group 1 unset, the listing's registers 1..2; 121 of 242 matches wrong, origins right. Also `(?:(a)$\n\|b$(\n))`: group 1 and group 2 swapped. With A: 0 wrong on three patterns, 3 states become 4 |
| HOUSE-1 | HOLDS, same root | dfa.c:4942 quoted; dfamemo.c:216 copies `ncls` cells of `op`; no caller has one today |
| fix A, ALL | GREEN | default run_finish.sh 2,014 checks, 0 failed, on each. Of 6,232 patterns (4,996 with a finish; named, family, fresh seeds 99 and 100 of anchored, 99 of page) A moves 1 listing, not a wrong one before; ALL moves none further. ALL against BASE: all 11 populations of emit_sweep, 0 movers |
| DARK-1 | HOLDS | instructions, pinned, middle of 3, BASE / SUBJECT / ALL: `a{8000}` 2,590.0 / 2,680.2 / 2,590.2 M; `(a\|b(c)){800}` 305.2 / 311.3 / 304.4 M; ISO date 31.54 / 31.54 / 31.54 M |
| COST-1, COST-2 | HOLDS | 48 letters `(.*)a(.*)b..`, listing text silenced: 5,028 M, with ALL 2,818 M. Listing bytes equal (row above) |
| COST-3 | HOLDS | nested loops: 228,164 / 32,097 = 7.1 at 16; 22,709,185 / 1,854,553 = 12.2 at 48 |
| COST-7 | HOLDS | the 198-byte pattern once more: 1,522,903 M, declined "its machine is over a limit" |
| COST-4, -5, -6 | not re-run | tables of the critic; -5 read in the listing count (7 begins) |
| CHECKS-2 | HOLDS | finish_clean.log: `fields` 6 matches, 6 given up |
| CHECKS-3 | HOLDS | finish_check.py `listing()`: `if j >= 0: return None, 'declined: '` stands before the return code is read |
| CHECKS-4 | HOLDS | mutant 78 on `(a)??`: 0 wrong of 769; finish_replay.c:150 `if (a < 0 \|\| z < 0) a = z = -1` and :221 `r[i] = -77` |
| CHECKS-5 | HOLDS | mutants 36, 53, 54, 55, 56, 66, 75: wrong on the named pattern, switch 0 right, both logs "checks failed: 0" |
| CHECKS-6 | HOLDS in part | 21, 29, 77: row arm 0 failed, default run red. 77 wrong on `(?:(?<=a)()\|b)?` |
| CHECKS-7, -8, -9 | not re-run | logs of the critic |
| ANSWERS-1, -2 | HOLDS | the four declines as quoted; `(a)?b(?=.)` with `-e utf8 --engine=dfa --no-captures` compiles |
| DARK-2, HOUSE-2 | HOLDS | dfa.c:276 and src/ir/CLAUDE.md:16 quoted; no `engine=vm` in the new test files |
| HOUSE-3 to -6 | not re-run | quote claims, read by the critic |

VERIFY COMPLETE
