# r344 needbyte-code: one-critic code round
SUBJECT 255d731df, BASE 2be183d22 (merge-base with main, checked). Exports built under the round dir. 2026-12-24.
**Verdict: no answer moved; do not land as is.** The walk's pre-check adds a slow case of another kind than the known one (F1), and its once-a-call guard has no test (F2). F1 has a small fix, tried here.

## Findings
**F1 HIGH, speed (emitted code). The walk's pre-check runs ahead of the SEARCH for the second landmark, so a text with a rare landmark pays a whole pre-check pass where the walk had nothing left to do.** Not the known loss (dense matches): no match, few landmarks. BASE reads such a text with one `memchr` (0.1 instruction a byte).
- Repro, instructions of one find-all, 64 KiB, SUBJECT / BASE: `[a-z]+@[a-z]*hello` utf8 on prose with one `a@`: 116,029 / 6,428 (18x). `\w+@a{1,3}[^a]` utf8, same: 172,623 / 6,431 (27x). `[a-z]+@x` utf8: 20,076 / 6,428 (3.1x). `[a-z]+@xyz` byte on `@` + `z` repeated: 2,689,523 / 6,378 (422x, 41 a byte).
- Reach: 99 of the 102 corpus walk movers measured (3 have no single-byte landmark). Prose (docs/dev/decisions.md, first 64 KiB) with one failing landmark: 27 over 1.5x, 16 over 3x, 2 over 10x, max 35x, none under 0.67x. Same prose unedited: median 1.37, 11 over 3x, 16 under 0.67x.
- Cause: `landmark_position != search_from && !lmwalk_tested` stands before `find_use` in `emit_landmark_walk`. One failed landmark is not "the search has paid for some text", the shape the K249 entry itself names.
- Fix tried (trialD, private tree): ask AFTER the next landmark is found and only once the walk has read 64 bytes (4 + walk back per landmark, plus the verify's length), and always ahead of the reach guard's `break`. Instructions, SUBJECT / BASE / trialD: one landmark, `hello` 116,029 / 6,428 / 6,445; `a@` repeated, `[a-z]+@x` 6,469 / 4,720,109 / 7,451; `xqqq` (K249) 465,185 / 4,524,625 / 465,224; dense matches, `[a-z]+@x` 3,039,078 / 2,520,738 / 2,702,742 (the known loss falls from 1.21 to 1.07). `;` just ahead: 5,245,553 against 4,983,411. Answers: 250 patterns, 453,498 calls, 187 on the walk, 0 differences.
- Two warnings on it: without the test ahead of the `break`, `[a-z]+@[a-z]*hello` on `a@` repeated stays at BASE's 983,412. Merely moving the test below `find_use` cures one landmark, not two (118,948). 64 is a trial value, to be measured.
- needed_level.py cannot see F1: every LEVEL text is dense in landmarks. Add a row with ONE landmark in a text dense in the run's scan byte. PROPOSED: FIX-NOW (owner's price call: the same trade he has open).

**F2 HIGH, check. Nothing tests "once a call".** Plant P4 drops `lmwalk_tested = 1;`: every failed landmark then rescans from `search_from`, quadratic. `(?<=x)q[^;]*;` on `q ` repeated + `;`: 3.7M, 13.7M, 52.5M, 205.7M instructions at 8, 16, 32, 64 KiB (SUBJECT 0.28M to 2.27M). All six suites run stay green. The LEVEL texts lack the needed byte, so the first test returns. PROPOSED: FIX-NOW: a LEVEL row whose needed byte stands at the text's end, and a sabotage row.

**F3 MEDIUM, check. The -1 of `lmwalk_proves` for a landmark of several bytes has no test.** Plant P2 returns the set's lowest byte. Six suites green. It brings K249 back on such patterns: `(?<=x|;)\w{2}[@;][^;]*;(?<=;)`, byte, `-fno-req-run`, goes `emitted` to `dominated` (1 of 1,500 generated patterns). PROPOSED: FIX-NOW: that pattern as a TEXT row (the flag needs a column).

**F4 MEDIUM, contract. The handoff's conditions in the spec are now false for the walk and the character walk.** match_api.md §6.3.7¶11 and tuning.md §2.41¶2-¶7 give a decimal `K` where a pre-check is emitted, a DFA scan is in front and `K` is finite. `(?<=q)@(?:a|b)*z` (landmark-walk) and `(*UCP)\bfoo\b` utf8 (char-step) meet all of that and stamp `"none"`. Only §2.54¶1 says so, and only for the walk. The `handoff` row's `.desc` (printed by `--list-axes`) lacks `cand_front_first` too. PROPOSED: FIX-NOW, text only.

**F5 LOW, contract.** (a) tuning.md §2.54¶4 allows a walk `dominated` or `emitted`; `untestable` also occurs (`\b[a-c]+[qz]\w[;z]`, byte: BASE `dominated`; 5 seen). (b) abi_changelog's item 1 says each moved artifact reads `emitted`; same case. (c) match_api.md §6.3.7¶7 row 3 names `"landmark-walk"` as a scan with no `@` that scans `REQ_BYTE`; `[a-z]+@xyz` stamps `...@4` by row 1, and the walk scans its landmark. PROPOSED: FIX-NOW, text.

