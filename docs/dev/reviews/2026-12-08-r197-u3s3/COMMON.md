# COMMON brief: critic round r197 `u3s3` (CODE mode, before landing)

You are one critic of an adversarial review round. Read this whole file first,
then your own brief (`brief_<lens>.md` beside this file). You answer ONE
question; stay inside it.

## Scope mandate (binding)

- Work ONLY with the pcrec repository at /home/pcrec/projects/pcrec, READ-ONLY.
  Nothing in pcrec-bench. Do not create, modify or delete files anywhere
  except under YOUR OWN scratch subdirectory
  `/var/tmp/pcrec-pcrec/scratch/crit-u3s3/<lens>/` and your findings file
  (named in your brief). Never edit the review tree, the base tree or a plant
  tree; never `git commit`, `git checkout`, `git stash` or create branches.
- NEVER run `make` (any target) or `scripts/boxqueue`/`boxlock`. You may run
  `build/pcrec`, `build/pcrec-harness`, `gcc` on single files, the runners
  named in your brief, and python3 (always `python3 -I`). Prefix long work
  with `nice -n 19`.
- Any pcrec compile of a GENERATED or growth family runs under
  `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- cmd`
  (never bare `timeout`; a family reached 27 GB once). Never detach
  (`setsid`, `&`, nohup) a child of such a run. The kit already wraps every
  compile in watchdog.
- To kill a process of your own: `/home/pcrec/projects/pcrec/scripts/safekill PID`.
  Never `pkill -f`/`pgrep -f`.
- Use `TMPDIR=/var/tmp/pcrec-pcrec/scratch/crit-u3s3/<lens>/tmp` for anything
  that writes temp files (`mkdir -p` it first). /tmp is not used on this box.
- BOX: the box is shared; a `make test` validation job of the subject is
  running in the box queue. Keep your parallelism at <= 4 processes. The
  bench owns the box from 00:30: be finished long before that.
- Your deliver/lanes files are INPUTS: never write them.

## Subject

