# Lane gfu2bfix2 report: review r154's ruled dispositions on [GRAPH-FORM] U2b (still DARK)

Branch `lane/gfu2bfix2`, off `lane/gfu2bfix` bb5b80286. Commits: `401138680` (code, tests, plants), `113f630ca` (graph_form.md), then this report.
Governing text: main's docs/dev/reviews/2026-12-03-r154-gfu2bfix.md, "Manager rulings". The rulings file stayed empty.

## STATE AT HANDOFF

OWED: none (the box batch and cloud runs below are dispatched; their verdicts go to their owners).

- Every r154 item is done. CHECKER-FREE-COST reached its target: every heavy row is within 1% of BASE.
- U2b is still dark: no row admits `N_CHK`, and `sc.pr == NULL` on every shipped build. Byte identity against adec08455 was spot-checked locally (24 cells, 0 diffs). The sweeps are queued.
- Local checks are green on the final tree:
  - `make -j16` and `make strict` are clean.
  - `tests/core/run_core_tests.sh`: rc 0, 13 checks; `PASS: product_check: 309 sub-checks green, 49 notes (both pinned)`.
  - `m6read_check_sab_anchors`: 1,487 rows / 1,550 sites, all resolve.
  - `check_claudemd_size --all`: OK.
  - Mech VALIDATE_ONLY on the 40 queued ids: 40 valid.
- `make alloc` was not run locally. Its box-lock wait sat behind gfu2bfix's own queued test, so I stopped it. The queued `make test` carries `tests/resource` alloc_check (W6 at main's pin).
- In flight: the box batch `b20261203042935968147` (owner gfu2bfix2, a frozen snapshot of `113f630ca`) and three cloud runs on `113f630ca` (owner main). This report commit is docs only and comes after the snapshot. Verdicts reach the owner through queuewatch/monread; nothing is owed by the lane.

## FIXES BY ID

- **CHECKER-FREE-COST** (DONE). The fast path is chosen once per build, never tested per step:
  - `make_state` (with `closure` and `clo_walk` inlined into it, `always_inline`) is instantiated twice on a compile-time `const bool prod`: `make_state_plain` and `make_state_prod`.
  - The build declares its instance once, in a first-match table: `Mach.make = make_state_of[sc.pr != NULL]`.
  - The walk's product state moved to `CloProd`, behind one pointer `Clo.p`, so the checker-free `Clo` stays register-resident.
  - `clo_open` is `always_inline`. Out of line it took `&cl`, which forced the record to memory: 43 stores per closure, +3.9% on `(?m)^\w`.
  - `pmemo_next`, `pay_same` and `view_same` are `inline`.
  - An earlier per-closure function-pointer variant (CloseFn) was measured worse (+8.6%) and reverted.
  - Figures: COMPILE COST below.
- **ALLOC-RESIDUAL** (NOTED). `DView` stays 32 bytes, against BASE's 16. Its instruction cost is inside the 1% table. It is recorded in graph_form.md §3.2's r154 As-built paragraph.
- **ACCEPT-TWO-HOMES** (DONE). `pcrec_dview_accept_cmp` (an order: accept, adist, edge; 0 means the same output) and `pcrec_dview_accept_hash` sit beside `DView` in src/core/internal.h.
  - `view_same` and `dhash` read them.
  - minimize.c's `accept_partition` sorts each atom's accepting states by that order (`AccKey`) and refines one run of equal outputs at a time.
  - `value_cmp`, `refine_by_values` and the per-bit/adist/edge loops are deleted, as are dfa.c's `accept_same`/`accept_hash`.
  - Output is byte-identical: the partition is the same key-equality partition, canonicalized by lowest member. The spot check showed 0 diffs; sweeps are queued.
