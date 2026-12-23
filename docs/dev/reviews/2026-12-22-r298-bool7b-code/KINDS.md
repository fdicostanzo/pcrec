# Critic KINDS, round bool7b-code (r298)

## Findings

### KINDS-1 CONFIRMED: the derivation leaves `Ctx.span` naming a node that is not in the derived tree, also when no `&` is left (severity: design; effort: S; blast radius: every U7c/U7d reader of `Ctx.span` in a compound's later part; src/opt/derive.c:315 and :448ff, src/opt/span.c:210)
- Input: the design's own witness `^x|(?:^a&.)b$`, and `^(?:a&.)|b$`.
- Command: `R/kit.sh unit subject R/KINDS/hook.c` (same lines with `open`). It calls `pcrec_derive_split_q` at the driver's derivation hook and looks for `cx->span` by `pcrec_ast_visit` before and after.
- Observed:
  - `^x|(?:^a&.)b$`: before, 1 `&`, span in tree; after, 1 `&`, `Ctx.span` set, NOT in tree. `with_child` copied the A_BOOL. `q_cat` always rebuilds, so any left operand of two or more items is copied, with no anchor to kill.
  - `^(?:a&.)|b$` and `^a(?:b&.)|b$`: after, 0 `&` in the tree, `Ctx.span` still set, `nbools` 1.
- Expected: internal.h's own comment on `Ctx.span`: "the attempt's earliest A_BOOL by pattern offset, NULL when the tree has none". span_row.md "Record" makes it the one record every later question asks.
- Why it matters later: nothing shows today, since row 14 refuses the whole program first. From U7d the later part of `^(?:a&.)|b$` is plain `b$`, but it answers "there is an `&`": DFA forced, and the lookaround budget and its fallback off (the two accessors of span_row.md, "Tree", item 4). An entry or assertion keyed on `cx->span` (rather than on the A_BOOL the NFA build meets) would name the discarded copy; both copies share `u.span`, so only the filters of the discarded node get lowered.
- Smallest fix: at the end of `pcrec_derive_split_q`, set `cx->span` to the earliest A_BOOL of `r.a` or NULL (one `pcrec_ast_visit`). Move `nbools` with it, or compile.c:3399 turns a pruned part into an internal error while row 14 stands. Sibling sites: none. I read the A_BOOL arm of every tree-rewriting pass after the hook (altcls.c:177, atomic.c:547, lower_enc.c:527/603/661, revdet.c:470): each edits in place, stops at the node, or refuses. tests/bool_ops/resolver_check.c's derived case renders the tree only and returns the un-derived root, so it cannot see this.

