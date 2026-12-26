# cli: notes

Editing rules and the file list: CLAUDE.md.

## Two retired `pcrec-harness` options

(9) `run-pos-sets`, the stage-3 run-position domain ahead of the kit's Part D (lane rps3b), RETIRED at the S2 joint landing (lane s2land) when that domain became the default; (10) `alt-union-run` (`rr_alt` row 1 ahead of its ruling, lane rps3b), RETIRED when row 1 became the default (lane r1on, abi 107); its restore is (6)'s arm `alt`.

## The option `span-head=N`

Option (12), since lane forms (R-45 plan A). `mf_lever`, N decimal digits only, 0..MF_SPAN_HEAD_MAX (memfn.h, MF_WREACH - 1): the window family's span forms loop from head N; the cards' only way to set h, never a shipped compile. `PcrecHarnessOptions.span_head` holds N + 1. The option row `span-loop` wins over it: `--memfn=span-loop` forces head 0, `--memfn=no-span-loop` renders all-inline, and given both the deny wins.
