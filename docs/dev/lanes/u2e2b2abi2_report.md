> FINAL (lane u2e2b2abi3, 2026-12-04, manager ruling): abi goes BACK to 113; where this report says abi 114 it describes the withdrawn
> provisional bump. Fact: default artifacts byte-identical to the pre-K176 base; the dead test is emitted only where
> `dfa_seeded_entry_can_be_dead` holds.

# u2e2b2abi2: K176's dead-start test off the default hot path, run_product_emit's K37/TT-9 reds, the sweep declared by class

Lane u2e2b2abi2 (opus), branch lane/u2e2b2abi2, cut from lane/u2e2b2abi 7e6ca92d7 (step 2 + r171 fixes + K176 + abi 114).
Build go: owner 2026-12-04, "u2e2-build: go". Scratch: `/var/tmp/pcrec-pcrec/scratch/u2e2b2abi2/` (cost/, pop/, the
pre-change tree's archive build prev/, jobs/, check_mover_class.py, drill.sh and its drill_*.log).

## Premise test

Both premises hold.

- The cost: `perf stat -e instructions:u` on u2e2b2abi's own binaries (its cost/p13_old and p13_new, 65,506-byte long
  subject): 2,350,874 (base) vs 2,416,374 (with the line). That is +65,500, as reported. The cause is NOT that RECOVER runs per
  position: `--emit-main` makes one `rx_search` call, and RECOVER runs once. The reverse walk covers 65,501 bytes, and the
  disassembly shows the cost is in its loop. Old loop: 14 instructions per byte, with the accept and next-state table
  addresses hoisted. New loop: 15 per byte. The early `return 0` changes gcc's register allocation, so one PIC `lea` is
  rematerialised inside the loop. The added compare itself runs once per search. So no spelling of the test can be
  guaranteed free: the cost comes from how gcc lays out whatever function holds the test.
- The two test-codegen FAILs, reproduced on the pre-change tree (prev/, archive of 7e6ca92d7) with each rule's own
  predicate:
  - [K37]: `tests/lookaround/run_product_emit.sh:130`, `done < <("$PCREC" --list-source "$file" |`. This line matches K37's
    site regex and has no guard token.
  - [TT-9]: the script is listed 0 times in `tests/lib/san_scripts.txt` and 0 times in `san_excluded.txt`.
  - u2e2b2abi's codegen log had exactly these two FAIL lines.

## Hot-path cost

The fix is a PRECISE FACT, not a lever: **`dfa_seeded_entry_can_be_dead(cx, fd, rd)`** (src/gen/emit_dfa.c, beside
`dfa_entry_can_be_dead`).
- What RECOVER reads: its reverse walk is seeded at the forward scan's last accept `e`. The seed is `rd`'s cell at the
  class of `s[e]`, or `s0` when `e == n`, on any row of a primed column.
- When a dead cell can be the walk's entry:
  - a byte column's dead cell, only if some forward state accepts in that byte's class view (`accw_cell`, the cell the
    `accepts_class` probe reads);
  - `s0`, only if some forward state accepts with no byte to its right (`acc_cell`, the `accepts` probe at `n`).
- The END and EOL views are states of their own, so the loop over states covers them.
- Every state is asked, reachable or not, so the fact is never narrower than the truth.
- Every row of a primed column is asked.
- The `constant` seed form (every entry is `s0`) is handled.
- An island machine falls back to `dfa_entry_can_be_dead`.
- It is computed per class (states x classes, then bytes once), not per byte, for compile cost.

Wiring:
- `DfaForm.seeder` is the machine whose accept places the walk's seed. It is NULL from `dfa_form_derive`.
- `emit_reverse_block` gains a `seeder` parameter. RECOVER (`unanch_scan`) passes its forward machine; rev-end and the
  landmark walk pass NULL, because their seeds are speculative and they keep the machine-only question.
- `emit_scan_loop`'s gate is now `entry_set ? entry_dead : seeder ? seeded fact : dfa_entry_can_be_dead`.
- The K176 refusal of a dead-capable form that names no statement is unchanged.
- No contract change: the reverse pass's dead entry still takes the no-start exit, where it can be reached.

Result: all 13 witnesses, byte and `-e utf8`, are BYTE-IDENTICAL to 5fba6db1c built at abi 114 (`base114`, so no header
diff). The default lookaround and unique rows are 113's text again apart from the number. The levers keep the line where a
forward accept ignores the lookahead (the DEADSTART hosts).

Instructions:u, least of 3, niced, `gcc -O2`, u2e2b2abi's short and long subjects. "base" is 5fba6db1c; "prev" is u2e2b2abi
(the line on every row); "new" is this branch.

