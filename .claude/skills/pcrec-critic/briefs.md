# Writing COMMON and the per-lens briefs

Read by the coordinator before section 5. COMMON is one file, `R/COMMON.md`; `R` = the round dir. SKILL.md section 5 lists its parts.

## The question

- **BR-1** A brief carries ONE question with at most two sub-parts.
- **BR-2** Brief a lens from the SUBJECT's text, never from the record's or launcher's paraphrase: where COMMON states a rule of the subject (a domain, a numeral form, a scope), it QUOTES the sentence with its line.
- **BR-3** STAGED subject: COMMON quotes every interim wrongness the design accepts for this stage ("wrong there until B") beside the no-abi/no-stamp rulings.
- **BR-4** A claim that a row IS or IS NOT admitted on a cell cites the admission function's inputs from the code (file:line), never stamps alone.
- **BR-5** COMMON names the evidence's ORDER/SWAP switch and asks whether it can fail: one that reverses nothing carrying meaning guards nothing.
- **BR-6** ONE owner each: every named drill topic (by ROOT CONCEPT as well as drill name), the round's PLANTS, and the word-for-word check of the owner's quotes; the others cite the result.
- **BR-7** The subject introduces a STATUS table: COMMON lists its printed RULED worked examples and ONE lens runs all of them through it.
- **BR-8** The subject changes text a function EMITS (a witness, a listing, a rendered form): COMMON lists every caller of that function, found by grep, all assigned to ONE lens; a second consumer is a reader the subject moves.

## Denylist and frozen sources

- **BR-9** State denied files as PATHS EXCLUDED from EVERY git diff and grep, not only in one example: a pathspec (`':!memfn/docs/journal.md'`), and for PLAIN grep an `--exclude=` per file, since `grep -r` ignores pathspecs.
- **BR-10** To deny a plan.md row, locate it by a grep on its tag only (`grep -nE '^ *- \[TAG\]'`; nested rows are indented); never print its neighbours.
- **BR-11** Remove denied files with `git -C <clone> rm` or `find <ABSOLUTE dir> ... -delete`; never `rm` over `$(ls glob)`.
- **BR-12** A ruling whose ONLY record is in a denied ledger (a journal, a responses file): COMMON QUOTES it verbatim, with a ready plain-grep exclude string for that file. Critics read every ruling file via `git show <freeze>:path`, never the live tree.

## Running things

- **BR-13** Single-quote patterns or pass them via a file, and check the `Pattern:` header of every emitted file cited before a byte-identity or route claim.
- **BR-14** State the TOTAL compile cap ONCE, with every per-tool cap shown as a product INSIDE it (`25 patterns x 9 arm sets x 2 encodings x 2 trees = 900 compiles`); a BASE/SUBJECT pair counts as 2. An in-process prototype has its own cap: programs x machines, and a wall time. When the launch caps busy processes, the kit carries a slot wrapper and COMMON names it (r325). A suite's own default run spends the cap too: count it (r416). So does a suite's own pool: `scripts/tests/emit_sweep.py.test` runs up to 6 sweeps x 4 jobs (r449).
- **BR-15** Any pcrec compile of a GENERATED or growth family runs under `scripts/watchdog -s 120 -m 4g -S <lens>`, never bare `timeout` (wall only). Kit wrappers with in-process blow-up checks set `ulimit -v` themselves and never detach (`setsid`, `&`, a daemon): watchdog sums the tree it STARTED. `exec timeout` is tracked; a CHILD `timeout` is NOT (it opens its own process group; r299: 10.8 GB unseen), so under watchdog write `timeout --foreground`.
- **BR-16** Before briefing, compile ONE row of each population column class (an encoding, a flag, an engine) through the kit's helper and assert rc 0; a sweep whose ERR-BOTH count exceeds the known error-row count is a kit failure.
- **BR-17** Rate-sensitive subject: name each rate regime and how to reach it (default prior; `-e utf8` = NONE; `-I tests/findings/adversarial --analysis=uniform` = all-tie, run from the review tree; `-I DIR --analysis NAME` = a real bundle), and compile once with each spelling first. In code mode, compare BASE/SUBJECT emitted C under the SAME basename in two dirs (the C names its basename).
- **BR-18** COMMON quotes the exact re-run command of every evidence script whose README says some rows need an extra argument.
- **BR-19** Each critic states the MINIMUM WITNESS LENGTH ITS POOL REACHED: a 0/0/0 below the witness's length is not evidence.
- **BR-20** On the Mac the COORDINATOR takes the suite lock for a critic's long run (a critic cannot write the lock path).

## Findings files and delivery

- **BR-21** Each critic writes scratch ONLY under its own `R/<lens>/`; nobody copies a revision a lens is denied into `R`. The coordinator's notes (process.md, planted checks, suspicions) live in `R/.coord/`, which the denylist names. Files under deliver/ and lanes are INPUTS, never written. A tool the coordinator built is described by what it does; what was learned building it stays in `.coord/`. The denylist also names the session's own task directory: no glob or search over it.
- **BR-22** In every mode the coordinator PRE-CREATES each findings file with its headings; the critic's last act is a `CRITIC COMPLETE` line under its own `## End` heading (else an empty held section passes lanecheck). Critics APPEND to it (Edit, or a shell append), never overwrite it with Write.
- **BR-23** Write findings as they come, one append each; the first append comes before the tenth tool call, even if it only lists what was read. Each has an id `<LENS>-n`; CONFIRMED (with a repro: input, command, observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; file:line or §. A finding against a ruled D-row cites it and argues, or drops. A cost finding quotes the exact subject (its generator line), not a description of it (r319). An instruction-count finding records its whole gcc command (r327).
- **BR-24** Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD` (which carries case counts) and never under it. Final reply at most 150 words.
- **BR-25** A failed final reply is EXPECTED for a nested agent and needs no escalation: the CRITIC COMPLETE line is the delivery.
- **BR-26** A critic whose findings-file write is REFUSED does not route around it: it SendMessages the findings to the coordinator AT ONCE, marked relayed, and also returns them as its final text; the draft marks that critic "relayed".
- **BR-27** Each critic gets a DELIVER file (`report:` its findings file, with the colon; `sections:` the findings + PROBED-AND-HELD; `nonempty: Findings; PROBED-AND-HELD`; `commit: no`) and ends only after `scripts/lanecheck --dir R --deliver <ABSOLUTE FILE> NAME` prints DONE rc=0. `DONE rc=1` is a failure; COMMON says so whenever a critic or the subject reads a lane gate.
- **BR-28** Every probe changes into its own scratch directory before it creates anything; relative paths in a probe are a brief defect (r324 left two unreadable directories in the main checkout).
- **BR-29** A timing script meant for the box queue is dry-run from a COPY in another directory: boxqueue runs a copy, so `dirname "$0"` finds nothing (r330). One time-critical question goes to one critic first, with its own early delivery.
- **BR-30** A critic's patch is written with `a/` and `b/` paths and applied once by `scripts/borrowtree --patch` before it is cited.
