# r248 fliprev-design: ready4 findings

## Findings

### READY4-1 CONFIRMED (text grep) — doc/design; effort S; blast: the unit table, 2d, unit 4, sabotage tags. Sentences that break under R-b
The fact lands in unit 4 under R-b; these rev 2.2 sentences still put it in 2d. Each needs moving or rewording:
- Design summary item 117: "(the description's per-kind rule and the lookbehind-descriptions fact, D168 add. 5)" as 2d's content.
- STATUS item (5) (line 33): "the sites 2d touches are desc.c ..., req.c's description writes ..., and one NEW derivation owner under src/facts/ with its facts.def row". The owner file and its row are unit 4's.
- H1 "ITS READERS" (line 305): "Until unit 4 its readers are the listing and the listing's fixture check (2d)". This is moot: it lands with LC.
- H6 table (line 575): "arch RM-7 as revised (2d: ...; the lookbehind-descriptions fact) ... refactor, no-mover (2d's new fact moves no emitted byte; its one listing row is named)". 2d becomes a plain no-mover with no listing row. Unit 4's row (LC) gains the fact.
- Census table row 2d (line 709): the size cell ("one new owner file; a PF_FACT row with its accessor, renderer and empty value; a facts_listing hunk; a fixture check; five sabotage rows") and the gate cell ("the facts stream identical but for the one new row (named)"). Under R-b, 2d is the rule plus the alphabet plus `pdrule-split-as-copies`, and its gate is facts identical with NO filter.
- Small refactors intro (line 726): "arch RM-7 (rev 2.2: ... a byte-identical refactor plus a new fact that moves no emitted byte)".
- 2d (ii) as a whole (lines 788-799), including "Why it lands in 2d ... RULING-5's rule ... would put it in unit 4 instead, reported to the manager" (now ruled). Also the `--emit-facts` row and facts_listing hunk, the GATE's "once the new row is filtered", the restore-arm "but the new row", and CHECKS THAT BIND's [facts-complete]/[facts-include] new-owner clauses and "a nested-lookbehind depth row for the new walk". All of these move to unit 4. The fixture check moves with them. Of the five NEW SABOTAGE ROWS, four `lbdesc-*` rows move. `pdrule-split-as-copies` stays in 2d with ONE reader (READY4-12).
- Units list item 2 (lines 842-843): "2d ... and the lookbehind-descriptions fact".
- Units list item 4 (lines 851, 857, 865-867): "2d's fact", "2d's lookbehind-descriptions fact", "2d's fact needs no `_stated` accessor". These become "this unit's fact" (the consumed positions still read "2d's desc.c rule", correctly).
- "What is deleted"/Prevented (line 895): "2d lifts it into desc.c before its second walker exists". The second walker (the fact's) now arrives at unit 4. The sentence holds only if it says so.
- Verification list item 3 (line 1085): "2d (its new fact) and (b)1 move the `--emit-facts` listing". Only (b)1 moves it now.
- Sabotage rows heading "[2d]" (line 975): "Each detector is 2d's fixture check ... each row also reaches LC at unit 4". These become [(b)1] rows, detector = unit 4's fixture check.
Fix: one pass moving each clause. None changes an answer.

### READY4-2 CONFIRMED (bucket read) — answer-witness defect; effort S; blast: `lbdesc-first-group-only` at unit 4. Its unit-4 witness is a GAP entry, so (b)1 never states LC for it
"Sabotage rows" [2d] `lbdesc-first-group-only`: "at unit 4, `(?<=ab|xyz)c?d` from T-WIN". Entry `d`, K 1 (`bash $R/kit/ff.sh '(?<=ab|xyz)c?d'`: req_byte=100, RX_REQ_HANDOFF="1"). `c?` is a bounded variable-width piece that moves the lookbehind's bytes relative to p. That is the GAP bucket (iii) of "LC IS NOT STATED", and (b)1 does not state it. So under R-b (fact and LC both at unit 4) the planted first-group-only fact reaches no stated LC and the answer witness cannot red. It is a (b)2 witness. (The same was already true under rev 2.2's "at unit 4".)
Replacement (gap-free, CONFIRMED): `(?<=ab|xyz)c` on "xyzc" (libpcre2 3 4). Command: `cmp.sh $R/ready4/w/A '(?<=ab|xyz)c' sA 0` gave SAME vs libpcre2 on "xyzc abc xbc ac" (3 4; 7 8). Splicing the first-group-only LC `['b','a']` gave `7 8` only: "3 4" lost, RED. The control splice with the true union `['bz','ay']` gave `3 4; 7 8` (0 diffs). Keep `(?<=ab|xyz)c?d` as this row's (b)2 witness.

