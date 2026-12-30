# Review r428: memfn-hoplimits-design (design mode) — DRAFT with PROPOSED dispositions

Coordinator: crit-memfn-hoplimits-design (opus), 2026-12-30, 10:52-11:30. Critic texts, the verifier's file and
COMMON beside this draft in `review/`.

## Subject

- `docs/design/memfn/hop_limits.md` rev 1 AND the DRAFT rule `docs/dev/lanes/r68time_rule.md`, commit 87dc78fc7 on
  lane/memfn-r68 (head e8d72c96f at the freeze, docs only over the build commit). Build commit: origin/main 129b49c1d
  (no `src`/`cli`/`lib`/`memfn/src`/`tests` byte differs). Client: walk_loop.md rev 1 (R-67, 310a900e4, under r425).
- Evidence re-run at setup on the review tree (gcc-16 build): `rate.txt`, `esh_by_analysis.txt`, `kern.txt`, `hop.txt`
  reproduce EXACTLY; `r68_pop.tsv`'s sha256 equals the rule's. The byte corpus input of `hors_census.py` was rebuilt
  (6,523 distinct = the design's count; the design names no command for it, COORD-2). `hors_census.py` and `gen_pop.py`
  re-runs: NOT RUN (the Mac suite lock stayed held by r64u3fix from 09:13 through the round; the job was cancelled
  unrun). Partial reproduction by the critics instead: esh recomputed all 84 (a) rows' E[sh] and band equal to
  `r68_pop.tsv`; rule recounted every band. hors_sites.tsv's 59 sites and gen_pop's exclusion counts are NOT re-derived.

## FREEZE NOTES and FREEZE DRIFT

- FREEZE NOTE: at the freeze neither D251 (decisions.md) nor R-68 (requests.md) had a record; the kit rulings (one
  landing two rows; unit stays written compares; a compiler split of (a) is brought back) are by message only.
- FREEZE DRIFT (landed on origin/main during the round, cd37d49dd..ac1fed6d7; origin/main now a8c7020f0): D251 (with a
  main CORRECTION), D147 add. 8.4, D250, R-68's text and "R-68: main's answers to hop_limits.md rev 1's questions".
  HAND MAPPING (what each settles / reopens, per finding):
  - main's answer "expected shift: main agrees ... r428 judges it": stands; ESH-1/ESH-2 are that judgement.
  - `r68-floor-split`: "DESIGN and time it as a pair ... SHIPPING two different floors waits for the owner's answer
    (`table-by-compiler`) ... the floor's row must be droppable without touching the jump's". SETTLES §3.4's ask (S is
    designed and timed). SHARPENS FLOOR-4: at 20 of 84 (a) rows gcc's W arm IS (b)'s table text, so dropping the floor
    row moves what the jump's limit was judged on. Reopens FLOOR-6's "clang < 6" line (unbuildable until the owner rules).
  - Main's rulings by message to the coordinator after hand-back (no longer OPEN), the same as the requests.md answers:
    `r68-floor-split` floor PAIR by R-67's `#if` designed and timed, the floor row DROPPABLE without touching the jump's
    ("test that separability": FLOOR-4 is that test; as designed it FAILS at 20 of 84 (a) rows on gcc);
    `r68-pop-r67` accepted.
  - `r68-pop-r67` ACCEPTED (R-67's list excludes r68_pop.tsv): SETTLES RULE-9 part 1; parts 2-3 stand.
  - `\w`: settles `r68-w-unit` (§9.3) as the design recommended.
  - R-68 LIMIT "no loss on clang is accepted unseen ... do not split by compiler without asking": SUPPORTS ESH-3/ESH-4
    case 7 (the (a) line when compilers differ must stop the landing, not default).
  - R-68 REPORT "cycles for each text before and after with the noise beside, not percentages alone": makes RULE-10 a
    FIX-NOW (the rule reports ratios with a percent null).
  - R-68 DONE WHEN "the switch's `cover` cells pass with all twelve patterns, which main times" and "clang there or on
    the Mac": NEW, see COORD-1. "windows of 2 to 8 bytes": held (42 of 84 (a) rows have k <= 8; E5/E6 need longer).

## Lenses as run

| lens | model | question | why chosen | state |
|---|---|---|---|---|
| esh | opus | Does limit (a) (E[sh] >= v) decline exactly where the hop loses and keep hex8-class jumps, on both compilers? (+ (a) verdict drill, goals, sibling/general form) | premise + simulate on the new measure; the launcher's first two tests | complete, 14 min |
| floor | opus | Is limit (b) right on both loops/compilers, and do its denies restore the base bytes? (+ (b) verdict drill, ruling check) | premise + contract + ruling on the (b) row and the client R-67 text | complete, 11 min |
| rule | sonnet | Can r68time_rule.md decide BEFORE data on unseen patterns? (+ owner-quote check, -O3) | measurement: population, VOID/INCOMPLETE, marks fixed | complete, 8 min |
| verifier | sonnet | every CONFIRMED finding that changes the design, independently | standard | complete, 5 min |

## Which lens caught what

esh: the measure's premise (ESH-2, the round's top finding), the cap vs analyses (ESH-1), the compiler forecast (ESH-3).
floor: the C6 null band (also rule), the arms' crossing (FLOOR-4), R-67's checks (FLOOR-5), S6007's dead net.
rule: the unseen population is not unseen (RULE-1/2), VOID/marks undefined (RULE-5/6), -O3 (RULE-7).
Overlaps: FLOOR-1 = RULE-3; ESH-4 case 6 ~ RULE-5; FLOOR-6 band 5 ~ RULE-4.

## Findings (PROPOSED dispositions)

### Limit (a), the measure

