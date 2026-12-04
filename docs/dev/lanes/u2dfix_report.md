# Lane u2dfix report (2026-12-04)

Branch `lane/u2dfix`, worktree `worktrees/u2dfix`, cut from `lane/u2d` at 70f3908fe. It carries
review r162's FIX-NOW list (docs/dev/reviews/2026-12-04-r162-u2dcode.md and its manager rulings),
the manager's COMPLEXITY-1 overrule (charge the per-class stepping work), and the u2c3fix
follow-up (the CPU ratio row becomes an operation count). Everything is still dark: no default
byte moved, no abi bump. Rulings file `u2dfix_rulings.md`: empty at every checkpoint.

Commits: bdd9c7c07 (merge lane/u2c3fix), 548691260 (merge main), c900c2152 (WIP 1, code, checks,
plants), 0f1ccf5d0 (WIP 2, checkers.md), plus this report.

## Premise test

After step 0, `git grep -n twin_of -- src/ir/dfa.c` hit (the definition and the worklist store),
and product_check had no phase-closure check (its U2d facts loop checked only "a twin is a
RESOLVE state, a RESOLVE state has no switch"). The premise held. Each finding was then
re-checked on this tree before its fix:

- CHECKS-2: the compare-only drop (`s->phase == phase` removed from `intern`) stays green on the
  ordinary pass (704/0 on the final tree), as the critic said. The hash-only drop is ALSO green
  (704/0): it is not a defect, because the compare alone keeps the phases apart. So the row that
  needs a net is the compare; the hash edit alone gets no row.
- SIMULATE-1: the `wm = &m` mutant is green on every answer and facts line before the fix; only
  the two exact reverse count rows go red.
- COMPLEXITY-1: confirmed with the critic's own pattern files (table under "Charged stepping").

## Merge of u2c3fix

`git merge lane/u2c3fix` ran alone. Five files conflicted:

- `docs/dev/history/claude_md/docs__dev__lanes.md`, `src/ir/CLAUDE.md`, `tests/core/CLAUDE.md`:
  union (u2c3fix's text, then u2d's U2d sentence).
- `tests/core/run_core_tests.sh`: both comment blocks kept; the pins recomputed (below).
- `tests/core/product_check.c`: r161 reshaped the walkers (`rev_start` takes the primed row and a
  hits counter; `fwd_seed` takes the row and the `\G` flag; the facts block became behavioural).
  Resolved by taking u2c3fix's file and re-applying U2d's hunks onto it:
  `rev_start_from(cx, d, s, n, e, row, from, before, hits)` with `rev_start` its from-0 case;
  `find_all` through the new `fwd_seed`/`prime_row` (reverse primed at the match end);
  `reverse@from` primed at libpcre2's end and feeding the reverse `dist_accepts` evidence (the
  RESOLVE states' nonzero `adist` reads are reached only below `search_from`); find-all not driven
  on a `\G` host (a NOTE with its reason); U2d's phase/twin invariants inside r161's per-machine
  facts loop; the widened `CountCase` with u2c3fix's re-pinned windows.

One semantic follow-on of the merge: r161's behavioural `primed` reads "some start's answer moves
between its primed row and row 0", and U2d's `(?<!foo)bar` case over the alphabet `fxobar` is
exhaustive only to length 5, so no subject reached `foobar` and the search line read primed with
no evidence (FAIL). The alphabet is now `fobar` (exhaustive to 6); §3.9's lower-bound witness
`xoobar`@3 is the same case as `ooobar`@3. One compile error from the auto-merge: dfamemo.c's
priming-decline trace call lacked U2d's `built_resolve` argument.

`make strict` clean; pins 543/51 (u2c3fix) and 675/51 (u2d) -> 690/65: U2d's +147/+10 and +4
NOTEs on r161's two `\G` cases (no reverse machine: reverse@from and find-all are NOTEs).
`git merge main` then ran clean (548691260; no src/tests change).

## Fixes by id

- SOUNDNESS-1 (src/ir/dfa.c worklist): `const int tw = twin_of(...); d->st[si].twin = tw + 1;`
  with the reason in a comment. S3869's anchor moved with it (re-aimed: `const int tw = -1;`).
- SIMULATE-1 + CHECKS-5 (product_check facts): every state's byte transitions stay in its phase
  (`tr[c]` dead or same phase), and every start state (`s0`, each start-index row) is ADMIT.
  Drilled: S3871 red on 25 lines (was 2 count lines), the `wm = &m` mutant red on 28 lines (new
  row S3935), S3870 red on 25. S3871's REACH now names `(?<=ab{3})b*` (a closure line), not the
  count row.
- CHECKS-1: case `(?<=ba)d|ba[cd]|(?<=xy)e|xy[ef]` over `abcdxyef` (+13 PASS lines). Drilled red
  under S3864 AND S3865 (`reverse@from` 42 of 156 each). Both rows' REACH point at it.
- CHECKS-2: S3870 stays the two-edit row (its header now names S3934 and says the hash edit alone
  is not a defect). New S3934 = the compare edit alone. Its net is a new test-only lever,
  `Dfa.hash_collide` (src/core/internal.h, set by `pcrec_build_dfa` on a CHECKER PRODUCT only
  when `PCREC_DFA_HASH_COLLIDE` is in the environment): every state hashes to slot 0, so only the
  key compare keeps states apart. `product_check collide` reruns the answer cases under it, as a
  second pass of run_core_tests.sh with its own pins (689 PASS / 65 NOTE). Drilled: S3934 red
  on 23 lines of the collide pass, green on the ordinary pass. The pass takes 4 s.
- SIMULATE-2 (doc): §3.9 states that the switch is taken from the POSITION VIEW's state (END at n,
  EOL before a final newline), never the base state, with `(?<=ab)\z`, `(?<!ab)\Z` and
  `(?<!b\n)$` as U2e's cells. The same sentence is in EDGE-EMIT's carried row. U2e-2's row is not
  in this base, so it is left to its owner, as the brief said.
