# r72merge report: main d1e7c3b83 (K290, abi 123) merged once into R-72; the object comparison re-based

Lane r72merge (opus), branch `lane/memfn-r72`, worktree `worktrees/r72`, from debdf8aef. Charter: `r72_rulings.md`
R-2; R-0 and R-1 bind. Evidence: `r72merge_evidence/`. Box: the Mac (gcc-16 16.2.0 arm64; Apple clang 21 arm64 and
x86_64), under the Mac suite lock.

## The merge (8972998f1) and its conflicts

`git merge origin/main` (d1e7c3b83), run alone. Seven files conflicted; every other file merged clean, and no file
outside the seven was changed on both sides.

| file | conflict | resolution |
|---|---|---|
| `src/gen/emit_dfa.c` | `PCREC_ARTIFACT_ABI` 124 / 123 | 124 (R-72's) |
| `docs/spec/match_api.md` | the §1 guard block, §6's `abi` row, 6¶17 | 124 in all three |
| `tests/codegen/run_codegen_tests.sh` | `ABI_EXPECT` | 124 |
| `tests/mech/sabotages/S693_abi_not_bumped.sh` | the RE-AIMED comment, `SAB_BEFORE` | both comments kept (K290's, then R-72's, reworded 123 -> 124); BEFORE 124; AFTER 122 -> **123** (the parent number now) |
| `docs/dev/history/abi_changelog.md` | the "is today" entry | R-72's 124 entry first (now "123 -> 124"), then K290's as "was `123`" |
| `tests/codegen/run_recursion_identity.sh` | `FILEPIN` | R-72's kept, K290's pin line kept as a history comment; both pins then re-pinned (below) |
| `tests/ci/cloud_mech_shards.tsv` | the whole table | main's side taken, then regenerated |

The abi readers, by grep (`abi.{0,12}\b124\b` on the merge against `abi.{0,12}\b123\b` on main): the same reader set,
the numbers in the changelog entry, the match_api §1 guard lines, `PCREC_ARTIFACT_ABI`, `ABI_EXPECT`, S693 and the
identity pins. No 123 reader is left outside the history text.

- **Identity pins** (5ca914b25): `FILEPIN` (B) and `ABASEPIN` (A) are both self-pinned to **8972998f1**, the merge.
  It is the last commit that changes src or the kit: it is the first one holding both K290's range test and R-72's
  macro. The landing re-pins both to the landing merge.
- **Shard tables**: `make cloud-reweight KIND=mech` rewrote `cloud_mech_shards.tsv` (predicted wall 3072 s -> 3083 s).
  `KIND=axes` wrote a table identical to the merged one.
- **Count pins: NOT regenerated. OWED.** `scripts/regen_pins.py` does not run on the Mac. Its `kill_tree` reads
  `/proc` (FileNotFoundError, rc 1, nothing written). Neither side's change adds or edits a `.rxt` file on top of the
  other, and main had already re-pinned K290's own `.rxt` rows. So I expect no pin to move, but nothing has measured
  that. The cloud `make test` (rxtsource, startset, D3-FLOOR) settles it.
- **Main's two moves, checked against R-72's numbers:**
  - `m5_stage1_stamps.tsv`: all 13 sample patterns were re-emitted the way `run_cpset_structure.sh` check 3 emits
    them, computed by hand without running the script. EMITTED_BYTES matches the manifest on all 13 (`^foo$` 27549).
    R-72 moves none of them.
  - The range test at the front of both default bodies: on R-71's 684 timed rows (below), the line is present twice
    in NEW's forced text and twice in R-71's, at the same places, so K290 moves **no line** on any timed row
    (`k290_count.txt`; `texts.tsv` k290_added = k290_removed = 0 on all 684). R-72's pins are one-binary arm counts
    (DIFFER_PINS, MEMFN_CLASS; see r72fix) and K290 does not reach them.
- `make CC=gcc-16 strict`: clean before the merge commit. `m6read_check_sab_anchors.py`: 2749 rows, all anchors
  resolve.

## Proof (Mac)

- **test-memfn-stamps** (`stamps_verdicts.txt`): NEW checks passed 43, failed 41. A d1e7c3b83 build (emit_sweep's
  kept ref tree) gives **identical PASS/FAIL lines** (empty diff). All 41 FAILs are LIBC lines naming the `memset`
  this host's gcc-16 `-O0 -fno-builtin` compile calls, plus the summary line "... and 239 more". **0 routing
  failures**; `floor funcs: 412 >= 281`.
- **test-memfn-simdfloor** (`run_simd_floor.sh`, full): **checks passed 45231, failed 0, wrap checks failed 0, rc 0**
  (`simdfloor_tail.txt`; r72fix's run had 45165; the +66 is not traced, though main's side is the only change since).
- **test-codegen does NOT run on the Mac (K287)**, and no tests/codegen script was run, not even a hand-extracted
  section. Its checks (recursion identity on the new pins, stage-1 stamps, §5 of run_landmark_walk.sh) are the cloud's.
- **emit_sweep, NEW default vs d1e7c3b83** (`esA_default_vs_main.log`, `esA_movers.tsv`, `PCREC_BOXLOCK=0 --jobs 3
  --no-self-check --twin-normalize`): c-default **13 movers, the 6 walk patterns** (landwalk `[0-9]*aa[bc]`,
  reqcube `(?i)sel(?:ab)*ect`, anchored_starts `(?:^|,)[a-c]+\d`, unicode_props `(\p{Lowercase}+)\p{Uppercase}` and
  `\p{L}+[.?!]`, words `(?:^|b)[a-c]+\d`). Every other artifact is a twin (abi digits only): 9047 c-default, 8979 c-vm,
  94 composition. c-vm, emit-ir-vm, facts, emit-ir-auto x4, stderr and composition: 0 movers. dumps: 1, the
  `--list-axes` row for `walk-rotated`. `movers_shape.py` (r72fix's): 30 texts, **27 moved by the macro alone, 3
  equal, 0 other**.
- **emit_sweep, NEW deny (`--memfn=no-walk-rotated` wrapper) vs d1e7c3b83** (`esB_deny_vs_main.log`): **0 movers** on
  c-default, c-vm, emit-ir-vm, facts and composition; every C artifact is a twin (abi digits only). `emit_sweep: DONE rc=0`.
- **objcheck, re-based per R-2** (`r72_evidence/objcheck_cmd.sh` + `objcheck72.py`, rewritten; their headers say what
  is compared and why; `r72merge_evidence/mac/`). NEW is this tip's build; BASE is d1e7c3b83 (emit_sweep's kept ref
  build); R71 is **R-71's real tip 59d2b693a**, built on the Mac through emit_sweep `--ref 59d2b693a --keep`, so no
  stand-in was needed:
  - `objcheck gcc16 compared 684 equal 684 differ 0`: NEW default .o == NEW forced .o.
  - `objcheck clangarm compared 684 equal 684 differ 0` and `clangx86 ... differ 0`: NEW default .o == NEW deny .o
    == d1e7c3b83 default .o.
  - Texts: 684 rows, all 684 with the walk. **text-fail 0, red 0.** NEW forced == R71 forced once K290's range-test
    lines are removed; K290 lines per row **+0/-0 on all 684**. NEW deny == BASE. The default's gcc and #else arms,
    resolved, equal NEW forced and NEW deny exactly. abi lines normalised: 2 per row.
  - `objcheck: COMPLETE rows 684 walk 684 legs 3 differ 0 text-fail 0 red 0`, rc 0.
  - What it proves: on these compilers, the default gives gcc the forced arm's code and clang today's code, and NEW's
    forced arm is R-71's timed text token for token. What it cannot prove: gcc 15.2 (the timed compiler) on Linux
    x86. That is main's Linux 684. The Mac's gcc-16 arm64 only shows that the text-to-arm mapping holds on gcc.
  - Self-control of the K290 detector (by hand, before the run): an added K290 line is accepted and counted (+1/-0);
    an added non-K290 comment line is a FAIL; `^foo$` and `\Gabc` show +1 against R71 (the attempt body's new line).
- **Borrowtree** refuses on the Mac: `/var/tmp` is a link to `/private/var/tmp`, and an explicit
  `PCREC_TMPDIR=/private/...` is refused as "not /var/tmp/pcrec-claude". I used emit_sweep's kept ref builds instead,
  as r72fix did. This is a Mac limitation of borrowtree; I report it and did not route around its check.

## Drift I did not cause

`summary_lint --drift`: `docs/summary/search_kit.md` drifts on `memfn/docs/requests.md`, which main's side moved
(the R-72 charter text). It is not this lane's to fix.

## STATE AT HANDOFF

STATE: delivered. Last ruling applied: **R-2** (R-0 and R-1 bind). Tip: see the handback message. Pushed
`lane/memfn-r72`.
OWED: none from the lane that this box can run (last ruling R-2). Not run here, and settled elsewhere: R-2's
count pins via `scripts/regen_pins.py` (Mac-unrunnable, `/proc`), which the cloud `make test` (rxtsource, startset,
D3-FLOOR) settles; test-memfn-simdfloor has since finished green (above). The manager's: cloud test, recidentity (pins 8972998f1), mechrows. Main's: the Linux 684
objcheck with the re-based script.
