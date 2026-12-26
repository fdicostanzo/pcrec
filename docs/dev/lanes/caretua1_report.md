# caretua1: the bound of the one-pass `^` search (unit U-A1, 2026-12-25, opus)

## Summary

- Built as `docs/design/caret_scan_design.md` states it ("The table", "The bound", "The units of the feature"). Every pattern keeps the scan it had: the row `ordinary` is denied.
- First commit (r380 F3, F4): the table's rows get one input record, `PcrecScanAsk` (tree, `Ctx`, what the NFA or the tree holds), and "every way passes a start anchor" is held to the attempt machine built, on every compile.
- `src/opt/scan_choice.c`: the rows `gstart`, `pinned`, `one-byte-before`, `ordinary` (denied) and `denied`; `pcrec_scan_choice_bound` asks the same rows of the tree at the head of `pcrec_select_engine`; its three readers ask `pcrec_scan_may_attempt`; the driver's fork compares the two answers. `bot_outside_looks` is deleted.
- `src/facts/startanch.c`: the one walk also collects which characters can stand before a start (`pcrec_start_one_byte_before`).
- `--harness=scan-choice` prints both rows. New check `[facts-scan]` (19 patterns, two messages), sabotage S5520 to S5530.
- **No bound too small was found**, no internal error, no moved C text over 1,499 generated patterns by five settings. The corpus and a larger generated set are queued: see "State at handoff".

**The one visible change.** Where a `^` or `\G` stands only in a group that is called from outside its lookaround, selection now knows the search is the attempt scan, and names the look-behind that scan cannot host. `(?<=bb)c(?1)(?=(^a|b)c)`, `--no-captures`: "`(?<=...)` at 0", before "`(?=...)` at 12", in `<PREFIX>_ENGINE_WHY`, `engine_why` and the refusal of `--engine=dfa`. Engine, exit code and all other text are equal, so no answer can differ. 7 of the 7,495 generated compiles, by 4 patterns (`docs/dev/lanes/caretua1_evidence/bound.py` counts them as `named`). This is the bound seeing what `bot_outside_looks` missed; the design's as-built note has it.

## Decisions

- **`pinned` has the look-behind conjunct for every pattern**, as the design's table and text put it. The design's trial had it only where one attempt is asked: it read `^\w+(?<=ab)c` as `pinned`, this build as `ordinary`. No effect while `ordinary` is denied. U-A3 has to look: such a pattern would move.
- **`one-byte-before` is exactly one byte value** over all ways in; none at all is "no". A linked call's body is not read, the same rule as RM-3's walk, so such a pattern reads `ordinary`.
- **The forecast is compared twice:** the rows wanted, and the rows taken after the denial. With `ordinary` denied the second comparison alone could not see a wrong forecast among the anchored rows.
- **The bound enters the left operand of `&`**, since the NFA carries it. `src/opt/span.c` settles or refuses every anchor there today and refuses calls into `&`, so I found no pattern that shows it, and there is no sabotage row for it.
- **The recursion ends by a work list**: each called group is entered once a walk, by call-graph index, not by nesting.
- `cli/CLAUDE.md` was at its size limit: the detail of `span-head=N` moved to `cli/NOTES.md`.
- Three sabotage rows were re-anchored on moved text, intent unchanged: S1188, S4530, S5481 (and S5475 in the first commit). `SA_MULTI` joined the non-limit allowlist of `tests/registry/limits_check.sh`.

## Checks run

| check | result |
|---|---|
| `make`, `make strict` | green |
| `tests/codegen/run_facts_checks.sh` | green, `[facts-scan]` in it |
| S5520 to S5530, planted one at a time (`caretua1_evidence/plants.sh`) | each red in `[facts-scan]`, the unplanted tree green. S5527 was NOT seen at first: its witness never reached the code. A 19th pattern does, `(?:^\|(?<![\x00-\x7f]))[a-c]+\d` in utf8 |
| job `190-caretua1-gen1`: 1,499 generated patterns; byte, utf8, `--no-captures`, `--engine=dfa` in byte, `--engine=vm` in utf8 | green: 0 moved, 7 named (above), 0 bounds too small |
| in the same job, libpcre2 on every pattern whose row is `pinned` or `one-byte-before`, 60 subjects from every start | 0 false rows (39 and 59 patterns in byte; 44 of the 59 had a match past offset 0) |
| `limits_check.sh`, lever fence, `harness_levers_check`, `start_readers_check`, `flag_access_check`, CLAUDE.md sizes | green |
| sabotage anchors, field validation of the rows, reach arms, cloud population (reweighted) | green |

The forecast was wrong in the allowed direction 26 times of 1,159 in byte: an anchor in an item the machine leaves out.

## State at handoff

