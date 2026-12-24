# r347: sizereturn2-code (code round, one critic, re-check of r341's fix-up)

SUBJECT 44aae91f7 (lane/sizereturn2). BASE ba140758c (merge base with main). One critic, every lens, nobody launched. Evidence: `kit/` (generators,
plants) and `tmp/` (their output) beside this file. "Low build" = both trees rebuilt with caps 130,000 / 65,000 so that small patterns meet them.

## Verdict
**K244's promise now holds: no blocker, may land after F1 to F3 (text and test rows, no code change).** 626 generated cells near the limits at five
positions: 0 uneven, where BASE split 87. The one split I could build by hand is the few-bytes band the spec already admits, but the spec's figure
for it (11 bytes) is wrong: it reaches 21. Landing: main c7e3de20b conflicts in cloud_mech_shards.tsv and decisions_owners.tsv, both generated.

| id | status | how checked |
|---|---|---|
| F1 promise | FIXED | r341's 72- and 86-class rows and my own families ship at all five positions; residue is F1 below |
| F2 rows for it | FIXED | rows `letters(72)`, `letters(86)`, `steps(47)` and two stepped many-class shapes |
| F3 three plants | FIXED | S5345, S5346, S5347 exist, each `SAB_BEFORE` matches once (matrix not run); the same gap at one more entry is F3 below |
| F4 "four before it" | FIXED | the text now names the two values that outrank it |
| F5 two readers | FIXED | census text, match_api 3.2 para 6, and the prefilter sweep's arm keyed on the note |
| F6, F7 | NOTED then | F6 unchanged; F7's figure restated in limits.md 8.4 para 5, and mine agree (below). The fixes broke nothing I found |

## Findings
**F1 (LOW-MEDIUM, contract) "within 11 bytes" is false; the band is 21 bytes, and `size` can be smaller than `min-size` with no rung involved.**
tuning.md 5.5 para 2 and the K244 entry count two stamps. A third moves: `<PREFIX>_UNROLL_K_WHY`. `min-size` runs the unroll ladder from 40,000 bytes of code and
`size` from 80,000, so between them one stamps `capacity-declined` and the other `default`, 10 bytes less. Witness `tmp/band.pat` (1,959 characters, `-e utf8
--features=all`, built by `kit/band4.py`: 74 classes like `[\p{Lo}\p{M}\x{2190}]`, two more, then `(?:[^x]\1){21114}`): exactly 1,000,000 bytes at `size`, refused
at the other four, `min-size` included. Shortening it one byte at a time, the positions agree again only 21 bytes lower. BASE splits there too.
PROPOSED: DOC. State the third stamp and the measured 21 (a longer value, `size-model-declined`, would give 23; I built no witness for it). Not worth a fourth run.

**F2 (MEDIUM, contract and check) "what [`size` and `speed`] build is never smaller than what `min-size` and `balanced` build" is false as written.**
`([\p{L}\x{2190}][aeiou1][^\p{Cyrillic}\x{402}][Dd][aeiou4])+`, `-e utf8`: `min-size` ships 765,234 bytes with its prefilter, `size` 62,736 and `balanced` 60,581,
because theirs did not fit and the ladder dropped it. 22 of 1,442 random patterns do this, every one `size` against `min-size`. The promise survives (a position
that fits needs no other), so the list is right and its stated reason is too wide: it holds rung for rung, not for what ships.
The check states the same thing over shipped artifacts (`NOT_LESS`, tune_refusals.py), so the first corpus pattern of this kind turns run_tune_dial.sh red with
nothing wrong. It is green today over the whole corpus (23,672 pairs) only because no corpus pattern has the shape.
PROPOSED: FIX-NOW. Say "at the same rung" in tuning.md and the test's header; have `NOT_LESS` skip a pair where either artifact reads `size-cap-retry`,
and add the pattern above as a row that must be skipped, so the skip has a witness. The 10 bytes of F1 need an allowance there too.

**F3 (LOW, check) the entry behind `--callout`, `--allow-code` and `--code-header` is not tested.** Plant COMPILEIN (`pcrec_compile_in` makes one run) leaves
tune_refusals.py, the allocation driver and the core check green, and `(?C1)` before 76 classes at `min-size` with `--callout 1:once` is refused again. It is r341
F3's DRIVER1 one entry over. PROPOSED: FIX-NOW, one row and one sabotage.

