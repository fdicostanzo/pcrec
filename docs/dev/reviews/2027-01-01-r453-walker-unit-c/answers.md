# answers

## Findings

No pattern, text, start in 0..n+3 or entry was found where SUBJECT answers differently from BASE or libpcre2 because of the walker or the group step. One constraint on the merge, one nit.

### ANSWERS-1 (for the merge; not a defect SUBJECT adds) CONFIRMED - the K290 range test must stand in every body that holds a walker, `<p>__span` too, not in the search entry alone
- severity answer (read outside the text); effort small; blast radius: patterns whose groups move, under `--engine=dfa`.
- `_match` calls `<p>__span` directly, so a test placed in `<p>__search` (or its wrapper that fills the groups) is never run on that path.
- Input: `--engine=dfa`, pattern `(?m:^)([^\n ]{2,})?(\W{2}|ab{2}\b)*(b)(?=a)`, `_match` with `pos` = SIZE_MAX-k on short malloc'd texts (k 0..2; texts in answers/b3.*/mba.c, msu.c). Observed under ASan on SUBJECT: heap-buffer-overflow, `su_match -> su__match -> su__span -> su_reqrun -> memchr`. BASE gives the same report by the same path (`ba_match -> ba__match -> ba__span -> ba_reqrun`). Expected: -1, no read.
- The read is in the run pre-check, which `attempt_entry` writes BEFORE the loop; so the test must also stand before the clamp and the pre-check. The branch's own test does not: emit_dfa.c:18250 `if (bound->u.bound.one == CAND_ONE_FROM) pcrec_sb_puts(c, dfa_dir_forward.range_guard);` comes after `attempt_entry`.
- Fix: write the test once in `attempt_entry` (emit_dfa.c), straight after `emit_search_head`, for every `ent`; drop the `CAND_ONE_FROM` one. Add a `_match` from SIZE_MAX-k on a moving-group pattern to the K290 test.

### ANSWERS-2 nit, design - `stay_writes` on a machine whose ends lie some bytes back is reached by no population I built
- `o->stay_writes = o->writes + 1` (walk_state): 114 `loop-writes` states in 578 walkers of answers/n.jsonl, 0 of them with a distance; 0 in d.jsonl, which is made of lookahead ends. Right by reading (the last byte that stayed had its end at `at - 1 - dist`). No action beyond knowing it is unwitnessed.

## Part (b): who holds a walker, and what stops a start beyond the end

Counted over corpus_walker (578, `-e utf8 --engine=dfa`) and 300 of my patterns (default engine); a compound part and the `__find` split were read in the emitters as well.

| function | the walk's bound | what stops n+1..n+3 | what stops SIZE_MAX-k | covered by one test at the front of that body? |
|---|---|---|---|---|
| `<p>__search` | `0` | `start <= start_max` | the same | yes |
| `<p>__search` | `subject_length` | the `for` test | the `for` test, but a clamp, a run pre-check or a length test in front may wrap first (K290, same in BASE) | yes, if before those |
| `<p>__search` | `search_from` | the branch's own range test only | the same | yes; without it, it reads off the text |
| `<p>__find` (utf8 split) | all three | as above; `_next`/`_next_n` ask `lo > n` in `__step` first | as above | yes in `__find`; also if in the wrapper `__search`, since the iterator has its own |
| `<p>__span` (moving groups) | `0`, `subject_length`; `\G` is refused here | the loop test | nothing in front on the `_match` path (ANSWERS-1) | NOT by a test in `__search`; yes in the body |
| `<p>_prefilter` (VM hybrid) | all three | `_search_run`'s `search_from > subject_length`; `__step`'s `lo > n` where the search is split | the same | callers cover it |
| `<p>__f_search` (compound part) | `search_from` | controller: `search_from > subject_length` (emit_compound.c:97) and `ctx->pos > ctx->len` in the match pair | the same | controller covers it |
| `<p>__groups` (group step, asks `at == match_end`) | starts at a found match | called only after found == 1 | the same | not needed |

