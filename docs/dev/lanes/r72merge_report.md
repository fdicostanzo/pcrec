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
  - The range test at the front of both default bodies: it does not reach R-71's 684 timed rows. All 684 are
    `RX_DFA_SCAN "landmark-walk"` artifacts. Their one search body (`rx__search`, or `rx__find` on 239 rows) is the
    landmark walk, not the default `unanchored` scan body or the `attempt` body that K290 rewrote. That body holds
    the line TWICE, in NEW's forced text and in R-71's (pre-K290: 89cb5d739 is not an ancestor of 59d2b693a), at the
    same places: the walk's front and the forward seed after the walk. NEW forced and R-71 forced are EQUAL but the
    abi digits (`k290_count.txt`; per body in `mac2/texts.tsv`). Before main's per-body rule I wrote "K290 moves 0
    lines on all 684 rows". That meant this diff had no added, removed or moved range-test line. It was not a count
    of lines per body. Controls off the timed set: `^foo$` and `\Gabc` (attempt body) NEW 1 / R71 0; `a.*b`,
    `x[0-9]+y` (unanchored) NEW 1 / R71 1, matching main's expectation. R-72's pins are one-binary arm counts
    (DIFFER_PINS, MEMFN_CLASS; see r72fix) and K290 does not reach them.
- **tuning.md §2.66 unnumbered paragraph** (the cloud's test-spec-history red at 6f175cb92): the text after the
  macro's code block ("A GNU C compiler that is not clang reads the first arm...") is now `[2.66¶1a]`
  (`s2-66-p1a`). The inserted-label form leaves ¶2-¶4 and every citation of them unchanged. On the Mac, `make -s
  test-spec-history`: checks passed 187, failed 0 (tuning: 427 paragraphs labelled, 1..n in order); hook self-test
  11/0; make rc 0 (`spec_history_tail.txt`). `make -s test-plan-lint`: 2 passed, 0 failed.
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
- **objcheck, re-based per R-2, TEXT check per main's binding per-body rule** (`r72_evidence/objcheck_cmd.sh` +
  `objcheck72.py`; their headers say what is compared and why; run `r72merge_evidence/mac2/`, the first run under the
  earlier diff-view reader is `mac/`). NEW is this tip's build; BASE is d1e7c3b83 (emit_sweep's kept ref build); R71
  is **R-71's real tip 59d2b693a**, built on the Mac through emit_sweep `--ref 59d2b693a --keep`, so no stand-in:
  - `objcheck gcc16 compared 684 equal 684 differ 0`: NEW default .o == NEW forced .o.
  - `objcheck clangarm compared 684 equal 684 differ 0` and `clangx86 ... differ 0`: NEW default .o == NEW deny .o
    == d1e7c3b83 default .o.
  - TEXT: K290's line removed from both sides, then compared: **equal on all 684** (F=R yes). NEW deny == BASE yes
    on 684. The default's gcc/#else arms == NEW forced / NEW deny, yes on 684. abi lines normalised: 2 per row.
  - K290 lines removed per body: **`landmark-walk:rx__search` NEW 2 / R71 2 on 445 rows, `landmark-walk:rx__find`
    NEW 2 / R71 2 on 239 rows**; ruled-fail 0, **unruled 684**. Main's rule names the `unanchored` scan body (1/1)
    and the `attempt` body (1/0). Neither exists in these artifacts, and the rule says any other count is a FAIL, so
    the reader reports every row UNRULED and counts it a text-fail: `objcheck: COMPLETE rows 684 walk 684 legs 3
    differ 0 text-fail 684 red 0`, rc 1. **Every text-fail is the unruled count alone** (texts.tsv: all four
    text equalities yes on all 684). It needs main's ruling for the landmark-walk body. The one proposed is NEW 2 /
    R71 2, the texts otherwise equal. Then the EXPECT table in objcheck72.py gains that row and the run goes to rc 0.
  - Controls of the per-body reader (by hand): attempt `^foo$` 1/0 ok; a second K290 line planted on the attempt
    body gives 2/0 FAIL; an added non-K290 line makes F=R FAIL; `a.*b` unanchored 1/1 ok.
  - What it proves: on these compilers, the default gives gcc the forced arm's code and clang today's code, and NEW's
    forced arm is R-71's timed text token for token (no range-test line differs either). What it cannot prove: gcc
    15.2 (the timed compiler) on Linux x86, which is main's Linux 684.
- **Borrowtree** refuses on the Mac: `/var/tmp` is a link to `/private/var/tmp`, and an explicit
  `PCREC_TMPDIR=/private/...` is refused as "not /var/tmp/pcrec-claude". I used emit_sweep's kept ref builds instead,
  as r72fix did. This is a Mac limitation of borrowtree; I report it and did not route around its check.

## Drift I did not cause

`summary_lint --drift`: `docs/summary/search_kit.md` drifts on `memfn/docs/requests.md`, which main's side moved
(the R-72 charter text). It is not this lane's to fix.

## STATE AT HANDOFF

STATE: delivered, with one question open to main (the landmark-walk body's K290 count). Last ruling applied: **R-2** (R-0 and R-1 bind), plus main's binding per-body TEXT rule (via the manager). Tip: see the handback message. Pushed
`lane/memfn-r72`.
OWED: none from the lane that this box can run (last ruling R-2), except that the objcheck's rc 1 waits on main's ruling for the landmark-walk body. Not run here, and settled elsewhere: R-2's
count pins via `scripts/regen_pins.py` (Mac-unrunnable, `/proc`), which the cloud `make test` (rxtsource, startset,
D3-FLOOR) settles; test-memfn-simdfloor has since finished green (above). The manager's: cloud test, recidentity (pins 8972998f1), mechrows. Main's: the Linux 684
objcheck with the re-based script.

## ADDENDUM (kit manager, 2027-01-01): main's ruling on the landmark-walk body
Main RULED that a landmark-walk body expects NEW 2 / R71 2. It agrees with an independent count: lane k290fix found 442 landmark-walk and rev-end bodies holding the line twice on the base and after K290, old and harmless (plan row [ENTRY-STEP]).
`objcheck72.py` EXPECT now carries it as the third pair, keyed by the scan stamp; anything else is still a FAIL.
Mac smoke (3 rows J01d4a09cd, Mfd2dc03495, Fd16f5cb909; gcc-16 and clang arm64; BASE and R71 the kept d1e7c3b83 and 59d2b693a builds): landmark-walk rx__find 2/2 ok on 1 row, rx__search 2/2 ok on 2 rows; `objcheck: COMPLETE rows 3 walk 3 legs 2 differ 0 text-fail 0 red 0`.
The objcheck's rc-1 OWED item above is therefore CLOSED. The Linux 684 run is main's.
