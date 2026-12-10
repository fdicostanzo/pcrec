# u2e2b3c: U2e-2 emitter item (c), the accept value `1 + adist`

Lane u2e2b3c (opus), branch lane/u2e2b3c, cut from 40dc6f977. Design: docs/design/checkers.md "U2e-2: the emitter
(REVISION 7)", item (c). Rulings file: last ruling R-1 (fix the (a) PRIME pooling defect in its own commit; one
predicate source; a sabotage row; default bytes 0 DIFF). Scratch: `/var/tmp/pcrec-pcrec/scratch/u2e2b3c/` (base/ =
40dc6f977 binaries, kit/ = drivers and populations, pop_*/ = answer runs, plants/ = plant trees, logs/drill.log).

## Premise test

The premise holds: before (c) the lever artifacts record the ACCEPTING position, not the match end.
- `bar(?=baz)` on `barbaz`: base answers `3 6`, libpcre2 `0 3`. The forward accept table is plain 1 bits.
- Base wrong cells (alphabet abcdz, length up to 4, every start): `bar(?=baz)` 1, `z(?=ab)` 12, `(?=ab)|a` 89,
  `^a(?=bc)` 9, `^(?:abcd\b|ab(?=cd))` 2, `abcd\b|ab(?=cd)d*` 2. After (c): 0 on all six.
- r171b's 26 DEADSTART hosts (alphabet abcx1, length up to 5, ASan+UBSan): base 352,000+ wrong cells; branch 0 wrong of
  1,371,084, 0 crashes.

No design change was needed. An (a) defect was found on the way: see Built, item 7.

## Built

