Thu Dec 31 02:51:00 AM EST 2026
freeze main=fa54c99360246f64eb53e1d92f55affe784109f3 origin=647369ea5761b5ae7d8f4eedd9f9565dbd8554cc subject=5ec3ff499 base=788926f01
Thu Dec 31 03:02:22 AM EST 2026 equiv launched (opus)
Thu Dec 31 03:10:03 AM EST 2026 equiv done, 1 finding, complete; t3 row probe done
equiv: launched ~03:02, ended ~03:08, file complete, no SubagentHandback text (expected). 1 finding (compile cost).
main stopped plants + merged sweep at 03:53 for a timing run (launch said box free to 19:55, 8 procs). Coordinator noticed only at 04:09: its wait loop looked for DONE lines, not for a foreign line in STATUS.
coordinator errors: emit_sweep called with --bin and --tree-rev together (lost one run); one.sh cascade put `core` before the owning suite, so the first red names a suite, not all of them.
Thu Dec 31 05:56:00 AM EST 2026 checks launched (opus); 5 plants still running
Thu Dec 31 06:13:49 AM EST 2026: checks done (opus, 16 min), 7 findings, 6 verified by run or quote, CK-6 by reading.
Observations: (1) the trial-merge sweep was first run against bare main, whose missing sibling lanes gave 626 movers; the right reference is main merged with BASE. (2) a wait loop did not see main's hold note for 16 min. (3) the pattern files of emit_sweep double their backslashes: a private driver read them raw and reported 0 moved for plant 3. (4) sweep out dirs keep source copies.
Proposed: SC-56 add: compare the trial merge with merge(main, BASE), never with bare main, when BASE holds lanes that main lacks. Kit rule (SC-40): the kit has one reader of pattern files, which undoes their escapes.
