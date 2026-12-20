# COMMON brief: critic round r248, topic fliprev-design (DESIGN mode, RE-CHECK of a revised design)

Read this whole file first. Then your own lens question (in your launch prompt).

## Scope mandate (binding)
- You work ONLY in the pcrec repo (/home/pcrec/projects/pcrec) READ-ONLY, pcrec-bench read-only, and the round dir
  R=/var/tmp/pcrec-pcrec/scratch/crit-fliprev-design/ . Your scratch goes ONLY under $R/<your-lens>/ .
- No edits to either repo. Never run `make`. Never `git checkout`/`commit`/`stash`/`worktree` anything. Never cd into
  worktrees/ (a hook blocks it; use absolute paths, `git -C`, or a `( cd X && ... )` subshell). No file anywhere else.
- BOX (hard; the box is shared): another lane's `make test` holds the box lock until about 17:00; the owner holds the
  box from 20:00 to 01:00.
  * NO timing measurements (perf stat, cycle/instruction counts, `time` loops). A speed claim stays SUSPECTED with the
    command that would confirm it.
  * Before 19:50: compile/splice drills allowed, `nice -n 19`, SERIAL (never -j, xargs -P, parallel pools). Never take
    or wait on scripts/boxlock; never queue anything (scripts/boxqueue).
  * From 19:50: STOP every drill and finish your file. A drill you still wanted is written in your file as
    "WAITS FOR 01:00" with its exact command.
  * Any compile of a GENERATED or growth family runs under
    `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- cmd` (never bare timeout).
- Compile budget for the round: 1,200 total. Per lens: sound 800, ready4 150, ready2d 150, fixind 100. A
  spliced/unspliced pair counts 2. State your matrix's PRODUCT next to your cap before running it.

## Subject (frozen)
- The design: docs/design/dfa_engine/flipcand_design.md rev 2.2 (PROPOSED), commit e1984d35f (branch lane/fliprev).
  READ IT FROM THE COPY: $R/R/subject/flipcand_design_rev2.2.md . Do not read the branch.
- The LAST REVIEWED revision is rev 2.1 (c987f63c4; it applied review r244's rulings and was manager-checked, no
  critic round): $R/R/subject/flipcand_design_rev2.1.md . THE DIFF rev 2.1 -> rev 2.2 (the document only):
  $R/R/subject/rev2.1_to_rev2.2.diff . Scope your reading by this diff; the rest of the document is unchanged.
- What changed (from the subject's own STATUS): unit 2d (arch RM-7) is rewritten under the owner's ruling `item-home`
  (D168 addendum 5): the lookaround ITEM stays the run walk's private data in src/facts/req.c; desc.c gains the piece
  description's PER-KIND RULE and the byte alphabet; a NEW E2 fact, the LOOKBEHIND DESCRIPTIONS (each positive
  lookbehind's body width groups, each exact), which LC reads. LC's P(e) for a RUN entry changes from a walk read to a
  fact-derived SUPERSET (H1 "HOW LC FINDS P(e) WITHOUT THE WALK"), claimed SOUND. Plus folds F1-F4 from the build lanes
  (review r246 GENFORM; flipref2 finding C1) and unit STATE lines.
- The trigger of the revision: the 2d build lane's stop, quoted at $R/R/subject/flipref2_report_2d_section.md (a
  requirement source; not denied).
- Previous round: r244 (reviewed rev 2): $R/R/prev/2026-12-15-r244-flipcand-design2.md with its critic texts
  $R/R/prev/r244_critics/ (its "Manager's rulings" at the end bound rev 2.1). Review r246 (code, units 2a/2b; source
  of F1, F2, F4): $R/R/prev/2026-12-18-r246-flipref-code.md . Census report: $R/R/subject/flipcen_report.md .
- The ACCEPTED architecture note: $R/R/subject/flipcand_arch.md (at main 2f218a41d; rev 3 + the manager's alignment
  addendum).
- Rulings FROZEN copies: $R/R/subject/decisions.md and $R/R/subject/plan.md (main @ 2f218a41d). Read rulings ONLY from
  these copies or `git show 2f218a41d:<path>`. D168 addendum 5 is at decisions.md line 9930 (the copy). D212 addenda
  1 and 2 and D191 addenda 1/2 are in force. The [FLIP-LOSSES] row: `grep -n '^\s*- \[FLIP-LOSSES\]'
  $R/R/subject/plan.md`, then its indented lines only.
