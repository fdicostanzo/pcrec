# COMMON brief — critic round r196 `u3s2` (CODE mode, before landing)

Read this whole file first, then your own brief (`brief_<lens>.md`).

## Scope mandate (binding)
- Touch ONLY the pcrec repo at /home/pcrec/projects/pcrec, READ-ONLY. Nothing in pcrec-bench. No other directory
  on this machine except your own scratch below.
- Write ONLY under your own dir `/var/tmp/pcrec-pcrec/scratch/crit-u3s2/<lens>/` and your pre-created findings file
  `/var/tmp/pcrec-pcrec/scratch/crit-u3s2/<lens>.md`. Set `CRIT_SCRATCH=/var/tmp/pcrec-pcrec/scratch/crit-u3s2/<lens>`
  when you call the kit (its temp dirs go there).
- Critics are read-only: NEVER run `make`, `make test`, a suite runner (`tests/*/run_*.sh`), mech
  (`run_sabotage_matrix.sh`), `emit_sweep.py`, or anything under `scripts/boxlock`/`boxqueue`. The box is busy with the
  subject's own validation: keep probes SINGLE-PATTERN compiles. You MAY replicate a suite's individual witness commands
  by hand (copy the one compile + grep/cmp line out of the runner) against a tree or plant binary.
- Never edit either repo, any tree under the round dir (`base/`, `plants/`, the review worktree), or any brief/deliver
  file (they are INPUTS). Never `git checkout`/`commit`/`stash`.
- No `cd` into `worktrees/...` (a hook blocks it): use absolute paths, `git -C DIR`, or a `( cd X && ... )` subshell.
- A compile of a GENERATED or growth family runs under
  `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- ...` (the kit already does this). Never detach.
- COMPILE BUDGET: at most 600 pcrec compiles per critic in total (a BASE/SUBJECT `cmp` pair = 2). State any matrix as a
  product inside that cap (e.g. `6 patterns x 8 flag sets x 2 trees = 96`).
- Pass patterns in SINGLE QUOTES or via a file. Before reporting a byte-identity or route claim, check the `Pattern:`
  header of each emitted file you cite (shell quoting has eaten `\b` before).

## Denylist (D27 applied to review) — never read, grep or diff these
- `docs/dev/lanes/u3s2_report.md`, `docs/dev/lanes/u3s2_rulings.md`, `docs/dev/lanes/u3s2_deliver.txt`
- commit message BODIES (use only `git log --format='%h %s'`); `docs/dev/dev_journal.md` (its 2026-12-08 entries are
  denied; simplest: do not read the journal); job logs; the box queue; other worktrees under `worktrees/`;
  `/var/tmp/pcrec-pcrec/scratch/crit-u3s2/.coord/` and any other critic's dir.
- Git pathspec excludes for EVERY git diff/grep:
  `':!docs/dev/lanes/u3s2_report.md' ':!docs/dev/lanes/u3s2_rulings.md' ':!docs/dev/lanes/u3s2_deliver.txt' ':!docs/dev/dev_journal.md'`
- Plain grep excludes: `--exclude=u3s2_report.md --exclude=u3s2_rulings.md --exclude=u3s2_deliver.txt --exclude=dev_journal.md --exclude-dir=.coord --exclude-dir=worktrees`
- ALLOWED (not denied): the committed evidence dir `docs/dev/lanes/u3s2_evidence/` (sweeps.sh, reachsim.sh, the
  sweep tails, reachsim_before/after.tsv).

