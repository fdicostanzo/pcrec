# COMMON brief: critic round r249, topic fliprev2-sound (DESIGN mode, SIZED soundness re-check, ONE critic)

Read this whole file first, then your lens question (in your launch prompt).

## Scope mandate (binding)
- You work ONLY in the pcrec repo (/home/pcrec/projects/pcrec), READ-ONLY; pcrec-bench read-only (you need nothing
  there); and the round dir N=/var/tmp/pcrec-pcrec/scratch/crit-fliprev2-sound/ . Your scratch goes ONLY under
  $N/sound/ . No file anywhere else on the machine.
- No edits to either repo. Never run `make`. Never `git checkout`/`commit`/`stash`/`worktree` anything. Never `cd`
  into worktrees/ or chain a `cd` with another command (a hook blocks it): use absolute paths, `git -C`, or a
  `( cd X && ... )` subshell.
- BOX (hard; shared box). The OWNER HOLDS THE BOX FROM 20:00 TODAY (2026-12-18) TO 01:00.
  * NO timing measurements (perf stat, cycle/instruction counts, `time` loops). A speed claim stays SUSPECTED with
    the command that would confirm it.
  * Compile/splice drills: `nice -n 19`, SERIAL (never -j, xargs -P, process pools). Never take or wait on
    scripts/boxlock; never queue anything (scripts/boxqueue).
  * At 19:40 STOP every drill and finish your file; you must be DONE (file complete, lanecheck run) by 19:50. A drill
    you still wanted goes in your file as "WAITS FOR 01:00" with its exact command. Check `date` regularly.
  * Any compile of a GENERATED or growth family runs under
    `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S sound -- cmd` (never bare timeout).
- Compile budget: 900 total (pcrec compiles + gcc links; a spliced/unspliced pair = 4: two pcrec, two gcc). State
  each matrix's PRODUCT next to the cap before you run it.

## Subject (frozen)
- The design: docs/design/dfa_engine/flipcand_design.md rev 2.3 (PROPOSED), commit e8d5105b6 (branch lane/fliprev2;
  its later commits add only the lane report, a summary line and a history line). READ IT FROM THE COPY:
  $N/R/subject/flipcand_design_rev2.3.md . Do not read the branch.
- The LAST REVIEWED revision is rev 2.2 (e1984d35f, review r248): $N/R/subject/flipcand_design_rev2.2.md . THE DIFF
  rev 2.2 -> rev 2.3 (the document only, 936 lines): $N/R/subject/rev2.2_to_rev2.3.diff . Scope by it.
- Your sections of the subject (rev 2.3 line numbers):
  * H1 THE ENTRIES / THE POSITIONS AN ENTRY STANDS FOR / "HOW LC FINDS P(e) WITHOUT THE WALK" (with THE EMPTY
    CLAUSE, l.173) / THE ALIGNMENTS: l.142-197.
  * THE PLACEMENT RULE: l.198-225. WHERE A MAP ENDS: l.227-251. THE FACT / NEGATIVE LOOKBEHIND / EXACTNESS / THE
    SUPERSET P(e) CAN DEMOTE / THE BOUNDS: l.252-300+.
  * Unit 2d's restore-arm overrides, "HOW THE RUN WALK READS IT": l.357-377 (F7 (B) and the second override under
    `restore=zero`), plus l.955-990 (gate, witnesses, anchors).
  * THE LOOKBEHIND DESCRIPTIONS AND RM-7 (l.313-452); in it (2) THE FACT: INPUTS / OUTPUT (PLACEMENT,
    DESCRIPTION) / THE LISTING VALUE / ONE WALK: l.378-430. Fixture values: ~l.1020-1045. Answer-risk tests and sabotage rows: l.1111-1236.
  * Answer witnesses, the REV 2.3 table: l.1425-1462 (the lane's own splices; its tools live in a DENIED dir, so
    re-derive, do not trust).
- Previous round: r248's review $N/R/prev/2026-12-18-r248-fliprev-design.md (its "Findings" F1-F5, F7, F12, F17 and
  "Manager's ruling") and its critic texts $N/R/prev/r248_critics/ (sound.md holds the F1-F5 witnesses and pools).
