# k279: is a prefilter with collapsed counts worth keeping?

Measured 2026-12-29 on lane base 1e38d3a86, x86 dev box, gcc -O2, `perf stat -e instructions:u`. Instruction counts only. Nothing in `src/`,
`cli/`, `lib/`, `memfn/` changed. All figures are instructions per text byte (i/B), find-all, at about 32 KB unless said.

## Answer

No fact known at compile time separates winners from losers: **the same pattern is both.** The collapsed filter wins by rejecting text without
running the VM, and loses by reading the same text again on other texts. What compile time can tell is which patterns *can* be hurt.

- Collapsed: 23 distinct patterns of 7,668 (corpus 7,380, bench 375), 39 pattern-and-encoding pairs; 18 corpus, 5 bench. All arrive by the DFA-overflow rung.
- The filter makes the text of the K279 kind quadratic on **15** of the 23. Two more (`a.{1,50000}z`, `a{0,65535}b`) are quadratic without it too. Six stay flat.
- On **5** of the 15 it is also quadratic on ordinary-looking text with many matches.
- On two of the 15, `\p{Lu}.{0,14}x` and `(?:\p{L}{1,50} ){3}`, it won on no text measured. Many others win on non-matching text or prose, by 3 to 23 times.
- The exact filter with raised limits mostly does not exist: the table-DFA ceiling (32,000 states) cannot be raised. It built for one pattern (the
  syslog timestamp one), where it costs about the same as the collapsed one.
- Premise reproduced: 930 / 3,661 M (default) and 26.7 / 53.3 M (`-fno-prefilter`) at 7,500 / 15,000 letters.

Selected rows, default | `-fno-prefilter` (full table `k279_evidence/table.tsv`; utf8):

| pattern | prose | non-match | many matches | hurting text, 8 KB -> 32 KB (default) | same, no filter |
|---|---|---|---|---|---|
| `(?:\p{L}{1,50} ){3}` | 411 \| 307 | 294 \| 282 | 42,747 \| 65 | 131,986 -> 515,997 | 3,550 |
| `(?:\p{L}{1,80} ){2}\p{Lu}` | 169 \| 440 | 16 \| 273 | 120,110 \| 127 | 126,264 -> 486,290 | 5,647 |
| `\p{Lu}.{0,14}x` | 0.1 \| 0.1 | 0.1 \| 0.1 | 29,931 \| 49 | 112,956 -> 448,958 | 896 |
| `@.{2,30}[à-ö]{0,8}\z` | 0 \| 0.1 | 0 \| 16 | 60,707 \| 679 | 31,388 -> 121,392 | 1,351 |
| `\b(?:fail\|abort\|panic)\b.{0,256}\b(?:disk\|…)\b` (bench) | 10 \| 10 | 15 \| 82 | 1,766 \| 41 (matches on one line) | 24,806 -> 87,325 | 4,100 |
| `(1{0,30}?[^]abc][^abc]){8,8}0+\|a` | 37 \| 845 | 334 \| 566 | 1,209 \| 1,606 | 57,166 -> 225,168 | 2,267 |
| `\b\p{L}{1,160}\b\p{P}` | 39 \| 132 | 18 \| 150 | 120 \| 74 | flat 49 -> 48 | 89 |

The same answers in every arm and text (some hurting texts end in a give-up, the same one in both arms).

## Cause

Read in the emitted C of `(?:\p{L}{1,50} ){3}` (`rx_search_run`): after a failed attempt the loop steps one character and calls `rx_prefilter`
again, and every new search call starts with it. `rx_prefilter` reads forward as far as the *collapsed* machine stays alive, then back to the
start. `{1,50}` became "one or more", so that is the whole run of letters and spaces. The one thing changed to check it: `-fno-prefilter`.
Two shapes, both of them that one reading repeated:

- **A, after failed attempts:** a later start position lies inside what one run of the filter reads. A long run plus what the pattern needs is quadratic.
- **B, between matches (find-all):** after a match ends, the filter's preferred match can read on into later text. Every call reads it all again.
  A greedy collapsed repeat does; the lazy bench forms (`.{0,64}?` and up) stop early and stayed flat.

