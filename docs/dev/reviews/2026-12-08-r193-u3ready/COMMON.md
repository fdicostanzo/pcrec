# COMMON brief, review r193 crit-u3ready (DESIGN mode, READINESS for a build go, 3 critics)

`<round>` below = /var/tmp/pcrec-pcrec/scratch/crit-u3ready (absolute paths everywhere).

## Scope mandate (read first)
Work touches ONLY the pcrec repo at /home/pcrec/projects/pcrec and this round dir (temp root /var/tmp/pcrec-pcrec;
/tmp is not used). NOTHING in pcrec-bench (/home/pcrec/projects/pcrec-bench), not even reads. You are READ-ONLY on the
repo: no edits, no commits, NEVER run `make` or any suite (`make test`, run_*.sh, the sabotage matrix), never `cd`
into `worktrees/` (use absolute paths, `git -C`, or a `( cd X && ... )` subshell). Write scratch ONLY under your own
`<round>/<lens>/` subdirectory. No process kills. Your deliver file and findings file are INPUTS you append to; never
delete or overwrite them.

## The question of this round
This is a READINESS round, not another re-check (three rounds r190, r191, r192 have reviewed this design; their
ruled items are NOT to be re-litigated). The one question: **can step 0 start, and the build steps after it be
built, from this text without a design question coming back to the designer?** A finding is a place where a builder
would have to GUESS, where a cited fact does not hold at the build tree, where a check cannot fail, or where a reader
of something the design changes is not named. Style and wording preferences are not findings.

## Subject (frozen)
- docs/design/checkers.md REVISION 10.1, section "U3: the default flip (REVISION 10.1; ...)", commit 0291f49b3 on
  branch lane/u3plan. READ THE COPY `<round>/R/subject/checkers.md`: the U3 section is lines 1151-1418 (Goals 1155,
  Runs 1171, size policy 1192, "PRODUCT-BEARING HAS ONE MEANING" 1198, lower bound 1200, the constant 1259, the
  decline 1273, build steps 1305-1356, bench + verdict rule 1358-1375, owner questions 1377-1403, register rows
  1405-1418). The rest of checkers.md (U1, U2, U2e-2, sections 3-6) is CONTEXT, reviewed earlier; section 6.2/6.3
  (lines ~651-700) are cited by U3's steps and are in scope as cited.
- What rev 10.1 changed vs rev 10 (reviewed in r192): `<round>/R/subject/rev10_to_rev101.diff`.
- BUILD commit (what step 1 lands on) = main HEAD 47293a7e2 = the subject branch's merge-base (the branch is current
  with main). src/ cli/ lib/ tests/ scripts/ are IDENTICAL to 628cdb9fd and to the evidence base 4a887001c. Every code
  cite (file:line) in the subject must hold at 47293a7e2: read code with
  `git -C /home/pcrec/projects/pcrec/worktrees/crit-u3ready grep -n ...` or the files under that worktree. A cite that
  does not hold is a finding.
- What U3 is, in brief: step 4 makes the `product` row of `pcrec_look_rows[]` (src/ir/ctxnode.c; a capture-free,
  bounded, multi-character lookaround hosted in the DFA as a checker product, today reached only by
  `build/pcrec-harness --harness=product`) the DEFAULT. Steps 1-3c land default byte-identical (remodels, the size
  policy under the lever, the deny, the island wording); step 4 (4a/4b/4c, one merge) is the only mover; step 5 is the
  bench re-measure. The size policy: a lower bound at site A, a running budget of 16,384 cells at site B, site C's cap
  exits, every overflow exit declining to today's artifact through a new fit row `decline-product`.
- Rulings: read decisions.md / plan.md / architecture.md / the specs ONLY as the frozen copies
  `<round>/R/req/{decisions,plan,architecture,limits,tuning,match_api,registry}.md` (taken at 47293a7e2), or
  `git -C /home/pcrec/projects/pcrec show 47293a7e2:path`; never the live main tree. Cite plan rows by [TAG], NEVER
  `plan.md:N` (a review citing plan line numbers is rejected by plan_lint PL14). Cite specs by section, not line.
