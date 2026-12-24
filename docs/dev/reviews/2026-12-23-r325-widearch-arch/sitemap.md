# r325 widearch: sitemap critic

## Read
Read: COMMON.md, D227, D134+add.1, plan rows [WIDE-CLASS-STEP]/[DFA-TABLE-DIAL] (greps before the note).
Own site list, derived from src/cli/lib/spec/tests before opening the note:
- selection: src/opt/select_engine.c (island row forces_island, island_excls, island_refuse, sr_island, island_route, ENGM masks); compile.c fit ladder (irr_island, scan-edge skip, attempt-engine island refusal ~4148, FIT retry/size rows, 1636 !island_route)
- need fact: src/ir/nfa.c pcrec_island_node/needed (A_CTX only, NOT A_WCLASS)
- producer: src/opt/lower_enc.c (A_WCLASS + byte child); src/core/cpset.c pcrec_wcls_set; A_WCLASS arms in opt/, facts/, gen/emit_vm.c, gen/lmwalk.c
- build: nfa.c (nfa_wclass, island_ascii_bits, wrap loop set), dfa.c (island_atoms, caps DK_ISL_SETS/ATOMS, ncell, minimize skip), dfamemo.c (memo bypass), kset.c (PF_WHY_ISLAND), facts/facts.c, known.c, facts_dump.c
- emit: emit_dfa.c island walk/retry/helpers, CAND_SLOT_LOCATE "char-step" row, entry-dead test, emit_vm.c class tables
- dial: core/tune.c, axes.def, cli/main.c --tune, rxt_source.c tune row
- limits: limits.def; diagnostics dfa.c DECLINE rows
- spec/tests: docs/spec, tests naming char-step/island/--tune

## Findings

SITEMAP-1 CONFIRMED (speed; design; effort S in the note; blast radius: every unbounded or end-anchored `$`/`\Z` wide-class pattern). The `rev-end` walk (D164 B3) is missing from the site map, and the ruling table says D164 has "no consequence" (note :87; S11 :110, S13 :112). Today `\p{L}+$`, `\p{L}{3}\z`, `x\p{L}*y$`, `[α-ω]+$` all stamp `RX_DFA_SCAN "rev-end"` (walks back from the subject end); the `step` compiler stamps `"char-step"` + `DFA_MATCH "search-filter"` for all four (pc.sh, -e utf8 --features all). Why: tree/src/core/compile.c:4128-4141 the island branch skips `build_anchored_dfa` AND `pcrec_revend_form_asked`/`revend_choose_form`; `char-step` sits before `rev-end` in `cand_rows[]` (emit_dfa.c:12006, :12036). So the cost changes in kind (work from the end -> a forward scan of the whole subject), not by a constant factor, and no probe or "must decide" item names it. `tuning.md` §2.46/§5 `rev-end` text is also absent from item 11. Fix: add a site row (revend_form_asked + the `rev-end` LOCATE row, D164), a PROBE `\p{L}+$`, and a design item (narrow the line for end-pinned patterns, or an anchored/reverse char-step walk).

SITEMAP-2 CONFIRMED (maintenance; design; effort S; blast: the note's register section and the units that would ride). Roadmap "Ride-along triggers" lines are not quoted or disposed; the note searched roadmap §1 only (note :166-167). Two fire on their own words. (a) roadmap.md H-LADDER: "**Ride-along triggers.** Any new droppable row ([LANDWALK]'s `drop-landmark-walk`); [RUNG-HYB-GROW]; [SIZE-KNEE]; [PFC-WITNESS-BUDGET]; [EFFORT-BUDGET]; [SIMD-SIZE-PARITY]." S6 adds a `fit_rungs[]` row denying an optional form; the note's only disposition is under register row 6c, "not carried: one more row of the existing kind" (note :176) - which is exactly the event, and the area's next step ("name the owner, declare the append shape") is owed or declined by name. (b) H-ABI: "**Ride-along triggers.** Every byte-moving change; [STAMP-REVIEW]; [IFACE-PUSH]." The feature moves emitted bytes for `\p{L}`; H-ABI is not mentioned (S15 asks only whether `abi` steps). H-COUNTS ("... the next change that re-pins any of them") fires if design item 10's re-aimed pins are pins of that kind (SUSPECTED; confirm against X-5's population). H-FLAGS ("[RUNG-HYB-GROW]; [LANDWALK] (its machine); any [COMPOUND] client"), H-SITES, A-DFATOP, A-SEAM, A-SKIP, A-VERDICT ("[SEL-COST]; [STAMP-REVIEW]; [IFACE-PUSH]; [RXINFO-REMODEL]; [ENG-PGO]") do not fire on their lines. Fix: add H-LADDER and H-ABI rows with rides/joins/not-carried and a reason.