## The subject
- Branch `lane/u3s2` frozen at `785062c8655c4ce65a4db3c0734fde4e903450fb`. BASE = `fedd0274582b39fe0d1b0ba23f7bf975e57a86cc`
  (the lane's parent). Main at the freeze = 5420f4494 = BASE + plan/journal-only commits.
- Commits (subjects only): 7a0a8f4b9 the public deny `-fno-long-lookaround-dfa` (bit 58, D206) and row 2's `-fprefilter`
  yield; 22857c57c re-aims ("every check that means the VM path carries the deny"); e3df7b0e1 report (DENIED); 785062c86
  R-1 applied (the simulated-flip probe run and sweep tails committed as evidence).
- See the change: `git -C /home/pcrec/projects/pcrec diff fedd02745 785062c86 -- . ':!docs/dev/lanes/u3s2_report.md' ':!docs/dev/lanes/u3s2_rulings.md' ':!docs/dev/lanes/u3s2_deliver.txt' ':!docs/dev/dev_journal.md'`
  Code: lib/pcrec.h (bit 58), src/core/axes.def (the axis row), src/parse/ctxnode.c (row 2's `deny` cell, the new
  `yields_to` column, `look_row_admits`), src/core/internal.h (`PcrecLookRow.yields_to`; `pcrec_harness_lever_name`
  DELETED), src/dump/axes_dump.c (`--list-axes` row 2 prints the deny, the lever text dropped),
  src/core/harness_levers.def (comment). Spec: docs/spec/tuning.md §2.57 (new), §2.32 row 2 + ¶2, §2.5¶11, the
  flags table; docs/spec/registry.md §6 `cli_flag` row, §7¶5. Tests: tests/core/run_core_tests.sh (lever leg),
  tests/lookaround/run_product_record.sh, tests/registry/{axes_registry_check.sh, registry_check.c,
  run_registry_tests.sh (pin 249 -> 251)}, tests/ucp/run_ctxnode_tests.sh, tests/ci/cloud_axes_shards.tsv; sabotage rows
  S4423, S4424 (new), S3953 (DELETED), S3898 (REACH_POP re-aimed), S126 (re-anchored), and 13 rows whose SAB_REACH gained
  the deny: S342 S3686 S3688 S370 S3718 S3719 S371 S372 S495 S504 S605 S609 S746.
- THE CHARTER: docs/design/checkers.md section "U3: the default flip" REVISION 11.1, **Step 2** (read at SUBJECT:
  `/home/pcrec/projects/pcrec/worktrees/crit-u3s2/docs/design/checkers.md`; `grep -n '^\*\*Step 2' ` gives the block, about
  12 lines through "Green: `make test` ..., `make cloud-check`."). Also `grep -n 'THE IDENTITY TWIN\|yields_to\|FLAG-DERIVED STAMPS'`.
- THE OWNER'S RULING: D206 (`git -C /home/pcrec/projects/pcrec show 5420f4494:docs/dev/decisions.md | grep -n 'D206'`).
  Verbatim: "Deny tier: a public. ... Deny spelling: -fno-long-lookaround-dfa". Decision (2): "The deny is PUBLIC (a new
  option bit) and spelled `-fno-long-lookaround-dfa`, covering §2.32 row 2 only (row 1, the one-character context node, is
  untouched)."
- THE MANAGER'S RULING TO THE LANE (quoted verbatim; its file is denied): "R-1: (a) the 13 moving SAB_REACH probes (found
  by a simulated-flip run; S901 UNREACHED declared) gain the deny; (b) the suite rows 6.3 names explicitly; (c) the two-arm
  lever-vs-default checks become lever vs lever+deny. The ~60 sabotage-suite witnesses stay step 4's survivor count (6.3's
  own binding)."
- Rulings frozen: decisions.md / plan.md at main 5420f4494. Read rulings with `git -C ... show 5420f4494:path`, never the
  live tree.
- STAGED SUBJECT: the `product` row is reached ONLY under the test-only lever `--harness=product` (accepted only by
  `build/pcrec-harness`) until step 4. So at this step the deny is a DEFAULT NO-OP by design; "lever + deny == today's
  default" is the step's identity. That the public flag changes no artifact without the lever is DECLARED (tuning.md
  §2.57¶2 last sentence); do not report it as a finding by itself.

## The guide (rules you review against)
docs/dev/guide/README.md, coding.md, style.md, critics.md, architecture.md (at SUBJECT); docs/dev/learnings.md §3 for
checks; root CLAUDE.md rows on D80 (spec in the same change) and D174 (names describe behaviour).

## Trees and the run kit (all prebuilt; you build nothing)
- Review tree (SUBJECT, built): `/home/pcrec/projects/pcrec/worktrees/crit-u3s2` (`build/pcrec`, `build/pcrec-harness`).
- BASE tree (clean `git archive` build of fedd02745): `/var/tmp/pcrec-pcrec/scratch/crit-u3s2/base` (`build/pcrec`,
  `build/pcrec-harness`; BASE knows no `-fno-long-lookaround-dfa`).
