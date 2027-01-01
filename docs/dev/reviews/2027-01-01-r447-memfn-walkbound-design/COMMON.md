# COMMON brief, critic round r447 (memfn-walkbound-design, DESIGN mode)

You are a read-only critic. Read this whole file first, then your own lens prompt.

## Scope mandate (binding, from the repo's root CLAUDE.md)
- Work touches ONLY the pcrec repository (/Users/claude/pcrec) and its sibling pcrec-bench. READ-ONLY for you: no edits, no commits,
  no `git checkout`/`switch`/`worktree`/`stash`, never run `make`. Read repo content with `git -C /Users/claude/pcrec show <commit>:path`
  and `git -C /Users/claude/pcrec grep ... <commit> -- paths`.
- Your scratch lives ONLY under `/var/tmp/pcrec-claude/scratch/crit-memfn-walkbound-design/<lens>/` (create it). In EVERY shell:
  `export TMPDIR=/var/tmp/pcrec-claude/scratch/crit-memfn-walkbound-design/<lens>/tmp PCREC_TMPDIR=/var/tmp/pcrec-claude/scratch/crit-memfn-walkbound-design/<lens>`
  (mkdir it) and give `mktemp -d` a template under it. Never write to /tmp, /var/folders, /Users/fdicostanzo, or anywhere else.
- No `cd X && ...` chains: use absolute paths, `(cd X; ...)` subshells, or `git -C`. Kill only via `/Users/claude/pcrec/scripts/safekill PID`
  (never pkill/pgrep -f). Never `rm` a variable or glob path.
- Do NOT run any `tests/**/*.sh` or codegen test scripts on this Mac (their bare mktemp writes /var/folders, K287). A python check
  script may be run read-only with `python3 -I` and TMPDIR exported as above, against a copy or prototype tree, never the main tree.
- Never read PCRE2 source. Do not spawn subagents. Do not run timings as evidence (Mac hand probes are DIRECTIONAL at most).
- Any pcrec compile of a generated/growth family runs under `/Users/claude/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...`.
- Budget: at most 1,500 pcrec compiles and 3,000 C compiles per critic (a BASE/SUBJECT pair counts 2). State your matrix's product
  before running it.

