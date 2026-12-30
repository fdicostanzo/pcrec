# VERIFY: memfn-hoplimits-recheck

## V1 ESH-R1 (replay's scan vs the driver's)

HOLDS. Read: replay.py replay(): a matching probe does `c += s.sh[b]; continue` (overlapping starts); drv.c `pass`: `p=c[0][1]>c[0][0]?c[0][1]:c[0][0]+1` (restart at match end). Own script verify/vr.py (own site walk over esh.sites; mode driver = c += k after a match). Command: `python3 -I verify/vr.py PATS` (1 s). Mean advance over failing probes, overlap -> driver, prose/source/log/records:
`[^\n\r]{20}` 9.49/9.42/20.00/20.00 -> 1.33/1.23/1.05/1.10 (hop_limits rev 2 l.98 says 3.5-9.5: gone).
`(?<![0-9])[^\n\r]{5}` 1.68/3.21/1.07/1.45 -> 1.37/1.47/1.03/1.19. `[^\n\r]{14}` 9.78/9.21/14/14 -> 1.26/1.17/1.12/1.29.
`\b(\w\w)\b` driver 1.26/1.31/1.26/1.28; `[0-9a-f]{8}` 6.37/6.78/5.27/6.29.
So "reads LOW, realized 3.5 to 9.5" does not survive the driver scan; E_fail 2.05 is HIGH vs 1.05-1.33 on natural text. Matches critic's numbers.

## V2 ESH-R2 (`near` + mark D decide E0 through one k>=4 row)

