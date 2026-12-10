# CRITIC answers (opus): u2e2b2 — DOES THE PRIMED START ANSWER WHAT libpcre2 ANSWERS?

Read $R/COMMON.md first (R=/var/tmp/pcrec-pcrec/scratch/crit-u2e2b2). Your dir: $R/answers. Budget: 1,500 runs
(drv.sh / oracle2 calls are cheap and not counted; harness .rxt runs count one per block). You run NO plants.

THE ONE QUESTION: Under the levers (`subjectpe ... --engine=dfa --features lookaround`), does every artifact whose
machine takes AXIS D's `primed` row answer what libpcre2 answers, at every start, through every entry that reads a
primed start (`_search` = `rx_search` from startpos, `_match` = `rx_match`, find-all = `rx_next`, and `__retry` /
the reverse pass where they are primed)?

Sub-part (a), the window: the forward window `[max(0, from - before), from)` and the reverse window
`[e, min(n, e + before))` (checkers.md "(a) PRIME"; emit_dfa.c `seed_emit_primed`). Drive START at every offset
0..before+2 and at n, subjects shorter than `before`, `before == -1` (an unbounded side: find a pattern whose
priming table has `before < 0`; product_check / `kit/pc.sh` and dfamemo.c `prime_build` say how), the prefilter /
memchr skip that MOVES `from` (the "WINDOW raise" and later handoffs: a first candidate rejected, the scan resumed
later), find-all's next search after a match (the window then reaches back over the previous match), both subject
edges, anchored hosts (`^`, `\A`, `\G`, `$`, `\z`, `\Z`, `(?m)`), negative polarity, several lookbehinds in one
pattern (two priming obligations), a lookbehind containing a class / alternation of different-length
branches / a counted repeat, caseless (`-i`, `(?i)`), and `-e utf8` (`(?<=éé)x` on `ééx`, a multibyte char split by
the window's low end, a start inside a multibyte char if the API allows it). Also each block of
tests/lookaround/product_prime.rxt with more starts than the file has.
Sub-part (b), the reverse priming: a lookahead consumed in reverse (`x*(?=ab)[ab]+`, `(?=ab)|a`, `z(?=ab)`,
`\w+(?=\d{3})`): does the reverse primed start (`RX_DFA_START "reverse-pass"`, `rx_reverse_primed_seed_state`)
answer right, including `e == n` and `e` within `before` of n?

For EVERY lever wrong answer: first run the same case on `basepe` (BASE: the one-byte seed) and on `subjectp`
without `--engine=dfa` is not needed; classify it as (a)'s own defect (a finding) or a later site's (b)/(c)/(d)
witness (a NOTE citing checkers.md gate item 3a / the site section). E-1 in checkers.md lists the one-byte seed's
known wrong cells; (a) claims to fix exactly those. Also report any compile REFUSAL or internal error under the
levers that a BASE lever compile did not have (a new `pcrec_ctx_fail` from `dfa_prime_of` / `prime_pool_emit` /
`seed_emit_primed` on a reachable shape is a finding: which machine roles can carry `nprime > 0`? `Job.lmdfa`,
`xdfa`, `xrdfa`, `xadfa`, `xprio`, `chkdfa` — find a lever pattern where one of them is primed).

Generate patterns systematically (a small generator over lookbehind/lookahead bodies x hosts x flags is better than
hand picks); compare every cell with kit/oracle2 (A for match, g for all). State the pool size and the MIN/MAX
pattern and subject lengths in PROBED-AND-HELD.

Standing questions you own: none (the structure lens has them).
Output: $R/answers/findings.md (exists; append). Deliver file $R/answers/deliver.txt.
