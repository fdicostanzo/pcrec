# CRITIC READY: looklocdes-design (r275)

## Findings

Scripts and outputs: `R/READY/` (rows.py, r2.py..r5.py, pins.py, pins.out). "Reading" means no plant was built (the round forbids builds); the plant's effect is derived from `R/evidence/span.diff` plus the stamps printed by the kit.

### READY-1 Both witnesses of `no-restart` stay green when the row is disabled
CONFIRMED (stamps + reading). Severity: design (a check that cannot go red). Unit SPAN. Section "SPAN", tables Tests and Sabotage ("each of rows 4 to 10 disabled", "row 8 always lets the wide run through").
Disable row 8 and the walk goes to row 9, `nothing-rarer`, which returns the same consumed run. Row 9's test is "the wide run's pick is not in the lookbehind". The pick of the wide run, read from M under `--engine=vm`: `(?<=x)qzjv[a-z]*\d` = `78717a6a76@2`, memchr 122 (`z`, consumed). `(?<=(foo))bar` = `666f6f626172@3`, memchr 98 (`b`, consumed). So both picks are consumed positions and both patterns keep today's run without row 8. The K<0 soundness guard of the choice has no witness.
Smallest fix: use patterns whose pick is in the lookbehind. Measured on S2, both print row `no-restart`: `(?<=z)ee*` (a DFA, memchr 122) and `(?<=(zq))bar` (a hybrid; wide run `7a71626172@0`, memchr 122). State the rule in the test table: a row's witness must reach a different answer in the rows below it.

### READY-2 Both witnesses of `no-landmark` stay green when the row is disabled
CONFIRMED against the prototype (stamps + reading). Severity: design. Unit SPAN. Same tables.
`(?<=abc)\d` and `(?<=\x00\x01)[a-z]+` have no consumed run and no necessary byte (M: run none, byte none). Without row 7: row 8 passes (S2 re-enters at -3 and -2, so the machine is primed). Row 9 passes (picks are `b`@1 and 0x01@1, in the lookbehind). Row 10 takes the WIDE run, because `rs_holds` ends in `return b < 0` (span.diff). Same artifact, so no red.
The design text does not say what `holds` answers when there is no landmark at all. A builder who reads "or the picked necessary byte as an exact position" literally returns false and gets `landmark-out`.
Smallest fix: (a) state the empty case in row 10; (b) add a witness that rows 8 or 9 would refuse: `(?<=abc)\d --engine=vm -fprefilter`. Measured: S2 prints `no-landmark`, run `616263[30-39]`, and the machine is a hybrid, so row 8 would give the consumed run.

### READY-3 S3484, "re-aimed at row 2", goes silent under SPAN
CONFIRMED by reading. Severity: design. Unit SPAN. Section "SPAN", "Re-aimed: S3455, S3480 and S3484 at rows 2 and 3".
S3484 removes the engine clause, so a forced VM no longer reads as "no re-entry" (tests/mech/sabotages/S3484_*.sh). Its witness is `(?<=foo)bar --engine=vm` in byte mode, detector `[facts-look]`. Under SPAN a forced VM without a prefilter falls through rows 3 to 5 to row 6, `no-scan`, which also takes the wide run. The listing does not move and the reach line still passes. After TABLE it is silent under utf8 too. S3480 and S3455 do stay red.
Smallest fix: S3484's cell carries `-fno-lookbehind-scan` (row 4 then answers "consumed" and the plant shows). Say so in the re-aim list.

### READY-4 SPAN lists no existing expectation that turns red, and there are many
CONFIRMED. Severity: design. Unit SPAN. Section "SPAN", Tests. TABLE has a "what fails, cure" table; SPAN has none and does not say its suites were not run.
Found by matching the 55 byte movers against tests/:
- tests/codegen/run_facts_checks.sh:1180, `[facts-look]`: `(?<=foobar)\d*x` `req_whole_run` `none`. S2 lists `666f6f626172`, K -6. The comment above the table states the old rule too.
- tests/lookaround/d27_l3/l3d27_listing.tsv, config `def`, encoding byte: 15 rows on 13 patterns pin today's run and K. All 13 are movers (for example `(?<=ab)cd` pins `6364` K 0; S2 lists `61626364` K -2). `check_listing.py` compares run and K, in `make test-lookaround`.
- the same file, config `vmpf`: `(?<=abc)\d` and `(?<=xy)\w+` pin `none`; S2 takes row `no-landmark` on both.
The l3 table is the blinded author's record; `check_listing.py`'s header says a moved listing is re-judged against the specification expectation. That is work to plan, not a re-pin.
Smallest fix: run the suites on the S2 prototype before the go, as was done for TABLE, and add the same table.

