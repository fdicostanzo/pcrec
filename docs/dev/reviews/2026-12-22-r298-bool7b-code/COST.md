# Critic COST, round bool7b-code (r298)

## Findings
### COST-1 CONFIRMED: the anchor resolver visits every code point of a class that has no newline, 10M instructions per `.` under utf8 (severity: speed; effort: S; blast radius: every `&` program under `-e utf8`; src/opt/span.c:264-275)
`edge_class` stops only when BOTH the newline and the other bit are set. The comment at :270 ("A range of more than 256 characters holds one that is no newline") gives the OTHER bit but not the stop: `.` and `[^\n]` never hold a newline, so the inner loop runs 0xB..0x10FFFF, 1,114,000 steps per node. It runs for every class of the program, inside an operand or not, with or without an anchor to settle, and again on every attempt of the size ladder once U7d lets programs through.
Input: `a&` then n dots, utf8, `all,bool-ops`. Command: `R/kit.sh run -- R/COST/grow.py utf8_dot,utf8_dot_outside,utf8_negcls,byte_dot subject`.
Observed (user instructions): n=250 2,553M; 500 5,061M; 1000 10,076M (0.63 s user for a 1,002-byte pattern); the same for `....(?:a&b)` and `[^\n]`. Under byte 8,000 dots cost 100M in all, 44M of it process start. Expected: a constant per range.
Smallest fix: per range, ask the newline set for code points below 256 only, and OR in OTHER when `iv.hi > 255`; i.e. bound the loop by `min(iv.hi, 255)`. One site. The lane's own linearity test (resolver_check.c) uses byte trees, so it cannot see this; add a utf8 `.` cell with an instruction or step bound. FIX CHECKED (COST/span_fix.c linked over the library): 250/500/1000 dots cost 46.3M/48.0M/51.4M, i.e. process start plus noise.


### COST-2 CONFIRMED: flattening keeps one copied filter array per nesting level (severity: size; effort: S; blast radius: nested positive chains only; src/parse/mod_boolops.c:118-147, called :157)
`pcrec_bool_finish` flattens innermost first, so level k copies every filter of levels below it into a new arena array, and none is freed: levels x filters x 24 bytes. The depth cap (250) keeps it linear in the length, with a factor of up to 240.
Input: `(?:a&` 240 deep around `b&b&..` (n operands). Command: `R/COST/more.py flat_tail_big subject,base`, `R/COST/advice.py flat_tail_1M,flat_tail_1M_ctl subject`.
Observed peak memory: n=25,000 (51 KB of text) 153 MB; 100,000 (201 KB) 578 MB; 400,000 (801 KB) 2,276 MB. The same operands un-nested: 87 MB at 800 KB. BASE reads the 201 KB text as plain characters in 74 MB. Time stays small (0.37 s user). Row 15 (the size refusals) runs later and cannot bound it.
Smallest fix: flatten from the outside in. Each OUTERMOST chain collects its final list once, descending through `chain_slot` recursively (depth is capped), and the inner nodes are only marked gone. One site; a copy per filter instead of per level.

### COST-3 CONFIRMED: with the package on, a plain 250-level nest needs 32 KB more stack, and a promise of limits.md fails (severity: doc; effort: S; blast radius: callers on 128 KB threads who enable `bool-ops`; src/parse/parse.c `p_and`, docs/spec/limits.md 3.10 p4)
With the package on, `p_and`'s loop is a frame of 128 bytes per group level between `p_alt` and `p_cat`. limits.md 3.10p4 promises "the full 250 levels of plain groups" on musl's default 128 KB thread.
Command: `R/COST/drv_subject 131072 R/COST/pl.pat FEATURES` (250 `(`, `a`, 250 `)`; no `&`). Observed: `all` rc 0, 120,072 bytes; `all,bool-ops` SIGSEGV (152,200 bytes needed). `(?i:` nests go from 212,216 to 244,344. The stated 432 KB budget still holds: the worst families are not parse-bound (314 KB to 319 KB).
With the package OFF the stack is identical to BASE on 11 families at depths 250 and 251.
Smallest fix: one clause in 3.10p4 ("with module `bool-ops` on, plain groups cost 128 bytes more per level") or the chain loop moved to a noinline helper entered only once an operator was seen. tests/growth/depth_families.tsv has no row with the package on (0 of its rows holds an `&`): U7d, where `&` nests reach the later passes, needs one. On R/open, `&` nests used at most 313,504 bytes.

