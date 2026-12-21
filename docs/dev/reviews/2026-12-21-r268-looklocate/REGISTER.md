# CRITIC REGISTER: looklocate (r268)

## Findings

### REGISTER-1: req.c is remodelled by RM-1/RM-2 and three matching register rows are not cited (19, 23, 14)
CONFIRMED (`awk` of architecture.md register; note "Register rows looked up" lists 10, 1, 21, 22, 24, 30, 31, 32, 37, 40, 41, 47, 48, 56 only). Severity maintenance; effort S; blast radius RM-1/RM-2.
- Row 19 (first-row walkers): names `req.c`'s `RB_ROW_SCAN` among the remaining hand walkers, "each a ride-along on its file's next edit" (subject/architecture.md register row 19; macro at src/facts/req.c:441, used at :556, :913, :1317, :1524). RM-1 and RM-2 both edit req.c, so the event fires. Its event also reads "the next new declared table", which is what RM-2's "one declared choice" is (and r233 F6's fallback-row check attaches to it).
- Row 23 (every run-record builder starts from a stated value): WHERE is `RbRuns` builders `rr_unit`/`rr_pos`/`rr_cat`/`rr_alt*` and `ReqRun` writers in facts.c. RM-1 makes "the walk store BOTH" runs with bounds and consumed extents, i.e. adds fields to exactly those records. Status is still "riding", not done.
- Row 14: WHERE `req.c` `rb_walk_at`/`rr_cat`; stage 3m "still to follow, edits the same alternation fold, riding [RUN-POS-SET-REST]". The row asks passes on this walk to serialise; RM-1 is one.
Fix: add the three rows, each with rides first / joins / not carried. 19 and 23 look like "joins RM-1/RM-2"; 14 like "not carried, serialise".

