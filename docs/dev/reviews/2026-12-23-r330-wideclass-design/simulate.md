# Findings: simulate

## Findings

Conventions: stand-in lines 20,20,60,250,none (rescue.py's); PROTO with WC_LINES; "sum" = the design's pattern cost.

SIMULATE-1 (CONFIRMED by reading; design; small). Section 8's return condition, as written, includes `preferred`: "some attempt's table
answered anything but `forced`, `excluded` or `declined`". A pattern that was preferred, declined at a limit and then refused as bytes
qualifies, so the text rebuilds the stepped machine that already failed. The prototype differs: wcform.c sets `pcrec_wc_could` only when
`why` is non-NULL, i.e. never for `preferred`. The text and the thing measured (177 returns, 6,120 compiles) are two rules. (See later ids for a witness.)

SIMULATE-2 (CONFIRMED; answer/acceptance, breaks goal 1; small-medium). Asking the `yields` row REFUSES patterns that compile today, at all five positions
(also `--tune=2`, whose cell is `none`). `WC_LINES=20,20,60,250,0 PROTO -p rx -e utf8 --features all -o - --pattern '\p{L}{1,200}@'`:
"pattern too large (NFA exceeds 131072 states ...)", rc 1; today 778,142 bytes (384,789 at --tune=-2). Same for `\p{L}{1,150}@`, `\p{L}{1,975}@`,
`<\p{L}{1,300}>`, `\p{L}{0,200}@\p{L}`, `[\p{L}\p{N}]{1,200}=\d` (6 of 6 tried with \p{L} at 150 or more; `\p{L}{1,100}@`, `\p{Lu}{2,400}:`, `\p{Nd}{1,900}:` hold).
With WC_NOYIELD=1 or -fno-landmark-walk every one steps (`\p{L}{1,200}@` 76,394 bytes). Cause: the predicate runs `lmwalk_conj[]`'s `g1`,
which calls pcrec_build_nfa on the byte prefix (src/gen/lmwalk.c:131) before any form is chosen, outside every ladder rung, and its limit is compile-fatal. So
section 5's "rows that read only the tree" is false for `g1`, and "A false yes costs only the old file" does not cover this. The return cannot
save it: it fires only if some attempt's table ANSWERED, and here none did. rescue.py missed it: its one landmark-with-count shape is {2,30}.
Note the predicate discards bounded prefixes anyway, so the cost is paid for a row that would answer no.

SIMULATE-3 (CONFIRMED; speed, breaks goal 2; medium). Match-here of a stepped pattern reads the text where today's stops at one memchr. Today's `rx_match`
on these is `RX_DFA_MATCH "search-filter"`, whose search runs the required-byte test first; section 6's `<prefix>_match` is the bare walk with no entry test (the front is put on
the search only). One failing rx_match at position 0, instructions, 128 / 256 / 512 KiB, balanced:
  `\p{L}+ing` on `a`...: today 12,408 / 24,696 / 49,270; stepped 1,966,137 / 3,932,217 / 7,864,377 (159x)
  `\p{L}+ing` on U+6F22...: 12,406 / 24,687 / 49,271 against 8,694,367 / 17,388,878 / 34,777,698 (700x)
  `[^\p{L}]+\p{L}zz` on spaces 169x; `\p{L}+:\p{L}+` on `a` 169x; `\p{L}+e\d\p{L}` on `a` 169x.
Section 5's row "match-here, required byte, start skip: no yield" is therefore wrong for match-here with a needed byte. Section 6 tests only texts where the FIRST
character fails, so it cannot see a long run that matches the class and then lacks the byte.

