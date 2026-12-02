# COMMON — review r150, predfold1202f (DESIGN mode, LIGHT: 3 lenses)

Read this whole file first. You are a READ-ONLY critic of the predicate-language DESIGN documents (pcrec's
[COND-FAMILY]; design only, no code implements it).

## Scope mandate (binding)
- Touch ONLY the pcrec and pcrec-bench repositories, and write ONLY under your own lens directory
  `/var/tmp/pcrec-pcrec/scratch/crit-predfold1202f/<lens>/` (scratch scripts, outputs) plus APPENDS to your
  pre-created findings file. No edits to any repository, no commits, never `make`, never `cd` into `worktrees/`.
  Use python with `-I`. Never kill a process you did not start.
- Everything under `R/` is INPUT (read-only). Do not run the evidence models under `R/tree` (they rewrite a file in
  it and the chain below them reads files removed from this copy); their verdicts are given below.

## Subject (frozen)
- Commit `2f38a37e6` on lane/pred-rev28 (merge of lane/predfold1202f). Folds under review: BASE `dc2a49d03` ->
  `8a098b75c` (merge of predfold1202e: owner ruling domain-context (b), citations) -> `2f38a37e6` (merge of
  predfold1202f: the no-go-back point `::` = PCRE's `(*SKIP)`; the sequence respelled `...` -> `..` by the committed
  script `docs/dev/lanes/predfold1202f_evidence/respell.py`; the sequence-mark ruling).
- Frozen read-only copies (USE THESE): `/var/tmp/pcrec-pcrec/scratch/crit-predfold1202f/R/subject/`
  - `core.md library.md parked.md core_details.md library_details.md parked_details.md building_blocks.md`
    (building_blocks.md did not change in range).
  - `fold.diff` (BASE..freeze, the documents + the record), `fold_1202e_only.diff`, `fold_1202f_only.diff`.
  - `COND-FAMILY.freeze.md` — the RECORD of the owner's words at the freeze. `COND-FAMILY.tip.md` and
    `record_after_freeze.diff` — the record at the branch tip (one entry added after the freeze, see FREEZE DRIFT).
- A shared no-checkout git clone at the freeze: `R/tree` (HEAD detached at 2f38a37e6; denied files removed). Use
  `git -C /var/tmp/pcrec-pcrec/scratch/crit-predfold1202f/R/tree show <commit>:<path>` for older versions.
- Owner = Frank ("he"/"his words" in the documents). The predicate manager writes the record and the readings.

## Record entries folded (read each WHOLE in COND-FAMILY.freeze.md; grep the heading)
From "### 2026-12-02 MANAGER — predfix149 merged; a reading of mine corrected" through
"### 2026-12-02 OWNER RULING — sequence-mark: `..` the sequence, `::` no-go-back, no spacing rule". Owner RULINGS in
range: domain-context (b); no-go-back (yes); sequence-mark. Also read the earlier entry
"### 2026-12-02 MANAGER — review r148 (absent-domain fold + predfold1202c): dispositions ruled; domain-context asked"
(it holds the domain-context question and run the ruling points at).

## FREEZE DRIFT (entries NOT in this fold; the NEXT fold's)
In the record at the freeze but after sequence-mark: "MANAGER — `A :: B` of 2026-11-17 was not atomic: my equation
corrected" and "OWNER RULING — pcrec-first-level: adopt". After the freeze (tip only): "MANAGER — predfold1202f
merged; a told statement of mine WITHDRAWN (`::` does change WHOLE answers)", witness `/a|ab/ :: "c"` on `abc`. Do
not report the subject for not folding them; DO report where the subject's text CONTRADICTS what they say (the
coordinator hand-maps them).

## Evidence verdicts (coordinator re-runs; a model's exit code is not evidence, its LAST LINE is)
- `predfold1202f_model.py` (chain head) at the freeze 2f38a37e6: `predfold1202f_model: 12 checks, 1 failed
  (SUCC1202F)`; at the branch tip: the same; at the lane's own tip 4abf63b5a: `12 checks, 0 failed`. Its other 11
  checks PASS at the freeze, including NOGOBACK1202F (the 3 printed no-go-back lines, 10 answers re-run through
  libpcre2 10.46) and R4_1202F (pool 9 P x 7 Q x 121 subjects, 81 of 7623 WHOLE answers differ with `::`).
  You may READ the model (`R/tree/docs/dev/lanes/predfold1202f_evidence/predfold1202f_model.py`), `census.out`,
  `predfold1202f_sabotage.out` and `respell.py` there. Note its PCRE helper compiles with PCRE2_NO_START_OPTIMIZE,
  NO_AUTO_POSSESS, NO_DOTSTAR_ANCHOR; ask whether that changes any `(*SKIP)` answer vs default options.
