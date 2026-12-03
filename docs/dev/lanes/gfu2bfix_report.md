# gfu2bfix report: review r153's ruled dispositions on [GRAPH-FORM] U2b (still dark)

Lane gfu2bfix (opus), branch `lane/gfu2bfix` off `lane/gfu2b` 6e819e3a2, 2026-12-03.
Review: docs/dev/reviews/2026-12-03-r153-gfu2b.md. Rulings file: R-1 (main, 03:30), handled below.

## STATE AT HANDOFF

- Code commit for every gate: `938828858`. A later commit adds this report and one CLAUDE.md line (docs only).
- Commits, in order:
  - `ba84ccb1e`: the REV-EDGE design hunk, its own commit.
  - `3afa24673`: REV-EDGE code and check.
  - `83d121c4e`: check adequacy, CHARGE-UNTESTED, CHECKER-REBUILT, SIDE-POL, ISLAND-VARIANT, CHECKER-RECORD-CONST, four re-anchors.
  - `5a3c42092`: doc items.
  - `7829149b6`: plants S3793-S3798.
  - `581162ce5`: a W6 re-pin, reverted by the next commit.
  - `938828858`: R-1(a), the allocation fold.
- The mechanism is still DARK. Default output is byte-identical by construction (checker-free machines take no new branch, mix, refine or allocation). This is measured below: spot checks are local and done; the sweeps are queued.
- Owed by this lane: none. Verdicts that are still pending:
  - the box batch `b202612030340463829108` (strict already green);
  - three cloud runs. All of them reach main.

## REV-EDGE

