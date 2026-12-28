# hunt2: looking for wrong answers in the rules for counted loops

Lane hunt2 (opus), 2026-12-28, branch `lane/hunt2` from `lane/k275`. Nothing under `src/`, `cli/`, `lib/` or `memfn/` is changed.
Raw numbers: `hunt2_evidence/results.txt`. The assumptions, one row each: `hunt2_assumptions.md`.

## Result

- **One fault, K276 (working name): a false give-up, not a wrong match.** With default switches, `(?:(?:((b)(b)a)|(c)){1}){1,3}?[a-c]d` on
  `bbabbaccd` (9 characters) returns `PCREC_ERR_FRAMES`; libpcre2 and Python match 0 to 9.
- **No wrong match and no wrong capture** in 259,613 random patterns (113.7 million answers compared with libpcre2 10.46, 22.2 million of
  them on a text that matches), nor in the hand-written patterns. Seven answers differed, on four patterns; all are libpcre2's own bug U1.
- **One crash inside libpcre2's JIT**, without pcrec: `(\1.*|\w){3,}+` on `aac`. For the upstream list.

## K276

- **What happens.** A lazy loop with an upper limit, on the backward rung (one body copy, walked back to restore groups), whose body writes a
  slot of its own (here the inner `{1}`). The undo trail's stamped size is one or more entries too small, so the matcher gives up.
- **Cause.** The backward rung's price, `src/gen/emit_vm.c:2907` to `:2929`, counts the forward scan's passes, at most `rmax` of them. A lazy
  loop runs the body AGAIN for each step up when what follows fails, and those writes are not counted.
- **Cause tested, in a scratch copy.** Adding `rmax - rmin` passes for a lazy loop removed every give-up in the 11 patterns then in
  `k276.gen.py`, with the trail compaction on and off. Without it, one of the 11 patterns failed in that check with compaction on (its texts are random).
  This shows the cause; it is not a reviewed fix, and I did not measure what it costs in stack.
- **Why it is rare.** The matcher compacts its trail when full, which usually finds room. The code says no price counts on that; here one did.
- **Class.** A stamped capacity below the need. With compaction switched off, over all shapes (run n, 24,400 patterns), no other loop fell short;
  about 16,000 patterns in earlier such runs showed only this loop.
- **Siblings to check in the fix.** Every arm of `vm_cost_rep` and `vm_hold_rep` that prices passes from `rmax` while a lazy loop can run the
  body again. I did not read every arm for this, nor count the sites by grep; the runs without compaction are
  the only evidence that there is no second one.
- **Avoided by** `--harness=no-revdet`, `--unroll=1` for the first witness, or `--no-captures`. `--unroll=1` is no general cure:
  `a(?:(?:(a)|(ba{1}ab)){1}b)??$` on `abaabba` fails only WITH `--no-captures --engine=vm --unroll=1`.
- **Proposed tests:** `hunt2_evidence/k276.gen.py`, 13 patterns with greedy and unlimited controls, for `tests/lib/p2gen.py`; it parses there.

## How it was searched

- **Random patterns** (`hunt_count.c`, 15 runs of at most 10 minutes, 8 processes). Each pattern is compiled with default switches,
  with `--engine=vm`, and with three or four sets drawn from 32 others (a rule off, an unroll width, forced prefilter, DFA only). So "the rule
  off" is compared on a sample, not on every pattern as the brief asked. The hand-written patterns do run in every set.
- Every answer is compared with libpcre2, all groups, from several start positions. 54,631 of the 259,613 patterns (21 %) were compiled at `-O2`.
  Two runs (50,104 patterns) had callouts on.
- **Sets really exercised.** 1.35 million compilations were asked for; 0.72 million gave C different from the sets before it for that pattern.
- The mix reaches the backward rung and the counter loop in only a few percent of patterns. Three more runs therefore kept only patterns whose C
  changes when a rule is off: backward rung 7,338, counter loop 5,780, alternation normal form 5,630, all at `-O2`, no wrong answer.
- **By hand:** 160 lines in `hand1.tsv` to `hand3.tsv` and 147 large counts in `bigcases.py` (63 to 65, 127 to 129, 255 to 257, nested), up to
  22 switch sets each: nothing differs. A few lines are refused by libpcre2 or by pcrec and compare nothing.
- **Large bodies** (`ladder.py`): 9 loops over 12 to 300 branches, 8 of which pcrec lowered to unroll 1. Seven agree; two were refused by
  libpcre2 or ran out of my time limit, and compare nothing.
