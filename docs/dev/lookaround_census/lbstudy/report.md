# lbstudy (2026-12-07): lookbehind start strategies under the product lever

Lane lbstudy (opus, read-only), owner "lb-study: go" 2026-12-07; filed by the manager from the lane's final message
(a hook refused the lane's own Write). Main c3f3bdf49, src/cli/lib clean. Davis 2019 NOT counted (no fetch happened;
`python3 -I classify.py --counts < patterns` is the counts-only command). Full intermediate data stayed in the lane's
scratch; the scripts and two summary tables are beside this file.

VERDICT: the reverse blow-up needs a PRIMED lookbehind (reaching before the match start) whose run bytes the body can
also consume; it then grows about w^2/2 states. FIRST-ACCEPT, STOP-BYTE and END-PINNED DROP remove the reverse machine
or cut it to 1-3 states; floating lookbehinds stay quadratic. All checks are FACT-LEVEL (a model takes libpcre2's end and
must reproduce its start); no pcrec artifact implements any of these.

## Premise
`(?<=ab{64})b*` under the lever: reverse-pass, rx_reverse_next_state[5910] (1,970 states x 3), forward 66 states,
prefilter none, primed. 139,586 bytes (default VM 25,188); reverse tables 108,350 (78%).

## What grows (lever, reverse states at n = 2/8/32/64)
- Overlapping run, quadratic: `(?<=ab{n})b*` 11/38/482/1970; same law for `b+`, `b*c`, `(?:b|c)*`, `\d`, `\w`,
  `(?<=a{n})a*` (2026), `(?<!ab{n})b*` (2341), `b*(?<=ab{n})` (2034), `b+(?<=ab{n})b*`.
- Disjoint alphabets, linear: `(?<=ab{n})c+`, `(?<=a{n})c+` 132 at 64 (2n); `(?<!x{n})c+` 258 (4n).
- Inside-the-match lookbehinds: 3-4 states, or n+2.
- `(?<=a[ab]{n})b*`, `(?<=a.{n})x`: the FORWARD machine grows 2^n, overflows to the VM at n >= 16 (not a start problem).
- The DEFAULT handles `(?<=a{n})c+`, `(?<=ab{n})c+`, `(?<!x{n})c+` with the VM `landing` (no reverse); the lever turns them
  into reverse-pass because of the r188 decline.

## Classes (fact; corpus count of our 972 test patterns, primed/inside; reverse C text saved at n=64; checks)
1. FA, first accept: every top alternative is zero-width items then a body nullable by an assertion-free path (no `\K`)
   -> start = the forward scan's FIRST accept; no reverse machine. Corpus 13/0. Saves 108,350/139,586 (`(?<=ab{64})b*`),
   150,760/177,358 (`(?<!ab{64})b*`). 0 wrong: 16 hand shapes (-i, UTF-8, negative, two-lookbehind alternation), n=64,
   200 random (4.72M matched cells). Each clause necessary: trailing `(?=c)` 324 wrong; non-nullable alternative 87,163;
   `\b` on the empty path 5,049; `b+` body 760; lookbehind after the body 2,600.
2. LIT (FA corollary): one fixed literal lookbehind T -> start = end of the first T ending >= search_from (a substring
   search). 0 wrong on 4 shapes incl. n=64; the non-nullable near-miss 4 wrong.
3. STOP, stop byte + offset: one alternative opening with a positive lookbehind having a position j where X = ALL bytes
   of every encoding at j (fold variants included), X disjoint from the later lookbehind bytes AND every byte the body
   consumes, and the BYTE width d after j fixed -> start = last X byte before the end + d + 1. Corpus 107/0. Saves
   108,402/133,767 (`(?<=ab{64})b+`), 32,738/69,621 (`(?<=a{300})c+`). 0 wrong: 14 hand shapes incl. UTF-8, -i, Kelvin
   sign and long s; n=64/300; 330 random (973k matched cells). Each clause necessary: X in the body 957 wrong; X later in
   the lookbehind 2,985; alternation 80,391; negative lookbehind 22,842; `\w` overlap 7,360; -i without the fold 85,488;
   `(?i)k` without U+212A's bytes 1,680; variable byte width under UTF 8,260.
4. ENDDROP, end-pinned: every lookbehind at top level with only fixed-width items after it is a fact about the END, so
   reverse(pattern minus those lookbehinds) gives the same start (1-3 states). Corpus 287/123. Saves 112,132/144,735
   (`b*(?<=ab{64})`), 145,378/173,385 (`b+(?<=ab{64})c`). 0 wrong: 6 hand shapes, long, 230 random (2.26M cells).
   Floating is unsound: `(?:a|b(?<=ab))+c` 4,791 wrong; random floating single-set-prefix shapes 42 of 150 wrong.
5. SPLIT, start-pinned: the lookbehind behind a fixed-width prefix -> reverse(body) + a width-w test per candidate
   (trades bytes for candidates x w time). Corpus 40/4. Saves 86,415/124,934 (`(?<!x{300})c+`). 0 wrong on 5 shapes +
   long; the alternation near-miss wrong. UNCHECKED beyond these (no random hunt).
6. FLOAT: no fact; stays in the product. Corpus 136/4; includes `b+(?<=ab{n})b*`, `\w+(?<=ab{n})b*`, the r161 family
   (whose cost is forward).

Primed vs inside: inside lookbehinds never grew the reverse machine. In our corpus 3/972 grow >1.5x under the lever,
all width >= 36: `(?<!x{300})c+` x5.19, `(?<=a{300})c+` x2.90, a 36-byte literal lookbehind x2.03 (forward growth).

## Not checked
Fact-level only; the r188 failure mode is not reached (none reads the skip landing); FA relies on the priming that
already makes the end correct, UNCHECKED at artifact level; SPLIT has no random hunt; Davis not counted.

## Recommendation (the lane's)
Build order FA (+LIT), then ENDDROP (largest population; a deletion, not a mechanism), then STOP (restores the no-reverse
start the lever lost; derive its byte-set and byte-width clauses exactly); SPLIT only on a measured need. Each is a
start-table row keyed by a fact; the r188 decline stays. U3 size policy: assume reverse cost ~w^2/2 x classes for primed
overlapping lookbehinds, 2w-4w disjoint, flat inside; forward exponential for ambiguous class runs (N1 catches it);
measure reverse and forward separately; assume no strategy until built. On our corpus a w <= 32 admission loses nothing
(every >1.5x grower has w >= 36); frequency in the wild unknown until Davis.
