# r64rev4 report: walk_vector.md rev 4, the macro default (D240 addendum 1)

Lane r64rev4 (opus), 2026-12-29, branch `lane/memfn-r64rev4`, cut from origin/main @ 3a139fb2d. This lane is design only, with a hand-made prototype as evidence. Nothing under `src/`, `cli/`, `lib/`, `memfn/src/` or `tests/` was edited. The prototypes ran under the lane scratch, against `build/pcrec` built at the base with `make CC=gcc-16`.

## Summary

Rev 4 of `docs/design/memfn/walk_vector.md` answers the owner's D240 add. 1 and main's "R-64: `walk-function-default` ANSWERED" (`memfn/docs/requests.md`). By default the window search's byte walk is a file-scope macro, `#define <UP>_MF<h>_WV(<H>s, <H>n, <H>c) <the chosen search row's find text>`, and the statement only names it. Under a vector level, bracketed inserted lines redefine the same name to call the always-inline function. No default artifact's machine code moves (prototype 84 of 84 cells); the default needs no timing. Neither stop rule fired.

## What rev 4 changes

The new §0 states the form whole. Every sentence that put the function in the default output was found by grep and amended in place, each marked "rev 4": G3, G4, §3.1, the §3.3 table, §3.4.1-3.4.6, §3.5-§3.8, §4.1, §4.2, §4.4, §5, §6, §7, §8, §9.2-§9.4, §10 and §11. U2's function in the default output is WITHDRAWN (its timing was HOLD); U2 becomes U2', the macro, built on U2's branch. §7.1's default timing is replaced by §0.4's two proofs, and U3's yardstick is today's loop. The header, revision line and changelog name rev 4.

## The macro form

The brief's points 1-4, 6 and 9.

| point | choice | where |
|---|---|---|
| 1 names, home, undef | `<UP>_MF<h>_WV`. `<UP>` is derived once per art in the kit (`mf_art.up`, `toupper` over the D143 placeholder, which was built for it). The name is unique per site by its handle. It sits in E-find's define, at file scope, ahead of the matcher. The kit writes no `#undef` at OFF: the name is unique, the kit has no sink after the matcher, and pcrec's `code_undef_live` already undefs it at an inline-C segment block. One `#undef` is written at ON, just before the redefinition. | §0.1 |
| 2 hygiene | Every argument is a plain identifier, the three are distinct, they equal the parameters, none is a body-declared name, and the body holds no `#`. The check is `wrap_shape_check.py`'s argument rule. Sabotage: S5671 (arguments out of order) and S5672 (`(C)`, which only the rule can see). `mac.c` compiles under `-Wshadow -Werror` on 21 of 21 patterns. | §0.2 |
| 3 parentheses | DROPPED, and there is no `;` at the use. The expansion is today's piece token for token. Control: with main's parentheses the tokens differ on 21 of 21 while gcc-16 -O2 code is equal on 21 of 21, so only the census could decide. | §0.3 |
| 4 second proof | Tokens first (any host). Then a machine-code census over the u2time 606 rows plus the bench patterns: gcc and clang, -O2 and -O3, both boxes. The arms are OLD (the deny), NEW (the macro) and FUNC, the control: the redefinition with no level, which must move on at least U2's movers in each cell or the run is VOID. A NEW mover stops the unit and goes to main. No timing. | §0.4 |
| 6 writers | Kit text through `kit_out`/`kb_printf` with one format, `"#define %s(%s, %s, %s) %s\n"`; the use is `"%s(%s, %s, %s) "`. No pcrec stamp primitive, no hand-written `#define %s_` stamp. | §0.6 |
| 9 U2 kept | Kept: the slot, `ren_fn`, `fn_walk_holds` with SLOT-1, `WF_FIND_SERVES`, the plan fields, FDROUTE, `wf_srch_find`, the deny and its spec places, S5665 and S5667. Rewritten: `wf_fn_call` and `wf_fn_define`. S5666 moves to U3. The function-pair writers are removed at U2' (no caller; `-Wunused-function`) and restored at U3 from d0382ee93. The u2time population and census tool become the base of the proof. | §0.8 |

## The level choice

The brief's points 5 and 7.

| point | choice | where |
|---|---|---|
| 5 level choice | Through `formlevels.def` and `kit_walk`. At ON, bracketed whole lines are written in this order: `__body` (whose statement is the macro), the level blocks, the selector, then `#undef` and the redefinition. The same name stands for both forms. Deny: `walk-vector` (scalar layer, kept), plus `walk-vector-w16/-w32/-q16` at U3. No force row (a D77 trigger is in §8). | §0.5, §3.4 |
| 7 U3 yardstick | TODAY'S loop (the default, equal in machine code), so the function's own cost is inside U3's verdict. FUNC is timed beside it as a reported arm that is never judged. §7.1's default timing is WITHDRAWN and kept as U2's record. | §7.1, §7.2 |

The ON-side mechanism is (P) (ruling R-2): the ON text is the OFF text plus whole bracketed lines, and multi-line brackets stand for 0 SIMD-off bytes, so the accounting is exact with no sink change. It is a PROPOSED narrow C18 amendment that main rules, landing at U3 (see "For main").

## The proofs

