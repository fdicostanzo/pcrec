# COMMON brief: critic round memfn-hoplimits-design (review r428, design mode)

You are a READ-ONLY critic. Your one question is in your own brief; this file is the shared ground.
RD = /var/tmp/pcrec-claude/scratch/crit-memfn-hoplimits-design (the round dir).

## Scope mandate (root CLAUDE.md, binding)
- Work touches ONLY the pcrec and pcrec-bench repositories. Write ONLY under your own lens dir `RD/<lens>/` (create it)
  and APPEND to your findings file `RD/<lens>.md`. Never write in `/Users/claude/pcrec` (main tree or any worktree),
  never in `/tmp`, never touch `/Users/fdicostanzo`. Your deliver file `RD/<lens>_deliver.txt` is an INPUT: never write it.
- In EVERY shell: `export TMPDIR=RD/<lens>/tmp` (absolute path; mkdir it first).
- Never `cd` into a directory in a compound command: use `(cd DIR && ...)` subshells, `git -C`, absolute paths.
  (A hook blocks `cd X; ...`; write scripts with your file tools into your lens dir.)
- Never run `make`, never edit either repo, never commit. Kill only with `/Users/claude/pcrec/scripts/safekill PID`.
  Never `pkill -f`/`pgrep -f`. Never read PCRE2 source.
- Any pcrec compile of a GENERATED or growth family runs under
  `/Users/claude/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- CMD`, never bare `timeout`.
- Run budget: no single command over ~60 s wall (the Mac suite lock is held by other lanes; you cannot take it),
  at most 4 parallel processes. TOTAL budget 1,500 pcrec + compiler invocations per critic (the evidence scripts:
  kern.py ~45 calls, hop.py ~120, esh_by_analysis.py ~30; hors_census.py and gen_pop.py are the COORDINATOR's,
  see below: do not run them whole).

## The subject (FROZEN; read the copies)
- `docs/design/memfn/hop_limits.md` rev 1 AND the DRAFT timing rule `docs/dev/lanes/r68time_rule.md`, both at commit
  87dc78fc7 on lane/memfn-r68 (branch head e8d72c96f = the freeze; it adds only docs over the build commit).
  Copies: `RD/R/subject/hop_limits.md`, `RD/R/subject/r68time_rule.md`; the evidence `RD/R/subject/r68design_evidence/`
  (frozen copy of `docs/dev/lanes/r68design_evidence/`; NOT denied, the design cites it as its proof).
- The commit a BUILD lands on: origin/main 129b49c1d (also the design's base; no src/memfn/tests byte differs between
  them). Review tree, BUILT with gcc-16 at e8d72c96f: `/Users/claude/pcrec/worktrees/crit-memfn-hoplimits-design`
  (READ ONLY; `build/pcrec` there emits TODAY's text, i.e. the design's deny arms; the design is UNBUILT).
- THE REQUEST, R-68 (owner go "D251"). FREEZE NOTE: neither R-68 (memfn/docs/requests.md) nor D251 (decisions.md) has
  a record at the freeze; main's words, verbatim, stand for R-68:
  "correct two untested limits, D-hors's shortest window and the compare count from which the byte loop reads a table
  (six today, timed on the old loop; `\w` takes four)"; "Yours to decide: a shortest length, the expected shift (your
  ideas.md of 2026-10-23), or something else; whether [TABLE-FLOOR]'s study is folded in; one landing or two";
  "Long windows such as hex8 are to keep the jump. Both limits reach every compiler, so clang must be timed too; if gcc
  and clang want different answers, bring it back"; "Rule frozen before any data, on patterns not used before; report
  cycles with the noise beside". Also: "docs/dev/lanes/losswhy_report.md cause 7. A table plus a loop that only skips
  reads 4,949 cycles against 5,506 today and 20,518 with the hop; either change alone does not cure it."
