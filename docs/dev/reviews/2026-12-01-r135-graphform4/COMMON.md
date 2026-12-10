# COMMON — round r135 crit-graphform4 (design mode, LIGHT re-check, ONE critic)

## Scope mandate (binding)
Touch ONLY the pcrec and pcrec-bench repositories (/home/pcrec/projects/{pcrec,pcrec-bench}) and the temp root.
You work READ-ONLY on both repos: no edits, no commits, no `make`, no `git worktree` commands. Your scratch goes ONLY
under `/var/tmp/pcrec-pcrec/scratch/crit-graphform4/critic/` (set `PCREC_TMPDIR` to that dir for anything you run).
Never `rm` over a glob; never `cd` into worktrees/ inside a compound command (use absolute paths or a `( cd X; ... )`
subshell). Run every generated family (a model sweep, a compile loop) under
`/home/pcrec/projects/pcrec/scripts/watchdog -s WALL -m MEM -c CPU -S label -- cmd` (`-m` needs a k/m/g suffix; a bare
number is BYTES), never bare `timeout`. The box is SHARED and currently loaded by another session's suite: use at most
4 parallel workers, `nice`.

## Subject and trees
- Subject: `docs/design/graph_form.md` REV 3, commit 8cc01517d (merged to main at bc3fca12a). Read-only copy:
  `R/subject/graph_form_rev3.md`. Rev 2 (the previous reviewed revision): `R/subject/graph_form_rev2.md`; the diff
  `R/subject/rev2_to_rev3.diff` (358 lines) is your map of what changed. Rev 3's changes are marked `[r133 ...]` /
  `[r134 ...]`; start at the REVISION 3 block (lines 7-23).
- The reviews it answers (you MAY read both): `R/subject/2026-12-01-r133-graphform3.md` (its "Manager rulings" section
  wins over its draft) and `R/subject/2026-12-01-r134-gfdesign-pred3.md`. r134's own model: `R/r134model/`
  (read-only; copy into your dir to run it: `PTREE=<tree> PEEK_MODE=span|exempt python3 -I -B run_witnesses2.py`).
- Build tree (the commit a build would land on): main aa73a6c49, src identical to the subject's commit. A built
  review tree is at `/home/pcrec/projects/pcrec/worktrees/crit-graphform4/` (`build/pcrec` there is TODAY'S binary;
  run it, never `make`). `--emit-facts` prints to stdout and takes no `-o`; for RX_ENGINE stamps compile with
  `-p rx --features all -o X.c --pattern 'PAT'` and `grep -E '^#define RX_ENGINE' X.c`. Pass patterns in single
  quotes or from a file and check the `Pattern:` header of every emitted file you cite.
- Rulings: read decisions.md / plan.md via `git -C /home/pcrec/projects/pcrec show aa73a6c49:<path>`, never the live tree.

## Committed evidence (re-run by the coordinator at the freeze)
Model copy (read-only): `R/model/` = `docs/design/graph_form_model/` at aa73a6c49 (`seeds.py`, `proj.py`, `gfmin.py`,
`gfmodel.py`, `cnt3.py`, pools `*.txt`, committed outputs `out/rev3/`). Copy it into `critic/` before extending it.
Oracles prebuilt from it: `bin/boracle` and `bin/boracle2` (libpcre2 10.46; boracle2 takes option letters
A=ANCHORED, N=NOTEMPTY_ATSTART, E=ENDANCHORED). Env: `BORACLE2=/var/tmp/pcrec-pcrec/scratch/crit-graphform4/bin/boracle2`
(and `BORACLE=` for gfmin). Rule options: `O="rev1=True rev_scan=min rev_accept=min rev_lower=past"`.
Example: `BORACLE2=... python3 -I -B critic/model/seeds.py critic/model/w1.txt site=nedfa ne=nonew $O`.
Re-run verdict (the LAST line of each output; an exit code is NOT evidence): all 72 re-runs of M3-1 (search/adfa/
nedfa/whole on a1, all1, wide, all2, rand1; proj at search/adfa/nedfa; long reach at 4 sites), M3-2's plants and the
premise/fix/witness pools are BYTE-IDENTICAL to the committed `out/rev3/*.out`; the rev 3 runs total 3,994,499 cases,
0 wrong. The claim reproduces. The pools stop at subject length 5 (long: random length 18 on 10 patterns); `from`
is every position, but find-all is only ever modelled as ONE retry step and WHOLE only on the pool subjects.
The model's ORDER/SWAP-style switches are its plant options (`ne=zero`, `deadgate=s0`, `cover=plant|primed`,
`revend=plant|primed`, `whole=post`): ask whether each can fail where rev 3's text says it guards.

## In-force rulings (quoted; FREEZE NOTE: the last two are recorded by the manager's message only)
- r133 "Manager rulings" (R/subject/2026-12-01-r133-graphform3.md:75-): SEEDS-1/-2, BOUNDS-8/-9 FIX-NOW; SEEDS-3 adopts
  the §6.1 ADMISSION-ROW reading ("a declined shape's stamps (SEL, WHY) are today's. Witness: each declined shape's
  stamps are byte-identical to today's").
- Manager, on rev 3's own open choice 8 (subject line 726): "the ENG_ATTEMPT/`\G` admission row is a per-pattern
  analyses[] row reading the routing's BOT predicate through one helper shared with pcrec_nfa_has_bot, the node
  keeping row `product` (ACCEPTED; U3's identity gate is its check)".
- Manager, on 3.11's count instrument (subject line 479): "PCREC_DFA_BUILD_TRACE, env-gated, no default byte, at U2
  (ACCEPTED as a test-only lever)".

## Denylist (never open, grep or diff these)
`docs/dev/lanes/graphdesign*` (every graphdesign lane file, report included); `docs/dev/reviews/*r136*`; job logs; the
box queue; other worktrees than crit-graphform4; `git log` bodies beyond subject lines; this round's `.coord/`
directory. For plain grep add `--exclude-dir=lanes --exclude='*r136*'`; for git: `':!docs/dev/lanes/graphdesign*' ':!docs/dev/reviews/*r136*'`.
(Reading pcrec `src/` at aa73a6c49 to check a cite is fine.) PCRE2 source: never open it; libpcre2 is the oracle only.

## Output format
Your findings file `critic/findings.md` is PRE-CREATED with its headings. APPEND to it (Edit, or `cat >>`); NEVER
overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty). Append each
finding the moment you have it, one append per finding. Each finding: id `<LENS>-n`, CONFIRMED (repro: input,
command, observed vs expected) or SUSPECTED (what would confirm it), severity (answer / speed / size / maintenance /
doc / design), effort, blast radius, file:line or §. A finding against a ruled item cites the ruling and argues, or
drops. Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD`; PROBED-AND-HELD lists what you probed with case
counts AND the MINIMUM/MAXIMUM witness length your pools reached (a 0 wrong below a witness's length is not evidence).
End the file with the line `CRITIC COMPLETE`. Then run
`/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-graphform4 --deliver /var/tmp/pcrec-pcrec/scratch/crit-graphform4/critic/deliver.txt critic`
and end only when it prints `lanecheck: DONE rc=0` (it prints `DONE rc=1` on a failure: fix and re-run). The deliver
file is an INPUT: never write it. A failed final reply is EXPECTED for a nested agent; the file is the delivery.
Final reply: at most 150 words.
