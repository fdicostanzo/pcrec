# CRITIC SITEMAP: looklocate (r268)

## Findings

### SITEMAP-1: the NONE-reader list (13 files) misses every test that reaches NONE through `-e utf8` without naming it; several go SILENT, not red
CONFIRMED. The note's 13 files / 74 lines / six rows reproduce for the strings `none(utf8)|byte-rate=none` only. Running kit base with `-e utf8` vs the same plus `-I .../u8bench_evidence/analyses --analysis u8g2s30` (stand-in for the default block), witnesses of rows that never name either string move: `ba` REQ_BYTE 97->98 (S1094 set-tie, tests/memfn/pres_pick_witnesses.tsv:28), `abcd` 100->98 (S1095 scan tie), `x.*abc` 99->98 (S1097; witnesses.tsv:31,51), `(?i:x)abcdefg(?i:y)` --memfn=no-window-search run @7->@2 (S1096), `é@` DFA_PREFILTER offset-set->run-pinned (S458), `ab(c)\1x` REQ_RUN @2->@1 (S3450 reach fails; not in the list), `[0-9]+x[0-9]+e[0-9]+` 101->120 (tests/codegen/run_prechecks.sh §3.7c, not in the list). The silent class: S461 plants in `uniform_mass(k)` (src/core/findings.c `pcrec_find_pos_mass`), a branch taken only when rate==NULL; its REACH and witness still pass under a table (REQ_BYTE stays 120), so the row becomes an equivalent mutant unnoticed. S294 is the same shape (`é@` stays 64; its plant then reaches only data ties, so run_prechecks §3.6/§4.9 no longer separate it). S1094/S1095/S1097 rest on a mass TIE that a table removes. I ran the 91 utf8 SAB_REACH probes both ways: S301, S308, S993, S995, S4535, S3450 stop reaching (S3485 and S1886 use --emit-facts, where my wrapper cannot supply an analysis: not judged). REACH guards alone do not catch S461/S294.
Severity: design (design item 8 is scoped to a population that is too small). Effort: S (sweep by rate==NULL dependence, not by string). Blast: codegen run_prechecks, memfn witness tsv, candoracle, mech rows. Note §4 "What else moves" / item 8.
Fix: state the population as "every check whose verdict depends on rate==NULL", found by running the suites under a stand-in utf8 default and by mutation rows anchored in the `!rate`/uniform arms; say explicitly that S461/S294/S1094-S1097 go silent or move.

### SITEMAP-2: spec sections the table makes false are missing from "what else moves" and item 10
CONFIRMED (`grep -nE "byte-rate|under .-e utf8" docs/spec/tuning.md match_api.md`). Named: findings.md §2/§5/§6 (and item 10 adds facts_listing/match_api "for the run"). Missing: tuning.md §2.27¶3 (line 668: "declares a byte-rate only under the `byte` encoding ... under every other encoding the pick is the rightmost member"), tuning.md §2.54¶2 (line 1163: `(*UCP)a\sb` under -e utf8 "with no byte-rate prior for the encoding, `b` is no rarer than `a`"), match_api.md:2981 (`byte-rate=none` ... "(-e utf8)") and :2459. §2.28¶4/¶5 and facts_listing §4.1.3¶4 (`rate:none(<enc>)`) stay true as generic NONE rules.
Severity: doc (D80 contract change without its hunk). Effort: S. Fix: add tuning.md §2.27¶3, §2.54¶2, match_api.md §6 stamp example to the table's spec hunks.

### SITEMAP-3: the census stand-in `-fno-req-handoff` is not "the wide run"; it also turns AHEAD off, and it over-counts
CONFIRMED. facts.c:286/290: the flag sets BOTH `.fwd_reentry` (BACK) and `.handoff`, read by `rb_top_rg` (req.c:1724-1726), which drops a lookahead's past-the-end bytes. Rows counted as "withheld/moved" include narrower-not-wider runs: `(?<=ab)(?=c)` T run 616263 vs proxy 6162; `(?<=ab)c(?=ab)`; `(?<=foo)(?=bar)b` T 626172 vs proxy 666f6f62. Re-running the census with kit/pcrec-wide (displaces := true) as the second arm, on main's tests/: withheld 208/214/214 (note 212/218/218), DFA/VM 139/69, 141/73 (note 142/70, 144/74), first search byte moves 39/14/36 (note 41/20/38; utf8 untabled is 20 vs 14, 30% over). Command: evidence script with the second `st()` call using the wide binary (SITEMAP/census_wide.py).
Severity: speed/design (sizes a population; design item 3 quotes 142/144). Effort: S. Fix: census with a displaces-only lever (or filter runs that are not supersets), restate the numbers.

### SITEMAP-4: a second options-predicted walk input, `.handoff`, is not in the site map
CONFIRMED (grep `handoff` src/facts/req.c: field :320, read :1716-1726; set facts.c:290). S2 maps only `.fwd_reentry` as "predicts from the options before the engine or machine exists"; `.handoff` is the same kind of prediction for AHEAD/BACK's `++ rg` clause, is read by the same run choice, and RM-1 ("walk stores BOTH the consumed and the wide run") has to say which of its two states the stored wide run is. "What is deleted" names fwd_reentry only.
Severity: design/maintenance. Effort: S (one row). Fix: add it to S2 (or as its own site, class AS-IS with a reason).

