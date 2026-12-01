# Review r125 gfdesign-pred: [GRAPH-FORM] design rev 0, predicate needs (dispositions RULED)

Filed by the predicate manager 2026-12-01. Critic files, briefs and models: `2026-12-01-r125-gfdesign-pred/`.

## Subject and freeze

- SUBJECT: `docs/design/graph_form.md` rev 0 (PROPOSED), commit 398cdf8c01bbcc15f10a5c398832826ec3e81081.
- BUILD tree: main ea003384b at the freeze. At hand-back main is 8ecf29623; `src cli lib memfn/src tests`,
  `graph_form.md`, `graph_form_arch.md` and `decisions.md` are unchanged (plan/review commits for other rows only).
- REQUIREMENTS: branch lane/pred-rev28 at 5f7219f97 (record `COND-FAMILY.md`, `building_blocks.md` (BB),
  `graph_form_findings.md` (GFF), `core.md`); CLIENT `graph_form_arch.md` ACCEPTED rev 2 (7a172e979, in force).
- MODE: design, predicate-needs. The round asks whether the design satisfies the predicate language's needs and
  whether it closes off anything the predicate needs later. General design quality is r126's.
- Evidence re-run at the freeze (each model's last line): `blocks_check.py` "8 checks, 0 failed; plants 8/8 caught;
  OK"; `lockstep.py` "RESULT: PASS"; `pgraph.py all` "RESULT: PASS"; `ptags.py all` "RESULT: PASS". The subject has no
  evidence engine of its own (its rules are prose and tables).
- Timing: three record entries (the 12-01 "open covers file" reading, vm-scope RULED wide, size-policy answered)
  landed at the same time as the subject or after it. They are mapped as later readings (RULING-3, the
  RESTRICTION lens) and do not count against the writer. The next revision folds them.

## FREEZE DRIFT (mid-round, predicate branch 5f7219f97 -> 68b161269; hand-mapped, no fresh critic)

Two owner rulings landed during the round. Neither is homed in the subject.
- **unused-definition-error, RULED "an error"**: a definition that cannot be formed fails the compile whether or not
  it is used. The check covers the program's definitions AND loaded libraries. Whole library vs referenced pieces
  is a LEAN (whole). The manager's reading is that the restriction/level check runs on REFERENCED elements only.
  SETTLES RULING-5 (ii)'s "unused-definition-error ... hold". ARCH's "formability judged at the definition" stands.
  STRENGTHENS F2: the per-path operand-context query (a formability fact) must run on every definition, including
  unused library ones, so it has to be a query the front end can run on a definition's own product before any
  placing. STRENGTHENS F7: the restriction check is per referenced PIECE, not per artifact.
- **restriction-targets, RULED (the lean, amended)**: a program states what it may compile into by named TARGETS,
  each a bundle of switches plus limits, by single switches, or both. A switch OVERRIDES a bundle in either
  direction. The refusal names the piece, what it needed, and the target or switch that would allow it. Set 1
  builds the mechanism with the default (pure fixed DFA) and `vm`; other targets arrive with their engines.
  SETTLES the shape the RESTRICTION lens proposed as a general form (RESTRICTION-6: a set of allowed forms plus
  per-target limits). Makes RESTRICTION-2's refusal content a RULED need ("names the piece, what it needed..."). Makes
  lockstep a member of a target bundle, never a rung (RESTRICTION-3). Reopens nothing in the subject. Adds one design
  item: a switch can turn a form OFF that a target includes, so the "forms" table must support subtraction as well
  as union.

## Lenses as run

| lens | model | one question | why chosen |
|---|---|---|---|
| ruling | opus | Against the record only: are rulings respected, and where does the design decide an open matter? Also the hand mapping of the later entries; the round's one quote-checking lens | the launcher's RULING lens; design rests on many rulings |
| examples | opus | Run the predicate's witness programs through the design's stated rules (from the text): where does the answer differ from the ruled one or the models'? | the launcher's WORKED-EXAMPLE lens; a new mechanism given as tables |
| restriction | opus | Can what a piece compiles into be a declared, compile-time-checkable property, with no silent switch, and is a pure-DFA SIMD/GPU target made harder? Plus sibling-of-family and general form + unlocks | the launcher's RESTRICTION lens (vm-scope, size-policy) |
| coverage | sonnet | Is every predicate obligation (BB category 1, ARCH's predicate obligations) carried by a unit, field, row or interface, and is any door closed? Plus sibling + unlocks for category 2 | the launcher's UNLOCKS lens folded with needs coverage |

All four files are complete. Each ran lanecheck to DONE. The final replies were undeliverable, as expected.
Verification was inline (every CONFIRMED finding below is a text or quote claim or a one-call oracle repro). The
calls are recorded in `.coord/process.md`; all held.

## Dispositions RULED (predicate manager, 2026-12-01)

Every proposed disposition ACCEPTED as drafted: FIX-NOW F1-F4, F6-F12; DOC F5, F13, F14; NOTED F15 (routed to main
for r126's merge). Owner questions queued, NOT decided by the design: F4 (iii) (the mark of a case-free class such
as `.` under an inline flag: `own` or `open`), beside and-edge-mark; F12's PLAN (the mark PCRE's `(?^)` reset
writes). F8's split admission is SUSPECTED: evaluate it, do not adopt it unread. F7's route: main's
vm-fallback-regex-text question to the owner should state its scope (patterns OUTSIDE any predicate program).
Rulings landed after the freeze and binding the fix: vm-scope (wide), size-policy (the restriction mechanism, set 1),
unused-definition-error (an error; libraries checked), restriction-targets (bundles of switches, overridden either
way), and the owner's idea of per-section restrictions (not ruled; leave room). Process lessons go to main as
proposed skill edits (P-61).

## Findings (consolidated; dispositions as ruled above)

Severity is given as: answer = a ruled or modelled answer differs if built as written; design = a predicate need
has no carrier, or the design decides an open question; doc = text only.

**Overall:** rev 0 does NOT yet satisfy the predicate needs. Four findings are answer-level for predicate programs:
F1, F2 and F11, plus F6 in category 2. Every critic judged the doors OPEN: no choice forecloses a predicate need,
because the payload record, the one checker builder and the per-node mask column are the right places to widen.
The one dissent is about the checkers' case marks (F4). There coverage reads "closed for checker operands as
designed" and examples reads "narrowed". Recommendation: a rev 1 that folds F1-F13 as text (no unit changes shape
except U7's table and the payload's declared members), then a light re-check.

