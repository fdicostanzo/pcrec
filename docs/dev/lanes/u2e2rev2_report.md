# Lane u2e2rev2 report: U2e-2 design fixes per review r168

Lane u2e2rev2 (opus), 2026-12-04. Design only, no src/ edits, no build go. Branch lane/u2e2rev2 (from lane/u2e2rev 900d98a15, main merged first). Subject: docs/design/checkers.md, section "U2e-2: the emitter", now REVISION 7 (a REVISION 7 header block names what changed; every change is marked `[r168 <ID>]`). Inputs: review r168 (findings + "Manager rulings") and its directory, r167's rulings, checkers.md, the code cited. Prototypes live in `$PCREC_TMPDIR/scratch/u2e2rev2/`; they were never committed. The two prebuilt scratch trees (the U1 tree `scratch/u2e2rev/nodecline` and the U1-fault tree, which is the post-(f) tree, `scratch/crit-u2e2b/nodecline`) were only read. Every edited file is a copy.

## Premise test

`(?<=ab)\bc` with `-e utf8 --ucp` on `ab c`: the libpcre2 oracle (`tests/fuzz/pcre2_oracle.c` built from the tree; UTF/UCP set by the pattern's `(*UTF)(*UCP)` verbs) gives `nomatch` from 0 and from 3. The expected result was true, and it held (E-12). Control: `(?<=b )\bc` gives `match 3 4`. On the post-(f) tree the artifact (`RX_ENGINE "dfa"`, `RX_DFA_SCAN "char-step"`) answers `match 3 4` (E-13).

## Fixes by id

- **A1** (FIX-NOW, ruled). New subsection (e2) and remodel R10. The UCP island declines a product lookaround through ONE declared exclusion in the island row's own exclusion list. That list already holds the start-anchor exclusion, and the island answers 0, so the compile is refused. The exclusion lands before the emitter commits and before (f). The grep census is in E-13. `island` is the only `analyses[]` row that excludes the VM. Of the lowering choices at compile.c's exact pair, only the ISLAND outcome (`pcrec_nfa_lower_island` = `NFA_LOOK_ERASE`) erases a lookaround inside an ENGINE machine. So the island is the complete list. The build lane re-runs both greps. PROTOTYPED on the post-(f) tree (a copy of select_engine.c, `ar r` into a copy of libpcrec.a, harness relinked). With the exclusion the compile is refused. With it disabled the artifact answers `match 3 4` vs libpcre2 nomatch. The controls did not move. The witness is in gate items 3 and 7. Before (f) the plant runs under the `product-emit` lever; at (f) S3896 is re-aimed to the exclusion. 6.1's island rows now point at (e2). Answer-free: the compile is refused before and after (see Open questions).
- **B1** (FIX-NOW, ruled). Check (1) is rewritten so product_check's REVERSE simulator gains the scan-edge arm. It mirrors `fwd_end_from`: it consumes down to the phase floor, and an early stop leaves the HEAD, so the switch reads the head's twin. The reverse lines run the pass on `rd`. PROTOTYPED (E-14, about 30 lines in a copy of product_check.c, built `-Werror`):
  - On the U1 tree the full list is 724 passed, 0 failed.
  - On the U1-fault tree, 3 existing cases FAIL: `(?<=foo)bar`, `(?<!ab)b+`, `(?<=ab{3})b*` (5,969 of 31,613). `(?<=a\d{5})c+` FAILS reverse@from 111 of 257.
  - Today's product_check (no pass on `rd`) is 724/0 on the U1-fault tree, so today's check cannot see U1.
  - With the arm disabled, correct chain machines go red (r168's false red). With the arm they are green.
  
  The chain-bearing resolves machines join product_check's case list, and `(?<=ab)\d{4,8}c` joins gate item 3. The case list adds a plant for the arm itself. N2's family note is recorded as NOTED.
- **B2**. (g)(2) is stated as unreachable on product artifacts once (1) holds. The ruled conjunct stays as defence in depth. Its plant is COMPOSED: both guards removed goes red with REACH; the conjunct removed alone stays green with REACH absent, which is recorded as the redundancy. E-17 names the tree the earlier E-runs used. The REACH-at-landing-position lesson is recorded.
- **B3**. `landmark` has ONE home, the build gate (`pcrec_lmwalk_admits`). The `landmark-walk` row declines through its PRE/`lm_built` read, and R7's column carries no landmark entry. R7 keeps today's signature, with three machine roles that preserve each site's machine. Its check is an exact census of all 9 sites: 4 column initializers, 5 literal calls and 1 column-read call. The start-readers rule (2) is restated: each site is named once across literals and initializers, with one column read, floor 9. S3952 is re-aimed. S3884-S3891 are re-anchored at R5, because the fact column becomes a set (found by grep and added beyond r168's list). R5's landmark row gets its own sabotage.
- **B4**. The family is renamed a REVERSE-PASS family. `(?=ab)|a` and `x*(?=ab)[ab]+` are added: their stamps were checked (`reverse-pass`) and their facts checked (`primed 0001`), E-15. r168's suggested `(?=ab)[ab]+|a` is NOT primed (constant column) and was rejected. Each floor now names the member expected to carry it.
- **B5**. (f)'s site list is now one whole-tree grep that includes the tests: the run_core_tests lever rows are re-pinned (4 rows `vm` -> `dfa`, plus one island refusal row), S3896 is re-aimed rather than retired, start_readers.tsv's comment is rewritten, and so is tuning.md §2.32.
- **B6**. The forward by-class wide table is named. Its cell is `1 + adist` of the class's view, its type comes from `pcrec_tbl_type`, and `accepts_class` takes a `const <type> *` parameter. Witness and plant: `abcd\b|ab(?=cd)d*` / `abcda` / 0 -> `0 2` (gate items 3, 3a and 7).
- **B7**. The vacuous u8 EDGE witness is replaced by `(?<=a{300})c*\z` (edge 300). A REVERSE accept-cell plant is added on `(?<=a{300})c+`. The libpcre2 answers are in E-16.
- **B8**. (1) The `dist` row derives `accv`, and `emit_init` declares `unsigned forward_accept_value = 1;` in every scanning function. The initial value is 1, not 0 (reason stated). (2) `before == -1` emits the whole side, in both windows and in the RESOLVE floor. (3) There are two cell rules: state-valued cells take the form's state type, distance cells take `pcrec_tbl_type` (which never answers `unsigned short`). The sketch's EDGE table is corrected to `unsigned char`. (4) The `cover-accept` reader is now cited as `cc_unmarked` (C5). The census says FOUR chain `acc_record_const`, and chain accept-distance rows are marked UNWITNESSED.
- **B9**. libpcre2 is §4's verdict, and the VM is only a second opinion. §4's extra subjects are §4-only, so §1/§2's 26-subject pins do not move. The floors are counted in `run_arm` on the lever arm. A second test-only bit lever, `product-emit` (an R3 row, deleted at (f)), lifts `product-unemitted`. Each emitter commit (a)/(c)/(b)/(d) lands with its own oracle-verified `.rxt` file run in make test under both levers (gate item 3a, with the witness list per commit).
- **B10** (ruled: NOT met). Gate item 5 says rep 1/2/5 are DFA artifacts with one answer cell pair each (E-16: `an` -> `1 2`, `ann` -> `1 3`, `annnnn` -> `1 6`, and the nomatch twins), and their bytes are in item 9. The carried row's trigger is reworded in the row and in the PROJECTION section to name an ANSWER CELL that needs a REFUSED size.
- **N1**. D2's test now runs FIRST, before the build. lmwalk's `g1` is added to the erasure census. The 1% gate's heavy rows are named, one per changed default path; the reverse-pass row was stamp-checked. The :16 header is marked withdrawn, and :341 now says "node-keyed". The nits are fixed (5,898; the fourth `emit_scan_loop` call site). Also recorded: r168's `stale` switch plant was 0 bad, so it stays UNWITNESSED; (i)'s landmark row is WITNESSED by READY-5b's `[a-z]+@(?<=ab@)x$`.
- **N2** (NOTED). The family and unlock notes are recorded in (b) and (g).

## Open questions

None for the owner. Every choice is answer-free, and the list is checkers.md's "Answer-free choices made", items 13-19:
- **A1**: the lever compile is refused today and after R10; only the harness-only refusal wording moves. The DEFAULT message moves at U3; that move is U3's spec hunk and is recorded in (e2).
- **`product-emit`**: a test-only lever that is gone at (f).
- **The rest**: placement and checks only.

None for the manager: B10's ruling is applied.

## STATE AT HANDOFF

- STATE: done. Design only. The commits on lane/u2e2rev2 are the merge of main, the REVISION 7 WIP commit, and this report plus its history line.
- Rulings file: `docs/dev/lanes/u2e2rev2_rulings.md` was empty at every check, so the last ruling applied is none.
- Validation: E-12..E-16 are run (numbers inline above and in checkers.md). No make, no suites and no queue jobs were run, as the brief required.
- OWED: none.
- Scratch (not committed): `$PCREC_TMPDIR/scratch/u2e2rev2/` holds `b1/core/pc_rev.c` (the product_check prototype), `b1/full_*.txt` (the full-list logs), `a1/tree/src/opt/select_engine.c` (the R10 prototype), `a1/harness` and `a1/pcre2_oracle`.
- Next: the one-critic closure check (r168 "Manager rulings"), then the owner's build go.