- **EOL-VIEW-UNCHECKED** (DONE, from the critic's patch). product_check now steps from the position's view:
  - forward `fwd_end` steps `d->st[v].tr`, so EOL is included;
  - reverse `rev_start` takes `view_at` at the top of every iteration.
  - New rows: `b*$`/`b\n`, `a\Z`/`a\n` and `a$\n`/`a\n` (plain); `(?<!ab)\Z`/`ab\n` and `(?<!b\n)$`/`ab\n` (product).
  - Drilled under the old simulation: forward 11 FAIL; reverse 1 FAIL (`a$\n`, 2113/2113).
- **EDGE-MIN-UNWITNESSED** (DONE). The edgecol witness `(?<!ab)xc|(?<=[^b]|[^a]b)yc|c` on `abcxy` (PRODUCT) was added.
  - S3799 (the order ignores `edge`) is red on it: `reverse: 955 of 14344 wrong`.
  - V2 is row S3800 (minimize runs keyed on accept only).
- **DECLINE-ROW** (DONE). The builds are caller-owned (`Builds B`) and freed after the driver on both paths, so there is no heap leak on refusal.
  - valgrind on the decline row: `definitely lost: 0 bytes` in parent and child, `ERROR SUMMARY: 0 errors`.
  - The K7-vs-OOM verdict no longer depends on the runner's `ulimit`: the row forks a child that sets its own `RLIMIT_AS` (2 GB).
  - Under AddressSanitizer it is a NOTE (not run). The runner moves one row PASS to NOTE by name under an ASan `SANFLAGS`: 308/50.
  - `k >= 22` is enforced (`DECLINE_MIN_K`). Measured under S3797 (charge untested): k = 18, 20 and 21 still decline (peak RSS 457/716/1366 MB). At k = 22 the planted tree is red (`no K7 refusal (child exit 1)`, 1.9 GB) while the base declines (0.34 s, 241 MB). The pattern stays at k = 26.
- **EDGE-UNROUTED** (DOC). The design text now routes the edge column:
  - §3.2 item 5's minimization input contract names it.
  - §3.4 has a new "Who emits the read" bullet. Today `dir_rev_bound_accept` reads the plain accept. The owner is the stage that first emits a reverse product machine (U2c if its lever reaches the reverse loop, else U2d).
  - 6.3's abi bullet and the U2/U4 lists name it.
  - 6.3's plant table gained two rows: termination-break plain accept `(?<!ab)c`/`c`, and reverse INIT resolves obligations `ab(?<=ab)$`/`ab`.
  - The carried table has a new EDGE-EMIT row with that trigger.
- **EDGE-NOWHERE-UNREACHED** (DOC, accepted as drafted). §3.4, §3.8 and the comment at `pcrec_dfa_accepts_nowhere` now say the edge term is the general form for a future reverse-machine caller. Every caller today passes a forward machine.
- **SIDE-POL-3.1** (DOC). §3.1: `N_CHK` carries only `chk`; `side` and `pol` have one home, `Nfa.chks[chk]`.
- **ISLAND-STALE-TEXT** (DOC). §3.1's "three NFA entries" is now one (`pcrec_build_nfa`). Comments were updated in compile.c, dfamemo.c, kset.c and facts.h, and in src/ir/CLAUDE.md's two lines: `Nfa.lower.island`, `Nfa.lower.look`, and the one builder.
- **INCONCLUSIVE-PATH** (DONE). The tally's `skip` is renamed `inc`. Reverse inconclusives are counted. PASS lines say "N inconclusive". NOTE reasons are first-match by cause: no reverse machine; every reference call inconclusive; not reached (priming); no subject compared; no positive subject.
- **S3796-FIGURE** (DONE). The header says 44 then (it had said 43), and 47 on this lane's case list (drilled: `FAIL=47`).
- **QUOTE-NIT** (DONE). The r153 As-built paragraph no longer quotes item 5. It records that the departure closed.
- **UNPLANTED-NETS** (DONE). V3 is S3801 (edge distance 0, `view_edge`): red 6 lines. V4 is S3802 (the one builder drops `island`): caught by the charstep corpus. REACH is the `\bé\b` char-step scan, and under the plant the compile errors with "a context assertion's set is not byte-expressible".
- **NESTED-LOOP-CAUSE** (DOC + PLAN). §3.11's nested-loop row and the carried NESTED-LOOP-GROWTH row now give the cause as checker duplication by quantifier copies (`X X*`). The PLAN general form is the checker list keyed by content (at least by `look` node), one `chk` id per distinct checker. The unlock is m-fold less charge and `gchk` width. The trigger is U3's admission.
- **ROWS-FIT-iii** (DOC). "for the manager to confirm" is dropped; the item is marked CONFIRMED (r154).

## COMPILE COST

`perf stat -e instructions:u`, min of 3, `--features all -p rx -o OUT --pattern P`.
- BASE: adec08455's `build/pcrec`, at /var/tmp/pcrec-pcrec/scratch/crit-gfu2b/base/build/pcrec.
- SUBJECT: this lane's final `build/pcrec` (`113f630ca`).
- Script: /var/tmp/pcrec-pcrec/scratch/gfu2bfix2/perf.sh, rows in rows.tsv.
- BASE was re-measured beside SUBJECT; its two runs agree within 0.01%.

| flags | pattern | BASE | SUBJECT | change |
|---|---|---|---|---|
| `-e utf8 --ucp` | `(?m)^\w` | 410362722 | 412229911 | +0.46% |
| `-e utf8 --ucp` | `\b\w{2,6}\b` | 264226521 | 264214788 | -0.00% |
| `--engine=dfa` | `(?s).*a.{3}b` | 43651370 | 43676262 | +0.06% |
| `--engine=dfa --no-captures` | `(a\|b)*abb(a\|b){3}` | 106926887 | 106948085 | +0.02% |
| - | `[ab]*a[ab]{7}` | 130289618 | 130603232 | +0.24% |
| - | `\d{1,3}(?:\.\d{1,3}){3}` | 101960101 | 101980526 | +0.02% |
| - | `(?:[^c]{0,4}?)$` | 15897534 | 15908924 | +0.07% |
| - | `[\s\w]*$` | 8747543 | 8751102 | +0.04% |
| - | `(?:foo\|foobar\|fo{2,4})+baz` | 52661071 | 52682750 | +0.04% |
| `-e utf8 --ucp` | `(?:\w+\s){2,3}\w+` | 13567769282 | 13267653982 | -2.21% |
| `-e utf8 --ucp` | `(?:\w+\s){2}\w+` | 10516765142 | 10289725213 | -2.16% |
| - | `(a\|b)*a(a\|b){11}` | 314573078 | 317294663 | +0.87% |

- The lane's start tree (bb5b80286) was +5.93% on `(?:\w+\s){2}\w+` and +2.95% on `(a|b)*a(a|b){11}`.
- The residual on `(a|b)*a(a|b){11}` is about 2.2M instructions, in `pcrec_dfa_accepts_nowhere`. It is the extra `edge` read per state over 351 calls from `pair_matches_nothing`, as shown by callgrind.

## GATES

Local: see STATE AT HANDOFF.

Box batch: owner gfu2bfix2, batch `b20261203042935968147`. Each job runs in one detached snapshot of `113f630ca`, waits for the previous job to go green, and exits nonzero on a red.
- `200-…strict`: `make strict`.
- `201-…sweep1`: `emit_sweep.py --ref adec08455`, corpus plus `w.txt` (gfu2bfix's 95-line witness file, copied). Expected: 0 movers.
- `202-…sweep2`: the same with `--extra=--no-captures`. Expected: 0 movers.
- `203-…mech1`: S3781-S3802 (S3803-S3810 unused).
- `204-…mech2`: every row whose `SAB_FILE` is src/ir/dfa.c or src/opt/minimize.c, plus gfu2bfix's re-anchored rows (S746, S890) and S3644/S3648 (UNDETECTED by declaration), plus S1340 (internal.h inline/frame). The ids: S69 S71 S262 S337 S341 S882 S1151 S1159 S1160 S1171 S1307 S3034 S3599 S746 S890 S3644 S3648 S1340.
- `205-…test`: `make test` through perfrun, with `tests/resource` alloc_check at main's W6 pin and the product_check pins 309/49.
- At handoff all six were pending behind gfu2bfix's own `205-…test`.

## CHECKS AND PLANTS

The product_check case list grew from 269/47 to 309/49. Under ASan the pins are 308/50, set by name in run_core_tests.sh.

Drilled locally: each plant applied to a tree copy, product_check rebuilt and run (/var/tmp/pcrec-pcrec/scratch/gfu2bfix2/drill.sh).

| row | edit | product_check |
|---|---|---|
| S3784 (re-aimed) | the one order's `adist` line deleted (internal.h) | 46 FAIL (`a+?(?=a?b)` search 4170/8491, and others) |
| S3799 (new) | the one order's `edge` line deleted | 1 FAIL, the edgecol witness reverse 955/14344 |
| S3800 (new) | minimize's run boundary compares `accept` only | 46 FAIL, including the edgecol witness reverse 434/14344 |
| S3801 (new, V3) | `view_edge` distance 0 | 6 FAIL |
| S3802 (new, V4) | `pcrec_build_nfa` drops `lower->island` | 0 here; the charstep corpus catches it (REACH: `RX_DFA_SCAN "char-step"` on `\bé\b`; the planted compile errors) |
| S3795 (re-anchored) | `vw[v][u].edge = prod && m->edge && u == UPC_PLAIN` | 9 FAIL |
| S3796 (figure) | pair drops chk | 47 FAIL |
| S3793 | unchanged | 5 FAIL |
| S3794 | unchanged | 1 FAIL |
| S3797 | charge untested | 1 FAIL, the decline row (`no K7 refusal`) |

## CLOUD RUNS

`scripts/cloudrun --owner main --kind K --name gfu2bfix2-113f630 --ref 113f630caabff40cca01eda3aeeaba7ea2462b8d`, for K = test, mech, axes. Each printed `cloudrun: DONE rc=0 pushed 113f630ca -> cloud/main/K/gfu2bfix2-113f630`. Verdicts arrive to main as CLOUD-DONE.

```
$ git ls-remote origin 'refs/heads/cloud/main/*/gfu2bfix2*'
113f630caabff40cca01eda3aeeaba7ea2462b8d	refs/heads/cloud/main/axes/gfu2bfix2-113f630
113f630caabff40cca01eda3aeeaba7ea2462b8d	refs/heads/cloud/main/mech/gfu2bfix2-113f630
113f630caabff40cca01eda3aeeaba7ea2462b8d	refs/heads/cloud/main/test/gfu2bfix2-113f630
```

