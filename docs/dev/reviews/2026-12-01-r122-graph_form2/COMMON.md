# COMMON brief: critic round graph_form2 (r122, 2026-12-01), ARCHITECTURE mode, a LIGHT RE-CHECK

Read this whole file first, then your own one-question prompt. R0 = /var/tmp/pcrec-pcrec/scratch/crit-graph_form2.

## Scope mandate (binding)

- Touch ONLY the pcrec repository (/home/pcrec/projects/pcrec) and, if ever needed, its sibling pcrec-bench, both
  READ-ONLY. You edit NOTHING in either repo: no commits, no worktrees, no checkouts, no files written there.
- Scratch ONLY under your own lens directory `R0/<lens>/` (already created; lower-case lens name). Never /tmp, never
  $HOME. Write every compile output (`-o X.c`) there.
- Never run `make`, a suite, the box queue, `scripts/boxlock`, or anything heavy. Allowed: plain `grep`/`sed`/`awk`
  over `R0/tree/` and `R0/R/`; `git -C /home/pcrec/projects/pcrec grep/show/diff` with an explicit path list; single
  light compiles with the existing binary (below), at most 40 per critic, each under `timeout 30`.
- Never `cd X && cmd` (a hook blocks it): use absolute paths, `git -C`, or a subshell `(cd X && cmd)`.
- A PCRE2 fact is never read from a PCRE2 source copy (D181). Say "needs a pcre2-reader" instead.
- Aim for 15-30 minutes. This is a LIGHT re-check: one question per lens.

## The subject (frozen)

- SUBJECT: the ARCHITECTURE NOTE `docs/design/graph_form_arch.md` REVISION 1, commit 73b5ac48f on branch
  lane/graphform-arch2 (STATUS: DRAFT rev 1), written by a FRESH architect (`pcrec-architect` skill) from two reviews:
  r120 (main's arch round on rev 0) and r121 (the predicate manager's predicate-needs round on rev 0).
  READ-ONLY COPY: `R0/R/subject/graph_form_arch.md` (411 lines, long lines). Cite it as `note:NN` or by section /
  site id (S1..S35, C-n, PR-1..PR-4, R1..R8, owner question slugs).
- PREVIOUS REVISION (rev 0, commit 8cfab27f5, the one r120/r121 reviewed): `R0/R/subject/graph_form_arch_rev0.md`.
  THE DIFF rev 0 -> rev 1: `R0/R/subject/rev0_to_rev1.diff` (638 lines). Scope your reading from the diff; read
  the whole note only where a question needs it.
- TREE: the note's header names `T = f90cb23b7ea9ee13412de8e55e6f24fe18de9b40`. ALL code is read at T. The
  coordinator exported T with `git archive` to `R0/tree/` (denied files removed): grep there (`grep -n PAT
  R0/tree/src/...`), or `git -C /home/pcrec/projects/pcrec grep -n PAT f90cb23b7 -- src cli lib tests docs` (always a
  path list). Re-run the note's C-n commands yourself where your question needs them. Never read code from the live
  working tree. Rev 0's T was 4af8b6a77; `git diff --stat 4af8b6a77 f90cb23b7 -- src cli lib memfn/src` is EMPTY
  (coordinator-checked), so r120/r121's code line cites hold at this T.