- MANAGER'S RULINGS IN FORCE (2026-12-18, written AFTER rev 2.2; recorded by message only, quoted verbatim here).
  Review the subject AS IF these hold, and REPORT every sentence of the subject that breaks under them:
  * R-a: "a desc.c producer" in D168 add. 5's ruling text is read as: the per-kind RULE lives in desc.c, the
    DERIVATION in a src/facts owner file; desc.c stays a carve-out in run_facts_checks.sh.
  * R-b: the new lookbehind-descriptions fact LANDS IN UNIT 4 with its first reader LC (D77; the RULING-5 precedent of
    booking an accessor to its first reader), not in 2d. Unit 2d is the byte-identical refactor only (desc.c's
    per-kind rule + byte alphabet, the walk's description writes reading it).
  * R-c: the arch note cited by the design needs an addendum for RM-7's changed site map; the fix lane writes it. Not
    a finding by itself.
- BUILD TREE (where a build lands): main HEAD 2f218a41d. The subject's cites are "at main 458649680"; `git diff --stat
  458649680 2f218a41d` touches only docs/dev/decisions.md and its owners index (coordinator-checked): src, lib, cli,
  memfn, tests and scripts are identical. A cite (file:line, function, anchor, count) that does not hold at
  2f218a41d is a finding. Units 2a/2b are on main (d8f9ea6b9). Unit 2c is NOT on main (lane/flipref2, under review
  r247): do not review 2c's code.
- Review tree, BUILT: W=/home/pcrec/projects/pcrec/worktrees/crit-fliprev-design (detached at 2f218a41d).
  Binaries: $W/build/pcrec, $W/build/pcrec-harness. Read code there or by `git -C /home/pcrec/projects/pcrec show
  2f218a41d:<path>`.

## Evidence re-run (coordinator)
- The subject's C-T7 greps were re-run at 2f218a41d: every count it quotes reproduces (5 item rows in req.c, desc.c
  names no run type, CARVE="src/facts/desc.c" at run_facts_checks.sh:169, 21 PF_FACT rows with xdeny last, 15
  `desc = ` lines, rb_pd_bytes at 1113/1875, the PdCfg at 1875, PCREC_MAX_REQ_PIECES 10 / RUN_SCAN 32, 8
  pcrec_ph_node hits, rb_look_item's reads `b->desc b->head b->runs br->all br->lg br->maxw br->never br->rg`).
  Output: none for you to read; take these as reproduced. A grep's exit code is not evidence; its output is.
- FREEZE NOTE: the subject cites the lane report's "Sites and anchors" (docs/dev/lanes/fliprev_report.md, DENIED).
  The coordinator ran the anchor map itself: $R/kit/anchor_map_2d.tsv (every sabotage row anchored in the req.c
  description-writing functions, the item functions, desc.c's pcrec_ph_node/pd_cat/pd_pow/pd_tail_head, facts.c's
  pf_derive / pf_derive_req_walk; columns: row, ?, file, count, line, enclosing function).

## Run kit ($R/kit/)
- `$R/kit/pc.sh OUTDIR 'PATTERN' [pcrec flags]` -> OUTDIR/rx.c + OUTDIR/drv (find-all driver: `OUTDIR/drv SUBJFILE
  [OFF]` prints `start end g1start` per match). `--features all` is always passed. Add `--engine=dfa`, `--engine=vm`,
  `-e utf8`, `-fno-long-lookaround-dfa` (the deny arm) as needed.
- `$R/kit/relink.sh OUTDIR` rebuilds drv after you edit OUTDIR/rx.c (a SPLICE). Keep an unspliced control beside every
  splice.
- `$R/kit/p2all [-u] [-a] [-o OFF] 'PATTERN' SUBJFILE`: libpcre2 oracle, same output format; `-a` = one ANCHORED
  attempt at every start >= OFF; `-u` = UTF.
- `$R/kit/cmp.sh SCRATCHDIR 'PATTERN' SUBJFILE OFF [pcrec flags]`: pcrec vs libpcre2 find-all, SAME/DIFF.
- `bash $R/kit/ff.sh 'PATTERN' [flags]`: compact facts (req_byte, req_landmark_maxoff = K, req_whole_run, req_pieces,
  run_pin, RX_REQ_* stamps, engine, prefilter). Full listing: `$W/build/pcrec --features all --emit-facts --pattern
  'P'` (stdout; it takes no -o; without `--features all` a lookbehind is refused). The harness binary takes
  `--harness=restore=<arm>` (arms: src/facts/walk_arms.def) and `--harness=no-ctx-node`.
- `python3 -I $R/kit/splice.py RXDIR "LCSPEC"` splices an LC filter on the PRE site's hits into RXDIR/rx.c (LCSPEC: a
  Python list, element i = the byte set at offset -(i+1), a str of chars or a list of ints; keeps rx.c.orig; prints
  "spliced sites: N"), then `$R/kit/relink.sh RXDIR`. Coordinator-checked at this tree: `(?<=ab)d|xd` on "xdabdcxd"
  unspliced SAME vs libpcre2; spliced ['b','a'] drops "0 2" and "6 8" (a wrong LC reds).
- $R/kit/r244_sound_tools/: r244's soundness drill drivers (lc.py, run*.py, lcclaim.c, cmpdrv.c), path-repointed.
  They encode REV 2's rule, not rev 2.2's: COPY them into $R/<lens>/tools, fix their `S` path and any `S + '/tools/'`
  join there, and read them before reuse. Never edit in place.
- Pass patterns in single quotes or via a file; check the `Pattern:` header of every emitted file you cite.

## Denylist (never open, never grep into; exclude from every git diff/grep)
docs/dev/lanes/fliprev_report.md , docs/dev/lanes/fliprev_deliver.txt , docs/dev/lanes/fliprev_rulings.md ,
/var/tmp/pcrec-pcrec/scratch/fliprev/ , docs/dev/dev_journal.md , docs/summary/FRESH.md , docs/dev/wake.md ,
docs/dev/owner.md , `git log` bodies beyond subject lines, job logs, the box queue, other worktrees than $W, other
round dirs under /var/tmp/pcrec-pcrec/scratch/ (crit-flipref2-code is r247, live), $R/.coord/ , other critics' dirs
under $R. NOT denied: the r244/r246 texts and the flipref2 2d section copied into $R/R/.
git pathspec form: `':!docs/dev/lanes/fliprev*' ':!docs/dev/dev_journal.md' ':!docs/summary/FRESH.md'
':!docs/dev/wake.md' ':!docs/dev/owner.md'`.
PLAIN grep -r form: `--exclude='fliprev_*' --exclude=dev_journal.md --exclude=FRESH.md --exclude=wake.md
--exclude=owner.md`.
If something denied reaches you anyway, say so in your file and do not use it.

## Guide files to review against
docs/dev/guide/README.md, coding.md, architecture.md (goals, tiers, register), critics.md; docs/design/CLAUDE.md
(standing questions); docs/dev/learnings.md §3 (checks); src/facts/CLAUDE.md (+ its NOTES.md: HAND RE-SPELLING,
carve-outs); docs/spec/facts_listing.md.

## Owner quotes
The FIXIND lens alone verifies owner quotes word for word against the frozen decisions.md copy; the others cite them.

## Output (binding)
- Your findings file ALREADY EXISTS (pre-created): $R/<lens>/findings.md with headings `## Findings`,
  `## PROBED-AND-HELD`, `## End`. APPEND to it (Edit tool, or a shell heredoc append under the right heading); NEVER
  overwrite it with Write (the harness refuses a subagent's whole-file Write).
- Append EACH finding the moment you have it, one append per finding, under `## Findings` (above PROBED-AND-HELD).
- Finding shape: id `<LENS>-n` (SOUND, FIXIND, READY2D, READY4); CONFIRMED (with a repro: input, command, observed vs
  expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc / design);
  effort; blast radius; the design's § (section heading) or file:line at 2f218a41d. A finding against a ruled D-row
  or a manager ruling R-a/R-b/R-c cites it and argues, or is dropped. State the MINIMUM WITNESS LENGTH your pool
  reached for any "no wrong answer" claim.
- Your deliver.txt and the subject copies are INPUTS, never edited.
- `## PROBED-AND-HELD`: what you probed that held, with case counts.
- Last: under `## End` write the line `CRITIC COMPLETE <lens>`.
- Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir $R --deliver $R/<lens>/deliver.txt <lens>` and end
  only when it prints `lanecheck: DONE rc=0` (rc=1 is a failure: fix and re-run).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent: the CRITIC COMPLETE line in your
  file is the delivery. If a harness rule refuses your findings-file append, return the findings as your final text
  (marked relayed); do not route around the refusal.