### SITEMAP-5: the census and design numbers are main's corpus, not tree T's
CONFIRMED. The note's header says TREE T=345f7b1b7; running `withheld_census.py` with REPO=T (its tests/, which adds tests/lookaround/landctx_answers.rxt) gives 875 distinct, compiled 741/746/746, withheld 220/226/225, DFA/VM 149/71, 151/75, 150/75, moves 43/22/40, two-literal-bytes 37/107/33. With REPO=/home/pcrec/projects/pcrec (main 7417d5360) every one of the note's 854 / 720/725/725 / 212/218/218 / 142/144/144 / 41/20/38 / 30/103/29 reproduces exactly.
Severity: doc. Effort: trivial. Fix: say "corpus = main's tests/" or re-run at T.

### SITEMAP-6: S11's "ten call sites" misses the RETRY rate reader
CONFIRMED. `git grep 'pcrec_find_byte_rate(' -- src/facts src/gen` prints 10, but src/gen/emit_dfa.c:9731 reads the rate through `pcrec_find_set_ppm` (findings.c:782), feeding `pcrec_dfa_cand_ppm` -> RETRY `adaptive-dense` (emit_dfa.c:11637). Question 1 mentions adaptive-dense in prose; S11 and §4 "Readers: the ten call sites of S11" do not count it, and tuning.md §4's `adaptive-dense` row (NONE = cardinality) is one of its behaviour changes under utf8.
Severity: maintenance. Effort: trivial. Fix: 11 readers, name `pcrec_find_set_ppm`.

### SITEMAP-7: S13's printed count is wrong (NOTE)
CONFIRMED. `git grep -n 'pcrec_run_pin' 345f7b1b7 -- src` prints 5 (CLAUDE.md:42, facts.c:469, facts_derive.h:241, kset.c:372, emit_dfa.c:7794), not 6. Severity: doc. Also S1's class "CHAIN->TABLE": `rb_top_rows[]` is already a declared table (the note's own appendix); S1 is a cell leaving a table (the CHAIN->TABLE part is S2's options prediction).

## PROBED-AND-HELD
MY SITE LIST (derived from requirements by grep before opening the note)
- M1 src/facts/req.c: lookaround item walk (rb_look_item, A_LOOK/A_CTX rows, rb_top_back/_displaces), run/set selection, req_byte/req_run/run_pin, K offsets, `why` text (rate:*)
- M2 src/facts/{facts.c,facts.h,facts.def,facts_derive.h,kset.c}: rate threaded into req/kset; fact records and offsets
- M3 src/core/findings.c/.h, findings_table.inc, findings_store.inc, src/findings/default.rxt, src/parse/ks_analysis.c, rxt_schema.def: the rate provider and `serves ... when byte` table
- M4 src/gen/emit_dfa.c: req-use table (handoff, landmark maxoff), pre-check emission, rate readers (scan index, set pick, pos pick), stamps
- M5 src/gen/lmwalk.c: landmark walk reads rate
- M6 src/gen/memfn_sites.c/.h/.def, memfn_stamps.c: site description handed to the kit (spans, offsets, verify, rate kind)
- M7 src/gen/emit_vm.c: VM pre-check / hybrid prefilter users of the same sites
- M8 memfn/src/{kit.h,presence.c,compose.c,window*.c,finder.c,vrun.c,formhash.c}: window spans (negative offsets, verify flag), rate readers, KIT_DENY/opts
- M9 src/dump/{facts_dump.c,findings_dump.c}; src/core/limits.def (floor); cli/main.c; lib/pcrec.h text
- M10 docs/spec/{facts_listing,findings,tuning,match_api,registry,rxt_format,limits}.md
- M11 tests/: codegen (run_encoding_checks, run_offset_skip, run_prechecks, run_codegen_tests, form_census, k50 manifest), findings/*, mech sabotages, memfn/*, lookaround d27 listings, rxtsource, resource, knowledge

Re-run, reproduced: S1 (2), S2 (7), S3 (26 lines), S4 (9), S9 (5 lines), S11 (10), 13 files / 74 lines, six named sabotage rows, decider_census rows, main-vs-T diff claim (memfn/src, req.c, kset.c equal). Probes: VM byte (?<=é)x 0xA9, (?<=qz)e z, K-12, x(?=é) 0xA9, ((?<=qz)e)\1 e/z, (?<=foo) handoff -3, (?<=foo)[ab] none vs [ab]* 666f6f, (?<=\x00\x01)[a-z]+ 0x00, ((?<=foo)bar) pins, (?<=é)xy x then 0xC3, T30 (?<=é)x stays x and (?<=é)e goes 0xA9. Table: x 277, C3 7228, A9 6867 ppm, 15 rarer / 11 commoner letters. signcheck: 3.739/0.117, 3.739, 3.949, 0.085/2.150 G and qz q/z-dense all reproduce (main's build not available: row 1 not run). No src/opt reader of the run (31 lines facts+gen). Compile count: the census is ~5000 pcrec-only invocations per run (no gcc), run as the brief asked at 2 workers.

## End

CRITIC COMPLETE
