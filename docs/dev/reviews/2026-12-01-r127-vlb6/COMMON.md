# COMMON brief: critic round r127 vlb6 (DESIGN mode, fix-induced re-check, small round)

Read this whole file first, then your own lens prompt.

## Scope mandate (binding)
- Touch ONLY the pcrec and pcrec-bench repos at /home/pcrec/projects/{pcrec,pcrec-bench}, and
  scratch under /var/tmp/pcrec-pcrec/scratch/crit-vlb6/. You are READ-ONLY on both repos:
  no edits, no commits, no `make` (the review tree is already built), no `git checkout`.
- Write ONLY: your findings file (APPEND to it; see Output) and scratch under your OWN dir
  `/var/tmp/pcrec-pcrec/scratch/crit-vlb6/<lens>/` (soundness/ or cost/). Export
  `PCREC_LENS_DIR=<that dir>` before using the kit. Never `rm` over a glob. Never `cd` into
  worktrees/ in a compound command: use absolute paths or a `( cd X && ... )` subshell.
- Your DELIVER file is an INPUT; never write it.
- The box is shared: no `make`, no test suites, no perf windows. Wrap anything that could hang
  in `timeout 120`. libpcre2 compile timing via `time.process_time()` in Python is allowed;
  keep each timed compile under ~10 s CPU and run timing families `nice`d.

## The subject (frozen)
- `docs/design/vlookbehind.md` STAGE 2, **rev 5.3**, at commit 133cfc681 (merged on main at
  e07c93eea; byte-identical at main HEAD 5cca70e49). Read-only copies in
  `/var/tmp/pcrec-pcrec/scratch/crit-vlb6/R/subject/`:
  - `vlookbehind_rev53.md` — the subject. Line numbers below refer to THIS file.
  - `vlookbehind_rev52.md` — the previous revision (a1488f59d), the one review r124 checked.
  - `diff_rev52_rev53.diff` — `git diff a1488f59d 133cfc681` of the design (999 lines). Use it
    to scope: every `[r124 ...]` marker is a rev 5.3 change.
- Read first: the REVISION 5.3 block (lines 33-85). Then §6.2 (lines 2152-3750): 6.2.1 width
  (2179; rows closure ~2320, SCC order ~2377, "Termination and cost" ~2513), 6.2.2 refusals and
  the judging walk (2541; "The CLEAN mark" ~2695-2860, soundness ~2740-2800, cost ~2800-2820,
  lb-budget ~2821), 6.2.3-6.2.9, and §16h (4641). §0 Goals at 518. Earlier sections are stage 1
  (BUILT, D189) and context only.
- Review r124 (the review this revision answers) is in `R/r124/`: `review.md` (its findings and
  the **"Manager rulings"** section, the ruling record for this revision) and its critic texts
  (`COMPLEXITY.md` has the families and generators r124 measured). You MAY read these.
- BUILD commit: main HEAD 5cca70e49 (2026-12-01). Review tree
  `/home/pcrec/projects/pcrec/worktrees/crit-vlb6` (detached there, BUILT: `build/pcrec`). Read
  code THERE. `src/` is unchanged since review r124's tree (2930c53ba) as far as the subject
  cites; any cited code that differs at 5cca70e49 from what the design says is a finding.
- Evidence: the design's committed evidence dir `docs/dev/lanes/vlbrev53_evidence/` (in the
  review tree: lbbudget.py, ora1.py, premise_k20.*). It has been re-run at the freeze and every
  model's LAST LINE matches the committed `.out` files (lbbudget: k=2000 OK, k=2001 ERR @21788,
  single k=2001 ERR @12896; ora1: both lines identical; premise_k20 with `--features all`: the
  rule-0 sentence @136). An exit code is not evidence; read last lines.
