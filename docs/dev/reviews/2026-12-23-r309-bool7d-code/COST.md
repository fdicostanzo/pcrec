# CRITIC COST: bool7d (r309)

## Findings

### COST-1 CONFIRMED: the sum of a program's checker machines has no bound: a 17 KB pattern takes 3.6 GB and 21 s, and compiles (severity: size/speed; small; `&` programs only; src/opt/dfamemo.c:533-535, 324-402)

WL = the 62 ASCII letters and digits. Family `a[a-z]*` + k times `&~(?:WL){500}` (equal filters; `&~q<3 letters>(?:..){500}`, all different, costs the same):

| k | pattern bytes | rc | instructions:u | peak RSS | wall | emitted C |
|---|---|---|---|---|---|---|
| 8 | 591 | 0 | 13.6 G | 144 MB | 0.7 s | 22,700 |
| 16 | 1,175 | 0 | 27.3 G | 264 MB | 1.4 s | 23,877 |
| 32 | 2,343 | 0 | 54.5 G | 505 MB | 2.9 s | 26,229 |
| 64 | 4,679 | 0 | 108.9 G | 986 MB | 5.2 s | 30,933 |
| 128 | 9,351 | 0 | 217.8 G | 1,949 MB | 11.1 s | 40,341 |
| 240 | 17,527 | 0 | 408.3 G | 3,633 MB | 20.7 s | 56,806 |

Linear in k, with NO cap that ever binds: each machine is under its own 2,000,000 entries (31,001 states x 63 classes = 1.95 M cells, 7.8 MB of `tr`), and
the one cumulative count, the subset elements, is charged 31,000 per machine because a dead cell costs no element. Two machines per filter (forward, reverse) stay
in the arena to the attempt's end. The refused form is the same: `.*` + k times `&~(?:WL){200}`, k=128, 9,346 bytes: 231.9 G instructions, 964 MB, 12.1 s, then
"pattern too large". BASE bounds the lookaround sibling (`(?!(?:WL){500})` x 16: 94.5 M instructions, 17 MB) by the 16,384-cell budget, which D213 lifts for `&` with
nothing in its place; the design's bound table ("checker builds | two per filter, up to 2^m states each | states, subset elements") states a stop that does not stop this.
No ordinary filter is near it (fchain, passwords, log lines: under 1,000 cells). It matters where a pattern comes from outside.
Smallest fix: charge a finished checker's cells (`bd->n * bd->ncls`) to `cx->subset_elems` in `checker_build`, on span builds; the element caps (30 M / 48 M) then refuse at
about 7 to 12 such filters with the text the span route already has. That is a general limit, so D219 ("no specific limit") stands. A line in limits.md §3.3 goes with it.
Halving helps too: a state number is at most 32,000, so `tr` fits 16 bits. Sibling sites: 1 writer (`checker_build`), 1 loop.


### COST-2 CONFIRMED: a size-ladder retry rebuilds every machine of an `&` program, 2.8 to 2.9 times the work; the memo row's own trigger has fired (severity: speed, low; medium; `&` programs over a size cap; src/opt/dfamemo.c:492-503)

`--encoding=utf8 --ucp`, instructions with `--size-cap=refuse` (one attempt) against the default (three attempts):
`\w+&~\w*qaaa\w*` 2,457 M / 6,911 M (x2.81); the same with a second word 6,746 M / 19,631 M (x2.91, 1.0 s). Both then refuse. The trace shows attempts 1 and 2 building
identical machines (same interned, charged and minimized counts); a comparable plain pattern on BASE answers both from the memo (`memo=hit`). The bypass is deliberate and sound; its comment names the
trigger "a measured rebuild cost on a retrying lever compile", and U7d is the first unit where a program that has no other engine pays it. Bounded by the attempt count, so I would not build the deep copy now.
Smallest fix: write the two figures beside the trigger in dfamemo.c and carry the row (no plan row names it today). Sibling sites: 1 (the island bypass on the same line).

