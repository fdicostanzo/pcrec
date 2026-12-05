# Lane u2e2b4 report: U2e-2 step 4, remodels + emitter (b) RESOLVE

Branch `lane/u2e2b4`, cut from `lane/u2e2b3cfix` (d89553561). Scratch
`$PCREC_TMPDIR/scratch/u2e2b4/` (kit/, pop/, qid*/, cost/, jobs/). Rulings
file `docs/dev/lanes/u2e2b4_rulings.md`: EMPTY at every checkpoint (no R-n).

## Premise test

On the unmodified branch, `(?<=ab)c+` under `--harness=product
--harness=product-emit --engine=dfa --features all` is `RX_ENGINE "dfa"`,
`RX_DFA_START "reverse-pass"`. On `abc` from 2, `_search` answered nomatch
while libpcre2 answers `2 3`. The premise holds: the reverse walk stops at
`search_from` with the lookbehind still pending.

Lever-wrong cells at BASE over the r172 population: 49,228. That is 144
patterns with cached libpcre2 oracles, run under ASan+UBSan with 0 sanitizer
reports, and 21 artifacts carry wrong cells. Twelve patterns have no oracle
(libpcre2 refuses them).

## Carried first

Commit d4fc8fedf.

- **CENSUS-1:** the sentence now reads "the first two) or (b) (the last three)".
- **CLOSURE-1:** the scan-edge chain's landing record is NOT dead.
  - It is LIVE on scalar-plain forms. Witness: default `ab{300}c?` `_match`
    on a+300 b. A planted deletion answers nomatch where the correct answer
    is `0 301`.
  - Its value half is dead on every value-bearing form found: 17 chain
    records over the r172 population plus 13 crafted hosts, all on viewed
    forms.
  - It is UNWITNESSED on scalar-plain dist forms (a trigger is recorded).
  - The record is kept and checkers.md's census row says why. Deleting it
    only where the rejoin re-probes would move default bytes.
- **CENSUS-2 and CHECKS-2:**
  - The role-grep count is re-run per subject (41, then 43).
  - S4063 and S4080 now describe the text-pin consequence.
- **NOTE-1:** a comment at the IDENTITY-2 assertion (dfa.c) and in S4121.

## Remodels

- **IDENTITY-3** (bf0ced923, then e5611601f): ONE walked-set derivation per
  artifact, `dfa_walks(cx, role bit)`.
  - Its readers are the priming pool (`prime_machine_walked`), the
    iterator's `.retry` and `isl_retry_emitted`.
  - The `_match` form now has one spelling, `dfa_match_form`.
  - The first version evaluated the whole set on every ask, which cost
    +1.07% / +1.34% compile instructions on `a{1,4200}` /
    `(?:[a-z]{2,8}\d){12}x\b`. It now evaluates only the asked role.
- **IDENTITY-4 + r172b ruling 3** (62b7c44ab): each `acc_value_kinds[]` row
  carries its acts:
  - the cell element type;
  - the record kind (`AccRec` PLAIN/KEEP/MIN);
  - the scan-loop local and decode (`scan_open`/`scan_close`);
  - B3's hand-site local and `ctz` decode (`hand_open`/`hand_close`);
  - the ENG_ATTEMPT record and the wide read.

  The nine `->dist`/`->accv` if-sites and the tagged row's hand sites are now
  row acts. S4086, S4090 and S4120 were re-anchored.
- **Both remodels are default byte-identical:**
  - quickid: 258 SAME, 87 ERR-BOTH, 0 default DIFF;
  - B3 population: 202 of 202 SAME.

## Built

**(b) RESOLVE** (95ff59675), per checkers.md (b):

- **The bound.** `DfaForm.bound` is the floor expression:
  - `<m>_floor` on `dir->reverse && pcrec_dfa_resolves(d)`;
  - `search_from` otherwise, so default strings are unchanged.

  `at_bound`/`scan_more` are formatted over it, so the stay skips and scan
  edges stop at the floor with no site of their own.