SITEMAP-3 CONFIRMED (maintenance; design; effort S; blast: every later addition to the form's "cannot take" list). A tier 2 shape on touched sites with no register row and no proposed row: "can this pattern take the stepped form?" is answered in three tables plus an invariant - `island_excls[]` (select_engine.c:474, start anchor/product), `island_refuse` (:631, captures/VM-only/`--engine=vm`), `span_refusals[]` row `island` (:761, `&`), and the internal-error at compile.c:4152. The note lists them (S3) but RM-2 says "`island_excls[]` stays the one list of what the form cannot take" (note :207), which it is not at T (`&` and captures are not in it: PROBE 5b/7 refusals come from the other two). The preferred row's condition would need all of them ("One question, one primitive"). Fix: correct the RM-2 sentence and either make the three answers one list in RM-2 or propose a register row. (Aggregation may own the shape; this is the register half.)

SITEMAP-4 CONFIRMED (doc; effort trivial). (a) PROBE 6 gives no pattern ("nine script classes in a row"), so 960,814 cannot be re-run; nine scripts of my choice compile today at ~600,000 and are refused by `step` "more than 8 non-ASCII character sets" (route/refusal held). (b) "Zero hits in `src/`: any name for T4 or its rows" (note :66) - the code does name it: "T4 row 1" at select_engine.c:425, nfa.c:1410, dfa.c:4148, compile.c:3935 (rows `bytes-under-theta`/`island-forced` have none). And `T4` already names `st_whys[]` (compile.c:2021), so a new table called T4 collides. (c) P-2 (note :187) lacks the register's size/gate "gate" half and file sites. Fix: print the PROBE 6 pattern, reword the vocabulary line.

NOTE (tier 4, not a finding): S10 says no fact states a class's non-ASCII size (held: no size fact exists). The slice of a set's non-ASCII members does exist as `nonascii_part`/`nonascii_all` (dfa.c:202, :732, both static); a writer in src/facts should reuse it rather than cut its own.

## PROBED-AND-HELD
- Commands: C-1..C-17 counts all reproduce exactly (11, 11, 49, 16, 13, 13, 130, 16, 21, 20, 19, 4, 10, C-14 lines 3804/3897 selection first, 19 files, 3, 12); C-18 empty.
- PROBES 1,2,3,4,5(all four),7 (with `--features all,bool-ops`),8,9 reproduce in route and size (within the --emit-main ~800) on both compilers; PROBE 1 byte DFA at tune -2..2 held. PROBE 6 route held, size not checkable (no pattern).
- "No name for a size fact / T4 table unbuilt": searched theta/T4/nonascii/size names; no built table, no size fact (see note above).
- Sites in my own list present in the note: island row/excls/refuse, island_route readers, decline_kinds, island_ascii_only, fit ladder, deny word, tune `.deny`, cli/rxt `tune` (no change needed), kset/known facts, LOCATE row, anchored/match-here, stamps, VM wcls, byte child, DELEG_SITE. `.island` readers dfa_seeded_entry_can_be_dead / run_accepts_nowhere / memo bypass / minimize skip: coarser-but-sound, no finding.
- Ill-formed input: match_api §9.5¶2a says byte and stepped machines agree; no new answer site.
- Register rows 54, 3, 2, 1, 21, 6a/6b/6c, 15, 19, 46, 22 are relevant and disposed; rows 53/58 touch nearby sites but their events do not fire. P-1 has a fireable second event.

## End
CRITIC COMPLETE