### COST-4 CONFIRMED: `def_of` scans every definition for every group, and copies callout.c's `co_wrap` (severity: maintenance; effort: S; blast radius: `.rxt` programs with an `&`; src/opt/span.c:96-102, src/opt/callout.c:752)
`def_of` runs once per capture group numbered above the pattern's own, over all `ndefwraps`: groups x definitions. The file header's "Three walks, each linear in the tree" is false for it (and for COST-1). It is the same loop as `co_wrap` plus an early test; 2 copies in the tree (`grep -rn "defwraps\[i\].no == no" src`).
It does not matter today: at 1,000 definitions of 32 groups the whole compile costs 133,348M instructions and about 33M separate it from 1,000 definitions of 1 group. The rest is the cubic call graph (K164), the same on BASE.
Smallest fix: one shared `pcrec_defwrap_of(cx, no)`; binary search if `no` ascends in `defwraps` (I did not check that it does), or a by-number array as `w->group` already is. Trigger for the second half: K164's fix.

### COST-5 CONFIRMED: four more hand-written doubling arrays, and [ARENA-REGROW]'s first half is ready (severity: maintenance; effort: S; no bytes; src/opt/span.c:83 and :150, src/parse/mod_boolops.c:56 and :90)
`note_call`, `frame_call`, `pcrec_bool_add` and `collect` each write out "double, allocate, copy". By grep of the doubling expression, src/ goes from 57 sites to 61. Plan row [ARENA-REGROW] says its allocation half (one `pcrec_arena_regrow` in core) "is ready now". Its second half, a shared walk stack, waits for a fourth member; `never_written_out`'s explicit stack is a candidate, though it is a fixed array sized by the group count, so I read that trigger as not fired.
Smallest fix: add the helper with these four as its first users, or answer the row in the design's register paragraph. The 57 others move when touched.

### COST-6 CONFIRMED: register answers are missing for rows whose event fired (severity: doc; effort: S; docs/design/checkers/span_row.md)
The paragraph answers rows 5, 4 and 23 only.
- Row 19 ("the next new declared table"): fired by `span_refusals[]` and in fact TAKEN (`PCREC_FIRST_ROW_OR_NONE`, src/opt/select_engine.c). Not recorded.
- Row 46 ("the next new declared table (= row 19's event)"): fired. Its takers are kit tables, so NOT TAKEN looks right, but earlier tables each recorded that answer.
- Row 3 (refusal table): its event, a new force flag, did not fire. Yet this change adds two declared refusal tables (`tree_rows`, `span_refusals`), the shape row 3 wants for `prefilter_decision`. One line pointing row 3 at `span_refusals` as the pattern to copy is worth having.
- Row 54: not fired. `forces_span` records no value; it reads `cx->span`.
- Row 55: not fired (its event is [GROUP-DEMAND]). `w->group[]` and `w->spanned[]` are two more private per-group arrays for its list.
- Rows 4 and 23 declined: the reason holds; no width rule or run builder was added.
Smallest fix: extend that paragraph and row 3/55's cells.

