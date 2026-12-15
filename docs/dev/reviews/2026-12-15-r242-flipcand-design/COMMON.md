# COMMON brief: critic round r242, topic flipcand (DESIGN mode)

Read this whole file first. Then your own lens question (in your launch prompt).

## Scope mandate (binding)
- You work ONLY in the pcrec repo (/home/pcrec/projects/pcrec) READ-ONLY, pcrec-bench read-only, and the round dir
  R=/var/tmp/pcrec-pcrec/scratch/crit-flipcand-design/ . Your scratch goes ONLY under $R/<your-lens>/ .
- No edits to either repo. Never run `make`. Never `git checkout`/`commit`/`stash` anything. Never cd into worktrees/
  (a hook blocks it; use absolute paths or `git -C`). No file anywhere else on the machine.
- BOX: the owner holds the box 20:00-01:00 tonight and a bench TIMING window runs then. NO timing measurements
  (perf stat, instruction or cycle counts, `time` loops) at all in this round: a speed claim stays SUSPECTED with the
  command that would confirm it. Compile sweeps: `nice -n 19`, serial (never -j / xargs -P), and after 20:00 at most
  ~150 further compiles per critic. Any compile of a GENERATED or growth family runs under
  `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- cmd` (never bare timeout).
- Compile budget for the round: 1,500 total. Per lens: sound 600, ready 250, estate 400, ruling 50, meas 200.
  A BASE/SUBJECT pair counts 2. State your matrix's product before running it.

## Subject (frozen)
- The design: docs/design/dfa_engine/flipcand_design.md rev 1 (PROPOSED) at commit 9a46a5f24 (branch lane/flipdes1).
  READ IT FROM THE COPY: $R/R/subject/flipcand_design.md .
- The ACCEPTED architecture note it must stay inside: $R/R/subject/flipcand_arch.md (flipcand_arch.md rev 3, reviews
  r235/r237). A design that leaves the note's site map (S1-S29), skips a first unit, or contradicts an H-item without
  saying so is a finding.
- Client design (the kit's): $R/R/subject/spans_arch.md (spans_arch.md rev 3, ACCEPTED by the kit, d4bf8bb0a on
  origin/lane/memfn-spans).
- Evidence inputs (not denied): $R/R/subject/flipspike_report.md, $R/R/subject/fliploss1_report.md, and their
  evidence dirs read-only in the repo: docs/dev/lanes/flipspike_evidence/, docs/dev/lanes/fliploss1_evidence/,
  docs/dev/lanes/fliparch_evidence/ (pop_at_T.tsv, also copied to $R/R/evidence/).
- Rulings FROZEN copies: $R/R/subject/decisions.md and $R/R/subject/plan.md (main @ 5db3bfe8b). Read rulings ONLY from
  these copies or `git show 5db3bfe8b:<path>`, never the live tree. D211 is the last entry of decisions.md. The owner's
  2026-12-15 rulings are on the [FLIP-LOSSES] plan row: `grep -n '^\s*- \[FLIP-LOSSES\]' $R/R/subject/plan.md` then
  its indented `ruling:` lines. The RULING lens alone verifies owner quotes word for word; others cite them.
- BUILD TREE (where a build would land): main HEAD 5db3bfe8b. The design's own T is 921f1eac6; the code is identical
  (`git diff --stat 921f1eac6 5db3bfe8b -- src lib cli memfn tests scripts` is EMPTY, coordinator-checked). A cite
  (file:line, function, anchor) that does not hold at 5db3bfe8b is a finding.
- Review tree, BUILT: W=/home/pcrec/projects/pcrec/worktrees/crit-flipcand-design (detached at 5db3bfe8b; denylisted
  files removed). Binaries: $W/build/pcrec, $W/build/pcrec-harness. Read code there or by `git show 5db3bfe8b:path`.

## Run kit ($R/kit/)
- `$R/kit/pc.sh OUTDIR 'PATTERN' [pcrec flags]` -> OUTDIR/rx.c + OUTDIR/drv (find-all driver: `OUTDIR/drv SUBJFILE [OFF]`
  prints `start end g1start` per match). `--features all` is always passed. Add e.g. `--engine=dfa`, `--engine=vm`,
  `-e utf8`, `-fno-long-lookaround-dfa` (the deny arm).
- `$R/kit/relink.sh OUTDIR` rebuilds drv after you HAND-EDIT OUTDIR/rx.c (a SPLICE of the design's rule into the
  real emitted artifact). Keep an unspliced control beside every splice.