## The rule, tried on patterns it was not found on

16 new small patterns with the collapse forced (`-fprefilter-collapse`, byte, `--engine=vm`), predictions written into `heldout.py` before the run.
As marked: 28 of 32 cells right (`heldout.tsv`). The four misses, and a fifth mark that was right only by a bad text:

- B twice (`(?:\d{1,3};){2}`, dotted quad): my text had spaces, which end the filter's run. Without spaces both are quadratic (74,740 and 49,821 i/B).
- A once (`(?:\d{1,3};){2}`): the text had one `;`. With many: quadratic (112,105).
- A once (`(?:ab,){1,5}c`): I marked it flat against my own rule (`a` does recur inside the run). Quadratic (170,764).
- `=[^;]{0,16};`: marked flat, its text had one `=`. With many: quadratic (352,423).

The corrected texts (`extra.tsv`) were chosen after seeing the first results, so that part is explanation, not prediction. Where the exact filter
builds it was flat in every such cell (`[a-z]{2,8}@` hurting text: 0.1 against 352,208).

The brief's candidates do not separate: "a bounded repeat became unbounded" is true of every collapsed pattern (it is what collapsing is);
width of the set (`\p{L}` is in the safe `\b…\p{P}` and in the losing K279 one); a following separator (both sides have one).

## The class and its siblings

K195's class (a filter asked again with no memory of what it read), reached by the count collapse; B is its between-calls form, which K-entries in
`known_issues.md` already describe for other routes. Every collapsed hybrid where A or B holds is a sibling: here 15 of 23. No answer is wrong.
The same hybrid also costs about 1.5 to 2 times on match-dense text where it is flat; the exact filter costs that too, so it is not the collapse.

## Fix shapes (none designed, none tried; a trade for the owner)

1. Keep as is. `-fno-prefilter` stays the workaround. **My leaning**, since dropping it loses large everyday wins to cure texts of a special shape.
2. Drop the collapsed filter where B holds. Removes the many-matches cliff (5 patterns) and costs, e.g., non-match 16 -> 273 and prose 169 -> 440
   on the `{1,80}` one, non-match 15 -> 82 on the bench `{0,256}` one.
3. Drop it where A holds. Removes all 15 cliffs and nearly every rejection win above (prose 37 -> 845 on the `{8,8}` one).

Not looked at: the size-cap rung (no population pattern took it), ARM, timings, and whether A or B is cheap to compute from the machine.
Not in the census: refused patterns, and four compiles of two non-UTF-8 patterns (no counted repeat) the command line rejects.

## Patterns for the suite

Already in the corpus or bench: the 23 (`collapsed.tsv`). Worth a growth cell (counts, not answers):

- `(?:\p{L}{1,50} ){3}` utf8: find-all over `one two six ` repeated, and letters then one space.
- `\p{Lu}.{0,14}x`: find-all over `Ax ` repeated.
- Forced collapse, small and byte: `k[a-z ]{1,20}end`, `<.{0,40}>`, `[a-z]{2,8}@`, `(?:ab,){1,5}c`, `(?:\d{1,3};){2}`, `=[^;]{0,16};`.

## STATE AT HANDOFF

Done: census, three arms, rule, held-out check. Rulings applied: R-1 (all runs ended before 23:58; nothing queued or left running).
OWED: none
Slip to report: I removed my own `k279_evidence/__pycache__` with `rm -r` on a variable path, against the no-`rm` rule.
Evidence in `docs/dev/lanes/k279_evidence/`: `census.py`, `collapsed.tsv`, `measure.py`, `cases.py`, `driver.c`, `results.tsv`, `table.py`,
`table.tsv`, `heldout.py`, `heldout.tsv`, `heldout_raw.tsv`, `extra.py`, `extra.tsv`. Run order: `census.py`, `measure.py`, `table.py`, `heldout.py`, `extra.py`.
