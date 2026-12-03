# skilledit1203 report

## Summary
Applied the accepted process items of reviews r122 (one item, just outside the range, accepted "into the critic skill"), r124-r156 and the predicate session's P-77..P-84 to the critic skill (SKILL.md, predicate_rounds.md), the predicate-manager skill, BOILERPLATE.md, BRIEF_TEMPLATE.md and the manager's monitoring.md. 38 items applied, 14 listed unclear. Rule used where a ruling names a single item in parentheses: only that item is applied; where it says "process.md Proposed changes" (r124, r126, r127, r128) every proposed change is applied. Watchdog experiment (r153 lesson 1): `exec timeout` does NOT escape `watchdog -m`. Four wrappers (direct, `bash -c 'exec timeout ...'`, non-exec, `timeout --foreground`) each killed a 400 MB hog at peak ~420 MB (rc 122). The escape reproduced only when the child is DETACHED (`exec setsid timeout ...`: the wrapper exits at once, log shows peak 0, rc 0, the hog runs on). A kernel `ulimit -v` in the wrapper does stop it (MemoryError). So the rule written says "never detach; in-process blow-up probes also set `ulimit -v`", not "never exec timeout". The r153 critic's logged 1.6 MB against 25 GB fits a detached or fast-spike child (sampling is 0.2 s); I did not reproduce the exact kit.

## Change ledger
| source | target | summary |
|---|---|---|
| r122 ruling l.230 | critic SKILL §4 first-unit identity | row that MOVES A WALK: list every pass that rewrites what it reads, one witness each |
| r124 AGG-1, process.md | SKILL §4 readiness | register question on a re-check of a design older than the row naming it |
| r124 process.md | SKILL §4 complexity | staff on re-check after 2026-11-22; DFS without visited mark |
| r124 process.md | SKILL §4 readiness | re-derive readers by ROLE |
| r124 process.md | SKILL §3 (design-mode evidence) | evidence inside denylist: FREEZE NOTE + two-script kit |
| r125/r126 ruling l.387 | SKILL §5 | CRITIC COMPLETE under its own `## End` heading |
| r126 process.md 1 | SKILL §4 simulate | symmetry: reverse machine as own case, nonzero start |
| r126 process.md 2 | SKILL §4 premise | reused builder: grep compile-global facts and superset arms |
| r126 process.md 3 | SKILL §4 readiness | per-FUNCTION anchor map |
| r126 process.md 4 | SKILL §4 readiness | cited sabotage row is READINESS's |
| r127 process.md 1 + ruling | SKILL §5 COMMON; BOILERPLATE | generated families under watchdog -m, never bare timeout (see experiment) |
| r127 process.md 2 | SKILL §4 complexity | stated worst case quoted as sub-question; dead-work fixpoint |
| r127 process.md 3 | SKILL §4 soundness | memo key sharing; mutant through later checks |
| r128 process.md/lessons | SKILL §4 soundness; §5 COMMON | deferred write: one lens greps in-function readers |
| r128 process.md | SKILL §4 readiness | re-time every cell under a lowered budget |
| r128 framework note | SKILL §5 | relink.sh kit for single-file subjects |
| r129 ruling l.197 | SKILL §4 simulate | declared "Not modelled" gap per lens; growth sweep beside pools |
| r131 ruling l.224 | SKILL §5 | sibling unit's grown column named in COMMON, one lens |
| r132 ruling l.275 | SKILL §5 | prototype from the design text for small units |
| r133 ruling l.92 | SKILL §4 simulate | map every machine-entry site against the generator's reach |
| r135 ruling l.71 | SKILL §4 simulate | retry-only site: drive the caller's loop; decline row: moving construct before it |
| r139 ruling l.157 | SKILL §3 code mode | dual tree for algorithm replacement; coordinator owns boxlock sweeps |
| r140 ruling l.202 | SKILL §5 | compile one row per population column class; ERR-BOTH floor |
| r143 ruling l.120 | SKILL §4 check adequacy | guard at first reader in pass order; deletion plant for single-source |
| r144 ruling l.124 | SKILL §3 plants | SAB_REACH on plant and unplanted compiler |
| r145 ruling l.123 | BRIEF_TEMPLATE | fix-up brief names who writes each out-of-write-set doc edit |
| r146 ruling l.127 | SKILL §4 slot tracing | structure lens re-greps the design's named readers |
| r147 ruling l.102 | SKILL §4 slot tracing | one lens owns a table conversion's row-by-row BASE comparison |
| r153 lessons 1-3 (ruling l.166) | SKILL §4 simulate, check adequacy; §5; BOILERPLATE | kit memory bound (as measured), second-reader drill at both edges, equivalent-mutant plant |
| r154 ruling l.200 | SKILL §4 simulate | drill brief names every position view incl. EOL, checker-free control row |
| r155 ruling l.173 | SKILL §4 check adequacy | plant both compare and hash |
| r156 ruling l.64 | SKILL §3 profile | MERGE profile (+ its three lessons as its drills) |
| P-77 (r141 1, r142 ruling l.160) | predicate_rounds.md | LABEL VS CAPTURE, manager entries get ruling coverage |
| P-77 (2), (3) | predicate_rounds.md | RESPELL RE-RUN; CENSUS OLD ROWS |
| P-80 a, b, c, d | predicate_rounds.md | chain head at in-scope commit; SIBLING COUNT; DEFINED TERMS; PRINTED PROGRAM |
| P-80 e | predicate-manager SKILL §4 | premise test at the lane's cut commit |
| P-81 1, 3 | predicate-manager SKILL §4 Evidence models | pinned END entry; PCRE2_NO_AUTO_POSSESS/NO_START_OPTIMIZE |
| P-81 2 | predicate_rounds.md | merge freeze: chain head at lane tip and merge |
| P-82 1 | predicate_rounds.md | EXPANSIONS |
| P-82 2 | monitoring.md §3 | lane idle with a finished run log: look and status message at once (the bounded-polling half is already in predicate-manager §4) |
| P-83 | predicate_rounds.md | FOLD CENSUS, OLD WORDS; NAME KINDS |
| P-84 | predicate_rounds.md | EXEMPTIONS FOLLOW NEW RULES; state claims census (merged into FOLD CENSUS, OLD WORDS); GRID VERDICTS ARE DATA |

