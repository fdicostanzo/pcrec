# Review r136 gfdesign-pred4: [GRAPH-FORM] design rev 3, predicate-needs light re-check (dispositions RULED)

For filing as `docs/dev/reviews/2026-12-01-r136-gfdesign-pred4.md`. Single critic, read-only. Scripts and outputs are
in `$PCREC_TMPDIR/scratch/crit-gfdesign-pred4/run/` (copy into a sibling directory when filing).

## Subject and freeze

- SUBJECT: `docs/design/graph_form.md` PROPOSED rev 3, read at main merge bc3fca12a
  (`git show bc3fca12a:docs/design/graph_form.md`, saved as `graph_form_rev3.md`, 726 lines). Line cites below are
  to that file (`:N`). Rev 2 (75fc7d30a) saved beside it for the diff.
- REQUIREMENTS:
  - r134 (`docs/dev/reviews/2026-12-01-r134-gfdesign-pred3.md`, M1-M7 and its "Dispositions RULED") and its scripts.
  - The witness sets of r125, r130 and r134.
  - The record `COND-FAMILY.md` on lane/pred-rev28 (4ecf79186 at read; its 2026-12-01 entries) and
    `building_blocks.md` on the same branch.
  - pgraph (`docs/dev/lanes/predgraph1_evidence/pgraph.py`, main tree).
