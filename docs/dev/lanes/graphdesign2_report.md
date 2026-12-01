# graphdesign2 report: [GRAPH-FORM] design rev 1 (`docs/design/graph_form.md`)

Lane graphdesign2 (opus), 2026-12-01, branch `lane/graphdesign2` cut from main c6b5f7a1b. Design only: no edit
under `src/`, `cli/`, `lib/`, `memfn/src/`, `tests/`. Inputs: r126 (`docs/dev/reviews/2026-12-01-r126-graphform.md`,
its "Manager rulings" win) and r125 (`docs/dev/reviews/2026-12-01-r125-gfdesign-pred.md`, "Dispositions RULED").

## STATE AT HANDOFF

STATE: done. `docs/design/graph_form.md` rev 1 committed (REVISION 1 block at the top; changes marked inline
`[r126 <ID>]` / `[r125 <ID>]`). New evidence directory `docs/design/graph_form_model/` (r126 SIMULATE's literal
model, copied from its scratch and extended with option flags only; own CLAUDE.md; indexed in
`docs/design/CLAUDE.md`). Rulings file `docs/dev/lanes/graphdesign2_rulings.md`: empty at every read (before each
commit and before this report); last R-n applied: none. OWED runs: none. The STOP RULE did not fire: the reverse
pass agrees with libpcre2 on the whole model population with no new seam and no machine stored outside the
construction.

Numbers (each with its command; oracle `boracle` built in `$PCREC_TMPDIR/scratch/graphdesign2/model/` from
`boracle.c`, libpcre2 10.46; `M=docs/design/graph_form_model`):
- PREMISE TEST: `python3 -I $M/one.py '(?<=c|zca)a*' zcaa 0` -> `(3, 4)` under rev 0's literal rules; libpcre2
  `2 4`. Reproduced.