## PROBED-AND-HELD

- (b) Released memory: HELD. Every arena caller between mark and release (nfa.c 21 sites, dfa.c's table and closure scratch, minimize) stores only into `bn`, `bd` or locals; the Ctx fields written
  there are counters, `build_site` (static text) and `decline` (its `what` is a literal). `bd` is zeroed, `bn` is reset by the next `pcrec_build_nfa`. An ASan + LSan + PCREC_ARENA_POISON build of the
  subject (COST/pcrec-asan) ran 1,073 (options, pattern) pairs, 695 compiled and 378 refused: no report, no leak, no internal error. Pool: runs.tsv, limits.tsv, 18 growing families x 7 option sets (caps crossed
  inside and outside a checker, the size ladder, utf8), 680 lookaround patterns of tests/lookaround and 220 mixes of a lookaround with an `&`. CONTROL: the same build with `tr` left in released memory reports
  heap-use-after-free in chk_step at the first `&` pattern. 367 of the pairs give the same bytes, stderr and rc as the ordinary build; 165 of them built a checker, 91 a priming table, 4 a checker and a retry.
  What the release buys (plant S5094 against the subject, `smallhost` k=16): 744 MB against 264 MB; instructions equal.

- (a) Tree walks: linear, except `lone_visit`, which is nest depth times length. instructions:u at n, 2n, 4n (base / subject, whole refused compile):
  240 nested `~` chains around 5,000 / 10,000 / 20,000 letters: 3.7, 6.5, 12.1 M / 44.9, 86.0, 168.3 M (wording only; the parser's nesting cap, 250, bounds it);
  `(?>a)` x 2,000 / 4,000 / 8,000: 9.4, 18.3, 36.2 / 9.5, 18.5, 36.5 M; 2,000 / 4,000 / 8,000 `&` before an atomic group: 12.4, 24.4, 48.3 / 12.7, 25.0, 49.4 M; captures and calls the same.
  Flattening: nests of 50 / 100 / 200 `&`: 17.5, 22.7, 32.8 M (right), 18.2, 24.6, 38.7 M (left); 40 / 80 / 160 chains of 21 filters: 132, 227, 416 M; 17 to 18 MB each.
- (a) What binds, SUBJECT, whole compile:
  | family | last that builds | first refused, its cap | cost at the refusal |
  |---|---|---|---|
  | k different `&.*word.*` | 6: 559 M | 7: 32,000 states | 3.6 G, 0.2 s; k=80: 6.2 G, 52 MB |
  | k alternatives, each with an `&` | 5: 260 M | 10: 32,000 states | 3.3 G; k=20: 7.1 G, 21 MB |
  | `.*&.*a.{n}` | 13: 730 M | 14: 32,000 states | 74 M |
  | `^(?:.*&.*a.{n})` | 10: 148 M | 12: code bytes; 13: 10,000 states | 1.1 G; 158 M |
  | `(?:[a-z ]&[^b]){n}` | 2,000: 2.7 G, 29 MB | 4,000: elements | 7.4 G, 60 MB, 0.4 s |
  | a{n}&a{n} (literal) | 2,000: 1.9 G | 4,000: elements, 30 M; 8,000 under --engine=dfa: 48 M | 5.4 G, 72 MB; 8.7 G, 117 MB, 0.5 s |
  | `\w+` and k words, utf8 --ucp | none | 1: source bytes; 4: elements; 8: 19,047 states | 6.9 G; 9.5 G; 2.5 G; at most 1.0 s |
  | `.{0,1000}&.*error.*` | builds, 637,183 bytes | - | 9.1 G, 34 MB, 0.4 s |
  | equal filters, 1,000 / 2,000 / 4,000 | build | none met | 288, 550, 1,074 M; 17 MB |
  | `(?:[a-z]+&.*x.*){n}`, 128 / 256 / 512 | build | none met | 324, 1,074, 4,033 M (quadratic, under the element cap) |
  So every family but COST-1's is refused or built within 1.5 s and 120 MB.
- (a) No constant: three patterns without `&` at BASE and SUBJECT: 141.3 / 141.4, 64.1 / 64.1, 710.5 / 710.5 M; same C size.
- (a) C stack: nests of 245 `&`, 1,280 in sequence and the 240-chain refusal run in a 256 KB stack; at 128 KB BASE and SUBJECT both overflow on the nests.
- (a) Emitted programs, find-all over 1, 2, 4 MB of made-up log text, instructions per byte less the text's own making; linear in every case:
  password line 11.3 (hand loop 6.9; 40,504 bytes of C); `.*&.*error.*&.*timeout.*&~.*debug.*` 15.7 (memchr + 3 memmem 6.6; 55,241 bytes); `.*&.*error.*` 13.0, the plain `.*error.*` 16.2 (hand 4.2);
  `[a-z]+&~(?:error|warn|debug)` 38.5, plain `[a-z]+` 22.6 (hand 11.7). The hand forms of the second and fourth are near, not equal: the `&` program also reports a shorter stretch of a line it turned away
  (`ebug error timeout`), as the semantics say. Password and `.*&.*error.*` give the hand loop's total. Of 10 everyday log and password programs 7 build in bytes (18 to 214 M); `ERROR.{0,80}&..` and `(?:.{0,40}&.*error.*&~.*debug.*);`
  are refused at 32,000 states (1.5 G, 6.9 G), the design table's known "length" rows; the third has `(?m)` anchors in an operand (row 6).

Pool: patterns of 3 to 40,007 bytes, subjects to 4 MB; about 2,200 full compiles. Answers were not judged here (ANSWERS' topic) beyond the two totals above.

### Standing questions
- **Test section**: parallel where long (xargs over JOBS for refusals, runs, limits and both span runs). The serial control exists for `full` only; the emitted runs have none and say why (same workers), though `one_part`'s emit branch
  is not the branch `full` controls. Parts write separate files, so I saw no way for them to mix; comparing `emit-slice` once at JOBS=1 would close it. A part of emit-full takes gcc 93 to 334 MB and up to 4.7 s (3 of the families measured), so 16 jobs fit.
  The section's memory check (320 filters, 200 MB) uses a few-class filter and cannot see COST-1: the same shape at 62 classes needs gigabytes.
- **Siblings**: `pcrec_first_in_text` + `SpanTest` is a third "earliest node for which ..." walk beside `earliest_dfa_excluding` (select_engine.c:325, same test, no definition text) and `check`'s `hit_min`; `first_walk` is a hand-written child walk beside
  `pcrec_ast_visit`, needed for the definition index. `checker_build`'s mark and release is the third user of `pcrec_arena_top` (frame.c, emit_vm.c:4816), same shape.
- **General form**: "earliest node, with the text it stands in" could serve every engine refusal, so `--engine=dfa`'s message would also name the definition. Trigger: the next refusal that must name a definition; then `earliest_dfa_excluding` folds onto it.
  "Build in scratch, keep a compact copy" is the form a content-keyed checker memo needs (COST-2) and would let equal filters share one machine. Trigger: a real program with many equal filters, or COST-2's cost on one.
- **Register and plan rows**: 3 (refusal table): touched, `span_refusals[]` is that shape. 5 (kind defaults): one more `case A_*` leaf list, `first_walk`. 19 (one first-row walker): not triggered, no new table. 6c (size gates on emitted text):
  touched, `&` programs are refused after full emission, up to three times. [DFA-WIDE-STATES]: its "no fallback" case is now live. [REGEX-BOOL-OPS]: its condition (`A_BOOL` lands) is met. [CHECKERS] `next` moves to U7e.
- **Disclosure**: the session's injected context (root CLAUDE.md, memory index, five commit subjects) reached me; no denied file was opened.

## End

CRITIC COMPLETE
