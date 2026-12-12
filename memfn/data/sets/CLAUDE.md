# memfn/data/sets/ — the kit's measurement-set files before [MEASURE-SET]

Every `.tsv` here is WRITTEN by `generate.py`; never edit a set by hand.

Editing here: read NOTES.md first (the digest, loader and check rules, and what a regeneration moves).

- `NOTES.md` — the rules and detail moved out of this guide.
- `generate.py` — the one writer of every set (`--check` compares byte for byte).
- `kit-interim-grid1.tsv` — the labelled kit-private INTERIM set: grid1's values, a TEST INPUT (Q-REVAL-10).
- `synthetic-all-walk.tsv` — extreme synthetic set (every saving 0).
- `synthetic-all-v1.tsv` — extreme synthetic set (every saving 0.5).
- `synthetic-all-wide.tsv` — extreme synthetic set (every saving 0.5 with W64 open).
- `synthetic-every-key.tsv` — every key a finder row or its pay rule could read.
