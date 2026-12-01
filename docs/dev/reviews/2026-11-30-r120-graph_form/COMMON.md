# COMMON brief: critic round graph_form (r120, 2026-11-30), ARCHITECTURE mode

Read this whole file first, then your own one-question prompt. R0 = /var/tmp/pcrec-pcrec/scratch/crit-graph_form.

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
- Aim for 20-40 minutes.

## The subject (frozen)

- SUBJECT: the ARCHITECTURE NOTE `docs/design/graph_form_arch.md` at commit 8cfab27f5 on branch lane/graphform-arch
  (STATUS: DRAFT), written by the `pcrec-architect` skill for the plan row [GRAPH-FORM] (the graph form shared by
  pcrec and the predicate language). READ-ONLY COPY: `R0/R/subject/graph_form_arch.md` (322 lines, long lines).
  Cite it as `note:NN` (line of that copy) or by section / site id (S1..S26, C-1..C-31, RM-1, RM-2, P1..P3, R1..R8).
- TREE: the note's header names `T = 4af8b6a7792acec4f93a3ed3c166b4a3dc3e8c6d` (main, 2026-11-30). ALL code is read
  at T. The coordinator exported T with `git archive` to `R0/tree/` (denied files removed): use plain grep there
  (`grep -n PAT R0/tree/src/...`) or `git -C /home/pcrec/projects/pcrec grep -n PAT $T -- src cli lib tests docs`
  (always with a path list). The note's commands C-1..C-31 are written as `git grep ... $T`; re-run them yourself.
  Never read code from the live working tree.
