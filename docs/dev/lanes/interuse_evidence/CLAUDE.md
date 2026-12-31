# interuse_evidence: the scripts and counts behind docs/dev/devmethods/intersection_in_tests.md

Set `PCREC` to the compiler that answers (default `build/pcrec`). Study code: no make target runs it.

- `ask.py`: does a pattern with `&` match any text; `-w` a shortest one.
- `sweep.py`: every stated fact of every corpus pattern as a question; `PCREC_FACTS` names another compiler whose facts are judged.
- `total.sh`: the counts of one sweep.
- `confirm.py`: a text for each claim a sweep found WRONG, judged by python `re`.
- `pairs.py`: equal spellings (definitions, counts written out) and the one-end question over the corpus.
- `agree.py`: python alone on the answers of `pairs.py`.
- `mix.py`, `mix.tsv`: the 23 patterns of the paper's section 6, compiled, run and compared with libpcre2.
- `results.txt`: the counts the paper quotes.
