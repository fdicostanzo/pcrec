# u2e2b2fix — review r171's rulings on U2e-2 (a) PRIME, incl. K176 (lane report)

Lane u2e2b2fix (opus), branch `lane/u2e2b2fix` = lane/u2e2b2 881a817fa + the
merge of lane/wclassfix (5fba6db1c), 2026-12-04. Build go: owner
2026-12-04, "u2e2-build: go". Inputs: review r171
(docs/dev/reviews/2026-12-04-r171-u2e2b2.md on main, its Manager rulings
1-4, the critic files), checkers.md REVISION 7. Scratch:
/var/tmp/pcrec-pcrec/scratch/u2e2b2fix/ (kit/, the ASan population runner
and its results pop_base.txt / pop_fix.txt, drill/ the three plant drills,
jobs/ the queue scripts).

## Premise test

Both premises hold; both need the levers (`--harness=product
--harness=product-emit`, pcrec-harness; a default `(?=...)` never reaches
the DFA: `build/pcrec --features all` gives `RX_ENGINE "vm"`, and
`--engine=dfa` refuses "requires the VM engine").

- ANSWERS-1, `x*(?!ab)` on `xab`, `_search` from 0, `--engine=dfa
  --features all`, on this branch before the fix (5fba6db1c): plain build
  `Segmentation fault`, rc=139; ASan+UBSan build (`-fsanitize=address,undefined
  -fno-sanitize-recover=all`) `rx.c:94:21: runtime error: load of address
  ... insufficient space for an object of type 'con[st short]'`
  (`rx_reverse_step`). BASE 8ba158a7a (the critic's archive build): clean
  (its answer `match 0 1` is wrong, a (c) witness).
- The BASE sibling, `x*(?=ab)` on `ab`, ASan+UBSan: BASE 8ba158a7a
  `rx.c:80:14: runtime error: load of address ...` (`rx_reverse_view_live`
  reading `rx_reverse_end_view[(unsigned)-1]` via the `e == n` arm `: -1`);
  same on this branch before the fix (`rx.c:101:14`).
- Command: `kit/asanpop.sh HARNESS OUT POP` (scratch): per pattern,
  compile under the levers + `--engine=dfa --features all`, build r171's
  batched driver (`_search` and `_match` from every start, find-all) with
  ASan+UBSan, run every subject of length 0..7 over the pattern's
  alphabet.

## K176

Filed in docs/dev/known_issues.md (K176, FIXED on this branch). In brief:

- CLASS: a walk entered on a state its loop cannot read. The house
  mechanism, `DfaDir.dead_entry`, was NULL on the two backward directions
  (`dfa_dir_reverse`, `dfa_dir_landmark`) on the premise "the forward
  accept proved a live entry", and `emit_scan_loop` skipped the test on a
  NULL statement. The premise is false whenever the forward accept is not
  the reverse seed's own fact (a lookahead before (c)).
- Sibling grep: 5 directions (`grep -n "^static const DfaDir dfa_dir_"
  src/gen/emit_dfa.c`), 2 with NULL `dead_entry`; 5 backward walk sites
  (`grep -n "emit_reverse_block(c\|rev->dead = "`): only RECOVER
  (`unanch_scan`, its four callers) named none; rev-end's two walks, its
  seeds walk and the landmark walk already did.
- THE CONTRACT: the reverse pass finds the start of a match whose end is
  known; a dead start means no match ends there, i.e. no start for this
  end, the same answer as a walk that records no start. So the dead entry
  takes the caller's no-start exit (RECOVER: `return 0;`, one string read
  by both the dead entry and the `match_start_position == -1` line).
  Libpcre2 check of that meaning on the fixed tree (a marked copy whose
  dead-entry statement prints a marker): 49 dead-entry cells over five
  hosts (`x*(?=ab)` 16, `x*(?!ab)` 9, `[ab]*(?!ab)` 5, `\w+(?=\d{3})` 1,
  `[ab]*(?=ab)` 18; `(?=ab)|a` 0), every one a libpcre2 MATCH: nomatch is
  wrong there, and that is (c)'s (the forward end is speculative until the
  accept value lands; r171 ANSWERS-N1). The contract derivation does not
  show otherwise: the reverse pass cannot answer for a false end.
