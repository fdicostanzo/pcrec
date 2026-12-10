# COMMON brief, critic round r125 gfdesign-pred (design mode, a PREDICATE-NEEDS review)

Round dir: R=/var/tmp/pcrec-pcrec/scratch/crit-gfdesign-pred (call it $R below).

## Scope mandate (binding)
- Touch ONLY the pcrec and pcrec-bench repositories and the temp root. Write ONLY under your own `$R/<lens>/`
  subdirectory and to your own pre-created findings file `$R/<lens>.md`. No edits to either repo, no commits.
- You are READ-ONLY. Never run `make`. Never build. Run python as `timeout 600 python3 -I ...`.
- Kill processes only with `scripts/safekill PID` (repo root /home/pcrec/projects/pcrec); never pkill/pgrep -f.
- Never `cd` into a directory in a chained command; use absolute paths or a `(cd X && ...)` subshell.
- A PCRE2 SOURCE fact is out of reach (D181): use libpcre2 as an ORACLE only (through the evidence scripts or
  `studies/andspike/p2cb.py`), never read PCRE2 source.
- Set `PCREC_TMPDIR=$R/<lens>/tmp` for anything you run (evidence scripts write under it).

## The subject (frozen)
- SUBJECT: `docs/design/graph_form.md` rev 0 (PROPOSED), commit 398cdf8c01bbcc15f10a5c398832826ec3e81081.
  Read the frozen copy: `$R/R/subject/graph_form.md` (364 lines). Cite it as `graph_form.md:LINE` or by Part/§.