### COST-7 CONFIRMED: two spine walks written by hand where `PCREC_SPINE_EACH` fits (severity: maintenance, nit; effort: S; src/opt/span.c:131-136 and :389-393)
coding.md 2.4: "use it rather than a hand-written `for (; a->k == A_CAT; a = a->l)` and its separate head step". `check`'s CAT/ALT arm and `resolve`'s ALT arm visit elements right to left, head last, with no need of the prefix: exactly the macro. `summarise_spine` and `resolve`'s CAT arm need the prefix node and are rightly by hand.
The recursions as such are justified against `pcrec_ast_visit`: `check` threads a place and a definition, `summarise` is bottom-up, `resolve` rewrites. `never_written_out`, `collect` and `sr_atomic` do use the shared visit.

### General form and unlocks (proposals, no defect)
- `edge_*` is a small summary of a node's language over {empty, one newline, other}. widths.c `em_set` is a near relation (anchor facts over a spine). Merge trigger: a third reader, for instance the partial-anchor unit.
- atomic.c's whole-tree questions (`pcrec_has_atomic`, `_lookaround`, `_collapsible_rep`, `_bref`, `_linked_call`, `_call`, `pcrec_ast_stamped_by`) each took the same five-line `A_BOOL` arm. One `pcrec_ast_any(root, pred, ud)`, the shared visit with an early stop, would make the next kind one arm. Trigger: the next new kind, or L1-X1's sweep reaching atomic.c.

## PROBED-AND-HELD
All growth runs: 8 MB painted thread, `perf stat` user instructions, peak RSS (scripts in R/COST). About 44M instructions of each figure is process start and stack paint, so small ratios understate; the increments were read too.
- Linear in length, 3 sizes each: `a&a..` and `a&~b..` to 16,000 operands (75M), `a&(?:~b&~b..)`, 8,000 `&(?:a&b)`, filters of 32,000 characters with and without `^ $` (98M), a filter of 16,000 alternatives (115M), 16,000 alternatives `a&b` (129M), 8,000 `(?:a&b)` in a row, `^` under 200 nested `*` with 4,000 characters inside or 80 `b?` per level, 4,000 `&b` in one lookbehind, 2,000 lookbehinds holding an `&`, 8,000 byte dots (100M). BASE spends 11,000M to 43,000M on several of the same texts as plain characters.
- Class range lists: 8,000 ranges under utf8 grow x2.75 on the last doubling, on BASE too (its increment is as steep). The parser's own set building; `edge_class` adds 257 steps per range at most once COST-1 is fixed.
- Row 4 and its advice: 2,000 groups with 2,001 calls 51M; a chain of 2,000 groups each calling the last 51M; one group calling 4,000 groups 59M. Worst shape found, 200 nested groups each called, around n calls: 86M, 126M, 207M, 368M and 40 MB at n=16,000 (97 KB). That is 200 x n, bounded by the depth cap, on a refusal only: not worth a fix.
- Many definitions, each called once: cubic and up to 12.8 GB at 1,000 definitions, the SAME on BASE within 0.01% without an `&`: K164, not this change.
- Recursion depth: every new recursion descends group nesting only; stacked quantifiers are refused by the parser. No crash at depth 250 on the 8 MB thread, on SUBJECT or on R/open.
- Package OFF, `all`, BASE against SUBJECT: 6 everyday patterns differ by 405 to 2,337 instructions of 12M to 106M (under 0.02%); 3,000 words +0.28M of 60.1M (0.5%); 100,000 `a` +12.5M of 126,515M; 40,000 characters `&~&~..` +5.8M of 52,440M (0.01%). `sizeof(Ast)` 96 on both. Peak memory of the 100,000-character literal 190.1 MB against 189.8 MB. Stack identical.
- R/open (what follows engine selection): chain, filter_cat, filter_alt, alt_of_bool, cat_of_bool stay at or under x2 per doubling. `(?:a&b)` x 8,000 ends in "internal error: no engine can compile this pattern": the size half of the span row, which the design gives to U7d; not a finding here, but U7d's limit tests should include it.
- Not run: a full utf8 pass over all families (only the class ones), and nothing on the Mac.

## End
CRITIC COMPLETE