### F1 (FIX-NOW; answer; examples EXAMPLES-1) The SPAN obligation is resolved mid-stretch by the first-match resolution table
graph_form.md:170-179 is first-match ("after every addition and after every byte step"). Rows 1-4 key on `pol` only,
and `span-pending | kept` is row 5. So a SPAN checker that accepts at START or inside the host is DISCHARGED (pol=in)
or KILLS the thread (pol=out) before TEST (:168). Repro (the rules implemented from the text, `examples/design.py`;
reference pgraph, both mark rules): `/a/ & /b*/` WHOLE `a` design HOLDS, model FAILS. `/a/ & ~/b*/` design FAILS,
model HOLDS. Same for `/ab/ & /a/`. Minimum length 1. Moving the span row first gives the model's answers on all
7 programs and 13 subjects (incl. the ruled `\d+ & ~7\d*`). Fix: span rows first in the table (the END rule :181
already says "non-span"). Effort trivial; blast U7.

### F2 (FIX-NOW; answer + design; ruling RULING-2, examples EXAMPLES-2 and EXAMPLES-7, coverage COVERAGE-4) operand-context (RULED 2026-11-17) has no site
The subject never names `core/filters/operand-context` (0 hits). Its ruled content: "in a filter operand, ANY
piece that MIGHT look outside the matched text is a COMPILE ERROR", and `^ $ \A \z \Z` in an operand mean the
stretch's ends. The design misses it in three places:
(a) Anchors in an operand: the checker builder uses "the artifact's lowering record minus `look`" (:154), and the
host lowers in place (:139). So an anchor reads the SUBJECT's ends. Ruled printed line (core.md:1884):
`/\d+/ & /^\d$/` SEARCHED `a12 1` -> `1`@1, which the subject-anchor reading misses. Python `re`:
`x${/a$/ & /a/}y` WHOLE `xay` holds by the ruling, fails in place. Mode matters: WHOLE does not discriminate here;
SEARCHED and FIND-ALL do.
(b) A lookahead pending at SPAN TEST is resolved by bytes AFTER the stretch: `/a(?=b)/ & /a/` SEARCHED `ab` -> (0,1)
by the design, while pgraph gives `ERROR operand-context`. Neither reading of the tables yields the ruled error.
Likewise `\b` and lookbehind in an operand read the byte before the stretch through the context atom or `gchk`.
(c) The per-path formability query is missing from 7.2's up-call list ("exists a thread at a SPAN TEST with a
non-span obligation pending, or a CONSUMED/A_CTX node crossed before the host's first byte"). So is the second
error site, "cannot be placed" (ARCH collision 2).
Unused-definition-error (FREEZE DRIFT) makes (c) a check over every definition. Fix: a 3.3 sentence (a SPAN
checker's and host's context nodes lower to the stretch's ends); a 3.4 row (no non-span obligation may be pending
at TEST: it is refused upstream); a 7.2 interface line for the query and both error sites. Effort small; blast U7
and the front end.

