# Review r134 gfdesign-pred3: [GRAPH-FORM] design rev 2, predicate-needs light re-check (dispositions RULED)

For filing as `docs/dev/reviews/2026-12-01-r134-gfdesign-pred3.md`. Single critic, read-only. Scripts and outputs are
beside this file in `$PCREC_TMPDIR/scratch/crit-gfdesign-pred3/`; copy them into a sibling directory when filing.

## Subject and freeze

- SUBJECT: `docs/design/graph_form.md` PROPOSED rev 2, read at main merge 75fc7d30a
  (`git show 75fc7d30a:docs/design/graph_form.md`, saved as `graph_form_rev2.md`, 685 lines). Line cites below are
  to that file (`:N`).
- REQUIREMENTS:
  - r130 (`docs/dev/reviews/2026-12-01-r130-gfdesign-pred2.md`, N1-N10 and "Dispositions RULED") and its scripts.
  - r125's F2 and F13.
  - The record `COND-FAMILY.md` on lane/pred-rev28 (3b205d2d2 at read; its 2026-12-01 entries).
  - `building_blocks.md` and `core.md` on the same branch.
  - pgraph (`docs/dev/lanes/predgraph1_evidence/pgraph.py`, main tree).
- Context only: r129's manager rulings (its line 195).
- Not read (DENYLIST honoured): `docs/dev/lanes/graphdesign3*` and every graphdesign lane report, every r133 file, git
  log bodies, other worktrees, the box queue.
- Tools:
  - `python3 -I` under `timeout`.
  - `build/pcrec` of the main tree (binary dated Nov 24 21:25), run on four single patterns; their `--emit-main`
    output was compiled by gcc in scratch and then removed.
  - No make, no suites.

## Method

I copied `design_rev2.py` from r130's `design_rev1.py` (rev 1's rules implemented from the text) and updated it to rev
2's text wherever rev 2 changed a rule. Its header lists every rule with its rev 2 line:

- **3.4's resolution table with N6's two dead span rows** (:294-296): `RES_MODE=rev2`. `rev1` is the mutated arm.
- **1.3's host anchors** (:141), `HOST_ANCHOR=rev2`:
  - `$`, `\z` and `\Z` are an empty-body span obligation, tested at TEST.
  - `^` and `\A` are a PEEK of an empty-body span checker started at SPAN START.
  - `PEEK_MODE` chooses how 3.4's span-pending rows treat that member (M1).
