# Lane u3bc — [CHECKERS] U3 step 3d-C: the one twin rule (PLT self-call fix)

Brief: build U3 step 3d-C as docs/design/checkers.md REVISION 12.2 specifies
(lane/u3fixd3's text), with reviews r199/r201's rulings: ONE twin rule,
enc.c's [FINDALL-NEXT] F-1, for every entry. Branch lane/u3bc off main
83a7ffa70. Build go: Frank 2026-12-09, "Restart theory: yes all three".

## Summary

- Every entry that another EMITTED function calls is written as
  `static <p>__<entry>`. An exported one also gets a one-line forwarder
  `<p>_<entry>`, and a kept one is the twin alone. The residual rows
  (`next_pos`, `valid_upto`, `var_valid`) keep F-1's always-twinned shape.
- One accessor family in src/gen/entries.c names every call and definition:
  - `pcrec_entry_twinned`, the predicate;
  - `pcrec_entry_call_name` (into a StrBuf);
  - `pcrec_entry_call_text` (arena text, for use inside an open scaffold
    bracket);
  - `pcrec_entry_def_storage` (`static` as a scaffold line or word).

  enc.c's `pcrec_enc_twin_name` is deleted; its one caller uses the
  accessor, and only `pcrec_enc_twin_mark` remains.
- PLT self-call census (`-O2 -fPIC -shared`, objdump), main vs lane:

  | form (pattern) | main | lane |
  |---|---|---|
  | filter (`abc`) | 7 | 0 |
  | anchored (`^abc`) | 8 | 0 |
  | rev-end tie (`(?:\s+\|x\s*?)$`) | 8 | 0 |
  | compound (`^\s+\|\s+$`) | 6 | 0 |
  | VM default (`a(b\|c)+d`) | 4 | 0 |
  | VM FORWARD (`a(?C14)b`) | 7 | 0 |
  | utf8 (`-e utf8 abc`) | 5 | 0 |

  These are the card's seven witnesses (below).
- No answer moves, and the change is scaffolding only: see Validation.
- abi 114 -> 115, with the whole ritual.

## Build

Twenty-five file-level emitter and reader edits plus the
abi/spec/docs files. Five commits:

| commit | content |
|---|---|
| d66ec7d84 | WIP emitter |
| 8045606e2 | abi, readers, mech, S4453, card |
| eae3b37cd | (B) self-pin |
| dc13b7513 | emit_sweep `--twin-normalize` |
| 758062307 | docs |
| c01bf02fe | the test-codegen readers, S05, the emit_sweep composition/prefix fix |

THE RULE'S INPUT: whether an entry is twinned is read off the derived edges of
the LIVE entry set (`entries.c` `entry_twins`: any live `f != MAIN` with
`er[f][t]`, `t != f`), not off shape rows. A request's own closure therefore
decides it. One consequence: keeping `search` alone in a compound request
leaves it untwinned (nothing calls it). MAIN is excluded as a caller: `main`
still calls the exported `<p>_search`, since `--emit-main` builds an
executable, not a shared object.

EMITTER SITES (the design's ten by grep, rev-end's two lines separately; all
now go through the accessor):

1. emit_comb.c `fwd_in`: the `_in` head, its INERT `return` and its CALLER
   `if (!buffers) return`.
2. emit_comb.c `fwd_own`: the fwd/tiered/plain heads and the `_in`
   prototype/call.
3. emit_comb.c `emit_match_def` and `emit_match_caps_def` (the
   `rx_len = <match>(ctx)` call).
4. emit_comb.c `emit_nomatch_match_def` and `emit_anchored_match_caps_def`.
5. emit_comb.c `pcrec_emit_entry`: the new forwarder (`emit_forwarder`)
   after an EXPORTED and twinned entry's body.
6. emit_dfa.c `emit_search_head` and `emit_anchored_match_def`.
7. emit_dfa.c: the rev-end anchored tie, two lines
   (`revend_len = <match>(&revend_ctx)`).
8. emit_dfa.c: the twin prototypes (the ENTRY_DECL macro: an exported,
   twinned entry also declares `static <p>__<e>` in a scaffold bracket) and
   `rx_info.next`/`.next_n` (`info_entry_ref`: exported name when exported,
   per §3.8; the twin when kept).
9. emit_iter.c: the DFA step body's `<search>` call, `__one_local`'s `next`
   call and the `next` head.
10. emit_compound.c `pcrec_emit_compound_match` head; emit_vm.c the
    `var_valid` call; emit_dfa.c `valid_upto` (residual, as before).

DEVIATIONS / FINDINGS against the design text (none moved an answer):

- D1: the design's "another emitted function calls this entry" is read as
  LIVE callers. That is the only reading under which a request's `nm`
  (check_entries.py (2)) stays the plain object's restricted set without
  unused-static errors.
- D2: check_entries.py's kept-name resolver. The design said it was "right as
  written", but it resolved against the PLAIN object's locals. Under D1 a
  keep-`search` request has no internal caller, so its kept entry is
  `rx_search`, not `rx__search`. It is re-aimed to read the request's own
  text.
- D3: compound parts. The shell names a part's entries by their public name
  (`<p>__<role>_search`), so a part that KEEPS an entry its own entries call
  would leave the shell calling a name that no longer exists. That reader is
  missing from the design. `pcrec_entry_shape` refuses the combination as an
  internal error: "a compound part keeps an entry its own entries call, which
  its shell names untwinned". No corpus or witness compile reaches it (the
  compound suite is in the queued make test).