- Context only: none read beyond the above (r133's rulings were not needed).
- Not read (DENYLIST honoured): every graphdesign lane report, every r135 file, git log bodies, other worktrees, the box
  queue.
- Tools:
  - `python3 -I -B` under `timeout`, `nice -n 19` for the pools (the box lock was held by another run).
  - `build/pcrec` of the main tree (binary dated Nov 24 21:25) on four single patterns; the emitted C was compiled in
    scratch and then removed.
  - The rev 3 model directory (`docs/design/graph_form_model/` at bc3fca12a) exported to scratch; `boracle`/`boracle2`
    built there with gcc against libpcre2. No make, no suites.

## Method

I copied r134's `design_rev2.py` to `design_rev3.py` and updated it to rev 3's text where rev 3 changed a rule. Every
rev 2 arm is kept, so r134's runs reproduce. The changes:

- **3.4's PEEK row** (:322, first) and the dead rows restricted to TESTED span obligations (:323-324). `PEEK_MODE`
  is now `exempt` by default (r134's arm, rev 3's rule as r134 modelled it). A new arm `PEEK_MODE=member` reads the
  TEXT literally (1.3 :160): a PEEK-read member is added at SPAN START, steps on each byte, is kept when dead, and the
  `^` PEEK reads it. Rev 3 does not state the member's lifetime, so:
  - `PEEK_LIFE=drop` removes it at its SPAN TEST (as r134's span arm did);
  - `PEEK_LIFE=keep` keeps it after the TEST ("kept", no removal rule);
  - `PEEK_READ=any|all` sets what a PEEK reads when a thread carries two members of one checker (possible only under
    keep).
- **The WHOLE build** (:345, :621): every driver now prints WHOLE as `wholein()` (the end anchor inside).
  `anchored_post()` (rev 2's 7.2 shape) and `wholerun()` (r125's post-filter) stay as plants.
- **A host loop construct** `('plus', e)` (greedy), for the lifetime witnesses.
- Unchanged from rev 2, checked by reading: the 2.1 rows, the reach query (:619), SPAN TEST (:318), the END view, the
  ACCEPT/priority table and subsumption (:334-357).

References:
- pgraph (mark rule `left`), compared inline line by line (`run_witnesses3.py`).
- python `re` (the family-4 pools, F8, the WHOLE lines).
- libpcre2 through the rev 3 model's own `seeds.py` (F11).
- Today's `build/pcrec` (`pcrec_whole3.out`).

## Status: r134 M1-M7 against rev 3

| item | status | rev 3 lines | note |
|---|---|---|---|
| M1 PEEK member under the dead span rows | APPLIED, with a gap (K1) | :12, :160, :322-332, :636-637 | The PEEK row comes first; the dead rows are keyed on TESTED members only; 7.5's `verdict` and `0` are named PEEK-read. Run: 0 DIFF against pgraph on all 56 witness subject lines, and 0 mismatches over 90 host-`^` programs (W-3). The gap: the member's LIFETIME is unstated. Under the literal "kept", a host-`^` SEARCHED machine does not close (cap), and one read of it gives wrong answers (K1) |
| M2 query wording: "non-span", span members not readers | APPLIED | :160, :318, :619 | |
| M3 final pattern's WHOLE = a WHOLE build `(?:P)\z` | APPLIED | :12, :345, :619, :621 | Run: `a|ab` WHOLE `ab` holds; the family-4 pools give 0 WHOLE mismatches under the WHOLE build (W-4). The anchored-entry shape is kept only as a plant. "No artifact is WHOLE-only" became the split-admission sentence r134 proposed (:621) |
| M4 restriction readings mislabelled | PARTLY | :90, :376, :644 | The attribution is corrected, restriction-per-definition is named OPEN (:376), and "sections are stages" is labelled the manager's READING at :90 and :644. But 3.7 (:376) still says, unlabelled, "the owner's candidate search / prematch / finalizer are roles of this kind" (K3) |
| M5 ANY exact role | APPLIED | :644 | Now matches 3.7 (:376, "a role that must answer exactly and cannot host it does") |
| M6 ENG_ATTEMPT decline under a no-VM restriction; PRIME trigger | APPLIED | :459, :552 | Refusal under a no-VM restriction, and "the predicate front end's first program refused by this row" added to the trigger. New in the same row: K2 |
| M7 widened-labels seam (NOTED) | APPLIED (carried) | :14 | Routed with widened-labels; :102 and 7.5's seam text are unchanged, as NOTED allows |

Count: M1-M7 give 5 APPLIED (M1 with a gap), 1 PARTLY (M4), 1 carried NOTED (M7), 0 NOT APPLIED, 0 CHANGED.

## Owner questions: does rev 3 decide any?

Method: I counted each question's mentions in rev 2 and rev 3. They are equal except widened-labels (+1, the M7
carry line :14) and restriction-per-definition (0 to 2, newly named open). I also grepped the rev 2 to rev 3 diff for
every name. The only touched line naming one is 7.2's formability bullet, where only the query wording changed.

| question | rev 3 | verdict |
|---|---|---|
| default-target-extras (REQ-OPEN) | both sides, lean "include both" (:105, :376, :723) | not decided |
| and-edge-mark | both sides as step rules (:97, 5.4) | not decided |
| minus-i-over-result | both answers expressible, per-direction stop set (:98, 7.3) | not decided |
| case-free-class-mark | queued REQ-OPEN (:97, :722) | not decided |
| the `(?^)` mark | F12's PLAN, queued (:97, :722) | not decided |
| widened-labels | "DECIDED BY CONSTRUCTION ... side (a)", routed (:102, 7.5) | decided by construction, as allowed; M7 carried |
| right-labels-pass | U6's rule (:102, 7.5) | not decided |
| ahead-placement | the `eval_at` field only (:100) | not decided |
| flag-over-text-and | `eval_at` "as 1.2" = the FIELD; value per the ruling (:103, :155) | not decided |
| flag-over-not-ahead, case-flag-mixed | listed (:103) | not decided |
| restriction-per-section (IDEA) | room per (piece, role). "His sections are stages" is the manager's READING at :90 and :644; his names are placeholders (:90, :644) | not decided; label residue at :376 (K3) |
| restriction-per-definition | named OPEN, room = one value per piece (:376) | not decided (now named) |
| whole-library formability scope | "LEAN (whole library) and the manager's two-scope reading ... not as ruled" (:88, :619) | not decided |

Rev 3 decides no listed owner question.

## Dispositions RULED (predicate manager, 2026-12-01)

Filed by the predicate manager; scripts and outputs in `2026-12-01-r136-gfdesign-pred4/` (the critic's `run/`).
Every proposed disposition ACCEPTED: M1-M7 as tabled; FIX-NOW K1 (a PEEK-read member lives to the end of its scope
and is then dropped: the host `^`/`\A` member at its SPAN TEST, `verdict` at its label's scope end, `0`'s member at
the definition's exit; it never counts toward ACCEPT's "`obl` empty"; re-entering a span starts a fresh member; cells
`/(?:${/^a/ & /./})+/` WHOLE `aa` holds and SEARCHED `aa` (0, 2) into U7's D27 cases); DOC K2 (a U7 binding item:
`attempt-look`'s per-node helper needs an `A_BOOL` arm so span-relative anchors are not BOT nodes), K3 (label "his
sections are roles" a READING at 3.7); NOTED K4 (main's evidence sentence). The full witness set of r125/r130/r134
holds under rev 3 (56 subject lines, 0 DIFF).

## New findings (rev 3)

### K1 (answer and finiteness if built as written; PROPOSED FIX-NOW, text) A PEEK-read member's lifetime is unstated: kept as written, the SEARCHED machine of every host-`^` program does not close, and one read gives wrong answers

**What rev 3 says.**
- 3.4 :322: a PEEK-read member, when dead, is "kept (or replaced by the constant 'not accepting') ... never a thread
  death".
- 1.3 :160: the host `^` member is "never tested at SPAN TEST".
- Nothing says when a PEEK-read member LEAVES the payload.
- 3.4's ACCEPT table (:339-340) makes any accept reached with `obl` non-empty a TENTATIVE accept. Its `dist` grows on
  every byte, and it becomes certain only "when its `obl` empties" (:347).
- The END view (:334) resolves only NON-span obligations.

**The defect.** No rule removes a PEEK member, so a thread that leaves its span still carries one. Then:

- **Finiteness.** Every accept after a host `^` span is tentative with an unresolvable member, so `dist` grows without
  bound. The SEARCHED machine of `/^a|b/ & /./` does not close: more than 5,000 states against 2 with the member
  dropped at its TEST. The same holds for `x${/^a/ & /a/}y` (5,000+ vs 4) and three looped forms
  (`run_peeklife_count.out`). The model closes the subject only because it resolves span members at the subject's end
  by its own choice; rev 3's END view does not say that, so in the design a tentative carrying only a PEEK member may
  never become certain at all (hand-worked).
- **Answers, under one read of "the member".** When a host loop re-enters the span, a thread carries two members of
  one checker: the old one (dead) and the new one (start). A PEEK that requires every member to hold is wrong.
  `/(?:${/^a/ & /./})+/` on `aa` gives WHOLE F and SEARCHED (0, 1); pgraph gives WHOLE H and SEARCHED (0, 2). That is
  603 mismatches over 2,790 subjects of 90 host-`^` programs (`run_hostcaret_sweep.out`). Under `any`, or with the
  member dropped at its TEST, answers equal pgraph's (0 mismatches).
- **The same class at 7.5** (hand-worked; `0` and `verdict` are not modelled):
  - `0`'s member lives from the definition's start and stays "span-pending after a PEEK" (:637).
  - The `verdict` member outlives its label's TEST by design (:636).
  - If either is still in `obl` when the thread reaches N_ACCEPT, the accept is tentative with an unbounded `dist`.
  - So 7.5 :637's claim, "the subsumption and finiteness arguments of 3.4 hold", does not hold for SEARCHED/FIND-ALL
    unless the member is gone before ACCEPT or ACCEPT's test ignores it. WHOLE is unaffected: `dist` is absent and the
    machine stays finite (`run_f8_rev3.out`'s WHOLE column is the analogous fact for pending lookaheads).

**Runs** (`run_peeklife_count.out`, `run_hostcaret_sweep.out`, `run_witnesses3_*.out`):

```
PEEK_MODE=member PEEK_LIFE=drop PEEK_READ=any | /^a|b/ & /./               SEARCHED states 2 | after 'b' at pos 1 (n_end far): certain=(0, 1) tentative-accepts=[]
PEEK_MODE=member PEEK_LIFE=drop PEEK_READ=any | /x${/^a/ & /a/}y/          SEARCHED states 4 | after 'b' at pos 1 (n_end far): certain=None tentative-accepts=[]
PEEK_MODE=member PEEK_LIFE=keep PEEK_READ=any | /^a|b/ & /./               SEARCHED states None | after 'b' at pos 1 (n_end far): certain=None tentative-accepts=[[('P', 0, 1, True)]]
PEEK_MODE=member PEEK_LIFE=keep PEEK_READ=any | /x${/^a/ & /a/}y/          SEARCHED states None | after 'b' at pos 1 (n_end far): certain=None tentative-accepts=[]
PEEK_MODE=member PEEK_LIFE=keep PEEK_READ=any | /(?:${/^a|b/ & /./})+/     SEARCHED states None | after 'b' at pos 1 (n_end far): certain=None tentative-accepts=[[('P', 0, 1, True)]]
PEEK_MODE=exempt | programs 90 subjects 2790 mismatches 0
PEEK_MODE=member PEEK_LIFE=drop PEEK_READ=any | programs 90 subjects 2790 mismatches 0
PEEK_MODE=member PEEK_LIFE=keep PEEK_READ=any | programs 90 subjects 2790 mismatches 0
PEEK_MODE=member PEEK_LIFE=keep PEEK_READ=all | programs 90 subjects 2790 mismatches 603
   ('/(?:${/^a/ & /./})+/', 'aa', 'model', (False, (0, 1), [(0, 1), (1, 2)]), 'pgraph', (True, (0, 2), [(0, 2)]))
```

(`None` = more than the 5,000-state cap of `count_states`.)

**Fix shape (text).** Add one sentence at 3.4 (after :332) and one at 7.5:
- A PEEK-read member lives until the end of its SCOPE and is then dropped, as the SPAN checker is at its TEST:
  - the host `^`/`\A` member at its SPAN TEST;
  - `verdict` at the end of its label's scope;
  - `0`'s member at the definition's exit.
- A PEEK-read member never counts toward ACCEPT's "`obl` empty" test.
- Re-entering a span starts a fresh member, never a second copy.

Add the cells `/(?:${/^a/ & /./})+/` WHOLE `aa` (holds) and SEARCHED `aa` (0, 2) to U7's D27 cases, beside
`/^a|b/ & /./`.

**Blast and effort.** Blast: 3.4, 1.3, 7.5; the 7.5 unit's finiteness argument. Effort: small (text).
**Lesson** (the pattern the brief names): M1's fix moved the PEEK member out of the dead rows (a death rule) without
giving it a removal rule. This round's defect sits at the same seam.

### K2 (refusal of formable programs, hand-worked; PROPOSED DOC, a U7 binding item) `attempt-look`'s per-node BOT helper has no `A_BOOL` arm: span-relative anchors read as start-of-subject nodes

**What rev 3 says.**
- 3.10 :459 and 6.1 :552 add the `analyses[]` row `attempt-look`. It applies when (a) "a BOT-family node OUTSIDE every
  lookaround body" is present and (b) a `product`-row lookbehind is present.
- (a) is read at selection by one per-node helper over the AST ("one predicate, two walks (AST at selection, NFA at
  routing)").

**The defect.** Rev 3 lowers two kinds of anchor relative to the SPAN pair, never to the subject (1.3 :160):
- a host `^`/`\A` inside an `A_BOOL`'s host;
- an anchor in a checker body.

At the AST, before lowering, both are anchor nodes outside every lookaround body. The helper as written counts them as
BOT. Two consequences:
- The AST walk would disagree with the NFA walk (the lowered members are `N_CHK` events, not `N_CTX`/`N_GSTART`).
- A program with a product-row lookbehind anywhere would answer VM_ONLY. Under the no-VM default (vm-scope's LEAN)
  that is a compile error for a program that needs no ENG_ATTEMPT at all.

pgraph forms both witnesses and answers them (`ref_k2.out`):

```
/(?<=ab)c${/^x/ & /x/}/          'abcx': WHOLE F SEARCHED ('cx', 2) FIND-ALL [('cx', 2)] | 'zbcx': WHOLE F SEARCHED None FIND-ALL []
/(?<=ab)c${/\d+/ & /^\d$/}/      'abc1': WHOLE F SEARCHED ('c1', 2) FIND-ALL [('c1', 2)] | 'abc12': WHOLE F SEARCHED ('c1', 2) FIND-ALL [('c1', 2)]
```

The refusal itself is hand-worked: the `attempt-look` row is a C-level selection that no model covers.

**Fix shape.** At :459, change (a) to "outside every lookaround body and every `A_BOOL` (its host anchors and checker
bodies are span-relative, 1.3)". Make the helper's `A_BOOL` arm a U7 binding check, with the first witness above as
its cell. Text only. U1-U4 are unaffected (no `A_BOOL` before U7).

### K3 (doc; PROPOSED DOC) 3.7 still states "his sections are roles" without the READING label

3.7 :376 says: "the owner's candidate search / prematch / finalizer are roles of this kind". It is unlabelled, in the
same paragraph that rev 3 corrected for the attribution of reading (3). :90 and :644 now label the mapping as the
manager's READING; the record's correction entry keeps it "only as the manager's reading ..., unchecked". Fix: "are,
by the manager's reading, roles of this kind". Text only.

### K4 (NOTED; route to main, not a predicate need) The `bar(?=baz)` cover-plant evidence sentence is misattributed

REVISION 3, M3-2 (:20) says: "`bar(?=baz)` itself needs subjects longer than 5 (`plant_cover_plant_barbaz.out`,
random length <= 10: 543 wrong under the plant)". The cited file shows `bar(?=baz)` with 0 wrong. Its 543 are
`a(?=bc)b?` (135) and `a+?(?=a?b)` (408).

r125's F11 witness itself holds under rev 3, run by me with the rev 3 model (`f11_rev3.out`):
- `one.py` gives (0, 3), and nomatch with `rev_prime=False`; python `re` gives (0, 3).
- `seeds.py site=search gen=exh maxlen=6`: the cover plant is 1 wrong of 36,409, minimum witness `barbaz` from 0,
  model nomatch, libpcre2 (0, 3). `cover=fix` is 0 wrong.

So the plant's `bar(?=baz)` witness needs `barbaz` exactly. The design's plant row (:591, "`barbazx` ... planted
`0 6`") is not contradicted, but it is not what this model prints on `barbaz`. Main's evidence; noted only.

### NOTED

- **New r133 content read for predicate needs.**
  - NO_NEW_ACCEPT on the find-all retry root (:9, Part 8) excludes only an accept inside the start closure. For a
    SPAN program that is the empty span at START, the same exclusion as the regex case (hand-worked; `&` programs'
    retry is not modelled, because both the model and pgraph step past an empty match).
  - The machine-fact record, the cover/rev-end declines and the build-site caps touch no predicate ruling.
- **"One artifact per mode" (:621)** matches the predicate manager's ruled answer to r134's question.

## Witness table (every witness: expected, rev 3 model, reference)

Model = `design_rev3.py`, `PEEK_MODE=exempt` (rev 3's rule; `member` with `drop` prints identical lines, `diff`
clean). WHOLE = rev 3's WHOLE build. "pgraph" = inline comparison (`run_witnesses3_PEEK_MODE_exempt.out`: 56 subject
lines, 0 DIFF).

| round | witness | expected | rev 3 model | reference |
|---|---|---|---|---|
| r125 F1 | `/a/ & /b*/` WHOLE `a` | F | F | pgraph F |
| r125 F1 | `/a/ & ~/b*/` WHOLE `a` | H | H | pgraph H |
| r125 F1 | `/ab/ & /a/` on `ab` | WHOLE F, SEARCHED none | F, None | pgraph same |
| r125 F1 | `/\d+/ & ~/7\d*/` SEARCHED `a7 12`, FIND-ALL `7 12 77 37` | (3,5); [(2,4),(8,10)] | same | pgraph same |
| r125 F6 | `/(?i)${/(?![ab])./}/` WHOLE `A` | F | F (a F, c H, C H) | pgraph A:F a:F c:H C:H |
| r125 F11 | `bar(?=baz)` on `barbaz`, reverse priming | (0,3) | (0,3); nomatch with `rev_prime=False` | python `re` (0,3); libpcre2 via seeds 0 wrong under `cover=fix` |
| r130 N1 | `/a(?=b)/ & /a/`, `/a\b/ & /a/`, `/ab\b/ & /a.*/`, `/a(?<=xa)/ & /a/` | REFUSED operand-context | REFUSED (4/4) | pgraph ERROR operand-context (4/4) |
| r130 N1 | `/a(?=bc)/ & /a/`, `/(?<=a)b/ & /b/`, `/\ba/ & /a/` | stay refused | REFUSED (3/3) | pgraph ERROR (3/3) |
| r130 N1 | `/a(?<=a)b/ & /ab/`, `/a(?=b)b/ & /ab/`, `/ab(?<=ab)c/ & /.*/`, `/a\bb/ & /../`, `/a(?=bc)bc/ & /.*/` | formable | formable, answers AGREE | pgraph formable |
| r130 N2 | `x${/a$/ & /a/}y` WHOLE `xay` | H | H | pgraph H |
| r130 N2 | `/\d+/ & /^\d$/` SEARCHED `a12 1`; FIND-ALL `a12 1` | (1,2); [(1,2),(2,3),(4,5)] | same | pgraph same (and the ruled lines: `1` H, `12` F, `12 3` [(0,1),(1,2),(3,4)]) |
| r130 N3 | `(?:a|ab)(?!ab)` WHOLE `ab` | H | True (plants: post-filter False, anchored entry False) | python fullmatch True |
| r130 N6 | state counts `/[a-z]+/ & /b.*/`, `/(?:[a-z]+,)+/ & /a[a-z,]*/`, `/.*/ & /a.{3}/` (rev1 -> rev2 rows) | 6->3, 38->9, 18->9; answers equal | 6->3, 38->9, 18->9; 5/5 hashes equal across arms and equal to r134's | r134 `run_spancount2.out` hashes |
| r134 M1 | `/^a|b/ & /./` WHOLE `b` | H | H | pgraph H |
| r134 M1 | `x${/^a/ & /a/}y` WHOLE `xay` | H | H | pgraph H |
| r134 M1 | `/b|^a/ & /.+/` on `b`, `a` | WHOLE H, SEARCHED (0,1) | same | pgraph same |
| r134 M1 | `x${/b|^a/ & /./}` on `xb`, `xa` | H, (0,2) | same | pgraph same |
| r134 M3 | `a|ab` WHOLE `ab` | H | True (anchored-entry plant False) | python True; today's `(?:a|ab)\z` `0 2` |
| r134 M3 | `(?:a|ab)(?=b)b` WHOLE `abb` | H | True (anchored-entry plant False) | python True |
| r134 M3 | `a(?=b)|ab` WHOLE `ab` | H | True (anchored-entry plant False) | python True |
| r134 M3 | family-4 pools, seeds 125 / 7, WHOLE build | 0 | `win_mis` 0 / 0 (22,162 + 21,857 subjects); SEARCHED 0/0, FIND-ALL 0/0 | python `re` |
| r136 K1 | `/(?:${/^a/ & /./})+/` WHOLE / SEARCHED `aa` | H, (0,2) | H, (0,2) (`keep`+`all` read: F, (0,1)) | pgraph H, (0,2) |
| r136 K1 | `/(?:${/^a|b/ & /./})+/`, `/(?:x${/^a|b/ & /./})+/`, `/(?:${/b|^a/ & /.+/})+/` | pgraph's | AGREE (all subjects) | pgraph |
| r136 K1 | 90 host-`^` programs x 31 subjects | pgraph's | 0 mismatches (exempt, drop, keep+any); 603 (keep+all) | pgraph |
| r136 K2 | `/(?<=ab)c${/^x/ & /x/}/` SEARCHED `abcx` | formable, (2,4) | not modelled (selection row) | pgraph formable, `cx`@2 |

7.5's PEEK members (`verdict`, `0`) under rev 3's dead rows: they SURVIVE. The PEEK row (:322) comes first and names
them, so a dead `0` checker kills no thread that reads only `!0` or never reaches the condition. This is hand-worked:
neither member is modelled. Their LIFETIME is K1.

## Runs (pasted from output)

W-1 the witness set under rev 3 (`run_witnesses3_PEEK_MODE_exempt.out`, excerpts; the full file is beside this
review):

```
PEEK_MODE=exempt | /a(?=b)/ & /a/               | query: REFUSED (an upcoming reader (A_CTX after half / \b after byte) still unresolved at SPAN TEST) | pgraph: ERROR operand-context | 'ab': SEARCHED (0, 1)
PEEK_MODE=exempt | /a(?<=xa)/ & /a/             | query: REFUSED (consumed-side checker: 1 bytes since START < before reach 2) | pgraph: ERROR operand-context | 'xa': SEARCHED (1, 2) | 'ya': SEARCHED None
PEEK_MODE=exempt | /a(?=bc)/ & /a/              | query: REFUSED (an upcoming reader (obligation) still unresolved at SPAN TEST) | pgraph: ERROR operand-context | 'abc': SEARCHED (0, 1)
PEEK_MODE=exempt | /(?<=a)b/ & /b/              | query: REFUSED (A_CTX (behind): 0 bytes since START < before reach 1) | pgraph: ERROR operand-context | 'ab': SEARCHED (1, 2)
PEEK_MODE=exempt | /x${/a$/ & /a/}y/            | query: formable | pgraph: formable | 'xay': WHOLE H SEARCHED (0, 3) FIND-ALL [(0, 3)] [pgraph AGREE]
PEEK_MODE=exempt | /\d+/ & /^\d$/               | query: formable | pgraph: formable | '1': WHOLE H SEARCHED (0, 1) FIND-ALL [(0, 1)] [pgraph AGREE] | '12': WHOLE F SEARCHED (0, 1) FIND-ALL [(0, 1), (1, 2)] [pgraph AGREE] | 'a12 1': WHOLE F SEARCHED (1, 2) FIND-ALL [(1, 2), (2, 3), (4, 5)] [pgraph AGREE] | '12 3': WHOLE F SEARCHED (0, 1) FIND-ALL [(0, 1), (1, 2), (3, 4)] [pgraph AGREE]
PEEK_MODE=exempt | /x${/^a/ & /a/}y/            | query: formable | pgraph: formable | 'xay': WHOLE H SEARCHED (0, 3) FIND-ALL [(0, 3)] [pgraph AGREE]
PEEK_MODE=exempt | /^a|b/ & /./                 | query: formable | pgraph: formable | 'a': WHOLE H SEARCHED (0, 1) FIND-ALL [(0, 1)] [pgraph AGREE] | 'b': WHOLE H SEARCHED (0, 1) FIND-ALL [(0, 1)] [pgraph AGREE] | 'cb': WHOLE F SEARCHED (1, 2) FIND-ALL [(1, 2)] [pgraph AGREE]
PEEK_MODE=exempt | /(?:${/^a/ & /./})+/         | query: formable | pgraph: formable | 'a': WHOLE H SEARCHED (0, 1) FIND-ALL [(0, 1)] [pgraph AGREE] | 'aa': WHOLE H SEARCHED (0, 2) FIND-ALL [(0, 2)] [pgraph AGREE] | 'aaa': WHOLE H SEARCHED (0, 3) FIND-ALL [(0, 3)] [pgraph AGREE]
PEEK_MODE=exempt | /a/ & /b*/                   | query: formable | pgraph: formable | 'a': WHOLE F SEARCHED None FIND-ALL [] [pgraph AGREE]
PEEK_MODE=exempt | /a/ & ~/b*/                  | query: formable | pgraph: formable | 'a': WHOLE H SEARCHED (0, 1) FIND-ALL [(0, 1)] [pgraph AGREE]
PEEK_MODE=exempt | /ab/ & /a/                   | query: formable | pgraph: formable | 'ab': WHOLE F SEARCHED None FIND-ALL [] [pgraph AGREE]
PEEK_MODE=exempt | /(?i)${/(?![ab])./}/  WHOLE A:F a:F c:H C:H | pgraph WHOLE A:F a:F c:H C:H
(?:a|ab)(?!ab)     'ab'   python fullmatch True  | rev 3 WHOLE build (inside) True  | plant post-filter False | plant anchored entry + end==n False
a|ab               'ab'   python fullmatch True  | rev 3 WHOLE build (inside) True  | plant post-filter True  | plant anchored entry + end==n False
(?:a|ab)(?=b)b     'abb'  python fullmatch True  | rev 3 WHOLE build (inside) True  | plant post-filter True  | plant anchored entry + end==n False
a(?=b)|ab          'ab'   python fullmatch True  | rev 3 WHOLE build (inside) True  | plant post-filter True  | plant anchored entry + end==n False
PEEK_MODE=exempt | pgraph comparisons: 56 subject lines, 0 DIFF
```

The other arms (the same file per arm):
- `PEEK_MODE=span` (rev 2, the mutated arm) gives 23 DIFF and reproduces r134's M1 failures.
- `member` + `keep` + `all` gives 10 DIFF.
- `member` + `drop` and `member` + `keep` + `any` give 0 DIFF; their lines are identical to exempt's with the tag
  stripped (`diff`).

W-2 F11 (`f11_rev3.out`):

```
((0, 3), None) admitted= True
(None, ('rev', 3)) admitted= True
python re bar(?=baz) on barbaz -> (0, 3)
cover=plant gen=exh maxlen=6
bar(?=baz)                     cases= 36409 wrong=    1 states=(8, 8, 8, 4, 6) minwit=(6, 'barbaz', 0, None, (0, 3))
cover=fix gen=exh maxlen=6
bar(?=baz)                     cases= 36409 wrong=    0 states=(8, 8, 8, 4, 6) minwit=-
```

W-3 host-`^` sweep (`run_hostcaret_sweep.out`): pasted under K1.

W-4 family 4 under the rev 3 model (`run_f4_rev3_s125.out`, `run_f4_rev3_s7.out`,
`run_f4_rev3_s125_memberdrop.out`):

```
PLANT= SUBSUME=True RES_MODE=rev2 seed=125: {'pats': 400, 'built': 322, 'subj': 22162, 's_mis': 0, 'w_mis': 85, 'win_mis': 0, 'wap_mis': 1236, 'f_mis': 0, 'minlen': 1}
PLANT= SUBSUME=True RES_MODE=rev2 seed=7: {'pats': 400, 'built': 317, 'subj': 21857, 's_mis': 0, 'w_mis': 46, 'win_mis': 0, 'wap_mis': 921, 'f_mis': 0, 'minlen': 1}
PLANT= SUBSUME=True RES_MODE=rev2 seed=125: {'pats': 400, 'built': 322, 'subj': 22162, 's_mis': 0, 'w_mis': 85, 'win_mis': 0, 'wap_mis': 1236, 'f_mis': 0, 'minlen': 1}
```

Key to the counts:
- `win_mis`: rev 3's WHOLE build against python `fullmatch`. It is 0 in all three runs.
- `w_mis`: r125's post-filter plant.
- `wap_mis`: rev 2's anchored-entry plant.

Its MISMATCH lines are all `w_mis` (post-filter) lines. The third run is the `member`/`drop` arm: identical.

W-5 N6 (`run_spancount3_rev1.out`, `run_spancount3_rev2.out`, `run_spancount3w.out`; `NORMFRESH=0`):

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

All five answer hashes are equal:
- between rev1 and rev2;
- between the WHOLE-build hash (`run_spancount3_*`) and r134's post-filter hash (`run_spancount3w.out`);
- and to r134's `run_spancount2.out`.

W-6 subsumption and F8 under the WHOLE build (`min_whole3.out`, `run_f8_rev3.out`):

```
SUBRULE=rev1: 0 mismatching patterns
a(?=b*c)b            SEARCHED CAP    WHOLE 4
(?:ab?(?=b*c))+      SEARCHED CAP    WHOLE 5
a(?=b*c)b            subjects 1093 mismatches 0
(?:a(?!b*c))*        subjects 1093 mismatches 0
```

W-7 today's binary (`pcrec_whole3.out`):

```
a|ab                     ab -> match 0 1 | engine "dfa"
(?:a|ab)\z               ab -> match 0 2 | engine "dfa"
(?:a|ab)(?!ab)           ab -> match 0 1 | engine "vm"
(?:(?:a|ab)(?!ab))\z     ab -> match 0 2 | engine "vm"
```

## PROBED-AND-HELD

- **r125:**
  - F1's three lines and the ruled `\d+ & ~7\d*` lines;
  - F6 (`A` fails);
  - F11 (`barbaz` (0, 3), primed reverse; the cover decline holds it, the plant breaks it).
- **r130:**
  - N1: 7 refused and 5 formable, all against pgraph;
  - N2's host `$` and anchor-only body;
  - N3's `(?:a|ab)(?!ab)`;
  - N6's counts and answer identity.
- **r134:**
  - M1's four programs;
  - M3's four regexes and the family-4 pools: WHOLE build 0 mismatches.
- **The mutated arms reproduce each earlier defect:**
  - `span` gives M1's failures (23 DIFF);
  - the anchored-entry plant gives 1,236 / 921;
  - the post-filter gives 85 / 46.
- **Record checks:** respected, except K3's label residue:
  - vm-scope (the default a LEAN, :459's refusal "under a no-VM restriction");
  - size-policy;
  - unused-definition-error (scope a LEAN plus reading);
  - restriction-targets (subtraction, override; its reading (3) now named restriction-per-definition);
  - the per-section IDEA and the "names are his" correction.

## Count

- **r134 M1-M7:**
  - APPLIED: 5 (M1 with a gap: K1);
  - PARTLY: 1 (M4: K3);
  - carried NOTED: 1 (M7);
  - NOT APPLIED or CHANGED: 0.
- **New findings: 4.**
  - FIX-NOW: 1 (K1: PEEK member lifetime; finiteness, and answers under one read).
  - DOC: 2 (K2: `attempt-look`'s `A_BOOL` arm; K3: the 3.7 label).
  - NOTED: 1 (K4, route to main).
  - Owner question: 0.
- **Witnesses:** every witness of r125, r130 and r134 holds under rev 3's rules: 56 subject lines, 0 DIFF against
  pgraph; 0 WHOLE mismatches over 44,019 family-4 subjects.

Rev 3 decides no listed owner question.

## Files (scratch, `run/`)

- **Models:** `design_rev3.py` (rev 3's rules; arms `PEEK_MODE` exempt|member|span, `PEEK_LIFE`, `PEEK_READ`, plus
  r134's `RES_MODE`, `HOST_ANCHOR`, `QUERY`, `NORMFRESH`; the `plus` construct). r134's and r130's originals are kept
  unchanged beside it: `design_rev2.py`, `design_rev1.py`, `run_witnesses2.py`, `run_f4_rev2.py`,
  `run_spancount2.py`, `ref_pgraph2.py`, and the rest.
- **Drivers:** `run_witnesses3.py`, `run_hostcaret_sweep.py`, `run_peeklife_count.py`, `run_f4_rev3.py`,
  `run_spancount3.py`, `run_spancount3w.py`, `min_whole3.py`, `run_f8_rev3.py`, `ref_k2.py`, `probe_pgraph.py`,
  `pools.sh`.
- **Outputs:** `run_witnesses3_PEEK_MODE_*.out` (5 arms), `run_hostcaret_sweep.out`, `run_peeklife_count.out`,
  `run_f4_rev3_s125.out`, `run_f4_rev3_s7.out`, `run_f4_rev3_s125_memberdrop.out`, `run_spancount3_rev1.out`,
  `run_spancount3_rev2.out`, `run_spancount3w.out`, `min_whole3.out`, `run_f8_rev3.out`, `f11_rev3.out`,
  `ref_k2.out`, `pcrec_whole3.out`.
- **Read copies (scratch root):** `graph_form_rev3.md`, `graph_form_rev2.md`, `COND-FAMILY.pred-rev28.md`,
  `bb.pred-rev28.md`, `r134.md`, `r130.md`, `r125.md`.
- **Run as:** `PTREE=/home/pcrec/projects/pcrec timeout N python3 -I -B <script>` from `run/`, with arms set by
  environment variables as each output line names. F11: the exported model `model/` with
  `BORACLE2=<scratch>/boracle2`.

## End

CRITIC COMPLETE