### READY4-3 CONFIRMED — answer-witness defect; effort S; blast: `lbdesc-ctx-next-as-prev` at unit 4. Its witness has no PRE site, so LC is never stated on it
`(?=[ab])bd` on "bd": `ff.sh` gives RX_DFA_PREFILTER="none" and RX_REQ_HANDOFF="none" (RX_REQ_RUN="6264@0", the DFA start scan covers it). `splice.py` finds no site ("no reqrun site"). The same holds for `(?=[ab])bdx`, `(?=[ab])bd\d`, `.(?=[ab])bd`, `x(?=[ab])bd`, `[xy](?=[ab])bd` and `(?<=q)(?=[ab])bd`: none has a PRE site. LC is stated only on PRE entries, so the planted misread can never red this witness.
Replacement (CONFIRMED): `(?=[ab])bd|q(?=[ab])bd` on "bd" (libpcre2 0 2). It has RX_REQ_RUN="6264@0", HANDOFF 1, PREFILTER handoff, and is gap-free. True LC: branch 1 constrains nothing at -1, so it is EMPTY. Misread NEXT-as-PREV: branch 1 gives (-1 {a,b}), branch 2's meet q∩{a,b} is empty and dropped, so LC = (-1 {a,b}). Pool "bd qbd": unspliced SAME (0 2; 3 6). Spliced `['ab']`: both matches lost, RED.

### READY4-4 CONFIRMED (code + fixture) — answer (at unit 4) / test coverage; effort S; blast: the fact's A_CTX selection. `(?m)^` and `\b` are not pinned out
The fact's INPUTS/OUTPUT say "a one-character `A_CTX` PREV". The walk's own selection is EXACT equality, `a->u.ctx.fn == CTXFN_NEXT || a->u.ctx.fn == CTXFN_PREV` (src/facts/req.c:1383). `rb_ctx_item` then treats every non-NEXT row as PREV (req.c:1473). Two src/core/ctxfn.def rows also read prev membership, so a builder testing "reads the previous character" (or `VMSIDE`) would list them:
- MLINE_BOL (`(?m)^`, set {\n}, absent prev passes);
- BOUNDARY/NONBOUNDARY (`\b`, `\B`).
The fixtures pin out NOT_PREV (`(?<!x)(?<=ab)d`) and NEXT (`(?=[ab])c`), and nothing else. A listed `(?m)^` gives LC (-1 {\n}) and rejects a line at offset 0. That is an answer loss at unit 4.
Witness CONFIRMED: `(?m)^cd` on "cd\ncd". Unspliced SAME (0 2; 3 5). Spliced `['\n']`: `3 5` only, "0 2" lost, RED. (`(?m)^c` has a memchr PRE site the kit's splice regex does not match. `(?m)^cd` has HANDOFF 0.)
Fix: state "fn == the PREV row exactly". Add fixtures `(?m)^c` (no item) and `\bc` (no item). Optionally add a sabotage row `lbdesc-mline-as-prev` with this witness.

### READY4-5 CONFIRMED (code read) — doc/spec (D80); effort S; blast: facts_listing §4.1.2 hunk and every fixture value. "req_pieces' piece spelling, §4.1.2¶8c" does not spell this fact
Read against src/facts/facts.c:1003-1027 (the req_pieces renderer) and facts_listing.md §4.1.2¶8c:
(a) ¶8c and the renderer write `none` (`decline:one-group`) where there is ONE group (`if (d->ng < 2) return "none"`). The fixtures need one group spelled (`2:[97][98]`, `1:[97,98]`). The text must say the GROUP spelling (`W:`/`W@o:` plus bracketed lists) is reused, not ¶8c's value rule.
(b) The fact is a LIST of items "keyed by its node". There is no item separator (`|` is already the group separator) and no key spelling. `(?<=(?<=a)b)c`'s value cannot be written from the text.
(c) The OUTPUT carries each group's `exact` bit, and LC's EXACTNESS reads it. The ¶8c spelling has no exact mark, so the listing hides it and no fixture or sabotage row can see a wrong exact bit. Example: `(?<=ab|cd)x` hull-merges to one group, not exact.
(d) "NONE with its reason" per item: a row has one `why` column. The per-item reason needs a value spelling (e.g. `none:not-fixed-width`), as does the whole-row value and why when there is no item (`(?<!ab)c`).
(e) "tree order" is undefined. The fixture `(?<=(?<=a)b)c` = (`1:[98]`, `1:[97]`) is PRE-order (outer first). A bottom-up walk records the inner body first (post-order). Say pre-order.
(f) Fixture `(?<=ab(?:c|de))x` is given as "`3:` and `4:`", not a value. Hand-derived from the text: `3:[97][98][99]|4:[97][98][100][101]`. This equals today's req_pieces of the body compiled plainly (`--emit-facts --pattern 'ab(?:c|de)'`). Write it in full (learnings §3: expected values from the text).
Hand-derived and checked against today's req_pieces of the bodies: `(?<=ab|xyz)c` = `2:[97][98]|3:[120][121][122]` (body `ab|xyz` lists exactly that). `(?<=ab)` = `2:[97][98]`. `(?<=[ab])` = `1:[97,98]` both lowerings. `(?=(?<=ab)c)c` = one item `2:[97][98]`. `(?<=(?<=a)b)c` = `1:[98]` then `1:[97]` (pre-order; the inner `(?<=a)` is `zero` in the outer body, ¶8c's "a zero-width item adds no position"). `(?<!ab)c` and `(?=[ab])c` = no item. The values are right; the spelling around them is not specified.

