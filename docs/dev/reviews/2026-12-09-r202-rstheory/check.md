# CRITIC check: rstheory (r202)

## Findings


### CHECK-1 (SUSPECTED->CONFIRMED on the sample; design/doc; effort S; blast: EN's standing as "the general form")
The EN product walk (rscheck.py `Machine.predicates`, the `for b0 in cells: ... deque` loop; note 3.2 ALGORITHM step 2) is
invisible to every reported count. Mutants E1 (drop the end-of-subject update `if not eq_end: en = False; break` -> pass),
E2 (flip the eq lattice True<->False), E3 (drop the both-dead `if not eq2` test) all gave counts IDENTICAL to the base run
(four counts, theorem agreement, composed). Reason: on a separate 232-machine probe (G1 lookbehind-CTX patterns, lever
build, `check/enprobe.py`, `check/out/enprobe.out`) and on the 330-pattern sample, EN == s0-fresh on EVERY machine
(2 EN-false of 232, both also s0-fresh-false; the 230 EN-true machines all have s0-fresh true, so `cells - {s0}` is EMPTY
and the walk body never runs on them). Mutants E6 (`en := s0fresh`) and E9 (`en := no cell differs from s0`, no walk
at all) are ALSO count-identical. So the walk's TRUE verdict with a cell != s0 (the only place it could say something
s0-fresh does not) is never exercised and its FALSE verdicts coincide with s0-fresh's. The note's section 3.2 says this about
the two predicates' agreement (16,172/16,172) but presents the walk as an implemented, run algorithm; no count would
catch a bug in it (only E4/E5/E8-shaped "EN always true" mutants are caught, via admit-UNSOUND/gated-wrong, because 2-6
machines per sample are en-false with unsound FRESH restarts). The count that SHOULD catch it: a population of machines with
EN true and s0-fresh false (none exists in 16,172 per the note) - or a hand-built unit machine (a table with a seed cell
behaviourally equal to s0 but numbered differently) fed to `predicates()`. Until one exists the walk is untested code and
ADMIT's "EN or ..." clauses are, empirically, "s0-fresh or ...".

### CHECK-2 (CONFIRMED; maintenance/design; effort S; blast: how r202's "0 admit-UNSOUND" can be relied on)
Nothing in the instrument turns a count into a pass/fail. `grep -n "exit\|assert" rscheck.py rsrun.py rssum.py` finds none:
rssum.py prints the four counts, the agreement and the composed table and exits 0 whatever they say; the only control is a reader
comparing numbers to the note's expectations. Consequences, each reproduced with a mutant over the same 330-pattern sample
(`check/out/<mutant>.sum`): C3 (composed driver counts every run as right, `composed[(row, gated, True)]`) leaves
`gated wrong 0` GREEN and moves only `ungated wrong` 1,558 -> 0, which no code checks must be > 0 (the note reads it as
the control). T7 (`th = act`, theorem := measured) is byte-identical to base (0 diff lines): the 100% agreement line is
informative only because the two sides are computed from different sources, and a regression that made them share a source
would print the same line. G1 (`if bad:` -> `if False:`, accept every artifact) is also 0 diff on real artifacts (the gate
never rejects one: sweep7 shows 0 "model end != libpcre2" gaps), so "P0 held on every artifact" is an assertion nobody can
see fail short of a planted bad machine (that works, see PROBED P2-P5/P7: it does fire). Fix shape: rssum exits non-zero
on admit-UNSOUND > 0, THM-MISS > 0, gated wrong > 0, ungated wrong == 0 (control), faithfulness-rejects > 0 unless listed.
Class: a verdict that lives only in a human read (learnings s3 "controls that share a source / populations nobody counts").

