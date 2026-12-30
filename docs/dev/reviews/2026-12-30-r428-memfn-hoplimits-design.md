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
- **RULE-11 (doc)**: the value list differs between hop_limits.md §0 ({2,3,4,6}) and the rule ({1.5,2,3,4,6}); the
  header's "the two-byte hop" is D251's slug (now recorded: "two-byte-hop: go ahead"). **DOC**.
- **RULE-12**: summary of what is still to pick before the freeze (covered by the items above). **NOTED**.

### Coordinator's

- **COORD-1 (FREEZE DRIFT, CONFIRMED by reading) design.** R-68's DONE WHEN, pushed mid-round, includes "the switch's
  `cover` cells pass with all twelve patterns, which main times" (and D251's correction: the switch waits for R-67 and the
  jump's limit). hop_limits.md §8 U2's done-when does not name it; `cover` appears nowhere in the design. **FIX-NOW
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
