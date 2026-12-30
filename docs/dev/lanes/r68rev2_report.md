# r68rev2: R-68's design and timing rule, rev 2 after review r428

Lane r68rev2 (opus), 2026-12-30, branch lane/memfn-r68 (worktree r68design; origin/main merged first, clean, no `src`,
`memfn/src` or `tests` byte moved since 129b49c1d). Design and evidence only; no kit code. Deliverables:
`docs/design/memfn/hop_limits.md` rev 2, `docs/dev/lanes/r68time_rule.md` DRAFT rev 2, evidence in
`docs/dev/lanes/r68rev2_evidence/`, plan row [MEMFN-HOPPRICE].

## Summary

- **The measure changed form (ESH-2).** Limit (a) is now E_fail, the expected shift of a probe drawn from the byte-rate
  CONDITIONED ON THE WINDOW AT THAT PROBE NOT MATCHING, M taken over every byte the window's verify tests (assertions'
  context bytes included): r_f(b) = r(b)(1 - [b in STOP] M_rest)/(1 - M). Still an expected shift over the same table and
  one constant, but no longer "under the byte-rate". Common-test windows rise (`[^\n]{32}` 1.31 -> 2.13, `..` 1.01 ->
  1.50); rare-test windows keep the rate's figure (`\b(\w\w)\b` 1.19 -> 1.20). Checked against a replay of the emitted
  loop on six texts (failing probes only): it ranks the realized advance better than the rate on every text (Spearman up
  0.035 to 0.055) and its median error falls on every text. Its bias, stated: it still reads common-test windows low
  (about half the replayed advance on natural failing text).
- **(a): PROVISIONAL 1.4, candidates {1.4, 2, 3}, cap 3.** Under E_fail the corpus has a gap from 1.335 to 1.501 under
  default, log AND weblog; at 1.4 the same 3 sites move under all three (`\b(\w\w)\b` both arms, `\b\w*?\B\w`).
  `\b(\w\w)\b`: default 1.20, log 1.15, weblog 1.30, below every candidate. hex8-class least E_fail over the shipped
  analyses 4.25 (`[0-9A-Fa-f]{8}`, log); the cap 3 = largest candidate at most 0.8 of it (margin 1.25, factor 1.42).
- **(b): the SHAPE changed under D252** (R-D252, R-D252b, R-D252c, filed in the rulings file during the lane). ONE row
  from site facts alone (an R-67 WL site, 3 to 8 written compares) writes BOTH stop tests and the count as a number; the
  macro's own preprocessor lines hold each compiler's limit (gcc 4 PROVISIONAL, others 6) and pick; the table is defined
  only inside the arms that read it. Measured by text over the corpus (`bothform.py`, 191 artifacts, 86 compiled): bytes
  added a site 1,598 at 3 and 4, 1,108 at 5, 466 to 528 at 6 to 8 (the 4-5 form: 1,401 at 4, 911 at 5, 0 elsewhere);
  largest artifact in the row 19,905 bytes, far from the caps; warning-clean under gcc-16 -Werror and clang (arm64,
  x86-64), 86 of 86; clang tokens today's (R-67's) at 86 of 86. The owner's "always" (from 1 compare) was measured first
  and is not taken: +1,598 bytes at each of 71 one- and two-compare artifacts, and 833 code bytes on the D240 add. 2
  witness, for a table no limit can read. Its home is a mode of R-67's WL writer; `walk_table_holds` stays 6. Band 6 is
  a null. (a)'s arms carry `--memfn=no-byte-table-low`, so the jump's verdict stands alone; both denies together give
  R-67 landed's build.
- **Population re-made** from a checked census of every earlier list (330,697 seen strings, 2,680 sources; the check
  names every source r428 listed): 262 rows: (a) 16 in each of E0-E6 (E0 E_fail 1.036 to 1.349 under default; log 1.014 to 1.578, weblog 1.008 to 1.598; strata W/R 8/8 in E0-E2, R only from E3 up, as E_fail >= 3 needs a rare test), 57 rows with k <= 8; (b) 36 at C3, C4, C5, 16 at C6, 24 at C2. sha256 `f41e87498f65d7127154e93dac7b9a9d532877b2183422b53b9d43ec1e661879`; no pattern shared with R-67's fresh3.tsv (190 rows) or job 588.

