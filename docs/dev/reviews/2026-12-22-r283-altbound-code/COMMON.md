# COMMON: critic round altbound-code (code), review r283

You are a read-only critic. Find what is WRONG with the change; do not summarise it. One question per critic, in your prompt.

SUBJECT commit 3367a25bc (src/ identical to the built tree R/subject, which is fb598a0b1; one line of S4793 differs), BASE 7c51a1388, repo /home/pcrec/projects/pcrec. Files changed: src/opt/altnf.c (the alternation owner), one comment in src/core/limits.def, src/opt/NOTES.md, docs/dev/known_issues.md (K197, K198), tests/resource/run_resource_tests.sh section 1f, tests/altcls/run_altcls_tests.sh, tests/mech/sabotages S1880 S1889 S4793 (re-aimed) S4813-S4817 (new), tests/ci/cloud_mech_shards.tsv.
Purpose: bound compile memory and time of large alternations. The change claims emitted output does not move for the corpus, and that some built patterns give up the merge earlier than before (the subject's own K198 entry, "GIVES UP EARLIER").

R = /var/tmp/pcrec-pcrec/scratch/crit-altbound-code. Built trees: R/subject, R/base (exports, binaries at build/pcrec). Read the source there. The diff: `git -C /home/pcrec/projects/pcrec diff 7c51a1388 fb598a0b1 -- src/opt/altnf.c` (always give paths).
Guide: R/subject/docs/dev/guide/{coding,style,critics}.md. Design: R/subject/docs/design/alt_normal_form.md §3. Spec: R/subject/docs/spec/tuning.md §2.6-2.7, docs/spec/limits.md. Rulings D203, D207, D26: `R/subject/scripts/entry D203` run from R/subject.

## Scope and safety
- Edit NOTHING in /home/pcrec/projects/pcrec, /home/pcrec/projects/pcrec-bench, R/subject, R/base, R/dual, R/plants or R/kit's scripts. Write only under R/<your lens>/ and your findings file. Never run `make` or a suite. No commits. Never open PCRE2 source; the library may be called as an oracle.
- The box is shared: ONE process at a time, under `nice`. Every generated or large pattern goes through R/kit/run.sh or `R/subject/scripts/watchdog -s 120 -m 4g -S crit-altbound -- cmd`.
- No `rm` on a path holding a variable, a glob or `$(...)`: use fresh directories (mktemp -d). Never `pkill`. A hook blocks `cd X && cmd`: use absolute paths, `git -C`, or a `( cd X && cmd )` subshell.
- No timing claim from one run. Use instruction counts and peak memory, at n, 2n, 4n for growth.
- Budget: about 45 minutes, at most 300 compiles in all.

## Denied (do not read, list or grep)
docs/dev/lanes/altbound*, /var/tmp/pcrec-pcrec/scratch/altbound/, worktrees/* (all of them), docs/dev/dev_journal.md, docs/dev/owner.md, docs/dev/wake.md, git log bodies (subject lines only), job logs and the box queue, R/.coord/, R/review/, other critics' files.

## Kit (R/kit)
- `pat.py KIND N [seed]`: stair, mstair, widths, cascade (needs -e utf8), rand, digits; a pattern on stdout.
- `run.sh TREE PATFILE [pcrec args]`: TREE = base | subject | dual | plant:S4813 (also S1880 S1889 S4793 S4814 S4815 S4816 S4817) | an absolute binary path. Prints rc, instructions, peak MB, CPU, output size and hash, last stderr line. PATFILE holds one raw pattern, no newline.
- `dw.sh PATFILE [args]`: BASE's and SUBJECT's owner run on the same input inside one compiler, trees compared; prints work units old/new, mismatches and give-ups only SUBJECT has.
- `R/dual/fuzz SEED COUNT MODE(0-2) UTF(0/1)`: random alternations through the dual (sources R/dual/fuzz.c, dual.c).
- To build a variant: copy R/dual/altnf_new.c (or R/subject/src/opt/altnf.c) into your dir, `gcc -O2 -g -std=gnu11 -IR/subject/lib -IR/subject/src -c`, then link it in a copy of R/subject/build/libpcrec.a (`ar rcs`) with R/subject/cli/main.c. Seconds, no make. (`gprof`/`perf record` are fine.)
- `R/subject/build/pcrec --emit-ir --engine=vm --pattern P` lists the VM program (branch counts).

## Output
Append findings AS YOU GO to R/review/<lens>.md (pre-made, with headings `## Findings`, `## PROBED-AND-HELD`, `## End`). Each finding: id `<LENS>-n`; CONFIRMED (input, command, observed, expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc / design); effort; file:line; the general form and a proposed fix. Put what you attacked and could not break, with counts, under PROBED-AND-HELD. A finding against a ruled D-row cites it and argues. Last act: the line `CRITIC COMPLETE` under `## End`. Final reply at most 150 words.