- D4: match_api.md §1¶2 gains one clause: `<prefix>__<name>` is "the
  internal body an entry's exported symbol may forward to". It extends the
  existing reservation sentence for `<prefix>__` and makes no interposition
  promise. The design said "no new contract sentence"; this is a namespace
  fact the F-1 residual twins already relied on unstated. Strike it if the
  manager prefers.
- D5: forwarders carry no trailing blank line (F-1's style).
- D6 (a finding, left as is): on the VM FORWARD/SHARED rungs, `fwd_own`
  writes a prototype of the `_in` twin with the entry's own `in_storage`
  (empty when exported), e.g. `int rx__search_in(...);` with no `static`.
  - It is valid C: the ENTRY_DECL block's earlier
    `static int rx__search_in(...);` gives it internal linkage (C11
    6.2.2p4), and every corpus artifact builds `-Werror`.
  - Adding `static` there would put non-scaffold bytes in a mid-line spot,
    so it is not done here.
  - Fragile if a future artifact omits the ENTRY_DECL prototypes; a
    follow-up could write that word as a scaffold word.

## abi

114 -> 115 (provisional, the next number at landing). Readers found by
grepping the number (`git grep -n -E '\b114\b'` and the ABI/RX_ABI/`.abi`
forms), 10 sites in 6 files:

| file | sites |
|---|---|
| src/gen/emit_dfa.c | `PCREC_ARTIFACT_ABI` |
| tests/codegen/run_codegen_tests.sh | `ABI_EXPECT` |
| tests/mech/sabotages/S693_abi_not_bumped.sh | BEFORE 115 / AFTER 114, re-aimed |
| docs/spec/match_api.md | five sites: the `#if` guard, the `#error` text, `#define PCREC_RX_ABI_H`, the rx_info table row, "It is `115` on every artifact" |
| docs/dev/history/abi_changelog.md | the new top entry, plus the previous entry's "was `114`" |
| tests/codegen/run_recursion_identity.sh | FILEPIN: (B) self-pinned to 8045606e2, the lane's last src commit, annotated; the manager re-pins it to the landing merge; ABASEPIN 354daf172 stays |

The remaining `114` hits are dated history ("abi 114" introducing a fact),
not readers.

## Witnesses and plants

- CARD tests/codegen/card_plt_self.sh: opt-in, not in `make test` or CI.
  - It censuses the BUILT object: a `call`/`jmp` to `<sym@plt>` with `sym`
    defined by the same `.so`.
  - Population: corpus distinct blocks x {default, `--harness=product`} x
    {byte, `-e utf8`}.
  - The named floor is the seven witnesses above; each must build, define its
    twin (the reach) and read 0. `--witnesses-only` runs the floor alone.
  - FAILING DIRECTION, RUN: main's build (`PCREC=…/build/pcrec`) gives all
    seven witnesses FAIL with 7/8/8/6/4/7/5 edges.
  - The lane passes all seven. The full-corpus card run: SEE Validation.
- PLANT S4453 (S-NEW-1: `fwd_in`'s INERT arm restored to the exported name),
  SAB_SUITES `twins`.
  - HAND-MEASURED on a planted scratch copy: `run_residual_twins.sh` gives
    4 fail / 5 pass, and the card's witnesses go red (filter 7, utf8 3
    edges).
  - Its pairing reads (any global `T <p>_X` with a local `t <p>__X`) cover
    the matcher twins with no code change; its header now says so.
  - Matrix figure owed: 300-main-u3bc-mech.
- RE-ANCHORED (text moved by the accessor split, defect and detector
  unchanged, a RE-ANCHORED comment in each): S1069, S1070, S1072, S1073,
  S183 (emit_comb.c); S1304, S1306, S1314 (emit_dfa.c); S05
  (run_codegen_tests.sh's OS-0b rename sed, now `rx_\{1,2\}search`; the
  plant keeps `rx__search`, so the fixture carries two definitions). Plus
  S693 re-aimed (abi).
- Checks, all clean:
  - `python3 -I scripts/m6read_check_sab_anchors.py`: 1694 rows, 0 stale.
  - `bash tests/ci/cloud_population.sh`: green.
  - `python3 scripts/check_sab_reach_arms.py --selftest`: green.
- READERS RE-AIMED:
  - tests/compound/entry_ranks.tsv: rows `tie` -> `rx__match(` and `vm-in`
    -> `return rx__search(`, plus the header.
  - check_entry_ranks.py `entry_body`: an entry's body is read in its twin
    when it has one.
  - check_entries.py (D2).
  - run_codegen_tests.sh S-FB5: `if (!buffers) return rx__search(...)`.
  - run_rev_end.sh:70: `revend_len = rx__match(...)`.
  - run_codegen_tests.sh, found red by the suite run (the design's grep did
    not reach them: they read DEFINITION heads, not calls):
    - `body()`: the engine body is the twin's where one is defined (one
      reader feeding about a dozen checks: skip states, M2.7, M2.12, OS-0b
      and others);
    - OS-1's entry-head grep;
    - OS-0b's rename sed;
    - K24's clone grep (`rx__?search.part`);
    - KRESET rule 3b's `rx_match` extraction and its `rx_search(` call grep;
    - `residual_names` (an `rx__` twin is never exported).
    - Result: 363 pass / 0 fail.
  - The design's grep also named run_encoding_checks.sh:523-534 and
    run_shell_checks.sh:54 as expected-unchanged: SEE Validation.