### CHECK-3 (CONFIRMED; doc/design; effort S)
The composed-run table (note 5.8) cannot exhibit K182's own defect and re-states ADMIT by a second hand-copy. (i) `composed_run`
writes FRESH only `if L != p` (a no-move landing keeps the state), i.e. the POST-K182 rule; the pre-K182 unconditional
no-move reseed that G2 `\ba(?:ba)*c` is about is a per-restart row only (`fresh-nomove-*`). Mutant C6 (`if L != p:` ->
`if True:`) raises ungated wrong 1,558 -> 4,314 on the sample while gated stays 0: so the table's "ungated wrong" (note: ct 1,295,
d 1,295, g 61,583) comes from MOVED landings under the row landing rules only, not from "the row landings the K182 text
had"; a reader of 5.8 could take it as the latter. (ii) the gate is re-coded inline (`ok = (not gated) or P["en"] or (row !=
"g" and (L is None or L - p >= M.W))`), not a call to the per-restart `adm` expressions: A1 (per-restart move rule drops
`L - q >= W`) leaves gated-wrong 0 (composed copy untouched, caught by admit-UNSOUND 120 instead) and C2 (composed copy drops
the W test) is caught only by gated wrong 120, not by the four counts. Each copy is caught by one count, but a future edit
to one copy only is caught only if the right count is read (see CHECK-2). Suggest: one `admits(row, ...)` function used by both.

### CHECK-4 (SUSPECTED; design; effort M; blast: the W threshold of Theorem 4 beyond W=2)
The `L - q >= W` bound has bounded-check evidence only at W = 2. A1 (drop the term) and A1b (`>= W - 1`) give the SAME 120
admit-UNSOUND (all on primed W=2 machines, the F-4 family `(?<!ab)c(?:abc)*b`-shaped); on W=3 machines in the sample (e.g.
`(?<=abc)\b`) the weakened bound produces no unsound admission, so the check cannot tell W=3's threshold from W=2's
(it is "sound for moves >= W", never shown necessary or tight above 2; the note's 8 short-move-unsound primed machines
are W=2). Not an unsoundness: ADMIT stays safe; only a statement that the bound is exactly W (rather than any value >= the true
need) is unevidenced for W >= 3, and over-conservative mutants cannot fail at all (P6 `W += 1`: admit-sound -309,420,
reject-sound +309,420, 0 unsound, 0 gap; the only count that moves is a tightness number nothing asserts). What would confirm:
a primed W=3 machine whose FRESH is unsound on a 2-move (needs a 3-byte look-behind CTX with a hazard tail, subject length
<= 7 fits).

Addendum (measured): all 120 of A1's admit-UNSOUND come from ONE pattern, the G2 witness `(?<!ab)c(?:abc)*b` (lever, primed W=2);
the sample's machine mix is seeded W=1: 144, primed W=2: 124, primed W=3: 3, constant: 100. So the move rule's only reproduction
in the sample is one hand-planted G2 pattern; without G2 the A1 mutant would survive this 328-pattern sample.

### CHECK-5 (SUSPECTED; doc; effort S)
Section 3.3's last row ("eliding a NEXT block (3d-D): always, if the accept at that position is still read") has no counterpart
instance in rscheck.py: elision is argued as KEEP (no-move, nothing written) and the accept read is the entry `obs` row, but no
`elide` restart kind is crossed with the entry/blocks, so no mutant of "elision" exists to fail. It is covered only transitively
(KEEP row A7 and entry-obs/skipacc rows, all caught: A7 admit-UNSOUND 3,068; A5c/A5d 5,980/165,239). Say so in 5.3 or add the row.

## PROBED-AND-HELD

Sample (mine): 330 patterns = 10 G2 (rsgen.py's G2 family after dedup) + 170 random G1 + 150 random G0 (seed 202), both builds =
660 pcrec compiles (cached to disk; every mutant re-reads the cache: 0 further compiles), N = 7 (3,280 subjects, every start),
371 artifacts passed the gate (dflt 120, lever 251), base counts: admit-sound 197,049,820 / reject-UNSOUND 1,444,235 /
admit-UNSOUND 0 / reject-sound 53,114,894; theorem 251,608,949/251,608,949; composed ct/d ungated wrong 60 (gated 0), g 1,438
(gated 0). Plus `check/enprobe.py`: 270 lever compiles of G1 look-behind-CTX patterns (232 modelled), predicates only. Total
compiles 930 of 3,000; patterns through the rscheck model 330 + 270 (predicate-only) = 600. Minimum witness length: the A1
witness `(?<!ab)c(?:abc)*b` needs subjects of length >= 4-7 (the 120 hits are within N=7); G2 in-bounds. Machine-level: only
3 W=3 primed artifacts.

MUTANT TABLE (one at a time, name: what; result = which count moved vs base; "SURVIVED" = no reported count moved)
ADMIT (section 3.3):
- A1 drop `L - q >= W` in the move row: CAUGHT admit-UNSOUND 0 -> 120 (one pattern, see CHECK-4). A1b `>= W-1`: same 120 (equal to A1: only length-1 moves on W=2 differ).
- A1c drop `dom` from the move row: CAUGHT admit-UNSOUND 3,956. A1d move row := True: CAUGHT 5,420.
- A2 EN := True (in `predicates`): CAUGHT admit-UNSOUND 9,872 AND gated-composed wrong 1,558.
- A3 s0fresh := True: SURVIVED all four counts, theorem and composed (s0fresh is not read by ADMIT); changes only the machine-level census
  line (s0f-false -> s0fresh label), i.e. the "EN == s0-fresh on all machines" claim is the only count that reads it.
- A4 STALE row := True: CAUGHT admit-UNSOUND 934,526. A4b STALE admitted when W <= 1: CAUGHT 587,470.
- A5 drop unread-accept (obsfree) clause: CAUGHT 125,268. A5b drop endfree (O2) clause: CAUGHT 1,372.
- A5c entry skip reverted to end-table-only (rev 0): CAUGHT 5,980 (rev 0's 336,453 reappear in scale on this sample; the rev-1 sweep is what the note says caught it).
- A5d entry skip always admitted: CAUGHT 165,239.
- A6 NOMATCH landing := always: CAUGHT admit-UNSOUND 1,384.
- A7 KEEP/no-move FRESH := always: CAUGHT 3,068. A7b no-move FRESH admitted when W <= 1 (i.e. K182's W=1 premise on primed too): CAUGHT 1,604.
THEOREM predictor:
- T2 STALE end without `+ L`: CAUGHT THM-MISS 4,397,845. T2b STALE := none: 4,645,588. T3 drop O1: 125,268. T4 drop O2: 1,780.
  T5 entry-skip clause dropped: 165,239. T6b NOMATCH theorem := True: 1,384.
- T1 FRESH uses `end_of(U[L])` for U[q]: SURVIVED, an EQUIVALENT mutant: for every landing in the check's domain L <= t(q), so Lemma G gives
  e(L) = e(q); the FRESH branch's L-independence is itself the lemma, so this mutant cannot be told from the original over the domain.
- T7 `th = act`: SURVIVED (0 diff): expected, it is the "shared source" control; shows 100% agreement is only meaningful because the
  two sides are separately computed (CHECK-2).
EN walk: E1/E2/E3 SURVIVED (CHECK-1; also E6 en := s0fresh and E9 no walk at all, on 232 machines); E4 skip the cells and E5 empty cells
  (EN := True effectively): CAUGHT (admit-UNSOUND 9,872, gated 1,558); E8 walk := True caught on 2 of 232 machines.
Faithfulness gate: G1 gate off with the UNPLANTED machines: SURVIVED (0 diff; the gate rejects nothing on real artifacts, 0 in the note's sweep either).
  With PLANTED wrong machine facts (gate ON / gate OFF): P2 one transition (state s0 cell + 1): gate rejects 195 artifacts; OFF: admit-UNSOUND
  1,050,938, THM-MISS 1,318,348. P2b class shift at s0: rejects 342; OFF 13,143,747 / 16,831,432. P3 wrong s0: rejects 330; OFF 5,091,396 /
  3,515,805. P4 wrong seed cell: rejects 130; OFF 910,312 / 990,828. P5 primed W-1: rejects 110; OFF 436,254 / 380,948. P1b flip the accept of
  the state after `a`: rejects 275; OFF 24,155,473 / 60,561,123. P7/P7b by-class accept table flipped (one cell / all): rejects 58 / 56; OFF
  664,271 / 2,603,156. So the gate CAN fail and a planted wrong fact is caught by the faithfulness-reject count (gate ON) and by admit-UNSOUND/THM-MISS
  (gate OFF), with the gate ON never admit-UNSOUND. Not caught, and not wrong either: P1 (flip the last accept entry, an unreachable/dead cell:
  0 diff) and P6 (W+1: a conservative error, 0 unsound; only reject-sound +309,420 moves). A planted machine fact that leaves every plain end intact
  and is over-conservative is invisible to every count by construction.
Composed driver: C1 ungated `ok := True`: CAUGHT gated wrong 1,558. C2 drops W test: CAUGHT gated 120. C4 g-row exempt: CAUGHT gated 1,438. C5 stale landing:
  CAUGHT gated 514,769. C7 accept at landing unread: CAUGHT gated 175,530. C3 compare := True: gated-wrong stayed 0 (green); only ungated 1,558 -> 0 moved
  (CHECK-2). C6 no-move FRESH written: ungated 1,558 -> 4,314, gated 0 (CHECK-3).
EQUIVALENT mutants expected and confirmed (0 diff on every count and on the summary text): Q1 `obsfree` for by-class loops (only prints a flag that no admit
  clause reads on by-class: the unread observation mode is never generated there); Q2 `wcells.discard(DEAD)` (the dead state's accept bit is False and
  `acc_end` already masks it); Q3 including the STALE no-move instance (the kept state = the plain scan, so it adds sound instances to reject-sound:
  209,698,322 / 76,824,728 shift in volume, no verdict changes); T1 above.

(b) THEOREM INDEPENDENCE, by reading rscheck.py `check` (the loop after `# ---- in-scan restarts ----`): FRESH reads `U[q]` (rsoracle) only;
STALE reads `eps[s[L:]]`, the oracle's empty-past end of the suffix; O1 reads only `obs` (a loop-form flag) and L; the entry reads `U[f]`. It does NOT run
the model or read any table in those branches. The two places it shares a source with `actual`: (i) `eplain`, the model's plain end, is the right-hand
side of both `act` and `th` (but the gate makes it equal libpcre2's U[f] on every instance, so on gated artifacts it is oracle-sourced, which T7
confirms is the only protection); (ii) O2's `M.acc_end(Y)` and `Y = M.fresh(...)` read the machine's accept table and init (shared with `actual`) and `obsmodes`
comes from `M.byclass`. Mutants T2/T2b/T3/T4/T5/T6b all move THM-MISS, so agreement can fail. The O2 branch is the one place a 100% agreement is partly
tautological (1,780 instances move when it is dropped).
Re ungated wrong > 0 (5.8): reproduced as moves only (C6); the 60/1,438 (sample) / 1,295 / 61,583 (sweep) come from moved landings under the row rules,
the rows fail where L - p < W and EN is false (C2 drops exactly that guard and gated wrong appears: 120).
Also held: gate/oracle caching did not change results (base sum on cached run: admit-UNSOUND 0, theorem 251,608,949/251,608,949).

## End
CRITIC COMPLETE check
