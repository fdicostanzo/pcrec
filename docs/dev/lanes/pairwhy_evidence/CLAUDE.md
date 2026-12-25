# pairwhy_evidence/ — evidence of lane pairwhy (why two PAIR cells got slower)

Frozen: nothing builds or runs these. Report: `../pairwhy_report.md`. Each script writes only under its scratch and prints what the `.txt` beside it holds; `PW_CORE` names the pinned core (7).

- `common.py` — the timed cells, rebuilt from the timing run's own compiler (it must lie at the scratch as `pcrec`).
- `ctr.py`, `ctr_first.txt` — the counter reader (pinned, interleaved, medians, A/A null) and the first reading of the three cells.
- `place.py`, `place.txt`, `place_b2.txt` — layout: 12 placements of the search function an arm; B read a second time.
- `subj.py`, `subj.txt` — layout: ten addresses of the text.
- `handoff.py`, `control_a.py` and their `.txt` — cell A: where each arm hands the text to the automaton, and that place forced both ways.
- `hits.py`, `variant.py` and their `.txt` — cell B: what the two tests after a hit say, and their order swapped in each arm.
- `size.py`, `size.txt` — cells B and D by text size; the three cells read once by a fresh process.
- `pop.py`, `pop.tsv` — counters, hits and hand-over of all 270 cells (the languages' cells by number only).
- `klass.py`, `klass.txt` — which cells share a cause.
- `price.py`, `price.txt` — the cost formula, fitted, and scored on the recorded ratios.
