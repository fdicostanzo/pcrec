# rules: critic round u7span2 (r270)

## Status by id

F1 FIXED : `$`/`\Z` before a possible newline is refused by name (row 7), and "never" is only given when no path is empty or one newline; 0 wrong of about 389,000 of my cases. The refusal is wider than needed (RULES-4) and its advice never works (RULES-5). pcrec has no other newline convention today (`(*CRLF)`, `(*ANYCRLF)`, `(*LF)` are refused), so "one newline" = one `\n` is true; pcrec_eol_tail (definitions.c:397) already reads it off `\Z`'s definition row, and the resolver should too.
F6 FIXED : row 6 refuses a lookaround, `\b`, `\B` in either operand, and the text says why and who settles it. Holds for what the operand holds in its own text; a callee outside it escapes (RULES-1).
F7 FIXED : row 4 plus the condition "B reads only the stretch". Same escape through a call (RULES-1); the match-split derivation also touches `\G` before row 4 (RULES-2).
F8 FIXED : row 2 refuses a nested `&`, row 1 and "Complement first" put chains in the writer, and the model answers a nested `&` right (`[ab]+ & (a+ & ~a)` on `aa` = (0,2) in all three arms, re-run). A lookaround holding an `&` lands in row 11 provided `lang_charset` and `pcrec_look_product_body_ok` (ctxnode.c) decline the new kind.
F9 PARTLY : row 3 exists, but "decided in the tree check" cannot be done: the tree has no trace of a case flag (RULES-3).
F10 FIXED : stated under "Facts about an `A_BOOL`", with the true reason that no build does it (nfa.c lowers a lookaround to a checker or to nothing, never to its body).
F16 FIXED : `ends` and `build`/`close` leave only an unbounded loop on an empty pass; `(?:a*|b){0,2} & ~//` on `ba` = (0,1) in all three arms, and my random programs with counted loops show 0 differences from libpcre2.
F18 FIXED : stated in "The model" 3 and in `span_check`'s oracle line with its control; p2cb.py:33 `NO_OPT` holds all three.
F39 PARTLY : the unit is named with its trigger and shape, but the shape reads `$` as the exact end, against F1 (RULES-6).

## Findings

