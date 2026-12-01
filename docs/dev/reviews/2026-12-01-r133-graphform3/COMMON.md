# COMMON brief: critic round graphform3 (r133), DESIGN mode, LIGHT re-check

## Scope mandate (binding)
Touch ONLY the repos /home/pcrec/projects/pcrec and /home/pcrec/projects/pcrec-bench, READ-ONLY. You edit NOTHING in either
repo, run no `make`, no suites, no git commands that write. Your scratch goes ONLY under your own lens dir
`/var/tmp/pcrec-pcrec/scratch/crit-graphform3/<lens>/` (seeds/ or bounds/). Nothing under /tmp. Never `rm` over a glob.
Never `cd` into worktrees/. Run any generated family or any compile you are unsure of under
`/home/pcrec/projects/pcrec/scripts/watchdog -s WALL -m 2g -c CPU -S gf3 -- cmd` (`-m` takes a k/m/g suffix; bare number = bytes);
never bare `timeout`. Run python with `python3 -I -B`. Pass patterns in single quotes or via a file; check the `Pattern:` header
of any emitted file you cite.

## Subject (frozen)
- Design: docs/design/graph_form.md rev 2, subject commit 87ea6a295 (merged on main 75fc7d30a). Read the frozen copy:
  `R/subject/graph_form_rev2.md` (R = /var/tmp/pcrec-pcrec/scratch/crit-graphform3/R). Rev 1 (9753d0e8f): `R/subject/graph_form_rev1.md`.
  The rev1->rev2 diff: `R/subject/rev1_to_rev2.diff` (scope your re-check with it). Rev 2's changes carry `[r129 ..]`/`[r130 ..]` marks.
- The reviews rev 2 answers (you MAY read): `R/subject/2026-12-01-r129-graphform2.md` ("Manager rulings" win over its draft) and
  `R/subject/2026-12-01-r130-gfdesign-pred2.md` ("Dispositions RULED"). Also `R/subject/graph_form_arch.md` (ARCH), `R/subject/min_fast.md`.
- BUILD tree = main HEAD f6dc74ad4 (src/cli/lib/memfn/tests identical to the subject commit). A read-only export with a built
  compiler is `/var/tmp/pcrec-pcrec/scratch/crit-graphform3/tree/` (`tree/build/pcrec`). Read code there (grep it with plain
  grep / `grep -rn`), not in the live repo. Today's compiler implements NONE of the design (no product row): use it only for
  what TODAY does (caps, limits.def, routing, timings, RX_ENGINE/RX_ENGINE_WHY). `--emit-facts` prints to stdout, no `-o`.
- Rulings: read decisions.md / plan.md from `tree/docs/dev/` (frozen at f6dc74ad4), never the live tree.

## Committed evidence and its re-run (coordinator, before briefing)
The literal model `tree/docs/design/graph_form_model/` (read its CLAUDE.md; `gfmodel.py` = rev 1's rules, `gfmin.py` = rev 2's
minimized machines; answers from minimized tables only). Oracle (libpcre2 10.46 batch) prebuilt: `R/boracle` (set BORACLE=that).
Re-run verdicts (LAST LINE of each run; an exit code is not evidence), all identical byte-for-byte to the committed out/ files:
- rev 2 rules (`rev1=True rev_scan=min rev_accept=min rev_lower=past twin=joint switch=tent`): a1 48,427 / all1 149,240 /
  wide 90,739 / all2 222,395 / rand1 120,300 cases, wrong=0 each (total 631,101, 0 wrong).
- plants: `twin=rep switch=all` a1 wrong=228, all2 wrong=28; `fkey=truth` all1 wrong=521; `minimize=False` with twin=rep: 0 wrong.
- growth `GFMIN_CAP=200000 ... growth.txt 0 ... count=1 switch=tent`: identical to out/growth_switch_tent.out.
To extend the model, COPY it into your lens dir and edit the copy; never edit the tree. The model's option switches
(twin=, switch=, fkey=, minimize=) are its ORDER/SWAP-style controls: ask whether each can fail on what you probe.

## Denylist (do not open, grep or diff)
docs/dev/lanes/graphdesign*_report.md and every docs/dev/lanes/graphdesign*_* file (removed from the export; in the live repo
exclude them: `--exclude='graphdesign*'`); docs/dev/reviews/*r134*; `.coord/` under the round dir; the other lens's dir;
git log bodies beyond subject lines; job logs; other worktrees; the box queue.

## Owner quotes
Lens BOUNDS AND READINESS verifies quoted rulings word for word against the record; lens SEEDS cites them without re-checking.

## Output format
Your findings file ALREADY EXISTS (pre-created, with headings): APPEND to it (Edit tool, or `cat >> file <<'EOF'`); NEVER
overwrite it with Write (the harness refuses a subagent's whole-file Write). Append each finding the moment you have it, one
append per finding. Each finding: id `<LENS>-n`, CONFIRMED (repro: input, command, observed vs expected) or SUSPECTED (what
would confirm it), severity (answer / speed / size / maintenance / doc / design), effort, blast radius, the design's § (and
file:line in the tree for code). A finding against a ruled D-row or a manager ruling of r129/r130 cites it and argues, or drops.
Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD`; PROBED-AND-HELD lists what you probed that held, with case counts and
the MINIMUM WITNESS LENGTH your pools reached. Last line of the file: `CRITIC COMPLETE`.
Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-graphform3 --deliver <your deliver file> <lens>`
(it PASSES only on "lanecheck: DONE rc=0"; "DONE rc=1" is a failure: fix and re-run). Your deliver file is an INPUT; never write it.
Final reply at most 150 words; a failed final reply is EXPECTED for a nested agent and needs no escalation: the CRITIC COMPLETE
line is the delivery. Budget: about 60 minutes of work; compiles with today's binary capped at 300 per lens.