- **The locals.** Two are emitted:
  - `size_t reverse_floor = search_from`;
  - `const size_t reverse_resolve_floor = search_from > B ? search_from - B : 0`,
    which is `0` when B = -1.

  B comes from `pcrec_nfa_side_reach(&Job.rnfa, CHK_UPCOMING)` through
  `dfa_resolve_before`, which raises an internal error for any role other
  than `rdfa`.
- **The twin table.** `rx_reverse_twin[]`, emitted by `emit_twin_table`.
  - It is STATE-valued, in the accept table's row spacing, with the form's
    state cell type.
  - STOP maps to the form's dead cell.
- **The switch.** `emit_resolve_switch`:
  - It breaks at the resolve floor.
  - Otherwise it takes the twin of the VIEW's state, writing both variables
    on viewed forms.
  - It then moves the floor and stops if the twin is dead.
  - The scalar tail's bound `break` becomes the arm.
  - The by-class tail records the bound accept, switches, steps the twin at
    once and joins the one dead test through an `else`, so there is no second
    probe.
- **The bound accept.** `dir_rev_bound_accept` reads the floor for its
  context byte.
- **NOT IN THE DESIGN: twin heads.** The population found it: a TWIN that
  heads a scan-edge chain is installed and stepped from with no stop test in
  between, so the step reads the head's killed cell.
  - Witness: `(?<=b{3})b+` on `bbbb` from 2 answered nomatch, where
    libpcre2 answers `3 4`. That is 2,683 cells (h03/h04/g27).
  - This is precondition (6)'s view-target hazard. `in_degrees` had filed the
    twin under (8), the reseed case.
  - Fix: one mark in `src/opt/scanedge.c` makes a twin a VIEW target, so its
    chain is trimmed or refused.
  - Default identity holds by construction, since no default machine has a
    twin. The as-built note is in checkers.md (68afaa925).
  - **Main to rule:** this is a design addendum, though it is inside (b)'s
    scope (the scan-edge member rules are (b)'s).
- **Answer file** (ee4255e10): `tests/lookaround/product_resolve.rxt` plus
  its `.gen.py`, 9 blocks and 101 cases generated from libpcre2 10.46.
  - It covers the scalar tail, a viewed walk (`(?<=ab)c*\z`), the by-class
    tail (`(?<![a-z]{2})\b\w+`) and the counted chain blocks.
  - Under the levers it gives 101 pass at HEAD and 48 pass / 53 fail at
    BASE.
  - run_product_emit.sh FILES has the row `product_resolve.rxt|rx_reverse_twin\[`
    and is 14 of 14 green. The earlier files still run there.

## Gate

- **Item 1:**
  - `make strict` is clean after every commit.
  - make test is queued as 380 (the box was HELD by 370-u2e2b3cfix-test).
- **Item 2 IDENTITY:**
  - quickid, lever plus default over the r172 population and crafted pairs:
    0 default DIFF. The 12 DIFFs are all lever rows, as expected.
  - B3 population: 202 SAME.
  - The unique and look populations plus the emit_sweep streams are owed as
    382.
- **Item 3a:** product_resolve.rxt is in run_product_emit.sh, which is green
  14 of 14. The file is also green by default (VM).
- **r172 ruling 1's witnesses** (b)'s, now right:
  - `(?<=b{3})b+` on `bbbbbbb` from 3 gives `3 7`;
  - `(?<=[a-z]{2})[a-z]+` on `aaaaa` from 2 gives `2 5`.

  `(?<!ab)c+\d{4}` on `cc1111` from 0 still answers `1 6` against `0 6`.
  That cell is (d)'s: it is the edge cell at position 0.
- **Population lever-wrong cells:**
  - BASE: 49,228;
  - after (b) without the twin-head rule: 6,043;
  - after (b): **3,360**;
  - 0 BASE-right cells newly wrong (per-cell compare);
  - every remaining cell is a negative lookbehind whose expected start lies
    below the window, which is (d) EDGE's: g07 `(?<!ab)c+` 3,278, g13
    `(?<!b\n)c*$` 67, g26 `(?<!ab)c+\d{4}` 15.
- **Item 7 plants, each drilled red on a planted tree:**
  - S4130, no RESOLVE (floor = search_from): 11 checks red;
  - S4131, switch from the base state instead of the view: red, 1 case;
  - S4132, twin as a seed target instead of a view target: red, 7 cases;
  - the clean tree is green (14 of 14);
  - S4003 (the member test ignoring the twin) already existed;
  - S74 was re-anchored, with the plant unchanged;
  - `m6read_check_sab_anchors.py` reports all anchors resolve, and
    VALIDATE_ONLY is valid;
  - REACH_ONLY could not take the box lock; it is in 381.
- **Item 8:**
  - An ASan+UBSan compiler tree ran run_product_emit.sh with sanitized
    generated code: 14 of 14 green.
  - 156 lever compiles of the population: 0 sanitizer reports.
  - All three product files under levers with sanitizer GENCFLAGS: green.

## Cost

Default emitted bytes are identical: 0 default DIFF, and every heavy row
below is byte-identical to base. Compile instructions:u (`taskset -c 7 perf
stat -r 5`):

| row | base | HEAD | delta |
|---|---|---|---|
| `a{1,4200}` | 146,553,734 | 146,552,979 | -0.00% |
| `(?:[a-z]{2,8}\d){12}x\b` | 198,127,335 | 198,002,467 | -0.06% |
| `(?<=ab)c\s*$` | 26,313,783 | 26,313,355 | -0.00% |
| `(a)(?<=ab)c` | 25,311,895 | 25,311,036 | -0.00% |
| 2,000-word alternation | 79,304,959,979 | 79,275,913,547 | -0.04% (both refuse at 2,014,022 bytes, the emit cap) |

Lever-only cost per reverse resolves machine:

- the twin table, n x ncls x w;
- two `size_t` locals;
- e.g. `(?<=b{3})b+`: `rx_reverse_twin[22]`, u16.

## Carried

- **Design addendum (main to rule):** twin targets are view targets
  (`src/opt/scanedge.c` `in_degrees`).
- **A check gap:** product_check's reverse simulator takes the edge from a
  twin head at the switch, so it cannot see the twin-head hazard. The
  answer-level detector is product_resolve.rxt (S4132). This is the
  "simulator lags the driver" family (r168 N2).
- **(d) EDGE** owns all 3,360 remaining lever-wrong cells. (e)/(e2)/(f) were
  not started.
- **Test suites:** test-core, test-memfn-arch, test-compound and
  test-codegen were not run locally because the box was HELD by 370. They
  ride in 380 (make test).

## STATE AT HANDOFF

- **Commits:**
  - d4fc8fedf (carried);
  - bf0ced923 (IDENTITY-3);
  - 62b7c44ab (IDENTITY-4);
  - 95ff59675 ((b));
  - ee4255e10 (rxt);
  - e5611601f (plants and the walked-set cost fix);
  - 68afaa925 (doc);
  - plus this report.
- **OWED runs, queued niced** (`bash -n` and `--dry-run` passed;
  `$PCREC_TMPDIR/scratch/u2e2b4/jobs/`):
  - `380-u2e2b4-test`: make test;
  - `381-u2e2b4-mech`: S4130 S4131 S4132 S74 S4086 S4090 S4120 S4003 S4093,
    then REACH_ONLY over 96 rows touching the reverse loop, the value-kind
    sites, the walked set and scanedge's target marks;
  - `382-u2e2b4-sweep`: emit_sweep.py vs base on the crafted file, plus
    emitted C over population_unique/look; 0 movers expected.
- **Rulings:** none (the file is empty).
