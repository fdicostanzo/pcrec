# Review r130 gfdesign-pred2: [GRAPH-FORM] design rev 1, predicate-needs light re-check (dispositions RULED)

For filing as `docs/dev/reviews/2026-12-01-r130-gfdesign-pred2.md`. Single critic, read-only. Scripts and outputs
beside this file in `$PCREC_TMPDIR/scratch/crit-gfdesign-pred2/` (copy into a sibling directory when filed).

## Subject and freeze

- SUBJECT: `docs/design/graph_form.md` PROPOSED rev 1, read at main merge 29ea9b08a
  (`git show 29ea9b08a:docs/design/graph_form.md`, saved as `graph_form_rev1.md`, 574 lines). Line cites below are
  that file's (`:N`).
- REQUIREMENTS: r125 (`docs/dev/reviews/2026-12-01-r125-gfdesign-pred.md`, F1-F15 and "Dispositions RULED"), its
  `examples/design.py` and `ruling/joint.py`; the record `COND-FAMILY.md` on lane/pred-rev28 (9818a10ab at read; the
  2026-12-01 entries at its lines 13955-14059); `building_blocks.md` and `core.md` on the same branch; pgraph
  (`docs/dev/lanes/predgraph1_evidence/pgraph.py`, identical on main and lane/pred-rev28: `git diff --stat` empty).
- Context only: r126 "Manager rulings".
- Not read (DENYLIST honoured): `docs/dev/lanes/graphdesign2*`, every r129 file, git log bodies.
- Tools: `python3 -I` under `timeout`; `build/pcrec` of the main tree (binary dated Nov 24 21:25) on single patterns;
  the writer's literal model `docs/design/graph_form_model/one.py` (one call, F11).

## Method

