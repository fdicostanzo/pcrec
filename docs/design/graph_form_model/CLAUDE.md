# docs/design/graph_form_model/ — literal model of graph_form.md Part 3 (evidence, not built code)

The rules of `../graph_form.md` Part 3 (the checker product, the obligation tables, priming, the reverse
pass) executed literally in Python and compared against libpcre2 10.46. Written by r126's SIMULATE critic;
extended by lane graphdesign2 for rev 1 (see `gfmodel.py`'s header). Never built or run by `make`.

## Files

- `gfmodel.py` — the model (parser, Thompson NFA, minimized checker DFAs, forward pruning machine,
  prune-off reverse machine, `model_search`). Readings are `Opts` parameters.
- `run.py` — exhaustive pool driver: `BORACLE=<path> python3 -I run.py POOL MAXLEN k=v ...`.
- `one.py` — one case: `python3 -I one.py PAT SUBJ FROM k=v ...`.
- `cnt1.py` — forward state counts under the literal, rev 1 and no-subsumption rules.
- `boracle.c` — the batch libpcre2 oracle; build it into your scratch dir
  (`gcc -O1 -o $PCREC_TMPDIR/scratch/<lane>/boracle boracle.c -lpcre2-8`), never here.
- `*.txt` — the pattern pools (r126's: all1 named+constructed, wide, all2 the 97-pattern pool, rand1
  gen.py seed 7, unb unbounded bodies).
- `out/` — the runs graph_form.md rev 1 cites (option sets in each file's TOTAL line).

## Rules

- Keep the critic's rules as written; add readings as new `Opts` members, never change a default.
- Outputs are evidence for one revision; a later revision re-runs and writes new files.