- Prior rounds, ALLOWED in full as context: `<round>/R/req/2026-12-07-r190-u3design.md`,
  `2026-12-08-r191-u3rev9.md`, `2026-12-08-r192-u3rev10.md` (each ends with "## Manager rulings": the rulings WIN
  over the drafts' proposals) and their critic-text dirs. Do not re-raise a ruled item unless the text now
  contradicts its ruling.

## The subject's committed evidence (coordinator re-run done)
- Read-only copies: `<round>/R/evidence/` (all of docs/dev/lanes/u3plan_evidence/ at 0291f49b3).
- Coordinator re-run at 47293a7e2: rev101_check.py output IDENTICAL to the committed rev101_check.txt; rev101_spot.sh
  output IDENTICAL to the committed rev101_spot.txt. r192 re-ran rev10.py / cost10.py / score10.py / rev10_spot.sh at
  628cdb9fd (code-identical) and all reproduced. An exit code is not evidence; a script's last line / output is.
- Runnable copy: `W=<round>/runW` (build/ = the review tree's); `CNT=/var/tmp/pcrec-pcrec/scratch/crit-u3rev10/cnt/tree/build`
  (the u3rev10 COUNTER build, patch_counter.py applied at 628cdb9fd; still valid: src unchanged). Never run a script
  with OUTDIR/OUT outside your own dir.

## Trees, binaries and the run kit (built once; never build)
- Review tree: /home/pcrec/projects/pcrec/worktrees/crit-u3ready (at 47293a7e2): build/pcrec (default) and
  build/pcrec-harness (accepts `--harness=product`, `--list-axes`, `--list-limits`, `--list-flags`).
- `bash <round>/kit/arms.sh -p 'PATTERN' -o <round>/<lens>/NAME [--perf] [--trace] [--cnt] [--budget B] [--stop]
  [-- extra flags for every arm]`: compiles D (default) and L (lever) under ONE basename, prints rc, bytes,
  instructions:u (--perf), emitted table cells, RX_ENGINE/_SEL/_WHY/_DFA_START/_DFA_SCAN, stderr head, `CMP D==L`.
  `--cnt` adds the counter arm C (trace: DFABUILD lines with `ncell`, `opt`, `acells` = site B's running total;
  DFACHK lines); `--budget B` = site-B exit probe (rc 8 + a `decline=product site=cells` line); `--stop` = site-A
  probe (rc 7). Checked spellings: `-- -e utf8`, `-- -e utf8 --ucp`, `-- --engine=dfa`, `-- -fno-ctx-node`.
- `--emit-facts` prints to stdout and takes no `-o`.
- Any compile of a GENERATED or growth family runs under
  `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- cmd`, never bare `timeout`.
- BUDGET: total 900 pcrec compiles for the round: footprint 200, steps 400, builder 300 (one kit call = 2, +1 per
  --trace/--cnt/--budget/--stop). State any matrix as a product beside your cap. Pass patterns in single quotes or a
  file; check the `Pattern:` header of an emitted file before citing a byte or route claim.
- `perf stat -e instructions:u` is fine. NO wall-clock timing; NO pcrec-bench.
- STATE THE MINIMUM WITNESS SIZE YOUR PROBES REACHED where a probe's result is your evidence.
- `scripts/lanecheck` PASSES only on "lanecheck: DONE rc=0"; "DONE rc=1" is a failure.

## Guide files
docs/dev/guide/architecture.md (goals; "Decisions are declared tables", "One table per slot"),
docs/dev/guide/coding.md, docs/design/CLAUDE.md (standing questions), docs/dev/learnings.md §3 (checks),
CLAUDE.md's situation index rows "change emitted scaffolding" (abi + identity re-pin, readers by grep) and "change
anything a caller can observe" (spec hunk in the same change, D80).

## Denylist (D27): never read, grep or diff these
- docs/dev/lanes/u3plan_report.md, docs/dev/lanes/u3plan_rulings.md and every docs/dev/lanes/u3plan_*.md /
  u3plan_*.txt (the lane's report and rulings: find the answers IN THE DESIGN). docs/dev/lanes/u3plan_evidence/ IS
  ALLOWED (use the R/evidence copies).
- commit message BODIES (subject lines only: `git log --format=%s`).
- docs/dev/dev_journal.md (all of it, for this round).
- job logs, the box queue, other worktrees under worktrees/ (only crit-u3ready is yours), `<round>/.coord/`, the
  other critics' dirs, other rounds' and lanes' dirs under the temp root (scratch/u3rev10, scratch/u3rev101,
  scratch/u3plan, scratch/crit-u3rev9, scratch/crit-u3rev10 except its `cnt/tree/build` binaries and `cnt/tree/src`).
- Exclude in every git diff/grep: `':!docs/dev/lanes/u3plan_*.md' ':!docs/dev/lanes/u3plan_*.txt' ':!docs/dev/dev_journal.md'`;
  plain grep -r: `--exclude='u3plan_*.md' --exclude='u3plan_*.txt' --exclude=dev_journal.md --exclude-dir=.coord --exclude-dir=worktrees`

## Output format
- Your findings file `<round>/<lens>/findings.md` is PRE-CREATED with headings. APPEND to it (Edit, or `cat >>`),
  NEVER Write over it (the harness refuses a subagent's whole-file Write and the file stays empty). Append each
  finding THE MOMENT YOU HAVE IT, one append per finding, under `## Findings` (above `## PROBED-AND-HELD`).
- Finding: id `<LENS>-n`; CONFIRMED (repro: the grep/command, observed vs expected) or SUSPECTED (what would
  confirm); severity (answer / speed / size / maintenance / doc / design); effort; blast radius; the step/section and
  R/subject line numbers; and THE TEXT FIX: what the design should say instead (a readiness finding is most useful as
  a named edit). Mark each finding BLOCKING (a builder cannot proceed without a designer's answer) or EDIT (a text fix
  the fix lane can make without a new design decision).
- `## PROBED-AND-HELD`: what you checked that held, with counts (rows/readers/cites checked).
- `## Per-step verdict` (steps and builder lenses only): one line per step you own: READY / READY-WITH-EDITS (ids) /
  NOT READY (ids).
- End: write `CRITIC COMPLETE` under `## End`, then run
  `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-u3ready --deliver <round>/<lens>/deliver.txt <lens>`
  until it prints `lanecheck: DONE rc=0`.
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation; the
  file is the delivery. If an append to your file is REFUSED, SendMessage your findings to the coordinator
  (crit-u3ready) at once, marked relayed, or put them in your final reply.

## Assignments (one owner per topic; do not cross)
- **footprint**: every ROW, VALUE or COLUMN the design adds or changes in a DECLARED TABLE or projection, and EVERY
  READER of it at 47293a7e2 found by grep (the table name, the row's key/enum, its string value, each projection);
  does the design name each reader with what changes, in the step that changes it? Tables in scope: `fit_rungs[]` and
  its selfcheck / `fit_seq_legal[]` (the legal-sequence set) / the `fallback` axis projection; `decline_kinds[]` and
  `decline_rows[]` (FOLD-FAMILY (2)); the new ESEL/`RX_ENGINE_SEL` value `"declined-lookaround-dfa"` and every reader
  of the ESEL enum and its strings (registry `engine-route` axis, match_api §6.3.3, codegen expectations); the WHY's
  two emit sites (the `RX_ENGINE_WHY` define and `rx_info.engine_why`); the `limits.def` row
  `PCREC_MAX_LOOKAROUND_DFA_CELLS` and every reader of limits rows (`--list-limits`, limits_check.sh's manifest count,
  limits.md); the `harness_levers.def` rows (the new cells lever; the PRODUCT row and its deletion at 4c) and their
  readers (harness_levers_check.py, the registry's harness-only cells, `--list-axes`); `pcrec_look_rows[]` row 2's
  `lever`/`deny`/`applies` columns and `LEVER_PRODUCT`'s readers; axes.def / lib/pcrec.h for a new public bit (bit
  58) and every reader of the flag word (`--list-flags`, axes_registry_check.sh, run_axes.sh, the registry). Re-run
  the design's OWN reader-finding greps and diff their output against the design's hit lists. Also the two standing
  questions: SIBLING OF A FAMILY (is `decline-product` / the cells row the third member of a family that should be one
  table?) and GENERAL FORM + UNLOCKS (with triggers). Do NOT judge step order, binding-check adequacy or plants
  (steps lens), nor builder ambiguity in prose (builder lens).
- **steps**: the STEP ORDER and GATES: for each step 0-5 (0(a)-(f), 1, 3, 3b, 3c, 4a, 4b, 4c, 5): does it name its
  binding check, its abi/identity event, and its spec hunk (D80); can each binding check FAIL on a wrong build (what
  input reddens it)? Is step 4 the only output-moving commit, and can 4a's identity sweep (diff list == step 0(a)'s
  predicted list + declared declines, both directions) actually pass and actually fail (r190 F19)? Do 4a/4b/4c's
  states between commits each pass `make test` (harness_levers_check.py's exemption, the abi readers)? Every OWED
  measurement has a NAMED STEP and a verdict rule FIXED before its data: the +-2% compile pins and the two-occurrence
  pin's owed reference; the `fit_seq_legal[]`/legal-sequence set ("frozen from this step's observed declines"); the
  `-fprefilter` per-arm sites ("measured by step 3 (owed)"); the counter confirmation that the step-3 binary's
  `acells0` equals R10-1's (and 16,384's derivation if it does not); the bench run against the candidate (step 0(d),
  the verdict rule). The SABOTAGE/PLANT rows are yours alone: S3994, S3898, S4022, S3896, S4006, S126, S342,
  S122-S140, the 170 REACH rows and 46 harness=product sabotage rows (counts re-grepped), and the decline section's
  plants. Do NOT enumerate table readers (footprint lens) nor builder prose ambiguity (builder lens).
- **builder**: read step 0(a) (the D27-style classifier lane), step 1 (each remodel) and step 3 (the size policy
  under the lever, including the decline section 1273-1304 and "PRODUCT-BEARING HAS ONE MEANING" 1198 and the lower
  bound 1200) AS THE LANE THAT WILL BUILD THEM, at 47293a7e2, and list every place it would have to GUESS: a function
  or struct to change that is not named or does not exist; a choice the text leaves open (where a counter lives, when
  it resets, what a per-arm pin expects where the text says "filled by step 3's first run"); pseudo-code or a rule
  that, hand-executed against today's code on 2-3 witnesses from the step's own pin list, does something other than
  the text says; a "today the tree does X" sentence that is false at 47293a7e2. Use the kit's counter arm to check the
  site-B/site-A rules on the pins. Do NOT enumerate table readers (footprint lens), nor judge gates/plants (steps lens).