`design_rev1.py` is r125's `examples/design.py` (rev 0's rules implemented from the text) copied to scratch and updated
to rev 1's text where rev 1 changed it. Its header lists every rule and its rev 1 line:
- the resolution table with the SPAN rows first, `span-pending | any | kept` (:237-244);
- SPAN TEST (:233);
- the 2.1 table's first match (:134-137): a single-character body is `ctx-node` -> A_CTX, which reads the SUBJECT's
  adjacent byte (as today's context atom does); a bounded multi-character body is `product`: an upcoming obligation,
  or a consumed-side checker over the bytes already read;
- 1.3's operand-context anchors rule (:119): SPAN checker bodies are built with the stretch's ends, through pgraph's
  `region_dfa`;
- the 7.2 formability query implemented LITERALLY (:474);
- the END view (:246), ACCEPT/priority (:250-258) and the forward subsumption "WHATEVER their dist" (:262).

Mutated arms are named in each output line (`RES_MODE`, `HOST_ANCHOR`, `SUBRULE`, `SUBSUME`). References:
- pgraph (`ref_pgraph.py`, mark rule `left`);
- python `re` (`python_re.out`, `run_f8.py`, `run_f4_rev1.py`);
- today's `build/pcrec` (`pcrec_engines.out`).

## Table: r125 F1-F15 against rev 1

| F | status | rev 1 lines | note |
|---|---|---|---|
| F1 span rows first | APPLIED | :235-244 | Witnesses run: all three give the ruled answers; rev 0's order reproduces the defect (W-1) |
| F2 operand-context | PARTLY | :119, :233, :474 (and 3.3 :220) | (a) Anchors in a checker: APPLIED as a rule, run correct (W-2). Anchors in the HOST: the rule is stated but no construction is given (N2). (b) A multi-character lookahead pending at TEST is refused (W-2). The named witness `/a(?=b)/ & /a/` is NOT refused: its `(?=b)` lowers by `ctx-node` to A_CTX, which the query never sees (N1). (c) The query exists and runs on every definition, but its predicate misses A_CTX and the reach of a consumed-side checker (N1) |
| F3 nested bodies | APPLIED | :120, :220, :412 | Contract "recurse once, look on, operand-context applied" plus a predicate trigger. See N2 for the anchor-only bodies the ruled `&` line needs |
| F4 marks | APPLIED | (i) :395-398; (ii) :221; (iii) :59, :374; (iv) :189, :375, U2 :519 | Both and-edge-mark sides are designed as step rules. The side (a)/(b) split agrees with pgraph `left`/`either` on `/(?i)${/ab/ & /(?-i)a./}/` `AB` (r125 `f12_ref.out`: left H, either F). Case-free mark: REQ-OPEN. Marks reach checkers only at U9 (doubled alphabet); this matches "U9 adds no NFA or key field" |
| F5 minus-i-over-result | APPLIED | :60, :400, :481 | The stop set is per direction; both answers are expressible |
| F6 row-1 origin | APPLIED | :106-108, :481 | Run (W-3): `/(?i)${/(?![ab])./}/` WHOLE `A` FAILS under rev 1 (the table walk re-run on the as-written node); the rev-0 arm HOLDS |
| F7 restriction | APPLIED | :50, :52, :56, :283, :286-293, :473, :497-499 | Scope sentence, subtraction, refusal content, overflow = error, lockstep/lazy as target values, the rung list, all present. See N4 (section room), N5 (default target content), N8 |
| F8 unbounded `^A`, split admission | APPLIED | :361, :476 | The split was evaluated, not adopted unread. "WHOLE only" HOLDS (W-4), with caveats N3 and N7 |
| F9 labels/conditions/modes | APPLIED | :199-209, :476, :487-495 | Member table, PEEK, START-at-definition, RESET, modes. Nit N10 |
| F10 SPAN VM column | APPLIED | :138 | "REFUSED until `vm-checker`". The refusal text's ways-out are not restated for `&`; the 3.7 refusal shape covers it |
| F11 forward reach | APPLIED | :136, :145, :277, :313, :446 | Run (W-5): the writer's model gives `bar(?=baz)` `barbaz` (0, 3) under rev 1, nomatch with `rev_prime=False`; python `re` (0, 3) |
| F12 three origins | APPLIED | :374, :475 | `(?^)` queued (:59, :574) |
| F13 REQ-OPEN complete | PARTLY | :54-67, :111-112, :116, :494 | Every item has a site. widened-labels is still "SUSPECTED decided by U5 + 5.4", and its other side is not designed (N9) |
| F14 charter quote | APPLIED | :362, :99 | Quoted whole. :427 still says "Gate" before citing D193's "Revisit when" (trivial) |
| F15 subsumption plant | APPLIED | :265 | Moved to U6, with a bounded-witness clause |

Count: 13 APPLIED, 2 PARTLY (F2, F13), 0 NOT APPLIED, 0 CHANGED.

## Owner questions: does rev 1 decide any?

| question | rev 1 | verdict |
|---|---|---|
| and-edge-mark | both sides as step rules (:395-398) and checker construction for each (:221) | not decided |
| minus-i-over-result | per-direction stop set; both answers expressible (:400) | not decided |
| case-free-class-mark (r125 F4 (iii)) | REQ-OPEN at 5.1 (:374): "the evidence model's side is not chosen here" | not decided |
| `(?^)` mark (r125 F12) | queued (:59, :374) | not decided |
| widened-labels | "SUSPECTED decided by U5 + 5.4 ... recorded as REQ-OPEN, not decided" (:64, :494) | decided BY CONSTRUCTION, acknowledged; other side undesigned (N9) |
| right-labels-pass | site U6 (:494) | not decided |
| ahead-placement | `eval_at` + closure on A_LOOK (:111-112) | not decided |
| flag-over-text-and | "as 1.2" = the FIELD only (:116, :65) | not decided |
| flag-over-not-ahead, case-flag-mixed | listed at 1.3 (:65) | not decided |
| restriction-per-section (an IDEA) | room claimed per node (:52, :497-499) | not decided, but the room is on the wrong axis (N4) |
| restriction-per-definition (manager's reading (3) of restriction-targets: "a later question") | not named; "ONE value per referenced piece" (:499) | not decided; room exists (each piece carries its own value); NOTED |

Outside the list, rev 1 states the whole-library scope of the formability check as RULED (:474). The record has it
as the owner's LEAN plus the manager's reading (N8).

## Main's claims checked

- **"the case mark rides from U2"**: HOLDS. `N_CLASS` gains `CaseMark mark` at U2, zero until U8, and joins
  dfamemo's key in the same change (:189, :212, :375, U2 row :519). ARCH collision 1 (a): U9 adds no NFA or key field
  (:189). Checkers carry marks only from U9, through the doubled alphabet (:221). That alphabet refines the partition
  (3.5); it is not a key change.
- **"one restriction input with room for a per-section restriction"**:
  - ONE INPUT: HOLDS against each record entry:
    - vm-scope "wide", the program specifies: :50, :286-287.
    - size-policy "the important part is the restriction mechanism", silent-lockstep lean NOT adopted: :290.
    - unused-definition-error "an error ... definitions AND loaded libraries": :474, with the scope caveat N8.
    - restriction-targets, bundles overridden "in either direction", the refusal names piece/need/target-or-switch:
      :286.
  - PER-SECTION ROOM: does NOT hold as drawn (N4). Rev 1 hands "a narrower value to the nodes of that section".
    The owner's sections (candidate search, prematch, finalizer) are STAGES of one artifact over the SAME nodes, so
    room per node is not room per stage.
  - The correction "the section names are his": complied with. Rev 1 uses none of pcrec's names for them (:52
    "however sections are drawn"). But 7.6 (:499) defines a section as a set of nodes, which is itself a reading of
    his names.
- **"F8's split admission valid for WHOLE mode only"**: HOLDS on answers (W-4). Python `re`:
  - SEARCHED: `a(?=b*c)b` reports (0, 2) for every `a b^k c`, so the tentative accept's distance is k, unbounded.
  - FIND-ALL `abbcabbbbbc` gives [(0, 2), (4, 6)].
  - Rev 1's rules: the SEARCHED machine (dist carried) reaches the 400-state cap on `a(?=b*c)b`, `a+?(?=a*b)`,
    `(?:a(?!b*c))*` and `(?:ab?(?=b*c))+`. The WHOLE machine (dist absent) has 4/4/4/5 states.
  - The same machines give 0 mismatches against python `re` over 1,093 subjects each (SEARCHED, FIND-ALL, WHOLE).
  - Caveats: N7 (the mode is the caller's choice at match time) and N3 (the WHOLE end must be decided inside the
    machine, or the forward subsumption loses whole matches).

## Dispositions RULED (predicate manager, 2026-12-01)

Every proposed disposition ACCEPTED: F1-F15 statuses as tabled (13 APPLIED; F2 and F13 PARTLY, completed by N1, N2
and N9); FIX-NOW N1 (formability by REACH, not position; no `\b` in the "stretch's ends" list), N2 (a host-side anchor
construction; anchor-only operand bodies in U7's scope), N4 (room per MACHINE ROLE / stage, beside per piece; his
section names stay placeholders), N6 (finer span-pending rows); DOC N3, N7, N8, N9, N10; NOTED as listed. OWNER
QUESTION N5 (default-target-extras: does the default "pure fixed DFA" admit priming tables and tentative-accept
distances), queued with the lean "include both". Critic scripts and outputs: `2026-12-01-r130-gfdesign-pred2/`.

## New findings (rev 1)

### N1 (answer; PROPOSED FIX-NOW) The 7.2 formability query misses A_CTX and consumed-side reach. Operand-context's own examples build and read outside the stretch

The query is "exists a thread at a SPAN TEST with a non-span obligation pending, or a CONSUMED-side checker or `A_CTX`
crossed before the host's first byte" (:474). Two shapes escape it:
- A width-1 lookaround in an operand. The table is first-match, and `ctx-node` comes first (:134), so `(?=b)` in
  `/a(?=b)/ & /a/` becomes A_CTX. Today's binary does the same: `a(?=b)` gives `RX_ENGINE "dfa"`, while
  `a(?=bc)` gives `"vm"`. A_CTX creates no obligation, so nothing is pending at TEST, and it is crossed after the
  host's first byte. So the query passes, and the upcoming view reads the subject byte AFTER the stretch. The same
  applies to `\b` anywhere but the host's start.
- A consumed-side checker crossed AFTER the first byte whose reach exceeds the bytes read since START:
  `(?<=xa)` in `/a(?<=xa)/ & /a/`.

Rev 1 also puts `\b` among the context nodes that "lower to the STRETCH's ends" (:119). The ruling's own words are
"word boundaries \b cannot be at pattern edges for the filter side ... should be a compile issue" (core.md, the
operand-context section).

Runs (rev 1's rules, `run_witnesses.out`; reference pgraph `ref_pgraph.out`):

```
RES_MODE=rev1 HOST_ANCHOR=subject | /a(?=b)/ & /a/             | query: formable | 'ab': WHOLE F SEARCHED (0, 1) FIND-ALL [(0, 1)]
RES_MODE=rev1 HOST_ANCHOR=subject | /a(?=bc)/ & /a/            | query: REFUSED operand-context (a non-span obligation pending at SPAN TEST) | ...
RES_MODE=rev1 HOST_ANCHOR=subject | /a\b/ & /a/                | query: formable | 'a ': SEARCHED (0, 1) FIND-ALL [(0, 1)] | 'ab': SEARCHED None FIND-ALL []
RES_MODE=rev1 HOST_ANCHOR=subject | /ab\b/ & /a.*/             | query: formable | 'ab ': SEARCHED (0, 2) FIND-ALL [(0, 2)] | 'abc': SEARCHED None FIND-ALL []
RES_MODE=rev1 HOST_ANCHOR=subject | /a(?<=xa)/ & /a/           | query: formable | 'xa': SEARCHED (1, 2) FIND-ALL [(1, 2)] | 'ya': SEARCHED None FIND-ALL []
RES_MODE=rev1 HOST_ANCHOR=subject | /(?<=a)b/ & /b/            | query: REFUSED operand-context (A_CTX crossed before the host's first byte) | ...
left   /a(?=b)/ & /a/               ERROR operand-context (operand-context: a lookahead may read past the operand's end)
left   /a(?<=xa)/ & /a/             ERROR operand-context (operand-context: a lookbehind may read before the operand's start)
left   /a\b/ & /a/                  ERROR operand-context (operand-context: a lookahead may read past the operand's end)
```

`/ab\b/ & /a.*/` is the operand of the unused-definition-error ruling's own example (`B := /ab\b/ & /a.*/`, "B breaks
core/filters/operand-context"). Rev 1's query forms it, and the brief's F2 witness `/a(?=b)/ & /a/` builds. Minimum
witness length 2.

Fix shape:
- State the query by REACH, not by position: per path, a consumed-side reader (A_CTX's previous-byte view or a
  checker) crossed with fewer bytes since START than its BYTES BEFORE reach, or an upcoming reader (an A_CTX
  upcoming view, or an obligation) still unresolved at TEST. This is pgraph's per-path "might look outside" rule
  (`product`: a pending obligation at the stretch end, a mixed lookbehind answer at the start).
- Or route every lookaround and `\b` inside an operand through the `N_CHK` route (no `ctx-node` row inside an
  operand), so that the query's obligation clause sees it.
- Remove `\b` from :119's "lowers to the STRETCH's ends" list.

Blast: 7.2, 1.3, the U7 SPAN row. Effort small (text).

### N2 (answer if built as written; PROPOSED FIX-NOW, text) Anchors in the HOST have no construction, and anchors in a checker body ride a deferred contract

:119 says that inside the host as well as the checker, `^ $ \A \z \Z` lower to the stretch's ends. Only the checker
gets a construction: START/END views at the SPAN pair (:119, :220). The host lowers IN PLACE (:188, "an `N_CHK` pair
... around the host's fragment"), so a host `$` is the subject's context view.

What the host needs is an end-of-span fact ("no byte between here and TEST"), which neither the context atom nor 3.4's
tables carry. If it is modelled as a pseudo obligation that dies on any byte, the 7.2 query, as written, refuses it
as a non-span obligation pending at TEST.

Runs (`run_witnesses.out`):

```
RES_MODE=rev1 HOST_ANCHOR=subject | x${/a$/ & /a/}y            | query: formable | 'xay': WHOLE F SEARCHED None FIND-ALL []
RES_MODE=rev1 HOST_ANCHOR=stretch | x${/a$/ & /a/}y            | query: formable | 'xay': WHOLE H SEARCHED (0, 3) FIND-ALL [(0, 3)]
left   /x${/a$/ & /a/}y/            'xay': WHOLE H SEARCHED ('xay', 0) FIND-ALL [('xay', 0)]
```

The ruled answer HOLDS (pgraph; python `re` with the subject reading, `x(?:a$)y`, gives None). Separately, a checker
body with only anchors (`/^\d$/`) is a "body that holds a context node" (:120), so its build waits on "the first
predicate program with a nested checker". But `/\d+/ & /^\d$/` is core/filters/and's RULED printed line, and that
piece is set 1 (BB checker-product).

Run with the stretch views built (`RES_MODE=rev1`):

```
/\d+/ & /^\d$/ | '1': WHOLE H ... | '12': WHOLE F ... | 'a12 1': WHOLE F SEARCHED (1, 2) FIND-ALL [(1, 2), (2, 3), (4, 5)] | '12 3': ... FIND-ALL [(0, 1), (1, 2), (3, 4)]
```

This equals the ruled line. Python `re`'s subject reading `(?=^\d$)\d+` on `a12 1` gives None.

Fix shape:
- Give a host-side anchor its construction. One option is a span-relative view: the SPAN START/TEST pair already
  marks the two points, so `^` holds iff no byte since START, and `$` iff the next crossing is TEST, as an `N_CHK`
  member of the SPAN pair. It must be exempt from the query's "pending at TEST" clause.
- Put anchor-only operand bodies in U7's scope, not behind the nested trigger.

### N3 (answer if WHOLE is evaluated by an end filter; PROPOSED DOC, one sentence + a witness) The forward subsumption "WHATEVER their dist" (:262) is sound only where the END is chosen inside the machine

Rev 1 dropped rev 0's equal-dist exception (:262). That is right for the leftmost-first SEARCHED machine: r125's
family-4 pool re-run under rev 1 gives 0 SEARCHED and 0 FIND-ALL mismatches.

7.2 maps WHOLE onto "an anchored-both-ends build (end = n ...)" (:476), but 3.4's direction column has no WHOLE row.
If WHOLE keeps the accept whose end is n after the fact (prune off, as r125's and this model's `wholerun` do), the
higher-priority tentative accept with a shorter end drops the lower thread that ends at n.

Runs:

```
PLANT= SUBSUME=True RES_MODE=rev1 seed=125: {'pats': 400, 'built': 322, 'subj': 22162, 's_mis': 0, 'w_mis': 85, 'f_mis': 0, 'minlen': 1}
PLANT= SUBSUME=True RES_MODE=rev1 seed=7: {'pats': 400, 'built': 317, 'subj': 21857, 's_mis': 0, 'w_mis': 46, 'f_mis': 0, 'minlen': 1}
== SUBSUME=0
PLANT= SUBSUME=False RES_MODE=rev1 seed=7: {... 'subj': 21857, 's_mis': 0, 'w_mis': 0, 'f_mis': 0, 'minlen': None}
== SUBRULE=rev0
PLANT= SUBSUME=True RES_MODE=rev1 seed=7: {... 'subj': 21857, 's_mis': 0, 'w_mis': 0, 'f_mis': 0, 'minlen': None}
SUBRULE=rev1 WHOLE mismatch: pattern '(?:a|ab)(?!ab)' subject 'ab' python re fullmatch True, rev 1 rules False
SUBRULE=rev0: 0 mismatching patterns
```

With `\z` INSIDE the machine before ACCEPT, the shorter thread dies before it can subsume (hand-worked). Fix: add a
WHOLE row to 3.4's direction column, "end anchor inside the machine; the forward rule then holds", and put
`(?:a|ab)(?!ab)` WHOLE `ab` (holds) in 6.3's oracle. The same note applies to FIND-ALL's not-empty retry (PCRE's
loop, core/model/modes): it must be a machine property, not a post-filter. Not run; hand-worked.

### N4 (design, owner IDEA room; PROPOSED FIX-NOW, text) Room for per-section restrictions is drawn per NODE, but the owner's sections are STAGES over the same nodes

:52 and :497-499 leave room by reading the restriction "per referenced piece and per node", with "a section's
restriction is a narrower value handed to the nodes of that section". The idea's words: "the candidate search,
prematch, and finalizer ... use a GPU to search candidates and maybe prematch then finalize in main memory using vm".
That is three machines over the same pattern, not three groups of its nodes. The manager's reading (3) makes the point
sharper: a program whose meaning needs the VM still puts its search on a pure-DFA target, through a regular
over-approximation.

Rev 1's per-node refusal "a `lookaround`-row node under a restriction without the VM is a compile error at the port's
walk" (:287) fires before any machine role is known. Under a staged restriction it would refuse a program whose
finalizer is allowed the VM.

Not answer-level, and the idea is unruled. But the room as stated forecloses that reading. Fix: room per MACHINE ROLE
(the search, prematch and finishing machines a build makes; S21's ladder and the S1M roles) beside per piece. The
per-node check then becomes "the restriction of every machine that must evaluate this node exactly". Keep his names
as placeholders (the correction).

### N5 (owner question; PROPOSED owner question, with a lean) What the DEFAULT target admits: does "pure fixed DFA" include priming tables and tentative-accept distances?

restriction-targets RULED the lean, whose set-1 default is "pure fixed DFA". Rev 1 says "a pure-DFA target MAY exclude
the product's run-time extras (`primed` priming, the distance column)" (:289), and decides neither way.

If the default excludes them, the default refuses set 1's `^A` (first-build-engine (b)) in SEARCHED and FIND-ALL,
because a bounded lookahead's tentative accept needs `adist`. It also refuses every lookbehind of byte reach > 1
(`primed`). If it includes them, a SIMD-target bundle has to subtract them by switch.

The answers are identical either way; only what compiles differs. Lean: the default includes both, since they are
fixed tables of a DFA (no run-time construction), with a SIMD target that subtracts them by name. Neither the design
nor the record settles this, so it should be asked.

### N6 (cost; PROPOSED FIX-NOW, two rows) `span-pending | any | kept` (:239) keeps threads whose span checker is DEAD until TEST

The rows can be finer and still sound: dead is absorbing. (span, pol = in, dead) means the thread dies; (span,
pol = out, dead) means discharged, because its TEST passes (hand-worked); otherwise kept.

The answers are unchanged, but pre-minimization states grow, and the 32,000 cap is `intern()`'s count before
minimization (:283), so programs overflow earlier.

Runs (`run_spancount.out`, rev 1 vs the early-death arm):

```
RES_MODE=rev1     /(?:[a-z]+,)+/ & /a[a-z,]*/  SEARCHED states 38
RES_MODE=rev1     /.*/ & /a.{3}/               SEARCHED states 18
RES_MODE=rev1     /[a-z]+/ & /b.*/             SEARCHED states 6
RES_MODE=rev1die  /(?:[a-z]+,)+/ & /a[a-z,]*/  SEARCHED states 9
RES_MODE=rev1die  /.*/ & /a.{3}/               SEARCHED states 9
RES_MODE=rev1die  /[a-z]+/ & /b.*/             SEARCHED states 3
```

Answers are identical over 3,906 subjects for each of 5 programs (equal sha256 per program in both arms). r125's
JSONL counts were taken with early death, so rev 1's table does not reproduce them.

### N7 (design; PROPOSED DOC) The WHOLE-mode admission needs the mode at COMPILE time, and the record makes it the caller's

core/model/modes: "The program's final pattern is SEARCHED, or WHOLE when the caller matches a whole value". Each
ruled printed line gives all three modes for one program.

Rev 1's "mode-conditioned admission conjunct on the `product` row" (:361, :476) leaves two things open: how the
compile knows the mode, and what a SEARCHED call on a WHOLE-only artifact does. The options are a mode as a compile
input (a WHOLE-only artifact, its SEARCHED entry refused), or the conjunct applying only to places whose mode the
program FIXES ("a nested place fixes its own text and mode"). Fix: one sentence naming which, at 7.2's modes bullet.

### N8 (doc; PROPOSED DOC) 7.2 states the whole-library formability scope as RULED

:474 says "It runs on EVERY definition, including unused library ones (unused-definition-error, RULED: an error;
libraries checked)". The record RULED "an error" and "definitions AND loaded libraries". Whole library vs referenced
components is a QUESTION with his LEAN (whole), plus the manager's two-scope reading told to him. Label the whole-library
scope as that lean/reading, as :473 already does for the level check.

### N9 (doc; PROPOSED DOC) widened-labels is still decided by construction with its other side undesigned

:64 and :494 record it as REQ-OPEN but SUSPECTED decided (U5 + 5.4 give side (a)). For and-edge-mark, rev 1's own
answer to the same situation was to design both sides as alternative rules. Either do that here (the seam that a
side-(b) answer would change), or say that this design decides it, and route it. It is low priority: BB moves
widened-labels to category 2 with explicit-case-at-place.

### N10 (doc nit; PROPOSED DOC) 3.4's forward subsumption names only `obl`; the member table says the other members merge "equal only"

:262 drops (s, P2) when "P1's obligations [are] a subset of P2's". The member table (:201-207) gives `tags` "never
merged", and `clos` and `verdict` "equal only". Say in :262 that subsumption needs the other members equal (r125 F9:
"a verdict member invalidates the subsumption as written").

### NOTED

- restriction-per-definition: not named. The shape ("ONE value per referenced piece", :499) leaves room for a piece's
  own declared need.
- The early-death difference (N6) also explains why rev 1's state counts and r125's JSONL counts will not match.

## Witness runs (pasted from output; scripts beside this file)

W-1 / W-2 / W-3 (`run_witnesses.py`, `run_witnesses.out`, excerpts; `PTREE=/home/pcrec/projects/pcrec`):

```
== F1 (span rows first)
RES_MODE=rev1 HOST_ANCHOR=subject | /a/ & /b*/                 | query: formable | 'a': WHOLE F SEARCHED None FIND-ALL []
RES_MODE=rev1 HOST_ANCHOR=subject | /a/ & ~/b*/                | query: formable | 'a': WHOLE H SEARCHED (0, 1) FIND-ALL [(0, 1)]
RES_MODE=rev1 HOST_ANCHOR=subject | /ab/ & /a/                 | query: formable | 'ab': WHOLE F SEARCHED None FIND-ALL []
RES_MODE=rev1 HOST_ANCHOR=subject | /\d+/ & ~/7\d*/            | query: formable | '123': WHOLE H SEARCHED (0, 3) FIND-ALL [(0, 3)] | '712': WHOLE F SEARCHED (1, 3) FIND-ALL [(1, 3)] | 'a7 12': WHOLE F SEARCHED (3, 5) FIND-ALL [(3, 5)] | '7 12 77 37': WHOLE F SEARCHED (2, 4) FIND-ALL [(2, 4), (8, 10)]
RES_MODE=literal HOST_ANCHOR=subject | /a/ & /b*/                 | query: formable | 'a': WHOLE H SEARCHED (0, 1) FIND-ALL [(0, 1)]
RES_MODE=literal HOST_ANCHOR=subject | /a/ & ~/b*/                | query: formable | 'a': WHOLE F SEARCHED None FIND-ALL []
RES_MODE=literal HOST_ANCHOR=subject | /ab/ & /a/                 | query: formable | 'ab': WHOLE H SEARCHED (0, 2) FIND-ALL [(0, 2)]
== F2 (operand-context)
RES_MODE=rev1 HOST_ANCHOR=subject | /\d+/ & /^\d$/             | query: formable | '1': WHOLE H SEARCHED (0, 1) FIND-ALL [(0, 1)] | '12': WHOLE F SEARCHED (0, 1) FIND-ALL [(0, 1), (1, 2)] | 'a12 1': WHOLE F SEARCHED (1, 2) FIND-ALL [(1, 2), (2, 3), (4, 5)] | '12 3': WHOLE F SEARCHED (0, 1) FIND-ALL [(0, 1), (1, 2), (3, 4)]
RES_MODE=rev1 HOST_ANCHOR=subject | x${/a$/ & /a/}y            | query: formable | 'xay': WHOLE F SEARCHED None FIND-ALL []
RES_MODE=rev1 HOST_ANCHOR=stretch | x${/a$/ & /a/}y            | query: formable | 'xay': WHOLE H SEARCHED (0, 3) FIND-ALL [(0, 3)]
RES_MODE=rev1 HOST_ANCHOR=subject | /a(?=b)/ & /a/             | query: formable | 'ab': WHOLE F SEARCHED (0, 1) FIND-ALL [(0, 1)]
RES_MODE=rev1 HOST_ANCHOR=subject | /a(?=bc)/ & /a/            | query: REFUSED operand-context (a non-span obligation pending at SPAN TEST) | 'abc': WHOLE F SEARCHED (0, 1) FIND-ALL [(0, 1)]
== F6 (row-1 lookaround keeps its origin; the place-walk re-runs the table walk on the as-written node)
RES_MODE=rev1 HOST_ANCHOR=subject | /(?i)${/(?![ab])./}/ rev 1 (re-walk after placing)  WHOLE A:F a:F c:H C:H
RES_MODE=rev1 HOST_ANCHOR=subject | /(?i)${/(?![ab])./}/ mutated: origin lost (rev 0)   WHOLE A:H a:F c:H C:H
```

These are checked against the ruled and modelled answers below. F1: `/a/ & /b*/` `a` F, `/a/ & ~/b*/` `a` H,
`/ab/ & /a/` `ab` F (pgraph). The ruled `\d+ & ~7\d*` lines are SEARCHED `a7 12` -> `12`@3 and FIND-ALL `7 12 77 37`
-> [`12`@2, `37`@8]. F2 (a): the ruled `/\d+/ & /^\d$/` line. F2 (b): pgraph gives ERROR operand-context, while rev 1
forms `/a(?=b)/ & /a/` (N1) and refuses `/a(?=bc)/ & /a/`. F6: the ruled answer is A F.

pgraph reference (`ref_pgraph.py`, `ref_pgraph.out`, excerpt):

```
left   /a/ & /b*/                   'a': WHOLE F SEARCHED None FIND-ALL []
left   /a/ & ~/b*/                  'a': WHOLE H SEARCHED ('a', 0) FIND-ALL [('a', 0)]
left   /ab/ & /a/                   'ab': WHOLE F SEARCHED None FIND-ALL []
left   /\d+/ & /^\d$/               '1': WHOLE H SEARCHED ('1', 0) FIND-ALL [('1', 0)] | '12': WHOLE F SEARCHED ('1', 0) FIND-ALL [('1', 0), ('2', 1)] | 'a12 1': WHOLE F SEARCHED ('1', 1) FIND-ALL [('1', 1), ('2', 2), ('1', 4)] | '12 3': WHOLE F SEARCHED ('1', 0) FIND-ALL [('1', 0), ('2', 1), ('3', 3)]
left   /x${/a$/ & /a/}y/            'xay': WHOLE H SEARCHED ('xay', 0) FIND-ALL [('xay', 0)]
left   /a(?=b)/ & /a/               ERROR operand-context (operand-context: a lookahead may read past the operand's end)
left   /(?i)${/(?![ab])./}/         'A': WHOLE F SEARCHED None FIND-ALL [] | 'a': WHOLE F SEARCHED None FIND-ALL [] | 'c': WHOLE H SEARCHED ('c', 0) FIND-ALL [('c', 0)] | 'C': WHOLE H SEARCHED ('C', 0) FIND-ALL [('C', 0)]
left   /b/ & /(?<=a)b/              ERROR operand-context (operand-context: a lookbehind may read before the operand's start)
left   /(?<=a)b/ & /b/              ERROR operand-context (operand-context: a lookbehind may read before the operand's start)
```

python `re` (`python_re.out`):

```
subject-anchor reading (?=^\d$)\d+ SEARCHED a12 1 -> None
x(?:a$)y WHOLE xay (subject anchor, in place) -> None
(?i)(?![ab]). WHOLE A -> None ; (?![ab]). WHOLE A -> <re.Match object; span=(0, 1), match='A'>
a(?=b) SEARCHED ab (the outside byte read) -> (0, 1)
```

today's `build/pcrec` (`pcrec_engines.out`):

```
ab\b rc=0 #define RX_ENGINE "dfa"
a(?=b) rc=0 #define RX_ENGINE "dfa"
a(?=bc) rc=0 #define RX_ENGINE "vm" #define RX_ENGINE_WHY "(\?=...) at pattern offset 1"
a(?<=xa) rc=0 #define RX_ENGINE "vm" #define RX_ENGINE_WHY "(\?<=...) at pattern offset 1"
(?<=a)b rc=0 #define RX_ENGINE "dfa"
(?![ab]). rc=0 #define RX_ENGINE "dfa"
```

W-4 F8 (`run_f8.py`, `run_f8.out`):

```
SEARCHED 'abc'                    -> (0, 2)   (the tentative accept at end 2 resolves at 3: dist 1)
SEARCHED 'abbbbbbbbbbbbbbbbbbbbc' -> (0, 2)   (the tentative accept at end 2 resolves at 22: dist 20)
FIND-ALL 'abbcabbbbbc' -> [(0, 2), (4, 6)]
WHOLE a(?=b*c)b*c on 'abbbc' -> True ; on 'abbb' -> False
a(?=b*c)b            SEARCHED CAP    WHOLE 4
a(?=b*c)b*           SEARCHED 4      WHOLE 4
a+?(?=a*b)           SEARCHED CAP    WHOLE 4
(?:a(?!b*c))*        SEARCHED CAP    WHOLE 4
(?:ab?(?=b*c))+      SEARCHED CAP    WHOLE 5
a(?=b{0,3}c)b        SEARCHED 6      WHOLE 6
a(?=b*c)b            subjects 1093 mismatches 0
a(?=b*c)b*           subjects 1093 mismatches 0
a+?(?=a*b)           subjects 1093 mismatches 0
(?:a(?!b*c))*        subjects 1093 mismatches 0
```

W-5 F11 (`run_f11.out`; the writer's model `docs/design/graph_form_model/one.py`):

```
bar(?=baz) barbaz 0 [rev1=True rev_scan=min rev_accept=min rev_lower=past] -> ((0, 3), None) admitted= True
bar(?=baz) barbaz 0 [rev1=True rev_scan=min rev_accept=min rev_lower=past rev_prime=False] -> (None, ('rev', 3)) admitted= True
python re bar(?=baz) on barbaz -> (0, 3)
```

W-6 r125 family 4 under rev 1 (`run_f4_rev1.py` = r125's `run_f4.py` importing `design_rev1`; `run_f4_rev1.out`,
`run_f4_rev1_arms.out`): pasted in N3. SEARCHED 0 and FIND-ALL 0 mismatches over 44,019 subjects (seeds 125 and 7).
FIND-ALL here is python's advance-by-one loop, not PCRE's not-empty retry. WHOLE: 85 + 46 under rev 1's subsumption,
and 0 with subsumption off or with rev 0's equal-dist rule.

## PROBED-AND-HELD

- F1's table order: 4 programs, 8 subjects, ruled/pgraph answers, all three modes. Rev 0's order reproduces r125's
  defect.
- operand-context, the multi-character halves: `/a(?=bc)/ & /a/` refused (pending at TEST); `/(?<=a)b/ & /b/` and
  `/\ba/ & /a/` refused ("before the host's first byte").
- F6 origin: the rev 1 re-walk gives the ruled `/(?i)${/(?![ab])./}/` line (A F, a F, c H, C H).
- F8 split: WHOLE finite and exact on 4 unbounded shapes (1,093 subjects each, 0 mismatches); SEARCHED infinite (cap).
- Forward rules under rev 1 (SEARCHED / FIND-ALL): 639 built patterns, 44,019 subjects, 0/0 mismatches vs python `re`.
- F11 reverse priming: the writer's model, one plant, libpcre2-equivalent answer via python `re`.
- Record checks: vm-scope, size-policy, unused-definition-error (an error; libraries checked), restriction-targets
  (subtraction, refusal content), and the "section names are his" correction are each respected in rev 1's text. The
  exceptions are N4 (room axis) and N8 (lean stated as ruled).

## Count

r125: 13 APPLIED, 2 PARTLY (F2, F13), 0 NOT APPLIED, 0 CHANGED. New: 10.
- FIX-NOW: 4 (N1 answer, N2 answer-if-built, N4 design room, N6 cost).
- DOC: 5 (N3 answer-if-built, N7, N8, N9, N10).
- Owner question: 1 (N5).

Rev 1 decides no listed owner question. widened-labels stays decided by construction, acknowledged (N9).

## Files (scratch)

- Models: `design_rev1.py` (rev 1's rules), `run_witnesses.py`, `run_f8.py`, `run_f4_rev1.py`, `min_whole.py`,
  `run_spancount.py`, `ref_pgraph.py`.
- Outputs: `*.out`.
- Read copies: `graph_form_rev1.md`, `COND-FAMILY.pred-rev28.md`, `core.pred-rev28.md`.

## End

CRITIC COMPLETE
