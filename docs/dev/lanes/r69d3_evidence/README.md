# r69d3 evidence: the stop-path bound LISTING's reader as rev 3 rules it (DIRECTIONAL, Mac, gcc-16 16.2 arm64)

No kit was built and nothing was timed by this lane. The reader is a prototype of walk_bound.md rev 3 §4.3; the build
lane ports it to x86 (the reading's rules are in §4.3 for both) and carries its selftest.

- `stoppath3.py` — rev 2's `r69d2_evidence/stoppath.py` with its reading (funcs, norm, loops) UNCHANGED and the row rule
  changed as R-3 item 1 rules: copies paired by the MARKED loop's index among the signature's loops (FI-2, as the critic's
  `dup4.py`), MERGED dominates UNREAD (FI-3), no red condition, the S6075 run dropped (a text with no bound prints
  `NOBOUND`; FI-1). `--selftest`: two small planted listings, no compiler (FI-1).
- `stoppath3_selftest.txt` — its output: `kept` reads KEPT, `merged` reads MERGED (rev 2's rule reads that same listing
  UNREAD: its FI-3 precedence case; the FI-2 decoy loop is listed as `other=0:1/0`), `selftest: 2 of 2 PASS`.
- `stoppath3_mend_O2.txt` — `reread` over the listings review r447's fix-induced critic re-ran (`$PCREC_TMPDIR/scratch/
  crit-memfn-walkbound-fixind/rerun/mend_O2`, rev 2's texts, byte-identical to rev 2's run by that critic's check).
- `stoppath3_mend_O3.txt` — `compile gcc-16 -O3` over rev 2's emitted texts (`$PCREC_TMPDIR/scratch/r69d2/ev/mend`, from
  r447's uncommitted prototype binary).

Counts (class from `r69d2_evidence/wdcensus_mend.txt`):

| level | w > d (82) | w = d > 0 (3) | w = d = 0 (280) | rows whose verdict differs from rev 2's rule |
|---|---|---|---|---|
| -O2 | KEPT 80, UNREAD 2 (n0536, n0539) | KEPT 3 | MERGED 254, KEPT 10, UNREAD 16 | 2 (n0557, n0559: UNREAD -> MERGED, FI-3) |
| -O3 | KEPT 62, UNREAD 20 | KEPT 3 | MERGED 234, KEPT 9, UNREAD 37 | 27, all w = d = 0: 7 UNREAD -> MERGED (FI-3), 20 MERGED -> UNREAD |

The 20 MERGED -> UNREAD rows at -O3 are the index rule's price: there MARK's listing holds a different number of loops of the
signature than SUBJ's (the marker moves gcc's unrolling), so no index pairs them and the row is not read. No w > d verdict
moves at either level. Neither count blocks anything (R-3 item 1); the listing names the rows.

Commands (Mac, 2027-01-01, TMPDIR=$PCREC_TMPDIR/scratch/r69d3/tmp; `ids.txt` = the 365 WL rows):

    python3 -I stoppath3.py --selftest > stoppath3_selftest.txt
    xargs python3 -I stoppath3.py reread $PCREC_TMPDIR/scratch/crit-memfn-walkbound-fixind/rerun/mend_O2 < ids.txt > stoppath3_mend_O2.txt
    xargs python3 -I stoppath3.py compile gcc-16 -O3 $PCREC_TMPDIR/scratch/r69d2/ev/mend OUT < ids.txt > stoppath3_mend_O3.txt
