# COMMON brief — critic round r126 "graphform" (DESIGN mode)

You are one READ-ONLY critic in an adversarial design review. Read this whole file first, then your one question in your own prompt. Round dir: `RD=/var/tmp/pcrec-pcrec/scratch/crit-graphform`.

## Scope mandate (binding)
- Touch ONLY the pcrec repo (/home/pcrec/projects/pcrec) and pcrec-bench (/home/pcrec/projects/pcrec-bench), and only to READ. Write ONLY under your own lens dir `$RD/<lens>/` (scratch, scripts, outputs). Nothing anywhere else on the machine; /tmp is not used.
- Never edit, commit, stage or check out anything in either repo. Never run `make`, `scripts/boxlock`, `scripts/boxqueue`, any test suite or battery. Single `build/pcrec` compiles and single `gcc` compiles of emitted C are fine (budget below).
- Never `cd` into worktrees/ in a compound command; use absolute paths. Never `rm` over a glob. Never kill processes you did not start.
- Python: run scripts with `python3 -I`.

## The subject
- SUBJECT: `$RD/R/subject/graph_form.md` (read-only copy of `docs/design/graph_form.md` at commit 398cdf8c0, "PROPOSED rev 0"; byte-identical on main HEAD d56d3b9aa). Cite it as `graph_form.md §Part.n` / table names; never by line number in your findings' final text (line numbers OK in working notes).
- It must stay inside the ACCEPTED architecture note `$RD/R/subject/docs_design_graph_form_arch.md` (rev 2, "ARCH"; site rows S1..S36, proposed register rows PR-1..PR-4, section "Dependencies, not an order", "What the design step must decide"). ARCH's reviews r120-r123 are in `$RD/R/reviews/` and you MAY read them (they rule the note, not this design).
- Other inputs the design cites, frozen copies in `$RD/R/subject/` (file name = path with `/` -> `_`): GFF `docs_dev_pred_graph_form_findings.md`, BB `docs_dev_pred_building_blocks.md`, `docs_design_dfa_captures_research.md`, `docs_dev_eng_look_census.md`, `docs_design_lookaround_design.md`, `docs_design_stream_arev.md`, `docs_design_endmark.md`, `docs_design_plan_row_bodies_COND-FAMILY.md`, `docs_dev_decisions.md`, `docs_dev_plan.md`, the guide `docs_dev_guide_{architecture,coding,critics,style}.md`. Plan rows [GRAPH-FORM] and [ENG-LOOK]: `$RD/R/rulings/plan_*.txt`.
- Read ruling files ONLY from those frozen copies (or `git -C /home/pcrec/projects/pcrec show d56d3b9aa:PATH`), never the live tree.
- The subject's header says "the critic round reads the lane report's READINGS TO TEST": that lane report is DENIED to you. Test the subject's own sentences marked READING instead.

## The build tree (code to read and run)
- `T=/home/pcrec/projects/pcrec/worktrees/crit-graphform` = main HEAD d56d3b9aa, detached, BUILT: `$T/build/pcrec`. Read code there (`grep -rn ... $T/src`), or `git -C /home/pcrec/projects/pcrec grep d56d3b9aa ...` with the excludes below.
- The design's own base B = 2930c53ba. The coordinator checked: `git diff --stat 2930c53ba d56d3b9aa -- src cli lib memfn/src tests` is EMPTY, so every code cite in the subject should hold at T. A cite that does not hold is a finding.
- `--emit-facts` prints to stdout and takes no `-o`. Engine stamp: `grep -E '^#define RX_ENGINE(_WHY)? ' X.c` on a `-p rx --features all -o X.c --pattern 'PAT'` compile.

## Run kit (`$RD/kit/`, read-only for you; copy if you need to modify)
- `tri.sh 'PATTERN' 'SUBJECT' [extra pcrec flags]` — three-way answer on T: pcrec default engine, pcrec `--engine=vm`, libpcre2 10.46 (start, end of the whole match). Prints `engine=... default=[...] vm=[...] pcre2=[...] AGREE|DIFF`. Set `TRI_DIR=$RD/<lens>` so its temp dirs land in your dir. Each call = 2 compiles.
- `pcre2_oracle 'PATTERN' SUBJECTFILE [startpos]` — libpcre2 alone (options 0, 8-bit), prints `match s e [groups]` or `nomatch`. No compile cost.
- `anchor_map.tsv` (+ `anchor_map.py TREE FILE...`) — every tests/mech sabotage row anchored in the touched files (ctxnode.c, mod_lookaround.c, nfa.c, select_engine.c, dfa.c, dfamemo.c, minimize.c, internal.h, kindrow.def, kset.c, emit_dfa.c), with anchor count, line and ENCLOSING FUNCTION at T. `python3 -I $T/scripts/m6read_check_sab_anchors.py` is the tree's own anchor checker.
- python3 `re` is available as a secondary oracle (note its divergences: docs/testing.md "Oracle exclusions").
- Pass patterns in SINGLE QUOTES or via a file; before citing an emitted file, check its `Pattern:` header (shell quoting has eaten `\b` before).

## Evidence re-run (coordinator, before briefing)
The subject ships no evidence script; its runs R-1..R-3 are inline. The coordinator re-ran R-1 on T (all 10 engine/why stamps and the `--engine=dfa` refusal: as stated) and three R-2 answers via tri.sh (as stated). An exit code is not evidence; the printed answer is.