### REGISTER-2: row 30's "not carried" reason ("no new test of K's sign") is not true of RM-1/RM-2 as the note describes them
CONFIRMED by reading (note's site map S9 row in "Register rows looked up"; question 1 route table "DFA, unprimed: re-entry at K < 0 stays declined: keep today's run"; RM-2 "which stated run is this machine's landmark"). Severity design; effort S; blast radius RM-2's predicate.
RM-2's rows must decline the wide run when the machine is unprimed BECAUSE the wide run starts at K < 0: that is a new site asking K's sign (today BACK's predicate asks `fwd_reentry`, not K, req.c:1816-1819). The row is checked only for S9, but its general form is "a signed run interval plus its consumed sub-extent, one accessor" (register row 30, K-SIGN FAMILY, nine sites), and RM-1's "two runs, bounds, consumed extents" is precisely the data that form is made of. A noted deviation on a touched site is corrected first unless the note says why not (HOW TO USE).
Fix: cite row 30 against RM-1/RM-2: either RM-1 stores the run as signed interval + consumed sub-extent behind the one accessor (RM-2 asks it), or say why that waits for A-POSDOM, naming RM-2's new sign question.

### REGISTER-3: the proposed register row's "gap" event cannot be served by its remodel
CONFIRMED. `tree/build/pcrec --features all -e utf8 --emit-facts --pattern '(?<=é)\d{1,3}x'` lists `landmark_ctx ... 120=not:gap` (lookbehind_descs `L1@=2:[195][169]!`); `(?<=é)\dx` by contrast states `120=3:[195]![169]![48..57]!`. Severity design; effort XS; note "Register rows looked up", Proposed row.
The remodel is "the kit may pick its scan byte from an EXACT context position". Context is stated at fixed offsets from the landmark; across a variable gap there is none (`not:gap`), so a bench cell "whose rarest byte is in a lookbehind separated from the landmark by a gap" fires the event and the remodel has nothing to pick. Only the second clause (unprimed machine, fixed offset) can be served. A fixed-width separator is not a gap: its positions are already in the context.
Also: the row is not in the register's columns (no status; "where" and "gate" folded into prose), so the manager cannot paste it.
Fix: drop the gap clause (a variable gap needs a different remodel, a second search), and write the row as the eight columns with status "open".

### REGISTER-4: eight-plus places choose the searched byte and no row is proposed for the family
CONFIRMED by the note's own question 1 (rows a-h plus three readers) against its Goals line "The feature leaves one answer." Severity design/maintenance; effort XS (a row); blast radius the sibling sites.
Tier 2 "Notice siblings of a decision family": at about three members the note proposes the unified table; "One question, one primitive". After this feature only (d) and, via `handoff-reentry`, the engine loop are shared; (e) `run_pin`, (f) the kit's window pick, (g) the DFA start-escape rows, (h) `first-class` still choose on their own, and the VM hybrid and unprimed DFA keep (d)/(g) disagreeing (note's route table; census "two or more literal bytes": 30 / 103 / 29). So "leaves one answer" is false as stated, the shape is tier 2 with no register row (rows 40/41 cover only the kit's presence internals), and the note's only proposed row is about context scanning. "Noted deviations proposed: none" with it.
Fix: propose a REMODEL (or noted-deviation) row "one home for which byte is searched" naming (d)-(h), with an event (e.g. the next new start row that picks a byte, or a bench cell lost to a pre-check/loop disagreement), and soften the Goals sentence to what the feature unifies.

### REGISTER-5: Seams table names no contract document or test for the MODULE seam, and one round-trip "yes" is contradicted by the note
CONFIRMED (`grep -n -i 'contract\|memfn.h\|test' subject/look_locate_arch.md` finds no contract or binding test in "## Seams"). Severity doc/design; effort XS; note "Seams".
(a) Tier 2 "A module seam is an API with a written contract and tests": BEFORE DESIGN names API, contract document, test. The `pcrec -> kit, the pre-check site` row gives writer/readers/facts and "UNCHANGED form" but no API (the `mf_site` `pspans` run span), contract (memfn/include/memfn.h; its checker `pres_run_check`, memfn/src/compose.c:589ff) or test (tests/memfn, e.g. run_presence.sh). "UNCHANGED" also needs the statement that a negative `omin` run passes that checker's floors. The rate offer (the utf8 table changes what every kit pick receives, question 4) is a second crossing of the same seam and is folded into "analysis -> every rate reader" with no contract (docs/spec/findings.md) or test.
(b) `facts -> gen, the run`: "two runs ... text round trip: yes, --emit-facts". RM-1 is stated as "`--emit-facts` unchanged" and design item 2 leaves "what --emit-facts prints for the run not chosen" open, so the second run cannot be written to text and read back at RM-1/RM-2. Nor is `run_pin` a reader that prints it. Say "no, not yet; design item 2" or make the listing part of RM-1.
(c) `ir -> gen`: the round-trip cell says "existing accessor", which is not an answer.

### REGISTER-6: smaller register dispositions (NOTE)
CONFIRMED by row text. Severity doc; effort XS.
- Row 10: the re-aimed event "a WINDOW-site locate at a negative offset" has no plan tag or measurement (D77), and the re-aim drops the row's kit half ("a lookbehind locate wider than 8 bytes also needs the KIT's shape widened", `-MF_MAX_BACK`, memfn.h:322), which the note's presence-run argument does not discharge. Also the row's event has fully FIRED (plan.md [LOOK-LOCATE]), which the note should say outright. "Not carried" itself holds (no CandRow offset added). Re-aim is sound only if it keeps the >8 sentence and names a cell.
- Row 24: disposition "joins RM-1: both use PfBound" is not in RM-1's row (what changes shape, checks, deletes say nothing of the offset-bound family or the `whole_maxoff` none-sentinel). Put it in RM-1 or say not carried.
- Rows 31/32: "the kit re-reads both at that landing" names no unit: question 5's order has none, the kit's files are "untouched", and NONE stays reachable (caller analyses), so a re-read does not correct the deviation. The census trigger is real (decider_census.tsv:25,52 "[SPAN-PICK-UTF8] or a priced row on NONE"). Say "not carried, because ..." and name the kit request.
- Row 12 (roadmap areas) is not in the lookup: RM-2's home "a new slot of the start table" (design item 1) lands in A-SEAM's area, whose next step is the seam header. One line of disposition. Row 2: RM-2 asks engine identity at a new place; say it reads it through the existing accessor, not a new `fit.chosen` test.

## PROBED-AND-HELD
- Register rows 1-56 matched against the note's files/functions/tags; beyond REGISTER-1/6 no further matching row found (25, 26, 27 done; 29 not taken; 6c's `req_handoff_vm` sits on S9 which is AS-IS).
- Rows 1, 21, 22, 37, 40, 41, 47, 48, 56: "not carried" reasons agree with each row's event text (decider_census.tsv retiring triggers of fd_pres and kit_pres_picks:landmark are not fired by this feature).
- stream/roadmap.md "Ride-along triggers" lines: none names LOOK-LOCATE, UTF8-RATE, FLIP-LOSSES or a tag this note schedules.
- Tier 1 CHECK lines: goal 1 see REGISTER-4; goal 2: RM-1 keeps readers on the accessor; goal 3 see REGISTER-5; goal 4 see REGISTER-1/2. No algorithm, layout, test design or schedule decided by the note that I would move to the design step (order is by dependency only; design items 1-10 leave the choices open).

## End
CRITIC COMPLETE
