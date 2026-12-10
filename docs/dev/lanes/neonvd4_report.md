# Lane neonvd4 report: NEON V design note rev 2.2 (answering review r214)

STATE: done

## Summary

`docs/design/memfn/neon_v.md` is now rev 2.2. It answers review r214 by id in a new `§R2.2` block, and each change
also sits in place, marked `[r214 <id>]`. Every FIX-NOW and DOC id is answered as the RULING ruled. The two choices
are applied: Q-9 is answered "expected YES, directional; C6-N decides", and C18's toolchain-bound legs are Linux arms,
with a named Mac column. The Mac column comes from a real base run of C18 on this Mac (§13 item 13). Nothing is ARGUED.

**Rules 4 and 5: the N0-1 re-drill forced NO change beyond what r214 proposed.** Rule 5's cell now instantiates
what it keeps: one extern use per kept function, written `__typeof__(&f) g2n_use_f = &f;`. It reads names by a
grammar that strips attributes, and it drops the kit's V selector by its name. Two details were left to the builder
in r214's proposal, and I state them so the manager can check them:
- (i) the extern use covers every kept FUNCTION (the stamped helpers, plus `__body` and g2_simd_gen's loaders).
  This is drilled GREEN on both generators' real x86 text.
- (ii) `-fkeep-inline-functions -fkeep-static-functions` are dropped from the compile line. This is r214 N0-3's
  "drops or conditions" choice.

By the RULING, no one-critic re-check is triggered.

Commits on lane/neonvd4:
- dd76a6318: the drills.
- 520f55c5b: the note, the CLAUDE.md lines and the critic's `n4ws/` instruments.
- This report.

## Premise

- `git rev-parse HEAD` = `32fe52d3f5cc832862ea23f3e058ad6b6ad6e567`: holds.
- r214 has a RULING section: holds (kit manager, 2026-12-10).
- neon_v.md's header said rev 2.1: holds.
- `TMPDIR=$S/tmp bash docs/design/memfn/neon_v/n0_drill.sh $S/n0` reproduced its committed last line: `n0_drill: 7
  drills, 0 failed; the needs-'' plant reads: RED (inlining failed in call to 'always_inline' 'vminvq_u8')`.
- `fe541e182..HEAD` touches none of memfn/src, memfn/include, src, lib, memfn/tests/g2 or check_targets.sh. So the
  kit code the note cites is unchanged.

## By-id answers

The 25 findings, 26 ids counting the alias ENUM-3 = N0-3. Each is answered in §R2.2 and in place.

| id | answer | where |
|---|---|---|
| N0-1 | The cell instantiates what it keeps, re-drilled on the generator-rendered text with admission isolated. The needs-`""` mech row moves to N3. | §8.4 rules 4-5, §13 item 11 |
| N0-2 | The name grammar strips attributes and recognises `__<stamp>(_b)?`. The V selector `<pfx>_mf<N>_vs<i>` is dropped. Drilled. | §8.4 rule 5 |
| N0-3 = ENUM-3 | New rule 8 (tool resolution): the compiler comes from the caller (`TARGETS_GCC="$(CC)"`; the arm64 cells use gcc-16 and Apple clang), symbols are read with the prefix stripped, and disassembly is whole-object. Any rc other than 0 is a FAIL. The Mac column is named from the base run. | §8.4 rule 8, C18 row, §11 N0/N2, §13 item 13 |
| N0-4 | The floors are unconditional, so a SKIP under a floor is a MISMATCH. The aarch64 floor is 0 at N0 and 1 from N2. | §8.4 rules 3, 6 |
| N0-5 | One primitive that returns ordered (op, line) records. `diff_lines` and `moved_out` both derive from it. The six call sites are listed. | §8.4 diff row, §2 |
| N0-6 | git's argv is pinned and its config isolated. The mover control is a standing row. The GNU-vs-git comparison is a PLAN step inside N0 (dev box). | §8.4 diff row, §11 N0 |
| N0-7 (DOC) | (a) host family only; (b) `#include` lines above BEGIN; (c) the spec line `1 31 none <SETHEX>`; (d) the token form at a target vs at the floor; (e) the `targets.check` deps. | §8.4 preamble, rule 5, check_targets row |
| ENUM-1 | The armv8-a cell gets its own arm64 host branch and RAN floor, uses gcc-16 and Apple clang, and is SKIPPED-and-counted on x86. | §8.4, §2 |
| ENUM-2 | The cell population is admitted AND served (vrun's declared `vrun_levels`). A level that serves nothing reads exactly 0. The driver gets a (family, vw) -> stamp map. | §8.4, §2, §11 N2 |
| ENUM-4 | The needs-`""` row moves to N3 with SAB_FAMILY, the other-family class and its C4 row. | §8.3, §8.4 rule 4, §11 N2/N3 |
| ENUM-5 | C11 is listed: an ON arm per host family and a floor per family. The Mac's red is recorded as pre-existing. | §8.4, §2 |
| ENUM-6 | `--dumps-declared-rows --list-axes:span-vector --dumps-declared-new --list-axes:<deny>` is in N2's gate. | §11 N2 |
| ENUM-7 (DOC) | The finder floor is re-pinned to 19, and memfn.h is cited as :2050. | §2, §8.4 |
| N4-1 (DOC) | Drill A now uses the measured numbers, committed as §13 item 12 with the critic's instruments (`$E/n4ws/`). | §6.3, §13 item 12 |
| N4-2 (DOC) | Arm 1's give-back is stated in C6's cells (2.7x and 3.3x). | §6.3 arm 1 |
| N4-3 | NARROW tries a k range first, then a role. Drilled (b)-(f). | §6.3 |
| N4-4 | V-body short means UNREAD. The re-time covers four arms, and V-body joins C6_DISJOINT. Drilled. | §6.2, §6.3 |
| N4-5 | One row per mutant in N4's gate list, plus the drill's mutant pass. | §11 N4, §13 item 10 |
| N4-6 | A launch below the spin floor is a VOID attempt (re-launched). A run is REFUSED above SPIN_VOID_MAX 0.05 (CHOSEN) or when every attempt voids. Drilled. | §6.5, §9 |
| N4-7 | An unread cell is re-read once. The re-read's single pass stands under `_standing`. A cell still unread gives NOT ACCEPTED. Drilled. | §6.3 POPULATION |
| N4-8 | The TRUNCATED prefix is stripped for NARROW-OR-BLOCK. ACCEPTANCE needs an untruncated NO LOSS. Drilled. | §6.3 |
| N4-9 | Arm adoption: arm 1 is the scan-role narrowing under NARROW-OR-BLOCK's terms; arm 2 is a build lane. Drilled on the measured numbers. | §6.3 |
| N4-10 | The P-core reference moves to N4 and is measured by N4's own warm-up spin, before any timing. | §6.1, §6.5, §9, §11 N4 |
| N4-11 | N4's row names the V-body arm, the record fields and their reader, the instrumented build, and the CLAUDE.md readers. | §11 N4 |
| N4-12 (DOC) | The owner's words are quoted. "Representations, not names" is the kit's usage. | §R2.1, §4.6 |

## Drills

Both drills were extended and run BEFORE the changed rules were written. Their outputs are committed beside them.

- `bash docs/design/memfn/neon_v/n0_drill.sh $S/n0` (needs `make CC=gcc-16 build/libpcrec.a` in the tree). Its last
  line: `n0_drill: 23 drills, 0 failed; the needs-'' plant reads: RED (inlining failed in call to 'always_inline'
  'vminvq_u8'); on the generator-rendered q16 text: RED (inlining failed in call to 'always_inline' 'vminvq_u8');
  today's capture: MISMATCH (rendered no helper of stamp q16)`.
  - **N0-1:** the plant on the generator-rendered q16 text reads RED under gcc-16 and under Apple clang. The rev 2.1
    cell (no instantiation) under the same plant reads GREEN, which reproduces r214's finding. The x86 w32 cell on
    the REAL g2_vspan_gen text reads RED, with its rev 2.1 control GREEN. Both generators' x86 text in one cell
    reads w16/w32 GREEN, and the plant on it reads RED.
  - **N0-2:** the plant "today's capture" reads `__attribute__` four times and MISMATCH. The plant "selector kept"
    reds the x86 w16 cell (`call to undeclared function 'g2vu1_mf1_vs0__w32'`).
  - **Limit:** the arm64 text is the generator's real armv8-a output with N2's two §3.3 helpers spliced in, read
    from the note itself. A real arm64 rendering does not exist before N2. The x86 text is the generator's real
    output.
- `python3 -I -B docs/design/memfn/neon_v/c6n_drill.py $W`. Its last line: `c6n_drill: 45 drills, 0 failed;
  mutants 12 killed, 0 survive, 2 equivalent; drill A (measured) after arm 1: NARROWED (role scan) -> ACCEPTED (4
  real-site WIN); N4-3 (b): NARROWED (k 0..999) -> ACCEPTED (12 real-site WIN); drill G: NARROWED (role scan) ->
  ACCEPTED (8 real-site WIN)`.
  - **N4-3:** a LOSS only at k 1000 gives `NARROW (k 0..999)` and then ACCEPTED. The rev 2.1 role-first mutant m6
    is KILLED by 4 rows.
  - **N4-4:** case (a) reads `NOT ACCEPTED: 4 real-site cell(s) UNREAD`. Rev 2.1's reading (mutant m4) is KILLED.
  - **Equivalent mutants:** two are declared EQUIVALENT, each with its reason. m5 (no served-check) cannot be
    reached in C6's population. m8 (NOT-RUN read as TIE) is always caught by TRUNCATED.
- C18 at the base on the Mac, for the RULING's Mac column. Command: `make CC=gcc-16 test-memfn-simdfloor`, under
  the suite lock, at 32fe52d3f.
  - Result: rc 2, `checks passed: 2397` / `checks failed: 22529`.
  - 22,328 of the FAILs are `(c) inserted 0 bytes` (Apple diff).
  - 11 PASS leg lines (the dumper floors, the T-table pins, SPAN-SEED) form the Mac column. The log is in
    `$S/c18.log` (scratch).

## Open questions

- **Q-10 (new, kit manager):** a LOSS at the scan real site AND at a synthetic window k reads BLOCK. Neither a k
  range nor a role covers both. A combined narrowing (role + range) would keep the window real sites. I did not add
  it, because it would widen a ruled clause without review. My recommendation is to leave it as BLOCK.
- **Pre-existing, for the manager (not this note's):** `docs/design/memfn/CLAUDE.md` was 12,355 bytes at the base,
  over the 12,288 limit (`scripts/check_claudemd_size.sh --all` reports it). My edit shrinks it to 12,345 but does
  not clear it.
- **The C18 Mac column after N0:** the diff legs join the Mac column only if a re-run on the Mac at N0's tip reads
  them green. The note asks N0's gate to record that run.

## STATE AT HANDOFF

- Branch lane/neonvd4: the drills (dd76a6318), the note rev 2.2 (520f55c5b) and this report, committed.
- Rulings file `docs/dev/lanes/neonvd4_rulings.md` was re-read before each commit and the long run. The last entry
  applied is **R-3**: R-1 in §4.6, R-2 in §6.5/§12, R-3 kept.
- Validation is COMPLETE for a design lane: the two drills (exit 0) and the C18 base run (recorded). No runs are
  owed.
- Scratch: `/var/tmp/pcrec-claude/scratch/neonvd4/` (build log, c18.log, drill work dirs). The worktree `build/` was
  built with `make CC=gcc-16`.
- The Mac suite lock was taken twice (for the build and for C18) and released both times.
OWED: none