### F3 (FIX-NOW, text; design; examples EXAMPLES-3, coverage COVERAGE-5, ruling RULING-3 (b) in part) Checker bodies cannot hold lookarounds or context nodes, and the trigger is aimed at pcrec's population
3.3 builds every checker "minus `look` (no nested checkers: row 3 declines nested lookarounds)" (:154). 6.1 (:266)
gives nested lookarounds and `^ $ \b \G` inside a body the trigger "the re-count shows such a population" (a pcrec
corpus count). A predicate `&`'s right operand is any filterable pattern. GFF §4.2: "Inside an operand, the same
product carries the other constructs". Example: `/x.*/ & /x(?!ab)../` has no construction (pgraph: WHOLE `xab`
FAILS, `xcd` HOLDS). The same lookahead in the HOST is constructible, which shows the gap is the checker side.
`^(A & B)` and a lookahead whose body is an `A_BOOL` are unspecified. Fix: state the builder's contract for a
nested body (the builder recurses once, look on, operand-context applied: F2), and give it a predicate trigger
("the first predicate program with a nested checker"). Door open: `chk` is an index, so a nested product is one
more checker.

### F4 (FIX-NOW, text + an owner sub-question; design, answer in category 2; ruling RULING-1, examples EXAMPLES-4, coverage COVERAGE-3) 5.4 decides and-edge-mark at the same place, and checker machines carry no marks
(i) 5.4 (:255) "Only `open`/`file` edges widen (`own` edges keep their set ... from `NState.mark`)" settles
and-edge-mark's answers AT THE PLACE. ARCH :84 says and-edge-mark "decides answers at the SAME place too". Two text
readings of 5.4 (ruling/joint.py): J1 contradicts the RULED `/(?i)${A & A}/`, A := `/(?-i)ab/` (`AB` FAILS); J2
is a fourth rule never put to the owner. Implemented as host-gated (examples), 5.4 equals side (a) `left` on
7 programs and 26 subjects, and differs from side (b) on `/(?i)${/ab/ & /(?-i)a./}/` (`AB`, `Ab`).
(ii) A checker is a minimized byte DFA (3.3); subset construction merges own and open edges. So 5.4's "JOINT step
(host and checkers together)" cannot read a checker edge's mark, and side (b) is not expressible as written.
(iii) 5.1 marks every class under an inline flag `own`, case-free ones included (`.`), while pgraph marks them
`open`. With 5.1's writer, `/(?i)${/(?-i)a./ & /ab/}/` WHOLE `aB` FAILS, while both pgraph sides HOLD. This is a new
sub-question the design decides implicitly.
(iv) ARCH collision 1 (a), ACCEPTED: "the set-1 product carries per-edge marks and the category-2 rule plugs in
without changing the product's shape". The subject's 5.1: "NFA: NO change in set 1"; `NState.mark` joins
dfamemo's key at U9. That is a second widening after U2, the retrofit G4 names. This CHANGES an accepted
obligation without saying so.
Fix: 5.4 designs both and-edge-mark sides as alternative step rules, flagged REQ-OPEN. 3.3 says how a checker
keeps marks under a live closure (e.g. built per closure state from the marked NFA). Carry `N_CLASS` `mark` and
its memo-key join at U2: byte-identical, since every mark is zero for pcrec-only patterns. Otherwise record the
deviation from ARCH (a) with its reason. ROUTE (iii) to the owner beside and-edge-mark. Blast: U2 (one field),
U9.

