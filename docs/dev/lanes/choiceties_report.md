# choiceties: which choices of a search depend on another choice (2026-12-25, opus, reading only)

Base: f74e0e364. Full table: `choiceties_evidence/ties.tsv`. Owner's page: `choiceties_owner.md`. No `src/` change, no design.

## Summary
88 ties: 51 judged one by one and 37 `.routes` masks (of the 57 rows of `cand_rows[]`, 20 serve every route).

| verdict | conditions | masks | all |
|---|---:|---:|---:|
| needed (right answers, a contract on giving up, or nothing to call) | 26 | 21 | 47 |
| a speed reason | 8 | 1 | 9 |
| neither, or not known | 17 | 15 | 32 |

"Needed" is wider than "a wrong answer": it includes "the thing it uses would not exist". `ties.tsv` gives the reason of each.

**Readers of another choice in `src/`** (code lines, comments left out): who finishes 39, plus 4 through `pcrec_cand_finisher_dfa`;
route 42; "has a DFA scan" 31; `fit.chosen` 39; `fit.prefilter` 35 and `prefilter_collapsed` 11; which LOCATE row 17;
BOUND's row 7; "is the match-here machine built" 18; the engine option 13. Each counts its definition; many lines share one tie.

**Ranking of the "neither" ties.** Population: 6,760 patterns, 6,232 compile (5,973 corpus, 259 bench). Corpus + bench:

| # | tie | patterns | example: today -> without the tie |
|---|---|---|---|
| 1 | `cover` and `landmark-walk` need the DFA to finish, so a reported group loses them | 178+7 and 35+1 | `(cat)`: run-pinned scan, then VM -> window search, then VM |
| 2 | a VM with no scan in front has the start table and no other seek (the masks of NEXT) | 449+19; 323+17 have no jump to a needed word; 113+5 of these start with one known byte | `(?<p>\((?:[^()]\|(?&p))*\))`: table -> a one-byte search |
| 3 | no scan in front where the pattern can match empty | 132+0, the stated reason false for 34 | `(a{0,4})$`: VM at every position -> `rev-end` |
| 4 | the walk is refused where NEXT already jumps to a word, by row name, ahead of its own price | 110+18 | `colou?r`: offset-set -> landmark walk |
| 5 | `cover` and `rev-end` stand for the needed-byte test (K249) | 888+63 | `(?:cat\|bat)(?<=[cb]at\|a{1,3}t)s` -> the test first, which costs dense matches up to x2.4 |
| 6 | no scan in front of a callout ("stage 1b") | 33+1 | `(a+)(?C"pass")ab`: table -> offset-set |
| 7 | the attempt loop seeks one byte only | 39+1 | `(?m)^ERROR`: newline; the word is sought at the entry only |
| 8 | the word searches ride the first-byte verdict | 0 moved when lifted | `(?s).a[bc]+d` keeps no seek either way |

The other "neither" rows have no count, or one that says nothing of a loss.
The order is a judgment of likely cost, not of count: 4 already jumps to a word today, 3 tries every position.
Whether 4 or 1 is a gain is not known: `cover` against the DFA walk is lane findwhy's, timed tonight.

**Rows that win by eligibility alone** (another row could serve; corpus + bench):
the DFA over the VM 3,681+202; `cover` 1,024+65 (denied, all go to `unanchored`: 209+5 by byte-class, 180+6 by memchr, the rest by a word, pair or bounded form);
`rev-end` 304+6 (denied, 10+1 go to `cover`); the first jump to a needed word 820+34 (its re-jump asks a price, the first does not);
the narrowed start set on the DFA 34+14 (marked UNMEASURED, no margin); the VM's start table 449+19 (marked UNMEASURED);
`one-attempt` 279+14. The three short ways to the start (1,688+55) win by eligibility too, but do strictly less than the reverse pass.
Priced: `landmark-walk` (its 10 bytes a hit are UNMEASURED), the re-jump, `adaptive-dense`, the kit's window choice and presence links.

**Speed reasons that may no longer hold.** `clamped` retry: Apple M1, 2026-09-30, mixed (x1.3 to x2.2 on 3 shapes, x0.46 on one).
The empty-match decline: x1.2 to x9.9, but measured on a widened repeat, not on this shape. memchr on a VM: x0.6 at 80 % density, nothing for rare bytes.

## Decisions
None taken; three for main to weigh.
- Cut 1 waits for findwhy: untying `cover` before a price exists would spread a search that wins by eligibility.
- Captures step 4 cures cut 1 only for groups at a fixed place, by moving them to the DFA; the tie stays for `(\d+)-(\d+)`.
- Cut 3 is the smallest: one admission row whose reason should ask what the scan would be, not whether the pattern can match empty.
- `dominated` cannot be cut alone: two internal checks refuse the artifact (lifted, 1,567 compiles stopped).

## Checks run
- Census: every pattern compiled with and without groups (`census.py`), and under 7 one-condition lifts and 2 denies in a borrowed copy (`lifts.diff`, `lifts.txt`).
- Answers, lifted against unlifted, every start position of 121 texts a pattern, all groups (`answers.py`): empty-match 132 of 132 equal;
  landmark by name 128 of 128 equal (46 matched on no text); jump under a widened scan 11 of 11 equal (10 matched on no text).
  This compares pcrec with itself, on short random texts; libpcre2 was not asked. The empty-match lift also needs its find-all checked: only `_search` was called.
- **By reading only:** every verdict whose `basis` in `ties.tsv` is `read` or `count`, the masks included. That holds for cuts 1 and 2: neither was lifted, because each needs code that does not exist.
  The callout lift was built, its answers NOT run (they need the caller's functions).
- Nothing was timed. No `make test` section was run; the change is documents and lane scripts only.

## State at handoff
Complete as briefed. The borrowed copy is returned. No queued jobs. Nothing owed.