SIMULATE-4 (CONFIRMED; speed; medium). Goal 2 ("on a text without a match: at most 4 times") fails on non-Latin texts, and the design's no-match row uses
lower-case Latin only. Zero matches, 128 KiB, instructions a byte today / stepped: Cyrillic `\b\p{L}+\b\d\b` 7.0 / 85 (12.2x); `\b\p{Lu}\b\p{L}\b` 7.0 / 96 (13.7x);
`(?:\b\p{Lu}(?:\b|\B\p{Ll}\b)){2}` 7.0 / 85 (12.2x). Emoji text `\b\p{L}+\b\d\b` 8.1x, `\p{Lu}{1,20}` 4.5x; accented Latin 13.7x and 5.3x. Section 2 names the Russian row a risk
of price on matching text; it does not say the goal's own check fails there. The front does nothing here: each non-ASCII lead byte is in the start set.

SIMULATE-5 (CONFIRMED; size, breaks goal 3; medium). The sum misses tables made large by classes. (i) The floor is a cliff: `\p{sc:Cyrillic}{1,60}` (cost 19, floor 20) has
sum 0 and keeps 732,385 bytes at speed and 344,901 at min-size; `\p{Cyrillic}{1,20}` (cost 21) has sum 420 and steps to 37,244. A two-state difference in
one class is worth 700 KB at EVERY position. (ii) Subset growth is not in a sum: `\p{Greek}.{0,6}\p{Greek}` sum 52, 676,606 bytes, unstepped at speed and under
a balanced line of 60; `\p{Lu}.{0,6}\p{Lu}` sum 148, 880,685 bytes, unstepped at speed (min-size steps both, 38 and 50 KB). So "0 over 250 KB left
at a line of 60" (section 4) is a fact of the census, not of the rule.

SIMULATE-6 (CONFIRMED; size; small-medium). The rule steps patterns whose stepped file is LARGER than today's, with the largest sums of all. Balanced: `\p{Greek}{1,975}@` sum 25,350: 92,039 today,
171,821 stepped; `\p{Greek}{1,975}@\d` 94,924 / 165,556; `\p{Nd}{1,900}:` 96,560 / 158,162. The size ladder has already found today a small form there, so sum and size run in opposite
directions. Where today's answer is the VM: `(?:\p{Greek}?|[^\p{Greek}]*|\p{sc:Han}{1,12}){0,3}\p{L},?\w{2}\p{P}*\p{Cyrillic}*\w` 91,837 / 172,659;
`[^a]{1,12}-+\p{L}[\p{Greek}!]\b` 62,557 / 71,814. In a generated pool, 6 of the 33 patterns newly stepped at speed shrank by under 30% or grew (4 grew), all 6 VM today. The
rule G > 1 of section 3.3 is applied to one-class patterns only; nothing in the table asks it of the pattern compiled. Section 10 calls this rare and gives one 1,728-word case.

SIMULATE-7 (CONFIRMED; design; small). The dial is not monotone, so section 3.3's "the lines rise with the dial by construction" does not give what D227 rules. `\p{Greek}{2,}\p{Lu}{2,}:`
(sum 200, lines 20/60/250): min-size ships today's `landmark-walk`, balanced ships `char-step`, speed ships today's `unanchored`. Trace: both rows answer `yields`; at balanced the
size ladder drops the landmark walk (the byte file is larger there), the table is re-asked and steps; at min-size the byte file fits and stays. So the position that asks for the smallest
file keeps the byte tables BECAUSE they are smaller there. 1 of 115 generated patterns at three positions. The yields read no position at all. (With one class line and no yields, monotone: have > line and one global sum.)