## Rulings in force (records at the freeze, d56d3b9aa)
- graph-design-go "go" and the accepted note: `$RD/R/rulings/plan_GRAPH-FORM.txt` (status line).
- lookaround-pause-lift "confirm": record = plan.md [STREAM] row, its `waits:` line: `waits: A-REV S3 only (the VM-hosted reverse DFA), on [GRAPH-FORM]'s design (owner 2026-12-01, lookaround-pause-lift: "confirm"; S1-S2 lifted)`; and ARCH's owner-questions item 1. (No decisions.md entry.)
- COND-FAMILY.md entries of 2026-12-01 (`grep -n '2026-12-01 OWNER' $RD/R/subject/docs_design_plan_row_bodies_COND-FAMILY.md`): **vm-scope RULED wide** (inside a predicate program, compiling into the VM is a choice the program specifies; plain regex unchanged) and **size-policy** (the restriction mechanism is set 1; restriction specified by TARGET is a PROPOSAL). NOTE: both entries landed on main AFTER the subject's commit (the subject could not have read them).
- Open owner questions (the design may mark sites REQ-OPEN): e2-placement, compare-means, vm-fallback-regex-text.
- Everything else: decisions.md D-rows the subject cites (D62, D67, D70, D77, D153, D164 add. 1-5, D193 add. 6, D194, D195, D196 add. 2, ...). A finding against a ruled D-row cites it and argues, or drops.
- Owner quotes: ONLY the CONFORM lens verifies the subject's quotes of the owner and of rulings word for word; the other lenses cite them without re-checking.

## Denylist (never open, never grep into, exclude from every grep/diff)
- `docs/dev/lanes/graphdesign_*` (the author's report and lane files; still present in the MAIN tree), `docs/dev/reviews/*r125*`, `docs/dev/reviews/*r126*`, git log BODIES beyond subject lines, job logs, the box queue (`worktrees/.mgr/`, queue files), every other worktree under worktrees/ except `crit-graphform`, `$RD/.coord/`, and the other lenses' dirs under `$RD`.
- git pathspec excludes: `':!docs/dev/lanes/graphdesign_*' ':!docs/dev/reviews/*r125*' ':!docs/dev/reviews/*r126*'`. Plain grep: `--exclude='graphdesign_*' --exclude='*r125*' --exclude='*r126*'`. Safest: grep `$T` (the denied lane report was deleted there).

## Budget
TOTAL compile cap for the round 1,500 `build/pcrec` compiles; per lens: SIMULATE 500, COMPLEXITY 350, READINESS 300, PREMISE 250, CONFORM 100 (a tri.sh call = 2). State each probe matrix's PRODUCT against your cap before running it. Single `gcc` compiles of emitted C: unbounded but reasonable. No timing runs (no perf windows are cleared); instruction counts or state counts only.

## Drill topics are assigned to ONE lens each (do not do another lens's drill)
- Answers of Part 3.4's closure/step/accept/canonicalization tables, tentative accept and shadow, priority/last-accept, END view, priming correctness, 6.1's shape table and R-2's worked answers, hand-executing the pseudo-rules with every kept guard: SIMULATE.
- Every "today the tree does X" sentence, every READING, every count and file:line cite, "the existing X already does Y", existing limits on the new objects: PREMISE.
- Size/time bounds of the new construction and runtime (state count of the product, payload table, closure dedup, priming per search): COMPLEXITY.
- Per-unit gates, binding checks, sabotage plants and their witnesses, abi/spec events, the goals' measures (G1-G4) as checks: READINESS. (The round's PLANTS are READINESS's only.)
- Conformance to ARCH (site map, dependencies, register rows), one table per slot, rulings (incl. hand mapping of the two post-subject entries), owner quotes, the two standing questions: CONFORM.

## Output format
- Your findings file `$RD/<lens>/findings.md` ALREADY EXISTS (pre-created by the coordinator, headings in place). It is YOUR OUTPUT, not an input. APPEND to it (Edit tool, or a shell `cat >> ... <<'EOF'`); NEVER overwrite it with the Write tool (the harness refuses a subagent's whole-file Write and the file stays empty).
- Append each finding the moment you have it, one append per finding, under `## Findings` (ABOVE `## PROBED-AND-HELD`; never under the held heading). Format:
  `### <LENS>-n: <title>` then lines: `status: CONFIRMED | SUSPECTED`; `severity: answer | speed | size | maintenance | doc | design`; `effort:`; `blast radius:`; `where:` (subject § / ARCH row / file:line at T); `repro:` (input, command, observed vs expected; for SUSPECTED: what would confirm it); `argument:` (short).
- `## PROBED-AND-HELD`: what you tested that held, with case counts, and the MINIMUM WITNESS LENGTH your pool reached (a 0/0/0 below a witness's length is not evidence).
- Last line of the file: `CRITIC COMPLETE <lens> <n findings>`.
- Your `$RD/<lens>/deliver.txt` is an INPUT; never write it. When done run, from /home/pcrec/projects/pcrec: `scripts/lanecheck --dir $RD --deliver $RD/<lens>/deliver.txt <lens>` and end only on `lanecheck: DONE rc=0` (it prints `DONE rc=1` on a failure; fix and re-run).
- If a harness rule REFUSES your findings-file write: SendMessage your findings to the coordinator `crit-graphform` at once, marked relayed; do not route around the refusal otherwise.
- Final reply at most 150 words. A nested agent's final reply often fails to deliver: that is EXPECTED and needs no escalation to the manager; your findings file's CRITIC COMPLETE line is the delivery.
- Work incrementally; a critic with nothing in its file after ~25 minutes is presumed stuck.
