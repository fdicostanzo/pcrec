# Lane u2e2b5 report: U2e-2 step 5, emitter (d) EDGE-EMIT + the floor decision

Branch `lane/u2e2b5`, cut from `lane/u2e2b4fix` (9b85e4d4f). Scratch
`$PCREC_TMPDIR/scratch/u2e2b5/` (kit/, pop/, poison/, cost/, drill/, jobs/).
Rulings file `docs/dev/lanes/u2e2b5_rulings.md`: EMPTY at every checkpoint (no R-n).

## Premise test

On the unmodified branch (BASE 9b85e4d4f), under `--harness=product
--harness=product-emit --engine=dfa --features all`:

- `(?<!ab)c+` on `cc` from 0 answered `1 2`. libpcre2 answers `0 2`.
- The lever-wrong count over the r172 population is **3,360**, the same as
  r173's count: g07 `(?<!ab)c+` 3,278, g13 `(?<!b\n)c*$` 67, g26
  `(?<!ab)c+\d{4}` 15.
  - That is 144 compiled oracled patterns, 12 of them without an oracle, with
    0 sanitizer reports.
  - Kit: `scratch/u2e2b5/kit/popwrong.sh`. Summary: `pop/base.sum`.
- Also wrong at BASE:
  - `(?<!b\n)c*$` on `c` from 0 answered `1 1`;
  - `(?<!ab)c+\d{4}` on `cc1111` from 0 answered `1 6`;
  - `(?<!ab)c+` on `c` and on `bc` from 0 answered nomatch.

The premise holds.

## Carried first

Commit 466ef9fc3.

- **NETS-1:** "O(start)" is corrected to the measured bound: at most one byte
  below the resolve floor, because the twin's bounded checker dies within its
  reach. The correction is in three places:
  - checkers.md AS BUILT;
  - run_product_emit.sh's RESOLVE comment;
  - S4171's header and SAB_DESC, which now say it is a SPELLING pin (VF1
    stays green).
- **NETS-2:** S74's stale `\Bfoo` lines (the header and the
  SAB_HARNESS_TARGET comment) now name `\B\w+\B` on "xfoo foo" from 2.

## Floor decision

**DELETED** (commit 5206b1896, in its own commit, as ruled). The resolve floor
local, `dfa_resolve_before` (the reach read, its role refusal and its `-1`
refusal) and `DfaForm.resolve_before` are all gone. `DfaForm.resolve_floor` is
replaced by `bool resolves`. The phase switch now reads:

```
if (rewind_position <= reverse_floor) {
    if (reverse_floor == 0) { <edge record>; break; }
    reverse_state = rx_reverse_twin[...];
    reverse_floor = 0;
    if (rx_reverse_is_dead(reverse_state)) break;
}
```

Why delete:

1. **(d) does not need the floor.** Its read is the floor-0 arm, which is
   reached in ADMIT (`search_from == 0`) and after the switch.
