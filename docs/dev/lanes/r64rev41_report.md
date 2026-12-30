# r64rev41 report: walk_vector.md rev 4.1, from review r414's rulings

Lane r64rev41 (opus), 2026-12-29, branch `lane/memfn-r64rev4` (worktree `worktrees/r64rev4`), on rev 4's tip 554f8e0a6. Design only, plus re-running and fixing the prototype evidence. Nothing under `src/`, `cli/`, `lib/`, `memfn/src/` or `tests/` was edited. Rulings applied: r414's "Rulings" section (every disposition accepted) and the lane rulings R-1 and R-2 of `docs/dev/lanes/r64rev41_rulings.md` (restated in the doc where they bind, since the file is gitignored).

## Summary

`docs/design/memfn/walk_vector.md` is now **rev 4.1**. Its change list at the top names every W id. All 11 FIX-NOW items (W1-W9, W11, W13) and all 6 DOC items (W10, W12, W14-W17) are applied, as ruled, plus the notes N1 and N2. W6's and W7's U3 plants now carry ids from main.

**The two choices:**
- **W1:** the selector is written as `kit_selector("<H>wv", "<H>wv__<top>", NULL, -1, ..)`, with `top` NULL. Reason: it is today's writer, unchanged, at the one mode r414 hand-executed equal to OFF (176 = 176). A new no-bracket mode at H6 would buy nothing.
- **W13:** choice (i). The literal declared shape IS the check of main's plain-name rule, and A1-A4 are stated as its consequences. Reason: the shape alone already reds every violation, so separate clauses would be unwitnessed text.

**The census verdict (W2, W3, R-1).** It is judged per cell, where a cell is a box, a compiler and a level. It has four parts:
1. A counted FLOOR on rows COMPARED: Mac 605 (of 606), x86 617 (of 1,018).
2. NEW equals OLD in machine code.
3. FUNC moves at least as many rows as U2's mover set in that cell.
4. FUNC's mover SET equals U2's, joined by id. Rows whose OLD text moved since U2's bundle are excluded from parts 3 and 4, and listed by id.

FUNC is built from NEW's own source, through NEW's build slot. The verdict line names the sha of the pcrec binary.

**The C18 amendment.** It is narrowed in wording and checks only. The pair stays the only admitted shape, and `#include` is back to "an admitted level's header, as today". No stop rule fired. The scope was not widened.