Check by plant `answers-noguard` (the branch's range test removed; answers/bey2.sh, ASan, entries `_match _match_caps _next _next_n _search_in`): `\G[ab]+$` reads off the text in `__search`, `\G[ab]+b*` with `-e utf8` in `__find`, both through `_match`; the VM hybrid `\G(?:ab|a(b)+)\b` and `(?:^a|b)+` and `\Ga*(b*)` stay clean. SUBJECT itself is clean on all of these. So the `\G`-only walker of a pure DFA artifact is the one body whose loop does not protect itself.

## PROBED-AND-HELD

- Read walk_state / walk_start / walk_write / emit_attempt and every form of state_code.c against the four stay conditions: stay_writes (end or last_nl writing nothing), split states, '\n' leaving a shared class, run line, start-case dropping. No hole found by reading.
- kit `answers`, 900 patterns of my own (answers/b.jsonl: every start family x end atom x repeat, `ab\n `, all texts to 6 letters): 895 OK, 5 PAST-END, 0 diff, 0 oracle diff, 33.5 M calls asked of libpcre2. 300 more under --asan (texts to 5): 293 OK, 2 run timeouts, 5 ASan reports, ALL from starts at SIZE_MAX-k through a prefilter/clamp in front of the loop; the three I replayed against BASE one process a call (answers/bey.c) give the same counts of hits and reads past the text on both trees: K290 as known, not worse here.

- Random families of my own, kit `answers`, every text of the alphabet up to the length given (the shortest texts come first, so any shorter witness was asked), every start, against BASE and libpcre2; 0 diff and 0 oracle diff except as stated:
  - c.jsonl 300: `--engine=dfa` to 6 letters (121 OK, 174 refused by both, 5 PAST-END); `--tune=2` and `-i` to 5; 3 patterns in all ran out of time (VM backtracking).
  - u.jsonl 500 with é, \x{20ac}, \p{L}, \P{L}: `-e utf8` 499 OK, 1 PAST-END; `--ucp` 157 OK, 341 refused by both, 1 PAST-END, 1 BAD explained below. 200 with `(*UCP)` / `(?aW)`: 109 OK, 91 refused by both.
  - h.jsonl 350, sets of high bytes, alphabet a \n ff 80 fe, `--asan`, to 5: 348 OK, 2 reports, both the same on BASE.
  - d.jsonl 450, single-set loops behind lookaheads (ends some bytes back, last-newline views), to 6: 450 OK; 229 have a walker, 106 states with a loop and a last-newline step, 27 with '\n' going back to the state, 7 loops with a distance.
  - n.jsonl 600, `\n(?m:^)` loops (the end writes nothing, the state does), default to 9 letters of `a\n`, `-e utf8` to 6: 599 OK, 1 PAST-END each; 114 `loop-writes` states reached. The corpus reaches that form only by walker_ends.rxt.
  - g.jsonl 500 and g2.jsonl 120, groups that move, `--engine=dfa` (also utf8 and `--asan`): 494 OK + 6 PAST-END; 119 + 1; ASan 112 OK + 8 reports.
- ASan reports and PAST-END: all from SIZE_MAX-k through a clamp, memchr or length test in front. 11 patterns replayed one call a process on both trees (answers/cmp.sh, bey.sh): the same counts of hits and bad reads on BASE and SUBJECT. The rest were not replayed one by one. None from n+1..n+3.
- The one BAD: `(?m)^([a-c]+?|\W(?=a))ab*\z|\G(?:[^é]*|\W(?!b))+ab{0,2}?(?m:(?:$|\Z))`, `-e utf8 --ucp`: BASE -2 (gave up), SUBJECT 0, libpcre2 gives up. Cause read from the stamps: BASE's text is 1,270,858 bytes, over the cap, and drops the prefilter; SUBJECT's fits and keeps it. Better, not worse.
- Entries `_match _match_caps _search_in _next _next_n` and the iterator set to each position, BASE against SUBJECT and `_search_in` against `_search` (answers/ent.py, drv2.c): 147 under ASan, 108 `--engine=dfa`, 120 each `--tune=2`, `--no-captures`, `-e utf8`: 0 differences, 3 timeouts.
- `&` and `&~` behind ^, \G, (?m:^) and mixes, one to three chains, quantified: 640 patterns against BASE and against a by-hand oracle (the left side run by libpcre2, a callout accepting only an end where the other side matches exactly that stretch; answers/amp.py, amp.c), all with a walker, texts to 4 letters and longer random ones, 120 under ASan: 639 OK; 1 flagged only because libpcre2 hit its match limit, BASE and SUBJECT agree. Anchors inside an operand were left out.
- Starts: read `pcrec_code_start`: a case is dropped only where the next is one way and the same go, so the byte before is never asked at 0. d/c/n.jsonl hold 610 artifacts that test `at == 0`, 264 that test `at == search_from`.
- Not reached: a walker's `run` line beyond 2 witnesses; texts over about 30 bytes; `(?aW)` beside `&`.

## End
CRITIC COMPLETE
