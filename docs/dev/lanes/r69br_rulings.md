# r69br rulings

R-0 (main, 2027-01-01, R-69 (e), its check run on Linux): H2 is REFUTED, H1 is NOT SUPPORTED, and the loss is REAL.
- Counters:
  - bp_l1_btb_correct does not exist on this Zen 4;
  - bp_l2_btb_correct and bp_de_redirect are about 0 per 1,000 cycles in every run, slow ones included;
  - op_cache_miss is about 1, with no difference.
- Speeds: the last text is `none`, 5 processes each, with the function at offsets 0/16/32/48.
  - `none` alone, or none+none: N = O at equal places, 1.51, and 2.01 where the loop crosses a line.
  - prose then none: N 2.01 (crossing 3.01), O still 1.51 (2.01). The same holds for z0071 and g0060.
  - `late` then none: N 2.01 (crossing 2.51); O 1.51 in most processes, once 2.01.
  - A fixed mmap threshold, and `setarch -R`: unchanged.
- So it follows HISTORY: once the process has seen a hit, N costs +0.5 cycle a byte, at every place.
MAIN'S HYPOTHESIS (not shown):
- O's one taken branch a byte is the END test (`jne` top), which a hit does not turn.
- N's one taken branch is the BYTE TEST itself (`ja 11b0` in z0071), which every hit turns.
- A conditional that has gone both ways seems to lose the cheap prediction. So the jump count is the same, but a different branch does the jumping, and jumps_all.py does not see that.
ASKED:
(1) Show it by ONE change: z0071's N with the END TEST as the back edge, everything else the same, as a .s or .c main can time with `prose none` at four offsets.
(2) Add a column to jumps_all.py: WHICH branch is the taken one a byte, the end test or the byte test, for O and N, over both lists and the new 270 (fresh69b.tsv), for P2's text.
(3) Say whether P2 has it. If it does, give the ROW COUNTS BY CLASS before the rule commits. A real +0.5 cycle on ordinary use is for the marks to judge, not for a mend by guess.
Main's script is scratch/main-land/btb2.py on Linux; main commits it to lane/memfn-r69data on request.
