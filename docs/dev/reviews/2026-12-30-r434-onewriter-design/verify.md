# Verification by the coordinator (inline; programs in R/.coord/v)
| item | what was run | result |
|---|---|---|
| F1 | BASE `--engine=dfa` on `(?:(a+)\b\|(a+))`: state 1 chooses between two readings by the byte after the match, after the text's end | HOLDS |
| F2 | plant `f` on `^ab?`: 38 of 40 matches wrong, first `aa` | HOLDS |
| F3 | plant `s` on `^a+\b`: 18 of 22 wrong. Plant `w` (writes straight after the loop): `(?m)^[^c]*` 301 of 1,102 and `(?m)^(?:bab)*` 966 of 4,210 wrong | HOLDS; soundness's remark that the order "after the loop" also holds is REFUTED |
| F5 | BASE on `(?s)^x(?:(.))*$`: `if (at < match_end) { at = match_end; r0 = ..; r1 = ..; }` | HOLDS, with a real pattern (soundness had none) |
| F6 | kit, `--tune=-2`, the pattern of TABLES-2: 4 of 6 matches lost by the trial, BASE right | HOLDS |
| F9 | plants 2 and 3 on the named witnesses: EQUAL (2,005 calls each); on `^\w+\B` 15 of 15, on `^[^,]*$\n` 31 of 31 wrong | HOLDS |
| F10 | the whole population asked: 0 states with a loop that writes, in 492 patterns | HOLDS |
| F11 | `nm -S` on `^(a)b`: BASE has a local `rx_prefilter`, trial `S` has none and two larger callers | HOLDS. The red layout suite is the critic's run, not repeated |
| F12 | lim.py: `^(?:\d*[a-z]){2937}` 505,063 to 622,330 (+23.2 %); `^(?:[^,\n]*,){2937}` +11.6 % | HOLDS |
| F12 | `^\p{L}\p{L}\p{L}` with `-e utf8 --ucp`: BASE "vm" / "size-cap-retry", trial "dfa" / "selected" | HOLDS |
| F13 | c.py re-run: a class of 526, 438 or 1,008 cells that loses 10 % passes | HOLDS |
| F13 | the 57 cells slower in all three runs, 10 NEW placements each: median t 9.0, u 9.0, s 9.0; s slower by a cycle or more in 22, faster in 5; the twin slower in 7. 57 other short cells: 8 slower, 18 faster | EVID-3 PARTLY: some patterns lose about a cycle; "a class loses 2 cycles" does not stand |
| F13 | pop.py seeds the placements by pattern and number only, so all three runs had the same five | HOLDS (by reading; the coordinator's own) |
| F14, F15 | 39 of 492 `Zs.c` keep the accept table; `multi` is 1 for all 492; real bounds 355 / 33 / 104; 32,262,512 / 4 = 8,065,628 | HOLDS |
| F16 | `Zs.c` of run 2 and run 3 differ in 398 of 492, run 3 and the freeze in 0; object size -648.5 and 24 grow (run 2), -704 and 11 grow (run 3); 200 records a pattern in the study; compares write other text in 74 patterns, smaller in 66 | HOLDS |
| F17 | anchor_map.py: 18 rows in the functions unit B moves, and S4610 | HOLDS |
| F18 | scanedge.c:613 read: `t = d->st[cur].tr[cls]` against `s`, the head of the chain | HOLDS |
| F4, F7, F8, F19 to F26 | quotes and code read; not run again | HOLDS by reading |

VERIFY COMPLETE
