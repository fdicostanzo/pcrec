# CRITIC sim: r447 memfn-walkbound-design

## Findings

### SIM-1 — §7 is not "R-67's rule word for word with four substitutions": eight rule clauses are dropped and at least four more changes are made (CONFIRMED by reading; doc/design; effort S; blast: the list lane's r69time_rule.md)
The design's §7 paraphrases R/inputs/r67time_rule.md instead of quoting it. I compared them sentence by sentence and found these clauses of the rule missing from §7:
1. "Different matches between arms fail it, whatever the times." (rule :80). §7 never says that a difference in answers between arms makes the run FAIL. §1 goal 1 ("0 differences") is not part of the rule.
2. "A row whose class differs in the build timed stays, is judged in the stratum listed, and is named. **No pattern leaves the list and no cell is excluded after any time is read.**" (:27-28).
3. "A text a pattern cannot have is missing and is not replaced; the verdict prints the cell count of each text" (:50-51), and the made texts are built "from O's walk (the `--memfn=no-walk-vector` spelling)" (:50).
4. "All marks hold, or the stratum FAILS. No exception is picked from the run." (:67).
5. "If it [the reader] and this page disagree, this page wins and the difference goes to main." (:85).
6. "A loss goes to the owner only with its exact cause read from the emitted code (D233)" (:74-75). §8 keeps this only for the FAILS branch.
7. What is reported for each cell over 1.10: "O2's figure, the range of the O and O2 placements", and "each stratum also prints its mean cycles for 4 KB per text, O, N, O2" (:73-74).
8. The first pre-timing check, "O's artifact holds one byte walk loop" (:38).

Changes beyond the four named substitutions:
(a) The arms are O, O2, N3, N4 and Nnone, with "ONLY the arm §3.4 names is read". That is not "N is the lane's default": it adds two timed arms that are never judged.
(b) A row that fails a pre-timing check now stops the run "until main rules" (§4.3). The rule says "a finding to main before the run; the list does not change" (:39), and the run goes ahead.
(c) The reported list gains "the bit-test candidates' cells apart" and "the w > d = 0 class apart".
(d) The null, the texts and the job are shared with a second population, draw A (substitution 4). The rule's "the whole run is repeated unchanged" then covers two populations (see SIM-4).
Fix: have §7 say "r69time_rule.md = r67time_rule.md's text verbatim (AMENDED paragraph included)", followed by an explicit diff list. Items 1-8 stay, and (a)-(d) are listed as changes. Otherwise the list lane has to decide which of the two texts wins.

### SIM-2 — §7 "Window": the stated product is wrong, and the arm count contradicts the design's own rules (CONFIRMED by arithmetic; doc; effort XS)
- 190 x 5 x 16 = 15,200 and 80 x 4 x 16 = 5,120. The sum is **20,320**, not 20,300.
- "5 arms on B" overcounts. T is in {3, 4, none}, and a candidate with k written compares gets the bit test exactly when T <= k. So no row ever has three distinct N texts:
  - non-candidate rows: N3 = N4 = Nnone (one N text);
  - k=3 candidates: N4 = Nnone (two N texts);
  - k=4 candidates: N3 = N4 (two N texts).
  The design's clause "a row whose three texts are equal is timed once" only covers the first case. Under it, the two identical texts of a candidate row are timed twice. The rule should say "identical N texts are timed once".
- With R-67's candidate share (26 of 190 rows), B is about (164 x 3 + 26 x 4) x 16 = 9,536 programs. The whole job is about 14,700 programs, not 20,300.
- The rate of "57 ms" is r67list's estimate from loopwhy. R-67's night MEASURED 9,120 programs in 332 s (r67time_result README), which is 36 ms a program.
So the window is roughly 9 to 12 minutes, not 20. This is harmless as an upper bound, but the stated product is wrong and the arm rule is internally inconsistent.

### SIM-3 — §3.4 and §7.4 disagree on when T is set, and §7.4 has no branch for a failed re-set check (CONFIRMED by reading; design; effort S; blast: the reader verdict69.py and the landing)
- §3.4's last line: "a T that differs is **set before B is read** (§7.4)".
- §7.4: the reader reads A, prints `T=..`, "then reads B's arm N_T only". Only AFTER that: "if A's T is not 4, the lane sets it, and a compile-only check shows the new default's objects equal N_T's timed objects on every B row; then the verdict line stands."

