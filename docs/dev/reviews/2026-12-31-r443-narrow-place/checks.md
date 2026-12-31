# Critic checks: narrow-place

## Read

## Findings

CHECKS-1 CONFIRMED, maintenance, small. tests/captures/split_cases.tsv, row `kept-scan - --window-search-width=2 ([abc])[cde][efg]` asserts nothing about the new row: `cover` declines it at `width-limit` before C16, so split and twin are `unanchored` with or without `narrow-place` (observed: facts why=width-limit; it is absent from S6020's failing cases). Likewise `narrow-place (\p{Lowercase}+)\p{Uppercase}` (declined at `end-at-k`): libpcre2 is never asked, despite the arm's comment "the text check asks which side"; it bites only on a row-order fault. Fix: drop or relabel the width row; say the Lowercase row holds the walk, not a side of the edge.

CHECKS-2 CONFIRMED, maintenance (false red on a correct compiler), small. tests/captures/place_model.py:`places`: the letters tried are ASCII, the pattern's literal non-ASCII characters and 2-byte characters. Observed: `u (\x{4e00})`, `u ([\x{800}-\x{fff}])x`, `u ([\x{10000}-\x{10fff}])x` -> model None, while the twin's DFA_SCAN is "cover" (pcrec's sets fine). Such a pattern in the corpus gives "place_model.py finds no match of it". Same by construction for a context that needs a non-ASCII byte the pattern does not spell. No such pattern today (clean run green). Fix: add the code points of `\x{..}` escapes (and neighbours) to `own`, or chars(3) as a last resort. On every other family probed the counts equalled pcrec's cover sets.

CHECKS-3 by reading (not run), maintenance, trivial. split_check.py:text_of: if the SCAN_ALONE twin is refused (a string), `form_of` turns it into twin=None and check_split silently skips every scan stamp comparison, while b.kept is still counted. res is otherwise recomputed from the same d, b, so no other error is lost. Fix: append an error when that compile is not an Art.

CHECKS-4 by reading (not run), answer-none/speed coverage, small. Without libpcre2, run_split.sh sets ONLY=text, t.places=False and `kept = b.DFA_SCAN != "cover"`: pcrec's own stamp picks which twin it is held to, so an edge at 3 or at 1 (S6022, S6023) passes (both sides agree by construction); only S6020 (floor) reddens. The SKIP line says "only the text is asked", not that the edge is unchecked. Fix: say so in the SKIP line / header.

CHECKS-5 minor. S6024's SAB_REACH probes a pattern WITH groups; the removed line's effect is on a groupless one. The row is red (2 FAILs: kept 0 < 17, and 5 "another scan than twin"), but every split_cases row passes under it: the floor and the inside count are its only detectors. Fix: add `[abc][cde]` -> "cover" to SAB_REACH.

CHECKS-6 SUSPECTED, speed, coordinator please run: R/checks/first3.patch (cc_narrow reads only the first 3 places; a/ b/ paths, applies). Every narrow-place row in split_cases.tsv has its narrow place at index 0 or 1, so only a corpus pattern whose first narrow place is at index >= 3 could catch it (run run_split.sh, text part). Confirmed if 0 FAILs; fix: a row such as `([abc][cde][efg]x)` -> cover.

## PROBED-AND-HELD

- place_model.py vs pcrec's cover sets: 19 split_cases rows + 32 family patterns (utf8, caseless, UCP, \n, contexts, lookarounds): every `cover`/`narrow-place` record agreed on the side of the edge.
- Plants as logged: CLEAN 0 FAIL; S6020 17, S6021 4, S6022 7, S6023 8, S6024 2, X1 9, X2 7: all red. X3 not finished when I ended.
- By reading: C16 moved after C14 is caught by the `--memfn=no-window-search` row; C16 before C10 by the Lowercase row; dropping the split test from pcrec_wide_groups is an equivalent mutant; over-declining lc_narrow is bounded by the denied-scan condition of `inside`.
- Zero-width group patterns ( `()`, `(\b)` ) are VM, not split: not in the population.
- Clean run has 18 kept against floor 17 (one of margin); cases 64 rows against floor 58.

## End
CRITIC COMPLETE
(progress) read COMMON, D257, place_model.py, split_check.py, diff, sabotage rows. Probing next.
(progress) model agrees with pcrec's cover sets on all split_cases.tsv kept/narrow rows; S6020 red as claimed (17 fail).