HOLDS on counts and rule reading; times are my estimate, not measured. Commands: `python3 -I verify/near.py` (own script, emitted site via esh.sites; near = (k-1)x'a' + '\n' to 64 KB, hop replayed). Hop: r68b_006 k5 D4: 0.200 probes/B, 0.000 verify reads/B (probe always lands on the breaker, stop[\n]=False, sh[\n]=5, advance 5.00); r68b_014 k4: 0.250 probes/B, 0 reads, advance 4.00. Decline: stop[a]=True so the walk exits at 4 of 5 bytes (0.80/B for 006; every start tested by the written order reads 3.8/B for 006, 3.25/B for 014; the critic's 2.0 reads/B is the same order of size, ordering differs).
Estimate: hop = 0.2 x (20517/(4096/1.3)=6.5 c) = 1.3 c/B. W = walk 1.0 (table) to 2.0 (4 compares) + exits 0.8 x ~1-2 + reads 2-3.8 x ~0.5-1 -> about 2.8 to 6 c/B, W/H about 2.2 to 4.6; even the walk alone at 2.0 is 1.5 (not under 1.5). So over 1.50 holds on any reasonable exit/read cost (not measured).
E0/E1 first 12 (r68_pop.tsv, awk on limit a): E0 ranks 1-12 k=2 except rank 7 r68b_006 (k5, W, B4): 006 is the only k>=3 row; E0 rank 15 r68b_014 (k4) is outside the 12. E1 ranks 1-12: k=2 except 017 (k3,R,B5), 018 (k5,W,B2), 020 (k5,W,B2), 026 (k14,W,B4). Strata: 006 W, 026 W.
Rule text: r68time_rule.md:139 mark D "none over 1.50" and its allowance covers the cells of dense, near, freq, short; :143 "A band PASSES in a leg when every mark holds"; :151-152 "E0 does not pass: DROP". Confirmed. Caveats: RULE-9 (:46-48) judges the first 12 AFTER the dry run's drops, so 006 could be dropped (then 014 enters only after enough drops); `near` cell W/H for 006 is also subject to the null/VOID handling.

## V3 ESH-R3 (per-site margins; the k = 2 windows above the gap)

(The verifier left V3 empty; the COORDINATOR ran it inline with the verifier's own script, recorded here.)
HOLDS. `python3 -I verify/vr.py PATTERN` (emitted site via esh.sites; overlap and driver scans), prose/source/log/records:
`[0-9A-Fa-f]{8}` driver 6.28/6.66/5.23/5.36; `[0-9a-f]{8}` (from V1) 6.37/6.78/5.27/6.29: realized >= 5.2, 1.7x the cap 3.
`\b(\w\w)\b` (V1) 1.26/1.31/1.26/1.28: below 1.4 on every text, under every walk kind's break-even.
`..` driver 1.57/1.54/1.50/1.63 (at most 2, as sh's max is k): above 1.4, so it keeps the jump at 1.4, with an advance
that no break-even of the cited anchors (>= 2) admits. `\b\w*?\B\w` (a 1.4 mover) driver 1.38-1.43.

## V4 ESH-R4 (FLOOR-4's W at B4/B5 rows)

HOLDS by reading. r68time_rule.md:70-73 (Programs): "Both arms carry the floor's deny (FLOOR-4): at a row whose declined walk has 4 or 5 compares W is R-67's one loop over compares on gcc, never (b)'s table, so (a)'s verdict does not ride on (b)'s." hop_limits rev 2 l.269-270 says gcc's number is PROVISIONAL 4 (so at 4 compares gcc's shipped build reads the table if (b) lands 4; the table loop ~1.0 c/B vs ~2.0 for compares, COMMON fixed point 4,038 vs 8,031), and hop_limits rev 2 l.318 "the build before is R-67 LANDED". So the timed W (compares) is slower than the shipped decline at a B4 row once (b) lands gcc 4: W/H overstated, error toward DROP/lower v. r68time_rule.md "Not said by this run" (:171-173) lists groups, SIMD, CPUs, compare chains, E_fail bias; grep for 'differs|ships|PROVISIONAL' in the rule shows no such sentence. Not stated: HOLDS. (Command: grep -n on both files; sed 171,173.)

## V5 COORD-R1 (earlier-list census misses three judged rows)

HOLDS. r68_pop.tsv: line 35 r68b_032 (a, E2 rank 1, `[^\n]{24}`), line 77 r68b_074 (E4 rank 11, `[a-z0-9]{18}`), line 83 r68b_080 (E5 rank 1, `[0-9a-f]{12}`) are all judged (rank <= 12). grep -F: meas.md:95 in docs/dev/reviews/2026-11-21-r68-memfn-bspan/ (outside docs/dev/lanes); loopmend_evidence/cand.txt:516 (a .txt); memfn/docs/ideas.md:857 and requests.md:1071 (outside both roots). earlier.py (lines 54-71): roots are only docs/dev/lanes and tests/memfn/timing; reads only .tsv (TAB fields), .py (string literals), .md (backtick spans); plus branch reads u2time_pop.tsv, r67list_evidence, and r428 files (backticks) from lane/memfn-r64. So .txt files (cand.txt, *_bench_patterns.txt), docs/dev/reviews/, memfn/docs/ are never read. Rule :10-11 says "no pattern of it ... is in any earlier list (below)": false for these three as stated; :49-58 states the actual scope accurately (tsv/py/md under lanes+timing), so the :10-11 claim overreaches, and at :56-58 the check only guards six named patterns. (Did not check other judged rows; more may exist, e.g. other .txt lists such as spanpick_bench_patterns.txt.)

## V6 COORD-R2 (R-67 at 6-8 compares: prototype vs amended)

PARTLY: (i) and (ii) HOLD (run); (iii) is a conditional I could not settle without a built U1 (no such text exists to read), so not verified as a fact.
(i) HOLDS. c36d60faf r67time_rule.md lines 1-6: "R-67 leaves the table walks as they are (today's table loop already takes one jump a byte) ... N's text for its rows equals O's"; line 25 table stratum: "never (AMENDED): its text should not move".
(ii) HOLDS. `TMPDIR=verify/tmp python3 -I .coord/r67at6.py W '(*UCP)(?i)[[:lower:]]'` and `... '(*UCP)(?aW)\w'`: both print `today has _WL(: False | table st[256] today: True` and `prototype R-67 has _WL(: True sites [{'kind': 'table', ...use_delta -118}]` (RX_MF1_WL defined twice). So census.py's r67() writes a WL at table walks, which the amended R-67 does not. bothform.py: line 33 names that r67() as R; lines 82-111 shape() builds from R's WL (searches R for `GCCIF + #define ..WL(`); n in LOW..BOUND = 3..8 (line 48), so n=6..8 in mode B gets `head` (lines 114-115: `#if WTAB table+twv #else compares #endif`) inside the prototype's WL; only n>8 (or n<3) gets `tab+twv` alone (lines 103-108). bothform's own header (line ~38) says gcc tokens of B equal R's at n>=6 "R reads the kit's table", which the run above shows is not today's text: R has a WL there.
(iii) Reading r68time_rule.md:64-67 ("at 6 C's and T's machine code is EQUAL in the leg"), :80-83 ("At 6 C and T pick the same test on every compiler (their machine code is equal)"), hop_limits rev 2 l.360 (deny = "R-67's text: the compares to 5, the table from 6"; with skip-floor also denied "R-67 landed's, byte for byte") and :277-279. Two readings, one must give: if C at 6 is amended-R-67 (today's table loop, no WL) and T at 6 on gcc is the shape (table inside WL, as shape() writes at n=6..8), their machine code is equal only if the WL-with-table assembles identically to today's loop; if it does not, the equality filter at :64-67 drops the C6 rows and the gcc legs go INCOMPLETE (:66-67, :117). If instead the deny keeps a WL at 6+ (the prototype), "R-67 landed byte for byte" at 6-8 is false against amended R-67 (no WL). Either way the rule and hop_limits do not say which R-67 the deny restores at 6-8: a real gap, outcome undecided by reading. Needs one built site at 6-8 compares: C text vs T text, machine code compared (coordinator's lock).

## End
VERIFY COMPLETE
