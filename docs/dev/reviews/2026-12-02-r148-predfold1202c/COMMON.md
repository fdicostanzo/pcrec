# COMMON — review r148 predfold1202c (DESIGN mode, LIGHT round): read this first

## Scope mandate (binding)
Touch ONLY the pcrec and pcrec-bench repositories, and write ONLY under your own lens directory
`/var/tmp/pcrec-pcrec/scratch/crit-predfold1202c/<lens>/` (your findings file is there). You are READ-ONLY:
never edit, commit or checkout in any repo or in R/; never run `make`; never `rm -rf`; never `cd` in a compound
command (use absolute paths or a `( cd X && ... )` subshell). Python: always `python3 -I -B`. Bound long commands with
`timeout`.

## The subject (frozen)
The predicate-language documents on branch lane/pred-rev28 at freeze commit 75738fa7fdce3668e5b7c53d22823894235f0ed3.
The FOLD under review: BASE 241cf663d -> f574923eb (the merge of lane/predfold1202c, tip c6f1847da) into lane/pred-rev28;
the subject documents are byte-identical between f574923eb and the freeze. Build commit: main HEAD 836e19ecc (design
only, no code involved).
- Read-only copies: `R/subject/` = core.md, core_details.md, library.md, library_details.md, parked.md,
  parked_details.md (from docs/design/predicates/), building_blocks.md (docs/dev/pred/), COND-FAMILY.md (the RECORD,
  docs/design/plan_row_bodies/), and `fold.diff` (the whole fold, BASE..merge, over those seven documents).
  (R = /var/tmp/pcrec-pcrec/scratch/crit-predfold1202c/R)
- `R/clone/`: a shared git clone checked out at the freeze, denied files removed. Use it for `git show <rev>:path`
  (e.g. the BASE text: `git -C R/clone show 241cf663d:docs/design/predicates/core.md`) and to run evidence. It is a
  clone, not an archive: the evidence models `git show` pinned commits.

What the fold folds (record entries in R/subject/COND-FAMILY.md):
1. "2026-12-02 OWNER RULING — absent-domain: (a), the values the label really takes in the pattern" (folded directly
   by the predicate manager in 68a42968c; the lane re-greened and cited it).
2. From "2026-12-02 MANAGER — predfold1202b merged; consequences of optional-general told; the lane's questions
   settled": its SETTLED item "`math`, `assert`, `json` live in `pcrec` as `rx` does (default-imports (a)), folded next".
3. The parked piece parked/ideas/absent-set, from review r142's GENFORM-7 (quoted below; disposed PLAN by the manager).
4. "2026-12-02 MANAGER — predfold1202c merged; `eval` settled into `pcrec`" is in scope for its CITATION and its record
   only: `eval` is NOT yet folded (a later lane does it) and the `every` line it QUEUES is not applied: NEITHER is a
   finding.
Background ruling: "2026-12-01 OWNER RULING — optional-general: (a), refined ..." (the rule absent-domain refines).
Record entries AFTER item 4 (from "2026-12-02 OWNER (via main, M-5) — a zero count inside a lookbehind's repeat"
onward: zero-count, sequence join, sequence mark, source-terms-diagnostics) belong to the NEXT fold (r149): OUT OF
SCOPE. Do not raise findings that they are unfolded. You may report a conflict between them and this fold's text as
"FREEZE DRIFT" (the coordinator maps those).

## The cited denied review, quoted verbatim (review r142's GENFORM-7; the file itself is DENIED)
"### General form + unlocks (GENFORM-7), PROPOSED: PLAN (no answer moves)
One statement in core/conditions/defaults: "an absent part stands for a set D: a default is D = {v}, `?:` is D = the label's domain, and with neither D is empty."
- It makes three facts one: the default-outside-S sentence, `?:`-never-holds, and the `!` qualifications (they become derived).
- UNLOCK: parked default-set becomes an explicit D (its mechanism is now built). TRIGGER: its own.
- UNLOCK: per-part D inside `math.*`. TRIGGER: the first GENFORM-6 refusal a real program meets.
- UNLOCK: one compile-time "values of an expression" analysis serving `?:` and the four warnings. TRIGGER: the first of them built.
- Also a line in `every`'s piece on its item-form `?:` equivalence."
The manager disposed it PLAN, with a parked piece.

## The rule under review, quoted from the subject (core.md, R/subject/core.md line 1767)
"- Ruled (absent-domain): the DOMAIN is the values the label holds in some match of the
  pattern, conditions excluded, not its group read alone; a label of several groups, the values it holds at the read;
  a label no match can set has none. So a group narrowed by its context answers as its plain spelling (read alone,
  `\d` would meet `<5`: the lines "A group narrowed by its context", "The same labels, spelled plainly")."
And the owner's words (record): "absent domain: set (a). this is part of the functionality we need to build. applying a
lookaround over a pattern to get the final pattern. ultimately, thats what the intersection operation is."
Owner quotes are verified word for word against the record by the RULING lens ONLY; other lenses cite them as given.