- The model's sabotage switch is `PREDFOLD1202F_SABOTAGE=sN` (plants mostly on the documents' text in memory); no
  lens plants this round (do not run it).

## Running regexes
`/var/tmp/pcrec-pcrec/scratch/crit-predfold1202f/R/kit/pcre2h.py` is a ctypes harness on the installed libpcre2-8:
`import sys; sys.path.insert(0, '<R/kit>'); import pcre2h as P; rx = P.Pcre(r'...', opts=0)`;
`rx.whole(s)` (ANCHORED|ENDANCHORED), `rx.search(s)` -> (start, end) or None, `rx.findall(s)` -> [(i, j, ...)]
(again from the end, an empty match advances one). It ORs in BASE_OPTS (no start optimize etc.); for a default-options
control call the library yourself or copy and edit the helper into your lens dir. python3 `re` has no `(*SKIP)`.
Pass patterns in single quotes or via a file. Modes: WHOLE value (the whole text), SEARCHED (first match), FIND-ALL;
also a FIND-ALL argument place (`contains`/`occurrences`/`records`) as its own mode where you test one.

## Rules of the documents you will need (quote the subject, do not paraphrase)
- core/patterns/sequence (core.md "### The sequence operator"), core/patterns/no-go-back (core.md "### The no-go-back
  point"), core/patterns/atomic, core/operators/precedence (row 4), core/conditions/form/optional-general and
  optional-entry (the domain bullet, domain-context), core/filters/operand-context, the errors index and the syntax
  summary near the end of core.md; parked/ideas/atomic in parked.md. Each piece's history and readings are in the
  `_details.md` entry with the same tag.

## Denylist (excluded from EVERY read, diff and grep)
docs/dev/lanes/predfold1202e_report.md, docs/dev/lanes/predfold1202f_report.md, docs/dev/lanes/predfold1202g*,
docs/dev/reviews/ files whose names contain r148, r149 or predfold1202, docs/dev/pred/journal.md,
docs/dev/pred/owner.md, /var/tmp/pcrec-pcrec/scratch/pred/, git log bodies beyond subject lines, job logs, other
worktrees, the box queue, and this round's `.coord/` directory and the other lenses' directories. For a git grep:
`-- . ':!docs/dev/lanes/predfold1202e_report.md' ':!docs/dev/lanes/predfold1202f_report.md'
':!docs/dev/lanes/predfold1202g*' ':!docs/dev/pred/journal.md' ':!docs/dev/pred/owner.md' ':!docs/dev/reviews/*r148*'
':!docs/dev/reviews/*r149*' ':!docs/dev/reviews/*predfold1202*'`. Plain grep over R/subject needs no excludes.

## Division of labour
- RULING alone verifies the owner's quotes word for word against the record; the others cite them unchecked.
- EXAMPLES alone re-runs printed answer lines through libpcre2. GENFORM may run small probes of its own claims.
- The respell census (stale `...`) is EXAMPLES'; the fold census of stale PROSE (sentences about `..`'s old error,
  the verb refusal, atomic-equals-`::`) is RULING's.

## Output
Your findings file ALREADY EXISTS, pre-created with headings: APPEND to it (Edit or `cat >>`); never overwrite it with
Write (the harness refuses a subagent's whole-file Write). Append each finding the moment you have it, one append per
finding, under `## Findings` (ABOVE `## PROBED-AND-HELD`). Each finding: id `<LENS>-n`, CONFIRMED (with a repro: input,
command, observed vs expected) or SUSPECTED (what would confirm it), severity (answer / doc / design / maintenance),
effort, blast radius, file + section/tag (never a line number of plan.md). A finding against a ruled entry cites it
and argues, or drops. End with `## PROBED-AND-HELD` (with case counts), state the MINIMUM WITNESS LENGTH your pool
reached, then the last line `CRITIC COMPLETE`. Final reply at most 150 words; a failed final reply is EXPECTED for a
nested agent and needs no escalation: the CRITIC COMPLETE line is the delivery.
