# COMMON brief: critic round r415, memfn-walkmacro-code (CODE mode)

You are a READ-ONLY critic in an adversarial code review of pcrec's search-code kit (memfn). Read this whole file first, then your own lens brief.

## Scope mandate (binding; root CLAUDE.md MANDATE)
- Work touches ONLY the pcrec repo (/Users/claude/pcrec) and pcrec-bench. You EDIT NEITHER. You never run `make`, any `make test-*`, or a whole suite. You never commit, never create worktrees, never `cd` into worktrees/ in a compound command (use `(cd X && ...)` subshells, `git -C`, absolute paths).
- Your scratch goes ONLY under `/var/tmp/pcrec-claude/scratch/crit-memfn-walkmacro-code/<your-lens>/`. In EVERY shell: `export TMPDIR=/var/tmp/pcrec-claude/scratch/crit-memfn-walkmacro-code/<your-lens>/tmp PCREC_TMPDIR=/var/tmp/pcrec-claude/scratch/crit-memfn-walkmacro-code/<your-lens>` (mkdir it first). NEVER let output land in /Users/claude/pcrec (the main tree), in the review tree, or in /tmp. Never touch /Users/fdicostanzo.
- Kill a process only with `/Users/claude/pcrec/scripts/safekill PID`; NEVER `pkill -f` / `pgrep -f`.
- PCRE2 SOURCE is never opened by you (D181). libpcre2 the LIBRARY (/opt/homebrew/lib/libpcre2-8) may be linked as an oracle.
- Any pcrec compile of a GENERATED or growth family runs under `/Users/claude/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- cmd`; a single hand pattern may use `timeout 60`.
- The Mac's suite lock (/Users/claude/pcrec/worktrees/.mac-suite.lock) is NOT yours to take. If you need a run longer than ~10 minutes of CPU, write what you need into your findings file as SUSPECTED with the exact command, and the coordinator runs it.

