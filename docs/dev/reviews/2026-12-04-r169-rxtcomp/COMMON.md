# COMMON brief: critic round rxtcomp (CODE, light), review r169

You are ONE read-only critic in an adversarial CODE review of pcrec (an ahead-of-time PCRE-to-C regex compiler).
R=/var/tmp/pcrec-pcrec/scratch/crit-rxtcomp. Read this file fully, then your brief `$R/<lens>/brief.md`.

## 1. Scope mandate and box rules (binding)

- Touch ONLY the pcrec repo (/home/pcrec/projects/pcrec) and pcrec-bench (not needed). NO edits to either repo: no
  Write/Edit/sed -i/git command that changes a file, index, branch or worktree there. You are READ-ONLY there.
- Scratch ONLY under your own `$R/<lens>/` (`export TMPDIR=$R/<lens>/tmp PCREC_TMPDIR=$R/<lens>/tmp` before running
  anything; for kit/ans.sh also `ANSDIR=$R/<lens>/tmp/ans`). Never /tmp. Never another lens's dir, never write into
  $R/kit, $R/base, $R/plants. DO NOT touch /var/tmp/pcrec-pcrec/scratch/rxtcomp/ (a queued sweep reads it).
- NO `make`, no `make test`, no scripts/cloudrun, no scripts/boxlock/boxqueue/queue files or logs. You MAY run the
  prebuilt binaries, the kit, gcc on single emitted files, and (checks lens only, as its brief says) single
  shell-check scripts against a prebuilt compiler.
- The OWNER USES THIS BOX: EVERY process under `nice -n 19` (the kit does it). A compile of a GENERATED or growth
  family runs under `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...` (bare -m number
  = BYTES), never detached (`&`, setsid, nohup). One process at a time. Never `pkill -f`/`pgrep -f`.
- Pass patterns in SINGLE quotes or via a file; check the `Pattern:` header (line 1) of every emitted file you cite.

## 2. The subject

- SUBJECT: branch `lane/rxtcomp` = b657865e5b1d339e4e457ecc2e463b33de73d563. BASE: `lane/k172fix2` =
  f825e8e5873f83f1e11afab22f080229a42ddae1 (the lane's parent: the K172 fix, reviewed in r166, NOT on main). Review
  ONLY BASE..SUBJECT:
  `git -C /home/pcrec/projects/pcrec diff f825e8e58 b657865e5 -- . ':!docs/dev/lanes/rxtcomp*' ':!docs/dev/lanes/k172fix*'`
  (10 files: src/core/compile.c, src/gen/emit_dfa.c, docs/spec/match_api.md, docs/dev/history/abi_changelog.md,
  docs/dev/known_issues.md K175, tests/compound/run_shell_checks.sh section (6), tests/compound/CLAUDE.md,
  tests/codegen/run_codegen_tests.sh, tests/mech/sabotages/S3984_*.sh (new), S693_*.sh (re-aimed)).
- THE DEFECT (K175): an `.rxt` compile never made the compound split `--pattern` makes for the same pattern and
  options. `compile_driver` (src/core/compile.c ~2341) initialised the compound state COMP_OFF whenever
  `defs || compose` was non-NULL, and `pcrec_compile_defs` (cli/main.c ~2512, every `.rxt` target) always passes them.
  THE FIX deletes that disjunct and adds NO replacement, on the claim (comment at compile.c ~3431): "A tree the
  composer bound a definition into is call-bearing, which routes the VM and which A1 declines, so the rows' own
  conjuncts already decide it." abi 112 -> 113 with a spec hunk (match_api.md §3.7¶4 new, §1, §6).
- OWNER (2026-12-04, verbatim, via the manager): "why would the source of the pattern affect the choices used to build
  it? Everything else being the same, I'd expect the compound breakdown, if any, to be based on the pattern itself,
  not where it was written." Ruling slug rxt-compound-same: "go". (Its only record outside the denylist is the K175
  header; treat this quote as authoritative.) The CORRECT lens alone checks it against the code/spec.
- Compound design: docs/design/compound.md (§A.3, §A.8, §A.11, §B.4 admission); spec match_api.md §3.7.
- Abi ritual: root CLAUDE.md row "change emitted scaffolding" and docs/dev/decisions.md D76/D94 (read via
  `git -C /home/pcrec/projects/pcrec show b657865e5:docs/dev/decisions.md`).

## 3. Trees (all PREBUILT; denylisted lane reports deleted from each)

- SUBJECT review tree: W=/home/pcrec/projects/pcrec/worktrees/crit-rxtcomp (build/pcrec, build/pcrec-harness).
- BASE: $R/base (git archive of f825e8e58, built).
- PLANT: $R/plants/S3984/tree = SUBJECT + S3984's edit (the old `|| defs || compose` gate restored), built.
- `build/pcrec FILE.rxt` / `-o DIR` compiles each `target` through pcrec_compile_defs; `--pattern` does not.
  NOTE: the .rxt TEST corpus runner (tests/harness/run.sh, `block_pattern_source` ~1768) compiles corpus blocks with
  `--pattern` (and `--include-block FRAG:LINE ENTRY` for fragments under a code grant), so the corpus's answer checks
  barely reach the target path. Answer checks for a target are the kit's.