### KINDS-2 CONFIRMED: `landmark_ctx` marks a left operand's position EXACT when the filter removes some of its characters (severity: doc/design; effort: S; blast radius: `ctx_exact` handed to the kit; src/facts/landctx.c:794)
- Input: `(?:[ab]&~b)X\d+`
- Command: `R/open/build/pcrec -p rx --features all,bool-ops --emit-facts --pattern '(?:[ab]&~b)X\d+'` (R/KINDS/ex.sh)
- Observed: `landmark_ctx  88=1:[97,98]!;run=empty`. `!` is the exact mark.
- Expected: the only character before `X` is `a` (by hand: `[ab]` less `b`). So `88=1:[97,98]` with no `!`. The set is a correct superset; only the mark is false.
- Why: `lc_desc_of` (landctx.c:146) and desc.c:316 both say an A_BOOL is "never exact" and clear the mark, but the line walk at landctx.c:794 steps through the node and places its pieces with their own marks. Inside an alternation, which goes through `lc_desc`, the mark is right: `(?:(?:[ab]&~b)|c)X\d+` prints none. span_row.md: "exact or whole-language facts always decline".
- Weight: no wrong answer found. The kit carries the bit (memfn/src/presence.c:153) and I found one reader, a trace print (memfn/src/compose.c:1290). The same looseness is older than this change for a lookaround: `(?!b)[ab]X\d+` also prints `[97,98]!`. So the choice is one rule for both.
- Smallest fix: give A_BOOL its own arm there that clears the exact marks of what it pushes (`lc_piece(x, l, depth, lc_desc(x->m, a), &stop)` is the A_ALT arm's spelling, at some loss of context length); or state in the comment that the mark is relative to the text with assertions and filters dropped. Sibling site: 1 of landctx.c's 5 A_BOOL arms.

### KINDS-3 CONFIRMED, masked: derive's keep rule does not see a filter's group (severity: maintenance; effort: S; blast radius: none while rows 4, 10 and 11 stand; src/opt/derive.c:313-318)
- Input: `^(?:a&(b))|c\1$`. Command: as KINDS-1.
- Observed: "internal error: derive: kept group 1 was deleted (compound.md §E.3 G5)". With the group in the LEFT operand (`^(?:(?<n>a)&.)|c\k<n>$`) the arm is kept and counted.
- Expected: the same treatment for both. `qf_walk` and `qp_walk` visit the filters, `q_rewrite` returns `b.keeps` from the left operand only. The comment ("a filter has nothing to kill") is right about killing and silent about keeping.
- Reach: my unit calls the derivation directly. In the product a later part is derived only after the plain program compiled, and a backreference or call beside `&` is refused first, so a user cannot get this message today.
- Smallest fix: OR in "a kept group stands in a filter", or add to the comment that rows 4 and 10 make it unreachable. Sibling sites: 0.


## PROBED-AND-HELD


Expected answers: by hand for the small cases; for the random run by an own matcher in python (R/KINDS/fuzz.py: every stretch of the left operand, kept if each filter matches the whole stretch, operands' anchors read on the stretch). It lists every possible match, not only the preferred one, which is what a necessary-condition fact must cover.

- **Random programs: 700 through R/open, 350 of them also through SUBJECT**, one in four utf8, `--no-captures --emit-facts`. No crash, no "internal error", no return code but 0 and 1; SUBJECT compiled none. Open: 638 compiled, 62 refused (all "(?=...)" or "(?!...) needs the VM engine"). On 25,072 true matches over 71 subjects (403 programs had one), `nullable`, `reports_empty`, `width`, `req_set`, `start_set` and `never_matches` were never contradicted. Not covered by it: emitted C was not run, and `end_window`, `req_pieces`, `landmark_ctx` were not compared.
- **Negation.** `&` inside each of the four lookarounds is refused (row 10) in both trees, so no superset fact is used under a negated lookaround today. In nfa.c a lookaround is erased whole.
- **Atomic groups.** `(?>a+)(?:a&a)b`, `(?:(?>a+)&.*)b`, `(?>a&b)c`, `(?>(?:a&.)+)c`: the cut survives the discharge and is refused (row 9). The control `(?>a+)b` is discharged.
- **`land_char`** says "one-char" for `a&~a` and `[ab]&~b` in R/open. Not a finding: it is read off the NFA, and kset.c treats an N_CHK as an assertion, so U7c's nodes make it decline. It holds only if U7c emits the pair as N_CHK.
- **By reading, no run:** possessify (gk_row declines; follow is "all, may end, may fail" at a TEST), altnf (same-width rows and duplicate drop stay sound under TEST; two A_BOOL never compare equal), altcls (stops at the node), revdet (declines), mrl and widths (bounds), startset, startanch, endwin (no anchor is left in an operand), req (necessary only), groups and the live mask (every operand), callgraph wedges, mod_lookaround's walks, lower_enc (filters lowered once, in place), lmwalk (declines through `erased`), select_engine's bot walk, emit_vm (loud arms).
- **`Ctx.span` / `nbools` across retries:** the driver zeroes its Ctx on every attempt and parses again, so neither survives a retry. By reading.
- **`{0}` and DEFINE:** `(?:a&b){0}`, `(?:a&b){0}c`, `(?(DEFINE)(?<x>a&b))c` get row 14 in SUBJECT and compile in R/open. The record is set although the machine will hold no `&`: a U7c check of "span set, so the machine has a span entry" would be wrong on them.
- **Not examined closely:** the four A_BOOL arms of src/opt/callout.c, src/parse/rxt_compose.c, src/parse/definitions.c, src/opt/dfamemo.c.
- Compiles used: about 1,200 of 2,500. No denylisted file was opened.

## End

CRITIC COMPLETE