## The subject
- SUBJECT = `1bec7f47ebf34ce7cb6929808cb336f1f9da89b7` (branch lane/memfn-r64u2p). R-64 unit U2': the window search's byte walk written, in the DEFAULT output, as a named file-scope MACRO `#define <UP>_MF<h>_WV(<H>s, <H>n, <H>c) <find text>` with the statement naming it `<UP>_MF<h>_WV(<H>s, <H>n, <H>c) `; `--memfn=no-walk-vector` restores today's inline text.
- BASE = `1c85db268` (the lane's parent = origin/main 3a139fb2d + docs only). Compiler code (`src memfn/src cli lib`) changed only in 69d209b6b; later commits touch tests, scripts, docs.
- Read the change with: `git -C /Users/claude/pcrec diff 1c85db268 1bec7f47e -- <paths> <EXCLUDES>` where EXCLUDES is given below. Read files at the freeze with `git -C /Users/claude/pcrec show 1bec7f47e:path`, or in the REVIEW TREE (below), never in /Users/claude/pcrec's working tree (its checkout is another commit).
- REVIEW TREE (SUBJECT, built, gcc-16): `/Users/claude/pcrec/worktrees/crit-memfn-walkmacro-code` (`build/pcrec`, `build/pcrec-harness`, `build/libpcrec.a`). Read-only.
- BASE TREE (built, gcc-16): `/var/tmp/pcrec-claude/scratch/crit-memfn-walkmacro-code/base` (a git archive export, no .git).
- U2NOW TREE (built): `.../u2now`: BASE export + U2's kit writer `git diff 794c3c778 2ec23723d -- memfn/src` applied: U2's walk FUNCTION in the default output, at today's base. It is the census's deciding reference (ruling R-2).
- PLANTS (built, one per sabotage row of the subject, edits applied with exact SAB_COUNT, binary deleted before rebuild): `.../plants/<ID>/tree/build/pcrec` for S5665, S5667, S5890, S5891, S5899 (S5899 is a test-script plant: its tree's `tests/codegen/run_facts_checks.sh` carries it). Each row's SAB_REACH has been run by the coordinator on plant and clean: every REACH discriminates (plant vs clean differ).
- pcrec-bench: NOT on this Mac normally; a read-only clone of github HEAD (0f301924, 412 patterns, the same count as the x86 box read) is at `.../bench/pcrec-bench` (patterns `bench/*/patterns/*.rx`). Read only.

## The run kit (`/var/tmp/pcrec-claude/scratch/crit-memfn-walkmacro-code/kit/`)
- `kit/pc TREE [pcrec args]` runs a tree's compiler; TREE = `base | subject | u2now | plant:S5890` etc. E.g. `kit/pc subject -p rx -o OUT/rx.c --pattern '\d{8}' --no-captures`. `--emit-facts` prints to stdout and takes no `-o`.
- `kit/side.sh OUTDIR 'PATTERN' [args]`: emits base, subject default, and subject deny (`--memfn=no-walk-vector`) under the SAME basename `rx.c` in three dirs, and prints whether deny == base byte for byte and the default-vs-deny changed-line count.
- `kit/mc.sh CC LEVEL FILE.c`: the census's machine-code reading (`-shared -fPIC`, `objdump -d --no-show-raw-insn`, addresses and `+0x` offsets cut, constant install name). Compare two arms by diffing its output for files of the SAME basename in two dirs. CC = `gcc-16` (GNU gcc 16 for arm64) or `clang` (Apple clang). Plain `gcc` on this Mac is Apple clang.
- `kit/apply_plant.py SABFILE TREE` (coordinator's; you do not build plants).
- Pass patterns in SINGLE QUOTES or via a file; check the `Pattern:` header of every emitted file you cite before claiming a byte-identity or a route.
- x86 compilers are NOT on this Mac. `-fmemfn-simd=...` targets can still be EMITTED as text for any target (`build/pcrec --list-cpu-targets`).

## The promise (read in this order)
All read-only copies in `.../R/`:
1. `R/walk_vector.md` (= SUBJECT's docs/design/memfn/walk_vector.md, REVISION 4.1): §0 whole (the macro form, §0.2 the argument rule and its check, §0.3 no parentheses, §0.4 the two proofs and the rev-4.1 erratum (U2NOW), §0.5 the level choice (U3's, not built here), §0.6 writers, §0.7 the readers re-aimed, §0.8 what of U2 is kept), §6 (U2''s check list and the sabotage table rows S5665, S5666, S5667, S5890, S5891, S5899), §9.2 and §9.4 (U2''s files and spec hunks).
2. `R/D240.md`: D240 and its addendum 1 (the owner's ruling).
3. `R/requests_R64_walk_function_default.md`: main's need and done-when.
4. `R/r64u2p_rulings.md`: the kit manager's rulings TO the lane (R-1..R-6). These BIND.
5. Main's two message rulings, recorded in a ledger you are denied, quoted by the design §0.2: "every argument is a plain variable name, never an expression; a checked rule" and "token equality needs no parentheses round parameters, or comparing with them removed; the kit's choice".
6. The design review r414's rulings (binding, quoted): every disposition of r414 accepted; "Verdict: REVISE (rev 4.1), then U2' builds"; main accepted the C18 amendment as (P), landing with U3; sabotage ids S5890, S5891 (argument shape), S5892, S5893 (C18 lint, U3); x86 gcc 15.2 and clang 21 join the census at the code step on the same rows. (Nothing else of r414 is given to you, by design.)
7. House rules: `docs/dev/guide/README.md`, `coding.md`, `style.md`, `architecture.md`, `critics.md` (read at SUBJECT via git show or the review tree). D80 (spec in the same change), D207 (abi vs (B) re-pin), D174 (a caller line says what it turns off), K35 (populations counted), learnings §3 (`docs/dev/learnings.md`). memfn/CLAUDE.md and memfn/NOTES.md for the kit's rules. Read every ruling file (decisions.md, plan.md) via `git show 1bec7f47e:path`.
8. EVIDENCE already run (copies in `.../evidence/`): `evidence/mac/` (the Mac census at de44e34dc: verdict.txt, rows.tsv, tokens.tsv, census.tsv.gz, README.txt) and `evidence/x86/` (the x86 census run by main on the Linux box: verdict.txt, rows.tsv.gz, tokens.tsv.gz, census.tsv.gz; from origin/lane/u2pcensus-x86 @ 411031b9b). `evidence/sab_reach.txt` (the lane's REACH record). A census verdict is the tool's LAST LINE (`CENSUS COMPLETE PASS|NOT-PASS`); an exit code is not evidence. The census tool is `tests/memfn/timing/u2p_census.py` (+ `u2time_lib.py`, `u2p_census_job.sh`).

## DENYLIST (do not open, grep or diff; D27 applied to review)
- `docs/dev/lanes/r64u2p_report.md`, `docs/dev/lanes/r64u2p_deliver.txt` (on any branch or tree);
- `memfn/docs/journal.md`, `memfn/docs/responses.md`, `memfn/docs/wake.md`;
- ALL of `docs/dev/reviews/` (every review file and dir);
- `git log` BODIES beyond subject lines (use `--format='%h %s'`); job logs; the box queue;
- every worktree under /Users/claude/pcrec/worktrees/ other than the review tree `crit-memfn-walkmacro-code` (in particular `worktrees/r64u2p`, the lane's live worktree);
- `/var/tmp/pcrec-claude/scratch/` dirs other than this round's: in particular `r64u2p/`, `crit-memfn-walkmacro-design/`, `u2page/`, `u2time*`, `crit-memfn-u2code/`;
- this round's `.coord/` dir, and other critics' lens dirs.
- PATHSPEC for every git diff/grep: `-- . ':!docs/dev/lanes/r64u2p_report.md' ':!docs/dev/lanes/r64u2p_deliver.txt' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md' ':!memfn/docs/wake.md' ':!docs/dev/reviews'`.
- PLAIN grep -r over the review tree: add `--exclude=journal.md --exclude=responses.md --exclude=wake.md --exclude=r64u2p_report.md --exclude=r64u2p_deliver.txt --exclude-dir=reviews`.
- Lane evidence dirs of EARLIER lanes (`docs/dev/lanes/r64rev4_evidence/`, `r64rev31_evidence/`, ...) and `docs/dev/lanes/r64u2p_evidence/` are readable. Deliver/lanes files are INPUTS, never written.

## Budget
- TOTAL per critic: 1,500 pcrec compiles and 600 C compiles (cc -c / -shared). A BASE/SUBJECT pair counts 2. Any matrix you run: write its PRODUCT beside the cap in your file before running it.
- Parallelism: at most 4 concurrent processes (`xargs -P4`); the box is shared.

## Output format
- Your findings file is PRE-CREATED for you with its headings: APPEND to it (Edit tool, or a shell `>>`/heredoc append). NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty).
- Append each finding THE MOMENT you have it, one append per finding, under `## Findings` (ABOVE `## PROBED-AND-HELD`).
- Each finding: id `<LENS>-n`; CONFIRMED (with a repro: input, exact command, observed vs expected) or SUSPECTED (what would confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; file:line (at SUBJECT) or §. A finding against a ruled D-row or a binding ruling cites it and argues, or drops.
- `## PROBED-AND-HELD`: what you probed that held, with case counts.
- Last, write the line `CRITIC COMPLETE` under `## End`, then run `/Users/claude/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-claude/scratch/crit-memfn-walkmacro-code --deliver /var/tmp/pcrec-claude/scratch/crit-memfn-walkmacro-code/<lens>.deliver <lens>`. It passes ONLY on "lanecheck: DONE rc=0" ("DONE rc=1" is a failure: fix the form and re-run).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the CRITIC COMPLETE line in your file is the delivery. If a harness rule refuses your findings-file append, SendMessage your findings to the coordinator at once, marked relayed; do not route around the refusal.
- Write scratch only under your own lens dir.
