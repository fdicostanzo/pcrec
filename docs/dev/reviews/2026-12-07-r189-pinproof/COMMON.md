# COMMON brief, review r189 pinproof (code mode, LIGHT round)

## Scope mandate (read first)
Work touches ONLY the pcrec repo at /home/pcrec/projects/pcrec (nothing in pcrec-bench) and this round dir
`/var/tmp/pcrec-pcrec/scratch/crit-pinproof/` (the temp root is /var/tmp/pcrec-pcrec; /tmp is not used). You are
READ-ONLY on the repo: no edits, no commits, NEVER run `make` (anywhere), never `cd` into `worktrees/` (use absolute
paths, `git -C`, or a `( cd X && ... )` subshell). Write scratch ONLY under your own `<round>/<lens>/` subdirectory.
No process kills (if needed: `scripts/safekill PID`). Your deliver file and findings file are INPUTS you append to;
never delete or overwrite them. A `make test` job of the subject may be running on the box: keep your own
compile loops modest, never start a suite.

## Subject (frozen)
- SUBJECT = 3c23ca00bf959ae1e478fed599e6dfd533f206e6 (branch lane/pinproof), BASE = ae84c5561a7b7995df091786f55f9b2d5918768e.
- Main at freeze: e3e9231b7. Read rulings via `git show e3e9231b7:docs/dev/decisions.md` / `:docs/dev/plan.md`, never the live tree.
- The change (src/gen/emit_dfa.c): a new primitive `dfa_start_beyond_seed` (`s0 != s1u[UPC_PLAIN] ||
  pcrec_dfa_seed_rows(d) > 1`) from which `dfa_start_from_context` is now built (`dfa_needs_seed || beyond_seed`);
  `start_pinned_assert_routing` (the RECOVER row `pinned`'s assert, ~10640-10665 at SUBJECT) now reads
  `dfa_start_beyond_seed(fd) || dfa_needs_gseed(fd)` instead of the hand-copied P0 term `fd->s1u[UPC_PLAIN] != fs`
  and a hand-rolled `s1g[u] != s1u[u]` loop; it lost its `fs` parameter. Tests/docs: sabotage rows S4413 (new, two
  edits), S4255 (re-described: now red as a COMPILE failure), S223 (re-anchored to the new call); a comment in
  tests/lookaround/run_product_emit.sh; tests/ci/cloud_mech_shards.tsv re-derived; docs/design/checkers.md row
  PINNED-ASSERT-PRIMED (closed); docs/dev/plan.md one NOTE line; a lanes index line in
  docs/dev/history/claude_md/docs__dev__lanes.md.
- See it: `git -C /home/pcrec/projects/pcrec diff BASE SUBJECT -- src tests/lookaround tests/mech tests/ci docs/design docs/dev/plan.md docs/dev/history ':!docs/dev/lanes/pinproof_*'`
- The subject CLAIMS: (1) the default path (and the product lever path) is BYTE-IDENTICAL to BASE (the change is a
  compile-time assert only); (2) the `pinned` decline is LOAD-BEARING on primed machines: with it deleted AND the
  assert's primed read dropped (S4413), `(?<!ab)c*` on `abc`/`aba` from 2 answers 2,3 (libpcre2 3,3).
- The requirement it closes, from review r188 (docs/dev/reviews/2026-12-07-r188-landproof.md, READABLE):
  F7 "the sibling RECOVER assert (`pinned`) does not read the start-index column either", ruled "PLAN, before the
  default flip: the `pinned` RECOVER assert reads the same primitive; a counterexample search like landproof's
  first". Also r188 F1: no hand copies of seed primitives (the landing assert reads
  `dfa_start_from_context(fd) || dfa_needs_gseed(fd)`, "one primitive, not a hand copy").
- The decline itself: `decline_rows[]` in src/ir/dfa.c (`[PCREC_DSITE_PINNED] = { "pinned", DFACT_PRIMED }`) read
  through `pcrec_dfa_site_declines`; the `pinned` cand row in emit_dfa.c (~11752, `.decline = { PCREC_DSITE_PINNED, CDR_SEL }`).