| pattern | short base / prev / new | long base / prev / new |
|---|---|---|
| `x*(?!a)` | 119121 / 119121 / 119121 | 1237279 / 1237275 / 1237279 |
| `a{0,}?(?!a)\b` | 119138 / 119141 / 119139 | 123710 / 123713 / 123711 |
| `[a-c]{2,}(?!\w)\b` | 119180 / 119182 / 119180 | 582437 / 582439 / 582437 |
| `\d*(?!\w)` | 119135 / 119133 / 119134 | 909870 / 909869 / 909870 |
| `\d{0,}?(?<=a)\b` | 118269 / 118271 / 118269 | 908904 / 908904 / 908904 |
| `a*(?=b)` | 119113 / 119112 / 119112 | 909867 / 909868 / 909868 |
| `\w+(?=\W)` | 119185 / 119175 / 119184 | 1433886 / 1433877 / 1433886 |
| `\w+(?!\w)` | 119184 / 119186 / 119184 | 1433886 / 1433888 / 1433886 |
| `(?i)a+(?=A)` | 119158 / 119145 / 119158 | 582409 / 582398 / 582410 |
| `(?i)a+(?!A)` | 119164 / 119166 / 119164 | 582418 / 582420 / 582419 |
| `(?<![a-z])[a-z]+(?![a-z])` | 119191 / 119195 / 119191 | 2219893 / 2219897 / 2219893 |
| `(?<=a)a*(?=b)` | 119139 / 119138 / 119141 | 909885 / 909882 / 909885 |
| `\b(?<![aeiou])\w+(?=[aeiou])` | 119172 / 119171 / 119172 | 2350874 / 2416373 / 2350875 |

- The last row is back to base: +1 instruction, which is noise.
- Every new artifact is byte-identical to base, so every new figure is base's binary text. The remaining +-2 are
  measurement noise.

Compile cost, `instructions:u` of the compile, least of 5, prev -> new:

| pattern | engine | prev -> new | change |
|---|---|---|---|
| `(?:(?:a*b*)*c?){30}d` | dfa/unanchored | 75,059,574 -> 75,060,441 | +0.001% |
| `{100}` | dfa/unanchored | 405,088,490 -> 405,088,792 | +0.000% |
| `{300}` | dfa/unanchored | 3,207,545,353 -> 3,207,549,797 | +0.000% |
| `\b(?<![aeiou])\w+(?=[aeiou])` | dfa/unanchored | | -0.045% |
| `(?:\w+\s){2,3}\w+` | dfa/unanchored | | -0.006% |

Data: `cost/res.tsv` and `compile_cost.tsv`.

Memory safety and answer identity, r171b's population: `kit/pop.tsv` from u2e2b2fix, 26 hosts, every subject of length 0..7
over each alphabet. Each subject runs `_search` and `_match` from every start, plus find-all, under ASan+UBSan with no
recover. Runner `asanpop2.sh` (mode levers or default). Trees: this branch and prev.
- Levers: 26/26 clean on both trees (3,490,710 subjects on this branch); answers byte-identical, prev vs new, on all 26.
  The line is still emitted on the 16 dead-capable lever hosts it carried before, except one: `a*(?!b)` drops it (its
  forward accept reads `(?!b)`, as on default).
- Default: 26/26 clean on both trees, answers identical. 25 hosts route to the VM. `a*(?!b)` is DFA and drops the line.

Records: `pop_{prev,new}_{lev,def}.txt`, outputs under `pop/`.

