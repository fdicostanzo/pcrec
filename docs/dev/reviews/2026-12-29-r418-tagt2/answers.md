# ANSWERS: findings, round tagt2 (r418)

## Findings

No wrong group and no wrong span was found that this change causes. One documentation gap, older than the change.

### ANSWERS-1 `(?m)^` before an ill-formed end is missing from the list of known differences
CONFIRMED (difference to libpcre2; pre-existing behaviour, not made by T2). Severity: doc. Effort: one line. Blast radius: none in code.
- Input: `-e utf8 --engine=dfa`, pattern `(?s)(((?m:^))(?m:$)(?m:^)|(a[^a]??|ab{0,2}?ab)){2,3}|((?m:^)){0,2}(?<!a)`, subject bytes `0a c3`, start 1.
- Observed: match (1,1), group 5 = (1,1). libpcre2 10.46 with PCRE2_MATCH_INVALID_UTF: match (1,1), group 5 unset (its text ends before the stray byte, and there `(?m)^` after the newline does not hold).
- The forced VM gives what the DFA gives (two.c, this pattern, 20,000 ill-formed subjects, every start, no difference). So the new walk is right about pcrec's own rule.
- docs/spec/match_api.md 9.5 paragraph 3 (`s9-5-p3`) lists `$`, `\z`, `\Z`, `(?m)$`, `\B`, `(?<!.)` for this family, not `(?m)^`. It was only visible in a span before; with moving groups a group shows it too. Fix: add `(?m)^` after a newline to that list (and to K74).

## PROBED-AND-HELD

Own checker (drv.c + run2.py): one C driver linked with libpcre2-8 10.46, compares in process. Shares no code with tests/captures/; the pattern generator, hand list and corpus reader are r416's critic's. Subjects lie against an unreadable page (end or start of the text), so a read past either end stops the run.

**Volume**: 4,769 pcrec compiles and 3,082 gcc runs on SUBJECT (plus about 350 patterns on plants and 92 pattern pairs against the VM). 2,875 artifacts WITH moving groups compared (these counts include reruns of the 15 align patterns and the ill-formed-text patterns). 22.3 million subjects, 204 million start positions, 365 million matches, 106 million find-alls. Longest subject 70,006 bytes. No crash, no trap reached, no read past the text.
**Entries, every pattern**: rx_search, rx_search with caps NULL, rx_search_in, rx_match, rx_match_in, rx_match_caps, rx_match_caps_in, from every start up to n+1 (texts to 48 bytes; 14 starts above, 2 on the long texts); rx_next (with and without rx_iter_buffers, from offset 0 and by rx_iter_at, once more after the end), rx_next_n with k 2 to 4 and 64, both with caps NULL. The caps array untouched on every 0 and negative return, and no write past NCAPS (or past k*NCAPS). rx_match's length equals rx_match_caps's. Once each: NULL subject with n 0, an iterator starting past the end (ASan and UBSan clean), `--emit-main`.
**Other routes**: a `.rxt` source with three targets (plain, fields, split; the plain one checked on 5,451 subjects, the fields one identical to the `--pattern` text but for its name); a `--subst` template reading two moving groups by number and name, against python `re` on 4 texts. `--subst` itself refuses `--engine=dfa`, being no pattern option.

**Artifacts with moving groups by kind** (one artifact can count in several; a compound counts its parts):
- search: unanchored 1,852; attempt 764; rev-end 621; cover 57; landmark walk 26. The one-pass caret is not counted apart (it stamps "unanchored"); 36 hand patterns were aimed at it. Start: reverse-pass 1,641, attempt-start 821, pinned 739, landing 102, end-minus-width 17.
- compound "split" 445 (230 artifacts hold two walks, 90 hold three: the parts' and the retry's).
- match-here: its own machine 2,509; the search kept at the position (`emit_span_match_def`) 804.
- retry after an empty match: 1,314 stamped, the walk's retry start seen in 1,282.
- fixed or unset groups beside moving ones 1,973. Groups: 1-3 1,721; 4-15 1,044; 16-63 79; 64 and more 31 (up to 200 asked for).
- a step of its own for the last newline 123.
- tables: premultiplied 2,470, indexed 67, mixed 19. All 13 prefilters but `first-class` alone and `run-pinned` rarely (12).
- size rungs: the landmark walk dropped to fit, 3 patterns of 142 groups (code 497,826 bytes after the drop), checked on 52,004 subjects.
- options, 23 to 69 patterns each: `--tune` -2 -1 1 2, the `-fno-` search denials, 13 `--harness` levers, `--memfn` rows, part layouts, `--size-cap=refuse`, `-fmemfn-simd`. `-futf-check`, `-fno-startpos-guard`: 15 each. `-i` 258, `--ucp` 210, UTF-8 693. Inline flags, `(?J)`, multiline and dotall through families C, V, L.
- all bytes 0 to 255: every sixth byte-encoded pattern, 556 such texts each.
- `-O3` with uninitialised locals filled with a pattern: 39 hand patterns, no difference.
- misaligned starts in UTF-8: refused with caps untouched (guard), moved to the next character (align).
- the test corpus: 1,200 of its 5,527 patterns with a parenthesis (the first files by name), with their own subjects; the other 4,327 were not run (compile budget).

**Ill-formed UTF-8**: 78 patterns against libpcre2 with PCRE2_MATCH_INVALID_UTF. Groups are equal wherever the spans are, but for ANSWERS-1; where spans differ (documented, match_api.md 9.5, 3.1.3) that check says nothing. So a second one: the DFA artifact against the forced VM on 77 patterns, 10.9 million searches with 4.9 million matches, plus match_caps and rx_next: no difference.

**Differences seen and discarded**: `(a?)(?>(b){0,4})a` on `a` and `(()|^){0}[b]` on `0b`: libpcre2 misses the match; BASE's default and forced VM find it too; both are known (tests/captures/moving_check.py:36, tests/fuzz/README.md:364). 30 further reds were my own runner's mistake about `-fstartpos-guard=align` (option dropped, then the wrong direction); repaired and green.

**Plants** (is the checker able to be red): red with wrong answers on S5904 5905 5906 5907 5908 5909 5910 5911 5912 5914 5915 5916 5920. S5913 is red as a C compile error, S5917 as pcrec's internal error ("group N moves and the artifact has no walk to find it"). S5918 and S5919 were not run: S5918 changes which engine the default takes, S5919 only what a match-here "yes" costs.

Read and found right: src/gen/emit_finish.c whole. The points I tried to break: a loop that swallows a last newline with a step of its own (`loop_of` keeps the newline out unless both agree), a loop's list run after zero steps, the "either answer" tests on bytes the search would never pass, the start at offset 0 against the byte before.

## Not reached
- Size rungs other than the landmark drop: no moving-group pattern found that ships by drop-anchored or drop-premul. Whether drop-compound fired was not checked.
- `\G`, checkers, delivered groups, `&`: refused, so only the refusal was seen. `\b` over the Unicode word set also refuses with moving groups.
- Texts over 70,006 bytes; big-endian or 32-bit targets; clang.
- 22 patterns ended early on the driver's 6 second limit, and 5 on an earlier version without one, mostly long texts or many start positions; what ran before the limit was equal. Not looked into whether libpcre2 or the artifact took the time (for `emitted`: `(\s+){2}$` stopped inside rx_match_in at n = 68,598).

## End
CRITIC COMPLETE
