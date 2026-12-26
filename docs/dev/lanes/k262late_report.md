# k262late: a search asks before it gives up (K262, 2026-12-25, opus)

## Summary

- **K262 is cured at the give-up.** Where a search would return a give-up it first asks whether the text, from that attempt on, lacks a byte or the run every match contains. If so the answer is no match. `^(?=([a-z]+)+@)a(?=(@))` on 30 `a`s: -2 before, 0 now.
- **Searches that end normally run nothing new; their cost moves with code generation.** The lane's 322 priced cells (36 patterns, 4 K and 64 K): none over +0.5 %, a few 1 to 2 % cheaper. Review r384 B measured more shapes (43, 2,236 cells): mean -0.7 % (64 K cells -0.3 %), 189 cells of 18 shapes over +0.5 %, worst 64 K cell +2.5 % (+5.0 % on one other text), worst short call 46 -> 62 instructions. The form stays.
- **The test in front keeps main's text.** No rule about when it is emitted moved.
- **It cures the answer, not the time.** The witness still spends its whole step budget first: 1.6 s on 30 `a`s, as before, then says no match. A test in front would say it at once, at the price the earlier rounds measured. This is main's trade, stated here because the answer alone hides it.
- One file of `src/` moves: src/gen/emit_vm.c.

## The design (step 1)

**Which exits return a give-up.** The attempt function returns the code; its one caller for a search is the loop of the search body. That body is `<p>_search_run` or `<p>__find`, and it serves `_search`, `_search_in`, the deep tier, each step of `_next` and `_next_n`, and the hybrid. A called group, a lookaround and a callout's callee all return their code through the attempt. A DFA artifact, and a compound part (always a DFA), cannot give up. So one place serves every search. The anchored entries (`_match`, `_match_caps`, their `_in` forms) and `_next`'s step after an empty match have their own call. They never had the test in front and are left alone: asking there would put a compare on short calls.

**From where, and why it proves no match.** From the start of the attempt that gave up.
- Every start before it was tried and failed, or was passed over by a scan that proves no match begins there.
- A match from it or from any later start lies in the rest of the text, with every byte it consumes. So the absence settles this start and all those not yet tried.
- `\K` moves the reported start, not the attempt's. `\G` has one start. `startoffset` and a floor in front only raise the start.
- The needed set holds consumed bytes only, never a lookaround's. The needed run may begin in a lookbehind, a known number of bytes before the match, so its search begins that far back.

**What the caller sees.** 0, an ordinary no match, captures untouched. A code below the floor (internal error, refusal) comes back unasked.

**What is stated.** Every byte of the needed set, and the needed run whole. The fact itself stores at most 32 positions and one run; that cut is upstream (src/facts/req.c) and stays.

**Who needs it.** `vm_asks_absence`: an attempt can return a give-up (it pushes a frame, writes the trail, charges work, or calls a callout) and there is a needed byte or run. Every other artifact keeps its text.

**The small first tier.** Its "out of frames" is not final: the full tier runs next. It is not asked, or a search that ends normally would pay a read. The tier is recognised by its two capacities.

**A low budget set on purpose.** The caller sees no match in place of the code where the text proves it, and pays up to two more linear reads (the needed bytes, the run). The spec says so (limits.md 2¶2).

## Decisions

- **The spelling of the loop's exit was measured.** The first form jumped to a label behind the function's `return 1;`. It cost `(\w+) \1` +1.7 % and `(\w+)@\1` +2.0 %: only the exit line differed, so register allocation in the inlined loop is the likely cause, though I did not trace it in the assembly. The form built ends the loop at any answer but "no match here" (`if (result != -1) break;`) and looks at the code after it; both patterns are back at main's figure.
- **The run is tested in one pass, one bit a position.** The plain nested loop cost a 64 K give-up 2.95 times main's; this form 1.50 times.
- **Not a memfn site.** There is no method to choose: the text runs at most once a call, after a budget is spent.
- **No `abi` step** (D207: program text only). Identity gate (A) and (B) pinned to 1e92842cf, the last src commit; main re-pins at landing.
- **No stamp.** A stamp would move every VM artifact.
- **Three flags take the needed byte or run away, so under them the give-up stands.** 140 cases of the new file are one-sided there. They are listed exactly in tests/axes/giveup1_k262.tsv.
- **S1655 is re-anchored** to the loop's reset line; its plant is the same.

**What remains, each a give-up as before:**
- a byte only a lookahead needs ([REQ-LOOKAHEAD-BYTE]);
- a needed run past its 32nd position, or a second run;
- the anchored entries, and `_next`'s step after an empty match;
- an `_in` caller whose two capacities equal the small tier's, on FRAMES.