**The prototypes, re-run.**
- **`macro_proto.py`:** output byte-identical. Tokens 21/21, code 84/84, FUNC moved 12/12/6/6.
- **`paren_control.py`:** output byte-identical.
- **`von_proto.py`:** fixed (today's detector `^\s*#`, the admitted header from the levels dumper, named groups) and re-run: "TOTAL failures 0".
- **T3:** the unplanted text is clean on 3 of 3 sites, and all 7 plants are red on 3 of 3 sites.
- **S5898** (the pair inside `rx__search`'s body): the lint is clean, today's leg (d) is clean (it misses the plant), and the amended leg (d) is RED, on 3 of 3 sites. Its answers are 0 of 2,557,206 different.

## Finding by finding

| W | disposition | what changed | where in walk_vector.md |
|---|---|---|---|
| W1 | FIX-NOW | Bracket B is opened by the walk's own define, at the top rendered row's level. The selector call is `kit_selector("<H>wv", "<H>wv__<top>", NULL, -1, ..)`. With `top` NULL it opens no bracket and reads no `level`. `kit_note_form` takes the rendered rows' levels, top-down, as `fn_note_form` does. "Brackets never nest" now holds for the named call. | §0.5 (b) bracket B and "The accounting"; §3.4.1 selector row; §3.4.4 "The selector"; §9.3 |
| W2 | FIX-NOW | A row counts as COMPARED only if NEW holds `_WV(` and OLD does not, the diff has the declared shape, and all three arms build. The FLOOR on rows compared is counted per cell: Mac 605, x86 617; below it the run is VOID. FUNC is made from NEW's own `n/<id>.c` and built through NEW's slot. The verdict line names the sha. The census floor is added as a net of S5665. | §0.4 *Three arms*, *A row is COMPARED*, *Verdict* 1 and the verdict line; §6 S5665; §5 item 2; G3 |
| W3 | FIX-NOW | FUNC's mover SET must equal U2's `code_moved` set, joined by id (verdict 4), on top of the count (verdict 3, from R-1). Rows whose OLD text moved since U2's bundle are excluded from 3 and 4 by id and listed. `dis()` also cuts branch-target offsets. The x86 cells are named gcc-15.2.0 and clang-21.1.8. | §0.4 *Cells*, *Objects*, *Verdict* 3-4 and the exclusion |
| W4 | FIX-NOW | Item 1 of the amendment is `^#include <(?P<hdr>[^>]*)>$`, where `hdr` must be an ADMITTED level's header, "as today". `excl()` now reads the headers from the levels dumper. The `#include <stdio.h>` plant is red 3 of 3. | §0.5 item 1; `von_proto.py` |
| W5 | FIX-NOW | The detector is today's, `^\s*#`, applied to every inserted line. S5893 gains an indented variant, and an indented `#if 0`/`#endif` control is added. `excl()` was fixed and T3 re-run: both are red 3 of 3. | §0.5 lint paragraph; §0.9 T3 rows; §6 S5893; `von_proto.py` |
| W6 | FIX-NOW + DOC + PLAN | FIX-NOW: the pattern is rewritten with named groups (`name`, `p1`-`p3`, `stem`), and the stem is tied to the name (`stem.upper() == name` minus `WV`); S5892 is restated as "a name OFF does not define". DOC: the rule is stated to be safe per NAME, with the reason, and the over-strict clauses are named (a split pair, renamed parameters). PLAN: S5894 (the `$` anchor) and S5895 (the stem), both prototyped red 3 of 3 as text. | §0.5 lint, "Narrowness is per NAME", "Over-strict"; §6 rows S5892, S5894, S5895 |
| W7 | FIX-NOW + plants | Leg (c) exempts a `<stem>wv` selector only if it is wholly inserted AND named by an admitted pair, never by name alone. Leg (b) admits exactly the substitution on one line. S5658's nets were re-read: (c) still reds it, because the selector is then in OFF too. New plants S5896 (leg (c)) and S5897 (leg (b)). | §0.5 "Leg (b)", "Leg (c)"; §6 S5658, S5896, S5897 |
| W8 | FIX-NOW | The U3 spec hunks now name tuning.md §2.43¶4 and match_api.md §6.3.10¶8 and ¶15 (in place of ¶14, which defines `<PREFIX>_TARGETS`). limits.md §8.3¶1's "per SIMD function" is qualified. | §0.5 "The spec hunks"; §3.8; §9.3; §9.4 U3 row |
| W9 | FIX-NOW | §0.1's reader sentence is corrected. New §0.7 item 12: [facts-decisions] exempts the macro by NAME PATTERN, `^#define [A-Z_][A-Z0-9_]*_MF[0-9]+_WV\(` (function-like only, read from the raw line), never by a hand list. Sabotage S5899 (R-1, R-2): with the `\(` dropped, the in-script value-stamp control `#define RX_MF7_WV 3` must red. Added to the §9.4 U2 rows. | §0.1; §0.7 item 12; §6 S5899; §9.4 |
| W10 | DOC | `run_partlayout.py` §6 NEUTRAL and `split_check.py` are listed, each with "how it moves: none". §0.1 now separates readers that enumerate by name pattern (unmoved) from readers that enumerate by prefix (listed). | §0.1; §0.7 items 13, 14 |
| W11 | FIX-NOW | `byte-table`'s row in registry.md §6¶8a and tuning.md §2.65¶4 join U2''s hunks. The grep finds 4 places and U2' amends all 4. | §9.2 spec hunks; §9.4 U2 spec row |
| W12 | DOC | `tests/ci/cloud_mech_shards.tsv` is named: regenerated for S5666 withdrawn and S5890, S5891, S5899 added at U2', and for S5666 and S5892-S5898 at U3. | §0.7 item 15; §9.4 |
| W13 | FIX-NOW | Choice (i), for the reason in the Summary. S5890 and S5891's net is the literal shape. §3.4.6 is corrected: E-stmt writes its own define with its own names. The rule, the kernel and the writers are shared; no macro is shared between two callers. | §0.2 "THE CHECK"; §0.7 item 2; §3.4.6; §6 U2' and rows S5890, S5891 |
| W14 | DOC | S5666's first net is the amended lint, which is in its suites. The answers net comes second (r414's counts quoted), and its REACH is the lint's message. | §6 S5666 |
| W15 | DOC | A new §0.1 paragraph on the sibling family (`emit_vm.c`'s function-like macros). It says why the walk departs from that family's house shape (token identity), and that its rule is the one future callers inherit. | §0.1 "Its sibling family" |
| W16 | DOC | The caller line is worded by its effect: about 90 more source bytes, the same machine code, the size caps. The cap edge (tuning §2.43¶3c rung 4b; D195 / D212 add. 3) is now the U2' reason for a public deny, not U3 (D77). | §0.8 deny bullet; §3.4.3 caller line |
| W17 | DOC | +89 bytes holds for handles 1-9 at a two-byte prefix. Handles 10-99 give +97 (the handle is written eight times), plus 1 where the sink adds a blank line. | §0.7 item 8; §3.5 |
| N1 | DOC | `wv_body` and the `gensc` awk take the FIRST `#define <UP>_MF<h>_WV` line. | §0.7 items 6, 7 |
| N2 | DOC | The inline-C `#undef` population is expected to be 0, and the sweep reports it. | §0.1 item 3; §0.7 item 10 |

**Main's rulings since the freeze (brief item 4).**
- The C18 amendment is recorded as ACCEPTED (P), landing with U3 together with its spec hunks. `walk-macro-on-side` moves to "Answered" in §10.
- x86 gcc 15.2 and clang 21 join the census at the code step, on the same rows (§0.4 *Cells*).
- The freeze notes are answered in §0.2 "The rule's record". Main's two message rulings are cited from `memfn/docs/journal.md` on lane/memfn-r64 (12-29, the ~10:30 entry). Because the rulings files are gitignored, each ruling is restated where it binds.

## Ids applied

| id | was | what | unit |
|---|---|---|---|
| S5890 | S5671 | the use's arguments out of order | U2' |
| S5891 | S5672 | an argument written `(C)` | U2' |
| S5892 | S5673 | the pair names a macro OFF does not define | U3 |
| S5893 | S5674 | this name with another body; plus its indented variant | U3 |
| S5894 | new (R-1) | the lint loses the `$` anchor | U3 |
| S5895 | new (R-1) | the lint's stem no longer tied to the name | U3 |
| S5896 | new (R-1) | leg (c)'s exemption by name alone | U3 |
| S5897 | new (R-1) | leg (b)'s substitution loosened | U3 |
| S5898 | new (R-2; main's plant) | the pair inside a function body; leg (d), amended, catches it | U3 |
| S5899 | new (R-2; W9) | [facts-decisions]' exemption by name alone; a value stamp named like the macro | U2' |

`grep -n -E 'S567[1-4]' docs/design/memfn/walk_vector.md` now finds only the "replaces"/"was" mentions: the change list, §0.5's two "replaces" notes, §0.7's "New" line and §6's "was" cells. No evidence file named the old ids.

## Evidence re-run

All runs used `build/pcrec` in this worktree (code at 3a139fb2d, `make CC=gcc-16`), with `TMPDIR` under the lane scratch `$S` = `/var/tmp/pcrec-claude/scratch/r64rev41`. The Mac had gcc-16 16.2.0 and Apple clang 21.0.0.

- **`macro_proto.py`:**
  - Command: `python3 -I docs/dev/lanes/r64rev4_evidence/macro_proto.py build/pcrec $S/proto $S/mac_census.tsv > $S/proto.tsv`, where `mac_census.tsv` is `git show lane/memfn-r64u2:docs/dev/lanes/u2time_evidence/mac_census.tsv`.
  - Result: `proto.tsv` is byte-identical to rev 4's (`cmp` clean).
  - Tally: `awk -F'\t' 'NR>1{...}' proto.tsv` gives 23 rows, 21 of them walk sites. Macro tokens are equal on 21 of 21. Macro machine code is equal in 84 of 84 cells. FUNC moved 12 / 12 / 6 / 6 (gcc-16 -O2, -O3, clang -O2, -O3), and agrees with U2's census on 21 of 21 rows in each cell.
- **`paren_control.py`:**
  - Command: `python3 -I docs/dev/lanes/r64rev4_evidence/paren_control.py $S/proto`.
  - Result: byte-identical to `paren_control.txt`, "TOTAL 21: tokens differ 21, machine code equal 21".
- **`von_proto.py` (fixed):**
  - Command: `python3 -I docs/dev/lanes/r64rev4_evidence/von_proto.py build/pcrec $S/von`, rc 0. Its output is the new `von_summary.txt`, ending "TOTAL failures 0".
  - Admitted headers at armv8-a, from the levels dumper: `arm_neon.h`.
  - Per site (v01 `\d{8}`, v02 `[aeiou0-9_]{2}[A-Z]`, v03 `\w*\b\w`):
    - T1 equal, T2 yes (35 lines), T4 yes;
    - strict clean at 4 of 4 cells;
    - answers 0 of 2,557,206 different at 4 of 4 cells;
    - NEON counts unchanged from rev 4.
  - **New T3 counts:**
    - the unplanted text is clean on 3 of 3 sites;
    - each of these plants is RED on 3 of 3: S5892, S5893, S5893 indented, an indented `#if 0`/`#endif`, `#include <stdio.h>`, S5894's text, S5895's text.
  - **S5898:**
    - The pair sits inside `rx__search`'s body. `routing_shape`'s body reader labels it `ptrdiff_t`, the first word its head regex takes from the head line, cosmetic.
    - Lint clean 3 of 3; today's leg (d) clean 3 of 3 (missed); amended leg (d) RED 3 of 3.
    - At gcc-16 -O2: compiles, and 0 of 2,557,206 answers differ.
    - The unplanted ON text is clean under both forms of leg (d).
- **Checks:**
  - `make CC=gcc-16`: rc 0.
  - `make strict CC=gcc-16`: rc 0, "strict: whole tree compiles clean with -Werror -Wshadow; the kit's target table check passes". I took and released the Mac lock for it.
  - `make -s test-plan-lint`: checks failed 0.
  - `make -s test-spec-history`: checks failed 0.

## Readiness (W1, W2, W9)

Main lets U2' build after a readiness check on these three only (R-1). For each one: the fix, where it is, and the evidence that it holds.

- **W1, bracket B's call shape.**
  - **The fix:** `kit_selector("<H>wv", "<H>wv__<top>", NULL, -1, ..)`, inside bracket B, which the walk's define opens at the top rendered row's level.
  - **Where:** §0.5 (b) and "The accounting"; §3.4.1; §3.4.4; §9.3.
  - **Evidence:**
    - `kit_selector` (`memfn/src/ofsskip.c`), read here: with `top` NULL it writes the head, `call(ctx, body, o)` and `}`, with no `simd_open`, and never reads `level`.
    - V's no-row call already passes `top` NULL and `level` -1 (`memfn/src/window_vform.c`).
    - `kit_note_form` (`memfn/src/levels.c`) takes a level array, not `kit_selector`'s argument.
    - This is r414's mode 0, which its soundness lens hand-executed through libpcrec: SIMD-off total 176 = OFF's 176.
  - It binds U3 only. U2' writes no bracket.
- **W2, the census can no longer pass vacuously.**
  - **The fix:** the per-row COMPARED test (NEW holds `_WV(` and OLD does not; declared shape; three builds), the per-cell FLOOR (Mac 605, x86 617), FUNC fed through NEW's slot, and the sha in the verdict line. W3's set test is also kept, as R-1 asks.
  - **Where:** §0.4.
  - **Evidence for the floors:** counted from U2's census files on lane/memfn-r64u2 (90b90762b) with `awk` over the `text_moved` column.
    - `u2time_evidence/x86/census.tsv.gz`: 1,018 rows a cell, 617 with `y`, in each of the four cells. Code movers 110 / 108 / 12 / 12.
    - `mac_census.tsv`: 606 rows a cell, 605 with `y`. Code movers 99 / 99 / 12 / 12.
  - **Evidence that the guards bite:**
    - An unread deny (S5665) gives OLD the macro too, so no row is COMPARED: 0 is below the floor, and the run is VOID.
    - A NEW := OLD slot mix-up hands FUNC's transform a file with no macro, so FUNC does not build, the row is not compared, and the run is VOID.
    - r414's simulate lens measured the set test passing on the Mac: 0 rows on either side only, in all four cells.
- **W9, the stamp reader that went red.**
  - **The fix:** [facts-decisions] exempts the line by the name pattern `^#define [A-Z_][A-Z0-9_]*_MF[0-9]+_WV\(`, read from the raw line before the name is stripped, and function-like only. It has an in-script control (a value stamp `#define RX_MF7_WV 3`, which must red), planted by S5899.
  - **Where:** §0.1; §0.7 item 12; §6 S5899; §9.4.
  - **Evidence:**
    - `tests/codegen/run_facts_checks.sh` §5 was read here. Its awk does `sub(/\(.*/, "", name)` and exempts only `MACHINERY`, so without the fix the macro would be a stamp row with no decisions row.
    - Its witness list has `/user|/users`, which holds a walk site (r414: `grep -c rx_mf1_c++` gives 1).
    - The pattern needs the `(` straight after the name, so an object-like stamp of that name is still compared.

## Standing questions (design lane)

The note answers them in §5, unchanged except that U2''s independent control now names the counted floor and the set test (item 2).
- The measurement regime is relevant. It is unchanged: counts only, no timing.
- What moves when data is regenerated is unchanged.

## STATE AT HANDOFF

- STATE: done. The branch is lane/memfn-r64rev4; the tip is the last commit carrying this report.
- Rulings file: the last entry applied is **R-2** (ids S5898, S5899; main confirms the W3 set test and the readiness check). Before it, R-1.
- OWED: none in-lane. The census itself (Mac and x86 cells) belongs to the code step (§0.4).
- No stop rule fired. The C18 amendment's scope is unchanged: the pair is still the only admitted shape beyond today's `#include`. The new leg (d) clause adds a red, not an admission. The prototypes still show the macro equal to today's machine code.

## Readiness verdict (kit manager, 2026-12-29)

**READY: U2' may build.** The kit manager checked the three items main named, from this section and from the code at origin/main 3a139fb2d.
- **W1 holds.** `kit_selector` (`memfn/src/ofsskip.c`) calls `simd_open`/`simd_close` only inside `if (top)`. With `top` NULL it opens no bracket and the level goes unread, which is r414's mode 0 (176 = 176). It binds U3; U2' writes no bracket.
- **W2 holds.** A row counts only where it is COMPARED (NEW holds `_WV(` and OLD does not), against a per-cell floor (Mac 605, x86 617) counted from U2's census files. FUNC goes through NEW's slot, and the sha is in the verdict line. Both vacuous paths r414 found (an unread deny; a NEW := OLD mix-up) now fall below the floor and read VOID. W3's equal-set test is kept.
- **W9 holds.** The exemption is the name pattern `^#define [A-Z_][A-Z0-9_]*_MF[0-9]+_WV\(`, function-like only, so a value stamp of that name is still compared. It has an in-script control and S5899.