- Rulings FROZEN copies: $N/R/subject/decisions.md and $N/R/subject/plan.md (main @ 60558887e). D168 addendum 5
  (`item-home`) is in force. The accepted arch note (with rev 2.3's R-c addendum): $N/R/subject/flipcand_arch.md .
- MANAGER'S RULINGS IN FORCE (2026-12-18). Review AS IF they hold; a finding against one cites it and argues:
  * r248's dispositions as ruled in its "Manager's ruling" section: F2 home = (i), "placement facts IN THE FACT (the
    fact lists a positive lookbehind only where every match through that alignment asserts it: its own branch path,
    never under a zero-admitting repeat, never under an enclosing negative lookaround)"; F7 = (B); F17 = count per
    WIDTH GROUP; F16 = the limits.def reader list is kept.
  * R-a: the per-kind RULE lives in desc.c, the DERIVATION in a src/facts owner file; desc.c stays a carve-out.
  * R-b: the lookbehind-descriptions fact LANDS IN UNIT 4 with LC; unit 2d is the byte-identical refactor only.
  * ACCEPTED (by message, no record yet): fliprev2's F7 (B) SECOND override under `restore=zero` (the walk's row 1
    keeps `runs.maxw == 0` under a restored arm; witness `xy(?:\b)*zw`), and the placement SPELLING
    (`L<k>@A<i>.<b>=...`, `unplaced:`, `!` = exact) as the lane wrote it. The spelling is not your question; whether
    what it CARRIES is enough for soundness is.
