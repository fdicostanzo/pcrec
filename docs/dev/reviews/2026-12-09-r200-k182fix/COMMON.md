# COMMON brief: critic round r200, topic k182fix (CODE mode, a BUG FIX)

You are a read-only CRITIC in an adversarial review of a pcrec code change. pcrec is a PCRE-to-C regex
compiler (repo /home/pcrec/projects/pcrec): it emits a self-contained C matcher per pattern. Read this whole
file before your lens prompt. Round dir (all paths below are under it unless absolute):
`/var/tmp/pcrec-pcrec/scratch/crit-k182fix/` (= `$RD`).

## Scope mandate (binding)
- Touch ONLY the pcrec and pcrec-bench repositories; pcrec-bench is STRICTLY READ-ONLY.
- You edit NOTHING in either repo: no commits, no file writes, no `make`, no suites, no `git worktree`,
  no `git checkout`, no box queue. Read with `git show <commit>:path`, `git grep`, Read, grep.
- Scratch ONLY under your own lens dir `$RD/<lens>/` (create it). /tmp is not used.
- Box: shared with the owner, and a `make test` is running on it. NOTHING runs 20:00-01:00. Finish every
  probe by 19:30 today (2026-12-09). Every probe at `nice -n 19`. No timing runs. Counters only as
  `taskset -c 7 nice -n 19 perf stat -e instructions:u ...` (one pinned core).
- Any pcrec compile of a GENERATED or growth family goes through the kit's `run.sh` (it wraps the compile in
  `scripts/watchdog -s 120 -m 4g`; set `KIT_LENS=<lens>`) or directly under
  `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- <cmd>`; never bare timeout. Do not
  detach children (`setsid`, `&`, nohup). Parallelism: at most 4 concurrent probes (`xargs -P4`).
- Kill a stray process only with `/home/pcrec/projects/pcrec/scripts/safekill PID`; never pkill.
- Your deliver file and every lane file are INPUTS: never write them.

## The subject (frozen)
- SUBJECT = branch `lane/k182fix` at **987aaf1b2** (6 commits). BASE = its parent on main **b5b86c4de**.
  The lane's diff: `git -C /home/pcrec/projects/pcrec diff b5b86c4de 987aaf1b2 -- . ':!docs/dev/lanes/k182fix*'`
  (the code is `src/gen/emit_dfa.c`, +60/-? lines: new `pf_emit_ofs_land`, called from `pf_emit_ofs` and
  `pf_emit_ofs_bounded`; tests in tests/offsetskip/, tests/codegen/run_offset_skip.sh §2b, sabotage rows
  tests/mech/sabotages/S4443_*.sh and S4444_*.sh; re-pins in run_recursion_identity.sh, d3_census/d3_floor,
  rxtsource counts, a startset manifest).
- THE REQUIREMENT, and the lane's own claims (class, mechanism, siblings with their verdicts FIXED / GUARDED /
  NOT A HOLE / NOT APPLICABLE, population, fix shape): **K182** at the top of `docs/dev/known_issues.md` at
  987aaf1b2 (`git show 987aaf1b2:docs/dev/known_issues.md | sed -n 20,41p`). Every claim in it is under
  attack. Its gist: on DEFAULT seeded DFA machines the `offset-set[-bounded]` / `run-pinned[-bounded]`
  prefilter rows re-seeded the scan state UNCONDITIONALLY at the skip's landing `cand`; where minimization had
  merged an in-flight loop thread into `s0`, a landing at `cand == scan_position` replaced that thread by a
  fresh start whose context refuses it, losing the match (`\bab(?:cab)*d` on `abcabd`: nomatch, libpcre2
  0..6). The fix re-seeds only `if (cand != scan_position)`, arguing a MOVED landing is sound (the comment
  above `pf_emit_ofs_land`, src/gen/emit_dfa.c ~8459-8487 at 987aaf1b2: quote it, do not paraphrase it).
- Rulings in force (verbatim, from the launcher):
  - manager on r199 ANS-1: "FIX-NOW as its own bug lane (k182fix, opus), independent of 3d and AHEAD of it ...
    The fact-vs-conditional choice is the lane's to state with evidence; the class and every sibling row are
    the lane's scope (D203)."
  - D207 (Frank 2026-12-09 "abi-interface: yes"): the abi number marks the interface; a change that only
    alters which/what matcher program a pattern gets does not step it and re-pins the identity gate (B) at
    the same abi. Record: `git show a062e9d86:docs/dev/decisions.md`, the `## D207` heading (~line 10407).
  - D203: bugs are fixed as a CLASS with siblings by grep and a mechanism-checked fix. Record: `## D203`
    (~line 10372) in the same file.
  Read ruling files only via `git show a062e9d86:<path>` (main at the freeze), never the live tree.

## Denylist (D27 applied to review; never open, grep or diff these)
- `docs/dev/lanes/k182fix_report.md`, `docs/dev/lanes/k182fix_deliver.txt`, `docs/dev/lanes/k182fix_rulings.md`
  (exclude from every git diff/grep: `':!docs/dev/lanes/k182fix*'`; plain grep: `--exclude='k182fix_*'`).
