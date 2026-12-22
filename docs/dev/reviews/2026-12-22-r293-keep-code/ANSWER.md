# ANSWER findings, round keep-code

## Findings


Progress 12:10: 797 of 900 compiles used; 275 patterns, 118 moved plain (80 corpus + 38 generated), the same 118 with -fmemfn-simd. Entry diff (fdiff.py, fdiff.txt): purely additive.

ANSWER-1 CONFIRMED (doc; effort small; blast radius: readers of the stamp). docs/spec/match_api.md (6.3.7¶8, row "dominated"), text this branch wrote:
"already scans that byte and nothing else necessary is left to test". Not true: only the set's PICK is looked at. `z\d*e` (byte mode) stamps
RX_REQ_WHY "dominated", RX_REQ_BYTE "122", scan memchr on z, while `e` is needed by every match and tested nowhere
(likewise: `(?s)z.*e`, `z++b*e`). tuning.md 2.29¶5 and 2.59¶4 say it right (the pick is implied; another needed byte may lack).
Expected: "... and the necessary set's pick is implied (tuning.md 2.59)".
Command: `kit.py ANSWER emit subject 'z\d*e'`; `pcrec --emit-facts` prints req_set 101,122, so `e` is a stated necessary byte.

ANSWER-2 CONFIRMED (harness: the round's own kit, not the subject; effort trivial). R/kit/orc.c gives PCRE2_UTF|PCRE2_UCP for `-e utf8`, but pcrec's `-e utf8`
alone reads \w \d \b as ASCII (cli.md 1.9¶2: "It is opt-in"). `ask` on `é\w*z -e utf8`, text `ééz`, therefore shows a false difference on BASE and SUBJECT alike.
A critic's utf8 \w/\d/\b difference from `ask` is this unless `--ucp` was given. My own first run had it (4 patterns); with PCRE2_UTF alone they read 0.

## PROBED-AND-HELD
Driver d2.c (one binary; base.so and subject.so loaded together, libpcre2 in process; run.py, run3.py, run4.py; outputs out_*.txt). 838 of 900 compiles used.
Population: 275 patterns, 4 refused by both trees (features not built), 118 whose C moves: all 80 corpus movers (29 byte, 51 utf8) and 38 of 191 generated.
The 118 hold the DFA scan with the byte alone, the byte in front of a tested run, attempt scans, VM with a DFA prefilter, lookbehind, lookahead, \K, caseless, utf8.
No generated VM pattern with a backreference moved: those have no DFA in front, every needed byte is REQUIRED there. None of the moved patterns holds one.
(a) Per text: every start offset (character starts in utf8; 8 or so offsets on texts of 4 KiB and more), text against the end guard and against the start guard, search_in, match, match_caps, match_in, match_caps_in, rx_next, rx_next_n(3), find-all by hand, from = n + 1, empty text, NULL text.
 - SIMD off: 118 patterns, 421,437 texts, 7,638,630 searches, 19,096,575 match-here calls, 1,018,572 start offsets where libpcre2 matches; longest text 65,725 bytes: 0 differences from libpcre2, 0 from BASE, 0 crashes. 23 offsets skipped (a give-up of either side).
 - -fmemfn-simd, built at -O2 -march=native: 392,716 texts, 4,941,340 searches: 0 and 0.
 - ASan + UBSan, exact-size heap texts, SIMD off: 392,716 texts, 4,941,340 searches: 0 and 0.
 - Options: -futf-check, -fstartpos-guard=align, --tune=-2, --tune=2, --no-captures; 18 moved artifacts, 63,874 texts, 1,078,768 searches: 0 and 0. Ill-formed utf8 texts are included (against BASE only), so the check's error still comes before the lone test.
 - Not against libpcre2: `(?<=(?:a{30000}b{35536}){0}x)y`, which it refuses; against BASE only, 0.
 - Controls (four hand-changed artifacts of `(?<=@)\w+\.`): wrong byte 24,592 differences; range one past the end, and lower end moved up: guard crash at once. A test over the whole text instead of [search_from, n) gives 0 differences, as it must: weaker, not wrong.
 - The needed byte before the start offset: a byte that only a lookbehind reads is not in the set (`(?<=z)\w*(?<=e)`, `(?<=,)\w+`: REQ_BYTE none), and the run's own lower end still reaches back (`(?<=b)a+(?<=ba)c`: the byte from search_from, the run from search_from - 1). \K: the byte is at or after the attempt's start.
(b) Every function of the emitted file, base against subject, 118 patterns, SIMD off and on (fdiff.txt): the change is only added lines. The .h never differs.
 - Added: one memchr over [search_from, n) at the head of one search body (rx__search, rx__find or rx_search_run). Where the search re-enters with a handoff, also a re-ask from the scan position (rx__search, rx__find, or rx_prefilter for `/(phpmyadmin|wp-admin)/[a-z]+\.php`).
 - Stamps: REQ_WHY dominated to emitted where the test is alone; nothing else moves.
 - rx_search, search_in, match*, next, next_n: text unchanged. They reach the test through the body, and so does rx_match in its search-filter form.
 - SIMD: the same 118 move with the same added lines; no SIMD text gained or lost, and the test itself is plain memchr in both.
 - Substitution: `--subst` and `--emit-support` files are the same on both trees (only the #include name differs).

## End
CRITIC COMPLETE
