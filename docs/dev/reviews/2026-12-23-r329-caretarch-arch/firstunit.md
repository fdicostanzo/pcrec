# CRITIC firstunit: caretarch (r329)

## Findings

### FIRSTUNIT-1 CONFIRMED (answer/maintenance; small; RM-1, S2, S13): the table's input decides whether RM-1 is identical, and the note leaves it open
Prototype of the four-row table at the fork (compile.c:4088), decisions and C compared on 6,520 corpus+realistic patterns, both encodings.
Asked of the NFA (today's question) RM-1 is identical: 0 of 6,520 decisions differ, 0 of 876 anchored C files. Asked of the TREE it moves 6 patterns
from the ordinary scan (one from `cover`) to the attempt scan, in each encoding: `(()|^){0}[b]`, `[a-z]+@x(?:\G){0}`, `(?:\G){0}[a-z]+@x`,
`[a-z]+@x(?(DEFINE)(?<g>y\G))`, `[a-z]+@x(?:(y|\G)+){0}`, `[a-z]+@x(?:[yz]\G){0}`: the anchor is in the tree, never in the machine (nfa.c:769 lowers `{0}` to an empty state).
The note words the `gstart` row in tree terms ("outside every lookaround body") and defers "tree or NFA" to the design (item 1) while calling RM-1 no-mover.
Fix: "RM-1's table is asked of the host NFA; any tree reader (S13) is an upper bound and is not the fork's answer. Witnesses: the six `{0}`/DEFINE patterns."

### FIRSTUNIT-2 CONFIRMED (design; S-M; RM-1, S13, Seams row 1): the `pinned` row's fact is not known where S13 asks it
`pcrec_fact_start_anchor` is an E2 fact (facts.def:52); selection runs at compile.c:3804, the E2 seal is at 3913, and `pf_enter` (facts.c:192) refuses a
fact asked before its seal with an internal error. At the fork (4088) it is known. So the seam "selection asks the table" cannot work with the `pinned` row as
written, and selection has no NFA either (see 1). P-7 asked the fact at the emitter only, so it cannot show this.
Fix: "S13 needs a tree-level form of the choice, answered before E2; say what it may over-answer. The fork's table and it are two readers, not one call."

### FIRSTUNIT-3 CONFIRMED by reading (speed/maintenance; small; S2 row `pinned`): the fact has an emptying lever
facts.def:52 gives `start_anchor` the internal deny VM_ANCHOR_BOUND: under `--harness=no-vm-anchor-bound` it answers NONE. Today that moves only the VM's
bound. With the fact as `pinned`'s input the same lever sends every `^abc` to the ordinary scan, so a check that turns one thing off turns two.
Fix: "`pinned` reads the walk `pcrec_start_anchor`, or the lever moves to its VM reader."

### FIRSTUNIT-4 CONFIRMED (answer-neutral, size/speed; S; RM-3, S7): "a start-pinned arm beside others" is not the split's admission, both ways
(a) Prototype: DFA chosen, a floor anchor in the tree, not on every branch. It moves 14 patterns per encoding, all today the proven-empty constant matcher, into a
compound: `a\Gb`, `x\G`, `x\Ay`, `ab\A`, `a{2}^-`, `.{1,3}^a*`, ... A1's other conjunct (compound.c:248, LOCATE hands to NEXT) is what refuses them; the note
quotes A1 as only two conditions and omits this third one.
(b) Eight splits have no arm at all: `a{0,4}\A`, `a{0,4}^`, `\w*^\b`, `[a-c]?\Aa`, `[a-c]*^a*`, `\d*\Aa`, `[a-c]{0,}?^a`, `\W*\Ga`. Read literally, the property loses them silently, the very loss RM-3 is to prevent.
(c) The witness list is short: 36 patterns split in byte and 37 in utf8, not 31. two.py admits only patterns holding `^` or `\A`, so `a\Gb|\Gz`, `\Ga$|b$`, `\Ga\n?|a$|a\n$|$`, `\G\n|b$`, `\W*\Ga` were never counted.
Fix: "A1: the plain compile is not proven empty, and some but not every way to match passes a floor anchor (`^`, `\A` or `\G`), whether or not it is an alternation arm. Witnesses: 36 byte, 37 utf8, and the 14 empty ones as controls."


### FIRSTUNIT-5 CONFIRMED (answer; small in the note; U-A, S3 + S13): the feature's own unlock miscompiles the character-stepped form
Toy = row_patch + interior_patch + the four-row table, S13 asking the table (`firstunit/feat2`). libpcre2 10.46 against it from every start:
`(*UCP)(?:^|a)\Bb`, -e utf8, on `Ubéb` from 0: pcre2 no match, toy (4,5). `(*UCP)(?:^|a)é\b` on `UUéé`: none against (4,6). `(*UCP)(?:^|a)[éb]\b`: also wrong (3 of 4 tried).
Cause: `ctx_collect` (dfa.c:556) clears every byte >= 0x80 from an island machine's set and takes the non-ASCII members from the state's intervals, for the `ctx` row
only; so "its set every byte" says a non-ASCII character is not there, and `^` holds after one. Today these patterns are refused by name (`ix_start_anchor`). The note's own instrument
admits them too, but two.py returns at "refused before" (93 patterns), so none was compared.
Fix: "S3: the set is every byte AND, on a character-stepped machine, every code point; until then the `ix_start_anchor` row keeps refusing every start anchor. S13's island half is not part of RM-1 or U-A."

### FIRSTUNIT-6 CONFIRMED (speed; needs a table row or a cap rule; U-A, S2, RM-3): patterns and splits fall from the DFA to the VM
The ordinary scan needs a reverse machine; the attempt scan does not. A floor arm whose REVERSE is exponential passes today and overflows after the feature:
| pattern | T | toy (and ROW) |
|---|---|---|
| `^[ab]{14}a[ab]*c\|d` | dfa/attempt | vm/hybrid |
| `^[ab]{14}a[ab]*c\|d$` | dfa/split | vm/hybrid, NO split |
| `^\w{16}\d\w*:\|d$` | dfa/split | vm/hybrid, NO split |
The split loss is the serious half, and it happens with RM-3 done, because the plain compile that A1 reads no longer stays on the DFA. `^\w{16}\d\w*:|d$` on docs/spec/match_api.md (293,535 bytes, no match): 156 instructions
today, 2,034,514 after. The unsplit witness is cheaper on the VM there (3.9 M against 6.6 M), but a VM route also brings frame and step limits. The note's "none goes the other way" is a corpus count, not a property. S2 has no fallback row.
Fix: "S2: when the ordinary scan's machines pass a limit and the attempt machine does not, the pattern takes the attempt scan (a fit rung, not a VM drop); the split is asked before, or independently of, the plain compile's machines. Witnesses: the three above."

### FIRSTUNIT-7 CONFIRMED (size/maintenance; S; RM-2, S5, design item 8): the start-pinned patterns that "stay" do not stay byte for byte
With the row in and the table in force, 325 of 334 start-pinned corpus patterns in byte (328 of 336 in utf8) emit different C on the same route. `^abc` gains a seed table of four dead labels and reads the byte before every start:
`goto *((start == 0) ? &&rx_s0 : rx_seed_state[rx_byte_class[subject[start - 1]]]);`. Cause: atom 0 now means "no character", and `pcrec_dfa_needs_seed` (dfa.c:4571), `pcrec_dfa_gseed_varies` (4609), `pcrec_dfa_boundary_start` (4634)
and `emit_attempt`'s constant targets (emit_dfa.c:17781-17798) read atom 0 as an interior start. RM-2 names two readers of that question; there are at least six.
Tried: on the attempt arm, give the start cells of an atom no byte maps to a byte atom's value. 331 of 334 (byte) and 333 of 336 (utf8) are then identical to T; the three left are `^(?:(?:a|b*?)?)*` and its two siblings (the find-all retry machine).
Fix: "RM-2 answers 'which atoms can stand before an interior start' once, for every reader of `s1u`/`s1g`. U-A's gate: every pattern the table keeps is byte-identical, except the named retry-machine three." Without it design item 8's "generated bytes of the 54" is wrong by about 325.

### FIRSTUNIT-8 CONFIRMED (doc/speed-neutral; RM-2): RM-2 is not a no-mover in general
0 corpus differences, but `^a|(?<!\w)(?<!\W)x` moves with RM-2 alone (`start_max = subject_length` to `0 /* fully ^-anchored */`), and `\Ga|(?<!\w)(?<!\W)x` likewise (to `search_from`): two context sets that cover every byte leave atom 0 without a byte today.
The new bound is right and tighter (toy against libpcre2: 0 different). Fix: "no corpus byte moves; the class that can move is named, with this witness."

### FIRSTUNIT-9 CONFIRMED (speed; U-A/U-B, 'What is deleted'): `pred-memchr`, `mline_find_of` and kit site MLINE still have a reader after U-B
`(?m)^a|\Gb` and `\Ga|(?m)^b` stamp `RX_DFA_SCAN "attempt"`, `RX_DFA_PREFILTER "memchr"` today. The note keeps both on the attempt scan for good (row `gstart`) and deletes the jump they use. The deletion list and "Two of the 36 ... stay" contradict each other.
Fix: "U-B deletes the `line-start` row only; MLINE goes when no `gstart` pattern reads it, or those two lose their jump and the note says so."

### FIRSTUNIT-10 CONFIRMED (speed; U-A; design item 2): U-A cannot hold every line-start pattern with a tree test
32 of the 36 stay byte-identical, so U-A can land with `line-start` on the attempt scan. But `(?:\A|(?<=\n)(?!\z))x` and `(?m)(?:\A|(?<=\n)(?!\z))ERROR$` are in the class only by the finished machine; a tree test for `(?m)^` misses them and U-A moves them before U-B's cure. First one, 293,535 bytes of spec: 295,219 to 456,141 instructions. (The second falls, 260,402 to 178,606.)
Fix: "`line-start` is a property of the machine; before one exists the row covers the `(?m)^` spelling only, and U-A moves these two."

### FIRSTUNIT-11 CONFIRMED (maintenance; RM-1, RM-2, RM-3): no unit names the checks that bind the code it moves
The template asks for them per unit (SKILL.md:101); the note names none. From anchor_map.py and the readers of the names:
- RM-1: S1157 (`pcrec_nfa_has_bot`), S3685 and S4006/S3896 (`island_excls[]`), S4022 (`attempt-look` row), S4530 (`pcrec_select_engine`), S306 and S3032 (the fork's two arms).
- RM-2: S3950, S3951, and the reader census tests/core/start_readers.tsv, which pins each reader's exact member set.
- RM-3: tests/compound/declines.tsv pins the FIRST failing conjunct per pattern (many `A1` rows), and `a1_reads[]` declares A1's reads for the trace build.
- U-A: S1160 anchors on `sd.left_abs = m->reverse ? false : bot_ok;`, S3794 and S4193 on the next lines of `sides_of`, S341 on `clo_walk`: S1160 dies with the flag and needs a successor (the reverse walk must never read `present` as absent). S4413's second edit is inside `start_pinned_assert_routing`, whose other half (a dead seed) stays live, so the function is restated, not deleted.
- U-B: about fifteen MLINE/`pred-memchr` files under tests/memfn and tests/mech.
Fix: that list, one line per unit.

### FIRSTUNIT-12 CONFIRMED (doc; U-A, RM-3): two patterns the note sends to the ordinary scan become splits, K199's witness among them
With A1 asking the property (DFA chosen, floor anchor on some ways, not proven empty) and the feature on, `(?<=key=)[a-z]+[^#]*d(?:$|^)` and `^x|\n(?m:^)a$` are admitted as splits. Answers are right; the K199 witness is linear and cheaper than the plain form (64,800 bytes: 1,404,194 against 2,325,944).
Also 24 of the 36 byte splits change C (their retry machine or a header line the plain compile asked for), so "stay" is again not byte identity. Fix: one sentence in S7 and in (e).

### FIRSTUNIT-13 CONFIRMED (doc/diagnostic; RM-1, S13): S13 is two questions, and moving it in RM-1 is not free
`ix_start_anchor` uses `pcrec_start_anchor_of`, which looks INTO lookaround bodies; `attempt-look` uses `bot_outside_looks`, which does not. Asking both of the one table changes the refusal of
`(*UCP)(?<=^a)b\b` and `(*UCP)(?=^a)a\b` (the anchor is named today, the lookaround after) and starts compiling `(*UCP)(?:^x){0}b\b`, refused today. Emitted C of accepted patterns does not move, so the byte gate cannot see it.
Fix: "RM-1 keeps both walks as they are; S13 moves in U-A, with FIRSTUNIT-5's limit." Otherwise RM-1 carries a piece of the feature.

### Verdict per unit
- RM-1: identical and separable if asked of the NFA and if S13 is left out (1, 2, 3, 13).
- RM-2: identical on the corpus, separable; too narrow for the feature that follows it (7, 8).
- RM-3: not identical as worded; identical-by-design needs the "not proven empty" conjunct and a property that is not about arms (4).
- The feature does NOT only add rows: it needs 5 (island set), 6 (limits), 7 (atom readers). U-A can land with `line-start` still on the attempt scan (10).

## PROBED-AND-HELD
- "Skip atom 0" is wrong, as the note says, and wider than `\Ga`: it moves 147 of 151 differing patterns in byte. `\Ga` gets `start_max = 0` instead of `search_from`; about 30 product lookaheads (`z(?=ab)`, `abc(?=def)`) become the empty matcher.
- `\A\Gx` (and `\G\Ax`) on ROW: the internal error of emit_attempt's agreement assertion, as the note says. With the "atoms a byte maps to" form it compiles and agrees with libpcre2.
- RM-3's loss is real: with the feature and today's A1, all 31 (byte) and 32 (utf8) `^`/`\A` splits vanish silently; the five `\G` ones stay. With the property form all 36 and 37 are splits again.
- Answers of the toy, table in force, islands aside: libpcre2 against every moved and split pattern and every 8th pinned one, from every start: 145 patterns / 287,530 questions (byte), 147 / 289,311 (utf8), 0 different; 13 hand `\G`/`\A`/lookbehind patterns / 24,018, 0 different.
- Table placement: pinned stay on one attempt, `\G` ones (27) and the not-attempt ones (351 byte, 348 utf8, refused ones included) are unchanged, moved ones go to the ordinary scan.
- The `start_anchor` fact never says pinned where the NFA holds no anchor (0 of 6,520 x 2), the VM pre-check's collapsed machines included, so asking the tree for `pinned` is safe at the fork.
- "Not deleted" list: none loses its last reader. BOUND row `all` also stays (`\Ga|b`).
- RM-2 as worded ("only atoms a byte maps to", via `catom[]`): 0 decision differences on 6,520 patterns x 2 encodings, both loops; with RM-1 (NFA form) 0 of 876 anchored C files differ.

## End
About 21,200 pcrec compiles used (cap 25,000). Scripts: R/firstunit/s/ (dbg_patch, feat_patch, norm_patch, sweep, orc). Not run: any test suite, so 11's checks are bound by reading, not by a red run. FIRSTUNIT-3 is read, not run.
CRITIC COMPLETE
