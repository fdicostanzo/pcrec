# Lane u2e2b3 report: U2e-2 step 3, emitter (b) RESOLVE: STOPPED on the premise

Lane u2e2b3 (opus), 2026-12-04. Branch lane/u2e2b3, cut from lane/land1204b 6a39ef3ca (main + U2e-2 step 2 (a) PRIME + K176). Build go: owner 2026-12-04, "u2e2-build: go". Design: docs/design/checkers.md, "U2e-2: the emitter (REVISION 7)", section "(b) RESOLVE".

STATE: stopped

The lane STOPPED under its brief's STOP RULE: (b) has no answer-correct witness until (c) lands. That makes gate item 3a ("a red file at its commit is a finding, never a skip") impossible to meet for a (b)-only commit. No `src/` change was made. The one deliverable that does not depend on (b), r171c NOTE-2, is done.

## Premise test

The brief's premise test: compile `(?<=ab)c+` under `--harness=product --harness=product-emit --engine=dfa`, record what the reverse loop does today, and compare its answer on `abc` from 2 with libpcre2.

On the unmodified branch (6a39ef3ca, `build/pcrec-harness`, `-p rx --features all`):
- The artifact is `RX_ENGINE "dfa"`, `RX_DFA_START "reverse-pass"`, `RX_DFA_SCAN_EDGE "range"`.
- The reverse loop is today's plain walk: `if (rewind_position <= search_from) break;`. It has no twin table, no floor variable and no switch. It records `match_start_position = rewind_position` on a plain 0/1 accept table (`rx_reverse_is_accepting[28]`, cells 0/1; states 5 and 6 accept).
- `abc` from 2: the artifact says nomatch; libpcre2 says `2 3`.
- `abc` from 0: the artifact says `0 3`; libpcre2 says `2 3`.
- Differential (scratch kit `kit/cmp.sh`: every subject over `abcx` up to length 5, plus `abc` and `abcc`; `_search` and `_match` from every start, and find-all, against libpcre2 10.46): 59 bad cells.

So the reverse loop today is the missing RESOLVE (the walk stops at `search_from`), as expected. But the second cell (`abc` from 0, `0 3`) shows that a second site is missing too: the accept VALUE.

### The finding: (b) cannot be answer-tested before (c)

The reverse pass's contract is "the least `pos + adist`". It is stated by product_check's `rev_start_from`/`rev_read` (tests/core/product_check.c) and by checkers.md (c).

Every accept recorded in the RESOLVE phase sits at a position `pos < search_from`. The true start is `>= search_from`. So `adist >= 1` at every RESOLVE-phase accept, and a record of the plain `pos` there is ALWAYS wrong. The lookbehind's ADMIT-phase accepts carry `adist >= 1` as well, because the accept follows the checker's own bytes.

The emitter writes `1 + adist` into the accept cell and decodes it with a MIN record only at (c). Until then it records `pos`.