- FREEZE: main HEAD at the freeze is b298d71c4. The coordinator checked: between T and main HEAD only three files
  changed, docs/dev/plan.md (one line: the [GRAPH-FORM] row's `next:`), docs/dev/pred/from_main.md (entry M-4 added)
  and the journal (denied). No code, spec, guide, decisions.md or test file moved, so T is also the tree a design
  and build would start from; no moved-site check is needed for code.
- RULINGS AT THE FREEZE: read-only copies `R0/R/subject/freeze/decisions.md`, `.../freeze/plan.md`,
  `.../freeze/from_main.md` (and `from_main_M4.diff`, the M-4 entry: the owner's request that framed this step,
  VERBATIM, and his two answers "graph-arch-start: yes. lookaround-pause: yes"). Read a plan row with
  `grep -n '^- \[TAG\]' R0/R/subject/freeze/plan.md` and read ONLY that row's lines.
- What an architecture note is, its section template and its site classes (AS-IS, ROW, WIDEN, SHARED, NEW-SEAM,
  CHAIN->TABLE, ACCESSOR, ...): the architect skill, `R0/tree/.claude/skills/pcrec-architect/SKILL.md`. ARCHITECTURE
  mode reviews WHERE the feature lives in today's tree and what must change shape first; it does NOT review the
  algorithm, the code, the measurements or the build cost (those belong to the later design and code rounds).
- The guide the note is reviewed against: `R0/tree/docs/dev/guide/architecture.md` (its tiers; tier-1 high-level
  rules (goals) carry CHECK lines; the RIDE-ALONG REGISTER table starts near line 609, rows 1-51), plus
  `R0/tree/docs/dev/guide/critics.md`.

## Requirements and record (all in R0/tree, at T; none denied)

- `docs/dev/pred/graph_form_findings.md` (the note calls it GFF), `docs/dev/pred/building_blocks.md` with
  `docs/dev/lanes/predblocks1_evidence/`, review `docs/dev/reviews/2026-11-30-r119-predblocks1.md`.
- The owner's record `docs/design/plan_row_bodies/COND-FAMILY.md`: its 2026-11-30 entries are at lines 13600-13860
  (graph-form PROPOSAL :13698, case-flag-by-spelling RULING :13713, shared-with-main PROPOSAL :13741, graph-form-order
  :13755, proposal-to-proceed :13786, first-set-test :13801, first-build-engine :13814, one-scope-rule :13675, the
  "what level" QUESTION :13600).
- decisions.md (freeze copy): D196 at line 10242, its addendum 2 at 10264; also D23, D62, D67, D70, D77, D153, D164,
  D185, D189, D193, D194, D195 as the note cites them.
- `docs/design/stream/manifesto.md`, `roadmap.md`, `arev.md`; `docs/design/dfa_captures_research.md`;
  `docs/design/cond_family.md`; `docs/design/vlookbehind.md`; the plan rows the note lists (freeze plan.md).
- R-1 (the predicate manager's reading, which the note tests at note:212): its ONLY record is the architect lane's
  rulings file, which is DENIED to everyone in this round, the coordinator included. Test the note's RESTATEMENT of
  R-1 (note:212) on its own terms; do not look for the file.

## The probe (optional, light)

`timeout 30 R0/tree/build/pcrec -p rx --features all -o R0/<lens>/X.c --pattern 'P'` (built at T by the coordinator
in the export, rc 0); then e.g. `grep -E '^#define RX_ENGINE(_WHY)? ' R0/<lens>/X.c`. `--emit-facts`, `--emit-main`,
`--engine=dfa|vm|auto`, `--list-axes` exist. Pass patterns in single quotes or via a file; check the `Pattern:`
header of every emitted file you cite. At most 40 compiles per critic.

## Kit (coordinator-built, read-only to you)

- `R0/kit/anchor_map.tsv`: every sabotage row (tests/mech/sabotages at T) whose SAB_FILE/SAB_BEFORE (and numbered
  pairs) anchors in minimize.c, dfa.c, dfamemo.c, ctxnode.c, mod_lookaround.c, postresolve.c, nfa.c, kindrow.def,
  axes.def, axes_dump.c or compile.c: row, file, line, enclosing definition (heuristic). Script:
  `R0/kit/anchor_map.py TREE FILE...` (run with `python3 -I`, output into your lens dir if you re-run it).

## Denylist (never open, grep or diff these; exclude them from every grep)

- `docs/dev/lanes/graphform-arch*` (the architect lane's report, deliver and rulings files) wherever they exist:
  the main tree, `lane/graphform-arch`, and `worktrees/graphform-arch/`. With git: add
  `':!docs/dev/lanes/graphform-arch*'` to every pathspec that could reach them; `git grep $T` cannot reach them.
- Every directory under `/home/pcrec/projects/pcrec/worktrees/`; every scratch dir under `/var/tmp/pcrec-pcrec/scratch/`
  other than R0 (a parallel review of the same note by the predicate manager exists; it is NOT an input).
- `docs/dev/dev_journal.md`, `docs/dev/wake.md`, `docs/dev/owner.md`, git log BODIES (subject lines only), job logs,
  the box queue, `R0/.coord/` (the coordinator's notes), and other critics' files and lens dirs in R0.
- A PLAIN `grep -r` over /home/pcrec/projects/pcrec is FORBIDDEN (it walks worktrees/): plain grep only over `R0/`.

## Rules for citing

- When you state a rule of the guide, a requirement or the note, QUOTE its sentence with file:line; never restate
  this brief's paraphrase.
- OWNER QUOTES: ONLY the RULING lens verifies the note's quotations of the owner and of rulings word for word against
  the record; other lenses cite them without re-checking.
- Each named check topic belongs to ONE lens (your prompt names yours). If you stumble on something in another lens's
  topic, record it in one line under `## Out of my lens` at the end of your file; do not chase it.
- State the POPULATION each claim covers (how many hits a grep printed, how many sites you read). A count from a name
  grep is a floor; say so.

## Output format

- Your findings file ALREADY EXISTS (the coordinator created it with its headings): `R0/<LENS>.md`. It is your
  OUTPUT, not an input. APPEND to it (Edit, or `cat >> FILE <<'EOF'`), never overwrite it with Write (the harness
  refuses a subagent's whole-file Write and the file stays empty). ONE APPEND PER FINDING, the moment you have it.
- Each finding under `## Findings`: id `<LENS>-n`; CONFIRMED (with a repro: the command or grep, observed vs what the
  note says) or SUSPECTED (what would confirm it); severity (design / doc / maintenance; `answer` only if building as
  the note says would move an answer); effort (S/M/L); blast radius; note line(s) or site id. A finding against a
  RULED D-row or owner ruling cites it and argues, or is dropped. A deviation the guide allows with a register
  NOTED-DEVIATION row and judged small is reported as NOTED, not as a finding. Give each finding a one-line FIX.
- Then `## PROBED-AND-HELD` (what you checked that held, with counts; it must be below Findings, never holding a
  finding), then optional `## Out of my lens`, then a last line exactly `CRITIC COMPLETE`.
- Then run `(cd /home/pcrec/projects/pcrec && scripts/lanecheck --dir R0 --deliver R0/<LENS>_deliver.txt <lens>)`
  (R0 spelled out in full) and end only when it prints `lanecheck: DONE rc=0` (`DONE rc=1` is a FAILURE: fix the file
  and re-run). The `_deliver.txt` file is an INPUT; never edit it.
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs NO escalation: the
  CRITIC COMPLETE line in your file is the delivery. If an append to your file is REFUSED, return your findings as your final
  text at once, marked relayed (the launcher relays them); never route around a refusal.