### RULES-1  A subroutine call in, or into, an operand is admitted, and the resolver and the tree check do not see the callee: wrong answers
CONFIRMED (that the text gives the wrong answer; today's code facts run).  Severity: answer.  Effort: S (refuse) / M (host).  Unit: U7b.  From: new.
Where: span_row.md "Anchors" ("The resolver is one pass over the tree, done after the tree hooks and before `pcrec_altcls`") and refusal row 11, which lists "call" as something that needs the VM. compile.c:3135 (altcls), :3183 (`pcrec_callgraph_build`), nfa.c:1262 + `nfa_splice` (nfa.c:1001).
Evidence: row 11's premise is false. Every non-recursive call is SPLICED into the DFA: `kit/pc.sh W '(^a)(?1)' --no-captures`, `'(a)(?1)' --no-captures`, and with captures ON `'(?(DEFINE)(?<x>a+))(?&x)b'` all print RX_ENGINE "dfa". The callee's one tree is shared by its lexical place and every call, and `u.call.body` is bound at compile.c:3183, after the resolver has rewritten it. Three shapes, none in any row, family or plant:
- callee inside the operand: `${/(^a)(?1)/ & /../}` on `aa` (no captures). At its lexical place `^` is "empty on every path", so the text makes it empty; the call then re-runs a body without its `^`. The program becomes `(a)(?1)`: pcrec prints `match 0 2` on `aa`. True answer: no match (libpcre2 `(^a)(?1)` whole on `aa`: none; pcrec's own unresolved artifact: nomatch).
- the other direction, a lost match or a false refusal: the bits a call contributes ("what lies between") are not stated, so `a$(?1)(?:(\n)){0}` (libpcre2: matches `a\n` whole) has no defined row.
- callee OUTSIDE the operand: `(?(DEFINE)(?<x>^a|\bb))${/c(?&x)/ & /../}`. The tree check walks the operand and finds only an A_CALL, so rows 2, 4, 5 and 6 (an inner `&`, `\G`, `(?m)^`, `\b`) and the resolver all miss what is spliced in later. In a filter it reaches `checker_build`, r266 F7's internal error again.
`.rxt` definitions are inserted as `A_CALL` by the composer (rxt_compose.c), so this is the ordinary way a named pattern enters an operand, not a corner.
Fix: a tree-check row "a subroutine call inside an operand, or a call whose target holds an `&` or lies in an operand", message naming the call, decided before row 4; delete "call" from row 11's list or say "a recursive call". Lifting it means resolving per call site (a copy of the callee), a later unit. Census: count the programs it refuses.

### RULES-2  The match-split derivation kills an operand's `^` before the resolver runs: a lost match on default flags
CONFIRMED by reading the pass order and by the two halves run separately (the composed program cannot run until U7 exists).  Severity: answer.  Effort: S.  Unit: U7b.  From: F24 / new.
Where: span_row.md "Anchors": the resolver runs "after the tree hooks". The hook list is {composer, `emit_in->derive`} (compile.c:3121). `q_rewrite` (derive.c:243-262) turns every `^`/`\A` outside a lookbehind into the never node, on the argument that "every killed node is false in P too" past the floor. Inside an operand that is untrue: `^` is the stretch's start.
Evidence: `^x|${/^a/ & /./}b$` on `cab`: definition (try.py DEF, `\Ax|${\Aa & [abc]}b\z`) SEARCHED (1,3). P resolves to `^x|ab$`, and pcrec compiles that shape as RX_COMPOUND "split" by default (run: `^x|ab$`, `^a|b$`, `\Ga|b$`, `^foo|bar\z` all "split"). Part Q is re-parsed from the text and derived BEFORE the resolver, so both `^` become never, Q is "never" and is not emitted (compound.c, A5's floor-only form): no match on `cab`. An A_BOOL arm that descends like A_CAP's, the natural way to answer the `-Wswitch` error, has this bug. `\G` in an operand is likewise killed there, before row 4 can refuse it, though only in part Q.
The text never mentions compound.c or derive.c; no family has an outer floor arm beside a span, and U7c's `^ before the span` family would not (it needs `^x|..span..$`).
Fix: place the tree check and the resolver between the composer and the derivation (they need only the composer), and say so in "Why there"; add `^x|${/^a/ & /./}b$` on `cab` = (1,3) to the named cells, with the plant "resolver after the derivation".

### RULES-3  Row 3 (a case flag around the `&`) cannot be decided in the tree check: the tree does not record the flag, so the program is answered silently
CONFIRMED by reading.  Severity: answer.  Effort: S.  Unit: U7b.  From: F9.
Where: refusal table row 3, "decided in: the tree check"; "Tree" (`A_BOOL`: `l`, and a list of (polarity, body), nothing else). parse_mods.h:41 (`caseless`, "the OS-1/D23 fold, applied at class" construction), mod_modifiers.c:492-500: `(?i)` is scoped PARSER state. A literal is folded as its class node is built; no node says "a flag was in force here". Only a backreference and a variable copy the bit (mod_backrefs.c:108, mod_vars.c:192).
Evidence: after parsing, `/(?i)${/[abAB]{2}/ & ~/ab/}/` (row 3, core.md:2567, holds on `ab`) and `/${/(?i)[abAB]{2}/ & ~/(?i)ab/}/` (admitted by row 3's own text, fails on `ab`) are the same tree if the pieces inherit the flag, and the first equals the flagless program if they do not. Either way a tree walk cannot refuse one and admit the other, and the answer it gives for `ab` is "no match" against core.md's "holds". The whole-pattern `-i` is readable from the options; the scoped flag is not.
The same gap for the other flags, SUSPECTED (depends on how the entry seeds the parse of a piece): core.md:2770-2793 rules that `m`, `s`, `x`, `n`, `U` are not inherited by an inserted piece. The text says only that the entry "parses each piece with pcrec's own parser". A piece parsed under the outer scoped state gives `/(?s)${/.+/ & /.../}/` a `.` that matches a newline (wrong stretch, no refusal) and turns `/(?m)${/^a/ & /./}/` into a row 5 refusal.
Fix: row 3 is "decided in: the writer" (as row 1), or the writer copies `mods->caseless` onto the `A_BOOL` and the tree check reads it. Add one sentence: a piece is parsed from the file's default flags, never from the scoped state around the `&`. Test cells: `(?i)` around, `(?i:x${..})`, `(?i)(?-i:${..})` admitted, `-i`, and `(?s)` around with `.`.

### RULES-4  Row 7 refuses programs whose `$` is simply always true: one newline before the edge is the same case as the edge
CONFIRMED (argument; run below under PROBED).  Severity: design (an unlock, and it removes most of row 7).  Effort: S.  Unit: U7b.  From: F1.
Where: "Anchors" table rows `$ \Z` | "on some path exactly one newline" | refused; refusal row 7.
Evidence: `$` is true at the end AND before one final newline. So where what lies between is on every path empty or exactly one newline, `$` holds on every path and becomes empty, with PCRE2's meaning kept. `a$\n` matches `a\n` whole in libpcre2; so do `a$\n?` and `.*$\n`. The table refuses all three. Only a mix of "something else" with "empty or one newline" is really undecided, and that is row 8's own case.
The Disposition on F1 rules "the first build refuses the case by name, as proposed"; the proposal rested on needing PCRE2's meaning, and the same three-way value already delivers it at no cost. So this asks for the ruling to be narrowed, not reversed.
Fix: for `$` and `\Z` read "exactly one newline" as "empty" before the table is applied. Row 7 disappears; its programs become admitted or row 8. Message for a remaining `$` mix: row 8's.

### RULES-5  Row 7's advice never works, and row 10's fails whenever row 11 also applies
CONFIRMED.  Severity: doc (Goal 4: "a way out that works").  Effort: S.  Unit: U7b.  From: F1 / new.
Where: refusal table rows 7, 10, 11.
Evidence: row 7 says "use \z for the exact end". Row 7 fires when some path has exactly one newline after the anchor. If some path is empty too, `\z` is "at the edge on only some paths" and row 8 refuses it (`/a$\n?/` -> `/a\z\n?/`). If no path is empty, `\z` is "something on every path" and becomes never: `/a$\n/` -> `/a\z\n/` compiles and matches nothing (libpcre2 on `a\n`, whole: `a$\n` matches, `a\z\n` does not). No program refused by row 7 gets a working anchor from it.
Row 10 precedes row 11, so `${/(a)\1/ & /../}` is told "pass --no-captures"; with it the compile reaches row 11 and is refused again (`kit/pc.sh W '(a)\1' --no-captures`: still RX_ENGINE "vm").
Also, rows 7 and 8 are decided by one walk that stops at the first bad anchor (spanmodel.resolve does): where one program has both kinds the message is the first anchor's in the walk, not row 7's as "first row that matches, top to bottom" says. In my fuzz 215 of 10,435 programs held both kinds, and the model reported row 8 for some of them (e.g. `(?:$\Ab|$)+` before a `$` + newline class); the difference is the message alone.
Fix: adopt RULES-4, or change row 7's text to say the `$` is undecided here; put row 11 above row 10; say that rows 7 and 8 report the first anchor in pattern order.

### RULES-6  The later partial-anchor unit reads `$` as the exact end, so it would answer row 7's programs wrongly
CONFIRMED by reading (`my2.py` and the text agree).  Severity: design (a later unit).  Effort: S.  Unit: text.  From: F39, F1.
Where: "The partial-anchor unit": "Trigger: a wanted program refused by row 7 or 8 ... `$` is added where it stands, kills the thread on the next character, and is dropped at TEST".
Evidence: under that shape `a$\n` dies at the newline, though F1 rules that it matches `a\n`. The quoted evidence cannot show it: my2.py's own definition says a scoped `$` holds only at `p==sc[1]`, the exact end (its `ends`, arm `as`), written before F1 was ruled. So "0 differences on 17,504 programs" is about `\z`.
Fix: state the member by its language: `$`/`\Z` start a holds-in member with language `\n?` where they stand, `\z` one with the empty language, both read at TEST by the ordinary rows; `^` is an empty-language member started at START and read at `^`. Say that the 17,504 programs covered `^` and `\z` only.

### RULES-7  One refusal has no row: an `&` beside a Unicode word boundary in UTF-8 is refused because NO engine hosts it, with a message about lookarounds
CONFIRMED (today's twin run).  Severity: doc.  Effort: S.  Unit: U7b/U7d.  From: F4 / new.
Where: refusal table; "How a limit must reach the user", row `ix_product`; select_engine.c `island_excls[]`, `ISLAND_PRODUCT_WHY`.
Evidence: `kit/pc.sh W '(?=ab)\w+\b' -e utf8 --ucp --no-captures`: "a lookaround beside a word boundary over the Unicode word set is not supported yet; restrict the word set with (?aW)". The design has `ix_product` ask "bears any checker", so `${/\w+/ & /ab.*/}\b` takes this exit with that text, though it holds no lookaround. It is not row 11 (the VM is not what is missing, and `X needs the VM engine` would be false).
Fix: add the row, "`&` beside a word boundary over the Unicode word set", decided in engine selection, with its own WHY string in `island_excls[]`; the `(?aW)` advice does work there.

### RULES-8  "O(n), a loop body visited twice" is exponential in loop nesting as written
SUSPECTED (reading of the text; the model does not do this).  Severity: speed (a compile that hangs).  Effort: S.  Unit: U7b.  From: F15.
Where: "Bounds" table, row "tree check, resolver".
Evidence: a walk that visits each loop body twice visits the innermost of d nested loops 2^d times; the parser admits 250 levels (PCREC_MAX_GROUP_DEPTH). spanmodel.py instead computes a summary per node (`bits`) and closes the loop on that summary, visiting each body once for the rewrite, but recomputes `bits` at every level (quadratic).
A second reason to say it: a rewrite done on the FIRST visit is wrong (the first pass of `(?:^a)+` sees "empty"), so the rewrite must follow the closed value.
Fix: "one bottom-up summary per node (empty / one newline / else), then one top-down rewrite that closes a loop on its body's summary: O(n)"; add a deep-nesting cell to U7b.

## PROBED-AND-HELD

- **The resolver's table, against a brute reading.** I listed every path text on each side of each anchor, classified it (empty / one newline / else) from the text's table, and compared with `spanmodel.resolve`: 10,435 random programs (depth 3 left operands, depth 2 filters, nested spans, counted and unbounded loops, `^ $ \z`, classes with and without newline; subjects over `a \n b`, length 0 to 4). The model never admitted what the table refuses. The printed differences were the row 7/8 order (RULES-5), my path-length cap, and a piece that can never match, where the model refuses more. A second, table-only run without nested `&` counted the direction: 29,109 programs, 21,865 admitted by both, 0 admitted by the model and refused by the table, 94 the other way, 5 where the row differs (none classified by hand beyond a sample; the sample was the length cap or a never-matching piece).
- **Answers after resolving**: the same programs plain, in a `+` loop and followed by `[\nb]`: 284,868 cases, definition on the UNRESOLVED tree vs the definition on the resolved one, vs the machine: 0 wrong; libpcre2 on the plain and most looped ones: 0 different.
- **RULES-4's change** (`$`: one newline counts as empty), in my own copy of the model: family `nl` admits 1,080 of 1,280 programs instead of 768; 130,680 cases, machine 0 wrong, libpcre2 0 different. Random: 2,886 programs run, 103,851 cases, 0 wrong, 0 different; 2 programs skipped as slow.
- **The end-of-subject row on real code** (r266's C prototype, my own program list): 1,800 programs, 12 surroundings with `$`, `\z`, `\n?$`, `$\n`, `(?:$|b)`, `^..$`, loops around them; 8 left operands and 7 filters, both polarities, one and two filters; subjects over `a b \n` to length 4, from every start offset; search with reverse start-finding, match-here and not-empty retry: 2,953,800 cases, 0 wrong, with and without the row.
- **A lookahead pending when START or TEST is crossed** (same prototype): 15 surroundings such as `(?=[ab]{2}c)${..}`, `(?![ab]{3})${..}\z`, `${..}(?!bc)`, `(?:(?=ab)${..}c?)+`, `^(?!abc)${..}`: 1,260 programs, 7,267,428 cases, 0 wrong. The reverse start was not checked here (the driver does not prime it), nor a lookbehind beside the `&`.
- **The first path is not enough, other passes read**: altnf's sibling merge (row 1: disjoint heads; row 2: same width, so the same span whichever wins), its duplicate-branch rule, prefix and suffix factoring keep every path or drop only a repeat of one; nfa.c's trie keeps priority order; `possessive` marks are read only by the VM emitter; startanch.c has no leading `.*` rule, so PCRE2's dotstar problem has no twin here; `reports_empty` and `nullable` err to the slow side. The one pass that breaks is the derivation (RULES-2).
- **A possessive at a FILTER's end** is discharged today with "nothing follows, may end" (`(?>a+)`, `(?>a{2,3})`, `(?>(?:ab)*)` are DFA; `(?>a+?)`, `(?>a|ab)`, `(?>(?:a|ab)+)` stay VM). A filter must end exactly at the stretch's end, and by my argument each discharged shape has one way to reach it, so this is safe; the text does not say which follow a filter's walk gets. Argued, not run.
- **Kinds**: `\X`, `\R`, `(?|`, `(?(`, `\C`, verbs and newline verbs are refused by the parser before any row; `\K`, backreference, `${var}`, callout and recursive call reach row 11; an empty class is an ordinary dead checker or left operand; `(?m)^` is an A_CTX row the tree check can tell from `\b`.
- Limits: subjects at most 5 letters. About 110 pcrec compiles. **I went over one cap**: the prototype runs were 3,060 programs, twice, at three or four machines each (about 24,000 builds against the 10,000 allowed), in under a minute of wall time. One command ran past its two-minute wait and finished in the background; no two of my runs overlapped by design.

## End

CRITIC COMPLETE
