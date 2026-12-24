# r325 widearch: verification (by the coordinator, inline)

Compiles through kit/pc.sh (`-e utf8 --features all`); quotes read in the export of T.

- rev-end (AGG-9, SITEMAP-1): HOLDS. `\p{L}+$`: today `RX_DFA_SCAN "rev-end"`, forced `"char-step"`. Instructions for 200 `rx_search` calls over ASCII words, process total, at n = 10k / 20k / 40k: today 0.55M / 0.75M / 1.19M (start-up and filling the text; the 200 calls do not show), forced 38.6M / 76.8M / 153.2M. About 19 instructions per byte per call where today's cost does not grow.
- match-here (RULING-12, the note's item 4): HOLDS. `\p{L}+` with `rx_match` at offset 0 of a text starting with a space, 200 calls: today 0.53M / 0.75M / 1.18M, forced 32.6M / 64.8M / 129.2M. (My text was mostly spaces with letters at the very end, the scan's longest case.)
- compound (AGG-1): HOLDS for today's half (`^a|\p{L}$` stamps `RX_COMPOUND "split"`, scan "compound", 942,839 bytes); A4 and A5 read as quoted (compound.c). The after half is by reading: the forced compiler refuses the whole pattern, so it cannot show it.
- fit_fired (AGG-2): HOLDS. `fit_record` sets the bit before its PASS-cells return; `degraded = fit_nseq != 0 || fit_fired != 0`; `find_union` and `meas_union` are ORed per attempt.
- OR-only key (AGG-3): HOLDS, `pcrec_deny_write_apply` text.
- hybrid made by the ladder (AGG-4) and `--tune=2` (RULING-2): HOLDS. `\p{L}{2,30}@` stamps "collapsed-prefilter"; at `--tune=2` VM, "collapsed-prefilter", 768,949 bytes.
- irr_island (FU-1, AGG-5): HOLDS. Forced `--emit-ir` prints the word-boundary text; today's prints "promises no capture slots and nothing in it needs the VM".
- decline_arrival (AGG-6): HOLDS, dfa.c line read.
- NfaLower (AGG-7): HOLDS, the driver's `exact_lo` and the `island ?` choices read in compile.c.
- attribution walk (AGG-8): HOLDS, `fit_check(cx, first <= 1, ...)` read.
- place of the question (FU-2): HOLDS. `fit.engines = mask` precedes the `switch (cx->opt->engine)`. Re-run on the critic's toy build, `--engine=vm -fprefilter`, `\p{L}+`: VM stamped `DFA_SCAN "char-step"`, 39,288 bytes in my run; today "unanchored", 556,671. The sizes differ from the critic's by its flags; the route is the same.
- `EngineFit.engines` (FU-3): HOLDS, one write and no reader in src and cli.
- exclusion list (FU-5, AGG-10, SITEMAP-3): HOLDS, `island_excls[]` has the start anchor, the product and the fallback answer; `forces_island` read.
- stale rows (FU-6): S4022, S4428 anchor in `analyses[]` (anchors.tsv): HOLDS. run_ir_listing.sh has 0 hits for `aW|UCP|--ucp`: HOLDS. The "F3" row is in tests/core/run_core_tests.sh: HOLDS.
- T4 (RULING-5): HOLDS. ucp_design.md T4 also has a row 3 `island`, "some consuming non-ASCII set exists", under row 2's theta: the feature's own row, with a deny.
- rulings quotes (RULING-1, 3, 4, 6, 7, 8, 11, 13): HOLD, each line read in decisions.md, tuning.md, known_issues.md, eng_compose_arch.md.
- roadmap triggers (SITEMAP-2): PARTLY. The note does name H-LADDER (register row 6c's line) as not carried; it does not quote the trigger "Any new droppable row", which this feature fires. H-ABI is absent: HOLDS.
- S4538 (FU-7): PARTLY. Its header names the island retry writer as one of the two it covers, so it does touch this form's emission; it is not about the ROUTE.
- Not verified: FU-4 (by reading only), FU-7's list beyond S4022/S4428, FU-8's stream claim, AGG-10's note N1, the critic's identity sweep itself (its tables are in first-unit/).

VERIFY COMPLETE