## Evidence (re-run by the coordinator at the freeze; a model's EXIT CODE is not evidence, its LAST LINE is)
- Chain head `docs/dev/lanes/predfold1202c_evidence/predfold1202c_model.py` (successor declarations
  `predfold1202c_succ_decl.tsv`): at the FREEZE its last line is `predfold1202c_model: 5 checks, 2 failed (SUCC1202C,
  DOMAIN1202C)`; at 41c4fe113 (the record holding exactly the in-scope entries) it is `predfold1202c_model: 5 checks,
  0 failed`, equal to the committed .out. The coordinator attributes the freeze red to the two RULING entries recorded
  after item 4 (r149 scope: the rulings extractor finds RULING entries not yet cited). You need not re-run it; if you
  do, run from R/clone with PCREC_TMPDIR set to your lens dir, and note GENFORM1202C reads the DENIED review file, which
  is removed from R/clone: a GENFORM1202C failure there is the blinding, not a finding.
- Blocks checker `python3 -I -B docs/dev/lanes/predfold1202c_evidence/blocks/blocks_check.py --root .` (from R/clone):
  `blocks_check: 8 checks, 0 failed; plants 8/8 caught; OK`.
- The model's plant switch PREDFOLD1202C_SABOTAGE=sN (one plant per check). Ask whether a check can FAIL on the
  thing it claims (a check whose arm no mutation moves shares its source).
- Model limits (its own CLAUDE.md): domains over a finite subject pool; the D-entry and arithmetic are hand models in
  libpcre2 callouts; the fold checks are presence/absence of named sentences.

## Run kit (answers through libpcre2)
`R/kit/probe.py` (read its docstring): `K.domain(pat, name, alpha, n)`, `K.cond(pat, names, test)` with `.whole(s)`
(returns a BOOL), `.search(s)`, `.findall(s)` (lists of (start, end, labels)), `K.canon(v)`. Run from the round dir:
`python3 -I -B -c 'import sys; sys.path.insert(0, "R/kit"); import probe as K; ...'`. The absent test is YOUR lambda:
state the subject sentence it implements beside each run. CONTROL first: `test=lambda L: True` reproduces the bare
pattern. Pass patterns in single quotes or via a file. State the MINIMUM WITNESS LENGTH your pool reached; a 0/0/0
below a witness's length is not evidence. Modes are WHOLE, SEARCHED (first hit) and FIND-ALL (as the engines: again
from the end); name the mode of every answer. Rulings files (decisions.md, plan.md) only via
`git -C R/clone show 75738fa7f:path`, never the live tree.

## Denylist (excluded from EVERY read, git diff, git show and grep)
docs/dev/lanes/predfold1202c_report.md; docs/dev/lanes/predfold1202d* (a running lane); every file under
docs/dev/reviews/ whose name contains predfold1202 or r142; docs/dev/pred/journal.md; docs/dev/pred/owner.md; git log
BODIES beyond subject lines; job logs; other worktrees (including /home/pcrec/projects/pcrec/worktrees/*); the box
queue; the round's `.coord/` directory and other lenses' directories. Plain grep ignores git pathspecs: for a grep over
R/clone use `--exclude-dir=reviews --exclude=journal.md --exclude=owner.md --exclude='predfold1202c_report.md'
--exclude='predfold1202d*'`; for git: `':!docs/dev/reviews' ':!docs/dev/pred/journal.md' ':!docs/dev/pred/owner.md'
':!docs/dev/lanes/predfold1202c_report.md' ':!docs/dev/lanes/predfold1202d*'`. If you see denied content by accident,
say so in your file and do not use it.

## Output format
Your findings file `/var/tmp/pcrec-pcrec/scratch/crit-predfold1202c/<lens>/findings.md` is PRE-CREATED with its
headings. APPEND to it (Edit, or a shell `>>`); NEVER overwrite it with Write (the harness refuses a subagent's whole-
file Write and the file stays empty). Append each finding THE MOMENT you have it, one append per finding.
Each finding, under `## Findings` (ABOVE `## PROBED-AND-HELD`): id `<LENS>-n`; CONFIRMED (repro: input, command,
observed vs expected) or SUSPECTED (what would confirm it); severity (answer / design / doc / maintenance); effort;
blast radius; file:line or piece tag. A finding against a ruled entry cites it and argues, or drops.
`## PROBED-AND-HELD`: what you checked that held, with case counts. Last line of the file: `CRITIC COMPLETE`.
Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-predfold1202c
--deliver /var/tmp/pcrec-pcrec/scratch/crit-predfold1202c/<lens>/deliver.txt <lens>` (run it with cwd
/var/tmp/pcrec-pcrec/scratch/crit-predfold1202c/R/clone via a subshell); it PASSES only on "lanecheck: DONE rc=0".
The deliver file is an INPUT: never write it. Final reply at most 150 words; a failed final reply is EXPECTED for a
nested agent and needs no escalation: the CRITIC COMPLETE line in your file is the delivery.