- **ESH-2 (CONFIRMED, verifier HOLDS as counts) design, top.** E[sh] under the byte-rate is the skip on text where the
  window MATCHES; a search spends its time where no window matches. For a class window C{k} with no assertion, failing
  text has a breaker in every k bytes, and the breaker's shift is k: `[^\n]{32}` (the design's showcase decline, E[sh]
  1.31) realizes 3.4 to 32 bytes a probe on failing text (verifier: near 32.00, re-wrapped prose 3.37), while the declined
  walk reads 8-15 verify bytes a byte there. Only windows whose breaker is an ASSERTION (`\b(\w\w)\b`) keep the ~1 skip the
  proxy predicts. E0 holds 6 such C{k} rows, so E0 likely fails and (a) reads DROP, discarding cause 7's cure; or, landing,
  it declines `[^\n]{17,25,32}` where the hop wins. **FIX-NOW**: compute the fact on the failing text the hop walks (e.g.
  the rate renormalised so the window's breaker mass is at least 1/k; or a per-probe price with stop mass x verify against
  the walk's), band the population on that figure, and have the rule report per row (E[sh], stop mass, k, has-assertion).
- **ESH-1 (CONFIRMED, HOLDS) design.** At v = 6 (a value the rule can land, and its cap) hex8 declines under `log`
  (4.371) and `weblog` (5.582); under `default` it keeps by 0.009 (6.009 vs 6000 x1000). "Long windows such as hex8 are
  to keep the jump" has no analysis qualifier. **FIX-NOW**: cap at the least hex8-class E[sh] over the shipped analyses
  (today the set becomes {1.5, 2, 3, 4}) or state the promise per analysis, add a keep-witness per shipped analysis, and
  list flips at every candidate value in §7.3 (not only at 2).
- **ESH-3 (SUSPECTED forecast from cited figures) design.** Break-even E[sh] = the chain (~10 cycles a probe) over the
  decline's cost a byte, which is the loop beside it: gcc after R-67 ~1 c/byte (forecast ~8-10, so gcc lands at the cap),
  clang's today loop 1-3 c/byte, and on clang the decline is cause 7's "one step" state only (12,338-class), not the cure.
  §2.5's "one value is expected" contradicts "either change alone does not cure it" and R-68's FACT "clang ... was not
  tried with either change". **FIX-NOW (text)**: forecast per compiler in §2.5, say clang gets one of the two changes, and
  say the cap, not the corpus gap, is gcc's likely decider.
- **ESH-5 (CONFIRMED by reading) design, standing questions.** E[sh] is argued as a PRICE but homed as a DENSITY beside
  `kit_mass`; kit.h already draws that line and `mf_search_cost` (PRICE_WALK) is the price family's one home. Unlocks: the
  probe-choice row (same date) must compute the fact at the chosen probe; "D-hors at non-REPORT sites" needs a hop price.
  **DOC now + PLAN**: §2.3 names the price home and why this threshold is not in it; a PRICE_HOP row is the general form,
  triggered by ESH-3's per-compiler difference or the probe-choice row.
- **ESH-6 (CONFIRMED by reading) doc.** Goal 4 is written for (b) sites only; (a) is one compiler-agnostic constant, so
  "4 over 2" is missing and goal 2 is served under `default` only. **FIX-NOW (text)** with ESH-4 case 7.

### Limit (b), the floor

- **FLOOR-1 = RULE-3 (CONFIRMED, HOLDS) design, blocks (b).** At band C6, C (`--memfn=no-byte-table-low`, "floor 6
  everywhere") and T (the U1 text) are the SAME program: the C6 rows already read `st[256]` today (r68_111, r68_127,
  r68_131). The census drops all 30 C6 rows (INCOMPLETE, the whole run VOID) or, kept, T/C = 1.00 fails mark A, and both
  verdict clauses need band 6 to PASS: no LAND AT is reachable. Also no T is named for the C2 controls.
  **FIX-NOW**: a compare arm by text at 6 (kern.py's OC, checked against `--memfn=no-byte-table`), or band 6 a
  null/control outside every mark and verdict clause with its own stated role.
- **FLOOR-4 (CONFIRMED; verifier PARTLY: 20 rows, not 18) design.** At 20 of 84 (a) rows (E0 4, E2 3, E3 3, E4 4, E5 5,
  E6 1) the declined walk is B-walk at 4-5 compares, so on gcc (a)'s W IS (b)'s T: open choice 3's "the arms do not share a
  program" is false, and main's answer requires the floor row droppable without touching the jump's. Also `byte-table-low`'s
  "the build before, byte for byte" holds only against R-67 LANDED and only where (a) moves nothing; at a crossing row only
  both denies restore it. **FIX-NOW**: judge (a)'s W with `--memfn=no-byte-table-low` too (the jump's verdict then stands
  alone), name the build before as R-67 landed, and state the two-deny restore.
- **FLOOR-5 (CONFIRMED, HOLDS on quotes) design.** §8 puts "the floor pair in `walk_table_holds`", but that predicate
  has no compiler input and picks the whole row (file-scope table + WV), so a lower value there makes clang's `#else` arm
  read the table. The 4-5 table is a mode of R-67's WL writer. And R-67's `walk-loop` shape form ("exactly the WT line, the
  five lines of the `#if`", "the gcc arm ... from the WV body's stop test", "a WL use at a five-compare walk is red") and
  S5995 go red at every (b) site; §6 does not re-word them. **FIX-NOW**: home in the WL writer (walk_table_holds stays 6),
  name the row/trace it reports, re-word R-67's shape form and re-aim S5995 (S6009 owns the opposite sense).
- **FLOOR-6 + RULE-4 (CONFIRMED by drill/reading) design.** (b) verdict: 4P 5P 6F gives DROP where it should go to main;
  clang LAND AT n < 6 has no buildable form (and now waits on `table-by-compiler`); clang 4 AND gcc 4 sends no word though
  the form changes. On gcc, band 5's C is today's two-step loop and T is R-67's loop with the table: TWO axes (loop and
  stop test), so band 5 judges the pair, not the floor. **FIX-NOW**: "C6 fails -> main"; "any clang n < 6 -> main, not
  built by U1"; say band 5 judges loop + table on gcc (or add R-67's loop over compares forced at 5 as a third program).
- **FLOOR-2 (CONFIRMED, HOLDS) maintenance.** S6007's net (a clang `-Werror` compile) never runs: the matrix resolves GNU
  gcc (cc_resolve.sh), gcc does not warn (the table is used by the gcc arm); clang reds 5 of 5. **FIX-NOW**: name a net that
  runs (the clang token census wired into the row, or `CLANGGEN=1`/`CC=clang` for that row). S6005's witness is unnamed
  (SUSPECTED weak): name one corpus row reaching a 4-5-compare walk with the dropped byte.
- **FLOOR-3 (CONFIRMED, HOLDS) doc.** The cure's `([aeiou])[bcdfg]...` walks 4 compares, not 5 (`([^a-z ])` 4 too), so
  gcc's 5 has no x86 datum; §3.1's clang parenthesis swaps K and R (the TABLE ran 6.01, the compares 8.01).
  **FIX-NOW (text)**.
- **FLOOR-7 (CONFIRMED, HOLDS on quotes) doc/D149/D80.** The gcc floor has no named constant or PROVISIONAL label
  (WF_WALK_TABLE_CMPS reads "MEASURED ... LAND AT 6"); options.def's `byte-table` line ("six compares or more") and
  tuning.md §2.65¶4 are not in §6's hunks. **FIX-NOW (text)**.

### The rule

- **RULE-1 (CONFIRMED, HOLDS) design.** The population holds patterns job 588 TIMED for E[sh] (s3_evidence/esh_588.tsv):
  r68_017 `[0-9a-f]{7}`, r68_059 `[a-z]{6}`, r68_077 `[0-9a-f]{8}`, and r68_023 `[a-z]{4}` from pick_esh_588.py's HAND list;
  s3_evidence is absent from EXCL_FILES. **FIX-NOW**: add s3_evidence (esh_588, sample_588, pair_588, HAND+FORCED), r27b's
  job-581 cells, r66time cells, losswhy's and the cure's named patterns; regenerate; re-pin the sha and counts; state the
  census of earlier lists as a checked grep, not a hand list.
- **RULE-2 (CONFIRMED) doc.** "Seen before ... counts only, no time" omits job 588's E[sh] timing (D-hors vs D-one at 12
  sites, hop wins from E 3.15 up, loses at E ~1.0), which is data on (a) itself and the trigger ideas.md names.
  **FIX-NOW (text)**: list it; say the population is unseen by pattern, not by question.
- **RULE-5 + ESH-4 case 6 (CONFIRMED by reading) design.** "A cell is one pattern, text, cell (...)" is circular; the
  VOID unit, the floors' "cell" vs INCOMPLETE's "whole run", the `short`/`cold` null without a limit, pooling of a re-run,
  and a VOID band read as "does not PASS" (so v is set by noise) are all left to choose after data. **FIX-NOW**: one unit
  (leg = box, compiler, -O; cell = row x text x leg), which states stop which verdict, a limit for the absolute nulls,
  loopmend's no-pooling/no-third-run sentence, and "a VOID band at or below the first failing band makes the line VOID".
- **RULE-6 (CONFIRMED by reading) design.** "loopmend's, word for word" is not: the mean kind and `natural`'s definition
  are dropped, B's "each text" includes `cold` (which loses by construction), the 2 %/5 % rounding is unstated, the C2
  controls feed no mark. **FIX-NOW (text)**.
- **ESH-4 (CONFIRMED by drill) design.** (a) verdict: E5 passing above a failed E4 sends no word to main; gcc and clang
  lines that differ leave (a)'s landing undecided (one constant, no `#if`); a clang-only Mac veto's reach on gcc is
  undecided. **FIX-NOW**: word to main whenever E5 or E6 passes; differing lines or a veto on either compiler stop (a)'s
  landing and go to main (R-68 LIMIT; the kit ruling "brought back, not designed").
- **RULE-7 (CONFIRMED by reading) design; the launcher's "-O3" question.** -O3 "read beside" has no consequence and the
  Mac veto names no population. pcrec has no -O of its own; users compile at -O3 as readily as -O2. **FIX-NOW**: -O3 a
  no-only veto of the Mac's kind (a stated mean/cell limit), and the veto read over the rows the verdict would move.
- **RULE-9 parts 2-3 (CONFIRMED) design.** Bench drops by pattern only (everything else by pattern and search text); 12
  rows a band against a floor of 10 with drops after the freeze: three drops in one band make the run INCOMPLETE.
  **FIX-NOW**: spare rows in sha order (e.g. 16/36, the first 12/30 after drops judged), bench equality by search text.
- **RULE-10 (CONFIRMED) design, now binding.** R-68: "REPORT cycles for each text before and after with the noise beside,
  not percentages alone"; the rule's figure is a ratio with a percent null. **FIX-NOW**: result.tsv and the report carry
  each arm's cycles (H, W, H2; C, T, C2) per text with the spread in cycles beside the ratio.
- **RULE-8 (SUSPECTED)**: the T maker is checked only on rows where the kit writes the table (>= 4 gcc, >= 6 clang), not
  on the 3-compare rows it is used on. **NOTED -> U1 code round (r429)**: run the maker's control at 3 too.
- **RULE-11 (doc)**: the value list differs between hop_limits rev 2 §0 ({2,3,4,6}) and the rule ({1.5,2,3,4,6}); the
  header's "the two-byte hop" is D251's slug (now recorded: "two-byte-hop: go ahead"). **DOC**.
- **RULE-12**: summary of what is still to pick before the freeze (covered by the items above). **NOTED**.

### Coordinator's

- **COORD-1 (FREEZE DRIFT, CONFIRMED by reading) design.** R-68's DONE WHEN, pushed mid-round, includes "the switch's
  `cover` cells pass with all twelve patterns, which main times" (and D251's correction: the switch waits for R-67 and the
  jump's limit). hop_limits rev 2 §8 U2's done-when does not name it; `cover` appears nowhere in the design. **FIX-NOW
  (text)**: U2's done-when names the cover cells (main's) as the landing's gate for (a).