Built, committed, not merged. Last ruling applied: none (the rulings file holds no entry). Branch off lane/caretua2fix aac7212a6, which lands first.

**Queued, verdicts not read** (binaries built from the unit's source; later commits change comments in `src/` only). Neither starts between 00:00 and 02:50.

| job | what it answers |
|---|---|
| `192-caretua1-corpus` | the bar: 6,767 corpus and realistic patterns, byte and utf8 by default, `--engine=dfa`, `--engine=vm`, `--no-captures`, and the listings `--emit-facts`, `--emit-ir` in byte. The last line must read `0 moved, 0 too small, 0 false rows` |
| `193-caretua1-gen2` | the same questions over 12,000 generated patterns, six settings |

A `named` count above 0 is the change described above; the lines are in `/var/tmp/pcrec-pcrec/scratch/caretua1/corpus.tsv` and `g2.tsv`. Anything else in them is this unit's to explain.

**Owed by main:** the sections, sanitizers and identity gate in the cloud; one `mechrows` run of S5520 to S5530 with S1188, S4530, S5475 and S5481 at the final commit; the code critic round. `tests/ci/cloud_mech_shards.tsv` is generated: run `make cloud-reweight KIND=mech` again after another lane's rows land.

## Corrections of r383 (lane caretua1fix, 2026-12-25, sonnet)

This section replaces what "Decisions" and "State at handoff" above say about `pinned`, S5522 and jobs 192 and 193.

- **F1.** `sc_pinned` asks no look-behind conjunct. The design's text, its as-built note, the [facts-scan] row and S5522 (renamed `S5522_pinned_leaves_out_a_long_look_behind.sh`, plants the conjunct back) follow; S5521 is re-anchored.
- **F3.** [facts-scan] holds 21 patterns. S5531 (`n == 1` to `n >= 1`, witness `(?:^|(?<=[ab]))x`) and S5532 (the long-member line dropped, witness `(?:^|(?<=[a\x{e9}]))x` in utf8). Mech shards reweighted.
- **F2** is a condition in the design's U-A3 row. **F4** is one sentence in the as-built note.

The rows (forecast and table agree; byte, `--features all`; the C is equal before and after for all three):

| pattern | before | after | engine, scan |
|---|---|---|---|
| `^\w+(?<=ab)c` | `ordinary` | `pinned` | vm, attempt |
| `^(?<=a)b` | `pinned` | `pinned` | dfa, empty |
| `(?:^\|(?<=a))b` | `one-byte-before` (part `f`: `pinned`) | the same | dfa, attempt |

Checked in the foreground: `make` with no warning, mech sabotage anchors, reach arms, cloud population.

Queued through the box queue (binaries of commit 29c34e0cb in `scratch/caretua1fix/new2`; none starts between 00:00 and 02:50):

| job | what it answers | last line wanted |
|---|---|---|
| `194-caretua1fix-pinned` | libpcre2 over 6,000 new generated patterns, byte and utf8 | `0 moved, 0 too small, 0 false rows` |
| `195-caretua1fix-plants` | in a borrowed copy: `make strict`, the facts checks, then S5520 to S5532 planted one at a time | `STRICT rc=0`, `FACTS rc=0`, each plant 1 or more failed, `none` 0 failed |
| `196-caretua1fix-corpus` | the bar (old job 192) | `0 moved, 0 too small, 0 false rows` |
| `197-caretua1fix-gen2` | the 12,000 generated patterns (old job 193) | the same |

Outputs are in `/var/tmp/pcrec-pcrec/scratch/caretua1fix/` (`g6.tsv`, `corpus.tsv`, `g2.tsv`); logs are the queue's.
The mechrows run owed by main now also takes S5531, S5532 and the renamed S5522.

- **S5532 deleted (lane caretua1w): the long-member line is reached but decides nothing.** A member above the one-byte limit stands only on `\b`/`\B` over the Unicode word set, where the next statement adds the same bit (lookaround nodes are byte-expressible by `t3_ctx_applies`, `(?m)` holds the newline); the line stays as a guard, said at the line.
- Sweep (`caretua1_evidence/s5532_sweep.py` + `s5532_trace.diff`): 1500 utf8 patterns, line reached with `out` set in 198 (all refused compiles), never with `out` clear; with and without the line 0 differences in exit, forecast, table or walk result (321 patterns read one byte).
- The line decides once such a set can stand on a row with no `out` cell, e.g. if `ctx-node` drops its byte-expressible conjunct: that unit owes the row then. `[facts-scan]`'s `[a\x{e9}]` witness stays; it reads `ordinary` because the node is a lookaround.
- Checked: population, reach arms, anchors green; shards reweighted. S5531 through the matrix runner: job `198-caretua1w-s5531`. `src/` moved by this comment only; `build/` untouched.