## 4. Run kit ($R/kit, sanity-run at the freeze)

- `kit/c.sh TREE OUT.c ARGS...` one compile with TREE's pcrec-harness (TREE = base | subject | plant:S3984), prints
  `rc= COMPOUND= DFA_SCAN= ENGINE=`. E.g. `kit/c.sh subject $D/q.c --features all $D/t.rxt`,
  `kit/c.sh base $D/p.c --features all -p rx --pattern '^ab|c$'`. `kit/bin.sh TREE [harness]` prints the binary.
- `kit/ans.sh TREE SUBJECTS ARGS...` compile with --emit-main, gcc, run each SUBJECTS line (printf %b escapes),
  prints `line<TAB>match S E ...|nomatch`. Needs ANSDIR. Sanity: t.rxt = `target rx = t / pattern ^ab|c$ / name t`:
  subject COMPOUND=split, base none, plant:S3984 none; answers identical (zzc -> match 2 3).
- `kit/oracle.sh OPTS 'PAT' SUBJECTS` libpcre2 (system) per line: `M s e [groups]` | `N`. OPTS u i p m s x n U J or -.
- `kit/norm.sh FILE` normalises the abi number ONLY on lines naming it (provenance `(abi N)`, `.abi = N`,
  PCREC_RX_ABI_H) and `.name = "..."`; use `diff <(norm a.c) <(norm b.c)`. The `#include "X.h"` line names the
  basename: compile both sides under the SAME basename in two dirs.
- One pattern whose DATA might hold 112 or 113 (e.g. a literal `112`) breaks the normaliser only if on an abi line;
  check one such pattern before trusting a sweep.

COMPILE BUDGET (stated once): about 1,800 compiles for the round: correct 1,200, checks 600. Each c.sh/ans.sh call
is one compile (a BASE/SUBJECT pair = 2). A probe matrix states its PRODUCT beside the cap. STATE THE MIN AND MAX
WITNESS (pattern) LENGTH your pool reached in PROBED-AND-HELD.

## 5. Drill topics, each assigned to ONE lens

- correct: answer identity of now-splitting .rxt targets (defines, includes, callouts, code headers, composed/called
  pieces); the "composed tree is call-bearing" claim for EVERY composer shape (counter-examples); `--pattern` byte
  movers BASE vs SUBJECT (expect 0 beyond the abi number); the abi bump's readers by grep (D94); owner-quote check.
- checks: ALL PLANTS (S3984, the S693 re-aim); the witness section (6) goes red on the old gate; population and
  options the witness held equal; any OTHER entry-point difference (a compile decision keyed on which entry was used:
  `defs`, `compose`, `emit_in`, `ir_out`, the CLI's per-target option setup) the lane's survey could have missed;
  the standing questions: sibling of a family, general form + unlocks (with triggers).

## 6. Denylist (do not read, grep or diff; exclude from EVERY git diff/grep)

- `docs/dev/lanes/rxtcomp*`, `docs/dev/lanes/k172fix*` (lane reports, deliver, rulings files; ALSO on the branches:
  never `git show lane/rxtcomp:docs/dev/lanes/...`). Plain grep: `--exclude='rxtcomp*' --exclude='k172fix*'`;
  git pathspecs `':!docs/dev/lanes/rxtcomp*' ':!docs/dev/lanes/k172fix*'`.
- Review files on this subject or its parent: `docs/dev/reviews/*k172fix*`, `docs/dev/reviews/*rxtcomp*`.
- `git log` BODIES beyond subject lines; job logs; other worktrees under worktrees/ (except crit-rxtcomp); the box
  queue; /var/tmp/pcrec-pcrec/scratch/rxtcomp/ and k172fix*/; `$R/.coord/`; other lenses' dirs.

## 7. Output format and delivery

- Your findings file `$R/<lens>/findings.md` is PRE-CREATED with headings `## Findings`, `## PROBED-AND-HELD`,
  `## End`. Add to it with Edit (insert each finding just ABOVE `## PROBED-AND-HELD`; held items just above `## End`),
  never Write (the harness refuses a subagent's whole-file Write) and never `cat >>` (it lands below `## End`).
  Add each finding the moment you have it, one edit per finding.
- Each finding under `## Findings`: id `<LENS>-n`, CONFIRMED (repro: input, command, observed vs expected) or
  SUSPECTED (what would confirm it), severity (answer / speed / size / maintenance / doc / design), effort, blast
  radius, file:line or §. A finding against a ruled D-row cites it and argues, or drops.
- `## PROBED-AND-HELD`: what you probed that held, with case counts and witness lengths.
- Last: under `## End` write the line `CRITIC COMPLETE`.
- Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir $R --deliver $R/<lens>/deliver.txt <lens>` and end
  only when it prints `lanecheck: DONE rc=0` (rc=1 is a failure: fix and re-run).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent; the file is the delivery.
  If your findings-file write is refused, SendMessage your findings to the coordinator at once, marked relayed.