- `$R/kit/p2all [-u] [-a] [-o OFF] 'PATTERN' SUBJFILE`: libpcre2 10.46 oracle; same output format; `-a` = one ANCHORED
  attempt at every start x >= OFF; `-u` = UTF. Put a capture around the landmark (`(?<=ab)c?(d)`) to read the
  landmark's P-occurrence as g1start.
- `$R/kit/cmp.sh SCRATCHDIR 'PATTERN' SUBJFILE OFF [pcrec flags]`: pcrec vs libpcre2 find-all, prints SAME/DIFF.
- Facts: `$W/build/pcrec --features all --emit-facts --pattern 'P'` (stdout, takes no -o).
- `$R/kit/anchor_map.tsv`: sabotage rows anchored inside the functions the design moves or splits
  (req_pres_spans, unanch_start, pick_skip_states, stay_set, reseed_cell_accepts, dfa_form_derive, emit_scan_loop,
  dir_fwd_skip, dir_rev_skip, emit_stay_table), from `scripts/anchor_map.py --tree $W`.
- The 555-pattern flip population's emitted artifacts at T (code-identical): /var/tmp/pcrec-pcrec/scratch/fliparch2/ek/
  (*.c/*.h; READ ONLY). The design's C-T5 script: $R/R/evidence/seedcensus.py (coordinator re-ran it: reproduces the
  design's C-T5 line exactly; .coord is not yours). C-T1's parser: $R/R/evidence/stay.py.
- Restart theory model: docs/design/checkers/checkers_model/restart/ (rscheck.py, rsoracle.c) and
  docs/design/checkers/checkers_model/restart_theory.md. If you run rscheck, run it with outputs under $R/<lens>/.
- Pass patterns in single quotes or via a file; check the `Pattern:` header of every emitted file you cite.
- A model's or script's EXIT CODE is not evidence; its last line / printed verdict is.

## Denylist (never open, never grep into; exclude from every git diff/grep)
docs/dev/lanes/flipdes1* , docs/dev/lanes/flipdesign* , docs/dev/dev_journal.md , docs/summary/FRESH.md ,
docs/dev/wake.md , docs/dev/owner.md , review files on this subject (none exist for the design), `git log` bodies
beyond subject lines, job logs, other worktrees than $W, the box queue, $R/.coord/ , other critics' dirs under $R,
and /var/tmp/pcrec-pcrec/scratch/flipdesign/ , /var/tmp/pcrec-pcrec/scratch/flipdes1/ (the design lanes' scratch;
the two scripts you need are copied to $R/R/evidence/).
git pathspec form: `':!docs/dev/lanes/flipdes1*' ':!docs/dev/lanes/flipdesign*' ':!docs/dev/dev_journal.md'
':!docs/summary/FRESH.md' ':!docs/dev/wake.md' ':!docs/dev/owner.md'`. PLAIN grep -r form: `--exclude='flipdes1*'
--exclude='flipdesign*' --exclude=dev_journal.md --exclude=FRESH.md --exclude=wake.md --exclude=owner.md`.
If something denied reaches you anyway, say so in your file and do not use it.

## Guide files to review against
docs/dev/guide/README.md, coding.md, architecture.md (goals, tiers, register), critics.md; docs/design/CLAUDE.md
(standing questions); docs/dev/learnings.md §3 (checks). The design cites D-rows; read them in the frozen copy.

## Output (binding)
- Your findings file ALREADY EXISTS (pre-created by the coordinator): $R/<lens>/findings.md with headings
  `## Findings`, `## PROBED-AND-HELD`, `## End`. APPEND to it (Edit tool, or a shell `>>`/heredoc append); NEVER
  overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty).
- Append EACH finding the moment you have it, one append per finding, under `## Findings` (above PROBED-AND-HELD).
- Finding shape: id `<LENS>-n` (SOUND, READY, ESTATE, RULING, MEAS); CONFIRMED (with a repro: input, command,
  observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc /
  design); effort; blast radius; the design's § (section heading) or file:line at 5db3bfe8b. A finding against a
  ruled D-row cites the row and argues, or is dropped. State the MINIMUM WITNESS LENGTH your pool reached for any
  "no wrong answer found" claim.
- `## PROBED-AND-HELD`: what you probed that held, with case counts.
- Last: under `## End` write the line `CRITIC COMPLETE <lens>`.
- Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir $R --deliver $R/<lens>/deliver.txt <lens>` and end
  only when it prints `lanecheck: DONE rc=0` (rc=1 is a failure: fix and re-run). Your deliver.txt is an INPUT,
  never edit it.
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the
  CRITIC COMPLETE line in your file is the delivery. If a harness rule refuses your findings-file append, return
  the findings as your final text (marked relayed); do not route around the refusal.
