# Review r137 gfdesign-pred5: [GRAPH-FORM] design rev 4, predicate-needs SEAM CHECK (dispositions RULED)

For filing as `docs/dev/reviews/2026-12-01-r137-gfdesign-pred5.md`. Single critic, read-only. Scripts and outputs are
in `$PCREC_TMPDIR/scratch/crit-gfdesign-pred5/run/` (copy into a sibling directory when filing).

## Subject and freeze

- SUBJECT: `docs/design/graph_form.md` PROPOSED rev 4 at main merge bae396b09 (saved as `rev4.md`, 745 lines),
  diffed against rev 3 at bc3fca12a (`rev3.md`, 726 lines). Line cites (`:N`) are to `rev4.md`.
- REQUIREMENTS: r136 (`docs/dev/reviews/2026-12-01-r136-gfdesign-pred4.md`, its "Dispositions RULED" and K1-K4)
  and its scripts; r135 (`docs/dev/reviews/2026-12-01-r135-graphform4.md`, read ONLY to classify the diff: its
  FIXCHECK-1..5, nits and "Manager rulings").
- Not read (DENYLIST honoured): `docs/dev/lanes/graphdesign*` (including `graphdesign5_report.md`, which the
  rev 4 commit range adds), git log bodies, other worktrees, the box queue.
- Tools: `python3 -I -B` under `timeout`, `nice -n 19`; `boracle2` built in scratch from the model's `boracle2.c`
  against libpcre2 (F11 only). No make, no suites, no box queue.

## Method

- Main's adopted model `docs/design/graph_form_model/predmodel.py` (at bae396b09) differs from r136's
  `design_rev3.py` in the header and three lines, all `PEEK_LIFE == 'scope'` (`diff`, by reading):
  - :214 and :307: P members are filtered before ACCEPT's "`obl` empty" test (the clause "never counts toward ACCEPT").
  - :280: at SPAN START, any older P member of the same checker is removed (the clause "re-entry = a fresh member").
  - The drop at SPAN TEST is the existing `drop` path (:289 keeps a P member only under `keep`).
  So `PEEK_LIFE=scope` is rev 4's rule as written. I ran it, and not a copy of my own, for every rev 4 line below.
- The three drivers `pred_witnesses.py`, `pred_hostcaret.py` and `pred_peeklife.py` are r136's scripts with only
  the import changed. The rest of r136's drivers (`run_f4_rev3.py`, `min_whole3.py`, `run_f8_rev3.py`,
  `run_spancount3{,w}.py`) I copied to `*_p4.py`, changing only the import line to `predmodel`, and ran with
  `PEEK_MODE=member PEEK_LIFE=scope PEEK_READ=all`.
- References:
  - pgraph (`docs/dev/lanes/predgraph1_evidence/pgraph.py`, mark rule `left`);
  - python `re`;
  - libpcre2 through the exported rev 4 regex-level model (`seeds.py`, `boracle2`), for F11.
