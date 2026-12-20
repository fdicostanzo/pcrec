# spansdes priming-walk probe (Mac M1 Max, gcc-16 -O2, directional only; D144 add. 1)

Pattern `(?<!x{300})c+` ([PRIME-SPAN]'s witness), compiled at lane/spansdes 6ea70daa5 with
`build/pcrec -p rx --features all -o pw.c --pattern '(?<!x{300})c+'` (RX_ENGINE "dfa"; the priming walk
`rx_prime_fwd`), and `--engine=vm` for the VM reference. Arms are hand edits of the emitted C by
`xform_prime.py` (answer-checked: every arm prints matches 3165, hash 81e3a300cd4a5334).
Subject: 1 MiB, seed 7, blocks of `x` * {10,100,299,300,301,320,600} + `c` * 1..4 + " lorem ipsum "
(sha256 prefix c43da2dd8cac7030; generator inline in the report's command list). Driver: spanspike's
`linux/drv.c`, `-r 7`, median ns per find-all pass.

| arm | what | med ms | vs T | vs VM |
|---|---|---|---|---|
| T | today | 3.254 | 1.000 | 2.72 |
| S | sync scan as an 8-byte SWAR reverse skip over STAY = {x} (the KIT's part: R-51's reverse loop) | 2.965 | 0.911 | 2.47 |
| J | the row walk over the run replaced by one lookup of the prime machine's row after L run bytes (PCREC's part) | 1.678 | 0.516 | 1.40 |
| SJ | both | 1.395 | 0.429 | 1.16 |
| VM | `--engine=vm` | 1.198 | 0.368 | 1.00 |

Reading: the kit's search part alone recovers ~9 %; the row walk (a table chain, not a search) carries
the loss. "What is needed to complete" [PRIME-SPAN] is BOTH: the kit's reverse skip (walker kind
`prime`) and pcrec's run jump (main's; spans_design.md "The priming walk").
The Mac suite lock file was absent when this ran (it had been removed after the build); the runs were
under 1 minute each.