- DEFAULT-REACHABLE: UNPROVEN (CORRECTED by closure r171b: the first draft said NO and "byte-identical"; wrong, see u2e2b2abi_report.md). The test is emitted only where
  `dfa_entry_can_be_dead` holds; 46 right-context default compiles
  (`\b`/`\B`/`$`/`\Z`/`\z`/`(?m)$` hosts, byte and `-e utf8`, `--features
  all`) are byte-identical to BASE, 19 of them `seeded`. The full sweep is
  job 322 (declared movers: none). CORRECTED (r171b ruling 2): 28 default DFA lookahead rows gain the RECOVER dead-start line; FINAL (lane u2e2b2abi3): after lane u2e2b2abi2 the line is emitted only where `dfa_seeded_entry_can_be_dead` holds; default artifacts are byte-identical to the pre-K176 base and abi stays 113 (the provisional 114 bump, lane u2e2b2abi, is withdrawn).
- Witness population (the brief's): 26 hosts (r171's 16 reverse-primed +
  10 negative/bounded), ASan+UBSan, every subject 0..7: BASE 8ba158a7a 7
  crash (`x*(?=ab)`, `[ab]*(?=ab)`, `[ab]+(?=ab)`, `x+(?=ab)`,
  `[ax]+(?=ab)`, `x*(?=a{3}b)`, `\w+(?=\d{3})`); this tree 0 of 26 (every
  pattern `clean`). The subject-only six were not re-run on 881a817fa (the
  review tree is gone); the premise test above shows its `x*(?!ab)` crash.

## Fixes by finding

- ANSWERS-1 / K176 (FIX-NOW), src/gen/emit_dfa.c:
  - `emit_reverse_block`'s `dead_skip` is required; RECOVER passes its
    no-start exit.
  - `emit_scan_loop` refuses (internal error, naming the walk) any form that
    can be entered dead and names no statement: every direction.
  - The `DfaDir.dead_entry` comment states the backward rule.
  - Check: run_product_emit.sh's DEADSTART section, nine cells (`x*(?!ab)`,
    `x*(?!a{3}b)`, `[ab]*(?!ab)`, `x+(?!ab)`, `[ax]*(?!ab)`, `x*(?!a|bc)`,
    `x*(?=ab)`, `[ab]*(?=ab)`, `\w+(?=\d{3})`).
    - Each `_search` runs under ASan+UBSan (no recover; plain where the
      compiler cannot build them, which still catches a SEGV).
    - A marked copy must take the dead entry (REACH).
    - The answer is not checked (c).
  - Sabotage S4063 (the test skipped on the reverse direction): drilled red,
    9 failed / 7 passed.
- CHECKS-1 (FIX-NOW): product_prime.rxt gains `(?<=aaaa)x` (five priming
  rows, two priming classes, column stride three) and `(?<=aab)x`, 18 cases
  from libpcre2 10.46 via p2gen, plus five `_match` cells (libpcre2
  ANCHORED: 4|5, 3|-, 5|6, 3|4, 2|-). Sabotage S4064 (stride by the priming
  classes): drilled red, 14 corpus cases + 3 `_match` cells.
- CHECKS-2 (FIX-NOW): run_product_emit.sh's ROLES section, a per-role REACH:
  `(?<=ab)c?` must carry `retry_primed_seed_state[`, `(?<=ab)c` the
  anchored and forward columns, `x*(?=ab)[ab]+` the reverse one. Sabotage
  S4065 (S4032's sibling: the role map drops `Job.nedfa`): drilled red (the
  retry row does not compile: prime_pool_emit's internal error).
- IDENTITY-1 (FIX-NOW), scripts/emit_sweep.py: both KEY@ORDER renumbering
  rules (gone, new) run in DESCENDING order. Self-test block "dumps
  KEY@ORDER: two rows of one key" (two declared rows of one key, both
  rules, a real mover beside them, an interleaved pair): PASS on the fix,
  the old code fails its first assert. scripts/tests/emit_sweep.py.test
  30/0.
- STRUCTURE-1 (FIX-NOW): one table printer `emit_seed_table(c, f, tag,
  rows)` reading `pcrec_dfa_seed_of`; `seeded` is rows = 1,
  `seed_table_primed` rows = `pcrec_dfa_seed_rows`. Moved below `struct
  DfaForm`. Byte-identical: 26 lever artifacts (the population) and 46
  default compiles (19 seeded tables) unchanged. The start-readers census
  loses `seed_table_seeded` (it now reads through the accessor);
  start_readers_check PASS (46 functions).
- CHECKS-5: run_product_emit.sh's header (the `x*(?=ab)[ab]+` `_match`
  cell is unprimed), product_prime.rxt's header (the 7th block is a
  lookahead; same line count, so no line id moved),
  run_sabotage_matrix.sh's prodemit comment (S4030-S4032, S4063-S4065).

## Docs

