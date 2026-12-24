# CRITIC judgement: scratchfix r323

## Read
- read COMMON, scratchprune.md, both lists, RULES code; starting row by row
- 20:3x (a) in progress: independent citation resolver (judgement/cites.py) run over both repos; no pending job names a REMOVE row (pending: pair-timing, wclass-timing)
- 20:4x read r320's judgement report and Rulings; cross-checked who reads each finished folder: main, bench, standing worktrees, .mgr, KEEP folders' scripts (judgement/live_refs.txt)
- 20:5x mgr rows and notes read; age families next

## Findings

Lists: 223 finished rows and 308 age rows, table `judgement/rows.tsv`: OK 528, DOUBT 2, WRONG 1. No REMOVE row is open work that a job, a brief or a standing lane still needs.
How far I looked: every lane and critic folder by top-level contents, readers, branch, nested repositories, and notes compared line by line with main and all branch tips. mgr/ and the age families: names, a sample opened, texts compared the same way. "OK" does not mean each file was read.

### JUDGEMENT-1 CONFIRMED (by reading and a regex check, no box run), WRONG-REMOVE, on the first real list: a name with `%s` in it is not taken as a pattern
`World.cited`, scripts/scratchprune, `clean()`: `${..}`, `{..}`, `<..>` and `$x` become `*`; `%s` does not. The word is then looked up literally, does not exist, and protects nothing.
- Row `scratch/looklocdes3`. Six scripts on main open `scratch/looklocdes3/pair2_%s.pkl` (MAIN and PHRASE): looklocdes4_evidence/final2.py:4, pairk.py:11; looklocdes5_evidence/q5.py:6, same5b.py:4, same5c.py:3, two.py:3.
- Seven `pair2_*.pkl` files exist (about 310 KB), none is in git, all would go. Expected by rule 11 ("all it can match stays"): they stay. [LOOK-LOCATE] is open, PAIR is its next unit.
- Not final for a day, and pairb.py (committed) can write them again from a rebuilt prototype. These are the only `scratch/...%s` names on main today.
- There before the fixes: the wildcard half of the rule is new and left this form out. The page's "Not covered" does not list it.
- Smallest fix: add `|%[sd]` to the `clean()` pattern. Or put looklocdes3 on scratch_keep.txt before the first run.

### JUDGEMENT-2 CONFIRMED, WRONG-REMOVE, low harm today: the reviewed lane is looked up by the topic, and the topic need not be the lane's name
`r_done`, `SUFFIXES`. `crit-k195-code` (9.7 GB) is REMOVE. Its review r284 has SUBJECT 82bae9675 on `lane/k195fix`: not merged, `worktrees/k195fix` still stands. The tool asked for `lane/k195`, which never existed. `crit-k195fix2-code` is kept only because its name fits.
- The page says "the lane it reviewed is finished too". For this row that is false. "Not covered" speaks of a FIX lane under another name, not of the reviewed lane, so the entry is narrower than the gap.
- Harm today is small: K195 is OPEN, but this approach is ruled closed and never to be merged; review and critic files are on main. scratch/k195fix2 (kept) has four scripts that use this folder (adv.py, ident.py, size.py, ans.sh).
- Smallest fix: also read the lane name from the filed review (`lane/<name>` in its SUBJECT lines) and keep while that lane is unfinished. Cheaper: widen the "Not covered" entry. Partly there before; the fixes closed it only for matching names.

### JUDGEMENT-3 SUSPECTED, WRONG-REMOVE, low: one night's census goes but for its proposal
Row `scratch/keepbyte3`. n2full/propose.tsv stays. n2full/n2_results.md, n2base/ (the comparison run on main) and their logs go: about two hours of box time on 2026-12-23, results on no branch tip. The reports end floor_fail=6 against 5 for base, floor_placeholder=3 against 2.
- KEEP landed six hours later, so the census was probably read. I found no committed line with its outcome; the journal is denied to me. To settle: main says whether the sixth floor was judged. If not, keep the folder or commit the two n2_results.md.

### JUDGEMENT-4 CONFIRMED by reading, MAINTENANCE (keeps too much), likely about 2026-12-26: the unattended age prune stops when one lane leaves many small folders
The live reread lane has left 8,778 `reread.*` directories in the temp root since 20:11 today; 0 at the list. In three days they are aged, the cap is 1,000, and `--apply --quiet` refuses (exit 2, one stderr line at each queue job start) before it purges runs already held. Nothing wrong is deleted, but the age rule stands still until someone types `--age 3 --apply --count N`. Smallest fix: say so on the page beside the caps, and purge what is due before the cap check.

### (b) What changed since the lists
- Finished rule: no row added at 20:10 or in my run of 20:40. Dropped at 20:10: `mgr/p.c`. My run also dropped `looklocdes3`, "a process names it": that was my own shell's command line.
- Age rule: no row added. Dropped: cardsfix, cardsfix2 (a lane file of worktrees/scratchprune names them).
- New folders crit-scratchfix, lbtrim, widearch: KEEP, rightly (in use, or named by a process).
- The first `--apply` needs `--count` with the number of that moment (cap 40); it will differ from 223, so the owner's lists should be made again just before.

## PROBED-AND-HELD

- Queue: the two pending jobs (pair-timing, wclass-timing) use scratch/pairtiming and scratch/wclass; no REMOVE row. The .mgr job files that name REMOVE rows (loopctx, unit4fix, u4verdict) are in no queue.
- Readers: main, pcrec-bench, uncommitted and unmerged files of standing worktrees, .mgr briefs, scripts in KEEP folders (depth 3). pcrec-bench: 0. Readers in KEEP folders belong to finished lanes, except k195fix2 (JUDGEMENT-2).
- Repositories inside rows: 7 `.git` directories with 0 commits, 5 dangling worktree pointers (bool7c). No clone or branch with commits main lacks.
- r320's six WRONG rows: altbound, altboundfix, eqclass, attemptledger, lc1bland name their files within two lines, so by the rule they stay; altboundfix2 is KEEP now. u4verdict: rep.tsv stays, two lines below its folder.
- Night timings: dfacost's is committed (time_all.tsv.gz); unit4fix/timing stays whole.
- Notes in mgr/: spans_rev2.md is byte-equal to 0affc75f0, o129note is bench outbox O-129, restartd27 9 of 10 lines on main, engcomp.patch 751 of 760 in git. The ten r320 notes are on the keep list and off the REMOVE list.
- Age families (artsize_raw 271, cards_levels 8, findreach 4, findwit 4, growth-cpus 4, lever_art 3, four single ones): test leftovers of 2026-12-20, no notes.
- Not checked: what stays was derived from the rule and the documents, since the dry run does not print the kept parts. Binary files were not opened. I started one background search and stopped it by its id.

## End
CRITIC COMPLETE
