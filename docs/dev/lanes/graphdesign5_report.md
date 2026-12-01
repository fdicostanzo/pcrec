# graphdesign5 report: `docs/design/graph_form.md` rev 4 ([GRAPH-FORM], design only)

Lane graphdesign5 (opus), 2026-12-01, branch `lane/graphdesign5` cut from main d9208e332. Inputs: r135
(`docs/dev/reviews/2026-12-01-r135-graphform4.md`, "Manager rulings") and r136
(`docs/dev/reviews/2026-12-01-r136-gfdesign-pred4.md`, "Dispositions RULED"), with their directories. No edit under
`src/`, `cli/`, `lib/`, `memfn/src/` or `tests/`.

## STATE AT HANDOFF

- STATE: done. Rev 4 committed (a79439c4a, on WIP f7f5186c3); this report is committed after it.
- Rulings file `docs/dev/lanes/graphdesign5_rulings.md`: empty at every read (before each commit and before this
  report). Last R-n applied: none.
- Owed runs: none. Every number below was run in this lane; commands are in rev 4's REVISION 4 block.

OWED: none
- STOP RULE: not triggered. K1's lifetime rule reaches 0 wrong on the model.

## FINDINGS APPLIED

One line per finding id. Each change is marked inline `[r135 <ID>]` / `[r136 <ID>]`.