- CHECKS-3 (doc): `twin_of`'s comment names the EDGE ACCEPT read's missing reader (U2e's loop, if
  it records on the twin) and says its witness lands with U2e. The read stays (the review's lean).
- CHECKS-4 (doc): `twin_of`'s exactness is now credited to the tentatives-only projection: every
  RESOLVE entry is carried (`dist > 0`), so `rm->adm` is never read for a dist-0 thread. Same
  sentence in §3.9's r162 paragraph.
- SOUNDNESS-2 (PLAN): carried rows MACH-MODES (trigger: a fourth `Mach`) and STATE-KEY-FIELDS
  (trigger: the next key or reference field) in checkers.md's carried table.
- S3866's header says its net IS the exact pin and that the pin moves with any RESOLVE-form
  change, so a re-pin there must re-drill the row.
- COMPLEXITY-1 and the u2c3fix follow-up: the next two sections.

## Charged stepping

RULED (manager, overruling the proposed doc + PLAN): the per-class stepping is charged. A state's
entries are charged once at `intern`, but they are stepped once per byte class. In dfa.c's
worklist, a checker product (`sc.pr != NULL`) now charges each step `d->st[si].up[cu].nlist`
(the source view's entries; at least 1). A checker-free build does not charge, because charging
there moves default declines and bytes (the STOP condition). The carried row STEP-CHARGE-ALL
records that question, with a measured trigger.

Default identity: product builds are dark. `PCREC_DFA_BUILD_TRACE` on `(?<=ab)c`, `bar(?=baz)`,
`(?<!foo)bar` and `(?<=ab{3})b*` is identical to main's binary. The spot sweep and the owed full
sweep are listed under Gates.

The k-alternated same-reach family, `(?<=ab{n})b*|(?<=cb{n})b*|...` (the critic's p16/p8/p16w200
files). Each figure is product_check run on one case with VM options (K7's 48M budget): CPU user /
max RSS.

| case | before (stepping uncharged) | after (charged) |
|---|---|---|
| k = 16, n = 200 | builds 20,504 states, 44,775,734 charged, 4.90 s / 204 MB | refuses at `site=reverse`, 0.86 s / 33 MB |
| k = 16, n = 250 | refuses at `site=reverse`, 4.39 s / 214 MB | refuses at `site=reverse`, 0.89 s / 33 MB |
| k = 8, n = 250 | builds 31,879 (43,265,646 charged), 3.08 s / 194 MB | refuses at `site=reverse`, 0.87 s / 43 MB |
| k = 16, n = 200, ~95 classes | builds, 20.62 s / 218 MB | refuses at the build after the forward search (whose stepping now charges 29,861,121), 0.32 s / 19 MB |
| k = 16, n = 250, ~95 classes | refuses, 21.97 s / 214 MB | refuses, 0.33 s / 22 MB |

The pin: a product_check count row, k = 16, n = 200, must refuse on the element budget AT the
reverse build. Before the charge it built, so it is deterministic and needs no timing. Plant
S3936 (`step_charged = false`) is red on that row and on the four re-pinned windows. The
measured times are in §3.11's new row, not asserted.

Re-pinned charge windows, each ~+-7% (the reason is in each row's comment):
`(?:ab(?<=ab)){512}` 798,215 -> 1,590,794; the n = 31 priming family 474,073 -> 801,773; the
n = 26 cells family 317,453 -> 2,390,215 (73+ classes); `(?<=ab{64})b*` 103,105 -> 253,456. The
n = 250 cap row still builds 31,879 (now 13,503,434 charged). Every refusal row still refuses at
its own cap and site. §3.11's RESOLVE row now states the charge. The state cap still binds first
for k = 1; by the cubic, the element budget would bind at about n = 410 (auto) and n = 480 (dfa).
These are computed, not run.

## CPU pin as a count

r161's CPU ratio row (`(?:ab(?<=ab)){K}`, K 1024 -> 2048, least of 3 runs, at most x6.0) is now a
READ ratio row. `Ctx.chk_reads` (src/core/internal.h) counts every tuple-slot examination a
closure's checker read makes. There is one examination site, `slot_live` (src/ir/dfa.c), which
`gchk_get` now reads through. The row compares the forward search build's count at K and at 2K,
which are functions of the pattern alone:

- fixed: 1,047,554 -> 4,192,258, x4.00;
- S3904 planted (re-aimed so that its linear scan examines slots through `slot_live`):
  357,915,648 -> 2,863,314,944, x8.00, red;
- the bound stays x6.0, and no load moves either figure.

The limit: a read that bypassed `slot_live` would not be counted. The `Ctx` field's comment says
so. The CPU figures are r161's (x4.4-4.9 fixed, x7.2 planted, dev box, nice 19), kept in
checkers.md's r161 paragraph. `cpu_now`/`<time.h>` are gone from product_check. The row needs one
build per size instead of three.

## Gates

All of these ran inline, under `nice -n 19`, on the final code (c900c2152 + 0f1ccf5d0; later
commits change only docs):

| gate | result |
|---|---|
| `make strict` | clean (after the merge, and again after the code) |
| `make test-registry` | green: EXIT 0 (`$PCREC_TMPDIR/scratch/u2dfix/registry2.log`). The first attempt was invalid: a background run I thought had died was still running, so two runs in one tree overlapped, the definitions-oracle got REFUSED-A cells, and the codegen run was doubled. Both runs were killed by PID (safekill) and registry was re-run alone. |
| `make test-codegen` | green: 22/22 scripts, EXIT 0, no `*** [test-` line (`$PCREC_TMPDIR/scratch/u2dfix/codegen2.log`) |
| product_check (tests/core/product_check.c, built as unit_build builds it) | 704 PASS / 0 FAIL / 65 NOTE / 0 inconclusive; `product_check collide` 689 / 0 / 65. Runner pins set to these (tests/core/run_core_tests.sh) |
| scope_check (tests/core/scope_check.c) | 48 passed, 0 failed |
| identity vs main | 1,573 patterns (product_check's case list + every `pattern` line of tests/**/*.rxt, deduplicated, first 1,500), emitted `-p rx --features all` by main's binary (built from `git archive main` in scratch) and this tree's: 0 differ in bytes (the `#include` line aside), rc or stderr. `scripts/emit_sweep.py --limit 800` was started first but yielded to the queue's six pending jobs, so it was killed (no result); the full sweep is owed. The build trace on four lookaround hosts is identical to main's |
| perf instructions:u (perf stat -r 5, base = this branch's merge commit bdd9c7c07 built in scratch) | CLI `-p rx --features all`: `(?:a\|b)*a(?:a\|b){11}` +0.040%, `(?:(?:a\|b)*c)*d` +0.000%, `(?<=ab)c` +0.001%, `\b(?:a\|bc)+\b` +0.002%, `(?<=foo)bar(?=baz)\|(?<!x)y+` +0.003%, `(?:(?:a\|b)*(?:c\|d)*)*e` +0.002%, `(?m)^(?:a\|b)*$` +0.002%. Nested-loop and context product family (product_check on one case, -r 3): `(?:(?:a(?=a{0,8}b))+)*` +0.003%, `(?:(?:a(?=a{0,12}b))*)*` +0.003%, `(?<=ab)c\B` +0.004%, `(?m)(?<=a\n)b$` +0.006%. The k-alternated family: see "Charged stepping" (0.9 s from 4.4-22 s). All within 1% |
| plants drilled red (each planted into a copy of its file, ar'd into a copy of libpcrec.a, product_check relinked; `$PCREC_TMPDIR/scratch/u2dfix/drill/`) | S3864 3 FAIL (incl. the new witness), S3865 3 FAIL (incl. the new witness), S3866 2 (counts), S3870 25, S3871 25, S3904 1 (the read row, x8.00), S3934 23 (collide pass; 0 on the ordinary pass), S3935 28, S3936 5 |
| `python3 scripts/m6read_check_sab_anchors.py` | all runner plants apply (after S3869's and S3904's re-aims) |
| mech VALIDATE_ONLY on the 23 owed rows | 23 definitions valid |


## STATE AT HANDOFF

STATE: delivered, validation partly owed. Last ruling applied: none (`u2dfix_rulings.md` empty at
every checkpoint).

Owed queue jobs (job files in `$PCREC_TMPDIR/scratch/u2dfix/jobs/`, each dry-run before queueing):
- `u2dfix-test` (queued as 217-u2dfix-test): make test through perfrun.
- `u2dfix-mech` (218-u2dfix-mech): S3864-S3873, S3904-S3913, S3934-S3936 (23 rows).
- `u2dfix-sweep` (219-u2dfix-sweep): the full emit sweep `--ref main`, output `$PCREC_TMPDIR/scratch/u2dfix/sweep`.

Resume points for a fresh agent:
- Read each verdict with `scripts/verdict`.
- A red `test-core` on the product_check pins means re-reading `$WORKDIR/product_check*.out`: the
  pins are 704/65/0 and collide 689/65.
- A sweep mover would contradict the inline identity spot (0 of 1,573). If one appears,
  STEP-CHARGE-ALL's premise (product builds are dark) is the first suspect.

Not done, by design:
- U2e-2's row text (not in this base; left to its owner).
- A hash-only S3870 split row: the hash edit alone is answer- and size-identical, so it is not a
  defect.