## Validation

- `make strict`: clean (`-Werror -Wshadow`, kit target table).
- PLT measurement, a report and not a gate:
  - Method: `perf stat -e instructions:u,cycles:u`, `taskset -c 5`,
    `nice -n 19`, under watchdog.
  - Cells: the lka `--harness=product` artifacts in whole-subject form, the
    bench shim built as a `-fPIC .so`, u3slow's drvso `match x20000` over
    the 42 syntax subjects, 3 reps each.
  - The box was busy (another lane's make test), so cycles are noisy;
    instruction counts are exact and repeatable to within 10.

  | cell | instr today | instr twin | ratio | artifact PLT edges |
  |---|---|---|---|---|
  | lka-pos | 74,370,452 | 60,089,094 | x0.808 | 7 -> 0 |
  | lka-neg | 106,891,210 | 101,049,868 | x0.945 | 7 -> 0 |
  | lka-nonatomic | 106,910,505 | 101,069,174 | x0.945 | 7 -> 0 |

  - The `.so` keeps 6 PLT calls, all from the shim's own
    `pb_search`/`pb_search_in`/`pb_match_caps`/`pb_match_caps_in` into the
    exported entries. That is an external caller: out of the artifact and
    the rule.
  - STATIC ARM (the design's "read once" record): `-O2`, non-PIC, a driver
    calling `rx_search` 1e6 times on `abc`. 77.0 -> 78.0 instructions per
    call. The exported `rx_search` is now `endbr64; jmp rx__search`: the
    one direct jump the design accepted.
- Queued under boxlock (results below): `make -k strict test-codegen
  test-registry test-rxtsource test-compound test-findall`, and the full
  emit_sweep against `--ref 83a7ffa70 --twin-normalize`.

SUITES (boxlock, `make -k strict test-codegen test-registry test-rxtsource
test-compound test-findall`):

- First run: test-codegen RED. Only `run_codegen_tests.sh` failed (the 21
  other codegen scripts passed), on the definition-head readers listed
  under "Witnesses and plants".
- After their re-aim plus the S05 re-anchor, `run_codegen_tests.sh` alone:
  363 pass / 0 fail.
- test-registry, test-rxtsource, test-compound and test-findall: green
  (make printed no Error for them).
- `make strict`: green.
- The whole test-codegen section was NOT rerun after the fix; the queued
  make test runs it.

EMIT_SWEEP (`--ref 83a7ffa70 --twin-normalize`, full corpus, all streams):

| stream | population | reach | movers | twins |
|---|---|---|---|---|
| c-default | 7964 | 7294 | 0 | 7294 |
| c-vm | 7964 | 7294 | 0 | 7294 |
| composition | 479 files | 90 artifacts | 0 | 90 |

- Every other stream is byte-identical with 0 movers: emit-ir-vm,
  facts, the four emit-ir-auto arms, stderr, and dumps.
- So the change is uniform: every artifact moves, and moves only by the
  twin/forwarder/abi shape.
- The first full run read composition movers=90: the normalizer was not yet
  applied to that stream, and it assumed an underscore-free prefix
  (`log_base`). Both were fixed (c01bf02fe), and the composition stream was
  rerun alone: rc=0.
- ANSWER IDENTITY: the emitted programs, tables, selections, IR listings
  and facts are identical, so answers cannot move by construction. The
  answer suites (corpus vs libpcre2, forced VM, default) run in the queued
  make test.

## STATE AT HANDOFF

- Branch lane/u3bc, tip: the commit carrying this report (see the handback
  message).
- Rulings file `u3bc_rulings.md`: empty at every read; last ruling: none
  (no R-n).
- Owed keys: 200-main-u3bc-test; 300-main-u3bc-mech.
- QUEUED (scripts/boxqueue, both `not-before 2026-12-10T01:00`, the owner's
  20:00-01:00 hold):
  - `200-main-u3bc-test`: make test, est 2700 s.
  - `300-main-u3bc-mech`: S4453 S05 S1069 S1070 S1072 S1073 S1304 S1306
    S1314 S183 S693; `--ready` after main-u3bc-test.
- Not done:
  - The full opt-in card run over the corpus (`card_plt_self.sh` without
    `--witnesses-only`, ~7,300 blocks x 4 arms). It is a box run and was
    not started before the hold.
  - `make test-axes`.
  - The manager's FILEPIN re-pin at landing.
- For the manager: D1-D6 above, especially D2 (check_entries resolver), D3
  (compound part keep refusal), D4 (the one spec clause) and D6 (the `_in`
  prototype).
