# KPRICE findings, round keep-design (r280)

## Findings

### KPRICE-1 The quoted worst cost is too low: x1.62 on real text, x2.00 at the limit
CONFIRMED. Severity: doc. Unit KEEP, sections "What moves, and what it costs" (table) and "The price is one short `memchr` per match". Blocks: no, a text fix.
The design says 27 to 40 instructions a match, worst x1.26 on files and x1.20 dense. The memchr is not always short: it runs from the search start to the next needed byte, and a failing search runs it over the whole rest of the text.
- `kit.py cost KPRICE byte 'q=[^&]*&' R/texts/a_english N KO`: 0.128 -> 0.207, **x1.62** (no match; 5 `&` in the file; utf8 x1.60, ub x1.62). Also `(?<=@)\w+\.` on json x1.34, `</?\w+>` on a_english x1.32 with 31 matches.
- `foo\d*,` on 256 KiB of `a` and one last `,`: 0.0942 -> 0.1882, **x2.00**, in byte, utf8 and ub. With `foo1,` last: x1.99.
- One match every 256 / 1024 / 8192 bytes, no `f` between: x1.24 / x1.37 / x1.75, and 84 / 156 / 828 extra instructions a match.
The limit follows from the code: one extra memchr pass, 0.094 instructions a byte, plus 26 to 30 a search. It is large as a ratio only where today's cost is itself close to a bare memchr.
Smallest fix: say "about 27 instructions a search, plus one more memchr pass (0.09 instructions a byte) up to the next needed byte; at worst x2.0, where the start scan never stops". Evidence `R/KPRICE/far.py`, `matrix.py`.