- **7.2's query BY REACH** (:579), `QUERY=rev2`:
  - Bytes since START are carried per thread, capped at the machine's largest before-reach.
  - A consumed-side reader (a checker, `A_CTX` behind, or `\b`/`\B`) is flagged when the bytes since START are fewer
    than its before-reach.
  - An upcoming reader (an obligation, `A_CTX` ahead, or `\b`'s after byte) is flagged if it is still unresolved at
    TEST.
  - `QUERY=rev1` is the mutated arm (rev 1's positional query).
- **The WHOLE row** (:316): `wholein()`. The end anchor sits inside the machine, ahead of `N_ACCEPT`, and the pruning,
  subsuming forward machine runs anchored at 0.
- **7.2's final-pattern WHOLE** (:581): `anchored_post()`. This is the SEARCHED artifact's anchored entry, with its end
  compared to n afterwards. `wholerun()` is r125/r130's prune-off post-filter, kept for comparison.

References used:
- pgraph (`ref_pgraph2.py`, mark rule `left`).
- python `re` (inside `run_witnesses2.py` and `run_f4_rev2.py`).
- Today's `build/pcrec` (`pcrec_whole.out`).

## Table: r130 N1-N10 and r125 F2, F13 against rev 2

| item | status | rev 2 lines | note |
|---|---|---|---|
| N1 formability by reach; `\b` out of the ends list | APPLIED | :11, :139, :142, :579; 3.4 :288 | Run under the rev 2 rules. The four named witnesses are REFUSED, the three stay refused, and six legal operands are formable; all agree with pgraph (W-1). The mutated `QUERY=rev1` arm reproduces r130's escapes. Wording residue: M2 |
| N2 host-anchor construction; anchor-only bodies in U7 | APPLIED, with a gap | :141-143 | `x${/a$/ & /a/}y` `xay` WHOLE H. The core/filters/and line `/\d+/ & /^\d$/` reproduces exactly (W-2). The host `^` construction meets N6's dead rows: as written, every host `^` program fails (M1) |
| N3 WHOLE end inside the machine; witness in 6.3 | APPLIED | :316, :532, :581 | Rev 2 marks the inside form a READING TO TEST; it is now RUN. `(?:a|ab)(?!ab)` WHOLE `ab` holds. r125's family-4 pools give 0 WHOLE mismatches over 44,019 subjects under the inside form, against 85 + 46 under the post-filter (W-3). But 7.2's final-pattern WHOLE re-introduces a post-filter (M3) |
| N4 room per machine role beside per piece | APPLIED | :71, :347, :604 | Placeholders kept. Residue: a mislabelled reading and an unlabelled "stages" fact (M4); 3.7 and 7.6 disagree on ANY vs EVERY (M5) |
| N5 default-target-extras | APPLIED (REQ-OPEN) | :14, :86, :350, :684 | Both sides are stated, the lean is "include both", and nothing elsewhere presumes an answer. :684 bounds the answer's effect to the restriction unit's default value |
| N6 finer span-pending rows | APPLIED | :294-296, :303 | Run: SEARCHED states 38->9, 18->9, 6->3. Answer hashes over 3,906 subjects per program equal r130's (W-4). The rows also hit PEEK members (M1) |
| N7 where the mode comes from | CHANGED; does NOT meet the need | :581 | Rev 2 chose "the conjunct applies only to places the program fixes". It then gives the final pattern's WHOLE call as "the SEARCHED artifact's anchored entry, today's shape". That is an end post-filter, which 3.4 :316 forbids. Today's whole-subject shape is a separate `(?:P)\z` artifact (match_api.md §3.6). The answers are wrong: `a|ab` WHOLE `ab`, and 1,236 + 921 family-4 mismatches (M3) |
| N8 whole-library scope labelled as a LEAN | APPLIED | :69, :579 | |
| N9 widened-labels | APPLIED (as ruled: "say this design decides it, and route it") | :83, :599 | The seam is named, but it covers only one kind of side-(b) answer (M7, NOTED) |
| N10 subsumption needs the other members equal | APPLIED | :322 | |
| r125 F2 operand-context | APPLIED (through N1, N2) | :139-143, :288, :579 | (a) Anchors in the checker and in the host have constructions (W-2). (b) and (c) are the query by reach (W-1). Residue: M1, M2 |
| r125 F13 REQ-OPEN complete | APPLIED | :73-87 | widened-labels now says "decided by construction, routed" (:83). default-target-extras was added (:86) |

Count: 11 APPLIED (N2 with a gap), 1 CHANGED (N7, which does not meet the predicate need), 0 PARTLY, 0 NOT APPLIED.

## Owner questions: does rev 2 decide any?

| question | rev 2 | verdict |
|---|---|---|
| default-target-extras (r130 N5) | REQ-OPEN, both sides (:86, :350, :684) | not decided |
| and-edge-mark | both sides as step rules (:494-497), checker construction for each (:276) | not decided |
| minus-i-over-result | per-direction stop set; both answers expressible (:499) | not decided |
| case-free-class-mark | REQ-OPEN (:473, :682) | not decided |
| `(?^)` mark | the PLAN owner question (:473, :682) | not decided |
| widened-labels | "DECIDED BY CONSTRUCTION ... routed" (:83, :599) | decided by construction, as N9's ruled DOC disposition allows; the seam caveat is M7 |
| right-labels-pass | U6's rule (:599) | not decided |
| ahead-placement | `eval_at` field; `^A` "writes per REQ-OPEN ahead-placement" (:131-132) | not decided |
| flag-over-text-and | `eval_at` "as 1.2" = the FIELD; value per the ruling (:136, :84) | not decided |
| flag-over-not-ahead, case-flag-mixed | listed (:84) | not decided |
| restriction-per-section (an IDEA) | room per (piece, role) (:347, :604); his names kept as placeholders (:71, :604) | not decided. But rev 2 states "his sections ARE stages / machine roles" as a fact and as "the manager's ruling", and builds the refusal rule on the idea's reading (2). Both should be labelled as readings (M4). 3.7 and 7.6 contradict each other on the refusal rule (M5) |
| restriction-per-definition (restriction-targets' reading (3), "a later question") | not named. 3.7 quotes a "reading (3) of restriction-targets", but the quoted words are the per-section IDEA's reading (3) (M4) | not decided; there is room (one value per piece) |
| whole-library formability scope | "his LEAN (whole) plus the manager's two-scope reading, NOT ruled" (:69, :579) | not decided (N8 applied) |

Rev 2 decides no listed owner question. M3 raises a predicate-manager question (not an owner question; answers are
identical): must one artifact answer both WHOLE and SEARCHED?

## Dispositions RULED (predicate manager, 2026-12-01)

Every proposed disposition ACCEPTED: N1-N10 and r125 F2/F13 as tabled (N7 CHANGED and not meeting the need: M3);
FIX-NOW M1 (dead span rows only for TESTED span obligations; a PEEK-read member's dead state is a verdict, never a
thread death; cell `/^a|b/ & /./` WHOLE `b` holds), M3 (the final pattern's WHOLE is a WHOLE build with the end
anchored inside, today's `(?:P)\z` idiom; never the SEARCHED artifact's anchored entry plus end == n), M5 (7.6 reads
ANY exact role, as 3.7); DOC M2, M4, M6; NOTED M7 (carried with widened-labels when it is asked).
M3's question to the predicate manager ("must ONE artifact answer both WHOLE and SEARCHED?"), answered by the
manager: NO predicate need. core/model/modes makes the mode the caller's ("WHOLE when the caller matches a whole
value") and fixes the answers, not the packaging; one artifact or two is main's artifact-API choice, as today
(match_api.md: two artifacts). Not an owner question (answers identical).

## New findings (rev 2)

### M1 (answer if built as written; PROPOSED FIX-NOW, text) N6's dead span rows kill every thread that carries a PEEK member: as written, a host `^` fails every subject

**What rev 2 says.**
- 1.3 (:141) builds a host `^`/`\A` as "a PEEK ... of an empty-body span checker started at SPAN START, holding iff no
  byte was read since START".
- It adds: "Both are SPAN-flagged, so 3.4's span-pending rows hold them until their test".
- 3.4's span-pending rows are now keyed on polarity (:294-296, r130 N6): "span-pending, pol = in | dead | the THREAD
  dies".

**The defect.** An empty-body checker is dead after one byte. A PEEK member is not tested at the SPAN TEST with a
polarity: its polarity belongs to each PEEK, as 7.5 says: "reads the member (pol in/out)". Rev 2 gives the member no
polarity, so:
- **Under the natural reading (pol = in),** every thread that enters the span dies on its first byte. That includes
  paths that never reach the `^`, and the path whose `^` already passed at the start.
- **Under pol = out,** the member is DISCHARGED (removed). A later PEEK then reads an absent member, and rev 2 does not
  say what that answers (hand-worked).

**The same class elsewhere.** 7.5's PEEK members have the same problem:
- label-test-in-product's carried `verdict`;
- zero-in-set-one's `0`: "the obligation stays (span-pending) after a PEEK", :597.

A `0` checker that goes dead would kill a thread that only reads `!0`, or never reaches the condition (hand-worked; `0`
is not modelled).

**Runs** (`run_witnesses2.out` = `PEEK_MODE=span`, `run_witnesses2_exempt.out`, reference `ref_pgraph2.out`):

```
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | x${/^a/ & /a/}y            | query: formable | 'xay': WHOLE F SEARCHED None FIND-ALL []
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | /^a|b/ & /./               | query: formable | 'a': WHOLE F SEARCHED None FIND-ALL [] | 'b': WHOLE F SEARCHED None FIND-ALL [] | 'cb': WHOLE F SEARCHED None FIND-ALL []
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | /b|^a/ & /.+/              | query: formable | 'b': WHOLE F SEARCHED None FIND-ALL [] | 'a': WHOLE F SEARCHED None FIND-ALL []
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=exempt QUERY=rev2 | x${/^a/ & /a/}y            | query: formable | 'xay': WHOLE H SEARCHED (0, 3) FIND-ALL [(0, 3)]
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=exempt QUERY=rev2 | /^a|b/ & /./               | query: formable | 'a': WHOLE H SEARCHED (0, 1) FIND-ALL [(0, 1)] | 'b': WHOLE H SEARCHED (0, 1) FIND-ALL [(0, 1)] | 'cb': WHOLE F SEARCHED (1, 2) FIND-ALL [(1, 2)]
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=exempt QUERY=rev2 | /b|^a/ & /.+/              | query: formable | 'b': WHOLE H SEARCHED (0, 1) FIND-ALL [(0, 1)] | 'a': WHOLE H SEARCHED (0, 1) FIND-ALL [(0, 1)]
left   /x${/^a/ & /a/}y/            'xay': WHOLE H SEARCHED ('xay', 0) FIND-ALL [('xay', 0)]
left   /^a|b/ & /./                 'a': WHOLE H SEARCHED ('a', 0) FIND-ALL [('a', 0)] | 'b': WHOLE H SEARCHED ('b', 0) FIND-ALL [('b', 0)] | 'cb': WHOLE F SEARCHED ('b', 1) FIND-ALL [('b', 1)]
left   /b|^a/ & /.+/                'b': WHOLE H SEARCHED ('b', 0) FIND-ALL [('b', 0)] | 'a': WHOLE H SEARCHED ('a', 0) FIND-ALL [('a', 0)]
```

The exempt arm equals pgraph on every subject. The minimum witness is one byte (`/^a|b/ & /./` on `b`).

**Fix shape.** Restrict 3.4's two dead span rows to span obligations that are TESTED at their SPAN TEST:
- the SPAN checker;
- the host `$`/`\z`/`\Z` member.

A PEEK-read member (the host `^`, 7.5's `verdict`, `0`) is not a test obligation. Its dead state is a verdict, "every
later PEEK reads not-accepting". It is kept, or replaced by a constant, and never kills the thread. One sentence at :296
and one at :141, plus the cell `/^a|b/ & /./` WHOLE `b` (holds) in U7's D27 cases.

**Blast and effort.** Blast: 3.4, 1.3, 7.5. Effort: small (text).

### M2 (doc; PROPOSED DOC) 7.2's query text drops "non-span" and lists the host anchor member without a reach

1.3 (:141) and 3.4 (:288) still cite the clause as "non-span obligation pending at TEST". Rev 2's text at 7.2 (:579)
reads instead "an UPCOMING-side reader (an obligation, ...) still unresolved at the SPAN TEST". Read literally, that
includes:
- the SPAN checker's own obligation;
- the host `$` member, which by construction is unresolved until its TEST.

7.2 also lists "a host-side anchor's span member, 1.3" among the CONSUMED-side readers but states no before-reach for
it:
- With reach 0, it never fires, which is the intended reading. That is what the model implements, and
  `x${/^a/ & /a/}y` and `x${/a$/ & /a/}y` are formable (W-2, M1).
- With reach 1, today's `(?m)^`-style context read, it would refuse the ruled `x${/^a/ & /a/}y` (pgraph H). This is
  hand-worked.

Fix:
- Say "a NON-SPAN obligation" in 7.2's upcoming clause.
- State that span members, including host anchors, are not readers (before reach 0), or drop them from the list.

### M3 (answer; PROPOSED FIX-NOW, text, plus a predicate-manager question) N7's resolution gives the final pattern's WHOLE as an end post-filter: wrong answers, against rev 2's own WHOLE row and today's spec

7.2 (:581) says the final pattern "is built SEARCHED and its WHOLE call is the SEARCHED artifact's anchored entry,
today's shape; no mode is a compile input and no artifact is WHOLE-only". Three things contradict it:

- **The modes ruling defines WHOLE** as "some surviving path spans the whole text" (core/model/modes).
- **3.4's WHOLE row (:316)** says: "WHOLE is never 'the SEARCHED machine filtered by end == n after the fact': that
  post-filter loses whole matches".
- **Today's shape is not the anchored entry.** match_api.md §3.6¶1 says: "There is no end-anchored entry ... A caller
  wanting PCRE2's `PCRE2_ANCHORED|PCRE2_ENDANCHORED` regime compiles `(?:P)\z` ... A caller asking both questions
  compiles two artifacts".

The anchored match-here entry reports the leftmost-first end. Comparing that end with n afterwards loses whole matches
even with no lookaround at all.

Runs (`run_witnesses2.out`, `run_f4_rev2_s125.out`, `run_f4_rev2_s7.out`, `pcrec_whole.out`):

```
(?:a|ab)(?!ab)     'ab'   python fullmatch True  | inside (3.4 :316) True  | post-filter (r125 wholerun) False | anchored entry + end==n (7.2 :581) False
a|ab               'ab'   python fullmatch True  | inside (3.4 :316) True  | post-filter (r125 wholerun) True  | anchored entry + end==n (7.2 :581) False
(?:a|ab)(?=b)b     'abb'  python fullmatch True  | inside (3.4 :316) True  | post-filter (r125 wholerun) True  | anchored entry + end==n (7.2 :581) False
a(?=b)|ab          'ab'   python fullmatch True  | inside (3.4 :316) True  | post-filter (r125 wholerun) True  | anchored entry + end==n (7.2 :581) False
PLANT= SUBSUME=True RES_MODE=rev2 seed=125: {'pats': 400, 'built': 322, 'subj': 22162, 's_mis': 0, 'w_mis': 85, 'win_mis': 0, 'wap_mis': 1236, 'f_mis': 0, 'minlen': 1}
PLANT= SUBSUME=True RES_MODE=rev2 seed=7: {'pats': 400, 'built': 317, 'subj': 21857, 's_mis': 0, 'w_mis': 46, 'win_mis': 0, 'wap_mis': 921, 'f_mis': 0, 'minlen': 1}
a|ab                     ab -> match 0 1 | engine "dfa"
(?:a|ab)\z               ab -> match 0 2 | engine "dfa"
(?:a|ab)(?!ab)           ab -> match 0 1 | engine "vm"
(?:(?:a|ab)(?!ab))\z     ab -> match 0 2 | engine "vm"
```

Key to the counts:
- `win_mis`: rev 2's inside form against python `fullmatch`.
- `wap_mis`: 7.2's anchored-entry shape against python `fullmatch`.
- `w_mis`: r125's post-filter.

The last four lines are today's `build/pcrec --features all --emit-main`, run on `ab`. They show today's SEARCHED
artifact reports (0, 1) and only the `\z` build reports (0, 2). The minimum witness is `a|ab` on `ab` (length 2).

Fix shape:
- Give the final pattern's WHOLE call as today's idiom: a WHOLE BUILD, `(?:P)\z`, with the end anchor inside (3.4
  :316). The WHOLE-mode conjunct (F8's split admission) applies to that build.
- The caller's choice of mode is then a choice of which artifact to compile, as today. So :581's "no artifact is
  WHOLE-only, so no SEARCHED entry is ever refused" becomes: "the SEARCHED build of a program whose `product` row is
  admitted only in WHOLE mode is refused (or declines by the restriction); its WHOLE build is not".

Question for the predicate manager (answers identical either way): do the modes need ONE artifact to answer both WHOLE
and SEARCHED? If yes, the WHOLE machine is a further machine role in the same artifact (3.7's roles), not an entry of
the SEARCHED machine. If no, today's two-artifact idiom serves.

Blast: 7.2, the F8 conjunct's site. Effort: small (text).

### M4 (doc; PROPOSED DOC) Restriction readings mislabelled; "the sections are stages" stated as fact

- **The wrong reading is cited.**
  - 3.7 (:347) quotes "the manager's reading (3) of restriction-targets: 'a program whose meaning needs the VM still
    puts its search on a pure-DFA target, through a regular over-approximation'".
  - Those words are reading (3) of the per-section IDEA entry ("2026-12-01 OWNER IDEA — restrictions per section").
  - restriction-targets' own reading (3) is restriction-per-definition: "per-definition restrictions (a library piece
    marked 'needs the VM') remain a later question". That is an open item rev 2 does not otherwise name.
- **"Sections are stages" is stated as fact.**
  - :71 says the owner's sections "are STAGES of one artifact over the same nodes, i.e. machine roles".
  - 7.6 (:604) calls this "the manager's ruling: 'the owner's sections are stages'". The source is main's r129
    paraphrase of r130 N4.
  - The record's correction entry keeps the mapping of his sections onto pcrec's structure "only as the manager's
    reading ..., unchecked". The predicate disposition of N4 ruled the ROOM (per machine role, beside per piece), not
    what his sections are.
- **The refusal rule rests on a reading.** 3.7's clause "a role that may over-approximate ... does not refuse the
  node" rests on the IDEA's reading (2): answers are unchanged as long as the earlier sections only narrow. That is
  room for an unruled idea and should be labelled as such.

Fix: correct the attribution; label "sections are roles" as a reading; name restriction-per-definition as open, with
its room (one value per piece). Text only.

### M5 (design, room semantics; PROPOSED FIX-NOW, one word) 3.7 and 7.6 state opposite refusal rules: ANY exact role vs EVERY exact role

- 3.7 (:347): the per-node check is "the restriction of EVERY role that must evaluate this node EXACTLY ... a role that
  must answer exactly and cannot host it does [refuse]". A node is refused if ANY exact role cannot host it.
- 7.6 (:604): "a node is refused only when EVERY role that must evaluate it exactly is restricted away from its form".
  A node is refused only if ALL exact roles cannot host it.

Under 7.6, a SEARCHED build can still need a node evaluated exactly. Its forward machine and its reverse pass are both
exact roles (3.9). If one of them were restricted away from a form, for example a reverse role without priming, while
the other allowed it, the node would not be refused. The restricted role would then have to evaluate a node it cannot
host. This is hand-worked; there are no per-role restrictions to run today.

Fix: 7.6 reads "when ANY role that must evaluate it exactly is restricted away", as 3.7.

### M6 (set-1 gap, hand-worked; PROPOSED DOC) The ENG_ATTEMPT lookbehind decline becomes a compile error under a predicate program's default restriction, and its PRIME trigger names pcrec populations only

6.1 (:518) declines a multi-character lookbehind in an artifact routed to ENG_ATTEMPT (`(?<=ab)c|^d`, `\G(?<=ab)c`)
to "today's engine", the VM. Its trigger to build PRIME is "a bench cell or a re-count population".

Consequences for a predicate program:
- The lookbehind in rx text is set 1: BB `lookahead-obligation`, "a lookaround evaluated inside the product, regex
  text and `^A` alike", by first-build-engine (b).
- vm-scope's stated default is "VM not allowed" (a LEAN, held loosely).
- So the decline becomes a compile error naming the VM (3.7's first restriction-unit bullet) on a final pattern such as
  `/(?<=ab)c|^d/`.

This is hand-worked: it is rev 2's own claim of routing, not run.

Fix: add "the predicate front end's first program refused by it" to the PRIME trigger, and note at 6.1 that under a
no-VM restriction this row's decline is a refusal.

### M7 (NOTED) widened-labels' named seam covers "which ONE member" answers only

:599 names the seam that a side-(b) answer would change: "the ORDER of the closure's widened edges against the
as-written edges".

The record frames widened-labels as "which member's labels a read sees" (core.md: `aaa` has four members and
`(c: "aa")` holds under `aaA` only). An "any member" answer is a filter over members: the condition tested inside the
widened product, per member path. No order of edges expresses it.

This is low priority: BB puts widened-labels in category 2. Noted so that the routing to the predicate manager carries
it.

### NOTED

- N5's both-sides text is complete. The WHOLE build needs no distance column: with the end anchor inside, a tentative
  accept at n resolves through the END view in the same closure (hand-worked). So :86's "refuses set 1's bounded `^A`
  in SEARCHED/FIND-ALL" is correctly scoped.
- The reach query's "capped" walk, the state key `(state, bytes since START)`, is what made the model's query exact.
  r130's model keyed thread lists without the `fresh` flag. That is a model note, not a design defect.

## Witness runs (pasted from output; scripts beside this file)

W-1 N1, the query by reach (`run_witnesses2.out`; the mutated arm `run_witnesses2_query_rev1.out`; reference
`ref_pgraph2.out`):

```
== N1 (formability by reach): must be REFUSED
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | /a(?=b)/ & /a/             | query: REFUSED operand-context (an upcoming reader (A_CTX after half / \b after byte) still unresolved at SPAN TEST) | 'ab': SEARCHED (0, 1)
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | /a\b/ & /a/                | query: REFUSED operand-context (an upcoming reader (A_CTX after half / \b after byte) still unresolved at SPAN TEST) | 'a ': SEARCHED (0, 1) | 'ab': SEARCHED None
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | /ab\b/ & /a.*/             | query: REFUSED operand-context (an upcoming reader (A_CTX after half / \b after byte) still unresolved at SPAN TEST) | 'ab ': SEARCHED (0, 2) | 'abc': SEARCHED None
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | /a(?<=xa)/ & /a/           | query: REFUSED operand-context (consumed-side checker: 1 bytes since START < before reach 2) | 'xa': SEARCHED (1, 2) | 'ya': SEARCHED None
== N1: must STAY refused
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | /a(?=bc)/ & /a/            | query: REFUSED operand-context (an upcoming reader (obligation) still unresolved at SPAN TEST) | 'abc': SEARCHED (0, 1)
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | /(?<=a)b/ & /b/            | query: REFUSED operand-context (A_CTX (behind): 0 bytes since START < before reach 1) | 'ab': SEARCHED (1, 2)
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | /\ba/ & /a/                | query: REFUSED operand-context (\b: consumed side, 0 bytes since START < before reach 1) | 'xa': SEARCHED None | ' a': SEARCHED (1, 2)
== N1: legal operands must still build (formable)
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | /a(?<=a)b/ & /ab/          | query: formable | 'ab': WHOLE H SEARCHED (0, 2) FIND-ALL [(0, 2)] | 'xab': WHOLE F SEARCHED (1, 3) FIND-ALL [(1, 3)]
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | /a(?=b)b/ & /ab/           | query: formable | 'ab': WHOLE H SEARCHED (0, 2) FIND-ALL [(0, 2)] | 'ac': WHOLE F SEARCHED None FIND-ALL []
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | /ab(?<=ab)c/ & /.*/        | query: formable | 'abc': WHOLE H SEARCHED (0, 3) FIND-ALL [(0, 3)] | 'xabc': WHOLE F SEARCHED (1, 4) FIND-ALL [(1, 4)]
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | /a\bb/ & /../              | query: formable | 'ab': WHOLE F SEARCHED None FIND-ALL [] | 'a b': WHOLE F SEARCHED None FIND-ALL []
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | /a(?=bc)bc/ & /.*/         | query: formable | 'abc': WHOLE H SEARCHED (0, 3) FIND-ALL [(0, 3)] | 'abd': WHOLE F SEARCHED None FIND-ALL []
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev1 | /a(?=b)/ & /a/             | query: formable | 'ab': SEARCHED (0, 1)
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev1 | /a(?<=xa)/ & /a/           | query: formable | 'xa': SEARCHED (1, 2) | 'ya': SEARCHED None
left   /a(?=b)/ & /a/               ERROR operand-context (operand-context: a lookahead may read past the operand's end)
left   /a\b/ & /a/                  ERROR operand-context (operand-context: a lookahead may read past the operand's end)
left   /ab\b/ & /a.*/               ERROR operand-context (operand-context: a lookahead may read past the operand's end)
left   /a(?<=xa)/ & /a/             ERROR operand-context (operand-context: a lookbehind may read before the operand's start)
left   /a(?<=a)b/ & /ab/            'ab': WHOLE H SEARCHED ('ab', 0) FIND-ALL [('ab', 0)] | 'xab': WHOLE F SEARCHED ('ab', 1) FIND-ALL [('ab', 1)]
left   /a\bb/ & /../                'ab': WHOLE F SEARCHED None FIND-ALL [] | 'a b': WHOLE F SEARCHED None FIND-ALL []
```

pgraph agrees with every rev 2 verdict and answer above. Its other lines are in `ref_pgraph2.out`:
- `/a(?=bc)/ & /a/`, `/(?<=a)b/ & /b/` and `/\ba/ & /a/` give ERROR;
- `/a(?=b)b/ & /ab/`, `/ab(?<=ab)c/ & /.*/` and `/a(?=bc)bc/ & /.*/` give the same answers.

W-2 N2 (`run_witnesses2.out`):

```
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | x${/a$/ & /a/}y            | query: formable | 'xay': WHOLE H SEARCHED (0, 3) FIND-ALL [(0, 3)]
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | /\d+/ & /^\d$/             | query: formable | '1': WHOLE H SEARCHED (0, 1) FIND-ALL [(0, 1)] | '12': WHOLE F SEARCHED (0, 1) FIND-ALL [(0, 1), (1, 2)] | 'a12 1': WHOLE F SEARCHED (1, 2) FIND-ALL [(1, 2), (2, 3), (4, 5)] | '12 3': WHOLE F SEARCHED (0, 1) FIND-ALL [(0, 1), (1, 2), (3, 4)]
```

These equal the ruled lines: core/model/modes and core/filters/and print WHOLE `1` H, `12` F, SEARCHED `a12 1` `1`@1,
FIND-ALL `12 3` [`1`@0, `2`@1, `3`@3]. pgraph gives the same (`ref_pgraph2.out`).

W-3 N3 (`run_witnesses2.out`, `run_f4_rev2_s*.out`):
- `(?:a|ab)(?!ab)` WHOLE `ab`: inside form True, python `fullmatch` True.
- Family 4 under rev 2: SEARCHED 0, FIND-ALL 0, WHOLE-inside 0 mismatches over 22,162 + 21,857 subjects. The prune-off
  post-filter gives 85 + 46 (unchanged from r130), the anchored-entry shape 1,236 + 921 (M3).

W-4 N6 (`run_spancount2.out`, `NORMFRESH=0`, r130's counting):

```
RES_MODE=rev1     /[a-z]+/ & /b.*/             SEARCHED states 6
RES_MODE=rev1     /(?:[a-z]+,)+/ & /a[a-z,]*/  SEARCHED states 38
RES_MODE=rev1     /.*/ & /a.{3}/               SEARCHED states 18
RES_MODE=rev2     /[a-z]+/ & /b.*/             SEARCHED states 3
RES_MODE=rev2     /(?:[a-z]+,)+/ & /a[a-z,]*/  SEARCHED states 9
RES_MODE=rev2     /.*/ & /a.{3}/               SEARCHED states 9
RES_MODE=rev2     /(?:[a-z]+,)+/ & /a[a-z,]*/  answers over 3906 subjects sha256 9b42196ff05ef09a
RES_MODE=rev2     /.*/ & /a.{3}/               answers over 3906 subjects sha256 44ce791b57825bde
```

All five programs' answer hashes are equal between rev1 and rev2 and equal to r130's `run_spancount.out`.

W-5 regressions: r125's F1 and F6 (`run_witnesses2.out`):

```
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | /a/ & /b*/                 | query: formable | 'a': WHOLE F SEARCHED None FIND-ALL []
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | /a/ & ~/b*/                | query: formable | 'a': WHOLE H SEARCHED (0, 1) FIND-ALL [(0, 1)]
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | /ab/ & /a/                 | query: formable | 'ab': WHOLE F SEARCHED None FIND-ALL []
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | /\d+/ & ~/7\d*/            | query: formable | '123': WHOLE H SEARCHED (0, 3) FIND-ALL [(0, 3)] | '712': WHOLE F SEARCHED (1, 3) FIND-ALL [(1, 3)] | 'a7 12': WHOLE F SEARCHED (3, 5) FIND-ALL [(3, 5)] | '7 12 77 37': WHOLE F SEARCHED (2, 4) FIND-ALL [(2, 4), (8, 10)]
RES_MODE=rev2 HOST_ANCHOR=rev2 PEEK_MODE=span QUERY=rev2 | /(?i)${/(?![ab])./}/ rev 2 (re-walk after placing)  WHOLE A:F a:F c:H C:H
```

Both regressions hold:
- F1: `/a/ & /b*/` WHOLE `a` FAILS.
- F6: `/(?i)${/(?![ab])./}/` WHOLE `A` FAILS.
- The ruled `\d+ & ~7\d*` lines are reproduced (SEARCHED `a7 12` -> `12`@3; FIND-ALL `7 12 77 37` -> [`12`@2, `37`@8]).
- pgraph agrees (`ref_pgraph2.out`).

## PROBED-AND-HELD

- **N1:** 7 refused and 6 formable operands, all against pgraph. The mutated query reproduces r130's four escapes.
- **N2:** the host `$` construction and the anchor-only checker body give the ruled lines.
- **N3:** the inside WHOLE form is exact on 44,019 subjects; this was rev 2's READING TO TEST and is now run.
- **N6:** 3 programs shrink, and 5 programs' answers are identical.
- **F1/F6:** no regression.
- **Forward rules under rev 2:** SEARCHED and FIND-ALL give 0/0 mismatches over the family-4 pools.
- **Record checks:**
  - vm-scope, size-policy, unused-definition-error (both scopes labelled), restriction-targets (subtraction,
    override, refusal content) and the "section names are his" correction are respected.
  - The exceptions are M4 (attribution and fact-vs-reading) and M5.

## Count

- r130: N1-N10 give 9 APPLIED and 1 CHANGED (N7, which does not meet the need). r125's F2 and F13 are APPLIED.
- New findings: 7.
  - FIX-NOW: 3 (M1 answer-if-built, M3 answer, M5 room semantics).
  - DOC: 3 (M2, M4, M6).
  - NOTED: 1 (M7).
  - Owner question: 0.
  - One predicate-manager question, inside M3: one artifact for both modes?

Rev 2 decides no listed owner question.

## Files (scratch)

- **Models and drivers:** `design_rev2.py` (rev 2's rules, arms `RES_MODE`, `HOST_ANCHOR`, `PEEK_MODE`, `QUERY`,
  `NORMFRESH`), `run_witnesses2.py`, `run_f4_rev2.py`, `run_spancount2.py`, `ref_pgraph2.py`. r130's originals are
  copied beside them unchanged: `design_rev1.py`, `run_witnesses.py`, `run_f4_rev1.py`, `run_spancount.py`,
  `min_whole.py`, `ref_pgraph.py`, `run_f8.py`.
- **Outputs:** `run_witnesses2.out`, `run_witnesses2_exempt.out`, `run_witnesses2_query_rev1.out`, `ref_pgraph2.out`,
  `run_f4_rev2_s125.out`, `run_f4_rev2_s7.out`, `run_spancount2.out`, `pcrec_whole.out`.
- **Read copies:** `graph_form_rev2.md`, `COND-FAMILY.pred-rev28.md`, `bb.pred-rev28.md`, `core.pred-rev28.md`.
- **Run as:** `PTREE=/home/pcrec/projects/pcrec timeout 900 python3 -I <script>`, with arms set by environment
  variables as named in each output line.

## End

CRITIC COMPLETE