## Trees and binaries (built once; never build)
- review tree (SUBJECT): /home/pcrec/projects/pcrec/worktrees/crit-pinproof (build/pcrec, build/pcrec-harness)
- BASE: <round>/base (git archive of BASE, built)
- plants (SUBJECT + the row's edits applied by kit/plant.py, exact SAB_COUNT, rebuilt):
  <round>/plants/S4255/tree, plants/S4413/tree, plants/S223/tree, and plants/V1/tree = S4413's SECOND edit ALONE
  (the assert's line becomes `if (fd->s0 != fd->s1u[UPC_PLAIN] || dfa_needs_gseed(fd))`, decline KEPT).
- The product lever: `--harness=product` exists only in build/pcrec-harness. Default path = no harness flag.

## Run kit (<round>/kit/)
- `bash kit/run.sh TREE 'PATTERN' [SUBJECT STARTPOS]` TREE in subject|base|plant:S4255|plant:S4413|plant:S223|plant:V1;
  prints compile rc + error, RX_ENGINE/RX_DFA_SCAN/RX_DFA_START, the artifact path, and with a subject the span vs
  libpcre2's. env FLAGS replaces the compile flags (default `--harness=product --engine=dfa -p rx --features all`;
  for the default path use FLAGS='-p rx --features all'); env OUT=dir keeps the artifact in a dir of yours (use it
  for BASE/SUBJECT byte compares: the SAME basename `art.c` in two dirs).
- `bash kit/sweep.sh TREE 'PATTERN' ALPHABET MAXLEN` every subject x every startpos vs libpcre2 (rx_search from
  startpos). Prints `cells N wrong W` and 5 wrong cells. Keep ALPHABET^MAXLEN under ~2M cells.
- `kit/oracle 'PATTERN' < lines` libpcre2-8 (lines "subject<TAB>startpos").
- Coordinator sanity (before briefing): see the end of this file.
- Pass patterns in single quotes or via a file; check the artifact's `Pattern:` header before citing a byte claim.
- Any compile of a GENERATED or growth family runs under
  `/home/pcrec/projects/pcrec/scripts/watchdog -s 120 -m 4g -S <lens> -- cmd`.
- BUDGET: total 2,400 pcrec compiles for the round: behaviour 1,600, checks 400, general 400. A BASE/SUBJECT pair
  = 2 compiles. State your matrix as a product beside your cap.

## Guide files
docs/dev/guide/README.md, docs/dev/guide/coding.md (house rules), docs/dev/learnings.md §3 (check design),
tests/mech/CLAUDE.md (sabotage rows), src/gen/CLAUDE.md, docs/design/opt5_step2_twopass.md (§3.2.1 Claim A, §3.4,
P0-P3), docs/design/checkers.md (§3.10 seed-site table, the decline section, the PINNED-ASSERT-PRIMED row),
docs/dev/reviews/2026-12-07-r188-landproof.md.

## Denylist (D27): never read, grep or diff these
- docs/dev/lanes/pinproof_* (the lane's report and deliver files)
- the subject's commit message BODIES (subject lines only: `git log --format=%s`)
- docs/dev/dev_journal.md entries dated 2026-12-07
- job logs, other worktrees under worktrees/ (except crit-pinproof), the box queue, <round>/.coord/, other critics' dirs,
  other rounds' dirs under the temp root
- Exclude in every git diff/grep: `':!docs/dev/lanes/pinproof_*' ':!docs/dev/dev_journal.md'`; plain grep -r:
  `--exclude='pinproof_*' --exclude=dev_journal.md --exclude-dir=.coord`

## Output format
- Your findings file is PRE-CREATED with headings. APPEND to it (Edit or `cat >>`), never Write over it.
  Append each finding the moment you have it, one append per finding.
- Finding: id `<LENS>-n`; CONFIRMED (repro: input, command, observed vs expected) or SUSPECTED (what would confirm);
  severity (answer / speed / size / maintenance / doc / design); effort; blast radius; file:line or §.
  A finding against a ruled D-row or review ruling cites it and argues, or drops.
- Findings go under `## Findings`, ABOVE `## PROBED-AND-HELD` (what you probed that held, with case counts), and
  state the minimum witness length your sweeps reached.
- End: write `CRITIC COMPLETE` under `## End`, then run
  `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-pinproof --deliver <your deliver file> <NAME>`
  until it prints `lanecheck: DONE rc=0` ("DONE rc=1" is a failure: fix and re-run).
- Final reply at most 150 words. A failed final reply is EXPECTED for a nested agent; the file is the delivery.
  If a Write/append to your file is REFUSED, put the findings in your final reply, marked relayed.

## Assignments (one owner per topic)
- PLANTS (S4255, S4413, S223, V1, the real mech applier, SAB_REACH, the anchor checker, cloud_mech_shards.tsv): the checks lens only.
- Default-path and product-path byte identity, whether the new assert can fire on a machine `pinned` legitimately
  takes, and whether the decline is load-bearing: the behaviour lens only.
- Rulings (r188 F1/F7), sibling hand copies, the committed docs' counts and wording, house rules: the general lens only.

## Coordinator sanity (20:25, product lever, `(?<!ab)c*` on `abc` from 2; libpcre2 3,3)
base / subject / plant:S223 / plant:V1: compile rc 0, RX_DFA_START "reverse-pass", 3,3.
plant:S4255: compile rc 1 "internal error: the RECOVER row `pinned`'s P0 routing premise fails ... (s0 1, s1u[PLAIN] 1,
start-index rows 3, \G 0)". plant:S4413: rc 0, RX_DFA_START "pinned", 2,3 (WRONG, as the row claims).
Default path (FLAGS='-p rx --features all'): base and subject both RX_ENGINE "vm", 3,3.