**Design** (`ba84ccb1e`, graph_form.md's "REVISION 4, r153 hunk" and §3.4, §3.8, §3.9, §3.2 item 5):
- The obligation boundary is where THIS machine's UPCOMING side is absent:
  - forward: the right side, at pos == n;
  - reverse: the left side, at subject position 0.
- The reverse left edge gets its own **EDGE ACCEPT**. It is a per-view column (`DView.edge`: 0 means "same as (accept, adist)", otherwise 1 + distance), not a fourth view.
  - It is computed from the view's entries: the tentative `N_ACCEPT` threads whose payload survives `pay_end`.
  - It is a minimization input.
  - It is read at the termination break at pos 0, and by the never-match reader.
- No extra states.

**Code** (`3afa24673`):
- `Sides.up_abs`: `m->reverse ? left_abs : right_abs`. `pay_add` and the closure's `pay_end` read it, never `end_ok`.
- `view_edge()` fills the column for reverse machines with an upcoming checker, plain atom only.
- `accept_same`/`accept_hash` key it.
- minimize.c refines by it, through the same `refine_by_values` loop as `adist`.
- `pcrec_dfa_view_edge` is the accessor. `accepts_nowhere` reads it.

**Check:** product_check's `rev_start`:
- starts in the END view at e == n (`s0`), otherwise in `s1u[atom(s[e])]`;
- reads the edge at pos 0, and otherwise accept/adist under the atom of `s[pos-1]`.

Cases added, all green: `(?<!ab)c\z`/abc, `ab(?<=ab)$`/ab, `bc\z`/abc (a plain control), and `(?<=ab)\z`/xab. The last one is the only witness for the side selection; it was found by drilling the `up_abs` plant (S3794), because the briefed three stay green under it.

## FIXES BY ID

| r153 id | ruling | done | evidence |
|---|---|---|---|
| REV-EDGE | design first, then code | as above | `ba84ccb1e`, `3afa24673`; S3794, S3795 red; 4 cases green |
| P2-ERRORS | FIX-NOW | `p2_run` separates NOMATCH (-1) from INCONCLUSIVE (-2, any other negative rc, e.g. a match-limit hit). An inconclusive subject is SKIPPED and counted, never scored | `Tally.skip`; 0 skipped today |
| CHECK-SHAPES | FIX-NOW | (1) Atoms are read per position (`atom_at`, `catom[clsmap[]]`), and the multi-atom FAIL is removed. (2) The reverse build is skipped when `pcrec_nfa_has_bot`. (3) See REV-EDGE. (4) Cases added: mixed atoms `(?<=a)b(?=cd)`, `(?<=b )\bc`, `x(?=a)(?!ab)`; `^` hosts `^a(?=bc)`, `(?m)^a(?!bc)`; `(?i)a(?=bc)`; newline alphabets `a(?=.b)`, `(?<=\n.)a`; nullable bodies `a(?=b?c?)x?`, `(?<=b?)a` | all green; INFO line prints atoms |
| PAYCMP-UNPLANTED | FIX-NOW | Witness cases `(?:a(?=[ab]{4}c)\|b(?=[ab]{3}a))+`/abc and `a(?=[ab]{6}c)`/abc. V1 is planted as its own row, S3793. S3787's "equivalent" paragraph is dropped and now points to S3793 | S3793 red on 5 lines |
| ZERO-POSITIVE | FIX-NOW | Positives are printed per line. A line with 0 positives is a NOTE with its reason (no reverse machine / not reached / no positive subject) and is not counted. PASS needs pos > 0 | 47 NOTEs pinned |
| WIDTH-INPUT | FIX-NOW | The width walk runs on `mn` BEFORE `pcrec_nfa_mark_distances` | a mark_distances-only plant no longer reads as width lines (S3796: its 43 reds are the iff's) |
| NCHK-IFF-HALF | FIX-NOW | Live half planted (S3796: the pair copy turns N_CHK into N_EPS). S3789's title and description are reworded to its index-range half and point to S3796 | S3796 red on 43 lines, each the iff's internal error |
| GCHK-ZERO-CLAIM | FIX-NOW (doc) | internal.h's `DState.gchk` comment: zeroed only by a merging rebuild (`nparts < n`, verified in minimize.c's calloc path); U2c's reader must rely on neither value | `5a3c42092` |
| FLOOR-SLACK | FIX-NOW | Exact pins `PRODUCT_CHECK_PASS=269`, `PRODUCT_CHECK_NOTE=47` (run_core_tests.sh) | core suite: "269 sub-checks green, 47 notes (both pinned)" |
| CHARGE-UNTESTED (mandatory half) | FIX-NOW | One `subset_charge()` that adds AND tests (auto budget, then K7) at every charge site: `intern`, `pay_intern`, `gchk_intern`, `tmemo_grow` (which was not charged before), `clo_emit`. A mandatory machine refuses at the charge. §3.11 row added with the k = 26 decline pin, held under `ulimit -v` 2 GB in run_core_tests.sh | k = 16 now refuses on K7 in 0.56 s / 349 MB; k = 26 declines (it was 25 GB). S3797, S3798 red |
| CHECKER-REBUILT | FIX-NOW | A checker is built once per `Nfa` entry (`if (!chks[i].m)`). The §3.11 chain row is restated with the MEASURED binding point: the element term binds first, at (w+1)(w+2)/2 + w per forward build. K7 binds at w ~ 9,790 for one forward checker (w = 9,701 builds, w = 9,900 refuses), auto at ~7,750 (computed), and the check's two-`Nfa` driver at ~6,900 | `PCREC_DFA_BUILD_TRACE`: 1 checker-forward line per Nfa |
| NESTED-LOOP-GROWTH | PLAN | §3.11 row with measurement (N = 12/14/16: 1.4M/6.1M/25.6M charged, 16-20 states; N = 17 refuses in 0.47 s) and carried-table row (trigger: U3's admission, which pulls U6's subsumption forward) | graph_form.md |
| INTERN-FAMILY | PLAN | carried-table row (IdTab, one generation memo, one `resolve_into`, ZERO_AFTER's meaning), trigger U2c | graph_form.md |
| SIDE-POL-TWO-HOMES | FIX-NOW | `NState.side`/`pol` are deleted. The closure arm and entry scan read `nfa->chks[st->chk]`; `nfa_chk` and the pair copy no longer write them | builds clean under strict; product_check green |
| ADMISSION-COPY | DOC now, PLAN one home | The `checker_kind_ok` comment says it is a structural invariant, not the admission (captures and unbounded bodies are not refused). Carried row: the `product` row's `applies` is the one home (trigger U2c) | dfamemo.c, graph_form.md |
| ACCEPT-TWO-HOMES | DOC + PLAN | As-built paragraph names the departure; carried row (trigger U5's `ops`); §3.2 item 5 points to it | graph_form.md |
| ORIGIN-LOST | DOC + PLAN | The PcrecChk and dfa.c comments stop calling `look` P-79's hook and stop citing the lane report: it is a construction back-pointer. Carried row: source set by ON-DEMAND REPLAY, trigger U7/S24 | internal.h, dfa.c, graph_form.md |
| ISLAND-VARIANT-CARRIED | FIX-NOW (as ruled) | ONE builder `pcrec_build_nfa`; `NfaLower.island` is a member (record moved above `Nfa`); `Nfa.lower` replaces `Nfa.island`/`Nfa.look`; `pcrec_build_nfa_island`/`_marked` are deleted, and the tails non-combination check moved into the one builder; `pcrec_nfa_lower_island` added; `mark_distances` copies the pair whole (`*q = *o`); every reader renamed (dfa.c, nfa.c, kset.c, known.c, compile.c, dfamemo.c), plus three comments | 108 + 36 spot cells 0 diff vs gfu2b's base binary (adec08455 tree); sweeps queued |
| STALE-STAGE-A | FIX-NOW (doc) | dfa.c's stage-A paragraph deleted. tests/core/CLAUDE.md names S3781-S3792 (S3792 via the entry check) and S3793-S3798 | `5a3c42092` + the report commit |
| CHECKER-RECORD-CONST | FIX-NOW | `checker_build(cx, host, c, reverse)` builds under `host->lower` with `look = ERASE` | answer-identical by construction (island hosts carry no checkers) |
| GCHK-DENSE | FIX-NOW (doc) | As-built: dense `ncons`-wide tuples, every cell charged; sparse form and projection land together at U2c | graph_form.md |
| ROWS-FIT-iii | DOC | DECIDED in the carried table: the priming walk is its own build-site row with TWO limit columns, `cap` (rows, the TABLE cell type) and `cells` (rows x classes, TABLE_ENTRIES). Each column is a `limits.def` ID read through one accessor, which is r147 CAP-NARROWED's general form, so the two land together at U2c. **For the manager to confirm or re-rule**: the U2b brief's own text was not available to me either | graph_form.md |
| NONEMPTY-KEY | NOTED (a design line) | §3.9's Rev 3 sentence now keys on the UPCOMING checker, with the reason; carried-table row | graph_form.md |
| R-1(a), main's ruling | fix the class | See CHECKS AND PLANTS, "R-1". The class was NOT a swallowed NULL. It was a new allocation moving an exact injector pin. Fixed by removing the allocation, so W6 is back at main's own pin | `938828858`; `make alloc` green |
| R-1(b), main's ruling | re-run on a green base | S3644 and S3648 queued in mech2 on this tree, whose base is now green (test-resource's F6(b) was the same W6 red) | verdict pending (box batch) |

## PLAN AND DOC ITEMS

Written into graph_form.md:
- §3.11:
  - the restated chain-checker row;
  - a new k-optional-lookaheads row;
  - a new nested-loop row.
- Part 3.2/As-built: GCHK-DENSE, ACCEPT-TWO-HOMES, SIDE-POL, CHARGE, CHECKER-REBUILT, ISLAND-VARIANT, CHECKER-RECORD-CONST.
- A new **carried table** after the units table: "Carried from U2b's code round (r153)". Each row has its trigger:
  - the CHARGE-UNTESTED optional half: before ANY row admits the product;
  - NESTED-LOOP-GROWTH: U3's admission;
  - INTERN-FAMILY: U2c;
  - ADMISSION-COPY one home: U2c;
  - ACCEPT-TWO-HOMES: U5 `ops`;
  - ORIGIN-LOST replay: U7/S24;
  - ROWS-FIT-iii, decided: U2c's brief;
  - NONEMPTY-KEY: recorded.

Not filed as plan.md rows; these rows are graph_form.md's own carried list, as the brief placed them.

Observed, not fixed (ADMISSION-COPY's family, for U2c): `(?<=a|^)b` through the test-local row gives "internal error: a checker body outside the product's admission". `^` inside a body is refused by `checker_kind_ok` as an internal error rather than declined by an admission. Today only product_check's test row reaches it. It belongs to U2c's one-home row.

## GATES

Local, on `938828858` (or its parent for the noted items):
- `make -j16` clean. `make strict` clean.
- `bash tests/core/run_core_tests.sh`: rc 0, 13 checks. `PASS: product_check: 269 sub-checks green, 47 notes (both pinned)`.
- `make alloc`: rc 0, `W6 (compound split) 1141 1080 (94.7%)`, i.e. main's pin. tests/core/alloc_check.c is byte-equal to main's.
- Byte identity, spot (not the gate), against the gfu2b critics' `adec08455` base binary (`.c`, `.h`, stderr):
  - 108 cells (18 patterns x auto/dfa/vm x byte/utf8) after ISLAND-VARIANT: 0 diff;
  - 36 cells after the minimize fold: 0 diff.
- `python3 scripts/m6read_check_sab_anchors.py`: 1,483 rows / 1,546 sites, all resolve. Four rows were re-anchored for moved text, with the same intent: S3784, S3785, S3790, S890.
- Mech `VALIDATE_ONLY` on the 25 queued ids: 25 valid.

Queued: owner gfu2bfix, batch `b202612030340463829108`, in the lane tree. Each job waits for the previous one to go green and exits nonzero on a red.
- `200-…strict`: GREEN at handoff.
- `201-…sweep1`: emit_sweep `--ref adec08455`, corpus + `w.txt` (gfu2b's 85 lines + 10 r153 witnesses).
- `202-…sweep2`: the same with `--no-captures`.
- `203-…mech1`: S3781-S3798.
- `204-…mech2`: S1151 S1307 S746 S890 S1160 S3644 S3648.
  - S1160, S1307, S890 and S3784-S3798's touched rows came from a script over `git diff -U0 6e819e3a2 HEAD`: anchors within 3 lines of a changed hunk.
  - S1151, S746 and S890 are the briefed re-anchored rows.
  - S3644 and S3648 are R-1(b).
- `205-…test`: make test through perfrun.

Expected: 0 movers on both sweeps; 18 + 5 rows DETECTED; S3644 and S3648 UNDETECTED (their declared SAB_EXPECT) now that the base is green; make test green.

## CHECKS AND PLANTS

**Plants S3793-S3798.** Each was drilled red in product_check on a scratch copy of the tree (`/var/tmp/pcrec-pcrec/scratch/gfu2bfix/drill/`):

| id | plant | red lines |
|---|---|---|
| S3793 | `pay_same` answers equal (V1) | 5: the two PAYCMP witnesses |
| S3794 | reverse `up_abs` reads the right edge | `(?<=ab)\z` reverse (every positive) |
| S3795 | EDGE ACCEPT never filled | 6 reverse lines on `(?<!ab)…` |
| S3796 | pair copy drops N_CHK (NCHK iff, live half) | 43, the iff's internal error |
| S3797 | the 4 mid-closure charge sites add without testing (SAB_COUNT=4 plus a macro in the second edit) | the k = 26 decline row: OOM under ulimit instead of the K7 refusal |
| S3798 | a mandatory machine is not refused at the charge | the k = 26 decline row |

Drilled GREEN, so no row, with the reason:
- **The minimize edge refinement** (one `if (e != a)` removed): green on all 269 lines and on a bounded probe of 28 more reverse shapes. No case has two states equal in transitions, `accept` and `adist` but different in edge read. It stays as the minimization input contract (§3.2 item 5), unplanted. One-pass rule: this is not chased further.
- **Each single mid-closure charge site** (pay/gchk/tmemo/clo): each one is masked by the other three. Hence S3797 plants all four at once.
- **The reverse `has_end` key** (`!reverse &&`): green. It changes only whether a reverse product build has END views, not answers.
- **The pair copy dropping `mark`**: green. Marked machines are ERASE builds, so `mark` is unread there.
- **CHECKER-REBUILT** (once) and **CHECKER-RECORD-CONST**: answer-identical by construction. They show only in cost (the trace) or in a member no host carries yet.

**R-1(a), the allocation contract.**
- What the red was: gfu2b's `make test` failed in test-alloc and in test-resource's F6(b), which runs the same injector. W6 read 1088 of 1151 absorbed against its exact pin of 1080 of 1141.
- Defect CLASS: allocation-shape churn on the compound walk moving an exact absorption pin (D110). NOT a NULL swallowed as decline or fallback.
- House rule: coding.md 1.1, "every allocation failure routes through `pcrec_ctx_nomem`". It holds for every new site:
  - `git diff adec08455 HEAD -- src lib cli | grep -cE '^\+.*\b(malloc|calloc|realloc|strdup)\('` = **0** raw allocations added.
  - The same diff with `\b(pcrec_arena_alloc|arena_regrow|pcrec_scope_malloc|pcrec_scope_calloc)\(` = **24** added lines. All go through allocators that never return NULL: `arena_nomem` longjmps through `pcrec_ctx_nomem` (or aborts with no Ctx). So no caller can mistake a NULL for a decline.
- Measurement:
  - Main's injected build lists W6's absorbed points by file. Against it, this tree differed ONLY in arena.c (+8; scope record + block, 2 points per `pcrec_scope_malloc`). Every other file was equal (`scratch/gfu2bfix/mainalloc/`).
  - A CONTROL that folded minimize's `byv` scratch into `members`' allocation read exactly 1080 of 1141.
  - So the whole delta is one scope allocation per minimize call: 4 in the part compiles (absorbed, +8), and one in the outer compile (diagnosed, +2).
- Fix: keep the fold for real (`938828858`), one scope allocation of 3n ints. alloc_check.c is unchanged from main (the interim re-pin `581162ce5` was reverted in the same series).
- Sibling count: of the 24 allocation lines, `byv` was the only one on a CHECKER-FREE path (minimize runs on every machine). The other 23 run only when `nchk > 0`, which no default compile reaches while dark.

## CLOUD RUNS

Dispatched as the lane's last acts with an explicit ref (`9388288581eef7f361bc1abb1f346fef38d8ca42` = `938828858`, owner main): kinds test, mech and axes, as briefed. RUNS.md's default is to dispatch test first and axes only after test is green; the brief asked for all three. Each `cloudrun` printed `DONE rc=0 pushed 938828858 -> cloud/main/KIND/gfu2bfix-9388288 owner=main`.

`git ls-remote origin 'refs/heads/cloud/main/*/gfu2bfix*'`:

```
9388288581eef7f361bc1abb1f346fef38d8ca42	refs/heads/cloud/main/axes/gfu2bfix-9388288
9388288581eef7f361bc1abb1f346fef38d8ca42	refs/heads/cloud/main/mech/gfu2bfix-9388288
9388288581eef7f361bc1abb1f346fef38d8ca42	refs/heads/cloud/main/test/gfu2bfix-9388288
```

Verdicts arrive to main as CLOUD-DONE via queuewatch. The cloud mech run is the full matrix. S3644 and S3648 read there on a green base too.