### KPRICE-2 The corpus says 29 of 6,262 move; ordinary patterns move about 35 times as often
CONFIRMED. Severity: design (the size of the change is understated, in both directions). Unit KEEP, "What moves". Blocks: no.
166 patterns I wrote as people write them (`R/KPRICE/pop.py`): 27 move in byte (16%), 46 in utf8 without rates (28%), 27 in ub (16%), against 0.46% / 1.0% / 0.4% in the corpus. Whole everyday families move that the design never names: `<[^>]+>`, `\([^)]*\)`, `\[[^\]]*\]`, `\{[^}]*\}`, `return +\w+;`, `key=[^;]*;`, `if *\([^)]*\) *\{`.
The corpus is a feature-test corpus; its mean (x1.005) says little about users. The stop number "more than 60 byte-mode movers" stays usable, since it counts the corpus.
Smallest fix: name these families in the section, and take the price from them as well (KPRICE's cells are in `R/KPRICE/matrix.pkl`).

### KPRICE-3 By the reading its own program used, form G fails bar 4a; the lenient reading appeared only after G's counts
CONFIRMED. Severity: design (record). Unit KEEP, "Two bars depend on how one sentence is read" and the "Forms tried" table. Blocks: not the build work, but main must rule it first, in writing (see Answers 3).
Re-measured, 29 patterns x 7 files, N against G, ratio floor 0.02 as the lane's `price.py`:

| reading of "A slower cell under x0.05 instructions a byte in absolute terms counts as even" | JSON (bar 1.02) | all (bar 1.00) | 4a |
|---|---:|---:|---|
| raw mean, sentence not applied to means | **1.0231** | **1.0051** | fails twice |
| the cell's own cost is under 0.05 | **1.0231** | **1.0051** | fails twice (it reaches no slower cell that matters) |
| the slowdown is under 0.05 (the design) | 1.0083 | 0.9965 | passes |
| the same for speed-ups too | 1.0083 | 0.9967 | passes |

In ub: JSON 1.0267 raw (fails), 1.0096 by the difference; over all 0.941 and 0.933 (pass). 4b and 5 pass on every reading.
- Plain words: "in absolute terms" set against a ratio does favour the difference. But it speaks of cells that count as slower, which is bar 4b's language.
- What the lane did before G: `price.py` applies the 0.05 only when it counts slower cells (4b) and prints raw means. `exact.py`, which applies it to the mean, reads only G's three result files. Form B was declared "passes 1-4" and does so on RAW means (worst file 1.006, all 0.998). So no form before G needed the lenient reading.
- The stated reason does not hold. Instruction counts here repeat to about 1 part in a million, and 0.05 is half of a whole memchr pass (0.094), so "even" hides just the cost that KEEP adds.
- The design says that without `(?<=\x00\xff)z` "the raw mean is under the bar too". True for JSON (1.0156). False for the over-all bar: still 1.0040 against 1.00.
- It does not say that the criterion's next sentence forbids proposing a form that fails on 4 or 5.
Smallest fix: record "fails 4a on the raw mean, by 0.003 on JSON and 0.005 over all; passes 1, 2, 3, 4b, 5, 6", correct the `(?<=\x00\xff)z` sentence, and drop "nothing by the lenient reading".

### KPRICE-4 The question to the owner carries the low worst figures, and KEEP is a D186 exception that rests on them
CONFIRMED. Severity: doc, but it is the text a ruling will rest on. Section "Not yet asked: `pair-and-longer-compare`", point 3, and "What each go briefing must list". Blocks: the asking, not the code.
D186: a choice change may not lose in any regime; a loss that cannot be narrowed is an exception the owner approves, "never a side effect of a mean". On text with dense matches KEEP loses in nearly every cell, so it needs that exception, and the KEEP section never says so. Addendum 4 (`dense-in-new-byte`) does not cover it: the cause is an extra test.
Point 3 says "nothing you would see on ordinary text ... x1.26 at worst on one tiny case", and "x1.20 at worst" on dense text. Counted: x1.62 for `q=[^&]*&` on the English file, x1.32 for `</?\w+>` on it, x1.26 for `(?m)^a` on lines `a` (dense), and x2.00 at the limit (KPRICE-1).
It also undersells: over 27 ordinary patterns the mean is x0.70 on whole files and x0.84 line by line.
Smallest fix, in place of "That costs ...": "That costs one extra look before each search. On text where matches come every few bytes it is x1.06 to x1.10 on average and x1.26 at worst. Where today's search was already almost free it can double (x1.62 at worst on our real files). On 27 everyday patterns over 7 files the work falls by 30% on average, because the needed byte is often missing."

## PROBED-AND-HELD

- **Not quadratic over find-all.** Case tried: many searches with the needed byte far off. Every match contains its needed byte, so a test never reads past the next match's end, and all tests together read the text about once. `foo\d*,` with a match every 16 to 8192 bytes: at most +0.6 instructions a byte beyond the per-search cost. Nine lookahead patterns with the needed byte only at the end of the text (`foo(?=[^#]*,)` and others), 4 to 16 KiB: quadratic before, in the lookahead itself, and the same after (x1.00). Only `(?m)^a(?=[^#]*,)` moves there, by 29 instructions a match. In utf8 seven or more of the nine returned rc -3 (a limit), so utf8 is covered by one pattern.
- **27 instructions a search** where the byte is near: 26 to 30 in byte and ub, on 8 patterns.
- **Bar 5 on other patterns.** 25 ordinary movers with hand-written matches: tight x1.087, spaced x1.087, worst x1.26. A third generated draw (heads and tails of draws 1 and 2 crossed, 945 patterns, 220 moved, 60 read): x1.062 and x1.082, worst x1.12. Bar x1.10 holds. The lane's own 1.0995 passes by 0.0005.
- **Line by line** (never counted by the design), 27 ordinary movers x 7 files: byte x0.839, ub x0.841, utf8 (46 movers) x0.711; worst x1.24, x1.23, x1.32. Cells that do have matches: x0.904, x0.905, x0.680. So short subjects gain more than whole files.
- **Answers:** match counts and span hashes equal on N and KO in 1,400 cells, and on N, KO and an edited form in 1,374 more. 0 differ.
- **The lane's bar 4 figures reproduce** to the third decimal (1.0231, 1.0051, 1.0267).
- **On the landing tree** (M against MK) `q=[^&]*&` gives the same 0.1283 -> 0.2074.

## Answers for main

**1. Is KEEP worth its price? Yes.** 27 ordinary movers x 7 files, byte mode:

| | cells | mean | slower than x1.05 | faster than x0.95 | worst / best |
|---|---:|---:|---:|---:|---|
| byte absent from the file | 71 | x0.371 | 0 | 36 | x1.00 / x0.03 |
| present, few matches | 112 | x1.017 | 9 | 1 | x1.62 / x0.54 |
| present, a match every 200 bytes or more often | 6 | x1.029 | 0 | 0 | x1.04 / x1.02 |
| all, one subject | 189 | x0.697 | 9 | 37 | x1.62 / x0.03 |
| all, each line a subject | 189 | x0.839 | 21 | 108 | x1.24 / x0.10 |
| crafted dense and spaced texts | 50 | x1.087 | 47 | 0 | x1.26 / - |

ub is the same within 0.002 over all; utf8 without rates is x0.521 and x0.711. Caveat: I ran every pattern on every file, so many cells are a pattern on foreign text; that favours KEEP. On cells with a match, whole files, it is x1.018 (40 cells): there the test costs a little and buys little.
The deciding point is the shape of the two losses. What KEEP costs is bounded: 27 instructions a search plus one memchr pass, x2 at most. What leaving it out costs is not: x160 on `key=on `, and quadratic on K199's text.

**2. A narrower rule? No: KEEP as written.** Scored on 26 ordinary movers. Gain and price are shares of KEEP's, whole files / lines; the dense price is the mean on tight texts.

| rule | moves | gain kept | price left | dense mean | why not |
|---|---:|---|---|---:|---|
| KEEP | 26 | 100 / 100% | 100 / 100% | x1.087 | |
| A: pick rarer than the scan's byte, or attempt scan | 18 | 88 / 83% | 12 / 61% | x1.055 | misses `(?<=key=)[a-z ]*,` (`,` 1.00% against `=` 0.33%): one of the four named faults |
| identity line only | 18 | 88 / 84% | 11 / 44% | x1.048 | misses the same one |
| density line only | 8 | 12 / 16% | 89 / 56% | x1.037 | loses the gain; misses `(?i:t)e +y` |
| an unbounded part before the byte | 25 | 100 / 100% | 100 / 78% | x1.077 | drops one pattern; pcrec would have to state a new fact |
| attempt scan only | 1 | 0 / 0% | 0 / 22% | x1.009 | no gain |
| pick rated at most 0.1% / 0.5% | 14 / 21 | 54 / 94% | 40 / 97% | x1.043 / x1.065 | tuned numbers with no source; both miss the `,` of `key=` (1.00%) |
| Z: test only where `search_from` is 0 | 26 | 88 / 92% | 11 / 86% | **x1.010** | see below |
| test after the scan's first hit (not built, reasoned) | 26 | about all | all but the x2.00 cases | as KEEP | does nothing for the dense price |

Z looks best on ordinary cells and should still be refused. After one early match the rest of the text has no test. `foo\d*,` on `foo1,` and then `foo1 ` repeated: KEEP 0.11 instructions a byte, Z 26.6, as today. `(?<=key=)[a-z]+[^#]*d(?:$|^|#)` after one match: KEEP 0.12; Z and today 93,592 at 32 KiB, doubling with size, so quadratic. K199 shows that this worst case is real, so the 27 instructions a match are what linear find-all costs here.
Any narrowing for a losing regime also has to be discussed with the owner first (D212).

**3. Does KEEP pass its criterion? Main's call, and as written it does not pass.** "Same bars, fresh draw" is enough for bar 5: that draw was fixed before G was counted, and my third draw agrees. It is not enough for 4a, where the corpus and files are the ones C and B were already read on and the reading changed with G. The sentence "a form that fails only on 4 or 5 is reported with its price and is not proposed as the unit" binds the lane; it does not bind main or the owner. Suggested words for the record:
> "KEEP (form G) meets bars 1, 2, 3, 4b, 5 and 6. It misses 4a on the raw mean: x1.023 on JSON against x1.02, x1.005 over all against x1.00. The reading that passes it was chosen after its counts and is not relied on. By the criterion the lane could only report it. Main takes it as the unit all the same, because its cost is bounded (27 instructions a search and one memchr pass) and the fault it removes is not, and no narrower rule tried cures all four faults and stays linear after a match. Its loss on dense matches is a D186 exception for the owner to approve."

## Verdict

- **KEEP: ready with listed text fixes** (my lens: price and rule). Fix KPRICE-1, -2 and -3 in the section and KPRICE-4 before the owner is asked. Main records the ruling on bar 4a. No change to the rule and none to the build.
- **Departure from the architecture note:** the counts support accepting it.
- PAIR, SPAN, TABLE: not in this lens.

## Not checked

- Forced VM and VM with a prefilter (7 and 23 corpus movers): no price counted.
- Times. All figures are instruction counts; a second pass over a subject larger than the cache may cost more than its count says.
- Quadratic find-all in utf8 with lookaheads (rc -3 on most of the patterns tried).
- The "after the first hit" rule was reasoned, not built. Z was scored by editing the emitted C; the narrower rules by choosing N's or KO's cell per pattern.
- `(?<=: )\w+,` carries its test in another shape, so it is in the cost matrix but not in the rule scores.
- Kit note: my first matrix run had two threads writing one temporary name and left 9 non-executable programs in `R/kit/cache` for about two minutes. All 9 were from my patterns; I rebuilt them and every other program of that run. Any "Permission denied" another critic saw from `cost` or `costl` then comes from this. No figure here is from that run.

## End

CRITIC COMPLETE