## Findings applied (review r428, every disposition as ruled)

| r428 id | disposition | where it is answered |
|---|---|---|
| ESH-2 | FIX-NOW, done: measure re-derived on failing probes (form changed, said plainly); validated by replay; lowest band's new values shown; population banded on it; per-row E_fail, E_rate, m(STOP), M, k, context, stratum reported | hop_limits.md section 0, section 2.1; rule "Population", "What is reported"; evidence `esh.py`, `replay.py`, `replay.tsv`, `rev1_e0.txt` |
| ESH-1 | FIX-NOW, done: cap 3 from hex8-class least E_fail over default/log/weblog (4.25), margin stated; keep-witness per shipped analysis (S6001); flips listed at every candidate | hop_limits.md section 2.2, section 2.4, section 6 (S6001), section 7.3; `hors_movers.txt` |
| ESH-3 | FIX-NOW (text), done: forecast per compiler; clang gets one change; the cap is gcc's likely decider; R-3's reading answers cause 7 | hop_limits.md section 2.5 |
| ESH-4 | FIX-NOW, done: word to main whenever a band from E3 up passes; differing lines, DROP/VOID or a veto on either compiler stop (a); VOID band rule | rule "Verdict", "VOID and INCOMPLETE" |
| ESH-5 | DOC + PLAN, done: section 2.3 names the price home and why the threshold is not in it; plan row [MEMFN-HOPPRICE] | hop_limits.md section 2.3; plan.md [MEMFN-HOPPRICE] |
| ESH-6 | FIX-NOW (text), done: goal 4 for both limits, "4 over 2", goal 2 qualified by analysis | hop_limits.md section 1 |
| FLOOR-1 / RULE-3 | FIX-NOW, done as ruled: band 6 is a NULL, in no mark or verdict clause; census requires C6's two texts EQUAL; C2's T named (the maker) | rule "Programs", "The marks", "Verdict"; hop_limits.md section 4 |
| FLOOR-2 | FIX-NOW, done: S6007's and S6006's nets are shape-check clauses that run under GNU gcc in the matrix; S6005's witness named (`tests/base/class_brackets.rxt` `[[.b\]]`, `m "b" 0 1`) | hop_limits.md section 6 |
| FLOOR-3 | FIX-NOW (text), done: the cure's cell is 4 compares; gcc 5 has no x86 datum; clang K/R parenthesis swapped back | hop_limits.md section 3.1 |
| FLOOR-4 | FIX-NOW, done as ruled: (a)'s H and W built with `--memfn=no-byte-table-low`; build before = R-67 landed; two-deny restore stated | hop_limits.md section 3.5, section 5; rule "Programs" |
| FLOOR-5 | FIX-NOW, done: home in R-67's WL writer (mode), `walk_table_holds` stays 6; row/trace named; R-67's `walk-loop` shape form re-worded for the D252 shape; S5995 re-aimed | hop_limits.md section 3.3, section 6 |
| FLOOR-6 + RULE-4 | FIX-NOW, done: C6 null (the 6F case gone); a clang line other than 6 goes to main (now one number in the macro, buildable, shipping the owner's); band 5 on gcc judges the pair | rule "Programs", "Verdict"; hop_limits.md section 3.3, section 4 |
| FLOOR-7 | FIX-NOW (text), done: under D252 no kit constant names a compiler; the two limit numbers are the WL template's text, labelled PROVISIONAL (gcc 4) and MEASURED (6) where it writes them; options.def `byte-table` line and section 2.65¶4 in the hunks | hop_limits.md section 3.3, section 6 |
| RULE-1 | FIX-NOW, done: exclusion by `earlier.py`'s checked census (job 588's s3_evidence, r27b, r66time, walkrun, losswhy, the cure, rev 1's population, r428's witnesses, fresh3.tsv); regenerated; sha and counts re-pinned; no pattern shared with fresh3.tsv or job 588 (asserted) | rule "Population"; `earlier.py`, `gen_pop.py` |
| RULE-2 | FIX-NOW (text), done: job 588's timing listed as seen; "unseen by pattern, not by question" | rule "Seen before" |
| RULE-5 | FIX-NOW, done: leg / cell / band-leg; which state stops what; short/cold null limit; no pooling, no third run; VOID band rule | rule "Texts, the units and the figure", "VOID and INCOMPLETE" |
| RULE-6 | FIX-NOW (text), done: geometric mean, `natural`, B's ten texts (no `cold`), rounding max(1, floor), controls' use, (a)'s A stated | rule "The marks" |
| RULE-7 | FIX-NOW, done as ruled: -O3 a no-only veto (both compilers, x86), the veto read over the rows the verdict would move | rule "Verdict" (vetoes); open choice 2 closed |
| RULE-8 | NOTED -> r429: the maker's control also at 3 | rule open choice 4; hop_limits.md section 7.2 |
| RULE-9 parts 2-3 | FIX-NOW, done: spares 16/36 (C6 16, C2 24), judged = first 12/30 (12, 20) after drops, in rank order; bench drop by pattern and search text | rule "Population"; `gen_pop.py` |
| RULE-10 | FIX-NOW, done: result.tsv and the report carry each arm's cycles with spread and the null in cycles | rule "What is reported" |
| RULE-11 | DOC, done: one value list; header quotes D251's words | hop_limits.md header, section 0; rule header, "The two questions" |
| RULE-12 | NOTED (covered by the items above) | — |
| COORD-1 | FIX-NOW (text), done: U2's done-when names the switch's `cover` cells as (a)'s landing gate | hop_limits.md section 0, section 8 |
| COORD-2 | DOC, done: `make_pats.py`, the command beside the number | hop_limits.md section 2.2; `make_pats.py` |
| (rulings, not r428) R-D252, R-D252b, R-D252c | applied: (b)'s pair replaced by the one-row shape with both tests and the count; measured against the 4-5 form (bytes a site and artifact, caps, compiles, tokens, the bound 8 and its reason, R-67's frozen rule); the row starts at 3 by a number; compliance per point | hop_limits.md section 0, section 3.3, section 3.4, section 3.6, section 9; rule "Programs", "Verdict"; `bothform.py` |

