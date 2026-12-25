# jumptab: a small DFA as code jumps against tables: the timing

Study, 2026-12-24/25, lane jumptab (analysis: jumprep). No compiler code changed.

## Summary

In plain words: writing a small machine as jumps is usually faster, but not always, and no single compile-time fact says safely when it beats today's code.
Typical time against today: faster on most patterns; word lists (needle or haystack, five names, eight nonsense words) get slower, up to 1.9 times on ordinary prose.
Against the same steps written as a table, one fact does work: how hard the next state is to guess. That is not what a user has today.
Today's other engine (the backtracking one) is mostly not close, so this would be a new form, not a switch between engines.
gcc takes a little longer to build the jump form (typically 1.16 times, worst 3); the program is about the same size.
This agrees with the old 2026-08 measurement that guessability decides, but not that ordinary text is too unguessable for jumps.

34 patterns (`jumptab_evidence/pats.py`), 2 to 65 forward states, byte mode. Forms: `today`; `code` (a label and a `switch` per state); `rows` (the same steps as a table row: ONE thing changes); `flat` (rows, no inner loop); `codenj` (code, no gcc jump tables); `vm` (`--engine=vm`).
Every ratio below is cycles of the first form over the second: under 1 is faster. Raw timing `jumptab_evidence/time.tsv`; `python3 -B ana.py <that dir>` prints every table.

### The frozen rule's verdicts, word for word

```
VERDICT code against today, time: no condition does it
VERDICT code against rows, time: surprise <= 0.7732
VERDICT code against today, here: no condition does it
VERDICT code against rows, here: surprise <= 0.7732
VERDICT vm, time: a new form: the VM is not near
VERDICT vm, here: a new form: the VM is not near
```

`time` is search, `here` is match-here. Counted: search 169 cells, null band 3.2 %; match-here 202 cells, null band 14.7 % (no verdict above 15 %, so it only just has one).
Control `rows`/`today`, median over patterns: 1.059 search, 1.084 match-here (inside 0.90 to 1.10).

| | code faster, decided cells | patterns won / lost | best condition tried | why it passed or failed |
|---|---|---|---|---|
| search, today | 120 of 153 | 28 / 5 | distinct <= 2.766 | judged 70 of 82 (always 67); `kw2` prose 1.92, over the 1.10 limit |
| search, rows | 114 of 149 | 28 / 5 | surprise <= 0.7732 | judged 67 of 75 (always 61); worst natural 0.99 |
| match-here, today | 94 of 126 | 14 / 5 | surprise <= 0.7732 | judged 54 of 57 (always 45); `alt8` prose 1.11, just over |
| match-here, rows | 112 of 141 | 21 / 5 | surprise <= 0.7732 | judged 68 of 71 (always 59); worst natural 1.09 |

### What loses, and where (code against today)

| entry | pattern | pattern median | worst cell | natural texts (prose / log / C) |
|---|---|---|---|---|
| search | `kw8` | 1.32 | rare 3.88 | 1.32 / 1.53 / 1.33 |
| search | `kw5` | 1.37 | rare 3.61 | 1.66 / 1.64 / not counted |
| search | `kw2` | 1.19 | rare 3.22 | 1.92 / 1.19 / 1.25 |
| search | `sleep` | 1.06 | rare 3.11 | 1.16 / 1.06 / 1.08 |
| search | `pairs` | 1.07 | rare 3.53 | 1.12 / 0.99 / 1.07 |
| match-here | `eqline` | 1.64 | prose 1.68 | 1.68 / 1.64 / 1.65 |
| match-here | `kw8` | 1.45 | scrambled 1.77 | 1.37 / 1.48 / 1.43 |
| match-here | `kw2` | 1.36 | log 1.50 | 1.47 / 1.50 / 1.47 |
| match-here | `kw4` | 1.34 | scrambled 1.48 | 1.20 / 1.44 / 1.30 |
| match-here | `pairs` | 1.18 | scrambled 1.74 | 1.10 / 1.04 / 1.53 |

- Winning patterns also have bad cells: search rare `colour` 2.15, `runs5` 2.08, `alt8` 1.98; match-here scrambled `quad` 2.64, `alt8` 2.47, `abatc` 2.16.
- The largest gains are elsewhere: search growth texts 0.17 (on `pairs`, `runs5`, `hexgz`, `kw8` the cycles in `time.tsv` show `rows` gains it too, so it is not the jumps), `dot864` 0.44 overall.