**F6 MEDIUM, record. The K249 entry says FIXED for the walk; two walk cases stay at the old level and are not listed.** (a) The needed byte once, ahead of the first landmark: `(?<=x)q[^;]*;` on `;x` + `q` repeated: 4,983,411 (BASE 4,524,623), 76 a byte. (b) `untestable` walks (F5a) have no test at all. For (a) a general form: the prefix can hold no landmark, so after a failed landmark at `j` no match starts before `j + 1`, and the test may begin there instead of at `search_from`, less what a lookbehind reaches. Not tried here; needs the offset of every part tested. PROPOSED: DOC now (list both as open), PLAN for the later start.

**F7 LOW, speed. The character walk loses up to 2.06x where the run's scan byte is dense and the run absent.** `(*UCP)foo\b$` utf8 on `o` repeated: 2,427,340 / 1,179,781. Above the known 1.36, and no matches in the text. Prose gains (0.10 to 0.21 where the word is absent). PROPOSED: NOTED, for the owner's price.

**F8 LOW, compile time.** Movers compile at a median 1.31 times BASE's instructions (113, max 1.43; `[a-z]+@x` 46.9M / 35.8M). Patterns whose text did not move reach 1.13 (`(?<=ab)cd`); the random corpus sample's median is 1.00. PROPOSED: NOTED.

**F9 LOW, old story in comments.** `answers presence itself` stands in tests/codegen/enc_hot_loop.py:44, tests/findings/witness/witness.tsv:17 (of the walk) and S775's SAB_DESC; docs/design/locate_finish.md still specifies `.whole`. abi_changelog: `ahead of the walk; No entry`. PROPOSED: DOC.

## Plants (8, own trees): level, landmark_walk, landwalk.rxt, dfa_stamps, handoff_reach, prechecks
P1 test from the landmark on: RED by an internal error, so compile only. P3 no test in the character walk: RED (kit's define-without-use). P7 `proves` dropped, P8 CLP_OWN read as NEXT: RED (level, landmark_walk). P2, P4: GREEN (F3, F2). P5 (character walk always the entry), P6 (`cand_front_first` without its VM line): GREEN and no emitted byte moved on 3,000 patterns each, so those two lines have no reach found, not a check gap.

## Probed and held
- **Answers**: SUBJECT, BASE and libpcre2 at every character start, plus SUBJECT against BASE inside characters under `-fno-startpos-guard`, texts of 0 and 1 byte up, 13 flag sets, find-all by the iterator (SUBJECT against BASE only). 2,650 patterns finished (seeds 102, 201, 202, 203), 4.80M calls, 162,000 matches, 0 differences. Reach by stamp, `dominated` to `emitted`: 1,335 landmark-walk, 977 char-step. Seed 203 (250 patterns) under ASan and UBSan: clean. Seed 101 hit its time limit: no difference printed, not counted. Seed 103 is void (leak reports from my driver).
- **VM finisher**: no VM hybrid over either body was reached; hybrids over other scans agree.
- **What must not move**: 6,466 corpus patterns x 8 flag sets: only landmark-walk and char-step artifacts move, `abi` digits aside. 15,000 generated: the same, and no `REQ_HANDOFF` changed, so no right hand-off was refused.
- **`&` patterns** (all,bool-ops): 300 compiles, 236 accepted, none on either body, all identical.
- **`presence` and `proves`**: true for every LOCATE row as the comments now word them. The walk's own `memchr` runs from `search_from` on every call; the reach guard's search starts only after a landmark was found.
- **Growth**: at most 2,024 bytes, 6.0 %. K249's own figure holds (69 to 7.1 a byte).
- **needed_level.py**: 0.4 s, pooled, 10 of 17 rows red on BASE. The six suites are green on SUBJECT.
- Not run: `make test`, mech, the trace build's shadow, timing.

## Rulings (main, 2026-12-24)

Verdict accepted: no landing before F1 is cured. The owner's question `early-test-price` is withdrawn until the new prices stand.
- **F1 FIX-NOW**, lane needbyte2. The promise to build to: a call never costs more than a stated small factor of what it cost without the test, whatever the text, and K249's gain stays. Two shapes are compared: trialD (a fixed count of bytes walked), and a test asked once the walk's own reading, times the price of a walked byte against a scanned one, has reached what the test would still have to read. The second needs no tuned count and bounds the loss by construction, where the scan is a plain `memchr`. A run test's dense scan byte (`[a-z]+@xyz` on `z` repeated) needs its own answer.
- **F2, F3 FIX-NOW:** the rows proposed, each with a sabotage row; and a level row with ONE landmark.
- **F4, F5 FIX-NOW** (text, and the `.desc`). **F6 DOC now;** main files the later start as a plan line at the landing.
- **F7, F8 NOTED;** F7's worst (2.06) goes into the owner's question. F9 DOC.
- P5, P6: the two lines without a reach: the lane says why each is kept, or takes it out.
Lesson: a price measured on texts dense in what the feature looks for says nothing of the text that holds ONE; every speed table for a search gets a one-hit row.