### READY-5 TABLE: test-lookaround and test-rxtsource are certain reds, not merely "not reached"
CONFIRMED (cells counted; the listing's change read on TB). Severity: design. Unit TABLE. Section "TABLE", Tests.
- `rate:none(utf8)->rightmost` is an expected value on 53 lines in three blinded tables: d27_l1/l1d27_listing.tsv 1, d27_l3/l3d27_listing.tsv 20, d27_l2/l2_promise.tsv 32. The `why` is compared. TB prints `rate:builtin-prior` there (read on `(?<=a)(b)\1x -e utf8`).
- tests/rxtsource/run_rxtsource_tests.sh:5338, `freq-two`, expects the message "one 'freq'", which REPEAT removes.
The general cure ("give it the switch") does not fit the d27 tables: their configs are fixed (`def`, `vm`, `vmpf`, `dfa`) and check_listing.py's header says its rows are "never edited here".
Answer to the brief's question: yes, close the "Not reached" list before a build go. The command is known, the stand-in builds, and two of the five suites are red for certain.
Smallest fix: run those suites on the stand-in and add their rows, with a stated cure for the blinded tables.

### READY-6 The search for affected S-rows misses S3485, and misses six rows the design already knows
CONFIRMED. Severity: design. Unit TABLE. Section "TABLE", "To find the rest".
S3485 (tests/mech/sabotages/S3485_*.sh) requires that `(?<=a)(b)\1x -e utf8` list `req_whole_run` `none`. TB lists `6162`. So it stops reaching. It is not in the design's list. Neither filter finds it: its text has no `none(utf8)` or `byte-rate=none`, and it plants in run_encoding_checks.sh.
The filters also miss S3450, S458 and S1094-S1097, which the design names only because the note did. So the filter is known to be incomplete.
Smallest fix: name S3485. Replace the filter with "run every row whose reach line, detector or witness uses `-e utf8`" (86 have it on the reach line's first line), on the stand-in, and compare with M.

### READY-7 The registration of the two public switches is mostly unnamed, and TABLE's switch has no listing row to live on
CONFIRMED (places read). Severity: maintenance. Units TABLE, SPAN. Sections "Off switch", item 7.
Named: the flag, the macro, the bit, tuning.md sections. Not named:
- src/core/axes.def, the row that makes the CLI accept the spelling (S2 and TB use an environment variable, so no prototype tested this).
- `PCREC_FLAGS_KNOWN`, src/core/internal.h (~850). A bit left out is masked off at intake (src/core/compile.c:2245), so the switch does nothing. tests/core/flag_access_check.py catches it.
- A `--list-axes` row carrying the bit. tests/registry/axes_registry_check.sh:573 and tests/axes/run_axes.sh (FATAL, "no candidate row carries its bit") both require one. SPAN's choice is a private table with "no printer or reader outside facts.c". TABLE's switch denies no table row at all. Both need an entry in `emit_predicate_axes` (src/dump/axes_dump.c, `req-run-fold` is the model). The design must say what those rows print.
- `AXES_PIN` 317 in tests/registry/run_registry_tests.sh:761, +3 per row; tests/ci/cloud_axes_shards.tsv (generated); lib/CLAUDE.md; CHANGELOG.md.
Smallest fix: one checklist in item 7, and the two listing rows written out.

### READY-8 The `no-rate` test cannot land before TABLE
CONFIRMED. Severity: design. Unit SPAN. Tests table row 1; "Order"; ruling R-4 (either order).
The test is `-e utf8 -fno-default-rate`. That switch is TABLE's. An unknown option is refused (checked on M: exit 1, "unknown option", for SPAN's own flag). If SPAN lands first the test does not compile. The plain `-e utf8` form works then (S2 prints `no-rate` for both patterns) and stops testing the row when TABLE lands. The stop number "1 mover under either switch" has the same gap.
Smallest fix: say it per order: SPAN first uses plain `-e utf8`, and TABLE's change adds the switch to those cells.

### READY-9 RM's guard test, "on a fresh attempt", passes with the guard removed
CONFIRMED by reading. Severity: design. Unit RM. Section "RM", Sabotage row 2.
On a fresh attempt nothing is sealed, so `pf_enter` already refuses: "asked before its epoch (E2) was sealed" (src/facts/facts.c:189). That is an internal error with or without the new guard. The guard matters only after `pcrec_facts_seal_e2` (compile.c:3322) and before the forward machine is built (after :3343). No suite or file is named for the "unit check".
Smallest fix: ask between those two points, require the guard's own message, and name the suite.

### READY-10 RM's `req_restored` plant is not seen by the check it names
CONFIRMED by reading. Severity: design. Unit RM. Sabotage row 3.
tests/lookaround/d27_l1/check_listing.py runs `build/pcrec` with four configs and never passes `--harness=restore=`; neither listing file it reads mentions `harness` or `restore` (0 hits in all three files). Restored arms are listed only under that lever.
Smallest fix: name `[facts-look]` in run_facts_checks.sh. Its `h look` rows expect `harness:look` in the `why` of `req_whole_run`.

### READY-11 One predicate for the row and its assertion removes the independent check on DFA artifacts
CONFIRMED by reading; its cost is SUSPECTED. Severity: maintenance. Unit SPAN. Section "Moved below src/gen".
Today `pf_emit_handoff` (src/gen/emit_dfa.c ~9150) spells `negative && !primed` by hand, so a wrong `req_k_reentry_sound` ends in an internal error. If it calls the same moved predicate, the plant "returns true for an unprimed machine" satisfies both. S3405's witness, `(?<=xyz)a+xyz -fno-long-lookaround-dfa`, is a hybrid, and a second guard still refuses it (~15774, "a prefilter keeps a re-entry site at a negative K"). An unprimed DFA artifact has no such guard, and no named test covers one.
Smallest fix: keep the hand spelling in the assertion and say why, or add the DFA witness `(?<=z)ee*` (unprimed DFA, pick in the lookbehind) to that sabotage row.

### READY-12 S-row statements that are wrong or missing
CONFIRMED (rows read; anchor_map.py). Severity: doc. Units RM, SPAN.
- S1707 and S1712 are listed "at the moved predicate". They are not. They plant in `pf_handoff_applies`, on the finish test and the `req_handoff_dropped` test. They need nothing unless those lines change. Only S3405 anchors on the `req_k_reentry_sound` call.
- S494 anchors on the body of `pcrec_artifact_has_dfa_scan` (emit_dfa.c:449), which RM replaces with a call. Not named.
- S474 anchors on `RB_ROW_SCAN(i, w, rn_choice_rows,` (req.c:556), which RM's commit (a) replaces. Not named.
- S311 anchors inside `find_derive_byte_rate_status`, which TABLE edits. The findings.c filter finds it; its anchor should be checked.
Smallest fix: correct the list and run anchor_map.py over the functions RM's commit (a) touches as well.

## PROBED-AND-HELD

- Bits. lib/pcrec.h: highest `PCREC_BIT` is 58; 37 positions have a macro and 55 is the kit's. 59 up are never used. 64 - 38 - 2 = 24 free. The claim holds, and tuning.md 4¶1b agrees (never-used positions first).
- Spec cites: 14 paragraph anchors looked up (findings.md, facts_listing.md, match_api.md, tuning.md). All exist and are about what the design says.
- Removed names: `rb_top_back_displaces` and `fwd_reentry` have no reader in src/ outside req.c, facts.c and facts_derive.h, and none in docs/spec or docs/guide. Comments to follow: run_facts_checks.sh ~1068, req.c 1803-1815.
- "S3481-S3483 stay on AHEAD": by reading, S3481 stays red on `(?<=qz)(?:a.|.a)` (row 3), S3482 on `a*(?=bc)`, S3483 on `\d*xyz(?=abcd)`.
- S3713 and S3715 keep their anchor and their witness.
- S461 and S294 "go silent": their reach stamps are the same on TB as on M. S302, S303, S329, S465, S504, S814 still reach on TB (stamps read).
- Sabotage rows that would go red: rows 5, 6, 9 and 10 disabled, and row 5 moved below row 7 (reading, with each witness's row confirmed on S2).
- Test patterns: 11 of the design's row witnesses run through the kit; each shows the row it is listed for (`no-scan` 1, `no-landmark` 2, `no-restart` 2, `nothing-rarer` 1, `holds` 2, `landmark-out` 1, `no-rate` 2). Shortest witness `(?<=é)x`.
- RM and TABLE are each landable alone from this text. Stop numbers can fail.

## Not checked

- No plant was built, so every "would go red" is by reading.
- The d27 suites were not run on S2 or TB; the cells were matched by pattern and the listing read on samples.
- The other three `landmark-out` witnesses and the pairs under SPAN's switch (the coordinator covered the switch).
- Identity gates and golden manifests in tests/codegen and tests/startset that hold a mover's bytes; the utf8 half of the S-rows beyond the nine reach patterns above.
- "A check that each RM row name, printed by a debug listing of the harness build, fires": no such listing exists today and the design does not say what it prints. Not taken further.
- Language bindings: none looked for beyond the grep for an existing flag's name, which found none.

## End

CRITIC COMPLETE
