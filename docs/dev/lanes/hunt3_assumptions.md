# hunt3: what the skips to a possible start assume, and how each was attacked

Lane hunt3, 2026-12-28. Lines are of this branch's base (196287010). `emit_dfa.c`, `emit_vm.c` and `emit_iter.c` are in `src/gen/`.
"Mix" = the random runs of `hunt3_evidence/hunt_skip.c`; "only" = the runs that keep only patterns whose C this skip's switch changes;
"hand" = `gen_hand.py`, "small" = `gen_small.py` (every three-item sequence, and mixed shapes), each pattern in every switch set.
"Plant n" = the planted mistake that breaks the sentence (`mkplants.py`); the report has the counts. Result "held" = no wrong answer;
it says nothing beyond the patterns run. Row 20a is the one false sentence. "Read" = I also tried to break the written argument on paper and could not.

| # | the sentence | where | patterns used against it | result |
|---|---|---|---|---|
| **start set** | | | | |
| 1 | a loop with minimum 0, or an empty branch, lets the first byte come from what follows | `src/facts/startset.c:144` | `(?:ab)*b`, `(?:..\|)b`, small, mix; plants 6, 7 | held |
| 2 | a skipped byte outside the set begins no match in any context, so the landing state is the seed of the byte before it | `emit_dfa.c:9537` | `\b`, `\B`, lookbehinds first; hand, small, mix | held; read |
| 3 | the machine may be seeded again only if the skip moved | `emit_dfa.c:9547`, and `pf_emit_ofs_land` | `(?:\b\|xy)a`, `(?<!\w)XYZ(?:bXYZ)*c` family (35 forms); 4,333 lookbehind-first patterns (`gen_small.py back`); plant 1 | held |
| 4 | a move past a thread still in the start state loses nothing, because the test reads only offsets of 0 and up | `emit_dfa.c:9295` | the same family; mix | held; read |
| 5 | with no candidate left, landing one byte before the end is safe | `emit_dfa.c:9311` | bounded rows: `$`, `\b`, `(?=..)` after the word, hit at the very end, guard page | held |
| 6 | the VM may seek the start set before each attempt | `emit_dfa.c:9697` | only (`vm,no-start-set`), small | held |
| **offset sets and the run pinned at an offset** | | | | |
| 7 | the set at offset j is the union over every way of the pattern | `src/facts/kset.c:281` and the loop after it | alternations of unlike branches; plant 5 | held |
| 8 | passing over an assertion only widens the set | `kset.c:139` | gates at every place, small | held; read |
| 9 | bytes seen only by a lookbehind or lookahead are never pinned | `kset.c:320` | `(?=foobar)foo`, `(?<=foo)bar`, `foo(?=bar)b`; hand | held |
| **needed byte or run, and starting from it** | | | | |
| 10 | a loop that may make no pass gives no needed byte | `src/facts/req.c:1716` | `(?:fo)*b`, `(?:fo){0,2}b`; plant 17 | held |
| 11 | text on both sides of something that consumes nothing is adjacent | `req.c:1429` | `foo\b.bar`, `fo\Kobar`, `fo(?!ob)o` | held |
| 12 | no match begins more than K bytes before the landmark | `emit_dfa.c:1206`, `:1164` | mix with K from 0 to 79; plants 2, 23 | held |
| 13 | for a run inside a lookbehind, a match begins at least -K bytes after the run's start, and the search looks back that far before the start position | `emit_dfa.c:1171` | `(?<=foobar)\d*x` family (72 forms) with the start position inside and past the run; plant 3 | held |
| 14 | the kept hit is stale only once it is behind by more than -K | `emit_dfa.c:9460` | the same family, `_next` over texts with several hits | held |
| 15 | looking again at K < 0 is allowed only on a machine that reads the lookbehind | `emit_dfa.c:10982` | the same family; plant 4 | held; a mistake here is stopped by the compiler's own check, never seen as an answer |
| 16 | with no bound on K the hit only says when to stop | `emit_dfa.c:9470` | mix: 1,516 matchers of run a1 are stamped "unbounded" | held |
| **recovering the start** | | | | |
| 17 | pinned: every live start state accepts, so the match began where the search did | `emit_dfa.c:11675` | `(?<!ab)c*`, `a?(?<!b)`, `(?<=a)b*`; only; plant 10 | held |
| 18 | one width: start = end minus width | `emit_dfa.c:11715` | only; branches of near-equal width; plant 11 | held |
| 19 | one character: the last landing is the start, unless an assertion follows it | `emit_dfa.c:11733`, `kset.c:659` | `(?:a\|b\b)`, `[ab](?=c\|$)`, `a(?:\|c(?<=xac))`; 2,765 one-character patterns (`gen_small.py one`); only; plant 12 | held |
| 20 | the backward pass may stop at the position the handoff moved to | `emit_dfa.c:16115` | sets `no-rev-floor`, mix, lookbehind first | held |
| 20a | **when a counted run is full and the state after it accepts too, recording that state's accept is enough** | `emit_dfa.c:15243`, the test at `:15250` | found by mix (one pattern in run s2); then `gen_small.py edge` | **FALSE: K277.** On the backward pass an accept is a distance, and the run's own accept can be the smaller start |
| **from the end** | | | | |
| 21 | a match starts at most width + 1 before the end under `$`, width under `\z` | `src/facts/endwin.c:47` | `$`, `\Z`, `\z`, `$\n?`, `(?:$\|\z)` after 7 bodies and 5 heads; only; plant 8 | held; read |
| 22 | a last item that consumes nothing leaves the end where it was; a loop of minimum 0 gives no anchor | `endwin.c:105` | `\b$`, `\B$`, `$\n?`, `(?:c\|$)`, `(?=c?$)`; small has `$\b`, `$\B` | held; read |
| 23 | the walk from the end: the smallest accepting place over both ends is the start; a tie is settled by one forward run | `emit_dfa.c:16403` | only (`no-rev-end-onewalk`), `\n?$`, `\n?\n?$`, `(?:ab\|\n)$` | held |
| 24 | no tie is possible when the start state dies on the newline | `emit_dfa.c:16423` | the same; plant 24 | held |
| **landmark walk** | | | | |
| 25 | the text before the landmark cannot hold one, so the landmark is the first at or after the start | `src/gen/lmwalk.c:232`, `emit_dfa.c:17480` | `[^@]*@`, `(?:a\|b@)*@`, 12 x 4 x 7 hand forms; only; plant 13 | held; read |
| 26 | `\G`, `\K` and erased looks keep the walk out | `lmwalk.c:209` | hand | held |
| 27 | in utf8 the landmark must be ASCII | `lmwalk.c:221` | utf8 mix | held |
| **start anchors and the byte before** | | | | |
| 28 | an anchor counts only if every way passes it, and never through a loop of minimum 0 | `src/facts/startanch.c:165`, `:207` | `(?:^)?y`, `(?:^x\|y)`, `(?:x\|)^y`, `(?:^x\|\Gy)`; plants 14, 15 | held |
| 29 | the attempt search may jump to the byte after each possible byte before | `emit_dfa.c:5269`, `src/opt/scan_choice.c:69` | `(?m)^`, `(?<=x)a\|(?<=x)b`; plant 16 | held. The fact at `startanch.c:289` only picks the machine; the jump's bytes come from the machine, so a wrong fact costs time, never an answer |
| 30 | `^` in one pass gives the same answers | `scan_choice.c:69`, lever `one-pass-caret` | only | held (off in shipped builds) |
| **width, retry, find-all** | | | | |
| 31 | fewer bytes left than the shortest match: no match | `emit_dfa.c:1075` | texts of 0 to 3 characters, hits at the end; plant 9 | held |
| 32 | a retry may step or ask the prefilter again, in any mix | `emit_vm.c:14873` | sets `prefilter`, `collapse`, `no-hyb-reseed`; dense texts | held; read |
| 33 | one bound serves `^` and `\G` | `emit_vm.c:15006` | `\Gx\|^y`, `\A\Ga`, start positions other than 0 | held; read |
| 34 | after a match the next search starts at its end; after an empty one it tries again there first | `emit_iter.c:247` | every answer above again with `_next`, 40 matches deep; plants 18, 19 | held |
| **the kit's finds** | | | | |
| 35 | the offset skip returns the first place where every term holds, and looks at the last that fits | `memfn/src/ofsskip.c:25`, `:34` | hits after 13 to 20, 29 to 37, 60 to 70, 120 to 135 and 250 to 262 characters, and at the very end; plants 20, 21 | held |
| 36 | the window find reaches the text's last byte | `memfn/src/window_find.c:41` | the same; plant 22 | held |
| 37 | the kit's choices (window skip, text first, lone byte, pair price, wide verify, assigned byte, class kit) change no answer | sets `m:no-*` | mix; only for the window skip | held; `no-span-loop` and `no-pres-ctx` never changed the C in the eight runs I counted, so those two are untested |