- BUILD TREE (where unit 4 would land): main HEAD 60558887e. src/lib/cli/memfn/src/tests/scripts are byte-identical
  to r248's tree 2f218a41d (coordinator-checked: `git diff --stat 2f218a41d 60558887e -- src cli lib memfn/src tests
  scripts` is empty). A cite that does not hold here is a finding.
- Review tree, BUILT: W=/home/pcrec/projects/pcrec/worktrees/crit-fliprev2-sound (detached at 60558887e).
  Binaries: $W/build/pcrec, $W/build/pcrec-harness. Read code there or by
  `git -C /home/pcrec/projects/pcrec show 60558887e:<path>`.

## Run kit (r248's, reused; coordinator sanity-checked at this tree)
- `$N/kit/pc.sh OUTDIR 'PATTERN' [pcrec flags]` -> OUTDIR/rx.c + OUTDIR/drv (find-all driver: `OUTDIR/drv SUBJFILE
  [OFF]` prints `start end g1start` per match). `--features all` is always passed. Add `--engine=dfa`,
  `--engine=vm`, `-e utf8`, `-fno-long-lookaround-dfa` as needed.
- `$N/kit/relink.sh OUTDIR` rebuilds drv after you edit OUTDIR/rx.c (a SPLICE). Keep an unspliced control beside
  every splice.
- `$N/kit/p2all [-u] [-a] [-o OFF] 'PATTERN' SUBJFILE`: libpcre2 oracle, same output format; `-u` = UTF.
- `$N/kit/cmp.sh SCRATCHDIR 'PATTERN' SUBJFILE OFF [pcrec flags]`: pcrec vs libpcre2 find-all, SAME/DIFF.
- `bash $N/kit/ff.sh 'PATTERN' [flags]`: compact facts (req_byte, K = req_landmark_maxoff, req_whole_run,
  req_pieces, run_pin, RX_REQ_* stamps, engine, prefilter). Full listing: `$W/build/pcrec --features all
  --emit-facts --pattern 'P'` (stdout; no -o). The harness binary takes `--harness=restore=<arm>` (arms:
  src/facts/walk_arms.def) and `--harness=no-ctx-node`.
- `python3 -I $N/kit/splice.py RXDIR "LCSPEC"` splices an LC filter on the PRE site's hits into RXDIR/rx.c (LCSPEC:
  a Python list, element i = the byte set at offset -(i+1), a str of chars or a list of ints; keeps rx.c.orig;
  prints "spliced sites: N"), then `$N/kit/relink.sh RXDIR`.
- r248's soundness drill tools are ALREADY in YOUR dir: $N/sound/tools/ (lc.py: `subjects`, `splice_run(name, pat,
  lc, subjfile, flags, utf)` returns (control summary, spliced summary, splice note); `claim`, cmpdrv.c, lcclaim;
  run1..run10.py are r248's drills, rev 2.2's rules: read before reuse). Import with
  `sys.path.insert(0, '$N/sound/tools')`; never chain `cd`. Their outputs land in $N/sound/w/ . Coordinator sanity:
  `splice_run('x','(?:(?<=ab))?cd',['b','a'],subj,flags=('--engine=vm',))` control 0 diffs, spliced 2,079 diffs.
- LC is relative to the landing entry the artifact's PRE site returns (read it off --emit-facts: RUN position 0 or
  the req byte); the lane's own F17 row was first taken relative to the wrong entry. Check the `Pattern:` header of
  every emitted file you cite; pass patterns in single quotes or via a file (shell quoting ate a `\b` once).
- A model's or script's exit code is not evidence; its printed SUMMARY line is.

## Denylist (never open, never grep into; exclude from every git diff/grep)
docs/dev/lanes/fliprev2_report.md , docs/dev/lanes/fliprev2_deliver.txt , docs/dev/lanes/fliprev2_rulings.md ,
docs/dev/lanes/fliprev_report.md , /var/tmp/pcrec-pcrec/scratch/fliprev2/ , docs/dev/dev_journal.md ,
docs/summary/FRESH.md , docs/dev/wake.md , docs/dev/owner.md , `git log` bodies beyond subject lines, job logs, the
box queue, other worktrees than $W, other round dirs under /var/tmp/pcrec-pcrec/scratch/ (r248's is copied here as
needed), $N/.coord/ . NOT denied: r248's review and critic texts, flipref2_report.md.
git pathspec form: `':!docs/dev/lanes/fliprev*' ':!docs/dev/dev_journal.md' ':!docs/summary/FRESH.md'
':!docs/dev/wake.md' ':!docs/dev/owner.md'`. PLAIN grep -r form: `--exclude='fliprev*' --exclude=dev_journal.md
--exclude=FRESH.md --exclude=wake.md --exclude=owner.md`.
If something denied reaches you anyway, say so in your file and do not use it.

## Guide files
src/facts/CLAUDE.md (+ NOTES.md), docs/spec/facts_listing.md, docs/dev/learnings.md §3, docs/design/CLAUDE.md.
Owner quotes: cite them; no lens re-verifies them this round.

## Output (binding)
- Your findings file ALREADY EXISTS (pre-created): $N/sound/findings.md with headings `## Findings`,
  `## PROBED-AND-HELD`, `## End`. APPEND to it (Edit tool, or a shell append placed under the right heading);
  NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write).
- Append EACH finding the moment you have it, one append per finding, under `## Findings` (above PROBED-AND-HELD).
- Finding shape: id `SOUND-n`; CONFIRMED (repro: pattern, flags, LC spliced, subject, observed vs libpcre2, diff
  count, the unspliced control's count) or SUSPECTED (what would confirm it); severity (answer / speed / size /
  maintenance / doc / design); effort; blast radius; the subject's § and line. State the MINIMUM WITNESS LENGTH your
  pool reached for every "0 diffs" claim. For each finding say which rev 2.3 SENTENCE fails and what sentence would
  hold.
- `## PROBED-AND-HELD`: what you probed that held, with case counts.
- Last: under `## End` write the line `CRITIC COMPLETE sound`.
- Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir $N --deliver $N/sound/deliver.txt sound` and end only
  when it prints `lanecheck: DONE rc=0` (rc=1 is a failure: fix and re-run). deliver.txt and R/ are INPUTS, never
  edited.
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent: the CRITIC COMPLETE line in
  your file is the delivery. If a harness rule refuses your findings-file append, return the findings as your final
  text (marked relayed); do not route around the refusal.