- SUBJECT: branch `lane/u3s3` frozen at `de8574c9df44d2e40f105c8bfe3ddf1c527a8c1a`
  (9 commits). BASE: `2619c16e800d12095f375860135fdd6843add705` (the lane's
  parent; main's `src/ cli/ lib/` are identical to BASE). See the change with
  `git -C /home/pcrec/projects/pcrec diff 2619c16e8 de8574c9d -- . ':!docs/dev/lanes/u3s3_report.md'`
  and the commit SUBJECT LINES with `git log --format='%h %s' 2619c16e8..de8574c9d`
  (subject lines only: commit message BODIES are denied).
- What it is: [CHECKERS] U3 **step 3** (the lookaround DFA's SIZE POLICY) and
  **step 3c** (the island refusal's wording), built UNDER THE TEST-ONLY LEVER:
  the default compile must stay byte-identical, because no default compile
  admits the `product` row (tuning.md §2.32 row 2) yet. Under the lever, a
  compile whose lookaround the DFA hosts is bounded by site A (a lower bound
  over `nfa->chks[]`), site B (a running cells count at intern and in the
  priming rows, budget `PCREC_MAX_LOOKAROUND_DFA_CELLS` = 16,384) and site C
  (every other DFA or emitted-size exit); every one DECLINES to "today's
  artifact" (the compile under `-fno-long-lookaround-dfa`) stamped
  `RX_ENGINE_SEL "declined-lookaround-dfa"` with an `RX_ENGINE_WHY` naming the
  limit. Plus a PUBLIC raise-only size dial `--max-lookaround-dfa-cells=N`
  (`pcrec_options.max_lookaround_dfa_cells`, no flag bit), and the island
  refusal as one node-free string.
- The charter (the design of record): `docs/design/checkers.md` section
  "U3: the default flip" (REVISION 11.1), read at the SUBJECT:
  `git -C /home/pcrec/projects/pcrec show de8574c9d:docs/design/checkers.md`.
  The parts that bind this step: "THE CONSTANT, DERIVED IN THE COUNTER'S
  UNIT", "What the declines cost", "Recommendation", "The decline: how a
  declined pattern stays today's artifact" (sites A/B/C, the fit row
  `decline-product`, Plants), "Step 3" and "Step 3c".
- Spec hunks on the branch (D80: the spec is the contract): `docs/spec/limits.md`
  §3.3.2¶1, §3.3.4a (new; cite it as "(lane/u3s3 §3.3.4a)"), §8.4 table's
  `decline-product` row and ¶1b; `docs/spec/match_api.md` §6.3.3
  (`"declined-lookaround-dfa"` value and ¶4), §8.2¶2, ¶7f; `docs/spec/tuning.md`
  §2.17¶4, §2.32 row 2; `docs/spec/cli.md` §1.15¶3; `lib/pcrec.h`
  (`max_lookaround_dfa_cells`); `src/core/limits.def` (the new row).
- The committed evidence (NOT denied): `docs/dev/lanes/u3s3_evidence/`
  (`decline_list.tsv` = the FROZEN DECLINE LIST for step 4: 41 rows, pins plus
  corpus keys; `movers_L.tsv` = the lane's lever-vs-lever sweep movers, which
  it calls the corpus's declines; `margin_*.py`, `pins_measure.py`, `sweeps.sh`).
  Treat every claim in them as a claim to test, not a fact.

## Rulings in force (read via git show, never the live tree)

- `git -C /home/pcrec/projects/pcrec show 000f8b275:docs/dev/decisions.md`,
  the block `## D206` (the owner's four rulings: size policy (i)+(A), deny
  public `-fno-long-lookaround-dfa`, size dial public, island wording (b)) and
  its two addenda (`size-dial-direction`: "raise only"; `dial-position-when`:
  "decide after bench"). D119 (the optimization loop's landing bar) is in the
  same file; D206 names "a named exception to D119 item 4".
- The manager's rulings TO THE LANE (their file is denied; quoted verbatim):
  - "R-1: the --warn-emit-bytes note's two figures are DERIVED from the stamp line set, so they join the declared difference set; count each declined compile's margin to every emitted-size cap against the max WHY delta; if none within, declare the sentence."
  - "R-2: 16,384 STANDS after the step-3 re-score (two excepted rows now admitted are R1's effect); re-witness any decline witness they served."
  - "R-3: the dial stays raise-only (D206 addendum)."
- The CONTRACT lens alone verifies the owner's quotes word for word against
  the record; other lenses cite them without re-checking.

## Guide (the rules you review against)

`docs/dev/guide/README.md`, `coding.md`, `style.md`, `critics.md`,
`architecture.md` (read at the SUBJECT via the review tree). Directory
CLAUDE.md files under `src/`, `tests/`, `scripts/` for local rules.

## Trees, binaries and the run kit

- REVIEW TREE (SUBJECT, built): `/home/pcrec/projects/pcrec/worktrees/crit-u3s3`
  (`build/pcrec`, `build/pcrec-harness`). BASE TREE (built, a git-archive of
  BASE): `/var/tmp/pcrec-pcrec/scratch/crit-u3s3/base`.
- PLANT TREES: `/var/tmp/pcrec-pcrec/scratch/crit-u3s3/plants/<ROW>/tree`
  (built from each sabotage row's own SAB_BEFORE/AFTER pairs, every numbered
  pair applied, SAB_COUNT enforced) for S4425..S4442, S627, S631, S645, S3896,
  S4006. Only the CHECKS lens uses plants.
- THE LEVER: `build/pcrec-harness --harness=product ...` (the public
  `build/pcrec` refuses `--harness=`). Without it, no compile admits the
  product row (that is "today's default").
- THE DIAL: `--max-lookaround-dfa-cells=N` (raise-only; below 16,384 refused).
  THE DENY: `-fno-long-lookaround-dfa`.
- THE TRACE: env `PCREC_DFA_BUILD_TRACE=1` prints `DFABUILD` lines to stderr
  (`attempt=N`, `decline=product site=lb|cells|<other>|size`, per-build
  `interned= charged= ncell= acells=`).
- RUN KIT `/var/tmp/pcrec-pcrec/scratch/crit-u3s3/kit/run.sh` (read its header):
  `emit TREE OUTDIR PATTERN [flags]`, `search|match|all TREE PATTERN SUBJECT
  [flags]` (compile + run the artifact), `oracle PATTERN SUBJECT [START]`
  (libpcre2 10.46), `cmp TREE_A TREE_B PATTERN [flags]` (emitted C diff under
  one basename), `trace TREE PATTERN [flags]`. TREE = `base` | `subject` |
  `plant:<ROW>`. It uses `build/pcrec-harness` by default (env `BIN=pcrec`
  for the public binary) and adds `--features all` (env `FEATS` to change).
  Set `CRIT_SCRATCH` to your own tmp dir.
  Examples (all checked by the coordinator before briefing):
  `kit/run.sh cmp base subject '(?<=a{32000})x' --harness=product`
  `kit/run.sh trace subject '(?<=\p{L})x' -e utf8 --harness=product`
- `--emit-facts` prints to stdout and takes no `-o`; `--emit-ir` likewise.
- Pass patterns in SINGLE QUOTES or via a file, and check the `Pattern:`
  header of every emitted file you cite before reporting a byte-identity or
  route claim (shell quoting once ate a `\b`).

## Denylist (do not open, grep or diff)

- `docs/dev/lanes/u3s3_report.md`, `docs/dev/lanes/u3s3_rulings.md`,
  `docs/dev/lanes/u3s3_deliver.txt` (removed from the trees; exclude them in
  git: `':!docs/dev/lanes/u3s3_report.md' ':!docs/dev/lanes/u3s3_rulings.md' ':!docs/dev/lanes/u3s3_deliver.txt'`).
- Commit message BODIES (`git log` with subject lines only: `--format='%h %s'`).
- `docs/dev/dev_journal.md` (its 2026-12-08 entries are denied; simplest:
  exclude the whole file: git `':!docs/dev/dev_journal.md'`, plain grep
  `--exclude=dev_journal.md`).
- Any review file on this subject under `docs/dev/reviews/` dated 2026-12-08
  or later naming u3s3; job logs; the box queue; other worktrees under
  `worktrees/` (except `crit-u3s3`); the lane's scratch
  `/var/tmp/pcrec-pcrec/scratch/u3s3*`; and in this round dir: `.coord/`,
  `sweeps/`, and the other critics' subdirectories and findings files.

## Output format

Your findings file (path in your brief) is PRE-CREATED with its headings.
APPEND to it (the Edit tool, or `cat >> FILE <<'EOF'`); NEVER overwrite it
with a whole-file Write (the harness refuses a subagent's whole-file Write
and the file would stay empty). Append each finding THE MOMENT you have it,
one append per finding.

Each finding, under `## Findings` (ABOVE `## PROBED-AND-HELD`):
- id `<LENS>-n`; CONFIRMED (with a repro: input, exact command, observed vs
  expected) or SUSPECTED (what would confirm it);
- severity: answer / speed / size / maintenance / doc / design;
- effort, blast radius, file:line or spec §;
- a finding against a ruled D-row cites the row and argues, or is dropped.

`## PROBED-AND-HELD`: what you probed that held, WITH CASE COUNTS (and the
minimum witness length your pool reached, where it matters). Last, under
`## End`, the line `CRITIC COMPLETE`.

Then run, as your last act:
`/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-u3s3 --deliver /var/tmp/pcrec-pcrec/scratch/crit-u3s3/<lens>.deliver <lens>`
It PASSES only on the line "lanecheck: DONE rc=0" ("DONE rc=1" is a failure:
fix what it names and re-run). A failed final reply is EXPECTED for a nested
agent and needs no escalation: the CRITIC COMPLETE line in your file is the
delivery. Final reply: at most 150 words.