## Declined or unclear
- r129 lessons l.177: blind re-derivation for design-mode "declared list" sections; ruling l.197 names only the first two items.
- r132 lessons l.255: census route lists keyed on walk input; ruling names only the prototype.
- r133 process.md: "binds at" figure from the cap's own count (complexity row); ruling names only the simulate item.
- r140 process.md/lessons l.171: "two rows offer at once" drill was applied (r140 MOVERS-1 is in the simulate row, though the ruling names only the kit-row item; flagged here as beyond the literal ruling); witness re-aim states every moved stamp (critics.md) and the main-HEAD-at-freeze via git rev-parse are NOT applied.
- r143 lesson 3 l.97: shared walker macro makes per-table plants whole-compiler crashes; not named.
- r144 lesson 1 l.105 (ruling gate vs spec restatement diff) and process.md (1) reuse kit/BASE on a fix-up: not named by the ruling.
- r145 process.md (2) rewritten sabotage row re-reads REACH, (3) claim-grep closes an N-comments finding: ruling names only (1).
- r146 lesson 2 l.95 (row header names the detector that measured red): ruling names only the structure lens. r147 lessons 1-2 (instrument at the decline site; header names real vehicle): same.
- r155 lesson 2 l.152 ("no test on any step" checked against disassembly and build loop): not named. r154 lessons 2-3 (minimization-key witness, forked refusal row): not named.
- r125 lessons (operand-context drill root, rule-from-text simulator first, re-diff record at each critic return): only the marker edit is accepted. r131 `tri.sh` start-offset kit piece: informational.
- r148 RULING-5: extractor/lint check for uncited MANAGER entries: a tool request, no target named.
- P-82 item 2 reads "Consider adding a lanewatch nudge"; applied as one line in monitoring.md since the manager's count lists two P-82 edits. Say if it should be dropped.
- r153 ruling asks the kit-memory rule also in the gfu2bfix fix lane's brief: a brief, not a document; nothing to edit here.

## Stale-doctrine grep
Reversals checked: r139 (a critic never owns a boxlock sweep) vs SKILL §3.2 "NEVER under boxlock" (about the review-tree BUILD; kept, now says so); r127/r153 (bare `timeout` for generated families) vs `grep -n 'timeout 120|bare .timeout' .claude/skills/pcrec-critic/*.md docs/dev/guide/critics.md`: 0 stale hits; the new text is the only mention. Detached-child rule vs RUNS.md:46-48 (`nohup ... & disown`, chainrun setsid): no conflict (those detach the chain, with watchdog inside the unit; BOILERPLATE now says so). Monitoring ladder "quiet > 20-25 min" (monitoring.md §3) kept for a quiet lane; the new line covers only a finished run log. `grep -n watchdog` over the skill dirs, BOILERPLATE.md, RUNS.md and learnings.md found no other rule on `-m`/`exec timeout`. No stale hits remain.

## STATE AT HANDOFF
Complete. Last ruling applied from the rulings file: none (file empty at launch and at the final re-read). Branch lane/skilledit1203; make test-doc-lint 18/0, pred_doc_lint 13374/0. OWED: none. Experiment scratch: /var/tmp/pcrec-pcrec/scratch/skilledit1203/ (hog.py, wd.log).
