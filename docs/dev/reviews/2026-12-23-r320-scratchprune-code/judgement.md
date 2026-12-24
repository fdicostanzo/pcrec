# CRITIC judgement: scratchprune r320

## Read
COMMON.md, D226.md, scripts/scratchprune whole, saferemove.py scan/list half, docs/dev/cleanup/scratchprune.md, first_list.txt, dry_now.txt.
Survey of every non-mgr REMOVE row (branch, tip, landing, newest ctime, who names it on main / 132 unmerged branches / pcrec-bench): judgement/w/survey.txt.

## Findings
Real list: 268 REMOVE rows of first_list.txt, table `judgement/w/rows.tsv`: OK 249, DOUBT 13 (3 reviews, 10 mgr notes), WRONG 6 (six lane folders whose named files go).
How: every work row by branch / worktree / landing / newest change / filed review / who names it (main, 132 unmerged branches, live worktrees, pcrec-bench). I did not open each OK folder. mgr rows by name, and by whether the text is in git (first 6 long lines).
Box cases: `judgement/vartmp/cases_j.py` (A, B, D-G, I), `cases_j2.py` (C, H); run `R/kit/box judgement python3 -I /var/tmp/cases_j.py`. Start it from a file: a shell whose command line holds the case names makes every folder "a process names it".
All losses below are first a move to the holding area; final at the first `--apply` or `--purge` 24 h later.