- **Spellings of a count** (`accept.py`): 3,456; 96 differ, 66 where libpcre2 calls 65535 copies too large and 30 on `${`, pcrec's own syntax.

## How sensitive the search is

I planted 30 mistakes in a scratch copy, one at a time. "Mix" is one process for 110 s; "aimed" is 100 s on the shape made for the rule, with
`*` when only patterns the rule touches were kept. Numbers are patterns with a wrong answer. No plant: 0.

| rule | planted mistake: mix / aimed |
|---|---|
| counter loop | optional phase keeps the counter 97 / 93*; trip test one early 236 / 198*; run-time length test one high 53 / 38*; lazy prefers the body 39; K128 guard dropped 3 / 8; cut missing (K29, K214) 1 / 0, 1*; K258 undone 2 / 22; call does not restore counters 0 / 51 |
| backward rung | both uniqueness tests off 42; forward test off 2 / 3, 20*; walk keeps an earlier pass's group 0 / 3, 108*; trail one pass short 0 wrong, 9 give-ups* with compaction off |
| span cursor | groups published with no pass 10 / 11 |
| alternation factoring | counts ignored 1 / 42; greed ignored 0 / 8; branches moved always 1 / 23; branches with groups moved 0 / 13 |
| length | follow crosses an atomic group 10; minimum 0 read as 1 103 |
| DFA | collapsed prefilter keeps limit 1 29; optional copies one short 20; counted run one long 189; accept lost at the bound 7 |
| facts | fixed group places 2 / 26 and 3 / 86; end anchor with minimum 0 13; start anchor with minimum 0: 0 wrong, 11 internal errors |
| reading | K275 undone 2 / 73 |
| owed from group 1 | caseless reference not folded (its plant 8) 20; left-side test on lazy loops (its plant 13) 1 / 63 |

**Weak spots.** The missing cut (K29, K214) was seen once or not at all in 100 s, so "held" says little there. The start-anchor plant never gave a
wrong answer; pcrec's own check caught it. The runs without plants were far longer, but that does not measure their sensitivity.

## Not covered

- `(?|`, `(?#` (pcrec refuses them), conditionals, verbs, and lookbehinds with ranged counts.
- Patterns whose C is over 200,000 bytes: 5,702 skipped by the generator; only `ladder.py` goes there.
- Give-ups: 102 answers hit my own step budget (3 million) and were not compared. 13 were `PCREC_ERR_FRAMES`: 5 are K276, the other 8 are five
  patterns with recursion on texts of about 130 to 650 printed characters. I checked one of those right up to 60 characters; I did not
  establish whether the other four are honest limits.
- Texts are short, mostly under 100 bytes. No streaming, no caller-owned buffers, x86 and gcc only.

## libpcre2, for the upstream list

- **JIT crash**: `(\1.*|\w){3,}+` on `aac` or `aaaa`, no options: segmentation fault in `pcre2_match` after `pcre2_jit_compile`; the interpreter
  answers. libpcre2-8-0 10.46-1ubuntu0.1. `{3}+`, `++` and the plain `{3,}` do not crash. Repro: `hunt2_evidence/jitcrash.c`.
- **JIT, wrong answer**: `((\2.|\w){3,}+)` on `aac`: JIT says no match, the interpreter matches. Same shape, probably the same fault.
- Neither was tried on 10.50 or searched for among upstream's reports.
- U1 again, four new forms, e.g. `(?:$|b|a^){0}b` on `ab`; with the `^` taken out libpcre2 agrees with pcrec and Python each time.

## Group 3, the skips to a possible start: my view

- **Worth doing.** A skip that is wrong loses a match silently, and this hunt tested it only through loops.
- Attack where a loop with minimum 0, an empty branch or a lookbehind sits first, and where the start position is past a byte the skip wanted.
- Compare every skip's switch on EVERY pattern, not a sample, and keep only patterns whose C the switch changes: the starred counts above show
  how much that adds.
- Texts must be longer than here: past one vector block and one word, with the start at each offset around the boundary.

## Files

`hunt2_evidence/`: `hunt_count.c`, `mk.sh`, `run.sh`, `tot.sh`, `waitbox.sh` (generator and runners); `mkplants.py`, `plants.sh`, `aimed.sh`
(plants); `ask.py`, `hand.sh`, `hand1.tsv` to `hand3.tsv`, `bigcases.py`, `ladder.py`, `accept.py` (by hand); `k276.gen.py` (proposed tests);
`jitcrash.c`; `results.txt`.
