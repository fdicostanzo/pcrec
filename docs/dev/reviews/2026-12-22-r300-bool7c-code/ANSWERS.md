# ANSWERS, critic round bool7c (r300)

## Findings

**None.** No machine gave a wrong answer: 0 differences in about 3.5 million compared answers. No finding is SUSPECTED either.

(oracle written from span_row.md semantics before reading any checker or model: R/ANSWERS/orc.py)

## PROBED-AND-HELD

**The oracle** (R/ANSWERS/orc.py) enumerates the left operand's ends in PCRE's order and judges filters over the stretch, from the ruled text. Its controls:
- 700 programs, 58,944 searches (every offset, and the not-empty retry) against libpcre2: 0 differences. Half are plain patterns, half are spans run through my own libpcre2 callouts. Three searches hit libpcre2's match limit and were not compared.
- 1,205 of the fuzzed programs below went through the same callout arm: 106,137 searches, 0 differences. libpcre2 cannot judge an anchor inside a left operand, so there my definition stands alone.
- The 14 design lines I retyped from span_row.md: all as printed.

**In process** (R/ANSWERS/sc.c: span_check.c with one addition, every offset and the retry at every offset; subject's libpcrec.a). Each answer below was compared with the oracle.

| family | programs run | refused | answers | wrong |
|---|---|---|---|---|
| mix: `&` nested to depth 5 in left operands, loops (counted, lazy, empty passes), 1-6 filters, one text under both polarities, empty and nothing filters, operand anchors, `^` `\G` hosts, `$` `\Z` `\z` tails, newlines, caseless, UTF-8 of 1-4 bytes | 2,137 | 266 | 696,558 | 0 |
| cross: lookaheads of 2-6 letters pending over the next spans, lookbehinds and `\b` reading back over them, in loops | 2,207 | 1,516 | 729,118 | 0 |
| edge: counted runs 3-9 (scan edges), filters that count, subjects to 28 | 588 | 73 | 286,304 | 0 |
| aimed by hand from the code, 59 programs (aim.txt), and 15 with `(?>..)` (aim2.txt), 187 subjects each | 59 | 15 | about 145,000 | 0 |

**End to end** (emitrun --froms, open tree, default flags): 1,400 compiles, 1,203 ran, 197 refused, 1,647,122 answers, 0 wrong. Kinds: byte, UTF-8, newline, edge, and `lit` (word alternations, long literals, `^x|..&..$` splits, subjects to about 60 letters).

Longest program 219 characters; longest subject 28 letters in process, about 60 end to end.

**Can this fuzz see a wrong machine?** 60 mix and 60 cross programs on each planted tree.
- Wrong answers seen: S4996 S4997 S4999 S5000 S5001 S5004 S5006 S5009 S5010 S3873.
- S4995, S4998, S5003 and S5011 gave no wrong answer, but refused far more programs than the clean tree. I did not read which assertion fired. S3897 and S4925 also refused more, and gave no wrong answer.
- Not seen: S5002, S5005, S5007, S5008, S5012, S4004. By their own headers the first four are caught by pins, S5012 is in the check's population and S4004 in the simulator.
- S5010 (START forgets later pending members) showed in 1 of 90 programs run, so that shape is thinly covered here too.
- Two plants of my own, 300 programs each: the closure's visited mark ignoring the payload (22 programs wrong) and the emit mark ignoring it (16).

**By reading**: `pay_add` and `pay_test` keep the pair list in checker order; the visited and emit marks key on the payload; a span member cannot be pending twice for one owner, since a loop returns to START only through TEST; the END view's dead reading agrees with an empty stretch at the end.

**What "refused" rests on.** In process, a build that reports an erased construct was counted as refused without compiling each one. I compiled 14 such aimed programs with the open tree: all were refused by name (rows 9, 10). Programs over a state or work limit are in the same column. Three programs in the "run" columns (seeds 214, 100265, 102180) were flagged only because the optional match-here or retry machine declined at its state cap; no answer of theirs differed. One aimed program was refused for my own bad syntax (`\B?`).

**Not tested**: ill-formed UTF-8 subjects; `--ucp`; other flags or engines; subjects over 60 letters; atomic groups beyond the 15 aimed programs.

**Departures from COMMON**: a few short runs went outside `slot` (two oracle smoke runs of seconds, building sc.c, about 20 single pcrec compiles). A careless glob over the session's task directory printed the first 300 characters of some transcript lines of an EARLIER round's critic (u7span3); I used nothing from it.

## End

CRITIC COMPLETE