- FREEZE: main HEAD at the freeze is 8a0e410fc. Between T and main HEAD: NO code, spec, guide or decisions.md change;
  plan.md moved ONE line (the [GRAPH-FORM] row's `status:`, diff at `R0/R/subject/freeze/plan_T_to_main.diff`).
  T is also the tree a design would start from.
- RULINGS AT THE FREEZE: read-only copies `R0/R/subject/freeze/decisions.md`, `.../freeze/plan.md`,
  `.../freeze/from_main.md` (main HEAD). Read a plan row with `grep -n '^- \[TAG\]' R0/R/subject/freeze/plan.md` and
  read ONLY that row's lines. D-rows in the freeze decisions.md: D23 :1091, D62 :4985, D64 :5078, D67 :5197, D70
  :5328, D77 :5675, D153 :9270, D164 :9668 (addenda :9677-:9699), D168 :9843 (addenda :9851-:9864), D185 :10071,
  D189 :10137, D193 :10196, D194 :10225, D195 :10236, D196 :10244.
- What an architecture note is, its sections and site classes (AS-IS, ROW, WIDEN, SHARED, NEW-SEAM, CHAIN->TABLE,
  ACCESSOR, ...): `R0/tree/.claude/skills/pcrec-architect/SKILL.md`. ARCHITECTURE mode reviews WHERE the feature
  lives in today's tree and what must change shape first; NOT the algorithm, the code, measurements or build cost.
- The guide: `R0/tree/docs/dev/guide/architecture.md` (tiers; tier-1 goals with CHECK lines; the RIDE-ALONG REGISTER
  table, rows 1-51, near the end; its KINDS OF ROW line), plus `R0/tree/docs/dev/guide/critics.md`.

## The two reviews this revision answers (INPUTS, in R0/tree at T)

- r120: `R0/tree/docs/dev/reviews/2026-11-30-r120-graph_form.md`, findings F1-F18 (from line 62), and its
  `## Manager rulings (2026-12-01)` section at the END (line 310). THE MANAGER RULINGS OVERRIDE the draft's PROPOSED
  dispositions wherever they differ. Its critic files: `R0/tree/docs/dev/reviews/2026-11-30-r120-graph_form/`.
- r121: `R0/tree/docs/dev/reviews/2026-11-30-r121-gfarch-pred.md` (line 1: ruled 2026-12-01, every proposed
  disposition ACCEPTED: FIX-NOW F1-F12, DOC F13-F15, NOTED F16), and its dir `.../2026-11-30-r121-gfarch-pred/`.
- The architect lane's rulings file: rev 0's held ONE entry, R-1, which r120's manager rulings and the note quote;
  rev 1's rulings file is EMPTY. Nothing needed is denied.

## Requirements and record (all in R0/tree, at T)

- `docs/dev/pred/graph_form_findings.md` (GFF), `docs/dev/pred/building_blocks.md` (BB).
- The owner's record `docs/design/plan_row_bodies/COND-FAMILY.md`: 2026-11-30 entries: one-scope-rule RULING :13675,
  graph-form PROPOSAL :13698, case-flag-by-spelling RULING :13713, proposal-to-proceed :13786, first-build-engine
  RULING :13814, explicit-case-category QUESTION :13841 and RULING :13872, zero-in-set-one RULING :13886,
  who-orders-shared RULING :13895, effects-capture-category :13903 / RULING :13916.
- `docs/design/stream/manifesto.md`, `roadmap.md`, `arev.md`, `docs/design/dfa_captures_research.md`,
  `docs/design/cond_family.md`, `docs/design/vlookbehind.md`, `docs/design/endmark.md`; plan rows [GRAPH-FORM],
  [DFA-MIN-FAST], [ENG-LOOK], [AUTOMATON-KIT] and the others the note's REQUIREMENTS line names (freeze plan.md).
- `docs/dev/pred/from_main.md` M-4 (the owner's framing request).

## The probe (optional, light)

`timeout 30 R0/tree/build/pcrec -p rx --features all -o R0/<lens>/X.c --pattern 'P'` (built at T by the
coordinator in the export, rc 0; WITHOUT `--features all` lookarounds and atomic groups are refused as "requires
module"); then `grep -E '^#define RX_ENGINE(_WHY)? ' R0/<lens>/X.c`. `--emit-facts` prints to STDOUT and takes no
`-o` (e.g. `R0/tree/build/pcrec --features all --emit-facts --pattern 'ab(?<=cb)' | grep never`); compile separately
for RX_ENGINE. `--engine=dfa|vm|auto`, `--list-axes`, `-fno-<axis>` exist. Pass patterns in single quotes; check the
`Pattern:` header of every emitted file you cite. At most 40 compiles per critic.

## Kit (coordinator-built, read-only to you)

- `R0/kit/anchor_map.tsv` (r120's, still valid: src unchanged) and `R0/kit/anchor_map_pr.tsv` (this round's run over
  minimize.c, compile.c, mod_lookaround.c, kset.c, dfa.c, dfamemo.c, emit_dfa.c): every sabotage row of
  tests/mech/sabotages at T anchoring in those files: row, file, line, enclosing definition (heuristic). Script:
  `python3 -I R0/kit/anchor_map.py R0/tree FILE...` (output into your lens dir if you re-run it).

## Denylist (never open, grep or diff these; exclude them from every grep)

- `docs/dev/lanes/graphform-arch*` and `docs/dev/lanes/graphform-arch2*` (the architects' reports, deliver and rulings
  files) wherever they exist: the main tree, branches lane/graphform-arch and lane/graphform-arch2, and worktrees.
  With git: add `':!docs/dev/lanes/graphform-arch*'` to every pathspec that could reach them. NOTE: the note says
  its line-by-line dispositions are in "the lane report, FINDINGS APPLIED": that report is DENIED; judge the note
  against r120/r121 yourself.
- Every directory under `/home/pcrec/projects/pcrec/worktrees/`; every scratch dir under `/var/tmp/pcrec-pcrec/scratch/`
  other than R0 (r120's round dir included: its critic texts are in the review dir above, use those; a parallel
  review of this revision by the predicate manager may exist and is NOT an input).
- `docs/dev/dev_journal.md`, `docs/dev/wake.md`, `docs/dev/owner.md`, git log BODIES (subject lines only), job logs,
  the box queue, `R0/.coord/` (the coordinator's notes), and other critics' files and lens dirs in R0.
- A PLAIN `grep -r` over /home/pcrec/projects/pcrec is FORBIDDEN (it walks worktrees/): plain grep only over `R0/`.

## Rules for citing

- When you state a rule of the guide, a requirement, a ruling or the note, QUOTE its sentence with file:line; never
  restate this brief's paraphrase.
- OWNER QUOTES: ONLY the RULING lens verifies the note's quotations of the owner and of rulings word for word against
  the record; other lenses cite them without re-checking.
- Each check topic belongs to ONE lens (your prompt names yours). If you stumble on something in another lens's topic,
  record it in one line under `## Out of my lens` at the end of your file; do not chase it.
- State the POPULATION each claim covers (hits a grep printed, sites read). A count from a name grep is a floor.
- A finding that only repeats an r120/r121 finding the revision FIXED is not a finding; one the revision did NOT fix,
  or fixed wrongly, or whose fix made a new problem, is (cite the r120/r121 id).

## Output format

- Your findings file ALREADY EXISTS (the coordinator created it with its headings): `R0/<LENS>.md`. It is your
  OUTPUT, not an input. APPEND to it (Edit, or `cat >> FILE <<'EOF'`), never overwrite it with Write (the harness
  refuses a subagent's whole-file Write and the file stays empty). ONE APPEND PER FINDING, the moment you have it.
- Each finding under `## Findings`: id `<LENS>-n`; CONFIRMED (with a repro: the command or grep, observed vs what the
  note says) or SUSPECTED (what would confirm it); severity (design / doc / maintenance; `answer` only if building as
  the note says would move an answer); effort (S/M/L); blast radius; note line(s) or site id. A finding against a
  RULED D-row, owner ruling or manager ruling cites it and argues, or is dropped. A deviation the guide allows with a
  register NOTED-DEVIATION row and judged small is reported as NOTED. Give each finding a one-line FIX.
- Then `## PROBED-AND-HELD` (what you checked that held, with counts; below Findings, never holding a finding), then
  optional `## Out of my lens`, then a last line exactly `CRITIC COMPLETE`.
- Then run `(cd /home/pcrec/projects/pcrec && scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-graph_form2
  --deliver /var/tmp/pcrec-pcrec/scratch/crit-graph_form2/<LENS>_deliver.txt <lens>)` and end only when it prints
  `lanecheck: DONE rc=0` (`DONE rc=1` is a FAILURE: fix the file and re-run). The `_deliver.txt` file is an INPUT;
  never edit it.
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs NO escalation: the
  CRITIC COMPLETE line in your file is the delivery. If an append to your file is REFUSED, return your findings as
  your final text at once, marked relayed; never route around a refusal.
