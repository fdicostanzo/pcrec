# COMMON brief: critic round r244, topic flipcand-design2 (DESIGN mode, RE-CHECK; the last check before the BUILD GO)

Read this whole file first. Then your own lens question (in your launch prompt).

## Scope mandate (binding)
- You work ONLY in the pcrec repo (/home/pcrec/projects/pcrec) READ-ONLY, pcrec-bench read-only, and the round dir
  R=/var/tmp/pcrec-pcrec/scratch/crit-flipcand-design2/ . Your scratch goes ONLY under $R/<your-lens>/ .
- No edits to either repo. Never run `make`. Never `git checkout`/`commit`/`stash` anything. Never cd into worktrees/
  (a hook blocks it; use absolute paths, `git -C`, or a `( cd X && ... )` subshell). No file anywhere else.
- BOX (hard): the owner holds the box from 20:00 to 01:00 tonight and a bench TIMING window runs then.
  * NO timing measurements at all in this round (perf stat, instruction/cycle counts, `time` loops). A speed claim
    stays SUSPECTED with the command that would confirm it.
  * Before 19:55: compile/splice drills allowed, `nice -n 19`, serial (never -j / xargs -P / parallel pools).
  * From 19:55: STOP every drill. Only single small compiles and single-subject runs (`nice -n 19`), at most ~30 more
    per critic. A drill you still wanted (more than a few hundred compiles or exhaustive subject sweeps) is written
    in your file as "WAITS FOR 01:00" with its exact command, never run in the window.
  * Any compile of a GENERATED or growth family runs under
    `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- cmd` (never bare timeout).
- Compile budget for the round: 1,050 total. Per lens: sound 700, ready 300, ruling 50. A spliced/unspliced pair
  counts 2. State your matrix's product before running it.

## Subject (frozen)
- The design: docs/design/dfa_engine/flipcand_design.md rev 2 (PROPOSED) at commit db8055fe8 (branch lane/flipdes2).
  READ IT FROM THE COPY: $R/R/subject/flipcand_design.md . The rev 1 -> rev 2 diff of the document alone:
  $R/R/subject/rev1_to_rev2.diff (rev 1 = 9a46a5f24, reviewed by r242).
