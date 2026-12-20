# contract lens findings (r240 tdfau3)

## Findings

### CONTRACT-1 (CONFIRMED, doc/design; effort small; blast: listing reason text only, no value moves)
The `tracked` reason's first-met ORDER in the code (`go_rows`, src/facts/groups.c:404-415) and in the spec
(facts_listing.md 4.1.2¶5b) is `unset-path, lookaround, repeated, width, read, start-reset, callout`; the design
of record (fixcap_design.md rev 3 §2.1, the `tracked (reason)` row) orders it `unset-path, width, repeated,
lookaround, read, start-reset, verb, callout`. The plan row records no deviation for this (R-1/R-2 only).
Witness: `x*(?=(a))` (byte or utf8): g1's start is neither S- nor E-fixed (x* before it; after it the match ends
at the lookahead, so its end would be E+1, not E-k), so the design's order says `tracked(width)`; the listing
prints `g1=tracked(lookaround)` (`kit/go.sh subject utf8 'x*(?=(a))'`). Values are tracked either way, so no answer
moves, but U4's ENGINE_WHY names the first tracked group's reason (§4.6) and the manifest/identity gate compares
reason text: the design and the code must say one order. Fix: amend §2.1's row to the code's order (the code's is
arguably the better one: a structural reason before a width one), or reorder go_rows; either way one text. The same false claim sits in src/facts/facts.h's
`PF_GO_REASON_ROWS` comment ("one row per reason in the order section 2.1 meets them").

### CONTRACT-2 (CONFIRMED, doc; effort small; blast: spec 4.1.2¶5b only)
Three sentences of the new spec paragraph (docs/spec/facts_listing.md 4.1.2¶5b) promise what the listing does not
print:
(a) `width` is glossed "some part before or after it has no fixed byte width". `x*(a)` (byte) lists `g1=E-1..E-0`
(part before varies, fixed); `(a)y*` lists `g1=S+0..S+1`; only `x*(a)y*` is `tracked(width)`. The rule the code
(and design §2.1, "an endpoint neither S- nor E-fixed") implements is per ENDPOINT: both the part before it AND
the part after it vary.
(b) "any group in a pattern holding `\K` is `tracked(start-reset)`" contradicts the paragraph's own first-met rule
and `dead`: `a\K(?:(b)){0}c` lists `g1=dead`; `(a)|b\K` lists `g1=tracked(unset-path)`;
`(?(DEFINE)(a\K))x(?1)(b)` lists `g1=dead;g2=tracked(start-reset)`. Should read "no group of such a pattern is
fixed" (or "a group that would otherwise be fixed is `tracked(start-reset)`").
(c) "nothing reads it but this listing yet": the `kinds` fact reads it (facts.def KINDS DEPENDS-ON
`group_offsets`; `live_capture` = some group not dead, src/facts/kinds.c via facts.c pf_derive), and that bit is
listed in 4.1.2¶4. Say "no pass reads it yet beyond the `kinds` row's `live_capture` bit".
Also (d), minor: the `dead` gloss ("it sits only under a zero-count repeat ...") omits the `--no-captures`
strip: `(a)(b) --no-captures` lists `g1=dead;g2=dead` with nothing under `{0}` (true value, wrong explanation;
the 2.1a `demanded` writer). Commands: `kit/go.sh subject byte 'x*(a)'` etc.

## PROBED-AND-HELD

