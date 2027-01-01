# r447 verify (coordinator, inline: every CONFIRMED item that changes the design is a quote claim or a one-call repro)

## V-A OBJECTS-1 vs CHECKS-6 (contradiction, one item): does gcc keep the stop-path test at w = d?
Calls: `kit/emit.sh {r67,mend} .coord/v/<h> '[ab]|[cd]'` and `'[aeiou0-9_]{2}[A-Z]'`; `gcc-16 -O2 -S a.c`; per-function diff.
- `[ab]|[cd]` (w = d = 0): rx_search, r67 `sub x2,x2,x0; cmp x1,x2; beq L72`, mend the same with `bls L72`: the test is MERGED into
  a compare r67 already has (0 extra instructions). rx_next: mend adds one `csel` (+1). main/rx__one_local/rx_next_n differ by 7-15 lines.
- `[aeiou0-9_]{2}[A-Z]` (w = d = 2): rx__search 70 vs 75 lines, the stop path gains add/cmp/bls.
VERDICT: PARTLY both. §2.2's "gcc drops the test" is false on gcc-16 arm64 at both w = d = 0 and w = d > 0 (the branch survives);
the COST at w = d = 0 is 0-1 instructions a stop, not a new compare (OBJECTS-1's "redundant compare paid at every stop" overstates it
there); at w = d > 0 (3 of 365 rows) a real add+cmp+branch. CHECKS-6's "asm identical to r67's in rx__search" is off by one branch condition.

## V-B SOUND-2 (d < 0): proto/r67 memfn/src/window_ren.c:519 loop_walk_holds requires `w->chi >= 0 && w->off[w->stop_ix] >= 0`. HOLDS.
## V-C CHECKS-4 (S5992): `git show 09465a29e:tests/mech/sabotages/S5992_walk_loop_limit_past_the_end.sh` REACH greps
`rx_mf1_s + (rx_mf1_n > 7 ? rx_mf1_n - 7 : 0); for`; mend on `\d{8}` writes `*rx_mf1_l = rx_mf1_s + rx_mf1_n; for`. HOLDS.
## V-D CHECKS-3 (two-line printf): proto/mend window_find.c, the stop-path kb_printf spans two lines (format + arg list). HOLDS.
## V-E RULES-4: registry.md:193 at c51bc6c0a "`memfn` section floor: 26"; §6¶8a "the two `pair` rows". HOLDS.
## V-F RULES-1: `git merge-base --is-ancestor a0458d586 c51bc6c0a` rc=1 (r69why not on main). HOLDS.
## V-G SIM-2: 190x5x16 = 15,200; 80x4x16 = 5,120; sum 20,320 (design: 20,300). HOLDS.
Not verified (by reading only, accepted on the critic's cited lines): SIM-1's eight dropped clauses (line cites into r67time_rule.md
given), SIM-5/6, RULES-5/6/7/8/9, CHECKS-1/5/7 (critic scripts in their lens dirs), SOUND-1 (ASan runs in sound/).
VERIFY COMPLETE