### READY4-6 CONFIRMED (reading) — design/size; effort S (text); blast: unit 4's go and lane sizing. Under R-b unit 4 is L, and its gate loses checks that 2d's gate carried
Row 4's size cell ("M (the derivation, the PF_FACT row, MFPRES append, check 7, fixtures, the `--harness=` lever, .rxt rows)") now also carries rev 2.2's 2d (ii), itself sized as part of an M. That adds:
- a new owner file with an iterative-spine walk (A_CTX PREV, nesting, bounds);
- the second PF_FACT row with its record field, empty value, renderer and derive arm;
- a second facts_listing §4.1.2 paragraph;
- the fixture check (~10 patterns, a new script under tests/lookaround/);
- four `lbdesc-*` rows plus the pdrule fact-side witness;
- the limits text (READY4-8).
Add LC's own alignment derivation and 8 (b)1 rows, and the unit is past ~300 lines: L.
It is still SEPARABLE. It needs 2d's desc.c rule landed first, which the order already gives. Recommend two commits inside unit 4, fact plus its fixture check first and then LC, so a wrong description reds at its own check before any LC answer (the property rev 2.2 used to justify landing in 2d).
GATE: row 4 says "answer identity; the verdict table". 2d's gate carried three things that now must ride unit 4:
(1) the facts stream identical once BOTH new rows (the fact's and LC's) are filtered. This is the detector that LC's `_stated` reads moved no `used` cell of `req_whole_run`/`req_set`/`req_set_maxoff`, and no other walk output;
(2) `--emit-facts` under every restore arm (src/facts/walk_arms.def: empty zero rep tie alt look) identical but the two rows;
(3) the fact's value identical under `-fno-req-byte`/`-fno-req-run`/`-fno-req-run-fold`.
Add the filter by name to unit 4's gate command, and add the [DD-10] nested-lookbehind depth row (test-stackdepth is in `make test`, Makefile:475; it reaches the new walk only where LC or `--emit-facts` asks it).

