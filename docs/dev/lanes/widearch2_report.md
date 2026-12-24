# widearch2: rev 2 of the wide-class architecture note, after review r325

## Summary

`docs/design/wide_class_arch.md`, DRAFT rev 2, still read at T = e7f76c7d2b6604e08e92d5bc28e5753b354b1945. All of W1 to
W30 are answered in it. Records were re-read or re-run at T before they went in. It is longer than rev 1 (about 450 lines
against 352): the body grew by about a fifth, the rest is the probe, growth and command tables at the end.

New in this revision, found while checking the findings, and not yet reviewed:

- **The condition the ruling sets has a cost.** `\p{L}+` and `\p{L}{2,30}@` both stop at once in `rx_match` today (41 and
  85 instructions at any length; stepped about 16 a byte). So neither can take the stepped form until it has an anchored
  machine. The note makes that machine part of the feature.
- **The form table is asked in the driver**, after the encoding lowering and the E2 seal, not inside selection right
  after `fit.chosen`. The facts the condition needs (`end_pin`, `never_matches`) do not exist earlier. This also meets W3.
- **The end-pinned loss is wider than the review says.** The VM hybrid `\p{L}{2,30}$` has a `rev-end` pre-filter, and
  loses the same way (851 against 760,324 instructions at 40,000 bytes). `\p{L}+$a`, which can never match, loses too (15
  against 680,073).
- **`landmark-walk` is not like `rev-end`.** It reads the text too, about 160 times cheaper a byte, and its admission is
  not known when the form is chosen. The note keeps it in the condition as ruled and hands the predictor to the design.
- **Two keys, not one.** The dial is a row with its own key, so a last ladder row can undo it where `--tune=2` would
  refuse. This is close to T4's two levers.

## Findings by id

- W1: done. S13, the condition table, PROBES 10 and 13, G-1 to G-4, D164 "crossed", design item 2.
- W2: done. S21; the condition keeps the compound, since its end-pinned part compiles alone and yields.
- W3: done. S22, RM-2 (asked with "chosen is the DFA" as input); `island_refuse` stays.
- W4: done. RM-1's reader table; S17 is AS-IS, the extra row is gone.
- W5: done. S23, RM-1's reader table; the U4 sentence is corrected.
- W6: done. RM-1 adds one field; the VM question reads `EngineFit.engines`; S5086's new edit is named.
- W7: done. RM-2: `forced` reads the recorded node.
- W8: done. "Differs from T4 as ruled, and why", six rows.
- W9: done. S5 and the row `yields`; trigger and method card in "Requirements read".
- W10: done. "Requirements read", second item.
- W11: done, marked as the manager's reading.
- W12: done. The dial as a row, K-dial, the rescue row; design item 6.
- W13: done. S3, the exclusion accessor in RM-2, "Three parts of it are not rows" in the summary.
- W14: done. S11 is WIDEN; the table's rows carry the `NfaLower` record.
- W15: done. eng_compose_arch.md paragraph; PR-K disposed in the register table.
- W16: done. "The way back", K-form.
- W17: done. S12, the rulings table, P-1.
- W18: done. S14, G-5 to G-8, design item 3.
- W19: done. RM-1's and RM-2's binds re-read with anchor_map.py (S5087 added); item 11 uses the command.
- W20: done. "The gate, for both".
- W21: done. RM-2: the `continue`, both halves of row 54; the form's home is `EngineFit`.
- W22: done. S15 and "Each ladder row also owes". The legal pairs count is 16 by grep, not the critic's 17.
- W23: done. The question is limited to patterns the form cannot take.
- W24: done. The owner's words, the slowdown a yes accepts, no `\w` in the timing.
- W25: done. Goals, and the D186 row.
- W26: done. S7's D195 row and design item 10.
- W27: done. Rulings table; [DFA-TABLE-DIAL] "answered in part".
- W28: done. H-LADDER and H-ABI rows; P-2 has sites and gate.
- W29: done. K67 dropped; PROBE 6 gives a pattern (my own nine scripts, so the size differs from rev 1's); the name T4;
  `limits.md` §8.4; D135 to the design; goal 2.
- W30: noted. S4 asks for a witness (PROBE 12 is one try that fails); the context-set limits are in the limits table;
  `nonascii_part` is in the vocabulary.

## Checks run

- `make test-doc-lint`, `test-plan-lint`, `test-spec-history`, `test-claudemd-size`: rc=0 each.
- Site-map commands C-1 to C-23 and the census were run at T and print the counts in the note.
- Probes: compiles with copies of the timing job's two compilers, and instruction counts of small programs. Nothing was
  timed; no suite was run; nothing under src/, cli/, lib/, memfn/ or tests/ changed. The compiles ran under `timeout 60`,
  not under scripts/watchdog with a memory cap as the brief asked.

Not checked: RM-1 with `decline_arrival` in it, and RM-2 asked in the driver, have no prototype. Identity there rests on
reading.

## State at handoff

Branch lane/widearch. Last rulings entry applied: R-1. Next: the short re-check r325 names (aggregation, first-unit; the
ruling lens for the two owner questions). Scratch: /var/tmp/pcrec-pcrec/scratch/widearch2/.