- KIT RULINGS ALREADY MADE (record: the kit manager's message; test against them): one landing with two separable
  rows; the floor's unit stays written compares; a compiler split of (a) is brought back, not designed.
  OPEN, with main: `r68-floor-split`, `r68-pop-r67`.
- CLIENT: R-67, `docs/design/memfn/walk_loop.md` rev 1 (lane/memfn-r67, commit 310a900e4, itself under review r425),
  copy `RD/R/subject/walk_loop_rev1.md`. R-67 lands FIRST and changes gcc's byte loop; limit (b) is judged on R-67's
  loop for gcc. Its evidence: `git -C /Users/claude/pcrec show lane/memfn-r67:docs/dev/lanes/r67design_evidence/<f>`.
- Rulings and cited docs, frozen at 129b49c1d, in `RD/R/rulings/` (file names are the repo path with `/` -> `_`):
  decisions.md (D249 is the R-67 go; D195, D207, D144, D149, D233, D80, D77 etc.), plan.md ([TABLE-FLOOR]: locate
  with `grep -n '^\s*- \[TABLE-FLOOR\]'`), requests.md, memfn ideas.md (the 2026-10-23 entries), loopmend_rule.md,
  loopmend_report.md, loopmend x86_verdict.txt, losswhy_report.md, loopwhy_rule.md, loopwhy_report.md, capnight's
  cure README, tuning.md (§2.65 is the byte table), registry.md, window_site.md (§2.5 D-hors), walk_table.md,
  block_span.md, options.def, plan_cost.def, docs/design/CLAUDE.md (the standing questions). Anything else: 
  `git -C /Users/claude/pcrec show 129b49c1d:PATH`, never the live tree.
- The ONE lens that verifies the owner's/main's quotes word for word is RULE; others cite them without re-checking.

## The run kit
- Re-run verdicts at setup (coordinator; a script's exit code is not evidence, these are the outputs): rate.txt
  equals `pcrec --list-analysis default --view=decoded`'s freq rows; `esh_by_analysis.py`, `kern.py` and `hop.py`
  re-run on the review tree reproduce `esh_by_analysis.txt`, `kern.txt` and `hop.txt` EXACTLY. `r68_pop.tsv`'s sha256
  equals the rule's (e7b41987...). `hors_census.py` and `gen_pop.py` (long) are re-running under the Mac lock as the
  coordinator's job; their verdicts append to `RD/STATUS.md` as they land, with copies in `RD/R/rerun/`. Check STATUS
  every ~10 min and cite what it says when you finish.
- The byte corpus input hors_census.py reads was rebuilt by the coordinator (rows `pattern`/`pattern-esc` of every
  tests/**/*.rxt whose encoding is byte or unset, via `--list-source`; 6,523 distinct = the design's count):
  `RD/R/rerun/pats_u.tsv` (pattern TAB flags). The design names no command for it (a fact you may weigh).
- Running the evidence scripts (outputs ONLY under your lens dir; they read the tree from their own path):
  `E=/Users/claude/pcrec/worktrees/crit-memfn-hoplimits-design/docs/dev/lanes/r68design_evidence`,
  `P=/Users/claude/pcrec/worktrees/crit-memfn-hoplimits-design/build/pcrec`, `LIB=RD/R/lib` (holds `r67census.py`
  = lane/memfn-r67's `r67design_evidence/census.py`, whose `r67(text, 'Qs')` writes R-67's text from today's).
  `python3 -I -B $E/kern.py $P $LIB OUT`; `python3 -I -B $E/hop.py $P $LIB $E/hors_sites.tsv OUT`;
  `esh_by_analysis.py P TSV OUT` reads `OUT/../rate.txt`, `OUT/../rate_log.txt`, `OUT/../rate_weblog.txt`: make them
  from `$P --list-analysis NAME --view=decoded | awk -F'\t' '$1=="freq"&&$2=="row"{print $3}'`.
  To write a pattern's text: `$P -p rx --features all --no-captures [--memfn=no-window-skip|--memfn=no-byte-table] -o X.c --pattern 'PAT'`.
  `--memfn=no-...` deny names: `$P --list-axes` (or grep options.def).
- Compilers: `gcc-16` (GNU 16.2 arm64); `/usr/bin/clang` and plain `gcc` are Apple clang 21; x86 code:
  `clang -target x86_64-apple-macos` (Rosetta). NO x86 gcc on the Mac. The Mac is NEVER a timing verdict: count
  instructions from emitted machine code (`objdump -d`), and say so.
- Pass patterns in single quotes or via a file; check the `Pattern:` header of every emitted file you cite.

## Denylist (paths EXCLUDED from EVERY git diff, git grep and plain grep)
- `docs/dev/lanes/r68design_report.md`, `docs/dev/lanes/r68design_deliver.txt`, `memfn/docs/journal.md`,
  `memfn/docs/responses.md`, `memfn/docs/wake.md`, `/var/tmp/pcrec-claude/scratch/r68design/`, every worktree under
  `/Users/claude/pcrec/worktrees/` except the review tree above, other `crit-*` round dirs, `RD/.coord/`, and `git log`
  bodies beyond subject lines. git pathspec: `':!docs/dev/lanes/r68design_report.md' ':!docs/dev/lanes/r68design_deliver.txt'
  ':!memfn/docs/journal.md' ':!memfn/docs/responses.md' ':!memfn/docs/wake.md'`; plain grep: `--exclude=journal.md
  --exclude=responses.md --exclude=wake.md --exclude=r68design_report.md --exclude=r68design_deliver.txt`.

## Output format
- Your findings file `RD/<lens>.md` is PRE-CREATED with its headings. APPEND to it (Edit, or a shell `>>`); NEVER
  overwrite it with Write (the harness refuses a subagent's whole-file Write). Append each finding THE MOMENT you
  have it, one append per finding.
- Each finding: id `<LENS>-n`; CONFIRMED (with a repro: input, command, observed vs expected) or SUSPECTED (what would
  confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; the subject's §
  (cite sections, never spec or plan.md LINE numbers). A finding against a ruled D-row or a kit ruling cites it and
  argues, or drops. Name the fix shape in one or two lines.
- Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD`; PROBED-AND-HELD lists what you tried that held, with case
  counts, and the minimum and maximum witness sizes (window length k, compares) your probes reached.
- When done, run `/Users/claude/pcrec/scripts/lanecheck --dir RD --deliver RD/<lens>_deliver.txt <lens>`; it passes ONLY
  on "lanecheck: DONE rc=0". Then the last line of your file, under `## End`, is `CRITIC COMPLETE`.
- Your final reply is at most 150 words; a failed final reply is EXPECTED for a nested agent and needs no escalation:
  the CRITIC COMPLETE line in the file is the delivery. If a Write/Edit to your findings file is refused, SendMessage
  your findings to the coordinator (`crit-memfn-hoplimits-design`) at once, marked relayed.
