Mac census re-check with the r415-fixed tool (F10, F11, F12, F19), lane r64u2pfix, 2026-12-29: u2p_census.py at the lane
tip, the pcrec binary built at 80b61f7aa (gcc-16; src = de44e34dc's plus kit comments, no emitted byte moved), U2NOW the
r64u2p lane's build (scratch r64u2p/u2now2), U2's Mac census and bundle as before.
  python3 -I tests/memfn/timing/u2p_census.py --pcrec <build> --u2-bin <U2NOW> --out DIR --u2-census <u2_mac_census.tsv>
      --u2-old <u2time macb/o> --u2-new <u2time macb/n> --floor 605 --floor-source "..." --cc gcc-16 --cc clang --jobs 6
CENSUS COMPLETE PASS, 4 cells, as r64u2p's run 4; rows.tsv and tokens.tsv byte-identical to r64u2p_evidence/census_mac/.
New lines: one-arm-refused 0, U2NOW deny-differs 0, FLOOR 605 against the population's own walk rows 605, the token line's
by-construction count (1 row), the FUNC-vs-U2 line labelled VACUOUS. Wall about 5 min.