All in src/gen/emit_dfa.c.
1. `acc_value_kinds[]` gains a `dist` row (applies on `pcrec_dfa_dist_accepts`, K174's run fact). Its cell is
   `1 + adist`, 0 where the view does not accept (PR-4's accessors). The cell rule now takes (machine, state, view), so the
   by-class table reads each view's own distance. A machine that is both tagged and dist is refused as an internal error
   (`acc_kind_checked`).
2. Typed cells: the accept tables and the `accepts`/`accepts_class` accessors take their type from `pcrec_tbl_type`
   over the cell span (`unsigned char` / `short` / `int`). `x(?=y{300})` gets a `short` table.
3. Forward record: the row-declared local `forward_accept_value` (initial 1) is recorded with the position. It is decoded
   ONCE after the scan loop, on both exits: `last_accept_position -= forward_accept_value - 1` (`emit_accv_decode`). This
   covers the search scans and the landmark verify. The tagged hand decode (`__builtin_ctz`) is now guarded to tagged
   machines only.
4. Reverse MIN rule: on a dist machine the reverse walk keeps `min(rec, pos + cell - 1)` (`acc_records_min`, in
   `acc_record`/`acc_record_const`; `dir_rev_bound_accept` takes that path).
5. ENG_ATTEMPT: one helper, `att_record`, writes every hand record (10 sites). It writes `scan_position - adist` per
   view. The by-class wide read decodes its cell (`scan_position - (accept_cell - 1)`). Census: 10 writes plus 1 wide
   read = 11 grep hits, emit_attempt's 11th record (Carried 4). The merged EOL arm compares the two views' cells, not
   their accept bits.
6. `dfa_seeded_entry_can_be_dead` gains the dist row: a cell above 1 seeds on a byte no view of the accept read, so every
   reverse class is asked (`moved`). The header comment says so.
7. (a) PRIME pooling fix (R-1): `prime_pool_emit` pooled the priming tables of every primed machine, including one no
   emitted walk reads. Example: `bar(?=baz)` is `end-minus-width`, so its primed reverse machine is never walked, but its
   `rx_prime_rev_class`/`_next` tables were still defined. The harness's -Werror compile refuses that
   (-Wunused-const-variable); base did the same. Now `prime_machine_walked` decides it from the emitters' own
   predicates:
   - forward and reverse: `cand_path_members`, the derivation `dfa_member_machines` and the stamps read;
   - anchored: `dfa_match_entries_emitted` with `dfa_match_is_unwrapped`, the same two that choose the `_match` VERIFY
     body;
   - retry: `dfa_retry_emitted`, which the iterator's emission and the island's `isl_retry_emitted` now read too.

   One source each (R-1 condition 1). R-1 condition 2 is S4093 (DETECTED). Condition 3: the crafted identity set is 18 of
   18 SAME on the prime-only tree as well, and the sweep is queued. The fix is its OWN commit, 7040fc259, ahead of (c)'s
   commit d268b8db9. The WIP history was folded into those two with commit-tree; the old tip 359652b54 has the same
   tree as d268b8db9.

Tests:
- tests/lookaround/product_value.rxt and its .gen.py: 10 blocks, 59 cases, libpcre2 10.46. Red on base: 46 of 59 fail.
- tests/lookaround/run_product_emit.sh:
  - FILES gains product_value with REACH on the decode or record text.
  - FINDALL rows give `_next` lists for the empty-match `(?=ab)|a`: `(0,0)(0,1)`, `(0,0)(0,1)(2,2)(2,3)`, `(1,1)(1,2)`.
    These come from libpcre2's global loop, because p2gen refuses `mg` on an empty match.
  - DEADSTART restructured (Dead-start proof).
  - A latent runner bug is fixed: `--list-source` cells are TSV-escaped, so `x\n` was compiled as a literal backslash.
    product_prime has no backslash, so this never fired before. Blocks are now unescaped with `printf %b`.
- Sabotages:
  - S4085-S4093 are new.
  - S4001, S881 and S887 are re-anchored (the cell signature changed).
  - S4063 and S4080 carry a note: they are now caught by DEADSTART's carried-test check.
- K176 (docs/dev/known_issues.md) gains the "(c)" paragraph. tests/lookaround/CLAUDE.md is updated.

Declared NOT (c)'s, and so not in the file:
- Lookbehind reverse walks from a start above 0, and their find-all. These are (b) RESOLVE cells. Wrong cells, branch
  lever artifacts: `(?<=ab)c+` 114, `(?<=c|zca)a*` 712, `(?<=ab)c*\z` 224, `(?<=ab)c+$` 54, `(?<=ab)c[^c]*` 114,
  `(?<=ab?)b*` 861, `(?<=ab)c?` 635. Every s0 cell is right.
- `(?<!ab)c+`: 2,238 wrong (base 3,738). 430 cells were right on base and are wrong now: `cc` g `(0,2)` gives `(1,2)`;
  `bcc` s0 `1,3` gives `2,3`; `acc` s1 `1,3` gives `2,3`. Base was right only by coincidence, through plain last-wins
  at the floor or edge. These are (d) EDGE (subject start) and (b) RESOLVE (below the floor) cells. No default artifact
  is affected (identity, below).

## Dead-start proof

Gate item 7's section, and Carried 2 and 3.

**Claim:** on every route (c) opens, RECOVER's dead entry is unreachable.

**Argument:**
- Since (c) the reverse walk is seeded at the DECODED end. That is the position where the exact forward machine proved a
  match ends.
- The reverse machine is that match language reversed. So at that seed it has a live start, the match's own start
  path.
- Before (c) the seed was the undecoded accepting position, `adist` bytes right of the true end. That position is why
  the entry was reachable then (K176).

**Measured:**
- The 26 hosts, 1,371,084 cells: 13 carry the test, and the marker hit 0 times. On base the marker was hit, for
  example `x*(?=ab)` 1,938 times and `x*(?!a|bc)` 4,739.
- The (c) witnesses, 125,803 cells: 0 hits.
- DEADSTART's nine cells, which run in make test, now assert three things: the artifact CARRIES the test (the fact still
  answers yes: S4063/S4080 red), a marked copy never takes it, and `_search` answers libpcre2's span under ASan+UBSan.

**NOTE-1 (Carried 3):**
- The fact's `e == n` clause (`end && rd->s0 < 0`) and constant-seed clause (`rd->s0 < 0 && any`) have no witness.
- Plants V4 and V5 each switch one clause off. Both emit byte-identical `.c` and facts over 1,719 lever compiles: the
  lookaround population plus the 26 hosts (scratch kit/lookplus.q.tsv; 1,662 SAME, 57 refused by both).
- Both clauses are unreachable by the argument above. Each needs a forward accept with no live reverse start at its
  decoded end, and since (c) `end` counts only `adist == 0` cells.
- They stay as the never-narrower bound. K176's text says so.

The test itself stays as conservative memory safety. Removing it would be a fact change, which belongs to another
unit.

## Gate

1. `make strict`: clean. make test is queued (`360-u2e2b3c-test`).
   - Run locally: test-memfn-arch and test-compound are green. test-rxtsource and test-startset were red on the new
     file's population pins only, and are green after the re-pin: census 348/7911/119434 -> 349/7921/119493, run.sh
     +1/+10/+59, C3 PASS +54, no-python-expression +5, and manifest_s2_vm_forced.tsv +6 movers (product_value's six
     `--engine=vm` start-set movers).
   - Run locally: run_product_emit.sh: 12 checks passed, 0 failed (2 files, 19 blocks, 15 `_match` cells, 4 roles,
     9 deadstart, 4 deadcost, 3 findall).
2. IDENTITY, default flags, base 40dc6f977 against the branch:
   - The crafted pairs `(?<=ab)c\s*$`, `(?<=ab)c\n?$`, `(?=ab)\w+\s+$`, `(?>a\n|a)$`, `(?>x)\s+$`, plus the heavy rows
     and the ten witnesses: 18 of 18 SAME, `.c` and facts, byte and utf8.
   - The full emit_sweep (corpus argv, look, composition, facts, dumps) is queued as `362-u2e2b3c-sweep`; 0 movers
     expected.
   - Why: a default machine is never `dist`. K174's run fact holds only on product views. The typed cell is
     `unsigned char` for 0/1 and for tagged sets as before, and the pooling fix only moves machines with
     `nprime > 0`, which no default machine has.
3. 3a: product_value.rxt, 59 of 59 under the levers, 59 of 59 by default (VM). product_prime.rxt still passes, 80 of 80.
4. Gate 7, plants with REACH, drilled by `run_sabotage_matrix.sh`:
   - S4001 and S4085-S4093: 10 rows, all DETECTED, 0 unreached, at 927cca05e.
   - REACH_ONLY on the 14 rows touching accept-record sites (the new rows, S4001, S881, S887, S4063, S4080, S4081): 14
     of 14.
   - Unplanted: green (run_product_emit 12/0).
   - p6 ("endview recorded as i") does not separate: green on both variants. No row; the per-view record is held by
     S4090.
5. Gate 8, sanitizers:
   - Compilee axis: every witness under `-fsanitize=address,undefined -fno-sanitize-recover=all` (kit/pop.sh) gives 0
     wrong and rc 0. That is 125,803 cells over 8 witnesses, plus the 26 hosts and 30 lookbehind/mixed patterns.
   - Compiler axis: build-asan (`-fsanitize=address,leak -DPCREC_ARENA_POISON`) and build-ubsan
     (`-fsanitize=undefined -fno-sanitize-recover=all`) harnesses. 28 lever compiles (the 10 witnesses plus 4
     hosts/regression rows, each on both trees) gave 0 sanitizer reports. product_value.rxt under the levers with each
     sanitized harness: 59 of 59.
   - Not run: the full `make asan`/`make ubsan` suites. The brief scoped gate 8 to lever compiles of the witnesses.

## Cost

Compile `instructions:u`, `taskset -c 7 perf stat -r 5`, default compiles, base against the branch. All five are
within 1%:

| heavy row | base | branch | delta |
|---|---|---|---|
| `a{1,4200}` | 146,543,079 | 146,545,846 | +0.002% |
| `(?<=ab)c\s*$` | 26,309,414 | 26,316,139 | +0.026% |
| `(?:[a-z]{2,8}\d){12}x\b` | 197,922,022 | 198,305,476 | +0.194% |
| `(a)(?<=ab)c` | 25,309,451 | 25,313,606 | +0.016% |
| 2,000-word alternation (every 20th 4-9 letter word of /usr/share/dict/words, 16,280 bytes) | 9,764,927,812 | 9,808,486,076 | +0.446% |

Emitted bytes: base lever, branch lever, default artifact (VM on every row):

| pattern | base lever | branch lever | default |
|---|---|---|---|
| `bar(?=baz)` | 17,903 | 17,351 | 23,201 |
| `z(?=ab)` | 16,716 | 16,186 | 22,515 |
| `(?=ab)\|a` | 23,313 | 23,759 | 20,612 |
| `x(?=y{300})` | 26,759 | 23,839 | 22,414 |
| `^(?:abcd\b\|ab(?=cd))` | 12,399 | 12,547 | 23,242 |
| `abcd\b\|ab(?=cd)d*` | 23,734 | 24,376 | 29,029 |
| `[a-z]+@(?=x\n)x$` | 34,035 | 34,728 | 23,799 |
| `(?<=c\|zca)a*` | 24,460 | 24,596 | 23,381 |
| `(?<=a{300})c+` | 56,993 | 57,125 | 24,034 |

The rows that shrink are (a)'s unread priming tables going. The rest is the decode line and the wider cell.

Run time, lever artifact, `--emit-main`, 65,506-byte subject, `instructions:u`:

| pattern | base | branch | branch answer |
|---|---|---|---|
| `bar(?=baz)` | 282,718 | 282,743 | 25985-25988, libpcre2's |
| `abcd\b\|ab(?=cd)d*` | 144,041 | 145,739 | 2788-2790, libpcre2's |

Base's answers were wrong on both: `25988 25991`, and no match.

## Carried

1. r171 CHECKS-4: S4091 (reverse window one byte short) and S4092 (walked in the wrong direction). Both are witnessed by
   `(?=ab)|a` on `abab` from 0/1/2 and `ab`. Both DETECTED, 10 cells each.
2. Gate item 7's dead-start proof: see Dead-start proof.
3. r171c NOTE-1: no witness exists; both clauses are argued unreachable and measured inert (V4/V5). K176's text is
   updated.
4. emit_attempt's 11th record: `att_record` holds all 10 hand writes, and the wide read is the 11th. S4090 is red
   (3 cells).

Owner directions: no new goto or setjmp path was added.

## STATE AT HANDOFF

- Branch lane/u2e2b3c: 7040fc259 (the (a) PRIME pooling fix, R-1) then d268b8db9 ((c)), then this report's commit.
- Rulings: last R-2. R-1 is honoured (Built item 7). R-2: lane/srfix was merged ALONE, cleanly (the start_readers.tsv row for
  `dfa_seeded_entry_can_be_dead`, plus its report). After the merge, start_readers_check.py PASS (47 functions) and make
  strict is clean. The queued jobs run on the tree as it stands when they start.
- Owed, queued (niced; `bash -n` and `--dry-run` passed; scripts in scratch jobs/):
  - `360-u2e2b3c-test`: make test.
  - `361-u2e2b3c-mech`: S4085-S4093, S4001, S881, S887, S4063, S4080, S4081, S4030-S4032, S4064; then REACH_ONLY on the
    15 accept-record and K176 rows.
  - `362-u2e2b3c-sweep`: emit_sweep vs 40dc6f977 (scratch base/pcrec), all streams with dumps, patterns file = the
    crafted pairs, the heavy rows and the witnesses. 0 movers expected.
- Not verified here, read the jobs:
  - make test as a whole (the four suites above were run locally);
  - the full corpus identity (the crafted set only was run locally).
- (b) and (d) inherit the cells declared in Built, under "Declared NOT (c)'s": the lookbehind starts above 0, and the
  `(?<!ab)c+` edge cells.
- Scratch: `/var/tmp/pcrec-pcrec/scratch/u2e2b3c/` (base/, kit/, pop_*/, plants/, logs/, jobs/, build trees under the
  worktree's build-asan/ and build-ubsan/, both gitignored).
