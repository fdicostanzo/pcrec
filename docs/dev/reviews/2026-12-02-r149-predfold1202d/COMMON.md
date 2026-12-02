# COMMON — review r149 predfold1202d (DESIGN mode, LIGHT round): read this first

## Scope mandate (binding)
Touch ONLY the pcrec and pcrec-bench repositories, and write ONLY under your own lens directory
`/var/tmp/pcrec-pcrec/scratch/crit-predfold1202d/<lens>/` (your findings file is there). You are READ-ONLY:
never edit, commit or checkout in any repo or in R/; never run `make`; never `rm -rf`; never `cd` in a compound
command (use absolute paths or a `( cd X && ... )` subshell). Python: always `python3 -I -B`. Bound long commands with
`timeout`. Set `PCREC_TMPDIR` to your own lens dir for anything you run.

## The subject (frozen)
The predicate-language documents on branch lane/pred-rev28 at FREEZE commit 9f3775553ef9f1784dc4b108c96638c8fb88a64d.
The FOLDS under review: BASE 195549592 -> FREEZE, i.e. lane/predfold1202d (merged at c1ae5d85b) and lane/predfix148
(merged at 9b69a6308). Build commit: main HEAD 836e19ecc (design only, no code involved).
- Read-only copies, `R/subject/` (R = /var/tmp/pcrec-pcrec/scratch/crit-predfold1202d/R): core.md, core_details.md,
  library.md, library_details.md, parked.md, parked_details.md (docs/design/predicates/), building_blocks.md
  (docs/dev/pred/), COND-FAMILY.md (the RECORD, docs/design/plan_row_bodies/), and `fold.diff` (BASE..FREEZE over the
  seven documents; 663 lines: start there).
- `R/clone/`: a SHARED git clone checked out at the freeze, denied files removed. Use it for `git show <rev>:path`
  (BASE text: `git -C R/clone show 195549592:docs/design/predicates/core.md`) and to run evidence. It is a clone, not
  an archive: the evidence models `git show` pinned commits.

