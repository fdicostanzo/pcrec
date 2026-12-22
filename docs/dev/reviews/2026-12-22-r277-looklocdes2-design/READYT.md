# READYT: review r277, looklocdes2-design

## Findings

### READYT-1 test-knowledge goes red and is not listed; the analyzer's own reader cannot hold two `freq` blocks

CONFIRMED by the suite's own commands, by hand, on both stand-ins (the suite is absent from `suites.txt`).
`tests/knowledge/run_knowledge_tests.sh` round-trips every shipped bundle (`default` included, policy `all`). Two of its R5 checks fail:
- `pcrec-analyze --dump-doc TBa/src/findings/default.rxt` against `pcrec.TBa -I ... --list-analysis default --view=decoded`: 747 diff lines. The twin keeps one block per kind, so the second `freq` overwrites the first (question, encoding, serves, rows). Control: on N the same compare is empty.
- the resolution digests: `findings_ref.py bundle-digest default.rxt default freq unigram` gives 7b8260b3c3259a41 (a), 13312f5bc7c06223 (b). The listing says 1822fb973b95a4da (byte) and dfd200e9f5675d8f / 6811cc0157aee659 (utf8). Both rows disagree.
R3 stays green, but only because the twin loses the same block from both files: it no longer sees a dropped first block.
The design's §14 cure ("key blocks by encoding") covers `findings_ref.py`'s table only. The twin is product code in `analyze/` (`analyze/count.c`: `bd->blocks[KIND_FREQ]`), which the design never names, and `run_knowledge_tests.sh` calls `bundle-digest` without an encoding.
Severity: maintenance. Unit TABLE. Section "Tests", reds table. New in rev 2 (the suites were run; this one was not). BLOCKS as text: yes, a listed text fix.
Smallest fix: add the row test-knowledge R5 (2 lines). Cure: `--dump-doc` keeps blocks per occurrence, not per kind; `bundle-digest` takes the encoding, and the caller passes the `encoding` column it already reads. Add `analyze/` to "Code".

### READYT-2 Three more suites go red under both tables and are not listed: run_landmark_walk, run_presence, run_pres_picks