- r126's "0 wrong once the two readings were fixed": `BORACLE=.. python3 -I $M/run.py $M/all1.txt 6
  rev_scan=min rev_accept=min rev_lower=past` -> `cases=154708 wrong=0`; literal (no options) -> `wrong=1590`.
  Reproduced (r126's TOTAL line says 128,455 cases for the same 1,590 wrong; same pool file; see READINGS).
- Rev 1's rules (`rev1=True rev_scan=min rev_accept=min rev_lower=past`): all1 154,708 / wide 90,739 / all2
  226,405 / rand1 120,300 / unb 19,138 cases, 0 wrong each (611,290 total); `out/*_rev1.out`.
- Plant `rev_accept=first`: all1 0, all2 101/226,405, rand1 101/120,300 wrong; witness
  `(?=a|cb{1,2}b)b*?|b*?(?<!aab{1,2})c` on `bc` from 0 -> (1, 2) vs libpcre2 0 2.
- `python3 -I $M/cnt1.py PAT` (cap 300; literal / rev 1 / no subsumption): `(?:a(?=a*b))*` CAP/3/CAP;
  `a+(?=a*b)` CAP/3/CAP; `(?:a(?=a{0,3}b))*` 6/6/6; `a+?(?=a*b)` CAP/CAP/CAP.
- `git diff --stat 2930c53ba c6b5f7a1b -- src cli lib memfn/src | wc -l` -> 0; same over `tests` -> empty.

## FINDINGS APPLIED

r126 answer level (all FIX-NOW, applied):
- A1 (SIMULATE-1, -2): applied: new §3.9, the reverse pass as its own case (min accept value, min(pos + dist) scan,
  below-`search_from` RESOLVE phase via a twin column, END view at 0, order-free min-dist dominance, after-reach
  priming); direction column on the ACCEPT and subsumption tables (§3.4); checked on the model (611,290 cases, 0
  wrong); a single-rule plant with a failing witness per rule (§3.9 table, §6.3).
- A2 (SIMULATE-3): applied: new §3.10, the declared seed-site list (8 sites) with a PRIME / DECLINE column; one
  emitted priming table serves every PRIME site; a trigger for turning a DECLINE into PRIME; the list is a floor
  for the re-check's anchor lens.
- A3 (PREMISE-9): applied: `product` declines `A_ATOMIC` (§2.1, §2.2, §3.3, §6.1).
- A4 (PREMISE-15): applied: the wrap takes its gate as an INPUT; the checker passes NONE (§3.1).
- A5 (PREMISE-1, -16, COMPLEXITY-4): applied: three dedup/prune sites named and keyed on (state, payload); a
  tentative accept never sets `cl.accept`; scratch sized by entries and charged to K7 before interning (§3.2).
- A6 (PREMISE-2, READINESS-7): applied: checker-bearing builds BYPASS the memo (island-style), content-keyed deep
  copy is the later form with a trigger; `make asan` and a dfamemo plant at U2 (§3.2 item 6, §6.3).
- A7 (PREMISE-3): applied: reach columns in characters / bytes before / bytes after (§2.1).
- A8 (PREMISE-4, CONFORM-7, READINESS-8): applied: two timings, one column; a plant over the deferred raise
  (§2.1, §2.4).
- A9 (PREMISE-13, CONFORM-5): applied: the island stays a per-pattern `analyses[]` row; `ctx-unstamped` dropped;
  the combining rule stated; one byte-expressibility home (§2.1, §2.3).
- A10 (PREMISE-8, READINESS-9, -10): applied: one VM_ONLY source (the `lookaround` row's column), S126 re-aimed
  (U1); the product deny in `registry_check.c`, the runner's flag hook and §4 re-pin, surviving-witness counts for
  the VM rows (U3) (§2.3, §6.3).

r126 design level:
- D1 (CONFORM-1, COMPLEXITY-3): applied as ruled: priming runs the product's joint `gchk` table over reachable
  tuples; charged to PCREC_MAX_TABLE_ENTRIES and the emit caps; FAMILY-3 quoted whole, "STORED" removed (§3.3,
  §3.6, rulings list).
- D2 (CONFORM-2, -18): applied as ruled: (a) named and accepted (§3.4); (b) recorded as a MANAGER READING of D196
  add. 2 with the ruled words quoted (§1.1, OPEN QUESTIONS); (c) reversed: `N_CLASS.mark` and its memo-key join
  ride U2 (§3.1, §5.1).
- D3 (PREMISE-10, READINESS-16): applied: PR-4 fires at U2; CHOSE a separate per-view `adist` column over a
  widened record (argued: leaves ~40 truth readers untouched, absent on checker-free machines); one compare + one
  hash helper (§3.2 item 5, G4).
- D4 (COMPLEXITY-1, CONFORM-10): applied as ruled: U3 rides [DFA-MIN-FAST]; tests/resource CPU pin in U2's gate;
  remedy (a) only if minfast slips; the "ESTIMATES BEFORE COMMITTING" departure named and argued (§3.3).
- D5 (COMPLEXITY-2): applied: the exact `gchk` projection (§3.2 item 4).
- D6 (SIMULATE-4, -5, READINESS-11): applied: forward rule drops the `dist` exception, reverse keeps min-dist
  dominance; finiteness restated; bounded twins as oracle cases; the subsumption plant moves to U6 (§3.4).
- D7 (CONFORM-15, -16): applied as ruled and widened: ONE restriction input (S7 + S21), forms with subtraction,
  per-piece reading with room for per-section restrictions; §3.7's predicate bullet superseded; the restriction
  unit a PLAN row with its trigger (§3.7, §7.2, §7.6, units table).
- D8 (CONFORM-4): applied: a verdict per register row 1, 4, 5, 6c, 15, 19, 23 (new "Register rows looked up"
  section).
- D9 (CONFORM-3): applied: e2-placement RULED a row; U4 needs PR-2 unconditionally (§2.2, §6.4).
- D10 (CONFORM-6, READINESS-5 2nd half): applied: readers read COLUMNS through an accessor, no row numbers; the
  erase column is derived (§1.2, §2.1, §2.3).
- D11 (READINESS-5 1st half): applied: U2 declares the `--list-axes` delta and the tuning.md §2.32 hunk (units
  table).
- D12 (CONFORM-10, -11, -12): applied: [POSTFACT] named as a writer (§1.3); D164 add. 2's client 8 placed against
  U6 (path-final stays client 8; the U6-vs-client-8 word is an open question) (Part 4); labels, `0`, effects
  capture given §7.5.
- D13 (CONFORM-17): applied: new Part 8, four sibling families with triggers (PLAN rows to file at landing).
- D14 (CONFORM-8): applied: the as-written slot widened to every row-1 rewrite (§1.2, §5.1).
- D15 (CONFORM-14, READINESS-15): applied: the gate stated above the goals with every mover unit and a red
  outcome; G2 by a named grep (Goals).
- D16 (COMPLEXITY-5): applied as DOC: the O(matches x reach) term named; a large-reach dense find-all cell in
  U3's timing list (§3.6, §6.3).

r126 readiness (FIX-NOW text):
- READINESS-1: applied: S746 and S1640 in U1's list with their fate (§2.4).
- READINESS-2 (PREMISE-7): applied: `splice` and `island` plants written before their sites move (§2.4).
- READINESS-3: applied: the row-WRITER plant at U1; the `look-row` plant moved to U2 (§2.4).
- READINESS-4: applied: U2's lever added to run_axes.sh's `INTERNAL_ARMS` (units table).
- READINESS-6: applied: S1307, S882, S69, S1151, S1159 and the accept readers in U2's binding checks.
- READINESS-12: applied: a witness per plant, END-view witness negative, priming as an `.rxt` startpos case,
  REACH to the product (§6.3).
- READINESS-13 (PREMISE-12): applied: the state-count check restricted to the 54 single-occurrence lookbehind rows
  with a failure predicate (units table U2).
- READINESS-14: applied: the K35 equality per stream / base / arm (§6.2, §6.3).
- READINESS-17 (PREMISE-7): applied: a plant "partition keys on accept TRUTH" at U2; S3599 no longer cited as the
  accept key (§6.3).

r126 doc level (DOC):
- PREMISE-5: applied: witness corrected, atomic-cause classification, `(?=bc)(?>a+)c` oracle shape (§2.2, §6.2).
- PREMISE-6: applied: C-5 and C-16 stated as floors with their populations (§1.3, Part 4).
- PREMISE-11: applied: the PATH reading aimed at possessify.c's two readers; "absent" excluded; the TEXT check
  worded separately (§1.3).
- PREMISE-14: applied: (a) §1.1, (b) §3.5, (c) §2.3.
- CONFORM-9: applied: (a) Part 4 quote whole; (b) D62 "MODIFIER state"; (c) arev.md, not D158; (d) §6.1 argued on
  its own, a READING TO TEST; (e) FAMILY-3 whole; (f) D67's parenthesis; (g) D195 "can be SLOWER"; (h) two
  phrases quoted separately (§3.7).
- CONFORM-13: applied: S16/S30 decided (no part mechanism added; A-REV S3's lane picks), S17/S29 owner and
  trigger, S5 location (§7.1, §7.3, checklist).
- Process changes (process.md) and r125's CRITIC COMPLETE marker edit: not this lane's (ruled for the next
  skill-edit lane).
- r126 rulings (a)-(e) on rev 0's questions: folded (PR-2 at U4 only; lever text not an abi event; `A_BOOL`
  placeholder; U1 separate; the D193 classifier by a separate D27-style author, §6.2 unchanged in spirit).

r125:
- F1: applied: span rows first in the resolution table (§3.4).
- F2: applied: (a) context nodes lower to the stretch's ends (§1.3, §3.3); (b) a non-span obligation at TEST is
  refused upstream (§3.4); (c) the formability query on every definition and both error sites (§7.2).
- F3: applied: the nested-body builder contract and a predicate trigger (§1.3, §3.3, §6.1).
- F4: applied: (i) both and-edge-mark sides as step rules (§5.4); (ii) the doubled-alphabet checker (§3.3);
  (iii) left REQ-OPEN (§5.1); (iv) `N_CLASS.mark` at U2 (§3.1).
- F5: applied as DOC: the stop set per direction, both answers expressible (§5.4, §7.3).
- F6: applied: the widened slot keeps a row-1 lookaround's origin; the place-walk re-calls the one walk (§1.2).
- F7: applied: the restriction input, forms, refusal content, lockstep/lazy target values, rungs to disable,
  "regex text" scoped outside programs (§3.7, §7.2).
- F8: applied: the predicate trigger and unit for unbounded `^A`; the split admission EVALUATED: WHOLE mode
  admits unbounded bodies (TRUE), "non-path-final needs no distance" FALSE in general (hand-worked
  `a(?=b*c)b`) (Part 4).
- F9: applied: the payload as a member table (§3.2 item 3), §7.5 labels and conditions, the modes sentence (§7.2).
- F10: applied: the `span` row with VM column "refused" (§2.1).
- F11: applied: the (before, after) byte reach; reverse priming cites the after-reach; a "reverse priming
  skipped" plant (§2.1, §3.6, §6.3).
- F12: applied: three origins as parse inputs (§5.1, §7.2); `(?^)` left as the queued PLAN question.
- F13: applied as DOC: REQ-OPEN list completed, each item given a site (rulings section).
- F14: applied as DOC: the charter quoted whole (Part 4); D196 add. 2 quoted with "each oracle-tested" (§1.1);
  D193's line called "Revisit when" (§6.2).
- F15 (NOTED, routed via r126): applied with D6 (§3.4).

## OPEN QUESTIONS

1. D196 add. 2's reading (MANAGER READING for the owner): "lowered to intersection-family nodes" read as lowered
   into the one product mechanism whose node comes with its first writer (§1.1).
2. U6 vs D164 add. 2's client 8 for an unbounded PATH-FINAL lookahead: this rev gives U6 the mid-path population
   only; manager's or owner's word (Part 4).
3. Still with the owner: compare-means; vm-fallback-regex-text (scoped OUTSIDE predicate programs). Queued by the
   predicate manager: r125 F4 (iii), F12's `(?^)` PLAN.
4. For main: the model directory `docs/design/graph_form_model/` is a new committed instrument (the re-check
   round's SIMULATE lens is expected to re-run it); if main prefers it under `docs/dev/reviews/` beside r126, it
   moves with no text change except the `MODEL=` path in §REVISION 1.

## READINGS TO TEST

- The RESOLVE twin as STATES is equivalent to the model's position flag (`no_new` below `from` on a state-free
  thread list): argued in §3.9, not run; the re-check's SIMULATE lens can model the twin build.
- The seed-site list (§3.10) is complete: a grep floor plus r126's list; the anchor/readiness lens confirms.
- B3's tails declining beside an upcoming-side checker (§3.1) loses no B3 mover that is also a row-3 mover's
  artifact today (none can be: those artifacts are VM today), and B3's decline path exists as endmark.md §R says.
- A capture-free lookaround's atomicity is unobservable in mid-path positions (§6.1), argued from "nothing can
  backtrack into it"; U3's oracle cells with `(*napla:` / `(?*`.
- The widened `u.ctx.written` (atomic copies kept) changes no answer of callout.c:128 / altnf.c:471 (§1.2).
- The checker wrap with gate NONE is exact on valid UTF-8 (self-synchronization, PREMISE found TRUE) and pcrec's
  UTF validity check keeps invalid subjects away from it.
- The `gchk` projection (§3.2 item 4) is exact (COMPLEXITY-2's argument and model; not re-run by this lane).
- The WHOLE-mode split admission for unbounded `^A` (Part 4) and the `a(?=b*c)b` counterexample to the
  non-path-final half (hand-worked; python `re` answer (0, 2) by hand, not run).
- The M-1 denominator: r126 reported 128,455 cases for all1, this lane's run of the same file 154,708 with the
  same 1,590 wrong (reading: the pool was extended after r126's TOTAL line; not traced).
- E2's DFA column equals endmark.md §2.2's `ACC(b)` in language and end (§6.4; U4's oracle).

## SELF-CHECK

- Every finding id of both reviews has a line above (r126: A1-A10, D1-D16, the nine READINESS items, the six DOC
  items, the rulings (a)-(e); r125: F1-F15).
- The priority order of the brief was followed: A1 first (designed, modelled, 0 wrong, plants with witnesses),
  then A2-A10 and F1/F2/F6/F11, then D1-D10 and F3/F4/F7-F12, then readiness and DOC.
- Stays inside ARCH's site map; departures named: D2 (a) accepted, (b) a reading, (c) reversed to ARCH's shape;
  CONFORM-10's estimate departure argued; the B3 non-combination is a declared new rule inside S26 (READING).
- No REQ-OPEN item decided: and-edge-mark has both step rules, F4 (iii) and `(?^)` untouched, compare-means and
  vm-fallback untouched, U6 vs client 8 put as a question; the WHOLE-mode split is a PLAN with a trigger.
- No edit under `src/`, `cli/`, `lib/`, `memfn/src/`, `tests/`; no build go assumed; no compiler run.
- Spec cited by section (tuning.md §2.32), plan rows by tag; no file-and-line cite of `docs/spec/` or plan.md.
- The model was extended only by new `Opts` members (`rev1`, `rev_prime`, `rev_nonew`) whose defaults keep the
  critic's behaviour; `run.py` gained a `BORACLE` env override and `one.py` a relative path, nothing else.
