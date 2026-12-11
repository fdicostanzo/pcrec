# CRITIC iface — r206 memfn-winbuild

## Findings


### IFACE-1 — D204's "public names are just those functions" is unmeasured for window.h: 15 of its 76 names are searchers; 61 non-searchers, 64 of them file-static at BASE
CONFIRMED. Instruments: `nm -g` on the built objects (`worktrees/crit-memfn-winbuild/build/obj/memfn/*.o`, `$I/nm.txt`), plus `ents.py` from the design's own instrument dir (copied to `R/iface/ws/`), classifying each `#define X MF_NS(` name in window.h by where it is named outside its defining file (`R/iface/wh_class.txt`):
```
SEARCHER 15  (wf_a_choose wf_a_path wf_a_is_model wf_m_choose c_plan wf_plan_site wf_arm_pick wf_find_decide
              wf_ren_pieces wf_ren_check wf_legacy_stream wf_stretches wf_span_render wf_span_define wf_span_check)
OBJ       4  (wf_find_arm wf_floor_arm wf_find_ct wf_floor_ct: Table E payload, design §4.4)
PAYLOAD  23  (named ONLY in another file's table initializer: 13 window_find.c fns, c_find_test/c_floor_test,
              b_hors_prepare, s_shift_prepare, resume_next, wf_floor_expr, wf_span_v_define, + MIXED wf_span_h, wf_span_v)
CALLED   34  (helpers called by a sibling's function body: cands rd_core rd_set run_role pinned_yes wf_extent
              in_plan member_opts sets_at decide reply_of rows_hold offer_at plan_of legacy_ok run_bytes
              run_rank translate hors_window pieces_libc wf_find_prepare + window_text.c's 13 wf_* primitives)
```
BASE status of the 76 (`grep -cE "^static ...NAME" base/memfn/src/window.c`, `R/iface/wh_map.txt`): 64 static at BASE, 10 NEW (the §5 accessors), 2 were kit.h's (the arms). Linkage: BASE `nm -g window.o` exports 29 (+3 of presence.o that moved); tip `nm -g` over window_*.o + kit_pos.o + kit_pick.o exports 111.
The design splits "PUBLIC" (kit.h/memfn.h, §3) from "FAMILY" (window.h) and applies D204's sentence to PUBLIC only; no sentence of D204, R-50 or design §0 states that reading, and Goal 1's measure (`tables.py`) counts TABLES named elsewhere, never NAMES exported, so the half of the rule that says "Then the public names are just those functions" has no instrument at all. Measured, 61 of window.h's 76 names (80%) are not searchers of their own file's table; each is an external symbol every family file can name. D204's own Decision text: "the table is file-static; the file's public names are only those functions" — window.h's names are non-static by construction.
Argument (not a drop under "where reasonable"): "where reasonable" may well cover window.h, but then the design owes the reading in words and a count; today a reader of §1 sees "only the searchers public: 2 cross" and cannot learn that 61 non-searcher names were widened from static. Fix shape: state the PUBLIC/FAMILY reading as a D204 reading in §0/§4.1 (or ask main), and add the name census beside tables.py's (the classifier above is 40 lines over ents.py).
Severity: design/doc (no answer effect). Effort: S (text + census). Blast radius: window_split.md §1/§4; every later split that cites D204 as "the stated shape". Where: memfn/src/window.h (76 MF_NS lines); window_split.md §1 goal 1, §3, §4.4.