### F5 (DOC; design, category 2; examples EXAMPLES-5) `-i` narrowing over an `&`/`~` result has no construction
7.3's place-walk STOPS at WHERE_WRITTEN nodes and sets a closure field that only widens (:255, :314). hole-flags
(RULED) makes an explicit flag go both directions, and the 12-01 reading says narrowing reaches `file` edges. pgraph
models `/(?-i)${C}/`, C := lib(i) `/[a-z]x/ & /ax/`: AX F, ax H. The result itself is REQ-OPEN minus-i-over-result.
Fix: state that the stop set is per direction (widen: stop; narrow: the open question), and that both answers of
minus-i-over-result stay expressible (narrowing the host's `file` edges before the product gives side "left").
Door open.

### F6 (FIX-NOW, text; answer in category 2; examples EXAMPLES-6, ruling RULING-5 (iv)) A row-1 lookaround loses its origin at the port
Row 1 REPLACES the node with `A_CTX` at parse time (:95, :107-109). `eval_at` lives on A_LOOK and A_BOOL only
(:76, :314). A_CTX's set carries no mark. Today `build/pcrec '(?![ab]).'` -> `RX_ENGINE "dfa"` (re-run by the
coordinator), so `/(?i)${/(?![ab])./}/` WHOLE `A` HOLDS by the design's fields. Ruled and oracle answer: FAILS
(python `re` `(?i)(?![ab]).` on `A` -> None; the 12-01 manager answer quotes the same). The row-3 shape
(`x(?!ab)..`) keeps its origin and gives the ruled answers. Second consequence: a placed `i` can change row 1's
admission (UTF-8/UCP `k` gains U+212A). G2's "never re-decides" then collides with "evaluated where placed". Fix:
A_CTX from a lookaround keeps origin (its as-written `u.ctx.written`, S28, already exists), and the place-walk
re-runs the ONE table walk on the as-written node after placing. That is a second CALL of the one decision site,
not a second site; PR-2's sub-position is its home. Blast: U1 (field), U9.

### F7 (FIX-NOW, fold of later rulings; design; ruling RULING-3, restriction RESTRICTION-1/2/3/6, coverage COVERAGE-6) No restriction input: the engine is found as a RESULT, per artifact, with silent switches
The design's 3.7 "Predicate programs" lists refuse as one of four options. Its only exclusion is whole-artifact
`--engine=`. The overflow is `intern()`'s RESULT at offset 0 (run: `xyz|(?:a|b)*a(?:a|b){20}` `--engine=dfa` ->
"pattern offset 0"). Lockstep is sketched as "a rung between the product and the VM" (:208). 7.2 gives the front end
no restriction input.
Now RULED: vm-scope, the restriction mechanism in set 1, and restriction-targets (bundles + switches, override
either way, refusal naming the piece, what it needed, and the target/switch that would allow it).
What the design already has that fits (restriction PROBED-AND-HELD): row 3 vs row 4 is decided per node at the
port and recorded. The per-node mask column (2.1, 2.3 `engine_answer_rows[]`) is read before construction. A
structural VM need is reported with its node offset (run: `q(?:a|b)*a(?:a|b){20}(?<=foo)` -> offset 21).
Fix (text):
- 7.2: the front end compiles each referenced piece under a declared restriction.
- The mask column is that restriction's first per-node reader; its value set grows from engines to FORMS (plain
  DFA, priming, distance accepts, tags/ops, island alphabet, lockstep k, lazy, VM, VM checker part). It must
  support a switch turning a form off (FREEZE DRIFT).
- A (row, side) -> constructs table: restriction's six-row table.
- 3.7: a no-VM program's overflow is a compile error, never a decline. The refusal carries the artifact's count
  vs the cap, each checker's own minimized count (known first, 3.3) and the checkers' node offsets.
- Lockstep and lazy are target values, never rungs.
- List which existing rungs and switches (auto budget, computed-goto vs table, `drop-*`) a restricted compile
  must disable or report.
- Say that "regex text" in 3.7 means a pattern OUTSIDE any predicate program. The record supports no wider reading:
  the middle ground "regex text inside a program keeps PCRE's VM reach" was offered and not taken. ROUTE to main:
  ARCH question 4 (vm-fallback-regex-text) should be put to the owner with that scope stated.
Blast: 2.1, 2.3, 3.7, 7.2. No unit changes shape.