**F4 (LOW, doc) limits.md 8.5 para 8 is out of date**: a VM artifact made too large by `--tune=speed`'s entry-chain term "has no rung: it is refused". It is now
run again at `balanced`, whose term is the smaller (read, not run). PROPOSED: DOC, with F1. `--help` for `--size-cap=refuse` could name it too: NOTED.
## Plants (mine; compile.c)
| plant | red in | note |
|---|---|---|
| CODEONLY: only the total limit counts as over bytes | tune_refusals.py, 1 | |
| BROKEGOON: a run that broke does not stop the list | tune_return_nomem.c | out of memory told as "too large" |
| ORDER: the list reversed | run_fallback_table.sh, 2 | tune_refusals.py stays green: every row fits at one listed position only |
| ALWAYS: every refusal is run again | run_fallback_table.sh, 6 | tune_refusals.py stays green |
| COMPILEIN | none | F3 |
| ADVICE: no end recorded after the ladder's advice | none | I found no input it changes, node-limited patterns included |
| ASKEDTWICE: the asked position is run twice; PART: a compound's part is run again | none, but run_fallback_table.sh not run on these two | the first costs time only; no input found for the second |
Each ran tune_refusals.py, tune_return_nomem.c and the core check; all but the last pair, CODEONLY and BROKEGOON also ran run_fallback_table.sh, in a tree
without docs/, which adds 18 failures of its own; those are subtracted. On the full subject it is 191 passed, 0 failed.

## Probed and held
- **Promise:** 126 family x flag sets, 626 cells (520 low build, 106 real caps), five positions: 80 cells with a further run, 183 refused everywhere, 0 uneven.
  Also 65,000 corpus compiles (`--every 1`): 0 uneven. Under `--size-cap=refuse` the refusal set equals BASE's in the 22 cells that drew the switch.
- **Bytes:** 2,019 artifacts BASE produced, plus one position each of 1,442 small patterns: 0 changed. Refusal texts equal BASE's in every cell refused by both.
- **Three times over the limit:** `max-speed` can write 3.97 MB where `balanced` writes 0.69 MB; the early stop does not hide that. Node limit first,
  bytes second (six nested `{41}` after 40 to 84 classes): ships at the three positions I ran.
- **State:** every one of the 1,096 allocations of a three-run compile that ships, and every second one of 1,582 in a four-run compile that ends refused, failed in turn:
  all 1,887 say "out of memory", none masked, nothing leaked (live count 0), `out` empty, the next compile identical. `err` NULL works; the caller's options are
  unchanged; the analysis note prints once; `--emit-ir` equals the shipped position's. (Low build; malloc, calloc, realloc and strdup.)
- **Cost:** time follows the number of runs and is linear in pattern size: ratio 2.6 to 3.2 at `balanced` and `max-speed`, 3.4 to 4.2 at `speed`, over 5 refused
  families. Worst: 300 classes with nested repeats, 51.4 s of CPU against 15.1 s. The spec's "about three" and "about four" are right.
- **Test time:** run_tune_dial.sh 113 s of wall at PROCS=3 on a loaded box, 135 passed; section 7 uses a pool with ordered output. `--every 1`: 5.5 min at 2 jobs.
- **Not done:** mech, `make test`, ASan, answers against libpcre2 (shipped artifacts were compared with the fitting position's bytes instead), `size` in the cost run.
- **Lesson for the guide:** an order claimed between two settings must say at which rung: a fallback ladder makes the larger setting ship the smaller artifact.

## Rulings (main, 2026-12-24)
- F1 DOC, done: tuning.md 5.5 para 2 and K244 name the third stamp and 21 bytes. No fourth run.
- F2 FIXED: "at the same rung" in tuning.md, compile.c and the test; the order skips a pair with a fallback in it, allows the 10 bytes, and a row (`SKIPPED`) shows the skip.
- F3 FIXED: one row through `--callout` (76 classes, `balanced` ships), sabotage S5381.
- F4 DOC, done: limits.md 8.5 para 8.
- The plants ORDER, ALWAYS, ADVICE, ASKEDTWICE and PART: NOTED; the first two are red elsewhere, no input is known for the others.
