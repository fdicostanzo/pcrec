# CRITIC RULING: r121 gfarch-pred

## Findings

### The table: category-1 `main` blocks and the listed rulings against the note

| block or ruling | serves / contradicts / omits | NOTE line | REC/BB/GFF line |
|---|---|---|---|
| char-edge-case-mark (own, file, open) | SERVES the slot (mark + as-written set beside the folded set); OMITS the three mark values (`own`/`file`/`open` never named; only "open edges" at :212) | :81, :210, :275, :301 | BB:125; REC:13878 ("set 1 carries every edge's case mark and each literal's own and file case") |
| syntax-graph | SERVES (the AST widened; operator, hole, closure kinds) | :16, :78, :203, :274 | BB:128; GFF §4.5 |
| pcre-literal-parse (+ hole mark, file options) | SERVES (front end S24, hole kind S1) | :78, :101, :256 | BB:129 |
| priority-nfa | SERVES (nfa.c, the builder variants) | :85, :102 | BB:130 |
| vm-engine | SERVES (exists; R7) | :19, :209 | BB:131 |
| subset-dfa-min | SERVES (RM-1, S9, S10) | :86-87, :168-175, :205 | BB:135 |
| tag-edges (B's ordered thread list in the key; the first-path rule) | SERVES the key slot (R6); OMITS the first-path rule and the shadow set (GFF §4.3 item 2), which change WHEN a lookahead obligation is decided, i.e. a lowering-row fact, not only a key slot | :86, :208, :278 | BB:136; GFF:256-264 |
| definition-scope (one-scope-rule) | SERVES (S17 sub-parse; collision 2; Q3) | :94, :204, :310 | BB:137; REC:13675 |
| state-cap-behaviour | SERVES (S21 per-front-end row; Q4; size-policy REQ-OPEN) | :98, :283, :311 | BB:138 |
| label-tags-runtime (reset on entering a branching, last pass's own value) | OMITS (no line names label values at match time; only "tags" as a key payload) | - (nearest :208) | BB:139 |
| hole-pattern (`(?:X)`; several values one alternation; zero values never match) | SERVES the splice; OMITS several-values and zero-values | :94 | BB:140 |
| mode-driver (WHOLE, SEARCHED, FIND-ALL) | OMITS (exists in pcrec; the note never says the product's three modes are today's) | - | BB:141 |
| checker-product ("`~` by inverted accept; a product region's edges keep their case mark") | SERVES the product; CONTRADICTS (as worded) the case-mark clause: the closure rule at :212 is a language-level closure over the operator node and needs no product-edge marks; and :187's "(bounded bodies only)" can be read to restrict `~` | :187, :212, :218 | BB:142, BB:365-367 |
| tagged-dfa-registers | SERVES (R6; dependency row) | :208, :299 | BB:143 |
| lookahead-obligation (regex text and `^A` alike, in set 1) | SERVES the mechanism; CONTRADICTS first-build-engine (b) by dependency: the written-`&` operator kind needs "the lookaround product's lowering rows", and those need D77's re-count | :297, :300 | BB:146; REC:13814 |
| one-scope-rule | SERVES ("settled where written" = S17; formability at the definition, collision 2); the closure rule's "applied to the finished pattern" half see RULING-1 | :94, :204, :310 | REC:13675-13685 |
| case-flag-by-spelling | SERVES "evaluated where written" for the xab witness; CONTRADICTS "own flag survives" (RULING-1); the regex-text vs written split is OMITTED from the operator kind (RULING-3) | :204, :212, :274, :312 | REC:13713-13727 |
| graph-form-order | SERVES (steps 1-2 ruled; the note does not claim step 3 ruled; it rests on graph-arch-start, on record) | :5, :20 | REC:13755, REC:13857 |
| first-set-test | SERVES (dependencies, not an order) | :20, :288-304 | REC:13801 |
| first-build-engine (b) | SERVES the VM-opt-in (Q4) and the tag seam (R6); CONTRADICTS by dependency (RULING-4) and by the general form's capture-free admission (RULING-6) | :187, :277, :297, :300, :311 | REC:13814 |
| explicit-case-category (category 2) | OMITS: listed REQ-OPEN (ruled after T, before the note's commit) | :65 | REC:13872 |
| hole-flags (explicit `i` OR `-i`, replaces what was in force) | OMITS the narrowing direction: the place-walk is named only as a caller of the fold WIDENER | :82, :212, :276 | REC:7809-7828, REC:13880-13882 |
| resolve-then-insert | SERVES line 4 (compile error) and line 2's "widening by case where it is the result of `&`"; CONTRADICTS line 2's "A flag the pattern writes for itself still wins" via the closure rule (RULING-1) | :204, :212, :310 | REC:13545-13556 |

### RULING-1 (CONFIRMED by hand-work of the ruling's printed example; severity: answer; NOTE:212, :312)
The closure clause, read literally, breaks "own flag survives". NOTE:212: "the place-walk does not descend into an
evaluated-where-written operator; it records a case closure over it ... applied to that subtree's evaluated
automaton". A case closure of an automaton is a function of its LANGUAGE ("a text holds iff some re-casing of it is
a member", GFF:242). The ruled witness (REC:13725, case-flag-by-spelling): `/(?i)${A & A}/`, A := `/(?-i)ab/`: `AB`
FAILS. Hand-worked under NOTE:212: the operator's evaluated language is {ab}; its closure is {ab, aB, Ab, AB};
`AB` HOLDS. Expected FAILS. Contrast A := `/ab/` (open edges): same language {ab}, ruled answer `AB` HOLDS. Same
language, different ruled answers, so NO language-level closure can give both: the rule needs the per-edge marks
of the result (checker-product, BB:142: "a product region's edges keep their case mark"; GFF:240-242: the place
"visits every open or file edge ... inside automaton regions"). Same failure on resolve-then-insert line 2 ("A
flag the pattern writes for itself still wins", REC:13552) and on hole-flags' "until a nearer explicit setting"
(REC:7827). Second consequence: NOTE:212's "and-edge-mark ... decides only what mark a result's edge carries for a
LATER place ... not this witness" is wrong in general: and-edge-mark's own witness is at the SAME place
(GFF:578-579: `/(?i)${/[a-z]x/ & /(?-i)[a-z]x/}/` WHOLE `AX` HOLDS under (a), FAILS swapped; both FAIL under (b));
NOTE:212's closure makes both orders HOLD, a fourth answer that none of (a)-(c) is, silently deciding an open owner
question. Blast radius: every explicit flag at a place over a result whose operands carry any `own` edge.
PROPOSED: FIX-NOW for main's note: the clause becomes "the place-walk does not descend into the OPERANDS of an
evaluated-where-written operator (their lookarounds are already placed); it widens, edge by edge, only the `open`
and `file` edges of that operator's RESULT, whose marks the product carries (checker-product); the mark a product
edge carries is and-edge-mark (REQ-OPEN), which decides answers at this place too". "Timing is free" then holds
only if the lowered product carries edge marks: say so, and put "product edges carry case marks" in the S9/S4 rows
and the design-step list (:274-:278).

### RULING-2 (CONFIRMED from the texts; severity: design; NOTE:82, :212, :276)
The narrowing direction is unnamed. hole-flags (RULED 2026-11-22, REC:7809; REC:7826-7828): "at a hole only an
EXPLICIT `i` or `-i` ... is inherited; it replaces what was in force, down the hole, until a nearer explicit
setting". The manager's answer to his 2026-11-30 question (REC:13880-13882): BOTH directions on regex text; "`-i` at
the hole narrows" a `file`-marked edge. The note names the place-walk only as a caller of the fold WIDENER (S5,
NOTE:82: "a bitmap WIDENER"; :212 "makes every open edge `own` and folded"; :276 "where the place-walk calls the
fold"). A `-i` over regex text whose edges carry a weak file `i` must restore the as-written set, and a node-level
"case closure" (:212) can only widen. S4's as-written set (:81) is the data the narrowing needs, so the slot exists;
the action does not. Category 2 (explicit-case-category), so no set-1 build, but it decides S4's contract (who reads
the as-written set: the note says "the place-walk and the text printer" :210, which is right only if the narrowing
is the place-walk's). PROPOSED: FIX-NOW (one sentence in the design-step list): the place-walk widens (`i`) or
narrows (`-i`, back to the as-written set) `open`/`file` edges; `-i` over a result of `&`/`~` is REQ-OPEN
minus-i-over-result.

### RULING-3 (CONFIRMED from the texts, hand-worked; severity: answer; NOTE:274, :204, :212, :218)
A lookaround in regex text and a written `&` are ruled to be evaluated at DIFFERENT points, and the note's design
option "whether `A_LOOK` becomes that kind" (:274) with the :212 rule keyed on "an evaluated-where-written operator"
leaves the distinction to no field. case-flag-by-spelling (REC:13721-13724): "`&` and `~` are evaluated where
written. Lookarounds inside regex text stay unevaluated until placed", kept as "a named exception to
meaning-not-spelling whose reason is the regex base". Hand-worked: if `(?!ab)` becomes the operator kind and the
place-walk "does not descend" into it, `/(?i)${/x(?!ab)../}/` closes the lookahead's result instead of folding its
body, and `xab` HOLDS; ruled (resolve-then-insert, REC:13557): "`(?i)` over an inserted `/x(?!ab)../` refuses
`xab`, as PCRE would". Also open on the record and riding the same field: whether the predicate's own `^A`/`!^A` is
evaluated where written or kept until placed (REC:13782), and r117 item 2 (a) an `&` inside regex text (REC:13728).
So the node needs a declared EVALUATION POINT (where written / where placed) set by its origin, and the
lookahead-obligation block (BB:146, "regex text and `^A` alike") shares a mechanism but not that attribute.
PROPOSED: FIX-NOW: the design-step bullet for S1/S3/S20 adds "the operator node's evaluation point (written vs
placed) as a declared field set by origin; the place-walk's descend/stop decision reads it, never the kind"; and
REQ-OPEN gains the `^A` evaluation-point question (REC:13782).

### RULING-4 (CONFIRMED from the texts; severity: design; NOTE:297, :300, :244)
The dependency table chains the predicate's set-1 product behind a pcrec-only speed gate. NOTE:300: "operator kind
for written `&` (predicate front end) | the lookaround product's lowering rows"; NOTE:297: "lookarounds in the DFA
product ([ENG-LOOK]) | RM-1, RM-2, S9 widened, S13's home ..., S14 per node; D77's re-count". first-build-engine (b)
(RULED, REC:13814-13817) puts tag registers, label tests in the product and "`^A` in the product" into set 1, "the VM
an opt-in"; BB:142/146 (checker-product, lookahead-obligation, builder main, category 1). D77's re-count (NOTE:66,
"the population [ENG-LOOK]'s product would move") asks whether moving EXISTING regex-text lookarounds VM -> DFA pays
for pcrec patterns; the predicate has no VM default to move from (Q4, NOTE:311), so the re-count cannot gate its
product. Two pieces with one mechanism and different gates: (i) the checker product + lookahead obligation as a
mechanism (needs RM-1, S9, the checker build; no D77 gate), (ii) the engine move of pcrec's own lookarounds (adds
RM-2, S14 per node, D77's re-count, the identity/timing gate). PROPOSED: FIX-NOW: split the :297 row into (i) and
(ii); point :300 at (i). Blast radius: the order main may give the shared blocks (who-orders-shared); a D77 gate
mis-attached would hold set 1 on a measurement about a different population.

### RULING-5 (part b; CONFIRMED from the texts; severity: design; NOTE:65, :204, :212, :312, :81-:82)
explicit-case-category is RULED category 2 (REC:13872-13879: "the explicit `i`/`-i` at a place around a hole or a
result is category 2; set 1 carries every edge's case mark and each literal's own and file case; a first build
refuses the explicit flag at a place as under construction"); the note lists it REQ-OPEN (:65). What then concerns
set 1:
- Collision 1 (:204, :212) and owner question 5 (:312): the BEHAVIOUR is category 2 (the place rule is not built;
  set 1 refuses `/(?i)${A}/`). They leave set 1's build.
- S5's second and third callers (place-walk, closure, :82): category 2.
- S4 (:81): STAYS set 1, and is not "CONDITIONAL on the predicate front end" in the sense of optional: the ruling
  says set 1 CARRIES the marks.
- checker-product's clause (BB:142, BB:365-367 OWNERFIT-7): STAYS set 1. The collision does NOT leave the design:
  RULING-1 shows the category-2 rule can be answered only if the set-1 product carries per-edge marks; a set-1
  product built without them is exactly the retrofit his shared-with-main proposal warns of ("Design it with
  captures in dfa as a target ... My concern with not considering that now is it will be harder to retrofit
  considering the operations may need to be defined with them in mind", REC:13745-13748), applied to the case mark
  (BB:258-259 names this as the lane's extension; the ruling's "set 1 carries every edge's case mark" now makes it
  his).
Recommend main's note say: "explicit-case-category RULED category 2 (2026-11-30): the place rule (widen and narrow)
is not built in the first build, which refuses an explicit flag at a place (S24's under-construction error). Set 1
carries `own`/`file`/`open` on every leaf AND through the product region (checker-product), so the category-2 rule
plugs in without changing the product: the design step decides how a product edge carries its mark (and-edge-mark,
REQ-OPEN). Collision 1 is resolved for timing by keeping marks to lowering; its resolution is a set-1 constraint on
the product's shape, not a set-1 behaviour." Question 5: WITHDRAW (see RULING-7). PROPOSED: FIX-NOW.

### RULING-6 (GENERAL FORM + UNLOCKS; CONFIRMED from the texts; severity: design; NOTE:187, :218, :277)
A set-1 predicate need sits outside the general form's rows. NOTE:187: "Bodies with captures, backreferences, calls
that do not splice, or callouts have no checker and stay VM code"; :218 row (d) "VM code when the body has no
automaton"; :277 admission "capture-free". first-build-engine (b) (REC:13814) puts tag registers and label tests in
the product in set 1, with the VM an opt-in; tag-edges (BB:136) puts "B's ordered thread list" in the product key;
GFF:590 builds a labelled operand in the product (`/(?i)${/(?<c>a*)(?<e>A*)/ & /.{3}/}/`), GFF:266-267 a labelled
lookahead inside an operand (refused only for reaching past the stretch). Under the note's rows a labelled operand
or a labelled lookahead in an operand has no row but (d), which the predicate default refuses (Q4). R6 (:208)
declares the KEY slot ("an ordered thread list when B carries labels") but the lowering table has no TAGGED-CHECKER
row to put a body there; the two halves of the note disagree. PROPOSED: FIX-NOW: the general form gains row (a')
"a tagged checker (B's ordered tagged thread list, first-path rule) in the product", admission "regular, tags
allowed; backreferences, non-splicing calls, callouts excluded"; :277's "capture-free" becomes "capture-free for
the untagged row".
UNLOCK (proposed, with trigger): the same tagged-checker row moves pcrec's own lookarounds whose body captures off
the VM (the 88 corpus patterns NOTE:209 keeps on the VM, `dfa_captures_research.md` §3.1). Trigger: the tagged
checker row built for predicate set 1 AND a re-count of those 88 by the D77 measure (the RULING-4 (ii) gate).

### RULING-7 (CONFIRMED from the texts; severity: design; NOTE:312)
Owner question 5 (when-means-scope) should be WITHDRAWN as worded. (1) Its LEANING's mechanism, "if the outer `i`
is recorded as a widening of the `&`'s result", is the language-level closure that RULING-1 shows contradicts "own
flag survives", which he RULED in the same answer (REC:13725); a "confirm" would put an implementation reading to
him that disagrees with his own ruled example, without that example. (2) Its substance is answer-free once the
semantics are stated: WHICH SET is already ruled (case-flag-by-spelling + resolve-then-insert line 2: "widening by
case where it is the result of `&` or `~`"); WHEN pcrec builds it is the manager's/main's call (memory
answer-free-choices). The one observable piece of timing, where a "cannot be formed" error is raised, is already
its own question (Q3 unused-definition-error). (3) It is category 2 (explicit-case-category, REC:13872). PROPOSED:
FIX-NOW: drop Q5; record under R2 "timing is free provided the product carries per-edge marks (RULING-1) and
formability is judged at the definition (Q3)".

### RULING-8 (SUSPECTED; severity: doc; NOTE:187)
NOTE:187: "Negative forms are the same product with the checker's accept inverted (bounded bodies only)." The
sentence follows the list that includes the exact span (written `&`), so read literally it bounds `~` too. The
restriction comes from cond_family.md:168-169 (about the lookahead forward pass), and an exact-span complement needs
only a complete DFA. On record: `/\d+/ & ~/7\d*/` (REC:11939-11940, WHOLE `123` HOLDS, `712` FAILS), an unbounded
`~`; checker-product (BB:142) "`~` by inverted accept" carries no bound. What would confirm: main's intent for
"negative forms". PROPOSED: DOC: "negative LOOKAROUNDS (bounded bodies only, the forward-pass row); a written `~`
over the exact span has no bound".

### RULING-9 (CONFIRMED from the texts; severity: doc; NOTE:204, :256, :310)
Collision 2 and the seam's "facts up: formability verdicts (refusals at the definition)" name one error site; the
record has two. His principle (REC:13530-13535): "If the pattern can't be placed in the hole (eg a complement
pattern) then that's an error" (at the PLACE: a lone complement, filter-only) vs "If the result of two patterns by
an operation does not result in another pattern then that's a different issue ... a compile issue" (the operation:
at the definition, as the note says). And told with resolve-then-insert (REC:13558): "an `&` under an explicit `i`
whose sides are not regular cannot be formed into one pattern, so it is a compile error": a formability verdict
that depends on the place's flag (category 2). PROPOSED: DOC (FIX-NOW cheap): the seam names both: "cannot be
formed" at the definition (Q3) and "cannot be placed" at the place (the place table, kind-check, a `pred` block);
Q3's EXAMPLE stays.

### RULING-10 (CONFIRMED by absence; severity: doc; the table above)
Four category-1 needs have no line in the note: label-tags-runtime (BB:139, "reset on entering a branching, last
pass's own value"), mode-driver (BB:141: WHOLE, SEARCHED, FIND-ALL; exists in pcrec), hole-pattern's "several values
one alternation; zero values never match" (BB:140; the note has only the splice, :94), and tag-edges' first-path
rule with its shadow set (GFF:259-264; a lowering-row fact: it decides WHEN an obligation resolves). An
architecture note designs none of them, but the site map should name where each lands (mode-driver: today's
modes, AS-IS; first-path rule: S6/S9 row facts; label values: S15/S9 payload; several/zero values: S17).
PROPOSED: DOC.

## PROBED-AND-HELD

OWNER QUOTES, word for word against the record (all HOLD; 13 quotes checked, no drift):
- NOTE:14 the four fragments of his request to main = REC:13850-13856 (ellipses only); "what level are they going to
  be performed over? ast, graph, textual, or other?" = REC:13612-13613; heading cited = REC:13600.
- NOTE:37 the six properties = REC:13702-13707 (line breaks only); "Design it with captures in dfa as a target ... it
  will be harder to retrofit" = REC:13746-13748; "integrated into the pcrec compiler such that they can benefit the
  compiler itself" = REC:13796-13797; D196 add. 2's two quoted spans = decisions.md:10264 at T (codeT).
- NOTE:20/:308 "lookaround-pause: yes", NOTE:5 "graph-arch-start: yes" = REC:13857.
- NOTE:204 "everything written in a definition ... is settled where it is written" = the as-put text REC:13678-13680
  (what he said yes to, so correctly a ruling's text, not his words); "some re-casing is a member" = GFF:242/324.
- NOTE:310 "any piece that might look outside is a compiler error" = his words REC:2578; resolve-then-insert line 4
  = REC:13554 (truncated before "naming the limitation", no ellipsis: harmless).
- NOTE:311 "all dfa unless specified by user" = REC:10734; "never a silent lift" = REC:2165/10743.
- NOTE:312 "`&` and `~` are evaluated where written" = REC:13721.
- NOTE:37 first-build-engine (b) is a PARAPHRASE (not quoted): it drops "the VM an opt-in" and "the size policy
  becomes a set-1 question" (REC:13817); the note carries both elsewhere (Q4, :283). Held.
RULINGS RELIED ON, each has a record line (HOLD): one-scope-rule REC:13675; case-flag-by-spelling REC:13713;
resolve-then-insert REC:13545; first-build-engine (b) REC:13814; graph-arch-start/lookaround-pause REC:13857;
conservative-first via operand-context REC:2574-2580; D196 add. 2 decisions.md:10264. R-1 is correctly called a
reading, not a ruling (NOTE:212). all-dfa is correctly "STATED, NOT RULED" (REC:10728, a GOAL amended).
The R-1 witness at NOTE:212 hand-worked as the note does: `/(?i)${/x(?!ab)../}/` refuses `xab` (body folded at the
place: `x(?![aA][bB])..`), and the evaluated-where-written `&` result {x c1 c2 : c1c2 != "ab"} closed holds on `xab`
(`xAb` a member). The note's arithmetic HOLDS; only its generalization fails (RULING-1).
one-scope-rule's "applied to the finished pattern and never to the literals inside it" (REC:13684-13685): the
closure-over-the-result shape SERVES it for open-edged operands; regex text keeps PCRE's rule (REC:13551). Held.
graph-form-order: the note does not treat steps 3-4 as ruled. Held.
No models built (the RUN lens runs the witnesses); minimum witness length: n/a (hand-worked examples of 2-3 chars).
No OWNER-QUESTION added: the open semantics these findings touch are already on record (and-edge-mark,
minus-i-over-result, `^A` evaluation point REC:13782).

CRITIC COMPLETE ruling