- Plants run in the same loop: `keep`+`all` (rev 3's text), `keep`+`any`, `drop`, `exempt`.

## 1. The rev 3 -> rev 4 diff, classified

I took a word diff of `graph_form.md` (`wdiff.txt`) and assigned every changed fragment to an item:

| changed text (section) | item | in the ruled list? |
|---|---|---|
| STATUS line; old status kept as "Rev 3:" | admin | yes (status) |
| REVISION 4 block (:8-22): summary, M4-0..M4-3 runs, today's-binary line | K1 / FIXCHECK-1/-3 evidence; r135 rulings recorded | yes |
| REVISION 3 M3-2 sentence (`plant_cover_plant_barbaz.out`: "543 ... all from `a(?=bc)b?` (135) and `a+?(?=a?b)` (408)"; `w_sites.txt`, 10) | r136 K4 (NOTED, applied as "fixed because it was wrong"); also records the generator arguments, r135's nit | yes |
| 1.3 (:177): "**Its lifetime**" sentence + the two cells `/(?:${/^a/ & /./})+/` | r136 K1 | yes |
| 3.4 (:351): "A PEEK-read member's LIFETIME" paragraph | r136 K1 | yes |
| 3.7 (:395): "are, by the MANAGER'S READING (7.6), roles of this kind" | r136 K3 | yes |
| 3.10 dead-start row: `(?<=b)\|(?<!b)a` find-all on `ba`, REACH the iterator's retry | r135 FIXCHECK-4 | yes |
| 3.10 `cover` reads `Job.adfa`'s record (two places) | r135 FIXCHECK-5 | yes |
| 3.10 ENG_ATTEMPT paragraph (:478): `(?m)^` joins (a); (a) skips `A_BOOL`; the row's place `node_derived` after `captures`; the ONE WHY walk; `pcrec_start_anchor_of` not reused as is; ruling (1) quoted; the `A_BOOL` arm a U7 binding check | FIXCHECK-1, -2, -3; r136 K2; r135 ruling (1); r135's "general form" standing question (proposed for folding into FIXCHECK-1's text) | yes |
| 3.11: `PCREC_DFA_BUILD_TRACE` RULED, test-only lever | r135 ruling (2) / FREEZE NOTE | yes |
| 6.1: WHY sibling sentence; the row's text (`(?m)^`, `A_BOOL`, node_derived, WHY walk) | FIXCHECK-1, -2, -3; K2 | yes |
| 6.3: the find-all witness; plant row; WHY-order drills | FIXCHECK-4, -1, -3 | yes |
| 7.5 `verdict` (:655) and `0` (:656) lifetime sentences; finiteness restated | r136 K1 | yes |
| U7 row (:691): the cells; the state-count pin; the `A_BOOL` arm witness | r136 K1, K2 | yes |
| open question 8 marked RULED | r135 ruling (1) | yes |

Result: **every change is one of r136 K1-K4 or a ruled r135 item, and nothing else moved.** One sentence goes a
little beyond FIXCHECK-1's text: the WHY sentence "would name offset 8, hand-counted (r135 wrote 9)" corrects
r135's own number. It is still FIXCHECK-1.

Not applied, all consistently with the rulings, which list only FIXCHECK-1..5 and K1-K3:
- r135's nits: M5's "EVERY" vs "ANY" spelling, and the fifth dead-start reader `dfa_interior_dead`;
- r135's PLAN item: adopt the find-all loop driver.

The diff also adds the model files `predmodel.py`, the `pred_*.py` drivers and `out/rev4/`. They are evidence (the
REVISION 4 block's "Evidence" bullet), not design text.

## 2. r136 K1-K4

| item | status | rev 4 lines | note |
|---|---|---|---|
| **K1** PEEK-read member lifetime | **APPLIED** | :12, :177, :351, :655, :656, :691 | See the clause-by-clause check below |
| **K2** `attempt-look` helper's `A_BOOL` arm | **APPLIED** | :14, :478, :571, :691 | (a) now reads "AND OUTSIDE every `A_BOOL`" with the reason (span-relative, lowered to `N_CHK`, no BOT node). The arm is a U7 binding check, witness `/(?<=ab)c${/^x/ & /x/}/`, "formable; pgraph SEARCHED `abcx` (2, 4)". RUN: pgraph `'abcx'`: SEARCHED `('cx', 2)`, i.e. (2, 4) (`ref_k2.out`). The refusal half stays hand-worked (a C selection row; no model) |
| **K3** 3.7's label | **APPLIED** | :395 | "the owner's candidate search / prematch / finalizer are, by the MANAGER'S READING (7.6), roles of this kind [r136 K3]" |
| **K4** `bar(?=baz)` evidence sentence | **APPLIED** (NOTED, fixed anyway) | :35-37 | Now: 0 wrong for `bar(?=baz)` in that file; red only on `barbaz`, 1 of 36,409 under `cover=plant`. RUN this round: same counts (W-7) |

K1, clause by clause (the ruling's wording, then rev 4):
- **Lives to its scope's end and is then dropped.**
  - The host `^`/`\A` member at its SPAN TEST: :177 and :351.
  - `verdict` at the end of its label's scope: :351 and :655.
  - `0`'s member at the definition's exit: :351 and :656.
- **Never counts toward ACCEPT's "`obl` empty".** :351, :177, :655 and :656.
- **Re-entry starts a fresh member, never a second copy.** :351 ("so a thread carries at most one member per
  checker"), :177, :655 and :656.
- **The 7.5 finiteness claim, restated.** :656: the claim holds "for SEARCHED and FIND-ALL too ... no tentative
  accept carries a member nothing resolves". Rev 3's unconditional claim is withdrawn: "WHOLE was unaffected, `dist`
  absent there". It is marked hand-worked (`0` is not modelled). The `verdict` bullet (:655) gives the lifetime but no
  finiteness sentence; the `0` bullet's sentence is the 7.5 claim. Adequate.
- **The cells.** `/(?:${/^a/ & /./})+/` WHOLE `aa` holds and SEARCHED `aa` gives (0, 2): in U7's D27 cases (:691)
  and at 1.3 (:177). The SEARCHED state-count pin on `/^a|b/ & /./` (2 states) is in U7's binding list (:691).

1.3 still says "the member is kept (or replaced by that constant) and NEVER kills the thread" just before the new
lifetime sentence. Read with that sentence, "kept" means "kept within its scope", so it is not a defect. It is
noted under J4.

## 3. The witness set under rev 4's rules

Model: `predmodel.py`, `PEEK_MODE=member PEEK_LIFE=scope PEEK_READ=all` (rev 4's rule, the stricter read), unless a
row says otherwise. "pgraph" is the inline comparison in the driver.

| round | witness | expected | rev 4 model | reference |
|---|---|---|---|---|
| r125 F1 | `/a/ & /b*/` WHOLE `a` | F | F | pgraph F |
| r125 F1 | `/a/ & ~/b*/` WHOLE `a` | H | H | pgraph H |
| r125 F1 | `/ab/ & /a/` on `ab` | WHOLE F, SEARCHED none | F, None | pgraph same |
| r125 F1 | `/\d+/ & ~/7\d*/` SEARCHED `a7 12`, plus 3 more subjects | (3,5) | (3,5); all AGREE | pgraph same |
| r125 F6 | `/(?i)${/(?![ab])./}/` WHOLE A/a/c/C | F F H H | F F H H | pgraph F F H H |
| r125 F11 | `bar(?=baz)` on `barbaz`, reverse priming | (0,3) | `one.py` (0,3); nomatch with `rev_prime=False`; `seeds` exh maxlen 6: `cover=plant` 1/36,409 wrong (minwit `barbaz` from 0, oracle (0,3)), `cover=fix` 0 | python `re` (0,3); libpcre2 via `boracle2` |
| r130 N1 | `/a(?=b)/ & /a/`, `/a\b/ & /a/`, `/ab\b/ & /a.*/`, `/a(?<=xa)/ & /a/` | REFUSED | REFUSED 4/4 | pgraph ERROR operand-context 4/4 |
| r130 N1 | `/a(?=bc)/ & /a/`, `/(?<=a)b/ & /b/`, `/\ba/ & /a/` | stay refused | REFUSED 3/3 | pgraph ERROR 3/3 |
| r130 N1 | `/a(?<=a)b/ & /ab/`, `/a(?=b)b/ & /ab/`, `/ab(?<=ab)c/ & /.*/`, `/a\bb/ & /../`, `/a(?=bc)bc/ & /.*/` | formable | formable, all AGREE | pgraph formable |
| r130 N2 | `x${/a$/ & /a/}y` WHOLE `xay` | H | H | pgraph H |
| r130 N2 | `/\d+/ & /^\d$/` on `1`, `12`, `a12 1`, `12 3` | ruled lines | AGREE (e.g. `a12 1` (1,2), [(1,2),(2,3),(4,5)]) | pgraph same |
| r130 N3 | `(?:a\|ab)(?!ab)` WHOLE `ab` | H | True (post-filter plant False, anchored-entry plant False) | python fullmatch True |
| r130 N6 | `/[a-z]+/ & /b.*/`, `/(?:[a-z]+,)+/ & /a[a-z,]*/`, `/.*/ & /a.{3}/` SEARCHED states rev1->rev2 | 6->3, 38->9, 18->9 | 6->3, 38->9, 18->9; all 10 answer hashes equal across arms; outputs byte-identical to r136's | r136 `run_spancount3_*.out`, `run_spancount3w.out` |
| r134 M1 | `/^a\|b/ & /./` on `a`, `b`, `cb` | H,(0,1); H,(0,1); F,(1,2) | same | pgraph same |
| r134 M1 | `x${/^a/ & /a/}y` WHOLE `xay` | H | H | pgraph H |
| r134 M1 | `/b\|^a/ & /.+/` on `b`, `a` | H, (0,1) | same | pgraph same |
| r134 M1 | `x${/b\|^a/ & /./}` on `xb`, `xa` | H, (0,2) | same | pgraph same |
| r134 M3 | `a\|ab`, `(?:a\|ab)(?=b)b`, `a(?=b)\|ab` WHOLE | H | True (anchored-entry plant False) | python fullmatch True |
| r134 M3 | family-4 pools, seeds 125 and 7, WHOLE build | 0 | `win_mis` 0 / 0 (22,162 + 21,857 subjects); `s_mis` 0/0, `f_mis` 0/0; plants `w_mis` 85/46, `wap_mis` 1,236/921 (byte-identical to r136's apart from the header line) | python `re` |
| r136 K1 | `/(?:${/^a/ & /./})+/` WHOLE / SEARCHED `aa` | H, (0,2) | **H, (0,2)** (`keep`+`all` plant: F, (0,1)) | pgraph H, (0,2) |
| r136 K1 | `/(?:${/^a\|b/ & /./})+/`, `/(?:x${/^a\|b/ & /./})+/`, `/(?:${/b\|^a/ & /.+/})+/` | pgraph's | AGREE (all subjects) | pgraph |
| r136 K1 | 90 host-`^` programs x 31 subjects | 0 mismatches | **0** (`scope`+`all`, `scope`+`any`); plant `keep`+`all` **603** | pgraph |
| r136 K1 | SEARCHED machines close: `/^a\|b/ & /./`, `x${/^a/ & /a/}y`, `/(?:${/^a\|b/ & /./})+/`, `/(?:x${/^a\|b/ & /./})+/`, `/(?:${/b\|^a/ & /.+/})+/` | finite | **2, 4, 2, 3, 2 states**; no tentative accept carries `P` | `keep` (both reads): all five past the 5,000 cap, tentative `[('P', 0, 1, True)]` |
| r136 K2 | `/(?<=ab)c${/^x/ & /x/}/` SEARCHED `abcx` | formable, (2,4) | not modelled (selection row) | pgraph `('cx', 2)` = (2,4) |
| F8 (r130/r134) | `a(?=b*c)b` etc. | WHOLE finite, answers = `re` | WHOLE 4/4/4/4/5/6; 1,093 subjects x 4 patterns, 0 mismatches | python `re` |
| subsumption | `min_whole3` | 0 | `SUBRULE=rev1: 0 mismatching patterns` | python `re` |

Totals:
- **56 witness subject lines, 0 DIFF** against pgraph under `scope`+`all` and `scope`+`any`. The two outputs are
  identical once the arm tag is stripped, and identical to r136's `exempt` run with its tag stripped.
- Plant `keep`+`all`: **10 DIFF**.
- My `scope`+`all` witness and host-`^` outputs, and the `keep`+`all` premise outputs, are byte-identical to main's
  committed `out/rev4/` files. My `l_*` outputs concatenated equal `out/rev4/rev4_k1_peeklife.out`.

**main's `predmodel.py` has no check of its own.** It has no `__main__` and no test function (grep count 0). Run bare
it prints nothing (`predmodel_bare.out`: rc 0, 0 bytes). The plant goes red through its drivers. Their LAST lines:
- `pred_witnesses.py`, `keep`+`all`: `PEEK_MODE=member PEEK_LIFE=keep PEEK_READ=all | pgraph comparisons: 56 subject
  lines, 10 DIFF`.
- `pred_hostcaret.py`, `keep`+`all`: its LAST line is an example tuple. The count is its FIRST line: `... | programs
  90 subjects 2790 mismatches 603` (J3).

## 4. Owner questions: does rev 4 decide any?

I counted each name's mentions in rev 3 and rev 4 (`owner_q_counts.out`). All are equal:
- default-target-extras 4/4; REQ-OPEN 15/15; and-edge-mark 8/8; minus-i-over-result 4/4; case-free 3/3; `(?^)` 3/3;
- widened-labels 5/5; right-labels-pass 2/2; ahead-placement 3/3; flag-over-text-and 2/2; flag-over-not-ahead 1/1;
  case-flag-mixed 1/1;
- per-section 4/4; restriction-per-definition 2/2; whole library 2/2 and whole-library 1/1; LEAN 3/3.

Three words moved, and only these:
- "sections are" 6->7 and "roles" 6->7: the REVISION 4 block's K3 note;
- READING 33->35: K3's label at 3.7, and the block's note on it.

restriction-per-definition's one `+` diff line is the 3.7 paragraph, rewritten by K3's label. The name's own text is
unchanged.

| question | rev 4 | verdict |
|---|---|---|
| default-target-extras (REQ-OPEN) | unchanged; lean "include both" | not decided |
| and-edge-mark | unchanged | not decided |
| minus-i-over-result | unchanged | not decided |
| case-free-class-mark | unchanged, queued REQ-OPEN | not decided |
| the `(?^)` mark | unchanged, F12's PLAN | not decided |
| widened-labels | "decided by construction ... side (a)", routed | decided by construction and routed, as allowed |
| right-labels-pass | unchanged (U6's rule) | not decided |
| ahead-placement | unchanged (the `eval_at` field only) | not decided |
| flag-over-text-and | unchanged | not decided |
| flag-over-not-ahead, case-flag-mixed | unchanged, listed | not decided |
| restriction-per-section (IDEA) | "sections are roles/stages" is now the MANAGER'S READING at 3.7 too (K3), as well as :90 and 7.6 | not decided; labelled |
| restriction-per-definition | named OPEN, unchanged | not decided |
| whole-library formability scope | LEAN + reading, unchanged | not decided |

**Rev 4 decides no open owner question.** The two new RULED marks (3.10's open question 8 and 3.11's
`PCREC_DFA_BUILD_TRACE`) are main's own r135 rulings on engine-internal choices, not owner questions.

## Dispositions RULED (predicate manager, 2026-12-01)

Filed by the predicate manager; scripts and outputs in `2026-12-01-r137-gfdesign-pred5/` (the critic's `run/`).
VERDICT ACCEPTED: rev 4 meets the predicate needs for a build go; the predicate side has no objection to main asking
the owner for it. Every proposed disposition ACCEPTED: DOC J1 (one clause at 1.3: the PEEK reads the member of "the
innermost `A_BOOL` whose host holds p"; the two-line keyed fix to `predmodel.py`; the cell `/(?:${/^a|b/ & /./}b)+/ &
/.+/` WHOLE `abab` holds, SEARCHED (0, 4) into U7's D27 cases; nested shapes into `pred_hostcaret.py`'s population),
J2 (the model's defaults = the rule of record, or each driver requires the arm), J3 (a final verdict line on each
driver); NOTED J4 (K1's ACCEPT and re-entry clauses bite only for `verdict` and `0`: U7's D27 author and the 7.5
build carry the plant), J5 (main's, not a predicate need). The DOC items may ride with the build's first unit; no
further predicate round is asked on them.

## New findings (rev 4)

### J1 (model defect found by a probe outside the committed population; PROPOSED DOC: one text clause + a model fix + a U7 cell) With nested spans the model's host-`^` PEEK is not keyed to its span, so `scope`+`all` gives wrong answers there

**Run** (`probe_nested.py`, six programs outside r136's 90-program sweep, every subject over `ab` up to length 4;
`probe_nested.out`):

```
PEEK_MODE=member PEEK_LIFE=scope PEEK_READ=all | /(?:${/^a|b/ & /./}b)+/ & /.+/     subjects 31 mismatches 2 SEARCHED states 4 first ('abab', (False, (0, 2), [(0, 2), (2, 4)]), (True, (0, 4), [(0, 4)]))
PEEK_MODE=member PEEK_LIFE=scope PEEK_READ=all | nested/sequential probe: subjects 186 mismatches 2
PEEK_MODE=member PEEK_LIFE=scope PEEK_READ=any | nested/sequential probe: subjects 186 mismatches 0
PEEK_MODE=member PEEK_LIFE=drop PEEK_READ=any | nested/sequential probe: subjects 186 mismatches 0
PEEK_MODE=exempt | nested/sequential probe: subjects 186 mismatches 0
PEEK_MODE=member PEEK_LIFE=keep PEEK_READ=all | nested/sequential probe: subjects 186 mismatches 30
```

**Cause** (by reading `predmodel.py`, confirmed by a patched run):
- `build` (:118) adds a checker to `M.peek` for every `^` edge in its host's state range. An inner span's `^` therefore
  also gives the OUTER checker a P member.
- The PEEK read (:244) takes EVERY P member on the thread, whatever its checker.

In the nested program the outer member has stepped past 0, so the `all` read fails the inner `^`. Rev 4's M4-1
sentence says the two reads "agree by construction". That holds per checker, but this model does not read per
checker.

**Model fix, RUN** (`predmodel_j1.py`, two lines: the innermost span claims the `^` edge, and the PEEK reads only
that checker's member; `probe_j1.out`):
- `scope`+`all`: nested probe 0; 90-program sweep 0; witnesses 0 DIFF.
- `scope`+`any`: the same three zeros.
- Plant `keep`+`all`: still red, 12 / 603 / 10 DIFF.

**The design text** (hand-worked):
- 1.3 (:177) says "`^`/`\A` at a host point p: a PEEK of an empty-body span checker started at SPAN START". It does
  not say WHICH span when one `&`'s host holds another.
- The natural lowering (each `A_BOOL` lowers its own host's anchors) gives the innermost span, which is pgraph's
  answer (`abab` WHOLE H, SEARCHED (0, 4)). So I read the text as not wrong.
- But "which member does a PEEK read has one answer" (:351) is true only per checker. The text never states the
  checker is the innermost enclosing span's.

**Proposed disposition: DOC.** This is not FIX-NOW: the text's natural reading answers right. The defect is in the
evidence model, not the design.
- Add to 1.3: "the innermost `A_BOOL` whose host holds p".
- Apply the two-line keyed fix to `predmodel.py`.
- Add the cell `/(?:${/^a|b/ & /./}b)+/ & /.+/` WHOLE `abab` (holds), SEARCHED (0, 4) to U7's D27 cases.
- Add the nested shapes to `pred_hostcaret.py`'s population. Today they are a population nobody counts (K35's shape).

### J2 (DOC) `predmodel.py`'s defaults are not rev 4's rule

- `PEEK_MODE` defaults to `exempt` and `PEEK_LIFE` to `drop` (:41-42). The adopted header says "rules and defaults
  unchanged".
- A bare driver run therefore tests r134's `exempt` arm, not the rule of record. The rule is
  `PEEK_MODE=member PEEK_LIFE=scope`, passed through the environment as the model's CLAUDE.md says.
- `exempt` happens to give the same answers on every population run here, so nothing is wrong today. It is a silent
  default (house rule `pcrec-no-silent-defaults`).
- Proposed: make `member`/`scope` the default, or have each driver print and require the arm. Model only.

### J3 (DOC) The drivers carry no single verdict line

- `pred_hostcaret.py` prints its count FIRST and then up to five example tuples, so its last line is not the
  verdict.
- `pred_peeklife.py` prints no summary line.
- `pred_witnesses.py` does end on its count.
- Proposed: a final `VERDICT ... mismatches N` / `states ...` trailer on each driver, so a reader of the LAST line
  (the house discipline) reads the verdict. Model only.

### J4 (NOTED) Two of K1's four clauses have no model witness

- `scope` and `drop` give identical outputs on every run here: witnesses (`diff` clean with tags stripped), the
  sweep, the state counts and the nested probe under `any`.
- The reason: once a host `^` member is dropped at its SPAN TEST, it never reaches N_ACCEPT and never meets a
  re-entry. The clauses "never counts toward ACCEPT's `obl` empty" and "re-entry starts a fresh member" are therefore
  unexercised for host anchors. Their only bite is `verdict` and `0` (7.5), which are hand-worked.
- Rev 4 says so: "`verdict` and `0` are not modelled (hand-worked, 7.5)".
- Noted so that U7's D27 author and the `0`/`verdict` build carry the plant: a `0` member left in `obl` at N_ACCEPT
  makes SEARCHED not close. Also noted: 1.3's surviving "the member is kept" reads correctly only beside the new
  lifetime sentence.

### J5 (NOTED; route to main, not a predicate need) r135's ruling on rev 4's open question is not in rev 4's text

- r135's "Manager rulings" (Rev 4's OPEN QUESTION 1) declares `--engine=dfa '(a)(?<=ab)c'` (unanchored) a predicted
  U3 mover, moving to the `--no-captures` advice.
- Rev 4 at bae396b09 names only `^(a)(?<=ab)c` among the non-movers, and holds no declared-mover line for the
  unanchored form (grep).
- By hand: with no BOT node, `attempt-look` does not fire and the lookbehind lowers, so the advice becomes true,
  consistent with rev 4's 3.10.
- U3's identity gate needs the mover declared in the design's predicted set. Main's item.

## PROBED-AND-HELD

- The diff touches only ruled items. K1-K4 APPLIED.
- The full r125/r130/r134/r136 witness set: 0 DIFF under rev 4's rule, with both reads.
- The 90-program host-`^` sweep: 0.
- The five SEARCHED machines close at 2/4/2/3/2 states.
- Family-4 pools: 0 WHOLE mismatches.
- N6 counts and hashes, byte-identical to r136's.
- F8 and subsumption: 0.
- F11 `barbaz` (0, 3), with the cover plant red.
- Plants red: `keep`+`all` 603 / 10 DIFF; `keep` does not close.
- K2's witness: formable, (2, 4).
- No owner question decided.

## Count

- Diff: 17 changed lines (15 rows in section 1), all within r136 K1-K4 and r135's ruled items; 0 outside.
- r136: 4 APPLIED (K1, K2, K3, K4), 0 PARTLY, 0 NOT, 0 CHANGED.
- Witnesses:
  - 56 subject lines, 0 DIFF;
  - 2,790 sweep subjects, 0;
  - 44,019 family-4 subjects, 0 WHOLE mismatches;
  - 5/5 machines close;
  - F11 holds.
- New findings: 5.
  - FIX-NOW: 0.
  - DOC: 3 (J1, J2, J3; J1 carries a text clause and a U7 cell).
  - NOTED: 2 (J4, J5).
  - Owner question: 0.

## VERDICT

**Rev 4 meets the predicate needs for a build go.** J1's nested-span clause, model fix and U7 cell are DOC items that
can ride the build. They do not block it.

## Files (scratch, `run/`)

- **Models:**
  - `predmodel.py` (main's, copied unchanged);
  - `predmodel_j1.py` (J1's two-line keyed fix, a probe only);
  - r136's `design_rev{1,2,3}.py`, kept for reference.
- **Drivers:**
  - `pred_witnesses.py`, `pred_hostcaret.py`, `pred_peeklife.py` (main's, unchanged), and their `*_j1.py` variants;
  - `probe_nested.py` and `probe_nested_j1.py` (new);
  - `run_f4_rev3_p4.py`, `min_whole3_p4.py`, `run_f8_rev3_p4.py`, `run_spancount3_p4.py`, `run_spancount3w_p4.py`
    (r136's drivers with the import changed);
  - `ref_k2.py`;
  - `runall.sh`.
- **Outputs:**
  - `w_*.out`, `h_*.out`, `l_*.out` (six arms each);
  - `f4_scope_s{125,7}.out`, `min_whole_scope.out`, `f8_scope.out`;
  - `spancount_scope_rev{1,2}.out`, `spancountw_scope.out`;
  - `ref_k2.out`, `f11_rev4.out`;
  - `probe_nested.out`, `probe_j1.out`;
  - `predmodel_bare.out`, `owner_q_counts.out`.
- **Scratch root:**
  - `rev3.md`, `rev4.md`, `diff.txt`, `wdiff.txt`;
  - `model/` (bae396b09's `graph_form_model/`, exported for F11);
  - `boracle2`, `barbaz.txt`.
- **Run as:** `PTREE=/home/pcrec/projects/pcrec PEEK_MODE=.. PEEK_LIFE=.. PEEK_READ=.. timeout N python3 -I -B
  run/<script>`. F11: `BORACLE2=<scratch>/boracle2 python3 -I -B model/docs/design/graph_form_model/seeds.py
  barbaz.txt site=search gen=exh maxlen=6 cover=plant|fix`.

## End

CRITIC COMPLETE