**Proposed sentence for D236** (main's to amend): "The accepted cost did not land: K262 is cured at the give-up (lane k262late), so a program that moves the start up pays no read; what it pays is up to two more linear reads on a call that has already spent its budget."

## Checks run

| check | result |
|---|---|
| make strict | clean |
| k262_needed_proof.rxt | 1,559 pass; on main's compiler 56 of the cases fail |
| run_prechecks.sh | 430 pass, with the new section 5.13 |
| run_codegen_tests.sh | one red, repaired (see State); the whole script is not re-run since |
| price, 36 patterns, 322 cells | no normal search over +0.5 %; answers equal but for cured give-ups |
| the give-up's own extra cost | frames give-up on 64 K: +50 % (1.34 to 2.01 million instructions); step give-up at the default budget: 1.58 s against 1.59 s, within noise |
| patterns of r377, r379, r381 and 15 everyday ones, every start, against libpcre2 | WRONG 0, NEW 0, ABSENT 0; 66 cured, 16 left (the text holds what is needed) |
| small sweeps on the first form (150 patterns; 80 long; 80 with a work budget) | WRONG, NEW, ABSENT-new, REFUSED-new 0; the work one cured nothing, so it proves nothing: job 226 runs 10,000 |
| movers, 614 corpus patterns | 159 byte and 164 utf8 move, about 380 bytes each, and only by the new text; every artifact that needs the question has it |
| gcc -O3, -Os, clang -O2, `-Wall -Wextra -Werror` | clean, 5 option sets, 4 patterns |
| axis `--engine=dfa` on the new file | 0 undocumented refusals |
| axes `-fno-req-byte`, `-fno-req-run` on the new file | 0 unlisted give-ups |

"ABSENT" is the brief's ABSENT-left: a give-up where the text from the call's start on lacks the stamped byte or run.

## State at handoff

**What the change hid, found by re-running older rows.** Some tests and sabotage rows showed a defect by the give-up it caused. The question now answers those, so the detector went blind. The checks that hold a test's text still see their plants.
- S1104 came out undetected. S316 has the same weakness, by reading. Both now take the test in front and the question away together; both detected.
- The reseed budget arm of run_codegen_tests.sh went red: its control no longer gave up. Both arms now deny the needed byte, as the VM tests already do, and give the expected answers (run by hand).
- S5513 was undetected at first (its witness also writes a slot); it has a new witness and is detected.
- There may be more in suites not run here. I read the other budgeted checks: most deny the needed byte already or use a text that holds it.

**Rows:** S5505 to S5514 detected; S1655, S274, S276, S277, S278, S316, S317, S446, S566, S1103, S1104, S1658 detected. S452 is not measured (the codegen red above); it is in job 208. S5505 and the first job ran before the last test-only commits.

**Clean:** strict, the anchor check, pins (start-set manifests, the kit's census, the corpus counts; nothing lost).

**Owed, all queued on the box, none seen green:**

| job (`-k262late-`) | what | when |
|---|---|---|
| 207 rows3 | ten more rows that lean on budgets | running |
| 208 rows4 | S370, S371, S372, S452 | before 00:15 or from 02:50 |
| 201 movers | whole corpus, byte and utf8: gates REFUSED, OTHER, MISSED | the same |
| 202 suites | vm, mrl, findings, callouts, framebuffer, findall | the same |
| 205 axesfile | every axis on the new file; reads unlisted give-ups, not the corpus floors | from 02:50 |
| 210 codegen, 211 sections, 212 identity, 213 san | the gates | from 02:50 |
| 221 to 224 sweep, 225 long, 226 work | 110,000 patterns in four parts, 5,000 long, 10,000 with a work budget | from 02:50 |

The jobs run the worktree as it stands, so it must stay in place until they end. Cloud runs are main's: the full sabotage matrix is the one that would find another blinded row. Rulings file: no entry.

## Merged with main (lane landk262, 2026-12-25/26, sonnet)

`git merge main` is 3d5689fe4. Conflicts were in generated pins and in the identity gate's two pin lines only. No hand-written change in src/.

Pins re-made on the merged tree (queue job landk262-pins, green, one CPU at nice 19): regen_pins.py for rxtsource, startset and d3 (lost=0, problems=0 in each), then `cloud_reweight.sh mech`, then `make strict` (clean).

| pin | moved (main to merged) | why |
|---|---|---|
| CENSUS_FILES, RUNSH_FILES | +1 | k262_needed_proof.rxt |
| CENSUS_BLOCKS, RUNSH_BLOCKS | +122 | its blocks |
| CENSUS_LINES, RUNSH_LINES, C3_SKIP, C3_SKIP_PCRE2ONLY | +1,559 | its cases, all libpcre2-only |
| manifest_s2_vm_forced | +108 rows | its patterns; none gone |
| d3 compiles | +120 per cell | its patterns, none failing |
| d3 census, records | +26/+35/+26/+35 and +30/+51/+30/+51 | the same patterns |
| mech shard table | +10 ids, reshuffled | S5505 to S5514, no measured time yet |

K263's share (in d3: compiles +79, no census member or record moved) came in from main; the d3_floor.tsv hand notes now say both.

Identity gate: FILEPIN and ABASEPIN are 3d5689fe4. The gate itself was not run here (job 212 is queued from the k262late tree, which holds the older pins).

Not moved: the literals of run_expansion_diff.sh (its population is tests/assertions/, equal to main's), of run_lookaround_diff.sh §4 (named files, not the new one) and tests/lib/populations.tsv (no file added to a counted walk). Neither driver was run.

Short checks: cloud_population.sh, m6read_check_sab_anchors.py and check_sab_reach_arms.py --selftest pass.

## Repairs of r384 (lane k262one, 2026-12-26, sonnet)

**A, one read for the needed bytes.** With two or more needed bytes the question marks the bytes of `[from, n)` once, then looks at each needed one. A single needed byte keeps the search that stops at its first occurrence. The run's test is unchanged. Instructions of one call that ends in the give-up (`--step-budget=100`, gcc -O2, callgrind, `rx_search` only; before = 239574fce):

| needed bytes | 4 K: before, after | 64 K: before, after |
|---|---|---|
| 1, `^(?=([a-z]+)+\n)[^z]*A` | 95,421 / 95,421 | 1,385,661 / 1,385,661 |
| 2 | 164,686 / 140,443 | 2,437,966 / 2,045,083 |
| 5 | 275,404 / 156,780 | 4,146,124 / 2,245,740 |
| 47 | 1,497,146 / 181,963 | 23,185,466 / 2,025,163 |
| 47, the `--engine=vm` form | 1,475,662 / 160,479 | 22,772,302 / 1,611,999 |
| one byte absent (`^([a-z]+)+@(?=(#))`, answer 0) | 32,862 / 32,862 | 524,382 / 524,382 |

(The `--engine=vm` rows at 1, 2, 5 bytes move the same way.) **A search that ends normally costs what it did:** for the 37 rows of the lane's price list, gcc -O2 assembly of every function but `rx__gave_up` is identical before and after (25 rows emit identical C, 12 differ in that function alone). limits.md 2¶2 and 1¶2 say it (A, E).

**C.** S5512 now calls the question in the loop and discards the answer: the new file passes whole (1,564) and [5.13] reads the shape red.

**S5508 re-aimed:** its witness has two needed bytes, so it plants the one-pass line.

**S5509** has a second case of another shape, `(?<=Qj)([a-z]{1,2})+(?<=(x)yz)` (libpcre2 with a raised limit matches the long text). Under the plant both `gu` lines fail.

**D.** Four allowances of run_axes.sh that no longer happen are removed: `(a|aa|b)+cxyz` (handoff_vm.rxt:490) under `-fno-req-handoff` and `-fno-req-run`, nullable_anch.rxt:48 under `-fno-prefilter` and `--engine=vm` (each replayed by the harness). S3075's header no longer names the corpus cell as a detector.

**Pins** (queue job 100-k262one-pins): regen_pins.py, lost=0, problems=0 (rxtsource, startset, d3; the d3_floor hand notes re-read). Identity gate FILEPIN and ABASEPIN are 1a4c6cad0; the gate is not run.

**Twin pins (R-1).** tests/core/run_core_tests.sh's four hashes are re-pinned. Each artifact with the question's three pieces cut out (movers.py's FN, EXIT, LOOP, the five exit lines of main's compiler put back) hashes to the old pin: `(?<=ab)c` bf19d8d98b019cff -> b827f00d0e8953d9, `(?<=a|bc)c` 12e17a8242c20526 -> 9222873e627f508e. A grep of tests/ for other 16- and 64-digit hashes found no other pin of a VM artifact (memfn's arm pins render fixtures, not artifacts); the suite itself is not run.

**Owed, queued from 02:50 on this tree, none seen:** 221-k262one-rows (S5505 to S5514, S1104, S316, S1655, S3075) and 222 to 225-k262one-sweep1 to 4 (110,000 patterns against main's compiler, scratch/k262one/sweepN). `make strict` is job 101-k262one-strict.

## The K100 witness (lane k262w, 2026-12-26, sonnet)

**No legal pattern loses a form at the shipped caps: 0 differences.** The witness had only fallen off its edge; no `src/` change.

**What the compile did, lowsize limits, `(?>a){8,30}?c`.** K262's give-up text is written as scaffolding, which the code cap does not count, and it replaces a five-line return chain that the cap did count. So counted code fell about 300 bytes (the exact-prefilter attempt: main 35737, tip 35431) while total bytes rose about 600.

| | first attempt | second (count-collapsed prefilter) | ships |
|---|---|---|---|
| main | 35737 > 30000 | 33315 > 30000, `drop-prefilter` | VM, no prefilter, K=8 |
| tip | 35431 > 30000 | K=8 over, fits at K=1 (`cap-rescue`) | hybrid, collapsed prefilter, K=1 |

The tip's form is the better one. The restart still happens, but it is recorded in `VM_PREFILTER_LANG_WHY`, so `VM_PREFILTER_WHY` read empty.

**Corpus, main against tip** (`k262late_evidence/forms.py`; all `RX_*` defines and acceptance; 6827 patterns, byte and utf8). Built from `main`'s tree and this branch.
- Shipped caps: no difference in any define, and the same refusals (582 byte, 508 utf8).
- Lowsize set: 169 differ, none for the worse (no new refusal, no prefilter lost, no `exact` turned `collapsed`, no unroll K or handoff lost without a prefilter gained). 50 newly accepted, 82 gain the prefilter, 10 an exact one instead of a collapsed one, 10 a larger K, 17 other (handoff kept, no retry).

**The new witness, `(?>a){3,30}?cccc`.** Counted bytes against the 30000 limit: hybrid 32917, collapsed 31469 (`drop-prefilter` restarts), and the no-prefilter attempt at K=8 is at most 27300. The nearest edge is 1469 bytes away.

**Checks, on 1356c0c08.** `run_size_term.sh` 122/0 (all [K100] lines pass), `run_fallback_table.sh` 216/0, `run_anchored_match.sh` 24/0, `run_rev_end.sh` 35/0, prefilter 52/0, island 46/0, compound shell 32/0, partlayout 49/0, core 64/0, vm 62/0. S696 by the matrix: DETECTED (sizeterm 1 fail / 121 pass).

**Owed:** job `230-k262w-resource` (`tests/resource`), queued behind the k262one jobs; a 120 s foreground run was cut at 174 PASS, 0 FAIL. Log: `worktrees/.boxqueue/*/*230-k262w-resource*/job.log`. This commit does not change what it reads.

## Axes (lane k262x, 2026-12-26, sonnet)

Cloud axes run 51901369056 at 239574fce. Red cell classes, and why each is right. No `src/` change.

**The arm takes away what the search asks for.** On `^(?=([a-z]+)+@)a(?=(@))` (`--emit-facts`): the default has `req_set` 97 and `req_whole_run` `6140` (`a@`); `-fno-req-handoff`, `restore=look` and `restore=zero` keep 97 and state no run, so the `@` is never asked for. `restore=rep`: on `([a-z]+)+[0-9]{3}(?=(\d))` the run `[61-7a][30-39]{4}` becomes none. For every one-sided case of the four (59, 64, 64, 9) the arm's `req_set`/`req_whole_run` differ from the default's, and some suffix of the subject lacks a default fact while holding the arm's facts. No case gives up under an arm that leaves the facts alone.

| arm | one-sided on k262_needed_proof.rxt |
|---|---|
| `-fno-req-handoff` (shard 5; tuning.md §2.41¶9 says the flag narrows the run) | 59 |
| `restore=look` (shard 10) | 64 |
| `restore=zero` (shard 14) | 64 |
| `restore=rep` (shard 15) | 9 |
| `restore=empty`, `restore=tie`, `restore=alt` | 0 (clean) |

All four lists are added to `giveup1_k262.tsv` (now 336 exact cases).

**`-fno-cls-kit`** (shard 5): tests/utf8/wide_share.rxt, 12 cases in three blocks, `\p{L}\P{L}\p{L}` (auto and `engine vm`, about 601 K bytes) and `(*UCP)\w\d\w\D` under `engine vm` (522 K), over the 500,000 limit because the flag writes the class as a byte alternation; main the same. Two more documented substrings (the figures' first three digits). Floor 16 -> 28 (the two named files, measured 28 here); the whole corpus is 39 by the run's 27 listed plus these 12.

**Spec, for the manager (not changed here):** tuning.md §2.41¶9 says the flag is "give-up-preserving on every route with a DFA scan". Since K262 it is not: the 59 cases are VM hybrids, and the narrowed run changes what the give-up question can prove.

**Run here** on the three files (k262_needed_proof, tune_return, wide_share), `AXES=` the four arms above plus `-fno-cls-kit`, `-fno-req-byte`, `-fno-req-run`, `-fno-req-run-fold`: all green, 0 unallowed, 0 undocumented. `giveup1_key_check.sh` 11/0. Shards 4 and 12 of the cloud run ended green: the reds are shards 5, 10, 14 and 15 only.
