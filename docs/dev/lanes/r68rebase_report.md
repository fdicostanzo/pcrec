# r68rebase: rev 3's evidence re-run at R-67's final timed code (fefe435e8), R-8

Lane r68rebase (sonnet), 2026-12-30, branch lane/memfn-r68 (worktree r68design). Evidence and baseline text only; no
design change, no kit code. Evidence: `docs/dev/lanes/r68rebase_evidence/` (`diffs.txt`, `commands.txt`, the logs, the
re-derived population).

## Summary

**Nothing moved.** Every count, every file the evidence scripts write, and the population's 96 rows are byte-identical
to rev 3's, although fefe435e8 changed `memfn/src/window_find.c` and `window_ren.c` (the R-9 bit-test candidacy and more)
after the WIP 7bc3ad695. The one difference is the population file's first (comment) line, which records the census
size and the baseline name: so the whole-file sha256 of a fresh run is not rev 3's, the rows' sha256 is. **The pinned
population stays `r68rev3_evidence/r68a_pop.tsv`, sha256 `a4c30fca19c9be406ead27bdff659b9b62d57f7319825d0b007d3d6b82c33cb2`**
(unchanged; its header still says 7bc3ad695, a record of where it was first generated). The rows alone, header
excluded, hash to `7b4178bb69accbc48e09ffd7aba5780e4734bdfd5787b1b7b054f4dddc7e6738` in both runs; the rule now states
both. The rule's and the design's baseline commit are now fefe435e8.

## Re-run at fefe435e8

`git worktree add --detach` of fefe435e8 under the lane scratch (borrowtree refuses on the Mac), `make -j8 CC=gcc-16
build/pcrec`, then the four rev 3 scripts unchanged with that build and this worktree as TREE (`commands.txt`), under the
Mac suite lock (14:51 to 14:59): `make_pats.py` 6,522 patterns; `census3.py` 59 D-hors sites over 30 patterns, 0
unparsed, 13 movers (7 patterns); `replay3.py`; `gen_pop3.py` rc 0 (96 rows, M 64 in four strata of 16, N 32 in two).
The lock file named r68rev3 at 14:50 when this lane started (its detached build of fefe435e8 in
`scratch/r68rev3/base2` had been killed, nothing running); this lane took the lock over by writing its own owner line.
That scratch worktree is r68rev3's and was left alone.

## Diffs

| item | rev 3 (7bc3ad695) | fefe435e8 | |
|---|---|---|---|
| D-hors sites / patterns / k <= 2 movers | 59 / 30 / 13 (7 patterns) | 59 / 30 / 13 (7) | same |
| sites by k | 2:13 3:4 8:2 16:2 17:12 25:12 32:14 | same | same |
| E_fail below 1.4 / 2 / 3 at k >= 3 | 0 / 4 / 10 | 0 / 4 / 10 | same |
| hop not ruled out by count: gcc-16, clang arm64, clang x86-64 | 10, 8, 2 of 13 | 10, 8, 2 of 13 | same |
| `census/census.txt`, `moved.tsv`, `sites.tsv` (machine-code counts on the three compilers, bytes removed per artifact, advance) | | | byte-identical (`diff` empty) |
| `replay3.tsv`, `replay3_out.txt`, `PATS.tsv` | | | byte-identical |
| population rows (96) | sha256 of rows `7b4178bb...e6738` | same | byte-identical |
| population whole file | `a4c30fca19c9be406ead27bdff659b9b62d57f7319825d0b007d3d6b82c33cb2` | `c31ba2f1ddfb74d1111089a4ebbac5172a74acf2480782738363ae88b1101056` | header line only |

Cause of the one difference: the generator writes the census size (1,723,415 strings and 77,573 search texts in rev 3;
1,723,432 and 77,575 here) and its baseline name into line 1; the census reads every text file of docs/ and memfn/docs/,
so the 17 added strings are rev 3's own report and rule text now in the tree. No row's candidacy changed (6,865 live
candidates, 245 dropped as seen, 23 by search text, 6 as a substring: identical `gen_pop3_out.txt` apart from those two
counts). The `moved.tsv` identity is the direct reading that R-9's candidacy and the other fefe435e8 hunks do not touch
what a D-hors site's window and the row below it emit; `WF_WALK_LOOP_CMPS` is still 4 and `WF_WALK_TABLE_CMPS` 6, so
(b)'s band 3 to 5 is unchanged.

Text moved: the baseline commit in `docs/design/memfn/hop_limits.md` (header, evidence list), `r68time_rule.md`
(Population) and `r68floor_rule.md` (header) is fefe435e8 (the WIP named as where it was first measured); the rule gains
the rows' sha256. STATUS stays DRAFT, FROZEN-READY. The rule's text, E_fail numbers and counts did not change.

## R-9 added to the rule (after the re-run)

`r68time_rule.md` gains **mark E**: each of the four strata (W/tab, R/tab, W/cmp, R/cmp) is judged by itself, mean
`natural` at most 1.03 on each deciding compiler; a stratum over it is `DROP E[stratum]`, and a DROP by a stratum brings
a NEW rule on NEW rows, not a second reading (R-9). A stratum with under 8 judged rows is INCOMPLETE. The 13 corpus
sites' cycles (hop and decline, beside the verdict) are a printed report, in no mark. Settled item 6 records why 1.03 is
kept: 12 rows a stratum is 48 natural cells, a cell's 5 % null shrinks to about 0.7 % in the mean, one row at 1.15 on all
four texts moves the mean 1.2 %. **I propose no other number.** The population is unchanged: the new rule text needs no
new rows, so **the population sha256 is still `a4c30fca19c9be406ead27bdff659b9b62d57f7319825d0b007d3d6b82c33cb2`** (rows
only `7b4178bb...e6738`); the rule's STATUS stays DRAFT, FROZEN-READY.

## Checks run

`make -s test-plan-lint`: checks failed 0. `make -s test-spec-history`: checks failed 0.


## OWED

none.

## STATE AT HANDOFF

OWED: none. Branch lane/memfn-r68 pushed; rulings file read through R-8 (last applied R-8). (a)'s rule is FROZEN-READY
at baseline fefe435e8 with the population pin unchanged; the kit manager freezes it. The scratch worktree at
`$PCREC_TMPDIR/scratch/r68rebase/base` (detached fefe435e8, a registered git worktree) is left for `scripts/scratchprune`;
lock released 14:59.