- **COORD-2 (CONFIRMED) doc.** `hors_census.py` reads a PATS.tsv the design names no command for (the coordinator rebuilt
  it from `--list-source`, 6,523 = the design's count). **DOC**: the command beside the number.

## Answers to the launcher's tests

- Expected-shift derivation and inputs: the sum is computed right from `hors_table`'s output (held, 6 x 3 analyses), but
  the input rate is the wrong population for C{k} windows (ESH-2); ranking holds coarsely (Spearman 0.95-0.98) but not at
  band edges. hex8 keeps at every candidate under `default` only (ESH-1).
- Limit (b)'s forecast: gcc 4 on R-67's loop held on two x86 4-compare cells (not 5, FLOOR-3); clang 6 held (loopmend
  clang cells to 1.99). The rule cannot return either value as written (FLOOR-1).
- Decide before data: not yet: the population overlaps job 588 (RULE-1/2); VOID/INCOMPLETE are census-read for floors
  and answers but the unit and remedy are undefined (RULE-5); the marks are not fixed (RULE-6); drops can sink a band
  (RULE-9).
- -O3: should decide as a no-only veto (RULE-7).
- Deny rows: caller-facing (held, D195/D144 house form); base bytes restored at pure (b) sites against R-67 LANDED, not at
  the 20 crossing rows with one deny (FLOOR-4); abi none held (D207).
- Cause 7: honoured on gcc for `\b(\w\w)\b` (W = R-67 loop + table, both changes); not on clang, where the decline is one
  change only (ESH-3), and (a)'s judgement rides on (b) at 20 rows (FLOOR-4).

## PROBED-AND-HELD (union; counts in the critic files)

E[sh] summed from the emitted table equals the census at 6 patterns x 3 analyses; "at 2 every two-position window
declines"; static corpus ranking agrees with the E[sh] split on the non-stop path (30 sites, 3 compilers); population
banding reproduces (84 rows, 168 compiles); §3.3's form compiles clean on gcc-16 and both clang targets at -Wall -Wextra
-Werror, clang tokens unchanged (5 sites); the 5-compare gcc loop is one-loop shaped with the table (no bit-test fold);
abi none; caller-facing class; earlier-list census 2,583 patterns / 17 sources: only s3 overlaps; r67design's population =
u2time's (excluded); owner/main quotes word-equal (RULE-11). Witness sizes: k 2..40, compares 1..8, texts 256 KB.

## By-id completeness

esh: ESH-1..6 (ESH-3 SUSPECTED). floor: FLOOR-1..7. rule: RULE-1..12 (RULE-8 SUSPECTED; 11, 12 notes). verify: ESH-1,
ESH-2, FLOOR-1/RULE-3, FLOOR-2, FLOOR-3, FLOOR-4 (PARTLY, 20 not 18), FLOOR-5+7, RULE-1 all HOLDS. Reading-only items
(ESH-4/5/6, FLOOR-6, RULE-2/4/5/6/7/9/10) verified by the coordinator against the frozen texts. Count: 25 items, 20
FIX-NOW, 1 PLAN (+DOC), 2 DOC, 2 NOTED; 0 answer-level (the design writes no code); 2 that would change (a)'s verdict
(ESH-2, ESH-1), 1 that blocks (b)'s (FLOOR-1).

## Lessons for the guide

- A density measure taken under a GLOBAL byte-rate prices the text where the pattern matches; a search's cost lives in
  failing text. Any "expected X under the rate" limit gets a drill on the failing text of its own population (ESH-2).
- A rule whose control band is defined by the floor it tests (C = "floor 6", T = default) has no contrast AT the floor:
  check each band's two arms are different programs at setup (FLOOR-1, found by two lenses).
- When a design's two limits share a fallback text, check the arms of one are the programs of the other (FLOOR-4).
- Freeze drift landed the request text and main's answers mid-round; the hand mapping turned one answer into a sharper
  finding (FLOOR-4) and one new item (COORD-1). The launcher's `git fetch` right before hand-back is worth keeping.

## RULINGS (kit manager, 2026-12-30 ~11:45)
- **Verdict:** REVISE to rev 2.
- **Dispositions:** every PROPOSED disposition is ACCEPTED, with these settlements:
  - **ESH-2:** rev 2 measures the hop's advance where the search spends its time, on text with NO match at the window, not under the byte rate alone. It derives the measure from the hop table against the analysis's per-byte distribution conditioned on a failing probe, or replaces it with a better-founded one, and shows the lowest-band rows' new values. If (a)'s form changes, say so plainly.
  - **ESH-1:** hex8-class windows must keep the jump under EVERY shipped analysis (default, log, weblog) with margin. The cap or the measure changes to make that true, with the margin stated.
  - **FLOOR-1 / RULE-3:** at the band where C and T are the same program, that band is a NULL row, not judged.
  - **FLOOR-4:** as proposed, (a)'s W arm is timed with `--memfn=no-byte-table-low`, so the jump's verdict stands alone, and both denies together restore R-67's build.
  - **RULE-7:** -O3 is a no-only veto.
  - **COORD-1:** U2 names the cover cells, as R-68's done-when says.
- **Not run in the round:** the coordinator's evidence re-runs (hors_census, gen_pop) were blocked by the Mac lock. Rev 2 re-runs them in full.
- **Main's later evidence** (~11:55): `\b(\w\w)\b` today 5,506 cycles; the jump 20,517; today's table loop 4,130; the one loop with the table 4,134. So the jump limit alone mends it. Rev 2 must keep that pattern below the limit under the corrected measure.

## ADDENDUM: RE-CHECK of rev 2 (5a0fc91b8), 2026-12-30

# Review r428 addendum (RE-CHECK): memfn-hoplimits-recheck (design mode). DRAFT with PROPOSED dispositions

Coordinator: crit-memfn-hoplimits-recheck (opus), 2026-12-30, 12:10 to HANDBACK. One critic (opus), as the launcher
asked, plus coordinator checks for focus (2) and (4) and a verifier. The critic text, `verify.md` and COMMON are in
`review/` beside this draft. File it as an ADDENDUM to r428, not as a new number.

## Subject

- `docs/design/memfn/hop_limits.md` REV 2 and the DRAFT rule `docs/dev/lanes/r68time_rule.md` rev 2, commit 5a0fc91b8
  (lane/memfn-r68 head at the freeze; `git rev-parse` by the coordinator). Rev 1, reviewed by r428: 87dc78fc7.
  The diff is shipped as `R/subject/rev1_to_rev2.diff` (965 lines).
- Population `r68rev2_evidence/r68_pop.tsv`: sha256 f41e87498f65d7127154e93dac7b9a9d532877b2183422b53b9d43ec1e661879,
  EQUAL to the rule's pin.
- Build tree: no `src`/`memfn/src`/`cli`/`lib` byte differs from 129b49c1d (the design's source). origin/main at the
  freeze: a8c7020f0 (decisions.md last moved at ac1fed6d7).

## FREEZE NOTES and FREEZE DRIFT

- FREEZE NOTE: D252 (the owner's rule, R-D252/R-D252b) and R-D252c, R-5 and R-6 have NO record in decisions.md at
  origin/main a8c7020f0 (it ends at D251). Their only record is `worktrees/r68design/docs/dev/lanes/r68design_rulings.md`.
- FREEZE DRIFT / HAND MAPPING: R-6 (main, "table-by-compiler is ANSWERED (D252): per-compiler limits are allowed inside
  the macro, each shipped only as the rule confirms it for that compiler. The row from 3 to 8 is accepted by main.")
  postdates the subject's text. It SETTLES hop_limits rev 2 §9 open question 1 and the sentences that still say "SHIPPING
  two different numbers waits for the owner (`table-by-compiler`)" (§0 :37, §3.3 :271, §8 :436) and the rule's "lines
  that differ ship only on the owner's answer `table-by-compiler`" (rule :163). It settles §9 question 2 (the cut at 3)
  via R-5 and R-6. It REOPENS nothing. Text-only update (see DRIFT-1 below).

- FREEZE DRIFT (landed on origin/main during the round, a8c7020f0..a75e7dc30, none merged into the lane): D252 is now
  RECORDED (0fcd43863, 4b2944042, 6c8576787), with the four points of R-D252/R-D252b and "his observation on processors"
  (not a ruling). Its "Follows (main's reading)" still describes the 4-5 form ("up to 3 the compares, 4 and 5 a form ...,
  6 and up the table"); the one-row 3-8 shape rests on R-D252c (requests.md 358b95569, "a suggestion and not a ruling")
  plus R-5/R-6 by message. HAND MAPPING: settles the FREEZE NOTE above for D252 itself; reopens nothing in the subject,
  but the 3-8 shape's record is R-6 only (main may want it in D252 or R-68's text). requests.md also gained "R-67: after
  review r425" (LOOP-7: "R-67 covers 1 to 4 compares only; table walks keep today's text"), which the subject's lane
  had via c36d60faf (it cites it, hop_limits rev 2 l.307) but did not apply: see COORD-R2.

## Lenses as run

| lens | model | question | why chosen | state |
|---|---|---|---|---|
| esh | opus | Can E_fail's stated low bias move a site or a band of the rule across the limit in either direction? (a) per site, with the fixed point; (b) per band, with FLOOR-4's floor-denied W; + r428 ESH/FLOOR-4 status | measurement + simulate on the new measure; the launcher's focus (1) and (3) | complete, 9 min |
| coordinator | opus | focus (2) the floor's shape (D252, size, near-cap, arms) and (4) the rule (unseen population, VOID/INCOMPLETE, -O3, cover cells) | the launcher named ONE critic; these are reading and census checks | done inline, recorded in `.coord/` |
| verifier | sonnet | V1-V6, every CONFIRMED finding that changes the design or the rule | standard | complete (V3 run inline by the coordinator) |

## Which lens caught what

esh: the replay's scan is not the driver's (ESH-R1), the rule's verdict is set by one k = 5 row on `near` (ESH-R2, the
round's top finding), the k = 2 windows' hop cannot pay (ESH-R3), FLOOR-4's W direction (ESH-R4).
coordinator: the earlier-list census misses three judged rows (COORD-R1); the shape's 6-8 band and the C6 null assume
r67design's prototype R-67, not R-67 as amended (COORD-R2); the bound's cost, the near-cap sibling and the two
numbers' home (FLOOR-R1..R3); R-6 text drift (DRIFT-1).

## Findings (PROPOSED dispositions)

### Limit (a)

- **ESH-R2 (CONFIRMED as counts and rule reading; verifier V2 HOLDS; times estimated) design, TOP.** The rule's verdict
  for (a) is set by band composition, not by E_fail. `near` for (a) is "k-1 window bytes then a breaker"
  (r68time_rule.md:92); on it the hop's probe lands on the breaker every time and advances exactly k with no verify
  read, while the decline exits at k-1 of every k bytes and verifies. Mark D allows NO made cell over 1.50
  (r68time_rule.md:139), a band PASSES only when every mark holds (:143), and "E0 does not pass: DROP" (:151-152). E0's
  first 12 rows are all k = 2 except r68b_006 `(?<![0-9])[^\n\r]{5}` (rank 7, W stratum, B4, E_fail 1.349): V2 counts
  0.200 hop probes a byte and 0 verify reads (advance 5.00) against 0.80 walk exits a byte and 2-3.8 verify reads a
  byte; with COMMON's anchors W/H on `near` is about 2 to 4.6, and the walk alone at 4 compares (2.0 c/B) is already
  1.5. So (a) reads **DROP**, and `\b(\w\w)\b`'s cure (W/H 0.20 by main's reading) goes with it. If the dry run drops
  006, E0 passes and E1 fails on its k >= 3 rows (017 k3, 018 k5, 020 k5, 026 k14), giving 1.4: one row's k decides.
  The design's guard (hop_limits rev 2 l.101-103, "a decline that loses them fails the band") works as written; what it
  shows is that E_fail < v cannot separate the cure from k >= 3 windows at ANY candidate, because on no-match text
  every window realizes about k, and E_fail is a figure for the text the window fails on by one probe.
  D251 itself told the owner the repair is "the jump's SHORTEST WINDOW" (slug `two-byte-hop`); the design reads that
  as an expected shift (hop_limits rev 2 l.18). **FIX-NOW (rev 3)**: the fact and the population must agree on what the
  decline can lose. Smallest form (the critic's): D-hors declines only where k <= 2 (the hop's advance never exceeds k,
  so it cannot beat a 1-2 c/B walk; V3: `..` realizes 1.50-1.63), with E_fail kept only if a k = 2 window with E_fail
  above v must keep the jump (none is known: ESH-R3); the (a) population then holds the rows the fact can decline,
  banded by what decides, with k >= 3 rows a PRINTED control. Alternative: band and decide on min(k, E_fail) with a
  stratum clause. Either way the rule gains a sentence on which made text may veto (`near` is exactly where the hop
  is designed to win). The manager rules which.
- **ESH-R1 (CONFIRMED; V1 HOLDS) doc + evidence.** `replay.py` continues at `c += sh[b]` after a MATCHING window
  (overlapping starts, replay.py:58); the rule's driver restarts at the match end (loopmend `bundle/drv.c`, `pass`).
  Under the driver's scan the stated bias vanishes on natural text: `[^\n\r]{20}` realizes 1.33/1.23/1.05/1.10
  (prose/source/log/records) against hop_limits rev 2 l.99's "realized 3.5 to 9.5"; `(?<![0-9])[^\n\r]{5}` 1.37-1.47;
  `[^\n\r]{14}` 1.12-1.29. E_fail reads common-test windows about right or HIGH on natural text, and LOW only on no-match
  made text (`none`, `near`), where they realize k (which is ESH-R2). The Spearman and median lines (:93-97) were measured
  on replay's probe set. **FIX-NOW (text + evidence)**: replay at the driver's semantics; restate the bias ("on
  no-match stretches a common-test window realizes up to k"); re-derive :93-97 and rule :173's caveat.
- **ESH-R3 (CONFIRMED; V3 HOLDS) design, folds into ESH-R2.** Per site the rev 2 placements hold with margin on
  realized advance: `\b(\w\w)\b` 1.26-1.31 on every text (below 1.4 by figure under all three analyses, 1.299 weblog the
  thinnest, 0.10); hex8 `[0-9a-f]{8}` 5.27-6.78 and `[0-9A-Fa-f]{8}` 5.23-6.66 (1.7x the cap; ESH-1 FIXED); the three
  corpus movers at 1.4 are right to decline. The other direction: the k = 2 windows just above the gap (`..`, `\N{2}`,
  `[^a]{2}(?=a|)`, `[^abc]{2,4}?`, `\w\B\w`, E_fail 1.50-1.55) keep a hop whose advance is at most 2, under every
  walk kind's break-even (6-10 a probe over 1-2 c/B). Small on natural text (matches dominate), visible on `near`-like
  text. **NOTED -> ESH-R2's fix** (a k = 2 clause declines them).
- **ESH-R4 (CONFIRMED by reading; V4 HOLDS) doc.** FLOOR-4's settlement (both (a) arms with `--memfn=no-byte-table-low`)
  makes (a) judge, at B4/B5 rows, a W that ships only if (b) does NOT land on gcc: if (b) lands gcc 4, the shipped gcc
  decline reads the table (~1.0 c/B, 4,038/4,127) where the judged W runs the compares (~2.0, 8,031/8,215). The error
  favours the hop (toward DROP or a lower v), never a too-high v; clang unaffected. Not stated in the rule.
  **FIX-NOW (text)**: one sentence in "Not said by this run"; optionally print (a) over non-B4/B5 rows beside it.

### Limit (b)

- **COORD-R2 (CONFIRMED by run and reading; verifier V6: the two premises HOLD by run, the consequence is PARTLY, an either/or that only U1's text can settle, as framed here) design, blocks (b)'s gcc legs or its restore claim.** The shape's 6-8 band and the
  rule's C6 null rest on r68design's PROTOTYPE of R-67, not on R-67 as amended. bothform.py's R is `r67(d, 'Qs')` from
  r67design's census.py at 8790619974; on `(*UCP)(?i)[[:lower:]]` (a 6-compare table walk) it writes a `_WL(` (kind
  `table`; `.coord/r67at6.py`), while R-67's frozen rule as amended (c36d60faf, r67time_rule.md:1-6, :24 "`table` (6 or
  more written compares ...) never (AMENDED): its text should not move"; requests.md LOOP-7 "table walks keep today's
  text") leaves today's text there. The shape writes, on gcc at 6-8, "R-67's one loop, stop `<h>st[*<h>p]`"
  (hop_limits rev 2 l.251-252; bothform.py `shape`, `mid` for n > 4), a loop R-67 as landed does not write at a table walk.
  Consequences, by reading: (i) the rule's C6 null (r68time_rule.md:64-65 "at 6 C's and T's machine code is EQUAL in the
  leg", :81-83) holds only if C (`--memfn=no-byte-table-low`, "R-67's text ... the table from 6") keeps a WL at 6; if
  C is R-67 as landed (today's loop) the gcc C6 rows drop, C6 falls under its floor of 12 (:66-67), and EVERY gcc leg is
  INCOMPLETE (:117), (a)'s line included; (ii) if the deny instead keeps the WL at 6+, "both denies give R-67's build at
  every site" (hop_limits rev 2 l.327-328, §5) is false at 6-8; (iii) B at 6-8 moves gcc's loop at 42 corpus sites (n = 6:
  20, 7: 19, 8: 3) with no judged band (one datum only: R-3's 4,134 vs 4,130 at a 7-compare walk); (iv) bothform's
  bytes and the "gcc tokens equal R's at 6-8" control (:303-306) are against the prototype, not the build before; and at
  5 the design already notes the same gap (:289-290). **FIX-NOW**: take R-67 as amended as the base (1-4 compares only
  in WL); either the row ends at 5 with no gcc WL arm at 6+ (the table alone, today's text, so C6 is a true null and the
  deny restores R-67 landed), or the 6-8 gcc table arm is a judged mover with its own band. Re-run bothform against R-67
  as amended (or its branch) and re-state the bytes and controls.
- **FLOOR-R1 (CONFIRMED as counts from the design's own table) size/design, NOTED.** The bound 8 buys nothing this rule
  can land: (b)'s outcomes are {3, 4, 5} or 6 = no move (r68time_rule.md:29-31), so at 6-8 no compiler's limit ever
  exceeds n and the compares arm there is dead text under every outcome: 466-528 bytes a site at 42 corpus sites (about
  20 KB corpus-wide), plus COORD-R2's moved loop. Main asked for a bound "well above every compiler's limit" (R-D252c)
  and accepted 3 to 8 (R-6), so this is the manager's: with COORD-R2's first fix (end at 5) the bound and the R-67 order
  dependency (:307-310) both go. D77 cites against building for a re-timing no rule asks for.
- **FLOOR-R2 (SUSPECTED) doc.** Near-cap (D240 add. 2): "The cap witnesses walk 2 compares, outside the row: B adds
  them nothing" (:298-299) is true of the existing witness only. A sibling with a 3-8 compare walk under
  `--window-search-width=4095` gains up to 809 code bytes and can cross the 500,000 limit to the VM; D240 add. 2 accepts
  that with a non-default option. **DOC**: name the sibling class and its worst delta (809 code bytes), cite D240 add. 2's
  bound; confirm by building one sibling at U1.
- **FLOOR-R3 (by reading) maintenance/doc.** The two limit numbers live as literals in the WL template (hop_limits.md:
  267-270), satisfying R-D252b (no table carries a value a compiler); the `#else` 6 is a second copy of
  `WF_WALK_TABLE_CMPS` (6), which stays the table floor for non-WL walks. **DOC**: §3.6 says where each number lives
  (D149 label in the template), that the `#else` value is rendered from (or checked equal to) `WF_WALK_TABLE_CMPS` until a
  clang verdict moves it, and how R-67's D252 check tells a template literal from a table row.
- **DRIFT-1 (FREEZE DRIFT) doc.** R-6 answers `table-by-compiler` ("per-compiler limits are allowed inside the macro,
  each shipped only as the rule confirms it for that compiler"). hop_limits rev 2 §0 :37, §3.3 :271, §8 :436, §9 q1 and the
  rule :163 still wait for the owner. **DOC (rev 3)**: replace with R-6's sentence; §9 q1 and q2 closed (R-5, R-6).

### The rule

- **COORD-R1 (CONFIRMED; V5 HOLDS) design.** The population is not unseen as the rule states ("none is in any earlier
  list", r68time_rule.md:10-11): three JUDGED (a) rows appear in earlier files that `earlier.py` never reads, since it
  reads only `.tsv` fields, `.py` literals and `.md` backtick spans under docs/dev/lanes and tests/memfn/timing (plus
  r428, u2time and r67list): r68b_032 `[^\n]{24}` (E2 rank 1) in review 2026-11-21 r68-memfn-bspan meas.md:95 (compiled
  to machine code for the width identity) and size.md; r68b_074 `[a-z0-9]{18}` (E4 rank 11) in
  loopmend_evidence/cand.txt:516 (a `.txt`); r68b_080 `[0-9a-f]{12}` (E5 rank 1) in memfn/docs/ideas.md:857 and
  requests.md:1071 (the D-hors/cover request's own example). None was timed as far as the files show, so no verdict
  moves, but the rule's claim and its "checked census" are wrong as stated, and more may hide in other `.txt` lists.
  **FIX-NOW**: widen earlier.py to every text file under docs/ (reviews included), memfn/docs/ and tests/memfn/, every
  extension, with a substring match beside the field match; regenerate, re-pin the sha and the counts.
- **RULE (focus 4) held, by reading:** decidable before data except as ESH-R2 and COORD-R2 say; VOID and INCOMPLETE are
  read from the census's row list and `texts.tsv`, never from the result (:117-118); -O3 is a no-only veto over the rows
  the verdict would move (:164-169); the cover cells are U2's landing gate (hop_limits rev 2 l.434-436); fresh3.tsv and job
  588 overlap: zero by pattern (coordinator census, substring, all of W/docs, W/tests, W/memfn, W/studies).

## RE-CHECK: r428 by id

| r428 id | status | rev 2 line / why |
|---|---|---|
| ESH-1 | ANSWERED | cap 3 vs least hex8 4.25 (hop_limits rev 2 l.178-183); realized 5.2+ (V3) |
| ESH-2 | PARTLY | E_fail (:79-91) fixes rare-test windows; the bias is mis-measured (ESH-R1) and k on `near` decides the bands (ESH-R2) |
| ESH-3 | ANSWERED (text) | §2.5 per-compiler forecast, cap named as gcc's decider; overtaken by ESH-R2 |
| ESH-4 | ANSWERED | rule :151-157, :115, :168 |
| ESH-5 | ANSWERED | §2.3 :157-165 names the price home; plan row [MEMFN-HOPPRICE] filed (present at 5a0fc91b8, STATE:not-started) |
| ESH-6 | ANSWERED | goals :58-62 |
| FLOOR-1 / RULE-3 | PARTLY | C6 is a null judged by no mark (rule :81-83, :145-146), but its "machine code equal" premise fails against R-67 as amended (COORD-R2) |
| FLOOR-2 | ANSWERED | S6007's net is a text check the matrix runs (§6 :399); S6005's witness named, `[[.b\]]` checked: a 4-compare walk (46, 91, 93, 98) |
| FLOOR-3 | ANSWERED | §3.1 :211, :218 |
| FLOOR-4 | PARTLY | separability holds (rule :71-75), the direction of the error is unstated (ESH-R4); the "build before is R-67 LANDED" claim fails at 6-8 (COORD-R2) |
| FLOOR-5 | ANSWERED | home in the WL writer (:272), R-67's shape form re-worded and S5995 re-aimed (§6 :375-379) |
| FLOOR-6 / RULE-4 | ANSWERED | rule :158-163, :83-85 |
| FLOOR-7 | ANSWERED | PROVISIONAL label (:269), options.def and §2.65¶4 hunks (§6 :383-387); see FLOOR-R3 |
| RULE-1 | PARTLY | a checked census now, but blind to .txt, reviews and memfn/docs: 3 judged rows seen (COORD-R1) |
| RULE-2 | ANSWERED | rule :10-22 (the "none in any earlier list" sentence is COORD-R1's) |
| RULE-5 | ANSWERED | units, VOID, stops (rule :96-125) |
| RULE-6 | ANSWERED | definitions :129-132, B without `cold`, C2 prints only |
| RULE-7 | ANSWERED | :164-169 |
| RULE-8 | ANSWERED (noted to r429) | hop_limits rev 2 l.413 |
| RULE-9 | ANSWERED | spares :46-48, bench by search text :59-61 |
| RULE-10 | ANSWERED | :103-108 |
| RULE-11 | ANSWERED | one list :27-28 |
| RULE-12 | ANSWERED (noted) | |
| COORD-1 | ANSWERED | §8 :434-436 |
| COORD-2 | ANSWERED | §2.2 :128 |

Count: 25 r428 items: 20 ANSWERED, 5 PARTLY (ESH-2, FLOOR-1/RULE-3, FLOOR-4, RULE-1; FLOOR-1 and RULE-3 one item),
0 NOT.

## PROBED-AND-HELD (union)

E_fail reproduced by an independent hand model on 8 of 8 population rows (critic) and by esh.py on `\b(\w\w)\b`
(coordinator: 1.20 / 1.15 / 1.30, flat 1.78); realized advance under BOTH scans for 8 patterns x 4 natural texts (V1,
V3); `near` counts for r68b_006 and r68b_014 (V2); E0-E2 first-12 composition (k, stratum, w_walk) read twice;
population sha256 equal to the pin; overlap census of the 260 population patterns against every file of W/docs,
W/tests, W/memfn, W/studies (3 hits, COORD-R1; fresh3.tsv and job 588: 0); S6005's witness walk (one compile); the
shape's D252 points 1-4 (§3.6) by reading: no option, probe or table names a compiler; the arms' table placement keeps
each compiler compiling only its arm (template :244-249; bothform's 86/86 warning-clean, not re-run).
Not re-run: bothform.py (93 s, R-67 branch; COORD-R2 makes its baseline the question), hors_census.py, gen_pop.py.

## Lessons for the guide

- A replay of an emitted loop must restart where the DRIVER restarts (after a match, at its end); an overlapping
  replay counts a different probe population and manufactured rev 2's stated bias (ESH-R1).
- When a band is judged by a worst-cell mark over made texts, check each band's rows against the made text built to
  favour the other arm (`near` for the hop): one row with a large k decides the whole band (ESH-R2).
- A design that makes its baseline BY A PROTOTYPE of a sibling unit must re-check it against that unit's AMENDED
  rule at the freeze: c36d60faf was cited and its "table walks keep today's text" not applied (COORD-R2).
- An earlier-list census reads every text file of every record dir, every extension; a field-only reader of three
  extensions missed a `.txt` list and the kit's own request examples (COORD-R1).

## By-id completeness (this round)

esh: ESH-R1..R4 (all CONFIRMED; R2 times estimated). coordinator: COORD-R1, COORD-R2, FLOOR-R1, FLOOR-R2 (SUSPECTED),
FLOOR-R3, DRIFT-1. verify: V1 HOLDS, V2 HOLDS, V3 HOLDS (coordinator inline), V4 HOLDS, V5 HOLDS, V6 PARTLY (premises
HOLD). Count: 10 items: 5 FIX-NOW (ESH-R2, ESH-R1, ESH-R4, COORD-R2, COORD-R1), 3 DOC (FLOOR-R2, FLOOR-R3, DRIFT-1),
2 NOTED (ESH-R3 into ESH-R2, FLOOR-R1). 0 answer-level (design only); 2 that would change a verdict line before any
data (ESH-R2: (a) DROPs; COORD-R2: gcc legs INCOMPLETE, or the restore claim false). Proposed verdict: REVISE to rev 3
(limit (a)'s fact or population, and (b)'s base R-67), not a build go.

### RULINGS on the re-check (kit manager)
- **Verdict:** REVISE to rev 3.
- **ESH-R2:** limit (a) becomes the SHORTEST-WINDOW fact D251 names: the hop is declined at k <= 2. E_fail is REPORTED beside it, not deciding. Rev 3 shows every corpus site with k >= 3 that E_fail would have declined, and brings back any that loses, with numbers.
- **COORD-R2:** the baseline is R-67 AS AMENDED (table walks keep today's text), built from R-67 U1's code, not the design prototype. Rev 3 rebases on that tip when it is handed back.
- **ESH-R1, ESH-R4 and COORD-R1:** FIX-NOW as proposed.

## ADDENDUM 2: RE-CHECK of rev 3 (46413a5c2), 2026-12-30

# Review r428 addendum 2 (RE-CHECK 2): memfn-hoplimits-recheck2 (design mode). DRAFT with PROPOSED dispositions

Coordinator: crit-memfn-hoplimits-recheck2 (opus), 2026-12-30, 15:02 to 15:45. One critic (opus) and one verifier
(sonnet), as the launcher asked. File as a SECOND ADDENDUM to r428, not a new number. Critic text, `verify.md` and
COMMON are in `review/` beside this draft.

**Proposed verdict: FREEZE (a) after named fixes. All of them are text edits to r68time_rule.md (plus a one-line fix to
the generator's self-exclusion). None needs new evidence, and the population (rows sha 7b4178bb...) does not move. Two
of them change a clause (FREEZE-1 refill per stratum, FREEZE-5 the veto's `none` threshold). FREEZE-8 needs the
manager's ruling before the freeze.** Mark E's 1.03 is sound; its stated reasons are not (FREEZE-4).

## Subject

- r68time_rule.md rev 3 (unit (a), the subject being frozen), hop_limits.md rev 3 (§2), r68floor_rule.md (DRAFT, out
  of scope), commit 46413a5c2 = origin/lane/memfn-r68 (resolved with `git rev-parse`, as expected). Rev 2 (5a0fc91b8)
  was reviewed by the first re-check; the diff is `R/subject/rev2_to_rev3.diff` (1,215 lines).
- Baseline: R-67's timed code fefe435e8. The build lands on origin/main d00a26dea (unchanged at hand-back).
  origin/lane/memfn-r67 is now 4c57fae73, which adds only a report and evidence (no `memfn/src`/`src` byte after
  fefe435e8). origin/main changed `src/` since R-67's base a8c7020f0 (K283/K284: frame.c, dfa.c, nfa.c, dfamemo.c,
  mark_finish.c, disjoint from R-67's files).
- Rulings: decisions.md and plan.md were last moved at 2316609d8. Main's R-68 entries in requests.md (d00a26dea; "the
  jump's limit after its re-check" = R-7's main half; "rev 3 read (cfca0b6ab) ... one mark before (a) freezes" = R-9)
  quote the same words as the lane's rulings file.

## FREEZE NOTES and FREEZE DRIFT

- FREEZE NOTE: the kit manager's rulings R-7 (its kit half), R-8 and the r428 re-check's RULINGS are recorded only in
  `worktrees/r68design/docs/dev/lanes/r68design_rulings.md`, a gitignored file in a worktree (last written 14:51) and on
  lane/memfn-r64's review file. Main's halves (R-7's acceptance, R-9) do have a record in requests.md. The rule cites
  "R-7", "R-8" and "R-9" by those ids. Once frozen, it will cite rulings whose only record is an untracked file.
  PROPOSED: DOC. Commit the rulings file (or their text) with the freeze.
- FREEZE DRIFT: none. origin/main, origin/lane/memfn-r68, decisions.md, plan.md, requests.md and the rulings file
  were the same at setup and at hand-back.

## Coordinator's re-run at the freeze (skill §3), under the Mac lock (15:16-15:38)

- `make_pats.py`, `census3.py` and `replay3.py` were re-run on two builds: fefe435e8 itself, and fefe435e8 with
  origin/main's five changed `src/` files (the tree the build would land on, R-67 merged). Both gave the same result:
  PATS.tsv, census.txt, moved.tsv, sites.tsv, replay3.tsv and replay3_out.txt are all **IDENTICAL** to the committed
  files. The census stands as stated: 59 sites / 30 patterns, 13 moved over 7 patterns, 10/8/2 of 13 not ruled out by
  count, and the E_fail lists. main's K283/K284 move no D-hors site.
- **`gen_pop3.py` re-run AS COMMITTED at the freeze does NOT reproduce the population** (COORD-1 below). It gives 96
  different rows, 0 in common, and "dropped as seen 341" against 245. With the generator's self-exclusion widened to
  the rebase lane's copy of its own output, it reproduces the pin exactly: rows sha256
  7b4178bb69accbc48e09ffd7aba5780e4734bdfd5787b1b7b054f4dddc7e6738. This held even though lane/memfn-r67 and
  origin/main had moved since the lane's run.
- The committed population file hashes to a4c30fca... and its rows to 7b4178bb..., both EQUAL to the rule's pins.
- **Unseen:** a coordinator census of the 96 rows against every blob of every ref (1,470 refs, 34,758 text blobs, any
  path; raw, doubled-backslash and unicode-escaped forms; only the lane's own population files excluded) found **0 of
  96** rows written anywhere. That covers R-67's fresh3.tsv at c36d60faf (checked directly too: 0 by field), job 588's
  tables, rev 2's population, every review and every lane branch.
- Re-derived from the rule's text (coordinator + critic + verifier): 64 M rows (16 a stratum; k = 2 throughout), 32 N
  rows (16 short / 16 long, k 3 to 28). E_fail runs 1.028 to 1.823 with 37 of 64 below 1.4, and 36 rows read a context
  byte. The first 48 walk kinds are table 24, B2 11, B4 10, B5 3, and the first 24 N rows have k 3 to 28. All as stated.
  The stratum test (W iff M >= 0.5) holds on 64 of 64 rows. The only small difference is the median E_fail: 1.3385
  (the mean of the two middle values) against the stated 1.333 (DOC, trivial).

## Lenses as run

| lens | model | question | why chosen | state |
|---|---|---|---|---|
| freeze | opus | Can the rule be carried out by a job from its TEXT alone to one unambiguous verdict line per compiler, and does that verdict mean what R-7/R-9 ask? Sub-part: re-do Settled item 6 (mark E's 1.03) and the < 8 INCOMPLETE clause | simulate (rule implemented from the text, driven on constructed outcomes) + measurement (the 1.03 arithmetic); the launcher's questions 4-6 | complete, 7 min, 11 findings |
| coordinator | opus | evidence re-run, population re-derivation and unseen census, by-id status, D252, the fixed point | reading and census checks; the launcher named ONE critic | done inline, `.coord/` |
| verifier | sonnet | FREEZE-1, -4, -5, -8 and COORD-1 | standard, one item per finding that changes the rule | complete, 1 min, 5 of 5 HOLD |

## Findings (PROPOSED dispositions)

### Changes a clause of the rule (no new evidence)

- **FREEZE-1 (CONFIRMED; verifier V1 HOLDS) design. Refill is by global rank, not per stratum.** :39 says "The
  JUDGED rows are the first 48 by `rank` left after the dry run's drops (12 a stratum before any drop)". Ranks are
  round-robin over the four strata, so a dropped row is replaced by the next rank, which belongs to some other
  stratum. With 7 bench drops in one stratum, that stratum falls to 6-7 judged rows (INCOMPLETE under mark E) while 2-3
  of its own spares are never taken, and the other three strata grow to 13-14. This works against R-9's "each stratum
  judged BY ITSELF" at ~12 rows. The dry run prints the drops, so the effect is seen, not silent. **FIX-NOW (rule
  text + r68a_census.py):** "the first 12 by rank left IN EACH STRATUM (that stratum's spares only)". M's floor of 40 is
  then four strata short by 8 at most.
- **FREEZE-5 (CONFIRMED; V2 HOLDS: P(veto) = 0.50 at sigma 0.5 %, 0.47 at 2.5 %, true mean 1.00) design. The veto's
  "mean `none` over 1.00" fires on noise.** :172-174 sets the veto at mean `none` over 1.00, while its own parenthesis
  says "no gain is no veto". As written, a no-gain veto leg stops (a) about half the time. The cost is a spurious stop
  sent to main, not a wrong LAND. But it is not the no-only veto r428 RULE-7 ruled (that ruling asked for "a stated
  mean/cell limit"). **FIX-NOW:** "mean `none` over 1 + that leg's null on `none`" (or 1.03, mark B's number).

### Needs the manager's ruling before the freeze

- **FREEZE-8 (CONFIRMED; V3 HOLDS) design. Mark A pools the gain over strata where no gain is promised.** :150 (mark
  A) requires mean `natural` at most 0.95 over all 48 rows, and :26 says "faster where the hop cannot pay". Suppose
  W/tab is 0.97 and W/cmp 1.00, which hop_limits rev 3 section 2.3 expects (the hop may pay at common-test windows). Then the two R
  strata must reach 0.916 for A to hold: at 0.92 the verdict is `DROP A` with nothing slower anywhere. Combined with
  :165 ("a NEW rule on NEW rows"), such a DROP would retire a fact that showed no measured cost. Mark A is loopmend's,
  and neither R-7 nor R-9 rules it. **PROPOSED: the manager rules one of three options:**
  - (i) judge A over the R strata only (where the gain is promised);
  - (ii) keep A as-is and say at :163 that `DROP A` means "gain under 5 %, no loss measured", and that a DROP A goes to
    main as that, not as a measured loss (text-only);
  - (iii) print A and let B-E decide.

  The coordinator leans to (ii): it is text only and keeps loopmend's marks, and main reads the cells.

### Text-only (the verdict cannot be computed unambiguously from the text until fixed)

- **FREEZE-2 (CONFIRMED) doc. Are the census's drops refilled?** "After the drops" at :39, :132 and :154 has two
  readings: the census reads the 48 already chosen with no refill, or census drops refill from spares like bench
  drops. With 5-7 concentrated census drops the two readings give different verdict lines: a stratum of 7, INCOMPLETE;
  or 9, judged. **FIX-NOW:** say which (with FREEZE-1: refill per stratum, or none), and that "the drops" means both
  kinds.
- **FREEZE-3 (CONFIRMED) doc.** The INCOMPLETE list (:132-135), the one the job's census will be built from, omits mark
  E's "a stratum under 8 judged rows" (:154). ":154 (no line)" does not say whose line. **FIX-NOW:** add it to :132 and
  say that the leg is INCOMPLETE and the compiler's line VOID.
- **FREEZE-4 (CONFIRMED arithmetic; V4 HOLDS) doc. Settled item 6's reasons are wrong; 1.03 is sound.** Three errors
  in :202:
  - "one row at 1.15 ... so the mark reads two such rows": 2 rows at 1.15 among 12 give 1.0236 (passes), 3 give
    1.0356. E reads THREE such rows, or two at the 8-row floor.
  - "mark B's, over fewer cells (a text's 12 cells at 12 rows)": B's mean is over all 48 judged rows, one cell a row
    (:143), so both marks average 48 cells. E's 48 cells are 12 rows x 4 correlated texts, so E is the noisier mark,
    not B.
  - "5 %/sqrt(48) = 0.7 %": the null is a 95th percentile, so sigma is about 5 %/1.96 = 2.55 % a cell, and the
    effective n is the rows, 12. That gives 0.74 % (0.90 % at 8 rows): the same 0.7 % by cancelling errors. 1.03 is then
    4.1 sigma at 12 rows and 3.3 sigma at the floor at the worst admissible null, and about 13 sigma at loopmend's
    measured < 1.6 %.

  So **no other number is proposed** (R-9's invitation declined, with these reasons). What the mean does not see, by
  R-9's own choice: 4 of 12 rows at 1.09 pass every mark, and mark C covers rows over 1.10. **FIX-NOW (text):** replace
  :202's middle with these numbers.
- **FREEZE-6 (CONFIRMED) doc. The verdict grammar has no token for four outcomes the rule names.** :164's grammar,
  `VERDICT a <compiler> LAND | DROP <marks> | VOID <why>`, cannot print:
  - a veto standing (:171-174);
  - a veto leg unread (:139);
  - RED (:136);
  - the N census failure (:65-66).

  So a compiler's line can read LAND while (a) cannot land. Also, ":171 the same programs and marks" for the Mac
  conflicts with the veto's own four tests. **FIX-NOW:** add `VETO <leg> <cause>` / `UNREAD <leg>` tokens and a
  closing `VERDICT a FACT LAND | STOP <why>` line; RED and the census failure print `VOID RED` / `VOID census <row>`;
  write "judged by the veto's tests".
- **FREEZE-7 (CONFIRMED) doc. A VOID text beside a measured loss.** :127-131 has three clauses: "no mark reading that
  text is read"; "a band-leg with a VOID text is VOID"; "a mark that fails in a cell whose null holds is a measured
  loss". Together they give VOID or DROP for the same outcome (drive case 7). **FIX-NOW:** one order. For example, a
  mark failing only on held texts is a DROP; otherwise a VOID text makes the band-leg VOID.
- **FREEZE-9 (CONFIRMED) doc.** Mark D's allowance base names dense/near/freq/short, but "worst made cell" and "none
  over 1.50" can read `none` and `late` as well. **FIX-NOW:** name the four (none and late: mark B only) or the six.
- **FREEZE-10 (CONFIRMED) doc. R-7 condition (1)'s COUNT is never printed by the rule.** hop_limits rev 3 section 2.3 has the
  static count (10/8/2 of 13). **FIX-NOW:** one printed line beside each verdict: "hop wins (W/H > 1 + null on any
  text): n of 48 M rows, n of 13 corpus sites".
- **FREEZE-11 (CONFIRMED) doc.** The null's 95th percentile (:106) names no method, and at 40-48 rows nearest-rank and
  interpolation differ near the 5 % VOID limit. **FIX-NOW:** name it (nearest-rank, ceil(0.95 n)-th), and "as a ratio"
  = exp(q) - 1.

### Coordinator's

- **COORD-1 (CONFIRMED by re-run; V5 HOLDS) evidence/doc. The committed generator is not reproducible at the freeze.**
  `earlier3.py`'s `SELF` (:29) and `earlier.py`'s `SELF` (:22/:63) exclude only `r68rev3_evidence/`'s own outputs.
  The rebase lane committed a byte-equal copy of the rows as
  `r68rebase_evidence/r68a_pop_fefe435e8.tsv`, so a re-run at the freeze takes all 96 frozen rows as SEEN and writes a
  disjoint population. The pin is unaffected: the job checks the sha and never regenerates. But the rule's "Written by
  `gen_pop3.py` ... re-derived at it: byte-identical" (:33) does not hold for anyone re-running at the freeze. Patched
  run: `.coord/patched/` (one line each in the two files) reproduces 7b4178bb.... **FIX-NOW (evidence + text):** widen
  `SELF` to every committed copy of the population (or exclude by content: any file whose rows equal the output), and
  record the exact re-run command and its refs.
- **COORD-2 (CONFIRMED by reading) doc. The Mac veto leg has no figure.** :104 defines the figure as "cycles a byte
  ... x86 perf counters", and the INCOMPLETE clause's multiplexing test (:134) is perf's too. loopmend's rule, the
  model, says "cycles (this box) or ns (the Mac)". By :139 an unreadable veto leg means "(a) cannot land until it is
  read", so an undefined Mac figure could block the landing outright. **FIX-NOW (text):** "ns a byte on the Mac
  (loopmend's)", and the multiplexing clause on x86 only.
- **COORD-3 (by reading) doc. The corpus report names "three assertion-bounded patterns" but lists two** (:122:
  `\b(\w\w)\b`, `\b\w*?\B\w`; `\w\B\w` is missing). It also does not say the 13 sites are timed as 7 `--no-captures`
  patterns (an M row's build). **FIX-NOW (text).**
- **COORD-4 (by reading, counts above) design, NOTED.** R-9's reason (requests.md) is that "the hop may win at 10 of
  the 13 corpus sites, all common-test windows". Those 8 common-test movers walk B2 (e.g. `..`: `<= 9 || >= 11`).
  The judged W/cmp stratum is 7 B4, 3 B5 and 2 B2, with no B1 or B3 walk in M. So a `DROP E[W/cmp]` would mostly read
  4-5-compare walks, which the corpus movers do not have and which unit (b) addresses (ESH-R4's direction: toward
  DROP, never toward a slower LAND). Not a soundness hole. **PROPOSED: NOTED + DOC:** the report prints W/cmp's mark E
  over its B2 rows beside the judged one (printed, not judged), as :81-82 already does for "not B3 to B5".
- **COORD-5 (by reading) maintenance, NOTED.** `earlier3.py` reads the refs `origin/main` and `lane/memfn-r67` by
  NAME (:28, :81). Both had moved by the freeze (the rows were unaffected, see above). Skill §3: models pin commits.
  **DOC:** pin both commits in the script or record them with the run.

## Held (the launcher's checks)

- **D252: HELD.** In the rule, compilers appear only as legs (:27, :88-89 the fixed point's gcc leg, :103, :138,
  :161-174). No mark, VOID or INCOMPLETE clause and no table carries a compiler or one value per compiler, and
  HORS_WIN_MIN is one number (hop_limits rev 3 section 2.6-2.7).
- **The fixed point: HELD.** 0.40 is twice main's 0.201 (4,130/20,517). It sits below cause 7's one-step state, 0.60
  (12,338/20,518), and the dense reading, 0.85. So it separates the cure from the rig failing to reproduce it. A
  harness build whose groups path did not take D-hors would read about 1.0 and VOID, which is the rig check working.
  The check is one-sided (a W/H far below 0.20 is not voided) and runs on the gcc -O2 leg only. Both are deliberate:
  main's reading is gcc. Critic drill: 0.39 read, 0.40 read, 0.41 VOID.
- **INCOMPLETE (< 8) cannot hide a losing stratum: HELD.** INCOMPLETE makes the leg VOID (:132), a VOID deciding leg
  makes the line VOID (:138), and any VOID stops (a) (:167). Drops are fixed before any cycle is read, so no outcome can
  push a losing stratum under 8. The only defect is that the clause is missing from the list (FREEZE-3).
- **Mark E 1.03: SOUND** (FREEZE-4's arithmetic).
- R-7 condition (2): mark D is judged on the k = 2 movers (:153, :201), and the k >= 3 sites are the N null, whose
  differing texts fail the census (:63-66). HELD. R-9's three parts (mark E naming the stratum at :154/:164, the corpus
  report at :119-123, "a NEW rule on NEW rows" at :165) are present. HELD.

## RE-CHECK: r428 and its first addendum, by id

| id | status | rev 3 line / why |
|---|---|---|
| ESH-1 | ANSWERED | every k >= 3 window keeps the jump by the fact (hop_limits rev 3 section 2.1, census: 0 k >= 3 site moves) |
| ESH-2 | ANSWERED | superseded by R-7's length fact; E_fail reported (§2.4) |
| ESH-3 | ANSWERED | per-compiler counts (§2.3 table, 10/8/2 of 13) |
| ESH-4 | ANSWERED | rule :166-170 (one fact, lines that differ go to main); grammar residue FREEZE-6 |
| ESH-5 | ANSWERED | §2.6 "No price, no density", [MEMFN-HOPPRICE] |
| ESH-6 | ANSWERED | goals §1 2 and 4 |
| FLOOR-1 / RULE-3, FLOOR-2, -3, -5, -6, -7 | unit (b), out of scope | carried to r68floor_rule.md (DRAFT) and §3.7; not re-checked |
| FLOOR-4 | ANSWERED for (a) | R-7 SPLIT: (a)'s build holds no (b) (rule :77-82) |
| RULE-1 | ANSWERED | widened census, 0 of 96 in any ref (coordinator); reproducibility COORD-1 |
| RULE-2 | ANSWERED | rule :14-21 |
| RULE-5 | PARTLY | units and stops defined (:103, :125-139), but census refill, the stratum floor and VOID vs DROP order are open (FREEZE-2, -3, -7) |
| RULE-6 | ANSWERED | definitions :143-146; mark D's base residue FREEZE-9 |
| RULE-7 | PARTLY | -O3 a no-only veto with limits (:171-174), but its `none` limit fires on noise (FREEZE-5); the Mac leg has no figure (COORD-2) |
| RULE-8 | (b), noted to r429 | |
| RULE-9 | PARTLY | spares and bench drops by search text (:39, :60-61); refill is global (FREEZE-1) |
| RULE-10 | ANSWERED | :111-116 |
| RULE-11 | ANSWERED | one value (k <= 2) |
| RULE-12 | ANSWERED (noted) | Settled list :193-203 |
| COORD-1 (r428) | ANSWERED | :175-178, hop_limits rev 3 section 2.8 U2a |
| COORD-2 (r428) | ANSWERED | §2.2 names make_pats.py; baseline.txt; rebase commands.txt |
| ESH-R1 | ANSWERED | §2.5, replay3 (re-run IDENTICAL) |
| ESH-R2 | ANSWERED | R-7's fact (§2.1) |
| ESH-R3 | ANSWERED | the k = 2 windows are declined (§2.3) |
| ESH-R4 | ANSWERED | rule :77-82 (direction stated, printed split) |
| COORD-R1 | ANSWERED | earlier3.py widened; 0 of 96 in any ref; see COORD-1 / COORD-5 here |
| COORD-R2 | ANSWERED | baseline fefe435e8, built; census identical on it and on the merged tree |
| FLOOR-R1 | ANSWERED | (b) at 3-5, R-9 |
| FLOOR-R2, FLOOR-R3 | (b), open | §3.7 items 4, 5 |
| DRIFT-1 | ANSWERED | §5 |

Count for (a): 0 NOT, 3 PARTLY (RULE-5, RULE-7, RULE-9), and every other (a)-scope item ANSWERED. The (b) items are
carried to (b)'s DRAFT.

## PROBED-AND-HELD (union)

- The critic's own implementation of the rule (`freeze/rule.py`, `drive.py`) ran 36 constructed outcomes: 23 verdict
  runs and 13 selection drills. They covered:
  - the predicted outcome, LAND;
  - a stratum at 1.029 / 1.031, LAND / `DROP E[W/cmp]`;
  - concentrated vs spread losers;
  - per-leg census differences (gcc DROP, clang LAND, stops);
  - the N census failure;
  - the fixed point at 0.39 / 0.40 / 0.41;
  - a veto on one compiler;
  - a noise-only run (B-E silent).
- The verifier checked five items independently with its own scripts (10,000-draw veto simulation).
- The coordinator re-ran the evidence on two builds (6 outputs identical each), the population twice (as committed,
  and with the self-exclusion fixed), the all-refs census (0/96), the population statistics, D252 by grep, and one
  probe each of the walks of `..` and `[^abc]{2,4}?` (B2).

## Lessons for the guide

- An evidence generator that excludes its "own output" by PATH stops reproducing the moment a later lane commits a
  copy of that output elsewhere (here, the rebase lane's evidence of its own re-run). Exclude by content, or list every
  copy. A re-run at the freeze is what finds this; a re-run at the lane's own commit cannot (COORD-1).
- A selection that refills by a GLOBAL round-robin rank does not keep the strata a per-stratum mark needs. When a mark
  is added per stratum, re-read the selection sentence for per-stratum refill (FREEZE-1).
- A no-only veto at "over 1.00" is a coin flip at no effect. Every veto threshold needs a null margin (FREEZE-5).
- The Mac file lock is released by writing a "released" line, not by deleting the file, so a coordinator waiting on
  the file's ABSENCE waits forever. Wait on the owner line instead (process note).

### RULINGS on re-check 2 (kit manager)
- **Verdict:** FREEZE (a) after the named text fixes. The population does not move.
- **FREEZE-8:** option (ii). Mark A stays as is, and the rule says that `DROP A` means "a gain under 5 percent, no loss measured". It goes to main AS THAT, never as a measured loss, and it does NOT trigger the "new rule on new rows" clause (that clause is for a losing stratum, mark E).
- **FREEZE-5:** the veto fires at mean `none` over 1.03 (mark B's number). One number, the same as mark E's.
- **FREEZE-1:** FIX-NOW: refill is per stratum, from that stratum's spares only.
- **COORD-1:** FIX-NOW: gen_pop3 reproduces at the freeze (its SELF includes the rebase copy of the rows), and is checked to give 7b4178bb.
- **FREEZE-2, 3, 4, 6, 7, 9, 10, 11 and COORD-2, 3:** FIX-NOW as proposed.