### READY4-7 SUSPECTED (code read; fact not built) — doc; effort S; blast: the "both lowerings state one value" sentence and any no-ctx-node fixture under utf8
H1 (2) OUTPUT: "A one-byte `A_CTX` PREV is one width-1 group ... so both lowerings of a one-character lookbehind state one value (`--harness=no-ctx-node` lists the same row)". src/parse/ctxnode.c forms A_CTX with no encoding condition (no onebyte/max_cp test in it; the set is code points, internal.h:1272-1275). The fact's own rule gives `none` when the set leaves the one-byte repertoire, mirroring rb_ctx_item's `hi > onebyte_max` return. So under `-e utf8`, `(?<=é)c` lists `none` with the context node but `2:[195][169]` (the body's UTF-8 bytes via desc.c) under `--harness=no-ctx-node`. Both are sound; they are not "the same row".
Confirm at the build: `build/pcrec-harness --features all -e utf8 [--harness=no-ctx-node] --emit-facts --pattern '(?<=é)c'`. Fix: qualify the sentence as "where the set is within the one-byte repertoire", or keep the claim and describe the set's UTF-8 form (more code).

### READY4-8 CONFIRMED (code read) — doc/spec (D80); effort S; blast: `--list-limits` bytes. Reusing two limits adds an undeclared reader to text that `--list-limits` prints
H1 (2) INPUTS reuses `PCREC_MAX_REQ_PIECES` and `PCREC_MAX_REQ_RUN_SCAN` ("so no new limit"). The limits.def:410 description of RUN_SCAN enumerates its readers ("A SECOND READER, in another unit ...: the alternation owner ... Not separately measured"), and `build/pcrec --list-limits` prints that description (line 91 of its output). The new fact is a third reader, so either the text goes stale or `--list-limits` bytes move. The subject books neither, although it says for LC's cap that "no `--list-limits` byte moves". Fix: book the limits.def description hunk (both rows) in unit 4 and say that `--list-limits` moves, or rule that the reader list is not kept.

### READY4-9 CONFIRMED (reading) — design/doc; effort S; blast: the alignment cap's count and C-b1's count distribution. LC's inputs cannot yield the count the text defines
H1 THE BOUNDS: "a lookbehind's ALTERNATIVES each count, even where two of one width would hull-merge in desc.c", with the worked example `(?<=a)[bc]?dx?(?<=bd|cdx|ad)` = 1 x 2 x 2 x 3 = 12. Under rev 2.2, LC's only source for a lookbehind is the fact, whose groups are ALREADY hull-merged (`bd`/`ad` become one group `2:[97,98][100]`). So LC sees 2 groups, and its count is 1 x 2 x 2 x 2 = 8, not 12. "Each lookbehind's sets from 2d's fact" (unit 4) excludes reading the alternatives.
Per-alternative versus per-group alignments also differ in precision. For example, `b(?<=ab|cd)z` gives per-alternative (-1 b, -2 a) EXACT but per-group (-1 b, -2 {a,c}) HULL. This is sound, only weaker.
Fix: state that the count and the alignments are per GROUP (and recount the example), or give LC the alternative count from the IR.

### READY4-10 CONFIRMED — nit (pre-existing text, rev 2.1); effort S; blast: the [facts-include] check. LC's row names a directory as owner
Units item 4: "owner src/facts". run_facts_checks.sh takes field 6 as a file and runs `[ -f "$TREE/$f" ] || bad "facts.def names owner '$f', which does not exist"`, which would red. Name the file. Under R-a it is a src/facts owner, plausibly the new fact's own owner file or req.c.

### READY4-11 CONFIRMED — test coverage; effort S; blast: `pdrule-split-as-copies` under R-b. The row has one reader at 2d; its fact-side witness lands at unit 4
Under R-b the row's second reader (the fact) does not exist at 2d. So at 2d the row is detected only by the walk's `x(?:ab){1,2}y` (`decline:not-fixed-width`), and its "TWO readers" claim moves to unit 4.
The concrete fact-side pattern "fixed at the build from the lookbehind forms pcrec accepts" can be fixed now: `(?<=ab{1,2})c`, which pcrec accepts. `cmp.sh` on "abc abbc" gives SAME (2 3; 7 8). Its fact is `none` (A_REP rmin != rmax). With the m-copies plant it becomes `2:[97][98]`.
Unit-4 answer witness CONFIRMED: the planted LC `['b','a']` spliced gives `2 3` only, so "abbc" (7 8) is lost, RED.

## PROBED-AND-HELD
- PF_FACT row as written (epoch 2, PF_CORE, deny 0, xdeny 0, new owner, depends ""). It fits facts.def:17-20's definitions (PF_CORE = "a walk of the sealed IR, reading no prior and no other fact's choice"). `depends` is documentation only: no check or code reads it (grep). `have`/`used` are uint32 (facts.h:587-588). There are 21 rows, so 23 after the fact and LC, and the masks fit.
- `used no`: pf_enter sets `used` only when `pass` (facts.c:176). pf_derive's asks are `pf_ask(cx, f, false)` (e.g. :414-:431). `--emit-facts` forces unasked facts through `pcrec_facts_force_all` → `pf_ask(cx, f, false)` (facts.c:775-792). So the fact reads `used no` with no `_stated` accessor, and LC's `_stated` (a non-pass read like `pcrec_fact_req_set_stated`, facts.h:734) keeps LC `used no`. HELD.
- run_facts_checks.sh in the head, against the new row as written: [facts-include]/[facts-link] (checks 1-2) take the owner list = `ls src/facts/*.c` minus CARVE plus field 6. A new src/facts file is an owner either way and must include facts_derive.h. desc.c stays carve-out: it gains definitions (the alphabet, the rule) but references no owner symbol, and check 2 polices only non-owners referencing owner-private symbols. Check 3 [facts-complete] needs only the renderer arm (switches without `default:` force it). Check 4 [facts-why] stays green with deny 0: `deny:<flag>` never appears on the row. Check 5 is stamps only, and check 6 is CLI. Sections 7-9, [facts-arm], [facts-rep], [facts-look], [facts-tie] and [facts-ahead] select rows BY FACT NAME, so a new row moves none. Result: NO check goes red from the lbdesc row as written. LC's "owner src/facts" does (READY4-10).
- Value identical under -fno-req-byte/-fno-req-run/-fno-req-run-fold and every restore arm. These are read only in `pf_derive_req_walk` (ReqWalkParams) and `pf_enter`'s deny for rows whose deny cell is non-zero. walk_arms.def's six arms map only to req_* fact bits. The fact reads none of them, so it holds by construction (tuning.md "Facts emptied" unaffected).
- A_CTX PREV via the descriptor: consistent with src/facts/CLAUDE.md:7 (carve-out (d), the descriptor resolved in pf_derive and handed in, as PF_END_WINDOW/PF_LAND_CHAR do). HELD, with READY4-4 and READY4-7 on what "PREV" selects.
- Bounds: desc.h:34-36 and facts.h:184-187 — `max_pos` keeps the LAST positions, "a suffix of a piece is still a piece", and a truncated group is never exact. LC reads -1..-8 (MF_MAX_BACK) nearest the cursor, which is within 32. PD_OVER over 10 groups gives NONE (constrains nothing, sound). This is what LC needs; the only cost is HULL marks on >32-byte lookbehind bodies.
- Depth: limits.md §3.10¶1/¶3 (no stack per CAT/ALT element, 0.75 KB/level for nested lookarounds). "Spines iterative, pointer-only frames" matches the [DD-10] shape, and test-stackdepth runs in `make test`. HELD as a claim; the reach caveat is in READY4-6.
- `(?=[ab])c` (a never-matching pattern): its A_CTX NEXT node is still in the E2 tree. `req_whole_run` lists `dead` (the walk saw the node), so the fixture reaches the `lbdesc-ctx-next-as-prev` site.
- Unit-4 witness of `lbdesc-negative-listed`: `(?<=ab)d|(?<!x)yd` on "yd". Unspliced SAME (0 2). Planted "negative listed" LC `['by','ax']` spliced: no output, RED. HELD.
- `lbdesc-nested-skipped` being REACH-only at unit 4 for answers is correct: a missing item constrains nothing.
- Every subject fixture value hand-derived (READY4-5's list): 9 patterns, values right, spelling gaps aside.
- Counts: about 75 compiles (≈50 facts listings, 14 cmp/pc builds, 9 splice relinks), under the 150 cap. The splice pool was 8 subject strings, max length 15, minimum witness length 2 ("yd", "bd", "cd").

## End
VERDICT unit 4 (under R-b): READY WITH LISTED TEXT FIXES. These are READY4-1 (move 2d's fact clauses), READY4-2/-3 (replace two answer witnesses that cannot red), READY4-4 (pin the A_CTX row; add `(?m)^`/`\b` fixtures), READY4-5 (value spelling), READY4-6 (size L, two commits, the filtered facts-stream gate), READY4-8 (limits text), READY4-9 (count per group) and READY4-10/-11. No answer defect in the fact's specification itself.
CRITIC COMPLETE ready4
