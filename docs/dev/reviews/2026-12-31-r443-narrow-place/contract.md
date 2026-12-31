# Critic contract: narrow-place

## Read
D257.md, subject.diff (src, spec, guide, changelog), known.c, lmwalk.c.

## Findings

All commands: `python3 R/kit.py pair - PATTERN`, or `--emit-facts` / `--memfn=...` as named. No answer defect found; no pattern moved against the changed spec text.

### CONTRACT-1 CONFIRMED (doc) + SUSPECTED (speed): "would then test each position in turn" is false for windows the kit skips over
- Where: tuning.md 2.63p2a third sentence; known.c `cc_narrow` comment ("Where every place admits more, the search would test each position in turn"; also the "first bytes the window search can look for" reading).
- Repro: base `([a-z]{8})` is `cover`; its text reads the window's LAST byte and does `rx_mf2_c += rx_mf2_sh[rx_mf2_b]` (a shift table, up to the window's width at a step); `--memfn=no-window-skip` moves that text. Subject: `unanchored`. The kit row is `window-skip` (registry.md 6p8a). Of the 18 corpus movers one pattern (2 rows, `\b(\w\w)\b`) takes the skip at its smallest useful width, 2; no wide skipping window is in that population.
- So the row also takes a search that jumps from grouped patterns such as `([a-z]{8})`, `([a-z]{31})`. D257's population sentence does include them (no narrow place), but its reason and its end trigger (item 2: "byte loop and hop"; R-69 is the byte WALK) speak of the search that walks.
- SUSPECTED speed: long skipping windows may lose to the forward scan by this row, outside D257 item 3's accepted list. Confirm: time `([a-z]{8})` base against subject on text with few long lower-case runs (not timed here).
- Fix: doc, S: "would then look at each position, or skip by a table of the window's last byte". If the timing confirms it, let the row hold where the kit's answer is the skip (asks the kit first), or tell the owner.

### CONTRACT-2 CONFIRMED (doc): D257 and the spec state different populations
- D257 item 1: "a pattern with groups to fill, in whose match no place admits at most two byte values, keeps the old forward scan". Spec p2a and the code add: "where the window search would take the pattern".
- Patterns inside D257's words that do NOT take the forward scan: `([abc]{33})[xyz]` (width 34, past the width limit), `([abc]+)[xyz]`, `([a-y])+[A-Z]`: all `landmark-walk` on base and subject; `([abc][cde])$` is `rev-end`. D257's "for two long class strings that means the landmark walk is declined too" reads as covering the first of these.
- The spec matches the code. Consequence to tell the owner: a cliff at the width limit in the other direction: `([a-y])[a-y][a-y][Z#Q]` is `unanchored` by default and `landmark-walk` under `--window-search-width=2`.
- Fix: S, one clause in D257 ("that the window search would take").

### CONTRACT-3 CONFIRMED (doc): facts_listing 4.5p2, the new last sentence is too wide
- Text: "The landmark walk asks for it too in a pattern whose groups are written from the DFA's span, so `(a*)ab$` ... reads the decision."
- Repro: `(ab)$`, `x(a)b$`, `([abc]*)[def]$`, `^(ab)`: all `RX_VM_SEARCH "dfa"`, all list `unasked`. `(a*)ab$` itself lists `unasked` under `-fno-landmark-walk`. The ask is made only where every earlier row of `lmwalk_conj[]` held (`lc_narrow` is row 11).
- Fix: S: "may ask for it too ... (it does where its own earlier conditions hold)"; keep the example.

### CONTRACT-4 CONFIRMED (doc/maintenance): the landmark row's description and two comments drop the same condition
- lmwalk.c:341 `narrow-place` desc: "no groups to fill, or a place of the match admits at most two byte values". `([abc]+)[xyz]` has groups to fill and no such place, yet the row HOLDS and the walk is taken. Same wording: internal.h:11967 (`pcrec_wide_groups`), known.h:69 (`wide_groups`), known.c:713. `pcrec_lmwalk_conj_row` hands the description out; I found no reader of it in lib, cli or tests.
- Fix: S: "...or the window search declined the pattern before its row `narrow-place`".