Measured: RESOLVE alone, spliced by hand into the premise artifact (scratch `splice/b.c`). The splice adds the twin table (states 1 -> 2 and 3 -> 4, premultiplied 4 -> 8 and 12 -> 16, the design's E-9 values), `reverse_floor` = `search_from`, then `max(0, search_from - 2)` after the switch, and the switch at the floor, exactly as (b)'s Shape paragraph writes it. It adds no (c) decode. Same differential:

| tree | `abc` from 2 | `abc` from 0 | `xabc` from 2 | bad cells |
|---|---|---|---|---|
| today (a) | nomatch | `0 3` | nomatch | 59 |
| (a) + RESOLVE, no (c) | `0 3` | `0 3` | `1 4` | 59 |
| libpcre2 | `2 3` | `2 3` | `3 4` | - |

With RESOLVE but without (c), a nomatch becomes a match whose start lies BELOW `search_from`. That breaks the search contract, a worse class than a lost match. And the "no RESOLVE" plant (gate item 7) cannot be green when unplanted on any witness.

The design already orders the commits this way. checkers.md "Remodels, in landing order" says: "Then the emitter commits (a) (with `prime_pool_emit`), (c), (b), (d)". Gate item 3a lists the after-(c) file before the after-(b) file. u2e2b2's report "Next unit" line ("(b) RESOLVE ... then (c), the accept value") inverted the order, and this brief inherited it.

This trips the STOP RULE twice:
- a premise fails;
- every answer on the (b) witnesses would differ from libpcre2. Each of those cells is a (c) cell, which leaves (b) with no witness of its own.

**Recommendation**: a fresh lane builds (c) and then (b), in the design's order. (c) first, with its own `.rxt` file (`bar(?=baz)`, `z(?=ab)`, `(?=ab)|a`, ...). Then (b), with the after-(b) file, which is then answer-testable. Nothing in (b)'s design needs to change.

## Built

- r171c NOTE-2 (DOC, ruling 5): `tests/mech/sabotages/S4063_reverse_dead_entry_dropped.sh` is narrowed to what its plant does. Its header line and `SAB_DESC` now say the plant edits only `emit_scan_loop`'s `seeder` arm, the one RECOVER takes; rev-end's and the landmark walk's reverse forms pass no seeder and keep the test. SAB_BEFORE/SAB_AFTER/REACH are unchanged. Commit 514daa72f.
  - `VALIDATE_ONLY=1 bash tests/mech/run_sabotage_matrix.sh S4063`: FIELDS OK.
  - `python3 scripts/m6read_check_sab_anchors.py`: every runner plant applies.
  - The pre-commit staged checks passed 52/0.
- (b) itself: NOT built (STOP RULE). The R9 bound column is already on main from step 1 (u2e2b1, 3a115bf1f and 6e3f84670): `DfaDir.bound`, with `dfa_form_derive` formatting `at_bound`/`scan_more` once. So (b)'s remaining work is exactly what the design states:
  - the `reverse_floor` pick in `dfa_form_derive` on `reverse && resolves`;
  - the twin table (state-valued, the form's state type);
  - the bound arm's switch in `acc_emit_tail_scalar` and the by-class tail via `emit_bound_accept`;
  - the floor locals;
  - the `before` read through `pcrec_nfa_side_reach(&job->rnfa, CHK_UPCOMING)`.

  The splice above confirms that the Shape paragraph's text compiles and runs as written.

## Gate

None of the gate items for (b) were run, because no (b) code exists:
- Items 1 and 2 (strict, identity): no `src/` change. The branch's only change is a sabotage row's comment and description.
- Item 3a: impossible before (c) (the Premise test).
- Item 7: the three (b) plants (no RESOLVE, the switch from the base state, the scan-edge member test ignoring the twin) are not built. The third already exists from step 1: S4003, R8's `same_shape` conjunct, red on product_check.
- Items 8 and 9 (ASan/UBSan, cost): no witness artifact exists.

What did run: S4063's field validation and the sabotage anchor check (see Built).

## Cost

None measured: nothing was built. The splice's emitted additions for `(?<=ab)c+` are the design's own cost line: a 28-cell u16 twin table, two `size_t` locals and one compare-and-switch block in the reverse loop.

## Carried

For the (c) lane, and for the (b) lane after it. Nothing here was built.
- **r171 CHECKS-4, PLAN to (c)'s commit.** The reverse window one byte short, and the reverse window walked in the wrong direction. Each is a plant witnessed by `(?=ab)|a` on `abab` (find-all from 0).
- **Gate item 7's dead-start proof.** (c)'s commit proves RECOVER's dead entry unreachable on the DEADSTART hosts (a marked-copy count of 0), or says why not. The DEADSTART cells' REACH turns red at (c) by design and moves to DEADCOST.
- **r171c NOTE-1 (ruling 4).** K176's `e == n` clause and its constant-seed clause of `dfa_seeded_entry_can_be_dead` have no witness today. (c) gives each a witness or proves it unreachable, and K176's text names both.
- **The order itself.** (c) before (b), per checkers.md "Remodels, in landing order" (this report's finding). The after-(b) `.rxt` file's cells (`(?<=ab)c+` `abcc` -> `2 4` and `abc` from 2 -> `2 3`, `(?<=c|zca)a*`, `(?<=a\d{5})c+`, ...) are answer-testable only on a tree with (c).
- **u2e2b1's reconciliation for (c).** emit_attempt has 11 `last_accept_position = scan_position` sites against the design's ten; the eleventh is the class-indexed record.

## STATE AT HANDOFF

- STATE: stopped (premise: (b) needs (c) first). Branch lane/u2e2b3. Head is this report's commit, on top of 514daa72f (NOTE-2). The worktree is clean after it.
- Rulings file `docs/dev/lanes/u2e2b3_rulings.md`: empty at every checkpoint. Last R-n applied: none.
- OWED: none queued. The DELIVER file's `u2e2b3-test`, `u2e2b3-mech` and `u2e2b3-sweep` (keys 360-362) were NOT queued: no `src/` change exists for them to test. The only change is S4063's comment and description, which was field-validated (see Built).
- The manager was messaged about the stop and the recommendation before this report.
- Scratch, not committed: `/var/tmp/pcrec-pcrec/scratch/u2e2b3/`. It holds:
  - `base/`: the 6a39ef3ca binaries;
  - `kit/`: cmp.sh, drv.c, odrv and orc, copied from u2e2b2's scratch;
  - `prem/`: the premise artifacts;
  - `splice/`: the RESOLVE-only splice `b.c`, its outputs `g0`/`g1`/`want` and the subject list `subj`.