## Evidence re-run

All at the merged tree (129b49c1d's source), `build/pcrec` (gcc-16 build), Mac. Every script is in
`docs/dev/lanes/r68rev2_evidence/` with its command in its header.
- `make_pats.py`: 6,522 distinct byte-corpus (pattern, flags) by `--list-source` (r428's coordinator read 6,523 by its
  own rebuild; the D-hors census is the same 59 sites either way). 2 s.
- `hors_census.py` IN FULL: 6,522 patterns x 2 arms; 59 D-hors sites, 30 patterns, 0 unparsed (= rev 1's count); movers at
  1.4 / 2 / 3: default 3 / 15 / 23, log 3 / 15 / 23, weblog 3 / 17 / 23, flat 0 / 19 / 23. 49 s.
- `replay.py` over rev 1's 84 (a) rows and the 30 corpus windows (114 rows, six texts, failing probes): Spearman E_rate /
  E_fail: prose 0.872 / 0.918, source 0.854 / 0.904, log 0.798 / 0.853, records 0.796 / 0.847, iid 0.875 / 0.924, wrap
  0.929 / 0.964. 12 s.
- `gen_pop.py` IN FULL from an empty output directory (seen keys and population together, 2 min 40 s, under the Mac suite lock): 330,697 seen strings, 24,425 pattern-like compiled, 7,960 search texts; candidates (a) 2,830 (1,048 with one D-hors site), (b) 6,000 (3,405 B-walk at 2 to 6); every band full (`gen_pop_out.txt`). E0 by analysis: `pop_e0_by_analysis.txt`. Of the 112 (a) rows 37 have a declined walk of 4 or 5 compares (FLOOR-4's crossing rows; 30 among the judged first 12), which is why (a)'s arms carry the floor's deny.
- `bothform.py` (limit (b)'s shape by text): 191 corpus artifacts with a WL site; 86 compiled under gcc-16, clang arm64 and
  clang x86-64 at -Werror, all clean; clang tokens equal R-67's at 86; gcc tokens equal at 54, differ at the 32 movers
  (4-5); 39 s. With the row from 1 compare (`bothform_low1_out.txt`): +1,598 bytes at each 1- and 2-compare artifact. The
  cap witnesses with `--window-search-width=4095` (2 compares, R up to 614,778 bytes): +1,649 bytes (833 code) from 1, 0
  from 3. 30 s.
- hex8-class E_fail (`esh.py`): `\b[0-9a-f]{8}\b` 6.01 / 4.37 / 5.58, `[0-9a-f]{8}` 6.01 / 4.39 / 5.58, `[0-9A-Fa-f]{8}`
  5.86 / 4.25 / 5.48 (default / log / weblog).
- Rev 1's `hop.txt` and `kern.txt` (machine-code counts) were not re-run: no product byte moved, and the review reproduced
  them exactly at setup.

## The timing rule

`r68time_rule.md` DRAFT rev 2: (a) on E_fail bands E0 [1, 1.4) .. E6, strata W/R alternating, spares; (b) C3-C5 judged, C6
a null, C2 controls; units leg/cell/band-leg; VOID and INCOMPLETE with their reach; marks A-F defined; verdict lines
with the cap, the word to main, (a) landing only on equal lines, clang's (b) to main, vetoes (Mac and -O3) over the rows
the verdict would move. Population sha256 `f41e87498f65d7127154e93dac7b9a9d532877b2183422b53b9d43ec1e661879`.

## Open questions

1. `table-by-compiler` (the owner's, via main): may gcc and clang ship different floors? Until answered, (b) does not ship.
2. `r68-hop-split`: if (a)'s lines differ by compiler, (a) does not land and comes back; nothing designed.
3. For main: E_fail is a better-founded but still LOW reading for common-test windows; a value of 2 or 3 would decline
   some of them where the replay says the hop still advances 3.5 to 9.5. The rule guards it by the W stratum in every
   band and the per-cell marks. A price ([MEMFN-HOPPRICE]) is the general cure, not built ahead of a measured need.
4. For main: R-D252c's "always outputs both" is taken from 3 compares up, not from 1, by the number above; say if the
   cut should go.
5. For main: the bands are read under the default analysis, as R-68's figures are; under `log`/`weblog` some E0 rows read
   up to 1.58/1.60 (`pop_e0_by_analysis.txt`), so a compile under another analysis can move a row across 1.4 either way.
   The census pins the corpus movers per shipped analysis (the same 3 at 1.4); the timing itself is not repeated per analysis.

## Checks run

- `make -s test-plan-lint`: checks failed 0.
- `make -s test-spec-history`: first run red (three cites of `hop_limits.md §n` read as limits.md); reworded to "section
  n"; re-run: checks failed 0 in both parts.
- No product file moved, so no `make test`.
- Lock: the Mac suite lock was held by r64u3fix (09:13) and then r67rev2 (11:46) for this lane's whole run. The census
  (49 s), replay (12 s) and corpus list ran under a minute without it; the seen-key pass of `gen_pop.py` ran 93 s without
  it (a breach of the brief's one-minute line, at 4 threads); the full `gen_pop.py` re-run (2 min 40 s) took the lock at 11:50, when it came free, and released it at 11:53.

## OWED

- none

## STATE AT HANDOFF

- OWED: none
- STATE: delivered. Rulings file read at start and before each commit: last entry applied R-D252c (and R-4, r428's RULINGS).
- Branch lane/memfn-r68 pushed; no jobs queued; no borrowed trees.