2. **The one-byte read is shown in bounds under ASan on every reverse form.**
   - The poisoned-prefix driver poisons the bytes below
     `search_from - B - 1` (B is read from BASE's floor line). It ran on the
     floor-deleted HEAD with ASan+UBSan over all 21 twin-bearing
     r172-population forms, each over its alphabet up to its length: about
     520K cells, all CLEAN (`poison/f1.sum`).
   - Control, the same driver with B - 1: red on 13 of the 21
     (`poison/ctrlm1.sum`). The other 8 never read that byte at their
     alphabet and length, for example g17/g18, whose subjects are shorter
     than B = 300.
   - Controls with B = 0 / garbage: red on all 21 (`poison/ctrl_R0.sum`).
   - Wide reach: `(?<=a{300})c+` on a^600 c from 600 is clean at B = 300 and
     red (use-after-poison) at 299.
3. **Timed.** 200 searches from n-2 on 10^6-byte subjects take the same time
   on BASE and HEAD:

   | pattern | BASE | HEAD |
   |---|---|---|
   | `(?<!ab)c+` | 0.002 ms | 0.002 ms |
   | `(?<=a{300})c+` | 0.177 ms | 0.175 ms |
   | `(?<=ab)c+` | 0.002 ms | 0.001 ms |

4. **Simplification.** One local, one function, two refusals and one field
   are gone.
   - r173 CHECKS-3's unwitnessed floor-context read closes with the floor.
     The by-class bound accept now sees only two floor values: `search_from`
     (S74's read) and 0 (the scalar arm).
5. **The value net is S4190.** That plant has the switch move the floor to 1:
   `(?<!ab)c+` on `bcc` from 1 needs the twin to reach 0 for its edge.
   - It is red: 6 checks.
   - S4171 (the spelling pin) is RETIRED with its site.
   - S4130/S4170 REACH and the three RESOLVE text pins are re-aimed to
     `reverse_floor = 0;`.

No value net is needed for the deleted floor itself.

## Built

**(d) EDGE-EMIT** (3f645fb9b, as checkers.md (d) says):

- **The table.** `emit_edge_table` emits `<p>_reverse_is_accepting_at_edge`
  beside the twin table under `DfaForm.resolves`.
  - Cell: `1 + pcrec_dfa_view_edge(d, s, UPC_PLAIN)`, 0 for none.
  - Layout: the accept table's row spacing.
  - Element type: `pcrec_tbl_type` over its cells (`short` for
    `(?<!x{300})c+`).
- **The read.** ONE site, `emit_edge_record`, in the switch's floor-0 arm,
  which both tails reach.
  - It records the cell of `f->src` (the view on a viewed form) through
    `acc_record`, which is MIN on `dist`, then breaks.
  - No probe is rewritten.
- **One rule the design did not state.** `dist_accepts` (dfa.c `dr_reads`)
  now counts an EDGE distance above 0.
  - Without it, a machine whose only nonzero distance is at the edge takes
    the `plain` value kind and drops that distance.
  - Witness: `(?<![\s\S]{2})c+` on `xc` gives `1 2`.
  - `emit_edge_table` refuses that case loudly (internal error).
  - Plant S4194 is red through that refusal.
  - The fact is lever-only: `dist_accepts` is written only under a product.
- **The file.** `tests/lookaround/product_edge.rxt` plus its `.gen.py`, 9
  blocks and 128 cases, from libpcre2 10.46 via p2gen. It is in
  run_product_emit.sh FILES, with REACH on `rx_reverse_is_accepting_at_edge[`.
  - Under the levers: HEAD 128/0, BASE 83 pass / 31 fail (before the last two
    blocks: 60/31).
  - By default (VM): 91/0 at the time it was checked.
- **Docs.** checkers.md (d) AS BUILT, including the floor decision and the
  witnesses, plus a FLOOR SUPERSEDED note on (b). tests/lookaround/CLAUDE.md
  is updated.

TWIN-4 (r173 ruling 4) **waits**, because (d) does not touch product_check's
simulators.
- The edge is a read at the emitted loop's termination arm.
- product_check's reverse simulator already models the EDGE accept (S3795,
  S3801 and S3819 are its nets).
- The scan-edge-after-writer order TWIN-4 models is unchanged here.
- Its trigger stays as ruled: the next change to the simulator or to a writer
  of the reverse state variable.

## Gate

- **Item 1:** carried first, above. `make strict` rc 0 after every code
  commit.
- **Item 2, IDENTITY:**
  - quickid (kit fixed: it mis-split rows with a 7th TSV column, so 77 of
    BASE's 87 "ERR-BOTH" were kit errors): 323 SAME, 13 ERR-BOTH, 21 DIFF.
  - The 21 DIFFs are exactly the 21 lever rows with a twin table. **0
    default DIFF.** That covers the population under default flags, and the
    crafted rev-end pairs under default, `-i` and VM.
  - Heavy default rows are byte-identical BASE vs HEAD (`cmp`):
    - `a{1,4200}`;
    - `(?:[a-z]{2,8}\d){12}x\b`;
    - `(?<=ab)c\s*$`;
    - `(a)(?<=ab)c`;
    - `(?:(?:a|b)*c)*d`;
    - `((a+|b)+c)+`;
    - the 2,000-word alternation (both refuse with the same message).
  - The unique and look populations plus the emit_sweep streams are owed in
    402.
- **Item 3a:** product_edge.rxt is green under the levers in
  run_product_emit.sh (17/0 checks; every earlier file still runs) and green
  by default. r172 ruling 1's (d) witnesses are right:
  - `(?<!ab)c+` on `cc` from 0 gives `0 2`;
  - `(?<!b\n)c*$` on `c` from 0 gives `0 1`;
  - `(?<!ab)c+\d{4}` on `cc1111` from 0 gives `0 6` (libpcre2);
  - `c` gives `0 1` and `bc` gives `1 2`.
- **Population (r172 set):**

  | tree | lever-wrong cells |
  |---|---|
  | BASE | 3,360 |
  | after (d) | 0 |
  | after the floor deletion | **0** |
  | the ASan+UBSan compiler tree | 0 |

  Each run covered 144 compiled patterns with 0 sanitizer reports. **No
  lever-wrong cell remains.**
- **Item 7, plants**, each drilled on a scratch archive with
  run_product_emit.sh. Every REACH command prints its expected text on the
  clean tree.

  | row | what it plants | red on the plant |
  |---|---|---|
  | S4190 | floor moved to 1 (the value net) | 6 checks |
  | S4191 | EDGE read as the plain accept (6.3's first EDGE plant) | 3 checks; product_edge 0/114 |
  | S4192 | u8 EDGE cell: the OBLIGATION re-derived, `(?<!x{300})c+` on x^299 c gives `299 300`, edge 299 | 2 checks |
  | S4193 | 6.3's second EDGE plant, the reverse INIT resolving at n (S3794's edit through the emitted walk) | 1 check |
  | S4194 | `dist_accepts` ignores the edge | 3 checks; the block refuses to compile |

  - **S4193's witness:** it is red on product_resolve.rxt's empty END-view
    cells of `(?<=ab)c*\z`, with 4 cells failing. It is NOT red on
    product_edge.rxt's `[ab]+(?<=ab)$`, whose obligation is read by the
    match's own bytes; the row and the doc say so. 6.3's own witnesses are
    `end-minus-width` hosts.
  - **Existing rows**, re-drilled:
    - S4131, switch from the base state (the r162 SIMULATE-2 class): red, 2
      checks, including product_edge (8 cells);
    - S4170: red, 4 checks;
    - S4130: red, 32 checks.
  - `m6read_check_sab_anchors.py`: all anchors resolve.
  - The REACH_ONLY matrix is owed in 401.
- **Item 8:** a `build-san` compiler tree (ASan+UBSan+LSan, arena poison):
  - run_product_emit.sh with sanitized GENCFLAGS: 17/0 checks, 0 sanitizer
    lines;
  - 156 lever compiles of the population on the sanitized compiler with
    sanitized drivers: 0 compile failures, 0 sanitizer reports, 0 wrong.
- **Item 9:** see Cost.
- **Local suites:** test-core, test-memfn-arch, test-compound and
  test-codegen were NOT run locally, because the box was HELD by
  `390-u2e2b4fix-test` for the whole lane. They ride in `400-u2e2b5-test`
  (make test).

## Cost

Default compile instructions:u (`taskset -c 7 perf stat -r 3`). Every row's
emitted bytes are identical.

| row | BASE | HEAD | delta |
|---|---|---|---|
| `a{1,4200}` | 146,435,306 | 146,435,155 | -0.000% |
| `(?:[a-z]{2,8}\d){12}x\b` | 198,007,533 | 198,003,614 | -0.002% |
| `(?<=ab)c\s*$` | 26,314,529 | 26,315,624 | +0.004% |
| `(a)(?<=ab)c` | 25,311,808 | 25,312,150 | +0.001% |
| nested `(?:(?:a|b)*c)*d` | 38,733,612 | 38,732,334 | -0.003% |
| nested `((a+|b)+c)+` | 59,900,964 | 59,901,376 | +0.001% |
| 2,000-word alternation (emit cap refusal both) | 10,096,617,476 | 10,096,617,356 | -0.000% |

Lever vs default, the same pattern, on HEAD:

| witness | lever ins | default ins | lever bytes | default bytes | edge table |
|---|---|---|---|---|---|
| `(?<!ab)c+` | 30,161,911 | 45,493,825 | 23,010 | 23,587 | [40] u8 |
| `(?<!b\n)c*$` | 23,097,949 | 6,237,864 | 27,118 | 22,727 | [40] |
| `(?<!ab)c+\d{4}` | 46,074,298 | 106,525,726 | 24,829 | 29,017 | [55] |
| `(?<!ab)c*\z` | 23,498,113 | 6,219,295 | 27,893 | 22,577 | [40] |
| `(?<![a-z]{2})\b\w+` | 23,013,088 | 28,229,035 | 27,573 | 33,004 | [15] |
| `(?<!x{300})c+` | 98,902,611 | 45,733,595 | 124,932 | 24,070 | [3606] short |
| `[ab]+(?<=ab)$` | 32,391,377 | 19,040,005 | 22,832 | 24,021 | [18] |
| `[ab]+(?<!ab)$` | 22,798,775 | 16,153,741 | 24,171 | 24,055 | [21] |
| `(?<=ab)c+` | 29,369,666 | 45,739,673 | 21,400 | 23,354 | [28] |
| `(?<=a{300})c+` | 98,928,679 | 68,888,368 | 76,298 | 24,034 | [1809] |

Notes on the cost:

- **The r161 family's rep 1** under the lever is the same on BASE and HEAD:
  788,950 bytes, `RX_ENGINE "dfa"`, no edge table, and 3,029,066,202 vs
  3,029,218,703 instructions (+0.005%).
- **Lever-only cost per reverse resolves machine:**
  - the edge table: `n x ncls x w` cells;
  - one table read per search whose walk reaches 0.
- **Run time** is unchanged at 10^6 bytes (see Floor decision).

## Carried

- **TWIN-4:** waits. The reason and trigger are under Built.
- **(e)/(e2), (f), (g)-(j):** not started.
- **Kit bug, for the next lane:** the copied `quickid.sh` read pop_all.tsv
  with `IFS=$'\t' read` and lost rows that have a 7th column, so u2e2b4's
  quickid compared garbage-flag compiles on 77 lever and default rows. Mine
  reads the fields with `cut`.
- **Design addendum (main to rule):** `dist_accepts` counts the EDGE distance
  (dfa.c `dr_reads`). The design's (d) assumed the `dist` row without saying
  that the fact must see the edge. Witness `(?<![\s\S]{2})c+`; plant S4194.

## STATE AT HANDOFF

- **Commits:**
  - 466ef9fc3 (carried);
  - 3f645fb9b ((d) code and file);
  - 5206b1896 (floor deletion);
  - plants and docs WIP commits: S4190-S4194, the S4194 witness, AS BUILT,
    the S4193 detector correction;
  - plus this report.
- **OWED runs, queued niced** (`bash -n` and `--dry-run` passed; scripts in
  `$PCREC_TMPDIR/scratch/u2e2b5/jobs/`):
  - `400-u2e2b5-test`: make test, which includes test-core, test-memfn-arch,
    test-compound, test-codegen and test-lookaround;
  - `401-u2e2b5-mech`: S4190-S4194, S4130, S4170, S4172, S4131, S4132, S74,
    S3794, S3795 and S3801, then REACH_ONLY over the u2e2b4fix list plus the
    new rows and the edge/twin neighbours;
  - `402-u2e2b5-sweep`: emit_sweep.py plus population_unique/look emitted C
    vs BASE 9b85e4d4f. 0 movers expected.
- **Rulings:** none (the file is empty at every checkpoint).
