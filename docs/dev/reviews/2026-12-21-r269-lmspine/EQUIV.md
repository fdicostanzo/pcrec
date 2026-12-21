# EQUIV: lmspine

## Findings

None.

## PROBED-AND-HELD

(a) The argument, read against src/ir/nfa.c and src/core/compile.c: HOLDS.
- Which R: a candidate reaches the fold only past `finisher-dfa`, so R's `Job.nfa` was built `collapse` false with the PRODUCT
  record (compile.c, `exact_lo`), then wrapped; the island route never reaches `lmwalk_build`. The fold lowers ERASE. The two
  records give one state per lookaround each (`nfa_look`: N_CHK or N_EPS), so state counts agree. A lone element costs |e|+1 states
  (its ACCEPT); R holds e, at least the landmark, ACCEPT and the wrap, so |e|+1 < |R| <= cap. The comment is true, but does not say
  that it rests on the PRODUCT/ERASE counts being equal and on collapse being off.
- The OLD build could not cross either: |P|+1 < |R| by the same count. So there was no old cap-crossing decline or refusal to lose.
  The splice counter is per build and balanced (`nfa_splice`), and its limit is on call nesting, not on length.
- State spanning elements: none. `nfa_cat` flattens and joins `compile_ast` fragments; the trie is inside one A_ALT; `in_tail` is 0
  under this record; the checker list is unused under ERASE; `erased` is only ever OR-ed.
- Later readers of `lmnfa`: only `lmwalk_build`, which rebuilds it from `pl` first (`pcrec_build_nfa` resets n, erased, checkers).
  A re-decision with a changed key overwrites `lmnfa` after ML exists, as it did in BASE; `Dfa` keeps no pointer to it. The arena has
  no byte budget and `subset_elems` is not charged by an NFA build.
- `pl`: `pcrec_spine_build` gives the same left-nested A_CAT spine over the same elements as `lm_cat` plus the landmark (at=1 too).
- `lm_flatten` right to left gives the same order; nested A_CAT opened, A_CAP not, as before. `detail` is still NULL unless
  \G/\K is present. The no-candidate path stops at or before `split`, before any fold, in both.

(b) Runs. Trace records + rc + message + emitted C, BASE against SUBJECT, `--features all`: 0 differences in every set.
| set | patterns | reached RARITY | admitted |
|---|---|---|---|
| generated, byte (b.txt) | 1100 | 344 | 213 |
| generated, `(?i)` (i.txt) | 400 | 126 | 82 |
| generated, `-e utf8`, no \p (u.txt) | 275 | 71 | 32 |
| 30 to 250 random elements, half `--engine=dfa` | 40 | 40 | 40 |
| lookaround-led grid (emitted C, rc, message only) | 80 | not counted | not counted |
| `-e utf8` with \p (emitted C, rc, message only) | 16 | not counted | not counted |
- NFA cap (131072 states): 6 shapes (the filler before L, after L, split round L, nested in one element, with a lookahead, with an
  atomic group), each bisected to its last compiling size and tested at -3..+3, three ways (auto, `--engine=dfa`,
  `--engine=dfa --max-nfa-states=131074`): 126 comparisons, 0 differences. The walk is still ADMITTED at exactly the cap in the
  two shapes whose records were printed (pre, nest); one past it both sides refuse with the same text.
- Largest: 131072 NFA states (131074 raised); 250 elements after the head.
- Controls, edited copies of lmwalk.c on 303 patterns (300 of b.txt + 3), trace compare: `erased` assigned not OR-ed 8 differ; `maxw`
  forgets an unbounded element 46; the fold one element short 108; the real SUBJECT 0. The `erased` edit shows in the TRACE only: on emitted C it was
  0 of 330, because `revend_build_one` re-tests ML's own `erased` and declines. (S4753-S4757 are answer-neutral here: 0 of 250.)

Not covered: the `-i` CLI flag (only inline `(?i)`); two longer utf8 runs with \p patterns hit their wall limit, printed no DIFF
line, and are not counted; BASE failures from stack or memory on very long patterns (the declared targets K148/K150), where
SUBJECT compiling instead is the intended difference, not measured by this lens. "Every pattern" rests on (a), not on the counts.


## End

CRITIC COMPLETE