### CONTRACT-5 CONFIRMED (doc, PRE-EXISTING sentence in a changed table row): `--memfn=no-window-search` "and the artifact is then the "unanchored" one"
- match_api.md 6.3.4p2 `cover` row, and tuning.md 2.43p3d ("every ... "cover" artifact becomes the "unanchored" one").
- Repro: `[a-y][a-y][a-y][Z#Q]` is `cover`; with `--memfn=no-window-search` it is `landmark-walk`, on base and subject.
- Fix: S: "the artifact then takes the next search that applies (`"landmark-walk"` or `"unanchored"`)".

### The two short answers
- Sibling / right place? It is a PRICE ("this search is slower") in a table of eligibility proofs; its siblings are the landmark walk's `rarity` and `next-landmark` rows. The fact (sets per place) is computed in the right place, once; the second reader has to be told because the choice is not made between the searches.
- General form? Yes: a price between LOCATE rows, from the stop's summed byte rate and whether the kit's plan is memchr, walk or skip, asked for every finisher, not only for patterns with groups. Trigger: a second exception of this kind, or R-69 landing without closing the loss (CONTRACT-1's skip windows are a candidate).

## PROBED-AND-HELD

- Spec examples run: all of p2a (`\b(\d{4})\b`, `([^a-z ])`, `([abc])[cde]`, `([ab])[cde]`, `(a)[c-e]` -i, `\d*(?<=a)(\w)`), the scans of p2's (`([+-])\d`, `(b|c)`, `\b(\w\w)\b`, `(a+?c)`, `(\p{Lowercase}+)\p{Uppercase}` in byte mode: landmark-walk), 4.5p2 (`ab$`, `^ab`, `(a*)ab$`): stamps and listing as the text says, but for CONTRACT-3.
- Fuzz, 150 patterns with place sets known from their construction (byte, -i, utf8, utf8 -i; `\b`, lookbehind, lookahead, `$`, `\Z`, `(?m)`): 32 moved cover -> unanchored, all with no narrow place; 51 with a narrow place kept `cover`; 67 others same text; 0 against the text. seed 4471, contract/fuzz.py.
- Coordinator's sweep read: 18 movers of 8,004, all cover -> unanchored (13 distinct patterns; 5 are also in utf8).
- Row order: a conjunct before C16 that fails keeps today's search (width-limit, exact, end-at-k, entry-const, unmarked-A tried); a kit refusal after it (`([\s\S])`) changes the `why` only, the artifact is the same. With the window search denied, the grouped pattern loses the landmark walk too: that is what p2a says ("changes nothing in it"), same text byte for byte on 3 patterns.
- `--no-captures`, `--engine=dfa`: `cover` kept. `--engine=vm`, `-fno-vm-free-search`, `-fno-prefilter`: same text as base. `-fno-landmark-walk`, `-f[no-]memfn-simd`, `--tune` ends, `--unroll=4`, `-fno-size-term`: forward scan kept as the text says.
- Memos (read): neither key holds the split itself. Both hold the finisher answer and the machines; the one late change of `fit.chosen` found (never-match) has no accepting walk. No failing input found; a guard would be cheap if the split ever changes inside an attempt.
- utf8: a place is a byte (`([α-λ])[a-e]` keeps `cover` through its lead byte). UCP `(\d)`: declined earlier, same text.
- Answers against libpcre2: 10 moved patterns, 1,500 subjects, 1,158 matches, all EQUAL.
- CHANGELOG and guide sentences: consistent with 2.63p2 and D257 item 3. Their timing claims were not measured (no timing allowed).
- Not reached: compound parts beyond the corpus sweep and `(?<g>\b\w)(?&g)*`; size-cap ladder retries (read only).

## End
CRITIC COMPLETE