- Plants (planted SUBJECT compilers; each built from the row's own SAB_FILE/BEFORE/AFTER with an exact-count apply):
  `/var/tmp/pcrec-pcrec/scratch/crit-u3s2/plants/<ID>/tree/build/{pcrec,pcrec-harness}` for S4423, S4424, S3898, S126,
  and three plants: V1 (ONLY row 2's deny ignored: `r->deny != PCREC_NO_LONG_LOOKAROUND_DFA &&` added, row 1's deny kept),
  V2 (row 2's `yields_to` DATA cell set to 0, the test intact), V3 (row 2's `deny` DATA cell set to 0, the test intact).
  Each V plant's exact edit: `plants/V<n>/PLANT.txt`.
- THE KIT `/var/tmp/pcrec-pcrec/scratch/crit-u3s2/kit/run.sh` (read its header):
  - `kit/run.sh emit TREE OUTDIR PATTERN [flags]` -> OUTDIR/rx.c + rx.h; prints the watchdog's `OK 0`/rc line
  - `kit/run.sh cmp TREE_A TREE_B PATTERN [flags]` -> `IDENTICAL` or `DIFFER` + diff head (same basename, two dirs)
  - `kit/run.sh search|match|all TREE PATTERN SUBJECT [START] [flags]` -> the artifact's answer
  - `kit/run.sh oracle PATTERN SUBJECT [START]` -> libpcre2 10.46 `M s e` | `N`
  - TREE = `base` | `subject` | `plant:<ID>`. Env `BIN=harness` (default, accepts every pcrec flag plus
    `--harness=product`) or `BIN=pcrec` (the public binary). Env `FEATS` (default `all`) -> `--features $FEATS`.
  - THE LEVER = the flag `--harness=product` (BIN=harness only). THE DENY = `-fno-long-lookaround-dfa`.
  - Example: `BIN=pcrec kit/run.sh cmp base subject '(?<=ab)c'` -> IDENTICAL; with BIN=harness and flags
    `--harness=product -fno-long-lookaround-dfa` on subject vs BIN=pcrec on base, compare by two `emit` calls + `cmp`.
  - Every flag column was checked to compile (rc 0) at the freeze: `-e utf8`, `--engine=vm`, `-e utf8 --ucp`,
    `-fprefilter`, `-fno-ctx-node` under lever + deny; `--engine=dfa` under lever + deny refuses rc 1 by design.
- `--emit-facts` prints to stdout and takes no `-o`. `--list-axes` takes no pattern.
- The subject's committed EVIDENCE: `/home/pcrec/projects/pcrec/worktrees/crit-u3s2/docs/dev/lanes/u3s2_evidence/`
  (sweeps.sh = the four identity sweeps A/B/B2/C with their tails `sweep_*.tail.txt`; reachsim.sh + reachsim_*.tsv = the
  simulated-flip REACH probe run). The coordinator re-runs the sweeps itself; you READ them and their fidelity; you
  never run emit_sweep.py. An exit code is not evidence: read the tails' own lines.

## Output format (binding)
- Your findings file `/var/tmp/pcrec-pcrec/scratch/crit-u3s2/<lens>.md` is PRE-CREATED with its headings. APPEND to it
  (Edit, or a shell `>>` append); NEVER overwrite it with Write (the harness refuses a subagent's whole-file Write and the
  file stays empty). Append each finding the moment you have it, one append per finding.
- Each finding: id `<LENS>-n`; CONFIRMED (with a repro: input, exact command, observed vs expected) or SUSPECTED (what
  would confirm it); severity (answer / speed / size / maintenance / doc / design / contract); effort; blast radius;
  file:line or spec § (cite a spec by SECTION, never by line). A finding against a ruled D-row cites it and argues, or drops.
- Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD`. PROBED-AND-HELD lists what you checked that held, with
  case counts. Then, under `## End`, the line `CRITIC COMPLETE` last.
- State the size of each population you probed; a clean result over a population that cannot reach the site is not evidence.
- Then run `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-u3s2 --deliver
  /var/tmp/pcrec-pcrec/scratch/crit-u3s2/<lens>.deliver <lens>` and end only after it prints `lanecheck: DONE rc=0`
  (`DONE rc=1` is a failure: fix the file and re-run). Final reply at most 150 words. A failed final reply is EXPECTED for a
  nested agent and needs no escalation: the CRITIC COMPLETE line in your file is the delivery. If a Write/append to your
  findings file is REFUSED, SendMessage the findings to `crit-u3s2` at once, marked relayed.