Sabotage, re-anchored and new (ids S4080-S4081 used, as S4063's anchor went stale):
- S4063 RE-ANCHORED onto the seeded arm (`: f->seeder ? !f->dir->reverse && ...`). Drilled red: 9 DEADSTART cells fail
  (ASan/UBSan).
- S4080 (NEW): the fact asks only row 0 of a primed column. Drilled red: 6 DEADSTART cells. `x*(?!ab)`'s column is dead
  only in row 2.
- S4081 (NEW): RECOVER names no seeder, which is the first form. Drilled red: 4 DEADCOST rows.
- Drilled by hand: plant -> `make build/pcrec-harness` -> run_product_emit.sh -> revert; logs `drill_S40*.log`.
- VALIDATE_ONLY: 3 definitions valid.
- REACH, evaluated by hand on the clean build: all three ok.
- `m6read_check_sab_anchors.py`: 0 stale (1,628 rows).

abi: stays 114 (the same unreleased bump; brief). The docs now say the abi-114 line reaches default artifacts only where a
forward accept can land on a dead seed:
- docs/dev/history/abi_changelog.md's 114 entry is rewritten to the shipped form.
- K176's "Default reachability" paragraph says the reachability is asked per artifact, with the cost and the fact.
- K176's FIXED line is updated.
- checkers.md "(a) PRIME": the false "false on every default reverse machine (the emit sweep, no default mover)" is
  corrected. It also notes that at (c) the DEADSTART cells' REACH turns red BY DESIGN: once the forward accept reads the
  lookahead, the fact drops their line, and (c)'s commit moves them to DEADCOST.

The manager may still rule whether to revert the bump to 113, since default artifacts no longer move. Not done here: the
brief says abi stays 114.

## Run-product-emit checks

- [K37]: line 130 now reads `"$TIMEOUT_BIN" 60 "$PCREC" --list-source`, the bound the check's guard tokens accept, as
  sibling scripts use.
- [TT-9]: the script is IN `tests/lib/san_scripts.txt`, with a comment. To make that true rather than nominal, the script now
  derives its harness the way tests/kitproof/run_cover.sh does: `PCREC_HARNESS`, default the `pcrec-harness` beside
  `$PCREC`.
  - `make ubsan`/`asan`/`san` set `PCREC` to their own build's `pcrec`, so they run their own instrumented harness.
  - The corpus pass goes through tests/harness/run.sh, which reads `GENCFLAGS`.
  - mech's `PCREC=$tree/build/pcrec-harness` and make test's no-env call resolve unchanged.
  - Validated: `PCREC=build/pcrec GENCFLAGS="... -fsanitize=undefined ..."` gives 9/0.
- NEW section DEADCOST (K176's cost): default compiles of `a*(?=b)`, `\w+(?=\W)`, `x*(?!a)` and
  `\b(?<![aeiou])\w+(?=[aeiou])` must be a seeded RECOVER walk on the DFA and must NOT carry the dead-entry line. S4081 is
  its plant.
- D203 sibling count: scripts added by lanes u2e2b2, u2e2b2fix and u2e2b2abi (`git diff --diff-filter=A main...HEAD`):
  - 1 `run_*.sh` (this one; it missed both rules);
  - 1 generator `.py` (product_prime.gen.py) and 1 check `.py` (harness_levers_check.py), neither in TT-9's
    `run_*.sh` population nor K37's shell sweep;
  - 6 sabotage rows (S4030-S4032, S4063-S4065), whose compiler calls sit in `SAB_REACH` strings run under the matrix's
    bound.
  - Siblings missing either rule: 0. The codegen run on this branch reads [K37] and [TT-9] PASS with 0 FAILs.

## Sweep

- The declaration is BY CLASS: `check_mover_class.py MOVERS REF_BIN BIN` (scratch). For every line of emit_sweep's
  `--movers-out` file it:
  - requires a `c-default`/`c-vm` mover with a pattern key;
  - recompiles it with both binaries, using the stream's argv, byte and `-e utf8`;
  - passes only when every diff is exactly ONE added `if (rx_reverse_is_dead(reverse_state)) return 0;` (any indent), plus
    at most abi header lines.
- It fails on any other stream, an asymmetric key, any other changed line, two added lines, or a mover whose diff cannot be
  reproduced. No movers file, or 0 movers, passes.
- Self-test: 7 crafted pairs, 7/7 as expected (3 in class, 4 out). It runs before every check and in the job's
  `--dry-run`.
- Live controls on job 330's own movers file:
  - base114 vs prev (the tree that moved): 34 of 34 movers in class, the 23 "strays" included. The class declaration
    accepts exactly what the hand list rejected.
  - base114 vs this branch: 34 of 34 out of class (not reproducible, because the line is gone). This shows a mover the
    check cannot attribute fails.
- Job `341-u2e2b2abi2-sweep`: emit_sweep vs `base114` (5fba6db1c at abi 114, binary copied into this lane's scratch), u2e2b2abi's
  13-witness `--patterns-file`, every stream, then the class check. Expected: 0 movers. The verdict line is
  `mover-class check rc=`.

## Gates

- `make strict`: clean.
- `tests/codegen/run_codegen_tests.sh` (the file u2e2b2abi saw red), standalone on this branch: 363 passed, 0 failed. [K37]
  is PASS (1,733 sites, 770 scripts). [TT-9] is PASS (174 scripts).
- `tests/lookaround/run_product_emit.sh`, the file make test-lookaround runs: 9 passed, 0 failed (80 cases, 9 blocks, 15
  `_match`, 4 roles, 9 deadstart, 4 deadcost). It is also 9/0 under the sanitizer-env shape.
- `scripts/m6read_check_sab_anchors.py`: every runner plant applies, 0 stale anchors.
- VALIDATE_ONLY S4063/S4080/S4081: FIELDS OK.
- The rest of `make test-codegen`, registry and rxtsource run inside job 340 (`make test`). The full mech matrix for S4063,
  S4080 and S4081 was not queued (drilled by hand above); it rides the manager's battery.

## STATE AT HANDOFF

- Branch `lane/u2e2b2abi2` is committed; head is this report's commit.
- Rulings file `docs/dev/lanes/u2e2b2abi2_rulings.md`: empty at every checkpoint. Last R-n applied: none.
- OWED, queued niced, `bash -n` + `--dry-run` passed; scripts in scratch `jobs/`:
  - `340-u2e2b2abi2-test` (make test via perfrun). Read with `scripts/verdict`.
  - `341-u2e2b2abi2-sweep` (emit sweep + class check). The job's rc is the class check's; read `mover-class check rc=` and
    `movers:` in its log.
- No earlier queued jobs of this worktree existed to cancel. One stale `341` was queued with `make -j8`; it was cancelled
  by hand before it ran and re-queued with `-j2`.
- Open for the manager:
  - whether abi 114 stays now that no default artifact moves;
  - the DEADSTART/(c) interaction noted in checkers.md.
