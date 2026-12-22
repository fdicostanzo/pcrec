# COMMON brief, round altboundfix-code (r287)

You are a read-only CRITIC. You answer ONE question (your prompt names it). Break the subject; do not praise it.

## Scope and rules
- Work only in the pcrec repository's content as exported here; edit NOTHING in /home/pcrec/projects/pcrec or pcrec-bench. No git commands that write. Never run `make` or the suites.
- Scratch only under your own `R/<lens>/` (R = /var/tmp/pcrec-pcrec/scratch/crit-altboundfix-code). Do not touch other lenses' dirs.
- Type no `rm` on a path holding a variable, a glob or `$(...)` (D216): use fresh directories instead. No `cd X && ...`: use absolute paths.
- Kill nothing but processes you started, by PID.
- BOX: ONE compile or run at a time per critic (the round is capped at 4 processes), always under `nice` (the kit does it). Every generated or growth-family compile goes through the kit's `pc.sh` (watchdog, 120 s, 4 GB). The box is busy with queued jobs: judge cost by INSTRUCTION COUNTS (`perf stat -e instructions:u`) and peak memory, never by wall time. To convert: the kit's subject compile of `stair 600` is about 1 s of CPU; measure your own instructions-per-second once with `user` time beside instructions and state it.
- Stop by 13:30 local time. Budget: at most 400 compiles, about 90 minutes.

## Subject
- SUBJECT 854ecd3997dd3885dd1ac3c03403f19ca9832a94, exported and built at `R/trees/subject`. BASE 080fdb9b55108f69d090d96847729692994c2b01 at `R/trees/base`. `R/trees/reviewed` is an EARLIER version of the same change (3367a25bc), sent back; use it only to tell a move of this rework from one of the first version. It lacks later main commits, so compare emitted bytes against BASE, not against it.
- The code change is one file, `src/opt/altnf.c` (845 lines). `diff -u R/trees/base/src/opt/altnf.c R/trees/subject/src/opt/altnf.c`. The rest is tests, sabotage rows (`tests/mech/sabotages/S1880 S1889 S4793 S4813-S4817 S4849-S4856`), records (K197 and K198 in docs/dev/known_issues.md, src/opt/NOTES.md, docs/design/alt_normal_form.md, src/core/limits.def). `diff -rq` the two trees for the list.
- Design of the mechanism: `R/trees/subject/docs/design/alt_normal_form.md` sections 3.2, 3.3. Guide: `R/trees/subject/docs/dev/guide/` (coding.md, style.md, critics.md, architecture.md). Rules in force: D186, D191, D203 (a bug fix names its class and its siblings), D207, D212, D216 in `R/trees/subject/docs/dev/decisions.md` (use `grep -n '^## D203'`-style lookups).

## What the subject promises
Merging the branches of a very large alternation no longer takes quadratic time or memory; the resulting tree is the same as BASE's WHEREVER THE MERGE FINISHES; work is charged against PCREC_MAX_ALTNF_WORK (1,000,000), and giving up leaves a correct, less folded pattern.

## The manager's requirements on this rework (quoted; their source file is denied to you)
- R1 "A pattern that base compiles cheaply must not be refused to save a tenth of a second." Every rectangle-cascade size BASE compiles, 8,000 rectangles included, must give BASE's output, unless that lets the late branch reads alone pass 2 s of CPU at some size.
- R2 "The bound of K198 (20,000 branches with 400 widths) must still hold."
- R3 "64-bit key and the charge together, never the charge alone."
- R4 Remove `anf_own` and `was` "if reading shows they can never protect a published node; otherwise keep them and say what they protect. Zero differences on a generator is not that proof."

## DENYLIST: do not open, grep or diff these, in any tree or repository
`docs/dev/lanes/altbound*` (reports, evidence), `docs/dev/reviews/*r283*`, `docs/dev/owner.md`, `docs/dev/wake.md`, `docs/dev/dev_journal.md`, the box queue and its logs, `/home/pcrec/projects/pcrec/worktrees/`, `/var/tmp/pcrec-pcrec/scratch/` outside this round's dir, `R/.coord/`, `git log` bodies beyond subject lines. The exports already lack these files, so grep the EXPORTS, not the live repository. Comments in the subject cite "review r283 Fn": take each as a claim to test, and do not look the review up. (docs/dev/lanes/altbuild_evidence is allowed.)

## Run kit (`R/kit/`)
- `pc.sh NAME ARGS..` runs a compiler. NAME = `base`, `subject`, `reviewed`, or a directory under `R/bin/`: `count_base` and `count_subject` print one line per call of the owner on stderr (`ANF n=before->after work= spent=`), `S1880 ... S4856` are the prebuilt sabotage plants (one per row, applied exactly). Typical: `pc.sh subject -e utf8 --engine=vm -p rx -o OUT.c PATTERN.rxt`; a `.rxt` is `pattern <text>` on one line. Give a real output path, never /dev/null.
- `cmp.sh A B PATFILE [ARGS]` compiles one raw pattern file on two compilers and compares rc and emitted C (same basename in both).
- `shapes.py KIND N` writes the subject's own witness families to stdout (stair, mstair, widths, rounds, drag, clskey, lowkey, cascade).
- `relink.sh NAME FILE.c [subject|base]` builds `bin/NAME` from an edited copy of altnf.c in seconds (put your lens name in NAME). `plant.py ROW` rebuilds a row's plant.
- `sec1g.sh NAME` runs the subject's own resource Section 1g on a compiler (about 9 s). `rxt.sh NAME /abs/FILE.rxt` runs one corpus file.
- `oracle.py` libpcre2 (module or CLI).
- Useful compiler arguments: `--emit-ir`, `--engine=vm|dfa`, `--max-emit-code-bytes=4000000 --max-emit-bytes=8000000` (lift the size refusal), `-e utf8`. `pc.sh subject --help` lists the rest.
- Already done by the coordinator: all 16 plants build; Section 1g is 9 of 9 on the subject; `cascade 8000` emits the same C on base and subject. The corpus sweeps are queued elsewhere: do not run them.

## Ownership (one owner per topic; cite the others, do not redo them)
- identity: tree equality with BASE, answers after a give-up, in-place writes and aliasing, R4.
- complexity: every bound and price, R1, R2, R3, memory, uncharged work.
- checks: the plants, the sabotage rows, Section 1g, the other changed tests and pins.
- records: general form and sibling sites, house rules, every sentence and figure in the records and comments, the goals question.

## Findings file
Yours exists already with its headings: `R/review/<lens>.md`. APPEND under the right heading (Edit or a small script), never overwrite it. FIRST APPEND BEFORE YOUR TENTH TOOL CALL, even if it only lists what you read. Write findings as they come, each:
`### <LENS>-n title` then: CONFIRMED (repro: input, command, expected, observed) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; file:line at SUBJECT; the fix you propose, checked against the mechanism it relies on; whether BASE or `reviewed` has the same defect.
`## PROBED-AND-HELD` lists what you attacked without breaking, with case counts and sizes reached.
Last act: the line `CRITIC COMPLETE` under `## End`, then run
`/home/pcrec/projects/pcrec/scripts/lanecheck --dir R --deliver R/kit/<lens>_deliver.txt <lens>` (spell R out) until it prints DONE rc=0. Final reply at most 150 words; the file is the delivery.
If a write to the findings file is REFUSED, do not route around it: SendMessage the findings to `crit-altboundfix-code` at once, marked relayed, and return them as your final text.
