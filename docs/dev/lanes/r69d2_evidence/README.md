# r69d2 evidence: DIRECTIONAL Mac probes for walk_bound.md rev 2 (gcc-16 16.2 arm64; never a verdict)

No kit was built by this lane. The two pcrec binaries are review r447's prototypes (coordinator's scratch,
`$PCREC_TMPDIR/scratch/crit-memfn-walkbound-design/proto/{mend,r67}/build/pcrec`, not committed):
`mend` = walk_bound.md rev 1 §2.3 applied to R-67's code 40810e1a3; `r67` = 40810e1a3 as built (= S6075's planted form).
Population: `tests/memfn/timing/u2time_pop.tsv` (R-67's census, 606 rows; committed).

- `wdcensus.py PCREC POP OUTDIR` emits every row (default flags + its `args`) and prints one line per WL site: d (from the
  `#else` arm's WV use), w (from the `#else` arm's bound), class, chain or bit. `wdcensus_mend.txt` (mend):
  365 WL rows = w = d = 0 280 (212 chain, 68 bit), w = d > 0 3 (c0084, n0535 at 2; n0553 at 1), w > d 82 (d = 0 76, d > 0 6);
  241 rows hold no WL. (`bit` = rev 1's bit test, which rev 2 deletes; the count is R-67's former bit-test class, 91.)
- `stopbound.py` — the FIRST counter prototype (whole-function conditional-branch delta SUBJ - CUT): REJECTED. It reads
  c80410's rx_next_n "merged" while the bound is kept there (`cmp x5, x8; bcs`): removing the bound changed the rest of the
  function (gcc rebuilt the match loop), so whole-function counts confound. `stopbound_mend_O2.txt` kept as that record.
- `stoppath.py CC OPT SRCDIR OUTDIR IDS..` — the census prototype of rev 2 §4.3 (its docstring is the rule); `run_stoppath.sh
  EVDIR` runs it over the 365 WL rows, subject mend and r67 (S6075's text), -O2 and -O3. Results `stoppath_{mend,s6075}_O{2,3}.txt`
  (one line per row: verdict, then F:copies:kept). Tables: walk_bound.md rev 2 §4.3. Inputs: the emitted texts of wdcensus.py
  (`mend/`, `r67/` under the lane scratch, regenerable by the command above).

Commands (Mac, 2027-01-01, TMPDIR under the lane scratch):

    python3 -I wdcensus.py .../proto/mend/build/pcrec tests/memfn/timing/u2time_pop.tsv EV/mend > wdcensus_mend.txt
    python3 -I wdcensus.py .../proto/r67/build/pcrec  tests/memfn/timing/u2time_pop.tsv EV/r67  > /dev/null
    awk '$2 ~ /RX_MF/ {print $1}' wdcensus_mend.txt > EV/wl_ids.txt
    bash run_stoppath.sh EV