- **First, tokens:** the default's `-E -P` token stream equals the deny's (today's), through gcc's and clang's preprocessors; any host.
- **Second, machine code (main's done-when):** the census over u2time's 606 rows plus the bench patterns, gcc and clang, -O2 and -O3, both boxes; arms OLD, NEW and the FUNC control, which must move on at least U2's movers per cell or the run is VOID. A NEW mover stops the unit and goes to main. The census is the code step's; the prototype below is its forecast, with main's 19-pattern x86 hand test.

## Prototype

Which text each check compared against (ruling R-2):

- **DEFAULT, the OFF-equals-today check.** `mac.c` was compared against today's artifact `off.c`, pcrec's own output at 3a139fb2d, in tokens and in machine code.
- **CONTROL.** `fn.c` was compared against `off.c` in machine code (it must move), and against U2's own splice `a1.c` in tokens (it must be U2's function form). It was never compared against today in tokens.
- **VECTOR ON.** The ON form was compared against today's ON artifact (tokens, text), and its answers against a separately compiled default build.

`macro_proto.py` covered 23 patterns of the brief's site classes. 21 have a walk site: 14 B-walk, 7 B-walk-table, 5 with d > 0. No d < 0 walk exists in the 143 or the 606.

| check | gcc-16 -O2 | gcc-16 -O3 | clang -O2 | clang -O3 |
|---|---|---|---|---|
| macro tokens = today (`-E -P`, both preprocessors) | 21/21 | | | |
| macro machine code = today | 21/21 | 21/21 | 21/21 | 21/21 |
| function control moved | 12 | 12 | 6 | 6 |
| control agrees with U2's Mac census | 21/21 | 21/21 | 21/21 | 21/21 |
| control tokens = U2's splice | 21/21 | | | |
| macro strict (`-Wall -Wextra -Wshadow -Werror`) | 21/21 | | | |

**The vector side, by hand (ruling R-1; `von_proto.py`).** Three sites were built at `-fmemfn-simd=armv8-a`: `\d{8}` (d = 0), `[aeiou0-9_]{2}[A-Z]` (d = 2) and `\w*\b\w` (table form). Each got rev 3's checked q16 body behind the redefinition.

- T1: the macro's tokens equal today's ON artifact.
- T2: the ON text minus its 35 inserted lines is the macro text.
- T3: R-2's narrow lint is clean, and both of its plants go red.
- T4: the statement holds `rx_mf1_c = rx_mf1_wv(..);`, and the loop survives only in `__body`.
- Strict compile: clean at gcc-16 and clang, -O2 and -O3.
- Answers: **0 of 2,557,206** differ from the default build, per site and cell, with the subject's end on a `PROT_NONE` page.
- Machine code: the q16 `tbl`/`cmtst`/`shrn` are in the object (gcc-16 4/2/2; clang up to 16/8/8) and absent from today's ON object (0/0/0).

**x86 gcc 15.2 is not on this Mac.** Those cells belong to the code step's census on the Linux box. Main's own hand test there was 19 of 19 equal.

**Stop rules:** neither fired. No macro artifact's machine code differs from today's on any pattern or cell, and every reader re-aims.

## Readers re-aimed

Point 8. Grep at lane/memfn-r64u2 2ec23723d (its tip 90b90762b has the same code) and at main 3a139fb2d.

- **Sabotage rows whose `SAB_BEFORE` quotes the walk's inline text writer: 2** (S5751 and S5752, on B-walk-table's writer). Their anchors do not move. The count for `wf_b_walk`'s writer is 0.
- **U2's three rows, whose REACH reads the walk's artifact text: 3.**
  - S5665: re-aimed from `_wv(` to `_WV(`.
  - S5666: withdrawn at U2' and returned at U3 as the redefinition without its assignment.
  - S5667: anchor kept; its REACH is re-aimed to the `#define` line.
- **New sabotage rows:** S5671 and S5672 (U2'); S5673 and S5674 (U3, R-2's lint).
- **REACH/MF_TRACE lines in the walk body's kit source: 0.**
- **Pins that move in TEXT while machine code stays equal: 11 groups** (§0.7's table). They are the (B) pin, the wrap shape, the span identity import, emit_sweep's `IDENT_MEMFN`/`DIFFER_PINS`, memfn_arm, g2_win_gen's `wv_body`, gensc's awk, the size figures (+414 becomes +89 bytes a site), decider_census (unchanged), the inline-C `#undef` line and formhash (0).
- Each moves in the same change as the code, as a (B) re-pin with no abi step (D207).

## For main

- **`walk-macro-on-side`:** (P) is written as a PROPOSED, NARROW C18 amendment for main to rule (R-2). Its lint is two grep-able patterns: `#include`, or this site's own `#undef`/`#define` pair of one body shape. It lands at U3, with the limits.md §8.3¶1 and match_api.md §6.3.10¶14 hunks. (R) is rejected because it needs an `MF_SITE_ABI` step, which is K264's open seam.
- **Review r414** is the next step (requests.md ORDER).

## STATE AT HANDOFF

- STATE: delivered. Tip: see the handback message (`git -C worktrees/r64rev4 log -1`).
- The rulings file `r64rev4_rulings.md` was re-read at each checkpoint. The last entry applied is **R-2** (the kit manager on `walk-macro-on-side`: take (P) as a proposed narrow amendment; its last bullet is "The amendment and the limits.md §8.3¶1 / match_api §6.3.10 hunks land at U3"). R-1, the vector side by hand, is applied too.
- Checks on the lane:
  - `make CC=gcc-16` rc 0;
  - `make strict CC=gcc-16` rc 0, under the Mac suite lock, which is now removed;
  - `make -s test-plan-lint`: 2 passed, 0 failed;
  - `make -s test-spec-history`: 11 passed, 0 failed;
  - `python3 -I scripts/summary_lint.py --drift`: rc 0. Five summaries drift on anchors this lane did not move; `search_kit.md` names requests.md's [WALK-VECTOR], main's;
  - `scripts/check_claudemd_size.sh --all`: 520 within limits.
- OWED: none in-lane. The machine-code census over the 606 rows and the bench patterns, and its x86 cells, are the code step's (§0.4).