### IFACE-2 — Comments still name window.c (a file that no longer exists) as the home of moved things, and positional "above/below" cites now point into other files
CONFIRMED. (a) `grep -o 'window\.c' memfn/src/*.[ch] | wc -l` at the subject = 46 (kit.h 26, finder.c 8, compose.c 6, presence.c 3, gate.c 2, precheck.c 1); at BASE over the same six files = 47: the split re-homed ONE. These are file-HOME cites (no `:N`), outside design §13 F6's exemption ("docs' `window.c:N` line cites"). Worst cases are in kit.h, which the unit edited (+51/-?) and whose TIE comment O3 says it rewrote, for things moved IN THIS UNIT:
```
kit.h:425  /* THE RUN MEMBER (window.c; span_pick.md U2, unit 1c)        -> kit_run_member is kit_pos.c's
kit.h:451  /* THE ONE SPELLING ACCESSOR (window.c; part_d.md ...)         -> kit_pos_spelled is kit_pos.c's
kit.h:517  /* THE TIE TABLE's rows (window.c `wf_ties[]`, ...)            -> wf_ties is kit_pick.c's
kit.h:518   * kit's PICK ties (window.c's stop/mass choosers, ...)        -> window_stop.c / kit_pos.c
kit.h:535  /* THE PICK's ONE before-relation (window.c; span_pick 1d)    -> kit_pick_takes is kit_pick.c's
presence.c:119-121 (window.c run_member / translate / Table A)        -> kit_pos.c / window_legacy.c / window_stop.c
```
(b) positional cites carried verbatim whose target left the file (`grep -n -E '\b(above|below)\b'` over the 22 files + window.h, read one by one):
```
window_span.c:47   "THE BLOCK WIDTHS ... in the enum above"      enum is window.h:297
window_span.c:87   "(E-FIND's TEXT, below)"                       window_find.c
window_frame.c:83  "E-find's and the floor's contracts are their arms' (below)."  window_find.c / window_floor.c
window_plan.c:47   "THE SPAN FORM TABLE (wfS, below Table E; ..." window_span.c (Table E is window_frame.c)
window_ren.c:65    "The pieces' C spellings (below, E-FIND's TEXT and the floor's)"  window_find.c / window_floor.c
window.h:25        "E-find (... find-then-verify text, below), E-generic (the family's floor, below)"  window_find.c / window_floor.c
```
House rule broken: a comment that names a wrong home (memfn/src/CLAUDE.md orientation; coding.md's comment discipline). The pure-move rule (§10) forbids changing statements, not comments: the split edits these files' prologues anyway (R5) and edited kit.h's TIE comment, so the re-home was in reach. Severity: doc/maintenance. Effort: S (≈52 comment edits, no bytes: comments do not reach emitted text — confirm by emit_sweep, which the gate runs anyway). Blast radius: the next reader of kit.h's position/TIE section, NEON V's author reading window_span.c/window.h. Sibling count: 46 home cites + 6 positional.

### IFACE-3 — 12 of the 22 files hold no table; the renderer tables' ROW functions live in 6 files other than the tables' file (23 window.h names exist only to fill them); window_legacy.c is residue under a title that names a table it does not hold
CONFIRMED (counts), SUSPECTED (the coherence judgement is the owner's call under "where reasonable").
Per file, `ents.py` kinds table/obj (`R/iface/` run, design instrument):
```
no table/obj: kit_kb kit_pos window_cands window_check window_decide window_efind window_legacy
              window_parts window_plan window_test window_text window_vform           (12 of 22)
tables:       kit_pick(wf_ties) ask(wf_wsearch nop_decl_rows wr_members) find(wf_find_uses +ct,arm)
              floor(wf_param_decl wf_floor_uses +ct,arm) frame(wf_erows wf_etable) margin(wf_mrows wf_mtable)
              ren(ren_skel ren_search ren_stream ren_check ren_fused wf_support wf_srows) span(wf_spanrows wf_spantable)
              stop(wf_arows wf_atable) verify(wf_crows)
```
Judged one by one: coherent OBJECTS (a type and its operations, D204's rule does not reach them but the unit is clean): kit_kb (kb), kit_pos (position set), window_text (wf_rc's text primitives), window_plan (struct wf_plan's face), window_cands, window_check, window_decide (the walk over A/M/C's searchers). PAYLOAD files whose non-static names exist to fill ANOTHER file's table rows (`wh_class.txt`): window_find.c (13 of its 16 window.h names are named only in window_ren.c's `ren_search/ren_stream/ren_skel/ren_fused` initializers), window_test.c (both names: `ren_check` rows), window_vform.c (both: `wf_spanrows`), window_efind.c (`b_hors_prepare`, `s_shift_prepare`). So the renderer tables' own rows are defined across ren + find + floor + test + efind + text + vform: a table and the behaviour of its rows in seven files. D204's letter ("functions that SEARCH it") does not cover row callbacks, so this is not a breach, but it is the single largest source of window.h's width (23 of 76) and the design never names the population (§4.4 counts only the 4 Table E objects as "payload").
RESIDUE: window_legacy.c — title "TABLE E's legacy rows: the plan as today's row's site" (`sed -n 4p window_legacy.c`), but Table E (`wf_erows`) is window_frame.c's; the file holds 4 functions, 0 statics, ALL non-static (`grep -n -E '^[a-z].*\(' window_legacy.c`: legacy_ok run_bytes run_rank translate), called from ask, frame, ren (legacy_ok, translate) and efind, parts (run_bytes, run_rank — not legacy-row helpers at all; they read `kit_pos_at` and the rate vector, the position questions kit_pos.c was made for). design §3 calls it "the legacy rows' helpers".
Fix shape (for the owner/kit to weigh, not a must): either state the "object file" and "row-payload file" kinds beside D204's table kind in §4.4 with their counts, or re-cut: rows' functions beside their table (find/test/vform text with ren's rows is the trade: it collides with Goal 2's vform-only claim), and run_bytes/run_rank homed by their question (parts or kit_pos). General form: D204 names one file kind; the tip has three (table, object, row-payload) plus one residue; any later split citing D204 "as the stated shape" (D204 Decision (3)) needs the other kinds named or it repeats this.
Severity: design/maintenance. Effort: S (state) / M (re-cut, a pure move again). Blast radius: window.h width; every later D204 split. Where: memfn/src/window_legacy.c:4, window_ren.c:100-240 (row initializers), design §3/§4.4.

### IFACE-4 — Goal 2's "NEON V touches only window_vform.c + at most one window.h line" holds at the tip only if NEON V reuses x86's measured V bounds; R-48 rules the two ISAs independent, and the bounds' reader is window_span.c
SUSPECTED (a prediction about R-48's future diff; confirmed facts below).
Facts at the subject: the V level block, its x86 intrinsics and the level test are all window_vform.c's (`grep -n -E 'LV_X86|w32|WF_VBLK|x86|WF_SPAN_VECTOR|simd' window*.c window.h` outside vform: only window_span.c:52-53 `_Static_assert`s, :124-125 the two V rows, window.h:297-299 the enum and id) — so a NEON level block alone IS vform-only, as §9 says. BUT the V rows' ADMISSION is window_span.c's: `s_vwin_holds`/`s_vscan_holds` (window_span.c:66-75) read `WF_VWIN_LO/HI`, `WF_VSCAN_LO/HI` with no level, and window.h:291-297 says those bounds are "MEASURED by job 710 (... Zen 4) and CANDIDATE until card C6 runs on every bench box that runs V". R-48 (owner, `c77bb7fd6:memfn/docs/requests.md`): "I view those two architectures as independent from a simd perspective"; main's FACTS line: "x86 and ARM are judged INDEPENDENTLY for SIMD: a result on one says nothing about the other." If the Mac's NEON card measures different k bounds, NEON V needs per-level bounds, which means window_span.c's two holds (or two new wfS rows, design §9's own words "NEON V adds a form row" — wfS's rows ARE window_span.c's) plus more than one window.h line. Design §9 does not name this case; Goal 2's measure would then read as failed against a correct NEON V.
What would confirm: the NEON V design note's bound choice (shared vs per-level). Fix shape: §9 names the bound case and its home now (e.g. "per-level bounds, if measured different, are window_span.c's holds + N window.h lines: the trigger is the NEON card"), or moves the V rows' bound test behind a vform-owned predicate so Goal 2 survives either outcome.
Severity: design (goal measure). Effort: S. Blast radius: R-48's diff review against Goal 2. Where: window_span.c:66-75, :124-125; window.h:291-299; design §1 goal 2, §9.

### IFACE-5 — memfn/src/CLAUDE.md disagrees with the files: "one table with its searchers each" is true of 10 of 19 window_*.c; three entries still route readers to window.c
CONFIRMED. `memfn/src/CLAUDE.md:46`: "`window_*.c` — the family's files, one table with its searchers each (window_split.md §3)". Measured (IFACE-3's `ents.py` run): window_cands, check, decide, efind, legacy, parts, plan, test, text, vform hold NO table or object (10 of 19 window_*.c; window_ask holds three). The same line's own per-file glosses ("`text` wf_rc's text kit", "`ask` mf_wdecide", "`plan` the plan") contradict its head clause. Stale homes in the same file (`grep -n -o -E '.{60}window\.c.{40}' memfn/src/CLAUDE.md`): :12 "the renderer-interface refusal included, are window.c's `wf_check`" (window_check.c), :26 "`select_arm` (a T-FIND pick's arm: window.c's E-stmt search rows)" (window_ren.c), :48 "window.c's verify-YES member" (window_verify.c / kit_pos.c). :44 sends the reader for the family's detail to `../NOTES.md "memfn/src: window.c"`, whose :30/:36 describe `window.c` as a live file. Also memfn/src/CLAUDE.md lists window_*.c only by glob-plus-gloss, so `for f in window_*.c; grep -q "\`$f\`" CLAUDE.md` misses 18 of 19 names (only window_decide.c has its own row); root CLAUDE.md's convention is "describing its purpose and files" — a glob row is a defensible compression, noted, not counted.
House rule: root CLAUDE.md Conventions ("update it when files are added/removed or change roles"). PROVENANCE.md, by contrast, HOLDS: its file set equals `ls memfn/src` exactly (`diff` of the two sorted sets: PROV-SET-EQUAL), every new file has its row naming its window.c/presence.c/compose.c origin.
Severity: doc. Effort: S. Blast radius: orientation of the next kit session (NEON V's). Where: memfn/src/CLAUDE.md:12, :26, :44, :46, :48; memfn/NOTES.md:26-36.

### IFACE-6 — The sibling family: D204 is "the stated shape for any later split of a kit or pcrec file", but only presence.c has a named trigger; compose.c (1,688 lines) is now the kit's largest file and the farthest from the rule; the rule's census lives only in the design's private instrument dir
CONFIRMED (measurements), design question (standing question 1 and 2 of the brief).
Measured with the design's own `ents.py` + `nm -g` on the built objects (public = external symbols; searcher = a public fn whose body names one of its file's tables/objects; `R/iface/` run):
```
file       lines tables public searchers
compose     1688    4     30      1      (arms arm_table kit_levers vocab)
ofsskip     1156    9     14      2
runcmp       659   10     14      1
gate        1065    8      6      2
finder      1005    9      7      5
presence     335    1      9      1      (run_modes; design §4.4 names its trigger)
vrun         806   17      9      1
max window_*.c: 428 (window_ask.c); 22 files 81-428
```
(searcher counts over-include arm objects as "tables" for row files; directionally the same.) D204 Decision (3): "THE FILE INTERFACE RULE, general ... It binds the kit's split design and is the stated shape for any later split of a kit or pcrec file". After this unit, compose.c (1,688; 30 public names, one searcher) is 4x the largest window file and is exactly D204(1)'s "larger sprawling" file; the design's §4.4 gives presence.c a trigger ("the next presence.c table row or the kit's stage-2 architecture review's refactor list") and §6.4 parks compose.c's services under ARV-7/H8's layer-order row, but no sibling except presence.c carries a D204 trigger, and D204(1)'s "If you anticipate this file growing, splitting out once" has no growth measure for compose/ofsskip/runcmp.
General form and what it unlocks: the tip shows the rule needs (i) a census (tables.py + the name classifier of IFACE-1) and (ii) the file kinds of IFACE-3. Both live in `docs/design/memfn/window_split/` (a design's instrument dir, a one-off by its own CLAUDE.md), not in `tools/` or `memfn/tests/`, so no later split can measure itself against D204 without re-deriving them. Unlocks: a standing `D204 census` over memfn/src (and, D204 says, pcrec's src/) that each later split's design cites as its Goal 1. Triggers to name: compose.c — the next arm_table/vocab row or ARV-7/H8's layer-order unit, whichever first; ofsskip.c/runcmp.c — the next row-table addition; the census itself — the next D204 split's design start.
Severity: design. Effort: S (name triggers + promote two scripts). Blast radius: every later D204 split; [KIT-ARCH-STEP] stage 2. Where: design §4.4/§6.4; memfn/src/compose.c.

### IFACE-7 — §4.4/§13.1's "4 objects cross, all Table E row payload" misses a fifth crossing site: window_ask.c's `nop_decl_rows[]` initializer names both arms
CONFIRMED. Initializer census (ents.py kinds table/obj over window_*.c + kit_pick.c + kit_pos.c, every table/obj initializer naming a table/obj of another file):
```
INIT-CROSS wf_find_ct   window_find.c  -> window_frame.c:wf_erows
INIT-CROSS wf_floor_ct  window_floor.c -> window_frame.c:wf_erows
INIT-CROSS wf_find_arm  window_find.c  -> window_ask.c:nop_decl_rows
INIT-CROSS wf_floor_arm window_floor.c -> window_ask.c:nop_decl_rows
```
`window_ask.c:188: static const arm *const nop_decl_rows[] = { &wf_find_arm, &wf_floor_arm, &generic_arm };` (not under MF_TRACE; searched by window_ask.c:197-198). tables.py at the tip: "tables: 30 declared, 2 named in another file's function bodies" — matches §4.4's function-body count exactly; §13.1 R19 then adds the initializer population but names only Table E's two contracts. The object COUNT (4) still holds (the arms are already among the 4), but "all Table E row payload" is false for the arms' second crossing: they are also rows of ask's own identity table — so ask holds a table whose rows are two other files' objects plus generic.c's, the same row-payload kind as IFACE-3.
Severity: doc. Effort: S (one line in §4.4/§13.1). Blast radius: none beyond the record. Where: window_ask.c:186-198; design §4.4, §13.1.

## PROBED-AND-HELD

- OWNER QUOTES, word for word (whitespace-normalised substring test of every "..." in COMMON.md against `c77bb7fd6:docs/dev/decisions.md` `## D204` and `c77bb7fd6:memfn/docs/requests.md` `## R-50`; 4 quotes): D204 (1) EXACT, D204 (2) EXACT, "winsplit-build-go: yes" EXACT in R-50, "as designed, the seven shape choices unchanged" EXACT in R-50 (note: that phrase is MAIN's wording in R-50, not the owner's; COMMON does not attribute it to the owner, so held). design §0's two D204 quotes read identically by eye.
- tables.py at the tip (design instrument, run on a COPY of memfn/src in R/iface/src): "30 declared, 2 named in another file's function bodies" (wf_find_arm x4 sites, wf_floor_arm x1) — §1 goal 1 / §4.4's function-body claim reproduces exactly.
- Every searched table is file-static and its searchers live with it: 10 table-holding files, each table's cross-file readers are only the 4 Table E/arm objects (tables.py + initializer census, IFACE-7).
- §3's per-file export counts vs `nm -g` on build/obj/memfn (22 objects): all 22 match PUBLIC+FAMILY (window_ask 1 = mf_wdecide, wf_agree is MF_TRACE-only); kit.h MF_NS names 137 = §4.3's 134->137; window.h 76 names = 72 prototypes + 4 externs (§4.1).
- §4.3's kit.h names with no outside caller are exactly the stated exceptions (kit_pos_shape/two/full, H3; kit_tie_exchanges/reseeds, family-only by stated reason) plus pre-existing kit_run_at; every other family-defined kit.h name has a non-family caller (git grep -w over memfn/src, src, cli, lib, tests; 36 names).
- window.h is included only by the 19 window_*.c (git grep; plus one test script reading it as text).
- Goal 4: link-level file graph from nm (DEF/USE over all 37 memfn objects): family + presence.o is a DAG (Tarjan: no SCC >1); the whole-kit SCC of 27 runs through compose/finder/gate (design §6.4/§6.5's stated B-era pairs).
- No mutable file-scope state in the 22 files or window.h (grep of non-const file-scope statics: 0; nm b/B/d/D symbols: 0); `use_nothing` emitted in exactly 2 objects (window_span.o, window_stop.o: its two users), no address comparison (design's grep stands).
- U2b duplication: open-coded set membership/count outside kit_pos.c remain only in formhash.c:493 and k1_ref.c:17 (R-1's named exclusions); ofsskip.c's popcounts are on a mask byte, not a 256-set.
- New accessors (U5/O3/A2-A5, 10 functions + 6 set-family names): each has a header or a kit.h group header (kit_pos_in/count/full via kit.h's "THE SET FAMILY" block; wf_span_define shares wf_span_render's); all side-effect-free reads except the stated MOVEs.
- PROVENANCE.md row set == `ls memfn/src` (diff empty); window.c's row gone, 23 new rows present with their origin.
- §9's vform claim for the LEVEL BLOCK alone: every LV_X86/w32/intrinsic spelling is in window_vform.c (grep: none elsewhere in the family) — the residue is IFACE-4's bounds.
Checks: 22 files + window.h + kit.h x {export census, table census, initializer census, header, state, include, cycle, comment-home}; sibling sweep 15 kit files. pcrec compiles used: 0 of 400.

CRITIC COMPLETE