### F8 (FIX-NOW text + PLAN; design; coverage COVERAGE-2, ruling RULING-3 (b)) Unbounded `^A` and the "stays VM" rows meet first-build-engine (b) and vm-scope
first-build-engine (b) puts `^A` and the lookahead in the product into set 1. BB lookahead-obligation reads
"regex text and `^A` alike". The subject keeps unbounded lookahead bodies "on the VM" until U6 (:58, :224, :265),
whose gate is a pcrec census (the 88 capture-bodied patterns). Inside a no-VM program, every "stays VM" row
(:58, :128, :206, :265-267) is a compile error. So set 1's `^A` is only the bounded half, with no predicate
trigger. Fix (text): name the predicate's own trigger and unit for unbounded `^A`. PLAN for the design step:
coverage's suggested split admission. An unbounded forward lookahead needs `dist` only when a tentative accept can
carry it and the scan reports the end, which is statically decidable. WHOLE mode and non-path-final lookaheads
need no distance. Hand-reasoned, SUSPECTED: evaluate it, do not adopt it unread.

### F9 (FIX-NOW, interface text; design; coverage COVERAGE-1, COVERAGE-6, COVERAGE-7) Labels, label tests, conditions, `0`, the plain capture request and the modes have no carrier
The subject says "label" once (:36, a list) and never WHOLE/SEARCHED/FIND-ALL. Missing:
- BB label-tags-runtime (reset on entering a branching, last pass's own value): Part 4 has `N_TAG` OPEN/CLOSE only,
  no RESET, and no statement that a label is a tag-only node, not an `A_CAP`.
- label-test-in-product: a checker over a past stretch whose VERDICT is carried and read later, possibly under `!`.
  3.4 only KILLS at TEST.
- zero-in-set-one's `0` (RULED set 1: "a tag at the definition's start plus a checker ended at the condition's
  point"): it needs a non-discharging (peek) TEST, tested repeatedly in a loop, and a START at a definition's
  start.
- effects-capture's plain request (RULED set 1).
None of these closes a door, because the payload is an interned record. But 3.4's subsumption and finiteness
arguments are stated for `obl`/`dist` only, and a verdict member invalidates the subsumption as written.
Fix: Part 7 gains "7.5 labels and conditions" (verdict member, PEEK test, START-at-definition, RESET op, a label
as a tag-only node), with a trigger (the front end's first label test). 3.2 declares the payload as a member table
(member, merge rule, finiteness argument, readers), with the 5.4 closure flag as a row. The modes get one interface
sentence.

### F10 (FIX-NOW, one row; design; restriction RESTRICTION-4, coverage COVERAGE-6) The SPAN row has no VM-host column
2.1 shows no SPAN row (promised by U7, :332). `vm-checker` (:99) is for A_LOOK only, "placed, not built". A program
that opts into the VM (e.g. for vm-scope's own `/(\w)\1/`) and writes an `&` gets a VM artifact where the `&` has no
host. Fix: the SPAN row with VM column "none: refused, until `vm-checker` (BB vm-checker-call, category 2)". A
refusal's ways out must not list the VM for an `&` until then.

### F11 (FIX-NOW; answer if built as written; restriction RESTRICTION-5) A lookahead's forward reach is not declared, yet the reverse scan primes "by the row's column"
Row 3's reach is "0 (lookahead)" (:97), a BACKWARD reach (`pcrec_lb_raise`). 3.6 (:202) primes a reverse scan over
`subject[end .. min(n, end + reach))` with "reach = the row's column". Read literally, `bar(?=baz)`'s reverse
checker starts unprimed (hand-worked; no engine). This is also the fact a SIMD target needs. Fix: a (before, after)
reach pair, with 3.6 citing the forward half. 6.3's plant list gains "reverse priming skipped". Also general design
quality: SHARE with main for r126's merge.

### F12 (FIX-NOW, text; design, set 1; ruling RULING-4) The mark writer maps the compile option to `file`, but a literal's `/.../i` and an option hole's `i` are explicit (own)
5.1 (:236): `CASE_FILE` "when it came from the compile option (`.flags`)". Record: option-hole-explicit (RULED
2026-11-23, "an `i` given through an option hole is explicit"); core.md:288 counts `/.../i` as EXPLICIT; "a program
option is never explicit". A front end passing a literal's suffix as `.flags` would mark it weak, and
`/(?-i)${A}/`, A := `/abc/i`, would narrow A against "a flag the pattern writes for itself still wins". Hand-worked
from the quoted rules. Fix: 5.1 states three origins as parse INPUTS (file options -> FILE; the literal's own flags,
delimiter suffix and option-hole `i` -> OWN; none -> OPEN), and 7.2 names the split. PLAN (an owner question,
unasked): PCRE's `(?^)` reset clears `caseless` in literal text. Which mark does it write?

### F13 (DOC; doc/design; ruling RULING-5) REQ-OPEN is incomplete, and two "marked at its site" items have no site
- Dropped from ARCH :84: widened-labels (SUSPECTED decided by U5 + 5.4 together: a tagged closure reports the
  widened graph's first path, which is side (a)) and right-labels-pass (U6's rule).
- Not carried: r117 item 2 (a)/(b)/(c) (flag-over-text-and, flag-over-not-ahead, case-flag-mixed). flag-over-text-and
  is SUSPECTED decided: 1.3 gives `A_BOOL` "`eval_at` (as 1.2)", and 1.2 says "Regex text writes WHERE_PLACED". Say
  whether "as 1.2" means the field only.
- ahead-placement: its where-written side has no field on A_LOOK (only A_BOOL has a closure field, so 7.3 "setting
  their closure field" cannot apply to a where-written `^A`).
- look-label-past-stretch: no site (it belongs at U6 inside a SPAN; see F2).
- unused-definition-error: now RULED (FREEZE DRIFT); move it from routed to bound.
Fix: complete the REQ-OPEN list and give each item a site.

### F14 (DOC; doc; ruling RULING-6) The charter quote is cut at the clause the reading disputes
:224 quotes [ENG-LOOK] as "DROPPED (superset) and resolved ...". The source (plan.md row [ENG-LOOK] at ea003384b, verified) is
"DROPPED (superset — sound for end-finding) and resolved in the reverse pass or by the VM". Quote it whole and say
the reading corrects "sound for end-finding" for a forward DFA host under leftmost-first. Nits (text): D196 add. 2's
lowercase "declared" and its continuing ", each oracle-tested"; :280 calls D193's "Revisit-when" line a "Gate".

### F15 (NOTED, route to main/r126; maintenance; examples EXAMPLES-8) The subsumption plant's witness cannot reach its site
:192's witness class `(?:a(?=a*b))*` has an UNBOUNDED body, which row 3 declines. On 6 bounded loop lookaheads and
JSONL k=1..6, the subsumption changed no state count in examples' model: the finiteness comes from `obl` being a
set. Not a predicate need; a control that shares the admission gap. Relay to main for r126's merge.

## PROBED-AND-HELD (from the four files; counts there)

- Ruled case rows through 5.4 (examples, family 1): `(?i)${C}`, C := `[a-z]x & [A-Z]x`, matches nothing.
  `(?i)${A & A}` `AB` F. `[abAB]{2} & ~ab` `ab` H. `x(?!ab).. & x.*` `xab` H. 5 programs, 21 subjects, all ruled
  answers; min length 2. CLOSURE=0 flips 2 rows. The per-side closure 5.4 forbids is r121 F2's wrong one.
- Origin for a ROW-3 lookaround survives to the place-walk: `/(?i)${/x(?!ab)../}/` gives the ruled printed line;
  min length 3.
- `&` inside a loop, with F1's fix: 0 mismatches over 5,461 subjects each (all strings over `axb,` to length 6) vs
  python `re` and pgraph. The payload is finite as claimed: TEST drops a span before START re-enters.
- k-fold `&` / JSONL: the design's unminimized thread-list DFA has 85/193/435/955/2,051/4,291 states for k=1..6, vs
  the models' minimal 63/150/350/786/1,714/3,618 (GFF §6.3, recomputed). The ratio falls from 1.35 to 1.19. All are
  far under the 32,000 cap. Pre-minimization only.
- Untagged tentative accept + shadow + last-accept overwrite (3.4, :190's load-bearing READING): 639 built
  row-3-admissible patterns, 44,019 subjects, SEARCHED/WHOLE/FIND-ALL, 0/0/0 mismatches vs python `re`. The two
  plants of 6.3 give 2,393 and 4,887 SEARCHED mismatches (min length 1). WHOLE is not discriminated by those plants.
- Left-decides through the SPAN row: 14 runs = pgraph.
- U6's tagged-obligation paragraph agrees with ptags' split (pure vs labelled); nothing contradicts ptags' HAND
  answers.
- Rulings respected (ruling lens; 14 quotes verified word for word): first-build-engine (b) + who-orders-shared
  (Part 4's "whichever main orders first"); case-flag-by-spelling over flags-in-filter (via resolve-then-insert);
  hole-flags and "open covers file" (5.4 already widens `file`); explicit-case-category (5.3 refuses the explicit
  flag, U9 after the two questions); one-scope-rule / resolve-then-insert line 4 (7.1, 7.2); effects-capture plain
  request (Part 4/U5 site); left-decides (1.3 host = left).
- Restriction: row 3 vs row 4 is a declared, per-node, pre-construction choice. The one-product default does NOT
  make a pure-DFA SIMD target harder: one table per artifact is that target's preferred shape, and each new
  emitted construct generalizes one pcrec already emits. The atomic discharge cannot smuggle a VM in. The
  vm-fallback confirm side agrees with vm-scope for patterns outside a program.

## By-id completeness

| critic id | consolidated |
|---|---|
| RULING-1 | F4 |
| RULING-2 | F2 |
| RULING-3 | F7 (a, c), F8 (b), F3 (b, in part) |
| RULING-4 | F12 |
| RULING-5 | F13; (iv) -> F6 |
| RULING-6 | F14 |
| EXAMPLES-1 | F1 |
| EXAMPLES-2 | F2 |
| EXAMPLES-3 | F3 |
| EXAMPLES-4 | F4 |
| EXAMPLES-5 | F5 |
| EXAMPLES-6 | F6 |
| EXAMPLES-7 | F2 (a) |
| EXAMPLES-8 | F15 |
| RESTRICTION-1, -2, -3, -6 | F7 |
| RESTRICTION-4 | F10 |
| RESTRICTION-5 | F11 |
| COVERAGE-1 | F9 |
| COVERAGE-2 | F8 |
| COVERAGE-3 | F4 (iv), (ii) |
| COVERAGE-4 | F2 (c) |
| COVERAGE-5 | F3 |
| COVERAGE-6 | F7, F9 (modes), F10 |
| COVERAGE-7 | F9 (payload member table) |

Proposed disposition count: FIX-NOW 11 (F1, F2, F3, F4, F6, F7, F8, F9, F10, F11, F12), DOC 3 (F5, F13, F14),
NOTED 1 (F15). PLAN parts inside FIX-NOW items: F8's split admission (design step to evaluate), F12's `(?^)` question.
Owner questions to queue: F4 (iii), the mark of a case-free edge under an inline flag, beside and-edge-mark; F12,
the mark `(?^)` writes. Route to main: F7's scope sentence for ARCH question 4; F11 and F15 for r126.

## Which lens caught what

- Answer-level findings: examples found F1, F2 (b) and F6. Ruling found F2 (a) with python `re`. Restriction found
  F11 by text.
- operand-context (F2) was reached by three lenses from three sides. Case marks on checkers (F4) were also
  reached by three.
- Owner-question decisions (F4, F13) came from ruling. Missing carriers (F9) came from coverage. The restriction
  fold (F7) came from restriction and ruling.

## Lessons for the guide (proposed; details in `.coord/process.md`)

- Pre-created findings files: put the `CRITIC COMPLETE` marker under its own `## End` heading. This round, coverage's
  empty PROBED-AND-HELD passed lanecheck's nonempty check because the marker line sat under it.
- predicate_rounds.md: in a predicate-needs round on a main design, `core/filters/operand-context` (anchors,
  lookarounds and label reads at an operand's edge) is a standing drill root assigned to ONE lens. It was found by
  three lenses here.
- A design-mode round on a prose mechanism: let ONE lens build the rule-from-text simulator first
  (examples/design.py was the round's most productive tool).
- While the predicate branch is live, re-diff the record at each critic return. Two rulings landed mid-round and
  were found only at hand-back.

## A D27 spec-first author

RECOMMENDED for U2 and U7: tests from the promise (the ruled printed `&`/`~` lines in core.md, the operand-context
cases of F2, the row-3 lookaround cases), written blind to `src/`. The subject already names one for U2; extend it
to U7's SPAN row.

## Files

`review/` holds the four critic files, COMMON and the briefs. Coordinator notes: `.coord/process.md` (agents,
verification calls, drift, process observations, proposed changes). Evidence re-runs: `.coord/*.out`.