Sub-part (a), soundness of every FIXED/dead value against libpcre2 (kit factcheck; my copy in contract/kit adds
the oracle's PCRE2_UCP flag for --ucp/(*UCP) rows, and subjects above U+00FF are passed as \U escapes because the
kit's \u spelling failed in the oracle's latin-1 step): 0 MISMATCHES over every probe.
- Hand probes, ~245 patterns (byte + utf8), every FIXED/dead group checked on every find-all match: design and
  spec worked examples (all 12 listable ones reproduce exactly, incl. `x(é)y` S+1..S+3, `(?i)x(k)y` S+1..E-1,
  `(?i)k(a)k` tracked(width), `^(a?)(?2)$(?(DEFINE)(a))` g2=dead); nested fixed counts
  (`(?:(?:(a)b){2}c){3}` S+12..S+13, `(?:x(?:(a)){2}){2}` S+5..S+6), n==m vs n<m (`{2,2}` S-fixed, `{1,3}` E-fixed),
  nested n<m inside n==m and vice versa, possessive/lazy/atomic (`a++(b)`, `(a)++b`, `(a)+?b`, `(?>(a)+)b`,
  `{1,2}){2}+`); zero-width bodies at any count (`a(?:())+b?`, `(?:a?())+b`, `(?:(?=a)()){3,7}`, `(?:(\b|\B)a){2}`,
  `(?:(?:a|)()){2,}`); `{0}` and DEFINE (dead); `\G`, `^`/`$` (incl. `$` before a final newline), `(?m)`, `\A`,
  `\Z`, `\z`, `\b`; alternation inside vs outside the group; lookahead/lookbehind/negative bodies (tracked
  lookaround; groups beside them fixed); spliced calls `(a)(?1)`, `(?1)(a)`, `(?&n)`, `(?P>n)`, call-in-repeat;
  linked/recursive `(a(?1)?b)`, `((?:x(?1)?y))z`, `(a)(?R)?b`; backrefs `\1`, `\g{-1}`, `\k<n>`, a backref under
  `{0}` (read, conservative); duplicate names `(?J)`; `\K` in the main path, in a called DEFINE, beside a dead
  group; numbered and string callouts incl. one inside DEFINE; `.` with and without `(?s)`; `\N`; `\h` `\v` `\s`
  `\w` `\d` POSIX classes with and without --ucp/(*UCP), and the (?aD)(?aW)(?aS)(?aP)(?aT) restrictions; classes
  mixing encoded lengths (`[a\x{e9}]`, `x(a|\x{e9})y`, `[\x{80}-\x{7ff}]`, `[\x{800}-\x{ffff}]`, `\x{10400}`);
  caseless inline vs -i flag vs scoped `(?i:..)`/`((?i)x)`/`(?-i)` with k K s S, and ~30 multi-length or
  multi-member fold sets (U+212A, U+017F, U+212B/å, U+2126/ω, ß/U+1E9E, σ/ς/Σ, µ/Μ/μ, Ǆ/ǅ/ǆ, θ/ϑ/ϴ, β/ϐ, в/U+1C80,
  ṡ/ẛ, Ⱥ/ⱥ, U+2C2F, U+A64A, Cherokee U+AB70/U+13A0, İ/ı vs i); byte vs utf8 for the same pattern (`x(.)y`,
  `x(é)y`); `-i --ucp` Latin-1 in byte; empty classes; --no-captures (stripped groups dead, call-kept groups
  live; kinds equal BASE on 3 rows).
- Random fuzz (contract/fuzz.py, fuzz2.py): 240 utf8 patterns over atoms {a b k é 一 . [ab] [aé] (?i:k) (?i:s) \b ^
  $ (?=a) (?<=a) \d \w [^b]} with groups, {2} {1,2} {3} {0} + ? * ++ {2}?, alternations, atomics; subjects over
  {a b k K s 1 é U+212A U+017F}: 1303 matches checked, 934 of them on patterns carrying a FIXED group;
  0 mismatches, 0 compile refusals (so no E2-invariance internal error either).
- Minimum witness length reached: 4-character patterns (`x*(a)`), 1-2 character subjects.
Sub-part (b), held:
- Spelling: listing `g<N>=`, `;`-joined, `none`, `dead`, `tracked(<reason>)`, `S+k`/`E-k`, canonical "S when
  S-fixed, else E" per endpoint: matches spec 4.1.2¶5b and design §2.1 on every probe (`x([a-z]*)` S+1..E-0,
  `(a)+b` E-2..E-1, `x?()` E-0..E-0).
- REPEATS per position (§2.1): (count-1)*w enclosing, count*w before, 0 for a zero-width body at any count:
  held on every probe above.
- Spliced vs linked: spliced = callee width, callee groups not counted (call never descended); linked not fixed.
- `verb` reason absent in code: pcrec parses no backtracking verb (`--list-verbs`: "implements none of these
  yet"; `(*ACCEPT)`/`(*COMMIT)`/`(*F)` refused with --features all); the code header states it (D77). Conditions
  (design's second `read` source) are refused ("(?(...) is not implemented yet"); `(?|` refused, so `repeated`
  is an unreachable guard today, as the design says. Not findings.
- `tracked(read:delivered)` cannot be listed (no composition listing): the known R-2 deviation carried to U4.
Budget note: ~500 pcrec compiles that compiled (~160 more were argv-refused runs of a broken first runner).

## End
CRITIC COMPLETE