Record entries in scope (R/subject/COND-FAMILY.md; read each WHOLE), from
"2026-12-02 MANAGER — predfold1202c merged; `eval` settled into `pcrec`" through
"2026-12-02 MANAGER — review r148 (absent-domain fold + predfold1202c): dispositions ruled; domain-context asked"
(the record's LAST entry at the freeze; the record did not move past it). Owner RULINGS in range: zero-count-accept
(main's side, via M-6) and source-terms-diagnostics. Also in range: M-5 (a question), zero-count-lookbehind (a question
back), the sequence-join observation, "It's fine" + the sequence mark REOPENED (OPEN, no decision), the
source-terms concern, and two MANAGER entries.
**domain-context is ASKED, NOT RULED**: whether a lookbehind reaching outside the stretch sees the stretch alone or any
surrounding text. The documents must leave it UNSTATED (a sentence or printed line that decides it is a finding).

## What predfix148 had to apply (review r148's ruled dispositions, verbatim; the r148 review FILE is DENIED)
- GENFORM-1: FIX-NOW (qualify "(h ?: <5) answers as (h = "0": <5)" at optional-entry and optional-general: for one label, `(h ?: S)` is `(h = v: S)` for any v of the domain in S; with none, never).
- EXAMPLES-1 = GENFORM-4: FIX-NOW as the manager's reading, TOLD: "the pattern" is the FINAL pattern of the definition holding the condition: every `&` pattern operand, `~` and lookaround applied, conditions excluded (his words: "applying a lookaround over a pattern to get the final pattern ... thats what the intersection operation is"); print the pair. The per-use-site sibling is NOT taken: binding-fixed (ruled 2026-11-23) says what a binding's conditions read never depends on where it is used, so the domain is the definition's own; the context question goes to the owner as domain-context.
- GENFORM-3: ASK (domain-context; asked 2026-12-02).
- RULING-1, RULING-3: FIX-NOW. RULING-2: FIX-NOW (check predfold1202d's eval fold; restore/settle library.md:16 as `pcrec.eval`).
- RULING-5: FIX-NOW in the fix lane (cite the eval MANAGER entry at both tags).
- GENFORM-2: DOC (optional-edges sentence; parked piece scope = one label) + PLAN (projection general form in parked/ideas/absent-set with its unlock/trigger).
- GENFORM-5: PLAN, done in the fix lane: a "label-domain" block in building_blocks.md between the product and defaults-optional.
- GENFORM-6, RULING-4, RULING-6 (dates to 2026-12-02 with a history clause), RULING-7, EXAMPLES-2, EXAMPLES-3: DOC.
- GENFORM-7: PLAN (parked piece gains (Q, D), the `!` duality, unlock/trigger).
- GENFORM-8: PLAN (model-limit line in the next evidence CLAUDE.md; a two-depth printed line pinning "at the read").
Plus three MANAGER FORM CALLS (the predicate manager's readings): (a) core/holes/pattern's edge warning qualified "where
the compiler can decide it"; (b) `eval`: the name comes with `{*} := pcrec`, USING it needs `options.on("eval")` as the
VM switch does; (c) five diagnostics' cause text restated in source terms per core/principles/source-terms-diagnostics
(match.never, count's copies, case.fixed, search.empty, anchor.whole), meanings unchanged.
The r148 finding TEXTS are not available to you (denied); the dispositions above are the requirement. Judge the
documents against them and against the record, not against what the lane says it did.

Owner quotes are verified word for word against the record by the RULING lens ONLY; other lenses cite them as given.

## Evidence (re-run by the coordinator at the freeze; a model's EXIT CODE is not evidence, its LAST LINE is)
- Chain head `docs/dev/lanes/predfix148_evidence/predfix148_model.py` (its successor declarations
  `predfix148_succ_decl.tsv`; predecessor `../predfold1202d_evidence/predfold1202d_model.py`; read its docstring and its
  dir's CLAUDE.md for the checks and limits). At the FREEZE its last line is `predfix148_model: 12 checks, 0 failed`
  (the record holds exactly the in-scope entries at the freeze, so no second commit was needed). It was run BEFORE the
  denied files were removed; in R/clone REVIEW148 reads the removed r148 review files and will FAIL: that is the
  blinding, not a finding. Run from R/clone: `( cd R/clone && PCREC_TMPDIR=<your dir> timeout 900 python3 -I -B
  docs/dev/lanes/predfix148_evidence/predfix148_model.py )`.
- Blocks checker (from R/clone): `python3 -I -B docs/dev/lanes/predfix148_evidence/blocks/blocks_check.py --root .`:
  `blocks_check: 8 checks, 0 failed; plants 8/8 caught; OK`.
- The plant switch is `PREDFIX148_SABOTAGE=sN` (one plant per check, s1..s12). Ask whether each check can FAIL on the
  thing it CLAIMS: a check whose arm no mutation of the documents moves shares its source with what it checks.
- Model limits (its own CLAUDE.md): domains over a finite pool (strings to length 3); a label at two depths is run with
  the outer setting named apart (libpcre2 cannot read one name at two depths), pcrec's loop rule applied by hand; the
  `?:` absent test is a hand model; fix checks are presence/absence of named sentences.

## Run kit (answers through libpcre2)
`R/kit/probe.py` (read its docstring): `K.domain(pat, name, alpha, n)`, `K.cond(pat, names, test)` with `.whole(s)`
(a BOOL), `.search(s)`, `.findall(s)` (lists of (start, end, labels)), `K.canon(v)`. Run from the round dir:
`( cd /var/tmp/pcrec-pcrec/scratch/crit-predfold1202d && python3 -I -B -c 'import sys; sys.path.insert(0, "R/kit");
import probe as K; ...' )`. Sanity row (coordinator): `K.domain("(?:(?<h>[5-9]))?x","h","3x7",2)` = ['7'];
`K.cond(...,lambda L: True).findall("3x 7x x")` gives 3 hits. The absent test is YOUR lambda: state the subject
sentence it implements beside each run. CONTROL first: `test=lambda L: True` reproduces the bare pattern. The kit does
NOT model `&` of two patterns or `~` directly: spell an `&` operand as a lookahead/lookbehind over the stretch and SAY
how you spelled it (runs148.py in the evidence dir shows the lane's callout model; you may import it). Pass patterns
in single quotes or via a file. State the MINIMUM WITNESS LENGTH your pool reached; a 0/0/0 below a witness's length
is not evidence. Modes: WHOLE, SEARCHED (first hit) and FIND-ALL (as the engines); name the mode of every answer.
Rulings files (decisions.md, plan.md) only via `git -C R/clone show 9f3775553:path`, never the live tree.

## Denylist (excluded from EVERY read, git diff, git show and grep)
docs/dev/lanes/predfold1202d_report.md; docs/dev/lanes/predfix148_report.md; docs/dev/lanes/predfold1202c_report.md;
every file under docs/dev/reviews/ whose name contains r148, r142 or predfold1202; docs/dev/pred/journal.md;
docs/dev/pred/owner.md; /var/tmp/pcrec-pcrec/scratch/pred/; every other crit-* round dir under
/var/tmp/pcrec-pcrec/scratch/; git log BODIES beyond subject lines; job logs; other worktrees (including
/home/pcrec/projects/pcrec/worktrees/*); the box queue; this round's `.coord/` directory and other lenses' directories.
Plain grep ignores git pathspecs: for a grep over R/clone use `--exclude-dir=reviews --exclude=journal.md
--exclude=owner.md --exclude='predfold1202d_report.md' --exclude='predfix148_report.md'
--exclude='predfold1202c_report.md'`; for git: `':!docs/dev/reviews' ':!docs/dev/pred/journal.md'
':!docs/dev/pred/owner.md' ':!docs/dev/lanes/*_report.md'`. Several history lines in the subject CITE the r148/r142
review files and the predfold1202d report by path: the citation is fine, do not open the file. If you see denied
content by accident, say so in your file and do not use it.

## Output format
Your findings file `/var/tmp/pcrec-pcrec/scratch/crit-predfold1202d/<lens>/findings.md` is PRE-CREATED with its
headings. APPEND to it (Edit, or a shell `>>`); NEVER overwrite it with Write (the harness refuses a subagent's whole-
file Write and the file stays empty). Append each finding THE MOMENT you have it, one append per finding.
Each finding, under `## Findings` (ABOVE `## PROBED-AND-HELD`): id `<LENS>-n`; CONFIRMED (repro: input, command,
observed vs expected) or SUSPECTED (what would confirm it); severity (answer / design / doc / maintenance); effort;
blast radius; file:line (R/subject line) or piece tag. A finding against a ruled entry cites it and argues, or drops.
`## PROBED-AND-HELD`: what you checked that held, with case counts. Last line of the file: `CRITIC COMPLETE`.
Then run `( cd /var/tmp/pcrec-pcrec/scratch/crit-predfold1202d/R/clone && /home/pcrec/projects/pcrec/scripts/lanecheck
--dir /var/tmp/pcrec-pcrec/scratch/crit-predfold1202d --deliver
/var/tmp/pcrec-pcrec/scratch/crit-predfold1202d/<lens>/deliver.txt <lens> )`; it PASSES only on
"lanecheck: DONE rc=0" (it prints "DONE rc=1" on a failure: fix the form and re-run). The deliver file is an INPUT:
never write it. Final reply at most 150 words; a failed final reply is EXPECTED for a nested agent and needs no
escalation: the CRITIC COMPLETE line in your file is the delivery.
