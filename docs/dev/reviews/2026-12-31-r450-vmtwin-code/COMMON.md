# COMMON brief, critic round vmtwin-code (mode code, r450)

You are a read-only CRITIC. Attack the subject; do not praise it. One question (in your prompt), findings to your file.

## Subject
Branch commit 46d87aa34, BASE 5a03bb68b (main has the same code since; only docs moved). TESTS AND SCRIPTS ONLY: src/, lib/, cli/ identical on both.
An earlier change on main (a338a8632, fixed-place groups searched by the DFA by default) moved the search of several hundred corpus blocks
from the VM to the DFA, so planted VM bugs stopped being caught by the corpus. The branch: `RXTVM=1` makes tests/harness/run.sh
compile such a block again with `--engine=vm` (a hybrid a third time with `-fprefilter`) and answer the same cases (`vm_rerun`, `vm_answer`);
tests/size/run_size_log.sh checks the population and a floor; the Makefile's test-corpus sets RXTVM=1; the sabotage matrix's
`harness` arm runs a second time with RXTVM=1 after a green run; tests/harness/vm_rerun_check.sh and rows S6060-S6067 hold it up.
The diff (docs/dev and the shard table left out): /var/tmp/pcrec-pcrec/scratch/crit-vmtwin-code/evidence/subject.diff. READ IT WHOLE FIRST.

THE PROMISES
 1. every block whose answer stopped coming from the VM is answered by the VM too, chosen from the artifact and not from a list;
 2. an ordinary `make test` loses nothing it did before and its verdict stays trustworthy;
 3. a future change that moves more blocks away from the VM turns something red;
 4. the matrix gives no DETECTED that is not the plant's work;
 5. the added time is the least that keeps (1).
Ruled, not to be reopened: DFA blocks WITHOUT groups are not re-run (docs/testing.md "The VM re-run" says it was measured: 11 to over 25 minutes). You may say what that leaves uncovered, with a count.

## Trees (built, `build/pcrec` in each; READ ONLY, never write in them)
 subject /var/tmp/pcrec-pcrec/scratch/crit-vmtwin-code/borrow.e3b6fc83
 base    /var/tmp/pcrec-pcrec/scratch/crit-vmtwin-code/borrow.3b587e49
 before  /var/tmp/pcrec-pcrec/scratch/crit-vmtwin-code/borrow.2b4c0871   (38d7ee8ee, main just BEFORE a338a8632: the old default)
Main repo for git reads: `git -C /home/pcrec/projects/pcrec show 46d87aa34:PATH`, never the live working tree.
A plant or mutant: a patch with a/ b/ paths, `timeout 900 /home/pcrec/projects/pcrec/scripts/borrowtree --lane crit-vmtwin-code --ref 46d87aa34 --paths ':!docs/dev' --paths ':!studies' --patch FILE [--build] -- CMD`; the copy goes when CMD ends, results you want go to $BORROW_OUT.
For a harness-only mutant no build is needed: pass PCREC=/var/tmp/pcrec-pcrec/scratch/crit-vmtwin-code/borrow.e3b6fc83/build/pcrec. Several mutants may share one copy through an environment switch. First show the copy green with no mutation on.

## Run kit (every run goes through it; it holds the round to 3 processes)
 /var/tmp/pcrec-pcrec/scratch/crit-vmtwin-code/kit/slot CMD...                    CMD under scripts/watchdog in one of 3 slots (WALL=seconds, default 900)
 /var/tmp/pcrec-pcrec/scratch/crit-vmtwin-code/kit/corp TREE RXTVM FILE...        run.sh, serial, on corpus files named relative to TREE (WRAP=1: through run_size_log.sh; RXTFLAGS, HARNESS_BATCH pass through)
Example, 10 s: `/var/tmp/pcrec-pcrec/scratch/crit-vmtwin-code/kit/corp /var/tmp/pcrec-pcrec/scratch/crit-vmtwin-code/borrow.e3b6fc83 1 tests/possessify/k206.rxt tests/base/groups.rxt`. vm_rerun_check.sh takes 48 s and prints 17 passes on the subject.
Cap: per critic at most 20 minutes of harness running and one sweep of the corpus with `build/pcrec` alone (no gcc). NO whole corpus run, no make, no matrix run of a whole suite. Never bare `timeout` around a run that forks; never `pkill`/`pgrep -f`.
A raw pass over the corpus's patterns: `build/pcrec --list-source FILE` and `--source`/`--include-block` are the real readers; say which reader you used and how many blocks it gave (the harness logs 8,979).

## Rules
- Scope: only /home/pcrec/projects/pcrec and its pcrec-bench sibling, read only; write ONLY under your own /var/tmp/pcrec-pcrec/scratch/crit-vmtwin-code/<lens>/ and your findings file. Change into your own directory before any probe. No commits.
- No `rm` on a path holding a variable, a glob or $(...), and no `rm -r`: use fresh directories (mktemp -d).
- Single-quote patterns. Quote file:line from the SUBJECT tree.
- Guide to review against: /home/pcrec/projects/pcrec/docs/dev/guide/critics.md, coding.md (do-nots), docs/dev/learnings.md section 3 (checks).
- DENIED, do not open, grep or list: docs/dev/lanes/vmtwin* (report, evidence, rulings), the K289 entry of docs/dev/known_issues.md beyond its first line (that line: /var/tmp/pcrec-pcrec/scratch/crit-vmtwin-code/evidence/K289_first_line.txt), docs/dev/dev_journal.md, git log bodies beyond subject lines, job and cloud logs, worktrees/, the box queue, /var/tmp/pcrec-pcrec/scratch/crit-vmtwin-code/.coord/, the session's task directory. In greps: `git grep ... 46d87aa34 -- ':!docs/dev/lanes' ':!docs/dev/known_issues.md' ':!docs/dev/dev_journal.md'`.

## Findings file
Yours is pre-created. APPEND as you go (first append before your tenth tool call). Each: id <LENS>-n; CONFIRMED (input, command, observed vs expected) or SUSPECTED (what would confirm it);
severity (answer / check / speed / maintenance / doc); effort; file:line; the smallest fix. Under "## PROBED-AND-HELD" what you attacked and did not break, with counts.
Say plainly which promise (1-5) a finding touches. Do not pad: a style remark is not a finding.
Last act: write CRITIC COMPLETE under "## End", run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-vmtwin-code --deliver /var/tmp/pcrec-pcrec/scratch/crit-vmtwin-code/deliver/<lens>.txt <lens>` until it prints DONE rc=0. Final reply at most 150 words.