- Rulings: read via `git -C /home/pcrec/projects/pcrec show 5cca70e49:<path>` or the copies
  `R/decisions.md`, `R/plan.md` (frozen at 5cca70e49). Plan row: `grep -n '^- \[VLOOKBEHIND\]'
  R/plan.md` (line 239; read only that row's own indented lines). Build go: Frank 2026-11-10
  (plan row). Owner quotes are not re-verified in this round.

## Accepted interim states (do not report these as findings)
- Stage 2 has NO abi event and no emission row (§6.2.9). Stage 3 (`reverse-dfa`) is HELD.
- REQ-OPEN **lb-budget** (libpcre2's err 135 "lookbehind is too complicated") is an OPEN owner
  question; the design states both sides and decides neither. Report a flaw in either SIDE's
  text, never "it should pick one".
- The D26 tier-2 reason/offset divergences the design STATES (step 4: G17/RDY-5; step 6: G5's
  class and the DC-3 widening) are ruled. An UNSTATED one is a finding.
- `(?|` (branch-reset) is refused entirely today; the design calls its rules LATENT. A latent
  defect is still reportable, with severity saying it is latent.
- K164 (callgraph_build cubic in targets) and K165 (possessify O(T*N)) are FILED pre-existing
  rows; the design cites them, it does not fix them.

## Tools (the run kit, /var/tmp/pcrec-pcrec/scratch/crit-vlb6/kit/)
- `python3 -I kit/ora.py 'PATTERN' [SUBJECT...]` — libpcre2 10.46 (byte mode): COMPILE OK or
  `ERR <code>` with offset and message; per subject, leftmost match span and groups.
  `python3 -I kit/ora.py -f FILE` for a pattern list (one per line). The binding it uses is
  `/home/pcrec/projects/pcrec/worktrees/crit-vlb6/docs/design/eng_brep_measurements/probes/pcre2_ctypes.py`
  (import it yourself for timing loops).
- `kit/pc.sh 'PATTERN' [SUBJECT...]` — pcrec at HEAD (`build/pcrec --features all`): COMPILE OK
  or REFUSED with sentence and offset. HEAD refuses every reference-bearing lookbehind (rule 0);
  stage 2 is NOT built, so pcrec answers only HEAD columns. The design's rev-5.3 behaviour must
  be derived from its TEXT (by hand or by a model you write).
- Pass patterns in SINGLE quotes or via a file.
- Compile budget: ROUND total 600 pcrec compiles: soundness 300, cost 300. State any matrix
  as a product beside your cap. Oracle (libpcre2) calls are free.
- STATE THE MINIMUM AND MAXIMUM WITNESS LENGTH your probes reached (a 0-hit below a witness's
  length is not evidence).

## Denylist (never read, grep or diff these; exclude them from every grep)
- `docs/dev/lanes/vlbrev53_report.md` and every `docs/dev/lanes/vlbrev53_*` FILE (the author's
  report and lane files; deleted from the review tree). The evidence DIR
  `docs/dev/lanes/vlbrev53_evidence/` is ALLOWED. Every other `docs/dev/lanes/vlb*` and
  `docs/dev/lanes/vlookbehind*` path is denied. Main repo: git pathspec
  `':!docs/dev/lanes/vlb*' ':!docs/dev/lanes/vlookbehind*'` (then read the evidence dir by its
  path); plain grep `--exclude-dir='vlb*' --exclude='vlb*' --exclude='vlookbehind*'`.
- Earlier reviews of this subject other than r124: `docs/dev/reviews/2026-11-05-r3-vlookbehind*`,
  `2026-11-05-r6-*`, `2026-11-06-r2-*`, `2026-11-06-r3-*`, `2026-11-06-r4-*`,
  `2026-11-10-r3-vlb2*`, `2026-11-10-r5-vlb3*`, `2026-11-10-r6-vlb4*`, and any r127 file.
- `git log` bodies beyond subject lines; job logs; the box queue; other worktrees (only
  worktrees/crit-vlb6 is yours); `/var/tmp/pcrec-pcrec/scratch/crit-vlb6/.coord/`;
  `/var/tmp/pcrec-pcrec/scratch/vlbrev53/`; the other lens's dir and findings file until you
  have finished your own.
- Do NOT open the PCRE2 source copy (D181). libpcre2 is consulted only as a library (the kit).

## Output (format is mandatory)
- Your findings file ALREADY EXISTS (pre-created, with headings) in the round dir: APPEND to it
  with Edit or a shell `>>`; NEVER overwrite it with Write. Append each finding THE MOMENT you
  have it, one append per finding.
- Each finding under `## Findings` (ABOVE `## PROBED-AND-HELD`): id `<LENS>-n`; CONFIRMED (with
  a repro: input, command, observed vs expected; for a design-text claim, the hand execution
  or model run and the libpcre2 call) or SUSPECTED (what would confirm it); severity (answer /
  speed / size / maintenance / doc / design); effort; blast radius; design line/§ and/or
  file:line at 5cca70e49.
- `## PROBED-AND-HELD`: what you checked that holds, with case counts and witness lengths.
- A one-line verdict for the CLEAN mark / cost text you covered: SOUND / SOUND WITH LISTED TEXT
  FIXES / UNSOUND (soundness); LINEAR AS STATED / FIXES LISTED / SUPERLINEAR (cost).
- Last line of the file: `CRITIC COMPLETE`.
- Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-vlb6 --deliver <your DELIVER file> <lens>`;
  it PASSES only on "lanecheck: DONE rc=0" ("DONE rc=1" is a failure: fix and re-run). Then end.
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs
  no escalation: the CRITIC COMPLETE line in your file is the delivery.