- The previous round r242: $R/R/prev/2026-12-15-r242-flipcand-design.md (findings F1-F19, smaller items, and the
  MANAGER'S RULINGS at its end: the ruled dispositions are binding on rev 2), and its critic texts
  $R/R/prev/r242_critics/*.md (sound, ready, estate, ruling, meas, COMMON, process).
- RE-CHECK DUTY (every lens): your file carries a section `## r242 status` with ONE line per r242 id in your scope
  (listed in your launch prompt): `F<n>: FIXED | PARTLY | OPEN - <one line, with the rev 2 § that fixes it>`.
  A fix that ADDS a read, a row, a check or a field is traced in today's code (fix-induced).
- The ACCEPTED architecture note: $R/R/subject/flipcand_arch.md (rev 3, r235/r237). Client (the kit's):
  $R/R/subject/spans_arch_d4bf8bb0a.md (spans_arch.md rev 3, d4bf8bb0a on origin/lane/memfn-spans; unchanged since
  r242).
- Rulings FROZEN copies: $R/R/subject/decisions.md and $R/R/subject/plan.md (main @ 8d086dcd2). Read rulings ONLY from
  these copies or `git show 8d086dcd2:<path>`. D211 and D212 are the last entries (D212 = the owner's 2026-12-15 flip
  rulings as addenda to D186 and D161 add. 16). The [FLIP-LOSSES] row: `grep -n '^\s*- \[FLIP-LOSSES\]'
  $R/R/subject/plan.md`, then its indented lines. The RULING lens alone verifies owner quotes word for word.
- BUILD TREE (where a build would land): main HEAD 8d086dcd2. The design's T is 921f1eac6; `git diff --stat 921f1eac6
  8d086dcd2 -- src lib cli memfn tests scripts` is EMPTY (coordinator-checked): code-identical. A cite (file:line,
  function, anchor) that does not hold at 8d086dcd2 is a finding.
- Review tree, BUILT: W=/home/pcrec/projects/pcrec/worktrees/crit-flipcand-design2 (detached at 8d086dcd2; denylisted
  files removed). Binaries: $W/build/pcrec, $W/build/pcrec-harness.

## Run kit ($R/kit/ and $R/R/prev/)
- `$R/kit/pc.sh OUTDIR 'PATTERN' [pcrec flags]` -> OUTDIR/rx.c + OUTDIR/drv (find-all driver: `OUTDIR/drv SUBJFILE [OFF]`
  prints `start end g1start` per match). `--features all` is always passed. Add `--engine=dfa`, `--engine=vm`,
  `-e utf8`, `-fno-long-lookaround-dfa` (the deny arm) as needed. `(?i)` in the pattern for case-insensitive.
- `$R/kit/relink.sh OUTDIR` rebuilds drv after you edit OUTDIR/rx.c (a SPLICE). Keep an unspliced control beside every
  splice.
- `$R/kit/p2all [-u] [-a] [-o OFF] 'PATTERN' SUBJFILE`: libpcre2 10.46 oracle, same output format; `-a` = one ANCHORED
  attempt at every start >= OFF; `-u` = UTF (use it with `-e utf8`).
- `$R/kit/cmp.sh SCRATCHDIR 'PATTERN' SUBJFILE OFF [pcrec flags]`: pcrec vs libpcre2 find-all, SAME/DIFF.
- `bash $R/R/prev/ff.sh 'PATTERN' [flags]`: compact facts (req_byte, req_landmark_maxoff = K, req_whole_run,
  req_pieces, RX_REQ_* stamps, engine, prefilter). Full listing: `$W/build/pcrec --features all --emit-facts --pattern
  'P'` (stdout, takes no -o; without `--features all` a lookbehind is refused).
- r242's SOUNDNESS tools (the r242 critic's, repointed here; NOT the rev 2 author's): `python3 -I $R/R/prev/splice.py
  RXDIR "LCSPEC"` splices an LC filter on the PRE site's hits into RXDIR/rx.c (LCSPEC: a Python list, element i =
  the byte set at offset -(i+1), as a str of chars or a list of ints; keeps rx.c.orig; prints "spliced sites: N"),
  then `$R/kit/relink.sh RXDIR`. Coordinator-checked: `(?<=ab)d|xd` spliced ['bx'] SAME, ['b','a'] DIFF on "xdabdcxd".
  $R/R/prev/sound_tools/ (lc.py, runa*.py, runb*.py, twin.py, cmpdrv.c, lcclaim.c): r242's drill drivers; read them
  before reuse, they may hardcode r242's paths or rule. Copy, never edit in place.
- `$R/kit/anchor_map_rev2.tsv`: sabotage rows anchored inside the functions rev 2 moves (req.c's item functions for
  arch RM-7, req_pres_spans, req_landmark_k, pick_skip_states, cand_from_escapes, unanch_start, dfa_form_derive);
  `$R/kit/anchor_map.tsv` is r242's (still valid: no code change).
- The 555-pattern population's artifacts at T: /var/tmp/pcrec-pcrec/scratch/fliparch2/ek/ (READ ONLY);
  docs/dev/lanes/fliparch_evidence/pop_at_T.tsv.
- Restart model: docs/design/checkers/checkers_model/restart/ (rscheck.py, rsoracle.c) and restart_theory.md; outputs
  under $R/<lens>/ only.
- Pass patterns in single quotes or via a file; check the `Pattern:` header of every emitted file you cite.
- A script's EXIT CODE is not evidence; its last line / printed verdict is.

## FREEZE NOTE (evidence)
The design's own drill (its "Answer witnesses" table, 17 arms, `$PCREC_TMPDIR/scratch/flipdes2/drill.py`) and its
C-T5/C-T6 scripts live in the author's scratch, which is DENIED to this round. Nobody re-ran them. Critics re-derive:
build your own splices from the design TEXT with the kit above.

## Denylist (never open, never grep into; exclude from every git diff/grep)
docs/dev/lanes/flipdes1* , docs/dev/lanes/flipdes2* , docs/dev/lanes/flipdesign* , docs/dev/dev_journal.md ,
docs/summary/FRESH.md , docs/dev/wake.md , docs/dev/owner.md , `git log` bodies beyond subject lines, job logs, other
worktrees than $W, the box queue, $R/.coord/ , other critics' dirs under $R, and the design lanes' scratch
/var/tmp/pcrec-pcrec/scratch/flipdes2/ , /var/tmp/pcrec-pcrec/scratch/flipdes1/ , /var/tmp/pcrec-pcrec/scratch/flipdesign/.
NOT denied: r242's review and critic texts (copied into $R/R/prev/).
git pathspec form: `':!docs/dev/lanes/flipdes1*' ':!docs/dev/lanes/flipdes2*' ':!docs/dev/lanes/flipdesign*'
':!docs/dev/dev_journal.md' ':!docs/summary/FRESH.md' ':!docs/dev/wake.md' ':!docs/dev/owner.md'`.
PLAIN grep -r form: `--exclude='flipdes1*' --exclude='flipdes2*' --exclude='flipdesign*' --exclude=dev_journal.md
--exclude=FRESH.md --exclude=wake.md --exclude=owner.md`.
If something denied reaches you anyway, say so in your file and do not use it.

## Guide files to review against
docs/dev/guide/README.md, coding.md, architecture.md (goals, tiers, register), critics.md; docs/design/CLAUDE.md
(standing questions); docs/dev/learnings.md §3 (checks).

## Output (binding)
- Your findings file ALREADY EXISTS (pre-created): $R/<lens>/findings.md with headings `## r242 status`,
  `## Findings`, `## PROBED-AND-HELD`, `## End`. APPEND to it (Edit tool, or a shell heredoc append under the right
  heading); NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write).
- Append EACH finding the moment you have it, one append per finding, under `## Findings` (above PROBED-AND-HELD).
- Finding shape: id `<LENS>-n` (SOUND, READY, RULING); CONFIRMED (with a repro: input, command, observed vs expected)
  or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast
  radius; the design's § (section heading) or file:line at 8d086dcd2. A finding against a ruled D-row cites the row
  and argues, or is dropped. State the MINIMUM WITNESS LENGTH your pool reached for any "no wrong answer" claim.
- Your deliver.txt and the subject copies are INPUTS, never edited.
- `## PROBED-AND-HELD`: what you probed that held, with case counts.
- Last: under `## End` write the line `CRITIC COMPLETE <lens>`.
- Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir $R --deliver $R/<lens>/deliver.txt <lens>` and end
  only when it prints `lanecheck: DONE rc=0` (rc=1 is a failure: fix and re-run).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent: the CRITIC COMPLETE line in your
  file is the delivery. If a harness rule refuses your findings-file append, return the findings as your final text
  (marked relayed); do not route around the refusal.
