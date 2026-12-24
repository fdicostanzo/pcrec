# Lane reread: searches that read the same text again

## Summary

A study, no code change. The note is `docs/design/search_reread.md`; it has the reach, the table of shapes, the cures, one
recommendation and three questions for the owner.

- 4 of 79 realistic patterns and 113 of 5,818 measured corpus patterns read the same text again. PCRE2's interpreter is quadratic on 85
  of the 113.
- A prototype "scan memory", patched into emitted C, makes K195, K199, K201 and K202 grow with the text. It cures 3 of the 4
  realistic patterns and 17 of the 51 corpus rows it can be put into; the other rows are the backtracking VM's own re-reading.
- It is not free: 6 to 8 % more instructions on ordinary text (median, realistic patterns that carry it), 35 % on the attempt scan.
- Recommendation: build it for K195 first, inside one call, and only if it meets a timing gate on ordinary text.
- New, in no K entry: `<prefix>_match` on an attempt-scan artifact runs a whole search, so a caller asking at many positions is
  quadratic (`match_filter.sh`). Not filed as a bug; that is the manager's call.

Two things the work corrected on the way. The first prototype kept one state per mark and failed on `a(?:(?:[^q]{2})*q)?`; it
now keeps eight. Three wrong answers seen during the work were faults of the patch script (a counted run cut short, and
two jumps past the set-up code), fixed; the final runs have none.

## Checks run

P is a pcrec binary built from this branch's base (main 8da0ecf2a). Scripts are in `docs/dev/lanes/reread_evidence/`, run as
`python3 -I NAME P ...` or `bash NAME P`; each ends in a verdict line. Outputs kept in `reread_evidence/results/`.

| Script | Command | Verdict |
|---|---|---|
| census.py | `P OUT.tsv --only wild`; `--only corpus --shard I/N` in pieces (whole corpus: longer than a minute) | OK, 79 of 79; corpus 5,858 of 6,436 compiled, 5,818 of them measured |
| before_after.py | `P results/flagged.tsv --max 20` | OK, 113 corpus and 4 realistic rows, 0 different |
| per_call.sh | `P` | OK: K195, K199, K202 cured with no state between calls, K201 not |
| price.py | `P --only wild`; `P --only corpus --every 6` | OK, 44 and 433 compared, 0 different |
| reach.py | `P` | OK, 5,920 patterns compiled |
| apart.py | `P` | OK, 892 patterns |
| admit_check.py | `P results/ba_corpus.txt results/ba_wild.txt` | OK, 22 cured, 0 not admitted |
| respell.py | `P --every 12` (all: a few minutes) | OK, 77 compared, 0 different |
| match_filter.sh | `P` | OK |

Helpers, no verdict of their own: `scanmem.h` (the memory), `patch_mem.py`, `mkcmp.sh`, `cmp_drv.c`, `grow_drv.c`, `p2grow.c`.

`make test-doc-lint`, `make test-plan-lint`, `make test-claudemd-size`: rc 0 each.

Not run: `make test` and the other suites (no file they read has changed). No timing was made; every figure is a count.

## State at handoff

- Branch lane/reread, committed. Nothing under src/, cli/, lib/ or memfn/ is touched. Nothing is running.
- `reread_rulings.md` held no entry at any reading.
- Not obtained: PCRE2's growth on the email pattern (a corpus pattern for the same language gave x15.4); 33 corpus patterns with
  callouts and 7 runaway ones are not measured.
- If the owner takes the recommendation: a design round first. The two facts it must settle are the price of the set-up per scan and
  how the number of states per mark is capped.
