# COMMON brief: critic round r217 memfn-classjump2 (DESIGN, RE-CHECK of a revision)

Read all of this before your own prompt. Your prompt gives your ONE question.

## Scope mandate (binding)

- Touch ONLY the pcrec repository, READ-ONLY. You never edit, commit, branch, stash or check out anything in it,
  and you never run `make` or any suite (`make test`, mech, batteries). pcrec-bench: read-only, and you should not need it.
- Write ONLY under your own lens dir `/var/tmp/pcrec-claude/scratch/crit-memfn-classjump2/<lens>/` (never /tmp, never
  the repo, never another lens's dir). Set `PCREC_TMPDIR=<your lens dir>` in every command that runs a subject script.
- Never `cd` into a `worktrees/` path in a chained command (a hook blocks it): use absolute paths, `git -C`, or a
  `(cd X && ...)` subshell. Bound uncertain commands with `timeout` (on this Mac bare `timeout` is GNU coreutils).
  Kill only with `/Users/claude/pcrec/scripts/safekill PID`, never pkill/pgrep -f.
- THIS IS THE MAC (aarch64, M1 Max): `gcc-16` = GNU gcc 16, plain `gcc` = Apple clang. The coordinator holds the Mac
  suite lock for the whole round; you do NOT take it and you do NOT time anything (no timing batches, no `time.sh`).
- Pass regex patterns in SINGLE quotes or via a file; check the `Pattern:` header of every emitted file you cite.

## Subject (frozen)

- `docs/design/memfn/class_jump.md` **rev 2** and its evidence dir `docs/design/memfn/class_jump/`, at commit
  `c5f7a1bdf46626de454b6446eb37437773996318` (branch lane/classjump2 = origin lane/memfn-classjump). This is a RE-CHECK:
  rev 2 answers review r216 BY ID in its §R2 table and in place (tags `[r216 F<n>]`).
- READ-ONLY copies (use these): `R=/var/tmp/pcrec-claude/scratch/crit-memfn-classjump2/R`
  - `$R/subject/docs/design/memfn/class_jump.md` (rev 2) and `$R/subject/docs/design/memfn/class_jump/` (evidence);
  - `$R/subject/rev1_to_rev2.diff` (the doc's diff from rev 1 at 72ac356ea, the reviewed revision);
  - `$R/r216/docs/dev/reviews/2026-12-10-r216-memfn-classjump.md` (the previous review WITH its binding RULING section)
    and its dir (critic texts, `verify.md`, RULINGS.md with R-1..R-8 verbatim). r216 is NOT denied: you verify rev 2's
    answers to it;
  - `$R/RULINGS_r217.md` (R-9..R-12 verbatim, and main's later message; READ IT);
  - `$R/decisions_at_freeze.md` (= `git show c5f7a1bdf:docs/dev/decisions.md`); `$R/plan_main_at_freeze.md`.
  Any other repo file: read it with `git -C /Users/claude/pcrec show c5f7a1bdf:<path>` (never the live main tree).
- **Review tree** (the subject commit, BUILT with `make CC=gcc-16` by the coordinator; read and run, never build):
  `T=/Users/claude/pcrec/worktrees/crit-memfn-classjump2` — `$T/build/pcrec` is "W's build/pcrec" the subject means.
  `$T/docs/design/memfn/class_jump/` and `$T/docs/design/memfn/classscan/` are runnable copies of the evidence
  (identical to the subject commit). Its kit sources: `$T/memfn/src/` (window_*.c, window.h, finder.c, ...).
  The build lands on the kit branch, so the review tree IS the build tree; main HEAD (e11c5f4ef) is not the build tree.

## Rulings in force

The r216 RULING section; R-1..R-12 (`$R/RULINGS_r217.md`); D147 (+ add. 8.1, 8.2), D149, D155, D202, D204 add. 1,
D207, D77, D144 add. 1 (and D176 Q2, D174, cited by the subject), all in `$R/decisions_at_freeze.md`. A finding
against a ruled D-row or R-n cites it and argues, or drops. ONE lens (BYID) verifies owner quotes word for word;
the others cite them without re-checking.

## Denylist (never open, grep or diff these)

- `docs/dev/lanes/classjump2_*`, `docs/dev/lanes/classjump_*`, `docs/dev/lanes/classscan_*` (the lanes' reports);
- `memfn/docs/journal.md`, `memfn/docs/responses.md`: exclude from EVERY git diff/grep:
  `git ... -- ':!memfn/docs/journal.md' ':!memfn/docs/responses.md'`; plain grep: `--exclude=journal.md --exclude=responses.md`.
  (The subject cites "memfn/docs/journal.md 2026-11-20 20:35" for Linux job 711's LOSS; take that as quoted.)
- `git log` bodies beyond subject lines; job logs; other worktrees under /Users/claude/pcrec/worktrees/ except the
  review tree `crit-memfn-classjump2`; the box queue; `/var/tmp/pcrec-claude/scratch/` dirs other than this round's;
  and this round's `.coord/` dir.

## Run kit

- ONE splice case (the subject's own real-artifact splicer; `jsplice.py` reads the text block between the
  `splice-text` markers in the DOC you pass, so you can pass a MUTATED copy of the doc as DOC):
  ```
  CJ=$T/docs/design/memfn/class_jump
  WD=<your lens dir>/w CJ_PCREC=$T/build/pcrec [WIDTH=4095] timeout 300 bash $CJ/jsplice_one.sh DOC 'PATTERN' ROW ALPHABET TRIALS MAXN [--fact rev1] [--win A B --base R] [--w 16|32 --head H]
  ```
  ROW: `J-loop J-front J-rev 4a/F-v 4a/F-lane 4c/F-v 4c/F-lane P/J-front`. Prints `admit ... | runs R mismatches M`,
  `decline <reason>`, or `not-D-hors` (the site is not a D-hors cover site; K > 32 needs `WIDTH=4095`). The driver
  `jdrv.c` compares find-all answers of the spliced artifact with the unmodified `-p ro` artifact at every resume,
  with guard pages. Read `jsplice.py`'s header for what it reads from the artifact. Example (verified by the
  coordinator): `'[0-9a-f]{20}' J-front 0123456789abcdefZ 2000 80` -> `admit ... runs 3619 mismatches 0`.
- Rendered artifacts: `$T/build/pcrec -p ro -o OUT.c --pattern 'P'` (add `--window-search-width=4095` for wide
  sites, `--emit-main` for a driver). The subject's other harnesses: `oracle.sh` / `oracle_x86.sh` (study-function
  oracle over `classscan/oracle_gen.py` cases), `premise.sh`, `decide.py`, `poshead.py`, `tables.py`. Oracle cases
  already generated: `/var/tmp/pcrec-claude/scratch/crit-memfn-classjump2/R/cases.bin` (see below) — or generate
  your own with `python3 -I $T/docs/design/memfn/classscan/oracle_gen.py OUT.bin SEED`.
- python3 `re` is the answer oracle for these patterns where you need one beyond the `-p ro` artifact.

## Coordinator's re-run of the committed evidence (at the freeze; an exit code is not evidence, read the last lines)

- `oracle.sh` (NEON): every versions line `mismatches 0` at heads default/0/1/4/7; the mutant lines are byte-identical
  to the committed `oracle_run.txt` (28 MUTANT lines: 23 killed, 5 SURVIVED).
- `oracle_x86.sh` (Rosetta AVX2): heads 0/2/4 `mismatches 0`; 5 MUTANT lines, 5 killed; identical to the record.
- `premise.sh`: identical to `premise_run.txt` (rev 1's text: the two hole sites mismatch under every spelling,
  control `[0-9a-f]{16}` 0).
- `decide.py` over `out/rev2_g16_{1,2}.txt` + `out/rev2h64_g16_{1,2}.txt` with `--counts count_run.txt --w 16`, and
  `poshead.py` over `out/poshead_g16_{1,2}.txt`: byte-identical to `out/decide_g16.txt` / `out/poshead_g16.txt`.
- `jsplice.sh` full battery: re-run IN PROGRESS by the coordinator (do not re-run the whole battery yourself; run
  your own cases). The committed record is `class_jump/jsplice_run.txt`.

## Budgets (stated once; per-lens caps are inside these)

- Splice cases (each = 2 pcrec compiles + 1 gcc-16 build + one driver run): SPLICE-J <= 700 cases, SPLICE-4 <= 700
  cases; MEAS 0; L0JOB <= 50 (plus ONE rehearsal run of the L0 job, see its prompt); BYID <= 50 compiles.
  TRIALS x MAXN per case: keep TRIALS <= 20000 and MAXN <= 4*K+40.
- No timing by anyone.

## Assignments (each drill topic belongs to ONE lens)

- SPLICE-J: the scalar text (STATE/HEAD/J-loop/J-front/J-rev/PROVED/TEST/NEXT) and POS-HEAD, hand-executed with every
  kept guard; the splicer's FIDELITY (does `jsplice.py` splice the doc's text and decide the doc's admission fact);
  an INDEPENDENT hole/shape population from §1.4's facts.
- SPLICE-4: arm 4's text (@4a/@4c, @F-v/@F-lane, heads, W 16/32) on real artifacts; the §2.3 bytes-read bounds
  (complexity); and ALL PLANTS of the round (the doc-text mutants M1-M10, MP1-MP3, the oracle mutants' EQUIVALENT
  claims, the §5.3 sabotage rows' witnesses: can each fail?).
- MEAS: every re-derived constant and decision (JUMP_V_K_MIN, JUMP_HEAD, F/c_s/c_b/K_derived, composition, F-v vs
  F-lane, Q-1, Q-2, POS-HEAD's reading) recomputed by its script from stated cells; text-vs-script; first-match
  drills on constructed outcomes; the REFERENCE of every ratio; the cards §4.3.
- L0JOB: the queued Linux job (`linux_job.sh` + what it calls) as a measurement harness: final, can it fail, is the
  timed thing the gated thing. URGENT lens.
- BYID: every r216 id answered in §R2 AND in place; fix-induced traces; the rulings (R-9..R-12 and main's later
  message, hand-mapped); owner quotes; the r216 verifier's numbers vs rev 2's; the two standing questions (sibling of
  a family; general form + unlocks).

## Output format

- Your findings file ALREADY EXISTS (pre-created by the coordinator, with headings): APPEND to it (Edit, or a shell
  `>>` append) and NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write). Append each
  finding THE MOMENT you have it, one append per finding.
- Each finding: id `<LENS>-n`; CONFIRMED (with a repro: input, exact command, observed vs expected) or SUSPECTED
  (what would confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius;
  file:line or §. For a by-id verdict, say ANSWERED / PARTIAL / NOT per id.
- State the MINIMUM WITNESS LENGTH (subject length / K / site shape) your probes reached: a 0/0/0 below a witness's
  length is not evidence.
- End the file with `## PROBED-AND-HELD` (what you tested that held, with case counts) and finally the line
  `CRITIC COMPLETE <lens> <time>`.
- Then run `/Users/claude/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-claude/scratch/crit-memfn-classjump2 --deliver
  /var/tmp/pcrec-claude/scratch/crit-memfn-classjump2/<lens>.deliver <lens>`; it passes only on
  "lanecheck: DONE rc=0" ("DONE rc=1" is a failure: fix what it names).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the
  `CRITIC COMPLETE` line in your file is the delivery. If your file append is REFUSED, SendMessage your findings to
  `crit-memfn-classjump2` at once, marked relayed.