- BUILD tree (what a build would land on) = main HEAD at the freeze, ea003384b. `src/` did not move between the
  subject's base and the freeze for any purpose of this round; cite code with `git -C /home/pcrec/projects/pcrec
  show ea003384b:PATH` or `git grep ... ea003384b -- src` if you need it (you rarely should: this round is about
  PREDICATE NEEDS, not code).
- THE ROUND'S QUESTION: does this design satisfy the predicate language's needs (its rulings, its set-1 building
  blocks, its worked examples), and does it close off anything the predicate language needs later?
  A separate blind round (r126) covers GENERAL design quality: do NOT review general code/design quality, sabotage
  rows, abi ritual, timing gates etc. unless a predicate need turns on them.

## Requirements (the predicate side's), frozen copies, read-only
All in `$R/R/subject/` (copied from branch lane/pred-rev28 at 5f7219f97 and main ea003384b):
- `COND-FAMILY.md` — THE RECORD of the owner's words, the ONLY source of rulings. Relevant entries: from
  "### 2026-11-30 OWNER RULING — first-set-test" (line 13801) to the end (line 13999), plus earlier entries they
  cite (hole-flags 2026-11-18, resolve-then-insert 2026-11-28, one-scope-rule 2026-11-30 at line 13675,
  case-flag-by-spelling at 13713). Grep it by title. A sentence classed LEAN / PROPOSAL / QUESTION / "the
  manager's reading" is NOT a ruling.
- `building_blocks.md` — set-1 (category 1) blocks, dependencies, builder column (§3.1, §4, §8, §10).
- `graph_form_findings.md` (GFF) — requirements verbatim (§2, §3), the form (§4), proved/not proved (§5), costs,
  k-fold & JSONL, lockstep (§6), open decisions (§8.1 OWNER, §8.2 MAIN, §8.3 family/unlocks).
- `core.md` — the language's definitions (3,462 lines; read by tag/heading with grep, never whole).
- `graph_form_arch.md` — the CLIENT/parent: main's ACCEPTED architecture note rev 2 (7a172e979), in force at the
  freeze. The design must keep every predicate obligation it carries.

IMPORTANT TIMING FACT: the two newest record entries (2026-12-01 "vm-scope: wide" at COND-FAMILY.md:13955 and "size-policy answered by its motivation" at :13975) and the
manager entry "'open' in case-flag-by-spelling covers `file`" (:13943) were committed to the predicate branch at the SAME
time as or AFTER the subject (subject 10:15:49; "size-policy answered" journal 10:15:49, merged to main
10:17:12). The subject was written WITHOUT them. Treat them as READINGS WRITTEN AFTER THE SUBJECT: hand-map each
onto the subject's sentences (what it settles, what it reopens) rather than faulting the writer for missing them;
a sentence of the subject they contradict is still a finding (disposition: the next revision folds it).

## Run kit (read-only runnable copy of the predicate evidence)
- `$R/R/tree/` = a `git archive` of lane/pred-rev28 (docs/, studies/, scripts/tmpdir.sh). Run evidence from there:
  `(cd $R/R/tree && PCREC_TMPDIR=$R/<lens>/tmp timeout 600 python3 -I docs/dev/lanes/predgraph1_evidence/pgraph.py <mode>)`.
  Read each script's own header/CLAUDE.md for modes. The models:
  - `docs/dev/lanes/predgraph1_evidence/pgraph.py` — the graph form prototype: `&`, `~`, lookarounds, case marks
    (own/file/open), holes, the place walk; oracles libpcre2 (via studies/andspike/p2cb.py) and python `re`.
    It is importable (`sys.path.insert(0, <dir>); import pgraph as P`) for your own drills.
  - `docs/dev/lanes/predgraph2_evidence/ptags.py` — tags through the product, TDFA, first-path rule, shadows.
  - `docs/dev/lanes/predfind1_evidence/lockstep.py` — one product vs k lockstep vs lazy; k-fold & growth, JSONL.
  - `docs/dev/lanes/predblocks1_evidence/blocks_check.py` — the building blocks' dependency checks.
- The coordinator RE-RAN every one at the freeze; verdicts (each model's LAST LINE; an exit code is NOT evidence):
  blocks_check.py: "blocks_check: 8 checks, 0 failed; plants 8/8 caught; OK"; lockstep.py: "RESULT: PASS";
  pgraph.py all: "RESULT: PASS"; ptags.py all: re-run still in its SABOTAGE section at launch (committed .out:
  "RESULT: PASS"); the coordinator appends its re-run last line to $R/VERDICTS.txt when it ends.
- Each model has a SABOTAGE/plant switch (`PGRAPH_SABOTAGE=`, `LOCKSTEP_SABOTAGE=`, see headers). If you rely on a
  model for a claim, ask whether its switch can actually fail on your claim; a switch that reverses nothing
  carrying meaning guards nothing.
- The design itself has NO evidence engine: its rules are prose and tables (Part 3.4's closure/resolution/accept
  tables, 2.1's lowering table, 5.4's closure). To run a witness "through the design", implement the stated rule
  from the TEXT (small python under `$R/<lens>/`), never from what you think it should say, and say so.
- Oracles: `python3 -I` with `re` (ASCII base tier); libpcre2 via `studies/andspike/p2cb.py` (see pgraph.py's use:
  SYSLIB `/usr/lib/x86_64-linux-gnu/libpcre2-8.so.0`). pcrec itself: `/home/pcrec/projects/pcrec/build/pcrec`
  exists on main (do NOT rebuild); you may run it read-only for today's behaviour, e.g.
  `build/pcrec -p rx --features all -o $R/<lens>/x.c --pattern 'PAT'` (pass patterns in single quotes or a file;
  check the `Pattern:` header of any emitted file you cite).
- Every printed predicate example has a MODE: WHOLE value, SEARCHED, FIND-ALL (and a find-all argument place is a
  mode of its own). State the mode of every run; a property stated without its mode is incomplete.
- State the MINIMUM WITNESS LENGTH your pool reached for any 0-mismatch claim.

## Owner quotes
ONE lens verifies the subject's quotes of the owner/record word for word: the RULING lens. Others cite them
without re-checking.

## Denylist (D27 applied to review; also excluded from every grep/diff you run)
- `docs/dev/lanes/graphdesign*` (the writer's report; the subject says "the critic round reads the lane report's
  READINGS TO TEST": you do NOT, this round is blinded from it). Plain-grep exclude: `--exclude='graphdesign*'`;
  git pathspec: `':!docs/dev/lanes/graphdesign*'`.
- Any file of review r126: `docs/dev/reviews/*r126*`, and any `$PCREC_TMPDIR/scratch/crit-*graph*design*` other
  than this round's own `crit-gfdesign-pred`.
- `$R/.coord/` (coordinator notes). Other critics' files in `$R` until you are done with yours.
- `git log` bodies beyond subject lines; job logs; the box queue; other worktrees (the predicate worktree's
  committed files are already copied into $R/R).
- Reviews r120-r123 (of the PARENT note) MAY be read as background:
  `git -C /home/pcrec/projects/pcrec show ea003384b:docs/dev/reviews/<file>` (ls with
  `git -C ... ls-tree --name-only ea003384b docs/dev/reviews/ | grep -E 'r12[0-3]'`).

## Output format
- Your findings file `$R/<lens>.md` ALREADY EXISTS (pre-created with headings). APPEND to it (Edit, or a shell
  `cat >> FILE <<'EOF'`); NEVER overwrite it with a whole-file Write (the harness refuses a subagent's whole-file
  Write and the file stays empty). APPEND EACH FINDING THE MOMENT YOU HAVE IT, one append per finding.
- Each finding under `## Findings` (ABOVE `## PROBED-AND-HELD`): id `<LENS>-n`; CONFIRMED (with a repro: input,
  command, mode, observed vs expected; or the exact quoted sentences that collide) or SUSPECTED (what would confirm
  it); severity (answer / design / doc / maintenance / speed / size); effort; blast radius; the subject's
  `graph_form.md:LINE` or Part/§, and the requirement's file:line. A finding against a ruled D-row or an owner
  ruling cites it and argues, or drops. Say for each finding whether it is a PREDICATE NEED unmet, a door CLOSED
  for later, or an owner question DECIDED by the design.
- `## PROBED-AND-HELD`: what you checked and found sound, with case counts and the minimum witness length.
- Last line of the file: `CRITIC COMPLETE <lens>`.
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the
  CRITIC COMPLETE line in the file is the delivery. If your file append is REFUSED, SendMessage the findings to
  the coordinator at once, marked relayed.
- Your DELIVER file is `$R/<lens>_deliver.txt` (an INPUT; never write it). Before ending, run
  `/home/pcrec/projects/pcrec/scripts/lanecheck --dir $R --deliver $R/<lens>_deliver.txt <lens>` and end only when
  it prints "lanecheck: DONE rc=0" ("DONE rc=1" is a failure: fix the file and re-run).