SIMULATE-8 (CONFIRMED sizes, speed loss by the design's own table; speed; small). The sum overstates copies that determinization merges, and steps them at `speed`. `\p{Greek}{0,12}\p{Greek}*` sum 338:
78,540 today, 39,319 stepped; `\p{Greek}+(?:|x|y\p{Greek}+(?:|z...` (10 copies) sum 260: 82,526 / 39,709. The machine is about that of `\p{Greek}+` (74,565, not stepped at speed). G is 2.0, so
the frozen rule at speed (G >= L^2) allows a loss of 1.4; premise.tsv's `\p{Greek}` is 26 against 158 instructions a byte (time not measured here). None of section 3.3's four check patterns
has merging copies. Factored alternations are fine: 12 branches `\p{Greek}a|\p{Greek}b...` give sum 26.

SIMULATE-9 (CONFIRMED; design/doc; small). "Removed 50 of the 52" is a property of rescue.py's pool. On 28 patterns of mine, 3 flag sets, 5 positions: today 11 uneven cells, stepped 8 still uneven (3 removed).
Left: `\b\p{L}{1,40}\b\p{P}` (default and --size-cap=refuse), `(\p{L}{1,40}) \p{Lu}` (both), and under --size-cap=refuse `(?>\p{L}+)x`, `a(?=\p{L})\p{L}+`, `абвгдежзи\p{L}`, and seven scripts then `\p{Lu}\p{L}`.
Three of these patterns ARE taken by the form and declined at a limit, so "the two left are `(\p{L}+)x`, which the form cannot take" does not generalise. `\b\p{L}{1,40}\b\p{P}` is the witness for SIMULATE-1: at
balanced it is preferred, declined, refused with no return (prototype), while section 8's text would build the failed stepped machine a second time.
The general argument also has a gap: "if the accepting compile was stepped ... the return steps it" assumes the stepped build passes the refusing position's limits too, though its size moves with the position's
other cells. No witness for that found; every uneven cell seen is also uneven today.

SIMULATE-10 (reading and arithmetic, not run; speed of compile; small). Section 3.2 gives the price of the cost fact per class and says "kept per attempt", not that equal classes share one computation. The prototype
computes it twice for every written class (`vis`, then `sum_of`, wcform.c), so `\p{L}` written 500 times is 1,000 runs of 6.5 M, about 6.5 G instructions an attempt, and again on each retry. A counted repeat
is one node and is free. The design should state a memo by class.

## PROBED-AND-HELD
- Sum definition: read off the trace and checked by hand on about 10 patterns (nested and open repeats, alternation, lookaround, optional groups, `{2,}`): the prototype agrees with the text, "over the floor" is strict. No separate full implementation was written, so the text-against-prototype comparison is this sample only, and the corpus was not rerun.
- Row order: no disagreement seen; the prototype tests K-form before the exclusions, the text after; the form is the same either way.
- No pattern refused where today accepts, other than SIMULATE-2: 115 generated patterns at 3 positions (their `today` arm at speed only), 28 patterns x 3 flag sets x 5 positions.
- The return works at max-speed and under both flags for the `*` cells seen (`\p{L}{4,900}$ --engine=dfa`, `(?:\p{L}{1,30},){4}`, and others).
- Search growth on Latin, digit, space, punctuation and frequent-needed-byte texts (128 KiB, 41 patterns, 2 to 13 texts each): no search ratio over 4 except on texts with non-ASCII characters. Landmark re-asked under a far landmark (`\p{Greek}{1,975}@`, @ every 3,900 bytes): 6.0 / 6.0. Nested `\b`: fine on ASCII.
- Match counts and span hashes equal, today against stepped, in every measured cell (not compared with libpcre2 here).
- The 1.2 M block bound: a Python port of the recursion on 1,000 to 16,000 one-character ranges visits 81,651 / 145,587 / 273,331 / 528,819 / 917,747 blocks; range steps 94,862 to 1,518,938, linear in the ranges. Holds, per class.
- One claim dropped: the e-mail shape's match-here looked flat today and growing when stepped, but today's call returns -3 (frame limit), so it is no comparison.

NOT DONE: K-form byte equality, --emit-ir and facts listings, the ask-once cost of a twice-refused pattern, the corpus rerun, --engine=vm. The compile budget ran out.
BUDGET: 1,549 pcrec compiles by the counter file, 49 over the 1,500 allowed (the last batch was started without checking the count); gcc builds, about two for each measured pattern, are not in that figure. Nothing was compiled after that was seen.
Witness range: smallest `\p{L}+ing` (SIMULATE-3), largest `\p{L}{1,975}@` (SIMULATE-2).
Scripts: h.py, a1.py, a2.py, g1.py, g2.py, g3.py, r1.py, r2.py, w1.py, costpy.py in this directory.

## End
CRITIC COMPLETE