- **r136 K1** (answer level), APPLIED in 3.4 (a new lifetime paragraph after the dead-row paragraph), 1.3 (the host
  `^`/`\A` member), 7.5 (`verdict`, `0`, and the corrected finiteness claim) and the U7 row (D27 cells, a state-count
  pin, the drop as a binding check). The rule: a PEEK-read member lives to the end of its scope and is then dropped. It
  never counts toward "`obl` empty". Re-entering a span starts a fresh member.
  - Model fix: r136's `design_rev3.py` was adopted as `graph_form_model/predmodel.py` with one added arm,
    `PEEK_LIFE=scope`. Its drivers came along as `pred_hostcaret.py`, `pred_peeklife.py` and `pred_witnesses.py`.
  - PREMISE (rev 3, `member`/`keep`/`all`): 603 of 2,790 wrong, witness `/(?:${/^a/ & /./})+/` on `aa`: model WHOLE F
    and SEARCHED (0, 1), pgraph WHOLE H and (0, 2).
  - Rev 4 (`scope`): 0 of 2,790 with both reads. 56 witness lines, 0 DIFF (identical to r136's `exempt` lines). All five
    lifetime programs close at 2-4 states.
  - Plant (`keep` + `all`): 603 wrong and 10 DIFF. `keep` + `any` exceeds the 5,000-state cap on all five programs.
  - Every other committed pool: 3,994,499 cases, 0 wrong, 39 outputs byte-identical to `out/rev3/`.
- **r135 FIXCHECK-1** (FIX-NOW, text), APPLIED in 3.10, 6.1 ("another VM cause" row) and 6.3. The `attempt-look` WHY
  now names the EARLIEST node: one WHY walk runs after every row has ANDed and counts a `product`-row lookaround as
  excluding in a VM-bound artifact. Named non-movers: `^(?=ab)a(?<=ab)`, `^(?<=ab)c(?<=bc)`, `(?<=ab)c\K` and
  `(?<=ab)c(?=d+)`. Today's binary gives offsets 1, 1, 0 and 0.
- **r135 FIXCHECK-3** (FIX-NOW, text), APPLIED in 3.10, 6.1 and 6.3. The row is
  `{ "attempt-look", forces_attempt_look, node_derived = true }`, placed after `captures`. For `^(a)(?<=ab)c`, today's
  auto WHY is "capture group at pattern offset 1" and today's dfa message is "(?<=...) requires the VM engine ...
  (pattern offset 4)". Under rev 4 both stay unchanged.
- **r135 FIXCHECK-2** (DOC), APPLIED in 3.10 and 6.1:
  - `(?m)^` joins condition (a)'s class. Today `(?m)^(?<=a\n)b` is VM, WHY offset 5.
  - Condition (a) is a body-skipping walk that shares the per-node test with `pcrec_start_anchor_of`.
  - `pcrec_start_anchor_of` (nfa.c:1258-1264) is named. It is not reused as is, because it descends into lookaround
    bodies and would over-decline.
- **r135 FIXCHECK-4** (DOC), APPLIED in 3.10's dead-start row and 6.3's dead-start plant row. U2 gets the nedfa witness
  a caller's find-all reaches: `(?<=b)|(?<!b)a` on `ba`, libpcre2 `1 1` only, REACH = the iterator's retry. Its model
  numbers (5,818 of 7,100 wrong under `deadgate=s0`) are cited from r135's uncommitted `findall.py`, not re-run here.
- **r135 FIXCHECK-5** (DOC), APPLIED in 3.10's reader row and the machine-fact record paragraph. `cover` walks
  `Job.adfa` (known.c:262-263), so its facts come from adfa's record. U2's check reads `dist_accepts(&job->adfa)`. When
  the optional adfa declines on its cap, C4 already declines cover.
- **r136 K2** (DOC), APPLIED in 3.10 and 6.1. Condition (a) excludes every `A_BOOL`, because span-relative anchors are
  not BOT nodes. The helper's `A_BOOL` arm is now a U7 binding check, witness `/(?<=ab)c${/^x/ & /x/}/` SEARCHED
  `abcx` (2, 4) (r136's `ref_k2.out`).
- **r136 K3** (DOC), APPLIED in 3.7: "are, by the MANAGER'S READING (7.6), roles of this kind".
- **r136 K4** (NOTED; fixed because the sentence was wrong), APPLIED in the REVISION 3 block. The 543 come from
  `a(?=bc)b?` (135) and `a+?(?=a?b)` (408). `bar(?=baz)` is 0 there and goes red only on `barbaz` (r136's run). This
  was checked by reading `out/rev3/plant_cover_plant_barbaz.out`.
- **r135 "Manager rulings" (FREEZE NOTE answered)**, both recorded where the text relies on them:
  - ruling (1), the `attempt-look` helper: in 3.10's "Where the fact is read", and open question 8 is marked RULED;
  - ruling (2), `PCREC_DFA_BUILD_TRACE`: in 3.11's count instrument, marked RULED as a test-only lever.

## OPEN QUESTIONS

Further findings. None of them is applied to the text.

1. **The `--engine=dfa` message of a capture-only VM artifact with a `product` lookbehind** (`(a)(?<=ab)c`). Today:
   "(?<=...) requires the VM engine, which --engine=dfa excludes (pattern offset 3)". Under U3 (rev 3 and rev 4 alike)
   no node-derived row fires for it, so the message becomes the `--no-captures` advice. That advice is then TRUE: with
   `--no-captures` the pattern moves to the DFA. So this is a caller-observable message change in a mover class, and
   neither 6.3's mover list nor a D80 hunk names it.
   - My leaning: list it as a declared `--engine=dfa` message mover in U3's spec hunk. The one WHY walk must NOT force
     the node branch here.
   - Main's call.
2. **r135's nits, not applied** (outside the ruled list):
   - M5's "EVERY role ... exactly" vs "ANY exact role" spelling;
   - the `plant_cover_plant_barbaz.out` generator arguments missing from the REVISION 3 block (`w_sites.txt`, random
     length <= 10, other arguments not recorded);
   - `dfa_interior_dead` (emit_dfa.c:4449) as a fifth dead-start reader, "not reached".
3. **Offset arithmetic in r135.** r135 says the lookbehind in `^(?=ab)a(?<=ab)` is at offset 9. Counting by hand gives
   8. Rev 4 says 8, marked hand-counted. U3's gate pins today's bytes and does not depend on it.
4. **The find-all loop driver.** r135's PLAN item (adopt `findall.py` into the model) was not done: it is not in the
   brief's list. FIXCHECK-4's numbers stay cited from r135.

## SELF-CHECK

- **Scope.** Writes went only to the worktree (`docs/design/graph_form.md`, `docs/design/graph_form_model/`, this
  report, and the history index line) and to scratch (`$PCREC_TMPDIR/scratch/graphdesign5/`: oracles, re-run outputs,
  edit scripts). Nothing under `src/`, `cli/`, `lib/`, `memfn/src/` or `tests/`.
- **Premise test.** Reproduced before the fix: 603 (`out/rev4/premise_k1_hostcaret_keep_all.out`, run on the copied
  model before the `scope` arm existed, and again after).
- **Today numbers.** Every number has its command.
  - Stamps: main's `build/pcrec` (2026-11-24), `-p rx --features lookaround,assertions[,match-start-reset,modifiers]`,
    auto and `--engine=dfa`.
  - Model: commands in the REVISION 4 block.
  - Hand-worked, and marked so in the text: the offsets 8, the nedfa retry mechanism, and `verdict`/`0` (not modelled).
- **Model rules.** `predmodel.py` keeps r136's defaults (`PEEK_MODE=exempt`, `PEEK_LIFE=drop`). The new reading is an
  added arm, so no default changed (the model directory's CLAUDE.md rule). `gfmodel.py`, `gfmin.py`, `seeds.py` and
  `proj.py` are untouched.
- **Deliver file.** Read, not edited. Its `files: docs/design/graph_form.md` is present in the branch diff.
- **No spec or plan line cites** in the new text: spec files are cited by name only, plan rows by tag.
