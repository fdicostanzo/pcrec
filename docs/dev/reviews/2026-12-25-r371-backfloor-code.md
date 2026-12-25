# Review r371: lane/backfloor d55e35cf7, the backward pass stops where the forward scan started

RULINGS (main, 2026-12-25): F1 the spec clause before landing, by main; its general form is a PLAN item with the critic's trigger. F2 and F5 REJECTED as proposed. F3 is NOT a new bug: it is the second cause of K261, and lane/k261 compiles all it was tried on (main ran it); its pattern joins that lane's corpus. F4 goes into the gate of captures unit U4d-iii. Then make test on the merge with main, then it lands.

**Verdict: may land. No wrong answer, no FIX-NOW in the code. One sentence of the spec promises too much (F1). F3 is a bug on main, not this lane's.**
S = /var/tmp/pcrec-pcrec/scratch/crit-r371/w. The borrowed builds are returned; the scripts need them again (`borrowtree --ref`, two paths in each script's head).

## Findings
- **F1. SPEED LEFT AND SPEC TEXT. After one false hit the backward pass still reads the skipped text.** CONFIRMED.
  The floor is the FIRST jump. If its hit leads nowhere and the scan jumps again over a long stretch, nothing is gained (256 KiB, one match at the end, `two.sh`, instructions main / branch):
  `(?i)error: .+` byte, plain text: 4,121,144 / 25,151. The same text with `error: ` and a newline in front: 4,121,370 / 4,121,370. `"code":[^#]+7` behind `"code":#`: 1,860,473 / 1,860,473. `(*UCP)\bfoo[^#\n]*;` utf8 behind `foo` and a newline: 9,462,251 / 9,462,266.
  Not a loss against main. S5457's witness shows why the last jump is wrong as a floor in general (`(?<=YZQW)(?:bYZQW)*[^b]`: a match in flight in the start state).
  tuning.md 2.62¶1 says "one match at the end of a long text costs the backward pass the match, not the text the jump skipped" with no condition.
  **DOC, before landing:** add "the text the FIRST jump skipped; after a hit that led nowhere, a later jump's text is still read back". One clause; the same in captures_tdfa.md / search_kit.md if they repeat it.
  **PLAN:** the general form: the floor moves with the re-entry where no earlier match can be in flight in the start state. That is a fact of the forward machine, to be named and counted over the 186 + 234 movers first. Trigger: that count, or a text of the bench with a false hit.
- **F2. SPEED. The worst case is 1.19, not 1.16, on patterns outside the corpus.** CONFIRMED, instructions, gcc -O2.
  `\W?(?:\b|_)(?:=1=)+(?:=1=|.)*Q\B` utf8 1.187; `\B(?:X|10|)(?:ß1)+[01]*?X` utf8 1.176; `\W?-->\Z(?:_-->)*` byte 1.167. Same kind of cause: with the floor in memory over the loop they read 1.125, 1.118 and 1.000 (`cause.sh`).
  Cycles, 5 pairs on a busy box: about 0.97, 1.04 and 1.00, so no decision rests on them. The ratio is the same at 8 KiB and 64 KiB everywhere: none grows.
  The lane's own sentence is about corpus patterns and stands: corpus movers on my texts reach 1.143 byte, 1.111 utf8. **REJECTED** as a fix (r368 F3: three spellings, no better). If the owner's figure is quoted again, say "16 % on the corpus, 19 % the worst found".
- **F3. ON MAIN, not this lane: a legal pattern is refused with an internal error.** CONFIRMED on both builds, captures on or off, byte (one form also tried in utf8).
  `build/pcrec -p rx --features all -o x.c --pattern '(?s)\b_{0,2}(?>__).*\Z'`: "state N carries a scan edge and is named by seed family seed[1] (column row 0), on a machine whose '...' prefilter reseeds" (`seed_cell_not_edge_head`, src/gen/emit_dfa.c, about line 15128).
  Also `(?s)(?:X|)\b_{0,2}(?>__).*$` and `(?s)(?:-|)\ba{0,2}(?>aa).*\Z`. It needs the atomic group, `(?s)`, `\b` and `$` or `\Z`: without any one of them it compiles. `-fno-rev-end`, `-fno-scan-edge`, `-fno-start-set` and `--engine=vm` each compile it. No entry in known_issues.md; K261 is another message.
  **PLAN:** its own K entry (a bug, D203). Likely class (by reading, not proven): the pass that refuses an edge at a seed cell and this check do not see the same machine on the rev-end path.
- **F4. "Nothing below reads the caller's own value" is held by a comment only.** By reading, and counted.
  Over the whole corpus (6,509 patterns, both encodings) every line after `search_from = handoff_position;` that names `search_from` belongs to the reverse walk: its loop bound, its accept at the floor, its stay and run steps, and `reverse_floor`. The success writer, the group fill, `_next`, the compound shells and the relocating walks read none. `--emit-main` and trace: by reading.
  A later reader in that tail (U4d-iii's split body, a captures fill) would get the moved value silently. No unmerged branch I looked at (k261, rangemem, findwhy) adds one.
  **PLAN,** with U4d-iii: that unit's gate asserts it, or the reverse form's `bound` carries the floor so nothing is overwritten. Not now: another spelling moves the registers again.
- **F5. A longer text can tip the size cap.** The line adds 36 bytes; 22 generated `(*UCP)` patterns moved without a floor line; the 9 I read changed only the byte count in `RX_ENGINE_WHY`. A DFA within 36 bytes of the cap would go to the VM. None did in the corpus. **REJECTED.**

## The six questions
1. **Answers: held.** 34.8 M questions on about 4,900 moved patterns, a search from every start, all groups compared: main against branch 0 different.
   byte 9.7 M; utf8 5.5 M; `(*UCP)` 5.7 M; guard off with damaged text 5.7 M (`(*UCP)`) and 5.5 M; guard on with damaged text 1.7 M and 1.2 M. 696 of the patterns are character walks.
   Against libpcre2: 0 different on well-formed text. On damaged text with the guard on, 11 patterns differ, main and branch alike: an empty match at a stray continuation byte, which match_api.md 9.5¶2 rules out. With the guard off libpcre2 was not asked.
   Own alphabet (`-->`, `::`, `0x`, `1010`, `=1=`, `ß1`, `€€`) and shapes: look-behinds with the word, `\b` `\B` `\K` `\G`, atomic, possessive, `(?m)`, end-pinned branches, 15 option denies. `fz.py`, `drv.c`, `fzb.py`. Find-all was not a mode of its own here: every start covers it; sp.py's find-alls agreed.
2. F4.
3. **The lever: held.** `--harness=no-rev-floor` gives main's C text byte for byte on 6,509 patterns in both encodings (`lever.py`). `-fno-req-handoff` gives main's text under the same flag, so it is a way out as written; it gives up the jump too. The movers: 186 byte, 234 + 11 utf8 (the lane's lists plus its own test patterns), each by its one or two lines.
4. F2, F1.
5. **The checks fail for their stated reasons** (each planted and rebuilt, `sab.sh`): S5453 160 corpus cases red; S5454 start_moves 4 bad, first `\bfoo` from 1 on c3a9666f6f, nothing else red; S5455 the 7 `back` cells; S5456 the two `(*UCP)` cells only; S5457 38 cases red.
   The level check cannot pass with the floor gone: 4,106 and 16,394 bytes against at most 19. Two plants of mine: the lever dead turns all 7 red (it wants the text read without the floor); the byte body alone without a floor turns its 5 red.
6. **530 -> 532: only the two new patterns,** `(*UCP)\Bfoo[a-z]+?` and `(*UCP)\b\w{2}foo[^#]*;` in utf8 under `--engine=vm`; main refuses both with the same documented message. 27 patterns are new, none left the corpus, no other cell gains a refusal.

## Not verified
`make test`, axes, mech as suites. The recursion identity gate (the lane's owed job). clang, -O3. Cycles on a quiet box. The merge with main was only tried as text: no conflict.