- checkers.md "(a) PRIME":
  - The false sentence is corrected. It now states the backward rule, the
    contract, the measured (c) consequence and default identity
    [r171 ANSWERS-1, K176].
  - IDENTITY-2: the Cost paragraph gains the emitted-source figures, which
    are what the cap charges. n = 16: 259,257 -> 608,427 bytes. n = 24
    refuses at 1,452,052 (unprimed 578,105). The size ladder first trips at
    n = 20. `(?<=a\w)é -e utf8`: 294,764 -> 805,474. All are the r171
    identity lens's measurements, cited, not re-measured here.
  - CHECKS-3: `before == -1` is marked UNWITNESSED, with its trigger.
- Gate item 7 gains the PLAN line for (c)'s commit [CHECKS-4]:
  - the reverse window-short and direction plants, witnessed on `(?=ab)|a`
    on `abab`;
  - (c) proves RECOVER's dead entry unreachable on the DEADSTART hosts, or
    says why not.
- Carried table: PRIME-ROLE-TABLE [STRUCTURE-2, PLAN]. Trigger: the next
  reader of the role map, (b) or (c).
- src/gen/CLAUDE.md names `primed`, `prime_pool_emit`, `dfa_prime_of` and
  K176 [STRUCTURE-9]. Two pointer lines were shortened to stay under 12 KB.
- tests/lookaround/CLAUDE.md now has 9 blocks / 80 cases and the runner's
  new sections.
- Pins moved:
  - rxtsource: CENSUS/RUNSH blocks +2 and lines +18; C3_PASS and
    C3_VERIFIABLE +18. Re-run standalone (tests/rxtsource/run_rxtsource_tests.sh):
    300/0, rc 0.
  - tests/startset/manifests/manifest_s2_vm_forced.tsv +2 (`:120`, `:133`:
    `RX_VM_START_SCAN "first-class"` under `--engine=vm`; auto arm `none`;
    no twins in the corpus). This file's checker (vmhat_checks.py, a
    whole-corpus compile) was NOT run here: it is owed in job 320.

## Gates

Run here (this lane, on the branch head before the report):
- tests/lookaround/run_product_emit.sh: 8 passed, 0 failed. Corpus 80
  cases, 9/9 blocks REACH, 15 `_match` cells, 4 roles, 9 deadstart cells,
  under ASan+UBSan.
- `tests/harness/run.sh tests/lookaround/product_prime.rxt` (default, VM):
  80/0, 0 compile failures.
- Drills: S4063, S4064 and S4065 were each planted into a copy of
  emit_dfa.c, swapped into a copy of libpcrec.a, and run_product_emit.sh
  run with that harness. All three are red (above).
- `make strict`: clean. `make test-spec-history test-plan-lint`: green.
  `scripts/m6read_check_sab_anchors.py`: every runner plant applies.
  No existing sabotage row anchors a changed line (grep).
- VALIDATE_ONLY on S4063-S4065: fields OK.
- tests/core/start_readers_check.py: green.
- scripts/tests/emit_sweep.py.test: 30/0.
- tests/rxtsource: 300/0.
- REACH for S4030-S4032 and S4063-S4065: `REACH_ONLY=1` waited on the box
  lock (a queued make test holds it) and was stopped by PID after 11 min.
  Each row's `SAB_REACH` was then evaluated by hand on the built tree:
  every expected line is present (S4063-S4065 exact; S4030-S4032 each
  expect line a substring of the output, as the matrix reads them). The
  full REACH runs in job 321.

OWED (queued, not waited on):
- `320-u2e2b2fix-test`: make test via perfrun.
- `321-u2e2b2fix-mech`: S4063 S4064 S4065 S4030 S4031 S4032 S963 S3949
  S3951 S3967.
- `322-u2e2b2fix-sweep`: full emit_sweep against 881a817fa, all streams.
  Declared movers: none.

Note: the branch also carries lane/wclassfix's select_engine change; its
own sweep is that lane's.

## STATE AT HANDOFF

- Branch `lane/u2e2b2fix`, head = this report's commit. Worktree clean
  after it.
- Rulings file `docs/dev/lanes/u2e2b2fix_rulings.md`: empty at every
  checkpoint; no R-n applied.
- Queued jobs (niced, `bash -n` and `--dry-run` passed; scripts in
  scratch jobs/): `320-u2e2b2fix-test`, `321-u2e2b2fix-mech`,
  `322-u2e2b2fix-sweep`.
- Next: r171b, the one-critic closure check. It re-runs the ASan/UBSan
  population on both trees (runner: scratch kit/asanpop.sh, population
  kit/pop.tsv).
- Open for (c): RECOVER's dead entry answers nomatch on the DEADSTART
  hosts, where libpcre2 matches. (c)'s commit owes the unreachability
  check, gate item 7.