### JUDGEMENT-1 CONFIRMED, WRONG-REMOVE, likely (every review round with fixes): a review counts as finished while its fixes are open
`r_done`, scripts/scratchprune:255-263. The rule asks only "filed, and nothing changed since". Filing is when the fix lane STARTS.
- Case A: review r9-foo filed, lane/foo and lane/foofix unmerged, both with worktrees, foofix/sweep.py reads scratch/crit-foo. Observed `REMOVE crit-foo review r9 filed`. Expected KEEP.
- In our tree: scripts or logs in 17 fix or follow-up lanes' scratch name a critic's folder (altboundfix, armbasefix, k195fix2, ledgerbuild, looklocdes3, looklocdes4, possquadfix, subsetwide2, vmreachfix ...). armbasefix/mut_before.py really reads and writes crit-armbase/scoring. subsetwide2 wrote its scratch until 4.5 h after r289 was filed; the quiet rule covers 2 h.
- Real rows, DOUBT: `crit-pairprice` (r313; lane/pairfix not on main), `crit-bool7e` (r316; lane/bool7e), `crit-anafix` (r317; lane/anafix2). Lost: the critics' plants, drivers and builds. The findings are on main; subject and base trees can be rebuilt; plants and probe scripts are only partly committed. I found no live script that uses these three today (pairfix/tools/sweep.py sets the path and never uses it).
- Next: `crit-oom2` (r318 filed 17:53, lane oom2fix at work now) has only the 120 minutes and passing process names in its favour.
- Argues with D226's words "review filed": his sentence is "when their WORK IS FINISHED", and a review with open FIX-NOW items is not.
- Smallest fix: keep crit-<topic> (suffix stripped) while `lane/<topic>` is unmerged or `worktrees/<topic>` exists. That keeps all three rows and crit-oom2 (checked by hand against today's branches). It would also keep crit-k195-code and crit-k195fix2-code, whose branches are closed and never merged: harmless.

### JUDGEMENT-2 CONFIRMED, WRONG-REMOVE, happens now and then: a lane name used again is judged by its first life
scripts/scratchprune:264-275. The review rule compares the folder with the filing time; the lane rule compares with nothing.
- Case B: lane/sum merged, then a new folder `sum` with a new result: `REMOVE lane merged`. Case C: branch gone, a report 40 days old on main, new folder: `REMOVE branch gone, report on main`.
- Real: scratch/sumfresh was written 2026-12-22 09:49 by a run whose branch is lane/sumfresh1222; the list removes it because lane/sumfresh merged on 12-16. stackfix and landfix also had a report on main (11-07, 12-07) before their December runs. All three are finished today, so these rows are OK by luck.
- At risk: a second run without a worktree or branch of the plain name, after 2 quiet hours. An agent lane between commands is no process, so nothing else sees it.
- Smallest fix: the review rule's test. Branch: KEEP if the newest change is later than the merge that brought the tip in. Report: KEEP if later than the last commit of `<name>_report.md`. Cost: folders that a queue job wrote to after the merge stay for the age rule (keepbyte, posmass, unit4fix, u4verdict, sumfresh by my survey). Keeping too much is allowed.

### JUDGEMENT-3 CONFIRMED, WRONG-REMOVE, on the first real list: files a committed report names beside the folder go
`World.cited`, scripts/scratchprune:190-211. D226: "files a committed document cites stay". The search needs the whole path in one word; our reports write "folder (file, file)".
- Case E: report text `.../scratch/qux/ (gen.py, ident.sh; ...)` gives `REMOVE qux`, nothing stays. Case F: `S=".../quy"` then `S+"/PG/a.c"`, same.
- Real, WRONG, 6 rows, none of the named files is in git (hash checked): altbound (gen.py, gen2.py, d.c, ident.sh; altbound_report.md:94), altboundfix (lowbits.py; :92), altboundfix2 (kit/run.sh, kit/edge.sh, p/gen.py, edge.out, edge2.out; :97), eqclass (run/cmp.py, k203.py; :77), attemptledger (diff.py; :173, "until cleanup"), lc1bland (leg1b.log; lc1bland_report.md:20). Small files; not reproducible from committed files.
- Also: evidence scripts of looklocdes2/4/5 on main read uncommitted inputs there (corpus.pkl, q5_K.pkl, mv.pkl) through a variable. SPAN and TABLE of that design are not built. The prototypes are committed as diffs, so I call those rows OK, but the scripts stop running as they are.
- scratchprune.md rule 10 says a folder-only name does not keep the folder; it does not say that names beside it are lost.
- Smallest fix: on a line that names scratch/<folder>, also take each word that exists as a path under that folder (`judgement/w/cites.py` does it, over three lines). Or copy these files to the evidence directories before the first run.

### JUDGEMENT-4 CONFIRMED, WRONG-REMOVE, rare: the tool's own run changes the next verdict on crit-<topic>
scripts/scratchprune:257. A review `rN-foo-code` counts for crit-foo when no folder crit-foo-code exists. After the first run that folder has gone.
- Case D: crit-baz (its own round, not filed) and crit-baz-code (filed): first run `KEEP crit-baz no filed review of that name`; after `--apply`, `REMOVE crit-baz review r8 filed`.
- No such pair is on today's list. Smallest fix: drop the fallback (more is kept), or say in the reason which review name matched and accept it only if the review names the folder.

### JUDGEMENT-5 CONFIRMED, WRONG-REMOVE, rare: moving or renaming a review file makes it newly filed
`reviews`, scripts/scratchprune:182 (`--diff-filter=A --no-renames`, newest first commit wins through max). Case I/I2: a second round's files in crit-ii, first review 30 days old: KEEP; after a rename of the old review file: REMOVE. Smallest fix: use the oldest adding commit per rN and topic.

### JUDGEMENT-6 CONFIRMED by reading, LOSS of notes after 24 h, low: scratch/mgr goes by age alone, and it holds text that is nowhere else
148 of the 268 rows. DOUBT, 10: flagdemote_owed.txt (a running list of what is owed), journal_pending.txt, five wake_s15x/s160 files, owner_before_trim_20261214.md, graphform_rulings_inputs.md, ubsantri_report.md. None of their sampled lines is on main; not reproducible. I found the flag items I looked for in plan.md, not every line. D226 says finished, "not when they are old"; for mgr/ the age is the whole test.
Smallest fix: the manager reads these ten before the first `--apply`, or puts them in scratch_keep.txt.

### JUDGEMENT-7 SUSPECTED, WRONG-REMOVE, rare: a kit lane shares its plain name with a report of main
12 unmerged branches lane/memfn-X have an X_report.md on main (costmodel, grid1, gridread, mfind, pcscope, r17bp, r17bp3, regeval, regeval3, sbscope, setdig, winreq). A kit folder scratch/X would read "branch gone, report on main". Read from the rule; I built no case, and no such folder is on the list. Would confirm: such a folder in the box. Fix: also look for `lane/memfn-<name>`.

## PROBED-AND-HELD
- Prefixes (case H): lane zabq merged keeps zabqfix (unmerged); review zabq2 does not take crit-zabq. 0 wrong.
- A second round in the same critic folder after the first filing: kept (case I).
- Unmerged fix lane folders: kept (case A). Fix lanes with no branch of their name (armbasefix, oom2fix, bool7efix, dfacost2, dfacost3) read "no lane of that name is known": kept.
- A document on an unmerged branch only is not seen (case G gives REMOVE), but on the real tree the 132 unmerged branches cite only scratch/k195fix3/ among the REMOVE rows. In pcrec-bench, the memory directory and uncommitted files of live worktrees: 0 mentions.
- `cited` protects 76 paths under the REMOVE rows.
- k195 rows: known_issues.md says tried and closed, never merge; OK. dfacost: the report says it can be rebuilt; OK.
- first_list against dry_now: no work folder moved from KEEP to REMOVE; the changes are running lanes. My own dry run at 18:11 (w/dry_mine.txt) kept 19 more, I believe because my shell's command line named them (12 work folders, 7 in mgr).
- Not probed: a queue job that builds names from parts, pcrec-bench's own scratch, the predicate session's folders beyond the five crit-pred* rows (all kept).

## End
CRITIC COMPLETE