So B is read at main's guess of 4, and T is re-set afterwards. The two sections describe different orders. The §7.4 order is the workable one: all three N arms are already timed, and the reader selects N_T.

Missing branches:
(1) The compile-only check fails: the re-set default's objects differ from N_T's on some B row. §7.4 does not say whether the verdict stands, is VOID, or needs a re-time. The check only matters if it can fail, so its red branch must be written.
(2) T = none. Per §3.2 the "re-set" deletes `wl_bits`, the `walk-loop-bits` row, its spec hunk and S5994/S5998. This is not "the lane sets it": the landed kit source is a different program from the one timed. The object check (new default == Nnone's objects, B rows only) is the only link between them. It should say so, and it should also cover draw A's rows and R-67's 606-row census population, as §4.2 does for the other arms.
This is the design's OWN predicted outcome: under PR4 (loses at 3, about even at 4), marks 1-3 leave 4 with the chain, so T = none (SIM-7). So the deletion path is the expected one, not an edge case.

### SIM-4 — VOID handling with two populations in one job is unspecified: which null re-runs what, and whether T is re-read (CONFIRMED by reading; design; effort S)
§3.4 says A's null over 3 % makes "A VOID, re-run unchanged". §7 says B's null over log 1.03 is "VOID, the run repeated unchanged". A and B ride ONE job (§7 substitution 4; §7.4).

Constructed cases:
(i) A VOID, B not. There is no T, so B's N_T cannot be chosen (§7.4), and B cannot be read. Does the re-run repeat A alone, or the whole job? If the whole job, the first B's raw times for all three N arms already exist, "kept raw". The rule does not say they are discarded unread. A second B then gives a choice between two B samples.
(ii) B VOID, A not. T is printed from the first A. The "run repeated unchanged" re-times A too. If T is re-read on the re-run, T can flip between runs. The lane has then seen T from two readings before the verdict: a selection the design's "no cell both picks and judges" (§9.2) does not cover.
(iii) A VOID twice, or A and B alternating VOID. There is no bound; R-67's rule has none either. That is acceptable only if each re-run's T handling is fixed.
Fix: the rule states that T is fixed by the FIRST non-VOID A reading and never re-read. It also states that a VOID in either population re-runs only that population's programs, or the whole job with the first B's raw deleted unread.

### SIM-5 — §3.4's marks drop four of R-67's five made texts, and the 0.97 margin is justified by a per-cell threshold applied to a mean (CONFIRMED by reading plus arithmetic on cells.tsv; design; effort S)
(a) The marks are weaker than the rule they borrow from. R-67's mark 1 is "no text above 1.00" over ALL nine texts. Its mark 3 also bounds MADE cells over 1.10 at 5 % (verdict3.py: `max(m.values()) <= 1` over NAT+MADE; `wm <= .05`). §3.4 keeps natural together, natural cells and `none` only.

Constructed outcome: Nb/Nc = 0.95 on natural, 0.98 on `none`, 1.15 on `near` or `dense` at every k=4 pattern. It EARNS 4, and T = 4 ships a per-text loss that R-67's own mark 1 would have rejected. On B that loss is diluted: candidates are about 13 of 30 rows per stratum and 26 of 120 in `c`, so B's marks over `c` may not see it. Fix: keep mark 1's "no text above 1.00" form for Nb/Nc, and the made-cell 5 %.

(b) "0.97 ... the noise limit". 3 % is the PER-CELL undecided threshold (|log(O2/O)| > log 1.03) and the 95th-percentile VOID cap. It is not the noise of a geometric mean over 40 patterns x 4 natural texts = 160 cells.
- R-67's `c` null had 95th percentile 1.8 % (verdict.txt).
- The standard error of a 160-cell geomean with per-cell sd of about 1 % is about 0.1 %.
- So 0.97 is about 30 standard errors, not "the noise limit". It rejects any real bit-test win under 3 %.
That is a legitimate conservative choice (Q2 asks main), but the stated reason is wrong. Q2's own wording, "keep any tie at 0.95", calls a 5 % win a "tie". The rule also does not say whether the 0.97 compare uses the raw float or the printed `%.3f`. An exact 0.9704 prints as 0.970 and fails the raw compare.

(c) Mark 2's "2 %" depends on the stratum size:
- at 40 patterns: 160 natural cells, at most 3 (3.2);
- at the 24-pattern floor: 96 cells, at most 1 (1.92).
The rule should print the cell count and the allowed number, as K35 asks.

### SIM-6 — §3.3's seed and ordering rule does not fix the draw: hash bytes, fill order between A and B, fresh3's seeds and caps, and what "disjoint in loop text/stop set" means (CONFIRMED by reading fresh3.py at c51bc6c0a; design; effort S; blast: reproducibility of both draws)
1. **The hash input is undefined.** "sha256(seed, tab, pattern, tab, args)" does not say:
   - whether the pattern is the raw bytes or the `pattern_esc` form (fresh3 hashes the raw bytes: `hashlib.sha256(r['p'])`);
   - whether args is `-` or empty for default flags;
   - whether the order is ascending by hex digest.
   Two readers can build different lists from the same text.
2. **"One seed" is not the generator's seed.** fresh3.py's candidate space comes from `classes(seed=67)` and `random.Random(3)` for shape sampling. The ASCII seed governs only the ORDER. If 67/3 are kept, the candidate space is R-67's own 17,534, and novelty comes only from the exclusions. If they change, the rule must say how. Either way it must be written.
3. **Fill order between A and B is unspecified.** A (k=3 and k=4 bit candidates) and B's `c3`/`c4` strata draw from the SAME pool: B's `c3` takes bit and chain rows alike, and they must be disjoint in pattern, loop text and stop set. Filling A first removes the earliest-hash bit candidates and their stop sets from B. This lowers B's bit-candidate share, and "bit-test candidates fall where the draw puts them" then depends on an unstated order. The rule must name the order, or interleave by hash across both.
4. **fresh3's `pick` caps are not mentioned.** fresh3 gives each frequency bucket (rare/mid/common) a third and each args mode a half, strict and then relaxed. §3.3 says only "first come first kept" and "R-67's strata exactly" for B. It does not say whether B (and A) keep the bucket and args caps. Without them B's stop-frequency mix drifts from R-67's (75/71/44).
5. **"Disjoint in loop text / stop set"** is not defined. In fresh3 a loop text is the handle-stripped `for (;;) {..}` of main's `--memfn=no-walk-vector` text (`loops()`). The stop set is the 256-entry truth of `L.walk`. Say so, because the mend's own `_WL(` text differs per arm.
6. **The planted-known control "r67list's, 9 of 9"** plants one pattern per NAMED list. The new exclusions (R-67's fresh3.tsv, r69why's nine ids) and the A/B disjointness get no plant. The count must become 11 of 11, plus a planted A/B overlap caught. Also, `named_lists()` reads Linux scratch files (`SCR/loopwhy/tm/u2time_pop.tsv`, `SCR/u2time/run-e280d2219/bundle/rows.tsv`, `SCR/loopwhy/fresh*/o/*.c`). r67list's report warns that "a prune may take" these. If they are gone, `check` cannot "re-run and print PASS" as §3.3 promises.

### SIM-7 — The design's own prediction (PR4) drives T to "none", and the T = none landing is not written: §5/§6 describe only T in {3, 4} (CONFIRMED by hand-executing §3.4; design; effort S)
Drill of PR4, "loses at 3, about even at 4". Take Nb/Nc at k=4 = 1.00 ± 0.02 on natural texts. Mark 1 (<= 0.97) fails, so the chain keeps 4. At k=3 the bit test loses, so it does not earn 3 either. §3.4 then gives **T = none** ("does not earn 4"). R-67's lead shows no win inside a pattern either: bit 0.870 against chain 0.915 at 4 compares, on DIFFERENT patterns. So even a 0.951-like ratio is unmeasured within a pattern.

T = none starts §3.2's deletion path:
- `wl_bits`, the `walk-loop-bits` row, its `registry.md` and `tuning.md` ¶4 hunks, and S5994/S5998 all go.
- The judged B arm is Nnone. It was built with `--memfn=no-walk-loop-bits`, a flag the landed build no longer has.
- The §6.2 "bit-test candidate" witness stays, as a chain site.

§5.1 (two rows, the "pair" doc line), §5.2 ¶4 ("the bit-test threshold T with its rule"), §5.3's "moving T ... a (B) re-pin" and §9.3 are all written for T in {3, 4}. The expected landing is not described: one row, no ¶4, a registry floor +1 rather than +2, and the S-row deletions.
Fix: add a §3.5 "landing at each T" with three columns (rows, spec hunks, S-rows), and have §7.4's object check name the T = none comparison explicitly: the landed default against Nnone's timed objects. See SIM-3.

## PROBED-AND-HELD
- **§3.1 recomputed** from `git show c51bc6c0a:docs/dev/lanes/r67time_result/cells.tsv` with verdict3.py's geometric mean. Bit vs chain is classed by R-67's `wl_bits` rule on the pattern's stop class (kit_set_cmps emulated).
  - c3: bit 13 patterns, 1.041, 24 of 52; chain 17, 0.897, 0 of 68.
  - c4: bit 13, 0.870, 1 of 52; chain 17, 0.915, 0 of 68.
  - `c` natural over 1.10: 38 of 480.
  - Bit ids at c3: g0065 g0067 g0068 g0070 g0073 g0074 g0075 g0081 g0082 g0083 g0084 g0085 g0088.
  All of §3.1's figures HOLD, and so does "8 of 149" (walk_loop rev 2.2 §2.5 table), as do the request's "0 of 136" and "13 at one and two compares" (38 - 24 - 1).
- **§7's numbers against the rule.** The marks (1.00 / 0.92 / 0.90 / 2 % / 5 % / 1.10), the null (log 1.03, 95th percentile over `c`), placements (4 x 16-byte, 16 rounds, lowest a placement, mean of four), the texts' kinds and the strata sizes (30 x 4, 60, 10) HOLD. The exceptions are in SIM-1 and SIM-2.
- **§3.4 first-match partition**, hand-executed on 8 constructed outcomes. The four (earns 3, earns 4) combinations give 3 / 4 / none / none. Then: a win at 3 alone gives none, reported; a stratum under 24 reads "none" at that k (k=3 under 24 and k=4 earned gives 4; k=4 under 24 gives none); an exact 0.970 earns under "at most"; T = none gives the Nnone arm. The partition is complete and first-match; no outcome falls through. The gaps are in SIM-3, SIM-4, SIM-5 and SIM-7.
- **Draw A FEASIBILITY (compile-only), HOLDS.**
  - Generator space: fresh3.py `classes(67)` has 2,816 classes. 148 are bit-test candidates at k=3 and 124 at k=4 (kit_set_cmps plus the 64-span rule, pure python).
  - Sample: 45 random classes a k, times their 6 shapes = 540 patterns, run through fresh3's own `classify` on main c51bc6c0a's build.
  - k=3: 186 patterns land in c3 as bit candidates (43 of 45 classes, stop = the class in 183, 186 distinct loop texts).
  - k=4: 149 in c4 (37 of 45 classes, 149 distinct loop texts).
  - Extrapolated to the full space: about 140 distinct k=3 and about 100 distinct k=4 bit-candidate stop sets. A needs at least 20 a k (a stop set at most twice), and B's c3/c4 need at least 15 each, disjoint. So the margin is about 3x even if half the stop sets are already "seen".
  - Not run: `seen()`. It needs Linux scratch (SIM-6.6), so overlap with the 777 seen stop sets is UNMEASURED. Only R-67's own 190 patterns were excluded here.
  - Control: fresh3's `classify` on main reproduces all 60 of R-67's c3/c4 rows' strata (60/60). The generator still reads main's text correctly after R-68 to R-72.
- **§7.4 object equality of a flag arm and a re-set default.** The mend's `--memfn=no-walk-loop` artifact carries no option string in code, only in comments (diffed on `[\x1d-\x1f4]{3}[0-9]`). So a T re-set can give equal objects in principle.
- **Natural-text stretches:** at texts3's pin, apache_logs.txt is 1,000,000 bytes, so three unused 256 KB stretches exist past R-67's [0, 262144). A "new offset" is feasible (u2time's and loopwhy's stretches not checked).
- Minimum witness: constructed outcomes, not inputs. Population reached: 540 generator patterns plus 60 R-67 rows. About 1,200 pcrec compiles (one killed run partly counted) and 0 C compiles.

## End
CRITIC COMPLETE sim