## Subject (frozen)
- `docs/design/memfn/walk_bound.md` rev 1, commit f1de0fd1f (branch lane/memfn-r69; one commit on top of main c51bc6c0a).
  READ-ONLY COPY: `R/subject/walk_bound.md` (paths below are relative to `/var/tmp/pcrec-claude/scratch/crit-memfn-walkbound-design/`).
  Also copied there: `R/subject/r69d_evidence_probe.txt`, `r69d_evidence_predictions.txt` (the design's own DIRECTIONAL probe), and
  `r69d_rulings.md` (the lane's rulings file: only R-0, "charter as briefed. Design only, no src change, no timing run.").
- BUILD TREE (where the design would land): main c51bc6c0a (= origin/main). It holds R-72 (landmark walk rotated loop, D258), abi 124;
  abi 125 is reserved for main's unit C. R-67's code is NOT on main: it lives on lane/memfn-r67 (design 09465a29e, code 40810e1a3,
  merge base a8c7020f0). Any cited code that moved between the design's sources and c51bc6c0a is a finding.
- Rulings: read decisions.md at the freeze: `R/decisions_c51bc6c0a.md` (= `git show c51bc6c0a:docs/dev/decisions.md`). Key lines:
  D249 :11013, D252 :11045 (owner: "It can still say \"#if clang\". I just don't want kit using a compiler in its decision tables",
  :11050), D257 :11084, D258 :11095, D155 addendum 1 :9372 (no `#if` in a function that does work), D147 addendum 9 :9117, D207 :10460,
  D76 :5629, D94 :6601, D80 :5804, D77 :5704, D233 :10831. Review r454 F1 (R-72's ruling: the two arms as ONE file-scope macro, used
  once in the body): `R/inputs/r454_review.md`. Never read rulings from the live tree.

## Inputs (read-only copies; the design's cited evidence)
- `R/inputs/requests_R69_sections.md` — the request (the R-69 sections: NEED, DONE WHEN, the protection section). BINDING.
- `R/inputs/walk_loop_rev2.2_09465a29e.md` — R-67's design, which this subject AMENDS.
- `R/inputs/r69why_report.md`, `r69why_cause.md`, `r69why_mkvar.py`; whole evidence dir `R/r69why_tree/docs/dev/lanes/r69why_evidence/`
  (branch origin/lane/memfn-r69why a0458d586).
- `R/inputs/r67time_rule.md`, `r67time_result_README.md`, `r67list_report.md` (main's R-67 timing record; more under
  `git show c51bc6c0a:docs/dev/lanes/r67time_result/...` and `.../r67list_evidence/...`), `r72_objcheck_cmd.sh`.
- `R/u2time_pop.tsv` — R-67's 606-row census population (decode with `proto/r67/tests/memfn/timing/u2time_lib.py`: `unesc`, `args`).

## Run kit (prebuilt; do not rebuild)
- `kit/emit.sh TREE OUTDIR PATTERN [pcrec args]` → `OUTDIR/TREE/a.c` + `a.h` (same basename per tree: diff them directly). TREE is
  - `main`: build/pcrec of c51bc6c0a (today's kit, no WL/WT macros);
  - `r67`: R-67's code 40810e1a3 as built (its gcc arm has LIM at the WINDOW's bound and no stop-path test: this IS the S6075 plant form);
  - `mend`: a PROTOTYPE of §2.3 built on 40810e1a3 by the coordinator: LIM = `S + N` when the stop offset `w->off[w->stop_ix]` is
    <= 0, else `S + (N > d ? N - d : 0)`; `if (!(BOUND)) break; ` (BOUND = `wf_bound`'s text) inserted after `C = (size_t)(P - S);`.
    The `d <= 0 -> S + N` choice is the COORDINATOR's: the text names d = 0 and d > 0 only (§2.2); what it says for d < 0 is yours to
    judge. Source: `proto/mend/memfn/src/window_find.c` (search "PROTOTYPE"), compiler `proto/mend/build/pcrec`.
  The prototype reproduces §2.1's example byte for byte (checked by the coordinator on `\b[P-R]{2}[a-z]\b`).
  NOTE: the prototype sits on R-67's base, NOT on main: R-70..R-72 are absent from it. The design assumes R-67 re-based onto main.
- Trees for reading: `proto/r67/` and `proto/mend/` are full source exports (git archive) of 40810e1a3 (mend edited as above);
  the main review tree is `/Users/claude/pcrec/worktrees/crit-memfn-walkbound-design/` (c51bc6c0a, built).
- Compilers on this Mac: `gcc-16` (GNU, arm64); `clang` (arm64); `clang -target x86_64-apple-macos` (x86, compile-only). There is no
  x86 gcc; Linux (gcc 15.2, clang 21.1.8, Zen 4) is main's box and out of reach: a Linux claim you cannot run is SUSPECTED.
- The emitted `--emit-main` driver: `./a.out SUBJECT` prints `match S E` / `nomatch` (first match only). For find-all write your own
  driver over `rx_search(subject, len, start, spans)` from a.h. Oracle: python3 `re` for the base tier; libpcre2-8 is at
  /opt/homebrew/lib (link `-L/opt/homebrew/lib -lpcre2-8 -I/opt/homebrew/include`).
- Pass patterns in single quotes or via a file; check the `Pattern:` header of every emitted file you cite.
- Coordinator's census (R-67 vs mend over the 606 rows, one compile each): every one of the 365 rows carrying `_WL(` differs in exactly
  ONE line (the gcc arm's WL define); LIM forms: 356 `s + n` (d = 0), 7 at d = 1, 2 at d = 2; the stop-path test is present on all 365.
  File: `.coord/` is DENIED to you; the census summary above is all you get.

## DENYLIST (D27; exclude from EVERY git diff, git grep and plain grep)
`docs/dev/lanes/r69d_report.md`, `docs/dev/lanes/r69d_deliver.txt`, `memfn/docs/journal.md`, `memfn/docs/wake.md`, git log BODIES
(subject lines only: `git log --format=%s`), other worktrees under /Users/claude/pcrec/worktrees/ (except the review tree named
above), the box queue, and this round's `.coord/` dir and other critics' lens dirs. Pathspec form:
`':!docs/dev/lanes/r69d_report.md' ':!docs/dev/lanes/r69d_deliver.txt' ':!memfn/docs/journal.md' ':!memfn/docs/wake.md'`; plain grep:
`--exclude=r69d_report.md --exclude=r69d_deliver.txt --exclude=journal.md --exclude=wake.md --exclude-dir=.coord`.
The lane's deliver/report files are INPUTS you never write. `docs/dev/lanes/r69d_evidence/` IS allowed (copied to R/subject/).

## Output format
- Your findings file is PRE-CREATED at `<lens>.md` in the round dir with its headings. APPEND to it (Edit tool, or `cat >>`);
  NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write and the file stays empty). Append each finding
  the moment you have it, one append per finding.
- Each finding under `## Findings`: id `<LENS>-n`; CONFIRMED (repro: input, command, observed vs expected) or SUSPECTED (what would
  confirm it); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; the subject's § or line.
  A finding against a ruled D-row cites it and argues, or drops.
- `## PROBED-AND-HELD`: what you tried that held, with case counts, and the MINIMUM witness length / population your probes reached.
- Last, under `## End`, the line `CRITIC COMPLETE <lens>`. Then run
  `/Users/claude/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-claude/scratch/crit-memfn-walkbound-design --deliver /var/tmp/pcrec-claude/scratch/crit-memfn-walkbound-design/<lens>.deliver <lens>`
  — it PASSES only on "lanecheck: DONE rc=0".
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation: the CRITIC COMPLETE line is
  the delivery. If your findings-file append is REFUSED, put the findings in your final reply (marked relayed) instead.
- Drill ownership (one lens each): answer identity / hand-execution of the loop text = SOUND; the T rule, draws and timing rule =
  SIM; the shape check, S6075 and every other sabotage row = CHECKS (the ONLY lens that plants); rulings, abi, spec, request coverage,
  owner-quote verification = RULES (the one lens that checks owner quotes word for word); clang/gcc object equality and the fold
  census = OBJECTS. Cite, do not redo, another lens's area.