CONFIRMED on the artifacts (the scripts themselves were not run: no suite allowed). Script `R/READYT/p1.py`; N / TBa / TBb. None of the three is in `suites.txt`.
1. `tests/codegen/run_landmark_walk.sh:108` (in test-codegen's group): the line `u|unanchored|rarity (no utf8 byte prior)|a+b`. RX_DFA_SCAN is "unanchored" on N, "landmark-walk" on TBa and TBb. The row is the only live utf8 witness that the walk's rarity row declines without rates. Its neighbour `(*UCP)a\sb` still passes, but its stated reason is false.
2. `tests/memfn/run_presence.sh:84` (called by run_finder.sh): witness `(?:é.|ü.){2,3}(?i:cat)` under `-e utf8`. `--memfn=no-pres-set-lead` changes the C on N; on TBa and TBb it changes nothing, so the check prints "the deny moves nothing here (not a witness: K35)".
3. `tests/memfn/run_pres_picks.sh` over `pres_pick_witnesses.tsv` (called by tests/codegen/run_cand_oracle.sh, test-cand-oracle): `set 1 97 -e utf8 ba` expects byte 97; REQ_BYTE is 98 with either table. `leads 1 0` and `rlead 1 0` on `x.*abc -e utf8` expect no set lead under NONE; with a table the artifact tests 120 beside the run. These lines are the tie witnesses of S980. (Read off the artifacts: the trace build is not at hand.)
All three witnesses exist to test the no-rate answer, so the cure is the design's own: keep each with the switch, add a pair without.
Severity: maintenance. Unit TABLE. Section "Tests". Left from rev 1. Text fix, but it BLOCKS until the list is complete: the design says the reds come "from running the suites", and does not say that about 10 of 88 test sections were run.
Smallest fix: add the three rows; add the sentence "sections not run: ..." (READYT-3) and make a full `make test` on the stand-in with the reds read off it the unit's first step.

### READYT-3 The reds table covers about a dozen of 88 sections, and mostly table (a); two opt-in gates pin utf8 mover counts exactly

CONFIRMED by reading `R/evidence/suites.txt` beside `TEST_SECTIONS` (Makefile:470). "Reds, from running the suites on both stand-ins" is not what ran.
- Only under (a): run_encoding_checks, rxtsource, registry, run_codegen_tests, offset_skip, vmhat, dfa_stamps, `l2_promise`, decline pins, product_emit. Table (b)'s test-findings run did not finish (rc 124), so §14 and §15 under (b) are predictions, and `cpert2.txt` holds one table only. test-uprops ran on N only, though the unit adds a product to its sandbox.
- Not run on either, and they read utf8 artifacts: test-knowledge, run_landmark_walk, run_presence, run_pres_picks (all red, READYT-1 and 2); test-cand-oracle, the test-memfn-* sections (finder, rank, rows, deleg, forms), test-prefilter-collapse, test-fallback-table, test-tune-dial, test-partlayout, test-endmark, test-resource, test-possessify, test-ucp, test-compound, test-assertions, test-island, run_lookaround_diff. On my probes of their named utf8 witnesses most keep their stamps; I found no further red, and that proves little.
- test-axes, SUSPECTED: `scripts/emit_sweep.py:542` floors utf8 `-fno-offset-skip` at 376 movers, "AT the measured value". Of 40 sampled DFA_PREFILTER movers, 18 leave `offset-set` for a run or handoff form and none joins; the design has 244 such movers. Also `tests/memfn/d3_floor.tsv:27-28`, exact counts with band 0. The design does not name either file, nor the row for the new flag. A sweep on the stand-in would confirm.
Severity: maintenance. Unit TABLE. Section "Tests". New in rev 2. BLOCKS: no, if the text says what ran and the unit starts with a full `make test` and `make test-axes` on the stand-in the owner's pick selects.
Smallest fix: one sentence naming the sections not run and the runs under (a) only; the two pin files as planned re-pins.

### READYT-4 The note and the switch use two different meanings of "built-in default"; `include <default>` falls between them

CONFIRMED on TBa and TBb, with the rules read from src/parse/rxt_find.c:278-287. A caller's byte-only bundle that says `include <default>` gets the chain [own, `default` at PCREC_FIND_STOP_STORE]; no PCREC_FIND_STOP_DEFAULT link is added. Section "Code" item 3 says that for the note only the STOP_DEFAULT link counts as the built-in default.
- `--analysis inc -e utf8`: the store's default "answers", so no note. The same bundle without the include line gives the same C and does get the note.
- `--analysis inc -e utf8 -fno-default-rate`: the switch silences the STORE link too (its rule), the stamp is `byte-rate=none`, and by the note's rule nothing is printed. This is the very case the second wording ("...; every rate reader takes its no-information answer") is for.
(The prototype prints the note in both, because it excludes both stops; it is also wrong for `--analysis default`, as the design says.)
Severity: design (a diagnostic only; no answer or C moves). Unit TABLE. Section "Code, generator, switch", item 3. New in rev 2. BLOCKS: no, a text fix.
Smallest fix: one identity test for both. The note excludes the built-in default (either stop) unless it is link 0, the one the caller named; with the switch it is excluded always, link 0 included. Add `include <default>` as a test case beside `byteonly`, with and without the switch.

### READYT-5 The generator cannot make its first run, and two checks have no home

CONFIRMED by reading `src/findings/default.rxt` (one line `    freq`) and `third_party/ucd-16.0.0/generate.py`.
- The text says the generator "refuses a file that does not hold exactly two" `freq` lines. Today's file holds one, so the first `make gen-tables` refuses. The builder must first add a bare `    freq` line by hand; the design does not say so.
- "The property check" is named as the catcher of a plant, but no suite or file is given for it. The "digest pin" is not placed either. In run_findings_tests.sh §4 the byte digest is derived from an independent table (`default_ppm.tsv`); for utf8 the expectation must be a literal (or a second ppm file), not `bundle-digest` of the shipped file, or a wrong share stays green everywhere but in `--check`, which recomputes with the same code.
Severity: maintenance. Unit TABLE. Sections "Generator", "Property check". New in rev 2. BLOCKS: no, a text fix.
Smallest fix: "with one block it appends; with two it replaces the second; with more it refuses". Name the suite (run_findings_tests.sh §1 or §4) for the property check and say the digest is a literal.

### READYT-6 Spec hunks and stale texts still missing

CONFIRMED by grep over docs/spec, lib, cli, src, third_party.
- findings.md §1, the row "analysis (bundle)": "at most one data block per kind". False with two `freq` blocks. (rxt_format.md §1.10 says the same twice, at :996 and :1021; the design's hunk covers it if both are meant.)
- findings.md §8.2's table: `declarations`, `provenance` and `freq` are keyed by `kind`. The design changes these rows ("each comment and provenance row gains its `serves` text") but its §8 hunk is only the sentence about the switch. §8.1's `kinds` column also changes: TBa prints `freq,freq`, the design wants `freq` once.
- findings.md §8.5, the decoded view: two blocks print as one run of `freq row ...` lines with nothing between them. The design does not say whether that changes; test-knowledge R5 reads it (READYT-1).
- third_party/CLAUDE.md step 3: "a generator writing a shipped ANALYSIS is found by tests/findings/ §12 from the bundle's provenance `source`, which must be this directory's name". The design makes the first exception and must say so there. generate.py's own header ("four GENERATED files, never hand-edited") too.
- tests/knowledge/CLAUDE.md, tests/findings/CLAUDE.md and the comments of the three witness files in READYT-2.
Severity: doc. Unit TABLE. Sections "Spec hunks", "Other texts". Left from rev 1. BLOCKS: no, a text fix.

## Prior findings

- F13: fixed. No marker comment; the note has a new question (but see READYT-4); the switch is by identity and holds on both tables; `source authored` is stated and is also what ksgen demands; the uprops sandbox is named.
- F15 (TABLE part): fixed in part. test-lookaround, rxtsource and S3485 are listed now, and the moved rows are re-judged, not re-pinned. The list is still not complete: four more checks go red (READYT-1, READYT-2).
- F16, `no-rate` order: fixed. SPAN's tests use plain `-e utf8` until TABLE lands, TABLE then adds the switch, and the swapped order is stated. The registration part holds too, see below.

## PROBED-AND-HELD

- Sabotage rows that stop reaching: held. I evaluated the SAB_REACH command of all 85 rows whose probe names utf8 (270 compiles, `R/READYT/reach.txt`) on N, TBa and TBb. Exactly the seven rows the design names change from reached to unreached: S301, S308, S993, S995, S3450, S3485, S4535, under both tables. Seven rows could not be judged here: S121, S1880, S1881, S497 and S901 do not reach on N either in this set-up, S230 and S231 I skipped. Rows that stay reached but go silent were not run.
- "Two blocks for one (query, encoding) are refused": held. `src/parse/rxt_source.c:668`, with a message that names the query, the encodings and the first line. `ksgen.c` also refuses a `default` block that is not `source authored`, so the provenance choice is enforced at build.

- The switch by identity: 24 cells on each of TBa and TBb (two encodings, switch off and on; plain, `--analysis default`, a byte-only bundle, one with `include <default>`, a caller's own default.rxt, weblog). Every stamp is as the design says. A caller's own byte-only default.rxt under `-e utf8` falls to the built-in table; with the switch, to `none`.
- Round trip: the canonical view of a two-block default reloads and lists again byte for byte (R2), both tables.
- Order of `make gen-tables`: the generators run first, the store is embedded last (Makefile:322-328), so the new product is picked up.
- Registration: the list matches what the last public flag's commit touched (7a0a8f4b9). Bit positions: 37 keys, 27 without a key, one of them the kit's (55), so 26 free and 24 after the two switches; 59 and 60 were never used.
- The pair check's cure: with the switch the utf8 C equals N's (sw.txt, 0 of 6,262), so its input and floors do not move. The unprototyped second pass looks workable: 66 random ASCII pairs with both sides on the switch, only 2 differ in a selection stamp, `(?i)stra` and `(?<!(?i)[a-z])x`; both are the long-s case fold, which the check already has a class for.
- The c_pert cure reverses each block alone; its split at row 256 works because the byte block has 256 rows.
- Sabotage plants: each named catcher can see its plant, once the property check has a home (READYT-5).
- When the owner picks (b): two constants change, the property check gains its equal-rates half; nothing else in the text is only right for (a), except the reds measured under (a) alone (READYT-3).
- [UTF8-LANG-TABLES] (D215): no conflict. A language table is its own named bundle, like weblog.rxt; default.rxt being a product does not touch it, and `source authored` is demanded of `default` only.
- Rulings: D146, D157 (facts only, kit code untouched), D186 (put to the owner as an exception), D191 add. 1 and 2 (census done, refactors listed), D195 (public, because it can be slower), D207 (no abi step; it also retires D160's "an abi event when built", worth half a sentence in the D160 record), D212 add. 5 and 6 (after unit 4), D215: no conflict. The goals are served in their stated order: every unit gates on answers, then growth, then speed.

## Not checked

- No suite, no build: the reds in READYT-2 are read off artifacts. run_pres_picks needs a trace build.
- The rows that reach but may go silent (S461, S294, S458, S1094-S1097) were checked by reading their witnesses only.
- test-axes floors were sampled, not swept (READYT-3).
- The adaptive-dense and HORS_MIN thresholds, and the tables' content (TABLE's).

- Compile cap: the kit counted 392 compiles; the 270 reach probes and about 48 switch cells ran outside the kit, one at a time under nice, so I went over the 500 in total.

## End

VERDICT, TABLE unit: ready with listed text fixes (READYT-1 and READYT-2 must be in the reds table before the build starts).

CRITIC COMPLETE