- The lane's scratch `/var/tmp/pcrec-pcrec/scratch/k182fix/` (build your OWN generators: independence from
  the lane's alphabet is the point).
- `git log` bodies beyond subject lines; job logs; the box queue; other worktrees (only
  `worktrees/crit-k182fix` is yours, read-only); other `crit-*` round dirs; review files on this subject;
  `$RD/.coord/`.

## Trees and the run kit (built; do NOT build anything)
- SUBJECT review tree (read-only): `/home/pcrec/projects/pcrec/worktrees/crit-k182fix` (build/pcrec,
  build/pcrec-harness). BASE: `$RD/base` (a clean `git archive b5b86c4de` build). Plants (SUBJECT + one
  edit each, built): `$RD/plants/<NAME>/tree/build/pcrec[-harness]`:
  - `S4443`, `S4444`: the two sabotage rows' SAB_BEFORE/SAB_AFTER (their edits are byte-identical but for
    the comment). Plants are owned by the CHECK lens only.
  - `VHANDOFF`: `emit_req_landmark_move` re-seeds OUTSIDE its `> K` move (unconditionally).
  - `VHAT`: the kit's `moved_close` (memfn/src/pffind.c) pastes the hat's `moved` re-seed unconditionally.
- `$RD/kit/run.sh TREE OUTDIR 'PATTERN' SUBJECTFILE [pcrec flags...]` with TREE one of `subject`, `base`,
  `plant:S4443`, `plant:S4444`, `plant:VHANDOFF`, `plant:VHAT`. It compiles with `-p rx --features all`
  plus your flags, builds the artifact with `kit/drvf.c` (first match from offset 0), runs each subject
  line and prints `subject<TAB>pcrec<TAB>libpcre2<TAB>SAME|DIFF`. `KIT_ALL=1` uses `kit/drvall.c` (FIND-ALL
  to completion: next start = end, +1 after an empty match) and the oracle's matching loop. `-e utf8` makes
  the oracle use PCRE2_UTF. The artifact stays at OUTDIR/a.c: read its stamp with
  `grep RX_DFA_PREFILTER OUTDIR/a.c`. `kit/oracle PATTERN [utf] [g] < subjects` is libpcre2 10.x alone.
  Subjects are one per line (no newlines inside a subject). Each run.sh call = 1 compile.
  Checked spellings (rc 0): `-e utf8`, `-fno-offset-skip` (takes `handoff`), `-fno-offset-skip
  -fno-req-handoff` (takes the DFA hat `first-memchr-bounded`), `--engine=dfa`.
  For a nonzero START offset write your own 10-line driver beside kit/drvf.c (rx_search(s, n, start, caps)).
- Sanity (coordinator, RUN): `(?<!b)XYZ(?:bXYZ)*c` on `XYZbXYZc`: base `-` (wrong), subject `0 8`
  (right), plant:S4443/S4444 `-`; stamp `offset-set-bounded` on all.
- A corpus emitted-C sweep BASE vs SUBJECT (streams c-default, c-vm) is the coordinator's job; its mover
  list lands at `$RD/.coord-pub/movers.txt` when done (poll every 10 min up to 2 h if your lens needs it).

## Rules for probes
- Pass patterns in single quotes or via a file; check the `Pattern:` header / stamp of every emitted file
  you cite before reporting a route or byte-identity claim.
- Compile budget for the WHOLE ROUND ~7,000 compiles; your lens's cap is in your prompt (a BASE/SUBJECT pair
  counts 2). State matrix products next to your cap.
- State the MINIMUM and MAXIMUM witness length (subject bytes, loop iterations) your pool reached; a 0-wrong
  pool below a witness's length is not evidence.
- An answer claim is CONFIRMED only with a libpcre2 comparison (the kit's oracle) on the emitted artifact.

## Output format
- Your findings file `$RD/<lens>.md` is PRE-CREATED by the coordinator with the headings `## Findings`,
  `## PROBED-AND-HELD`, `## End`. APPEND to it only (Edit, or a shell append); NEVER overwrite it with Write
  (the harness refuses a subagent's whole-file Write and the file would stay empty). Append each finding
  the moment you have it, one append per finding.
- Each finding: id `<LENS>-n`; CONFIRMED (repro: pattern, subject, command, observed vs expected) or
  SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc / design); effort;
  blast radius; file:line or §. A finding against a ruled D-row cites it and argues, or drops.
  Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD`; PROBED-AND-HELD lists what you tested that
  held, with case counts and witness lengths. Last line under `## End`: `CRITIC COMPLETE`.
- Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir $RD --deliver $RD/<lens>.deliver <lens>`
  (from any cwd) until it prints `lanecheck: DONE rc=0` ("DONE rc=1" is a failure: fix and re-run).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no
  escalation: the CRITIC COMPLETE line in your file is the delivery. If your findings-file write is REFUSED,
  SendMessage the findings to the coordinator at once, marked relayed.
