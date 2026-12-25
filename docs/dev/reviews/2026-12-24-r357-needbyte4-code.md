# r357 needbyte4-code: the character walk starts at the found word (D232)

SUBJECT 0c0aa4a3f (lane/needbyte), BASE 3c4997a91 (the lane's parent), main at the freeze 0b0f157c7 ("main" below).
One critic, who was also the coordinator (opus). Lenses: contract and answers; emitted versus replaced; general form
(bug fix, sibling of a family, unlocks); check adequacy. Rulings read: D232 and its addendum 1.
Tools and logs: k/ (drv.c, gen.py, speed.py, rspeed.py, reent.py, mk.py, mk2.py, movers.py), sw/ (sweeps), plants/ (diffs).

VERDICT PROPOSED: no wrong answer found. The landing waits on F1 (the owner's figures are exceeded); F2 and F3 are small fixes.

| id | sev | finding | lens | proposed |
|---|---|---|---|---|
| F1 | high (speed, ruled figures) | losses against main larger than those named in D232 addendum 1, in each of its text classes | emitted vs replaced | BACK TO THE OWNER before landing; FIX-NOW: K249's sentence |
| F2 | medium (check) | a character walk that starts 2 bytes too late loses matches and no check I ran sees it | check adequacy | FIX-NOW, one witness row |
| F3 | low (spec) | match_api.md 6.3.2, row "char-step", does not say the pre-check moves the walk | contract | DOC, with the landing |
| F4 | low (check) | two conjuncts of `req_handoff_applies` can be removed with no byte moved | check adequacy | NOTED |
| F5 | unlock | the found word is used once; after one false hit the rest of the text is walked | general form | PLAN |
| F6 | low (test driver) | start_moves_driver.c overruns its token buffer silently | check adequacy | FIX-NOW with F2, or NOTED |
| F7 | style | "did the start move" is decided by comparing the variable's name | general form | NOTED |

## F1 — the prices the owner accepted are exceeded

Instructions per byte, `perf stat -e instructions:u`, gcc -O2, startup removed by the difference of 3 and 1 repeats.
`--ucp -e utf8`. "find-all" is `rx_next` to the end; "one" is a single `rx_search`.

| class in addendum 1 | named worst | measured | pattern | text | entry | main -> subject |
|---|---|---|---|---|---|---|
| one letter repeated, word at no fixed distance | 3.72 | 4.31 | `\b\d*eee\W` | `e` repeated, then ` eee ` | find-all | 16.0 -> 69.0 |
| same | 3.72 | 4.25 | same | same | one | 16.0 -> 68.0 |
| same | 3.72 | 4.19 | `\b\d*oo\W` | `o` repeated, then ` oo` | find-all | 16.0 -> 67.0 |
| one letter repeated, fixed distance | 2.93 | 3.53 | `\beee\W` | `e` repeated | find-all | 15.0 -> 53.0 |
| same | 2.93 | 3.31 | same | same | one | 16.0 -> 53.0 |
| the word back to back | 1.59 | 2.00 | `\b(?:\w\W?)?foo\d` | `foo` repeated | find-all | 14.0 -> 28.0 |
| same, words with a space | 1.59 | 2.53 | `\b\w{2}ooooo\w{3}` | `ooooo ` repeated | find-all | 15.0 -> 38.0 |
| other text | 1.20 | 1.58 | `\b\w+oo\b` | `off of fo ofoo ` repeated | find-all | 28.7 -> 45.5 |
| other text | 1.20 | 1.52 | `\bx*fo{2,3}(?:é\|x)?\b` | `foo=1, zoo=2, boo=3; ` repeated | find-all | 22.7 -> 34.6 |

- All are linear. The first five rows were run at 16, 32 and 64 KiB and the `ooooo ` row too, with the same ratio at each;
  the last two and the `foo` row at 16 and 64 KiB.
- The owner's own two examples reproduce exactly: 3.72 (`\bx*fo{2,3}(?:é|x)?\b`) and 2.31 (`\bfoo\b`).
- WHOSE COST. It is the pre-check's, which the earlier units added, not this unit's move of the start: over the 239 random
  patterns timed, subject against BASE is at worst 1.06. It counts here because addendum 1 rules the landing by these figures.
- WHY `eee\W` costs 53. The edge before the word is tested at each hit, so on `e` repeated every byte is a hit that fails, and the
  test runs to the end at 53 a byte. K249's entry says "the test's own pass at up to 43".
- "Other text" is my own word lists, chosen to be dense in the word's letters, not a corpus. I do not know whether the lane's
  1.20 covers find-all: its evidence was denied to me.
- FALSE TEXT to correct in docs/dev/known_issues.md, K249: "2.93 times there, 3.72 where it does not", "up to 43 instructions a
  byte", "On a text that is not one word or letter repeated its worst is 1.20".

## F2 — a start 2 bytes too late passes every check I ran

Plant (`plants/kisl.diff`): in `emit_req_handoff_rest`, K less 2 on the character walk only, the stamp left right.
- It loses matches: `\b[^a]{2}@` on `f09d92b3 f09d92b3 40 ..` from 0 answers no match; main, BASE and libpcre2 give (0,9).
- GREEN on the plant: `start_moves.py` (45 patterns, 0 bad), `needed_level.py` (13 levels, 16 stamps, 0 bad), and `run.sh` over
  tests/ucp, tests/landwalk, utf8/island_illformed and utf8/axis13_ctx_illformed. NOT run: the rest of the corpus and mech.
- Cause: the witness `\b\w{2}foo` states K = 7, but its text WIDE never puts two 4-byte letters in front of `foo`, so the full
  distance is never used. `needed_level.py` pins the stamp, not the subtraction.
- Fix, tested: a second row with the tokens `f09d92b3 c3a9 666f6f 0a a9`. It is red on the plant (text `f09d92b3f09d92b3666f6f`, got
  none, want (0,11)) and has no failure on the subject. ADD it, do not replace WIDE: the new row alone does not see S471's plant.
- The shared K is also read by the byte machines, whose witnesses I did not run against a plant of the shared fact.

## F3 — the spec row of "char-step"

docs/spec/match_api.md 6.3.2, table row `"char-step"`: "no prefilter, skip or scan edge runs in front of it at this build". The
pre-check now runs in front and gives the walk its start. tuning.md 2.41 says so; this row needs one clause and the pointer.

## F4 — two conjuncts nobody observes

`req_handoff_applies` replaced `cand_path_members(cx) & (CAND_MF | CAND_MATT)` by `pcrec_artifact_has_dfa_scan(cx)` and
`!..locate.nomatch`. Each was removed in its own plant: 0 movers over 8,352 corpus rows, default engine and `--engine=vm`, byte and
`-e utf8 --ucp`. The remaining `cand_front_first` appears to cover both on the corpus. Either say in the comment that they are
belt and braces, or drop them. I did not prove them redundant.

## F5 — unlock: use the next found word too

The hand-off moves the walk once. `\bfoo\b` on English text without `foo`: 2.56 a byte; the same text behind `seafood `: 15.0
(main 16.0; the same pattern without UCP, on bytes: 3.2). One false hit gives up nearly all of the gain. The general form exists: NEXT's `handoff` row
re-enters the search on byte machines. For the character walk it needs a test "the state is the seed state and nothing is
accepted" at a character boundary, and a NEXT cell on the row. TRIGGER: a benchmark cell with `(*UCP)\bword\b` where the word also
occurs inside other words. [WORD-EDGE-AT-HIT] (D232) may make it unnecessary; compare the two first.

## F6, F7

- F6: `unsigned char tok[16][8]` in tests/utf8/start_moves_driver.c: `unhex` writes any length. An 11-byte token of mine ran past its
  row, and the planted fault then passed. WIDE's second token is exactly 8 bytes, the limit. A length check that exits is enough.
- F7: `isl_forward` picks the floor by `strcmp(from, "search_from")`. Right today; a flag from the caller would say it directly.

## PROBED AND HELD

- **Answers, own generator** (random word-edge patterns, 25 tokens of 1 to 4 byte letters, strays, cut leads, surrogates, the caseless
  partners of k and s; every start position; three startpos-guard settings; `-i` in a third). 1,375 patterns that take the hand-off, K from 0 to
  26, 171 million searches, 8.1 million from inside a character, 690,000 ill-formed texts: 0 differences from BASE. From character starts: 0 from libpcre2
  on well-formed text, and 0 from PCRE2_MATCH_INVALID_UTF on ill-formed text.
- The generator can fail: it reports S5394's, S471's and the F2 plant, and a plant that also moves the reverse pass's lower bound.
- **Memory:** 77 patterns, 9.6 million searches under ASan and UBSan (leak check off, my driver leaks): clean.
- **Find-all:** `start_moves.py` compares the iterator with libpcre2's global loop, 0 bad on the subject; my speed runs compare the
  match counts of the builds on every cell, all equal.
- **Growth:** every timed cell is linear at the sizes run.
- **Movers against BASE:** byte 0; `-e utf8` 19; `-e utf8 --ucp` 144; `--engine=vm` 0 in all three. Every mover is a "char-step"
  artifact whose `_REQ_HANDOFF` went from "none" to a number.
- **Plants:** S5393 red in needed_level.py (2 rows), S5394 red in start_moves.py (1), S5395 red in run_pres_picks.sh on a trace build (2; the
  subject is clean at 48), S5396 red in needed_level.py (6), S471 red in start_moves.py (6). I ran the detecting scripts directly, not the
  mech runner. `m6read_check_sab_anchors.py` passes on the worktree.
- **Siblings:** the other rows whose front takes no start are `landmark-walk` and `rev-end`; both stay excluded and the spec names them.

## NOT RUN

`make test-codegen`, the mech matrix and the cloud population check. The emit sweeps ran without their self-check
(`--no-self-check`), so their zeros rest on the utf8 arms showing movers.

## FREEZE DRIFT

main moved to a79727841 during the round; decisions.md gained D208 addendum 7 and D221 addendum 4, neither about this subject. A trial
merge with that main conflicts; the files are in .coord/process.md.

## Rulings (main, 2026-12-24)

- F1: BACK TO THE OWNER, asked as `unicode-word-higher`: D232 addendum 1 rules the landing by its figures, and "other text" at 1.58 is not one letter repeated. K249's sentences are corrected with the fixes, whatever he answers.
- F2, F6: FIX-NOW as proposed (the second witness row is ADDED; the token length is checked). F3: DOC, with the landing.
- F4: FIX-NOW as a comment that says the two conjuncts are belt and braces; they stay. F7: NOTED.
- F5: PLAN, a line in [WORD-EDGE-AT-HIT] with its trigger; compared with that row first.
- Process: both check changes accepted (a ruled worst case is attacked by a generator over both entries; a witness for a largest distance uses all of it).
- Main's own miss: the addendum's figures came from the lane's own patterns and were put to the owner as "the worst". A worst case put to him is attacked by a generator first.
