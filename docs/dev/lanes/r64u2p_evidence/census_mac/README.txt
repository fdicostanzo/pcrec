Mac census, lane r64u2p, 2026-12-29: tests/memfn/timing/u2p_census.py at 7b3dc0f6b, the pcrec binary built at de44e34dc
(gcc-16, src unchanged since), U2NOW = lane/memfn-r64u2's kit 794c3c778..2ec23723d (memfn/src) applied with --3way to a
1c85db268 export, built with gcc-16.

  python3 -I tests/memfn/timing/u2p_census.py --pcrec <de44e34dc build> --u2-bin <U2NOW build> --out DIR \
      --u2-census <u2time macb census.tsv> --u2-old <u2time macb/o> --u2-new <u2time macb/n> --floor 605 \
      --cc gcc-16 --cc clang --sha de44e34dc --jobs 6

Wall 5 min (M-series, 10 cores). A second run in another directory gave rows.tsv, tokens.tsv and census.tsv byte-identical.
verdict.txt: the verdict. census.tsv.gz: per cell and row. rows.tsv: admission. tokens.tsv: the token proof.
old_texts.sha256: this run's OLD texts. u2_old_texts.sha256: U2's bundle's OLD texts (no line matches: every OLD text
moved since U2's tree, main's capture_spans store rewrite; why INFO-LITERAL is vacuous).