### What separates them (description only; no condition was tried again)

- The search losers are alternations. On `kw2`, `kw5`, `kw8` branch misses per KB rise with `code` (14 to 36, 11 to 50, 24 to 89); on `pairs` less (46 to 57), on `sleep` hardly (21 to 21), so misses do not explain all.
- Against `rows`, the passing line (surprise over 0.7732 bits) leaves out exactly `kw2 kw4 kw5 kw8 pairs`: the five search losers against `rows`. `eqline` (match-here) has low surprise (0.11) and still loses.
- Size does not separate: rank correlation with forward states is +0.01 (`code`/`rows`) and +0.09 (`code`/`today`) on search; distinct next states +0.65 and +0.68, byte classes +0.63 and +0.57.

### The VM

- Near (at most 1.10 of `code`) on 10 of the 28 search winners (`lower hex0x mail5 colour catsat aws runs5 foobar isots alt8`), all 10 also safe; on 1 of the 14 match-here winners (`hex0x`).
- Far on some: search `vm`/`code` `eqline` 31.99, `quad` 14.46, `ipv6` 10.78. Quadratic on the growth text: `sleep` 4.0, `mail` 3.7, `abatc` 3.7; it gives up at 32 KB on `mail` and `abatc`.

### gcc -O2 time and object bytes against today (search and match-here together)

| form | seconds, median (worst) | bytes, median (worst) | files with an indirect jump, of 34 |
|---|---|---|---|
| `code` | 1.16 (3.15) | 0.98 (1.83) | 16 |
| `codenj` | 1.18 (3.53) | 0.91 (1.83) | 0 |
| `rows` | 0.96 (1.17) | 1.00 (1.43) | 0 |
| `flat` | 0.86 (1.05) | 0.82 (1.01) | 0 |
| `vm` | 1.66 (3.08) | 1.00 (2.25) | 9 |

### Against D13 (`docs/dev/decisions.md`)

- AGREES: guessability matters more than state count. D13 found jumps 3.5 times faster on a predictable input and 2.5 times slower on random bytes; tonight the predictable texts favour `code` in search on every pattern (0.28 to 0.87), and the losses sit on rare, scrambled and word-list cells.
- DIFFERS: D13 takes real text to be the unpredictable case, so tables always. On these small machines `code` wins most natural-text patterns. The form differs (a loop per state, not one indirect jump per byte), and nothing here retests D13's large machines, so D13 is not overturned.

### What the rule cannot say

- One box (Zen 4), gcc 15.2 at -O2; byte mode; no assertion or capture; 34 patterns, the judging half 17 of them.
- One fact, one line: two facts together were not tried. The passing fact comes from the kit's byte rates, not from the text being searched.
- `code` against `today` also carries the generator's own differences, and `today` keeps its counted scan edge, which the generated forms deny.

## Decisions

1. The rule is `jumptab_evidence/VERDICT_RULE.md`, committed at d2a7a4203 before the run; `ana.py` carries it out. DISCLOSED: before it was written a smoke run of `lower`, `mail`, `kw5`, `quad` had been read at load 5; they are in the half used to choose. A later one-round dry run was read only for flags, exit codes and length.
2. The generated forms start from `-fno-scan-edge` (today's counted edge hides states in 14 patterns); the generator stops if that moves any stamp of the search, needed bytes or start.
3. A search cell counts only where the machine takes 0.05 steps a byte or more (`answers.tsv`).
4. Growth texts are weak for eleven patterns: `eqword eqline hex0x` have none, `lower nondig dig8` never start a match on it, and on `wdig abcd mail5 quad3 isots` the needed-run check may end the search at once.

## Checks run

| check | result |
|---|---|
| 34 patterns, 400 short subjects each, every start, 8 forms, search and match-here, against today and libpcre2 | 4,272,440 calls, 0 differ |
| whole texts, all matches, every form against libpcre2 | 0 differ; the VM gives up on 2 |
| planted fault (one live step cut): forward walk, backward walk, match-here | red on 34 of 34, 28 of 28, 34 of 34 |
| the analysis on made-up data with a known answer | 6 of 6 as expected |
| the timing run, job `295-jumptab-time` | 204 cells, green; `ana.py` reports no red answers and 3 rounds in every cell |

## State at handoff

- Nothing owed. Rulings applied: R-1, R-2, R-3 and the box crash rule.
- To rebuild from nothing: `build.py texts prog answers plant` (about 3 minutes, one process), then `time.py`.
