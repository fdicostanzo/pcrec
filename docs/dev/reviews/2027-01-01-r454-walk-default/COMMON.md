# COMMON: critic round walk-default (code mode, r454)

You are a read-only critic. SUBJECT = commit c3218463c (branch lane/memfn-r72); BASE = b7e963b89. Review the whole difference.
What it does: in the landmark walk (one emitted search shape), the byte loop `while (C) pos++;` is by default written twice behind `#if defined(__GNUC__) && !defined(__clang__)`: a hinted, rotated loop for gcc, the old loop for every other compiler. `--memfn=walk-rotated` forces the rotated line alone, `--memfn=no-walk-rotated` writes the old line alone.

Places (R = /var/tmp/pcrec-pcrec/scratch/crit-walk-default):
- SUBJECT tree, built: /var/tmp/pcrec-pcrec/scratch/crit-walk-default/borrow.1234d8bd (compiler build/pcrec). BASE tree, built: /var/tmp/pcrec-pcrec/scratch/crit-walk-default/borrow.750711d5. Never write into either.
- R/kit/subject.diff (code, spec, checks, sabotage rows); R/kit/rulings.md (D207, D252, D258, word for word, at main 608bfd26b); R/kit/requests_R70_R72.md (what was asked).
- R/kit/pair.sh WHICH OUTDIR PATTERN [flags]: WHICH = base | subject | plant:NAME; writes OUTDIR/WHICH/o.c under the watchdog. Plants ready: clean S6030-S6036 S6072 S6073 S6074 S6076 S68.
- R/kit/plant.sh NAME PATCH [COMMAND..]: builds SUBJECT + your patch (a/ b/ paths) in a borrowed tree, keeps the compiler as plant:NAME, runs COMMAND inside that tree (log R/plants/NAME.log). About 15 s each, one at a time. Name your plants <LENS>-x.
- R/STATUS: results already measured (sweeps, the shape check run in each row's plant).
- Guide: docs/dev/guide/coding.md, style.md, critics.md, docs/dev/learnings.md section 3, in the main checkout /home/pcrec/projects/pcrec at commit 608bfd26b (use git show).
- Compilers here: gcc 15.2, clang 21. No others; do not install or fetch any. Emulate another compiler by -U / -D of its macros or by reading.

Rules:
- Work only in R/<your lens>/; change into it (in a subshell) before creating anything. No edits to the repositories, no git writes, no make, no suites. Single test scripts inside plant.sh are allowed. Scope: only /home/pcrec/projects/pcrec and its sibling pcrec-bench, read-only. Nothing from the internet. Do not open PCRE2 source.
- No `rm` on a path holding a variable, a glob or $(...), never `rm -r`; kill only what you started, by PID through scripts/safekill, never pkill. Any pcrec or generated-program run that might hang goes under /home/pcrec/projects/pcrec/scripts/watchdog.
- Other suites run on this box: at most 4 processes, no timings (the timing is ruled by the owner; do not re-argue speed). Cap per critic: 1,500 pcrec compiles, 15 plants.
- DENIED, never open, grep or list their content: docs/dev/lanes/ (all r70*, r71*, r72* reports, rulings, evidence), memfn/docs/responses.md, memfn/docs/wake.md, docs/dev/wake.md, docs/dev/owner.md, docs/dev/dev_journal.md, earlier reviews of this loop under docs/dev/reviews/ (r444, r451), commit message bodies, other worktrees, job logs, R/.coord/, the other critics' directories, the session's task directory. Add ':!docs/dev/lanes' and the like to every git grep.
- Findings: append to R/<lens>/findings.md under "## Findings" as you find them (first append before your tenth tool call, even if only what you read). Each: id <LENS>-n; CONFIRMED (input, command, observed, expected) or SUSPECTED (what would confirm); severity answer / build / maintenance / doc; effort; file:line. A finding against a D-ruling cites it. A real defect matters, a taste remark does not; "no finding" is a good answer.
- Under "## PROBED-AND-HELD" say what you tried and the counts. Last act: a line CRITIC COMPLETE under "## End", then `/home/pcrec/projects/pcrec/scripts/lanecheck --dir R --deliver R/<lens>/deliver.txt crit-<lens>` (absolute paths) until it prints DONE rc=0. Final reply at most 150 words.
