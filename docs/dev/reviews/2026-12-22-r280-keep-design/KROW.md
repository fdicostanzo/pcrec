# KROW findings, round keep-design (r280)

## Findings

All line numbers are in `R/tree`. My scripts are in `R/KROW/` (`deny.py`, `deny2.py`, `growth.py`, `win.py`, `plants.py`, `cnt.py`, `pred.py`, `ans.py`).

### KROW-1 The `lone-test` condition cannot be decided from the reply it names
CONFIRMED. Design + size. KEEP, "pcrec side". **Blocks the build until the text names the fact** (a text fix, but a decision).
- The text: "the kit's reply has every lead span proven and the pick still to test". Where the pick is the only stated span there is no other span to be proven. The links then look the same as for any ordinary one-byte pre-check.
- `python3 -I R/KROW/pred.py`, byte mode, three readings the coordinator built:

| pattern | strict reading (`KS`: at least one span proven) | loose reading (`KV`: all others proven, none is enough) | with an extra kit answer (`KO`) |
|---|---|---|---|
| `(?<=ab\|b)a` | handoff `"0"`: the start is handed over, not a lone test | right | right, handoff `"none"` |
| `(?<=(?:a{0,2}){0}x)y` | handoff `"0"` | right | right |
| `[ab]c?d` (not a KEEP mover) | right | **wrong**: `REQ_WHY` turns `"dominated"` and the pre-check goes | right |

- `(?<=ab\|b)a` is the design's own witness for the "context" plant, and it fails under the strict reading.
- The working form reads two more kit answers: P2's `dominated`, and "nothing implies the pick". Neither is in the links. pcrec would ask the shadow's port `mf_pres_ports` in the default build, which today is asked only in the trace build (`emit_dfa.c:12979`).
- That form is wrong under a deny, see KROW-2.
- Smallest fix: the kit carries the answer in its reply (P1 decided the pick, and P2 dropped or would drop the rest **with its deny taken into account**). `lone-test` reads that one field. Name it in "Kit side" and in the kit request.

### KROW-2 With `no-fd-pres-g1` the switch does not give today's C
CONFIRMED on the coordinator's form; it follows from KROW-1's missing fact. Size + maintenance. KEEP, "Switch" ("Denied, P1 is not asked and the C is today's exactly"). Text fix, in the same field as KROW-1.
- `deny2.py`: movers of byte, fpf and ub, each under five further denies, `KO --memfn=no-lone-byte,X` against `N --memfn=X`: **102 of 385 differ**. All 102 have `no-fd-pres-g1` in `X`; the other 231 cells, without it, all agree.
- Example `(?<=ab\|b)a`: N under `no-fd-pres-g1` gives handoff `"0"`; KO under `no-lone-byte,no-fd-pres-g1` gives `"none"`.
- Cause: `pk.dominated` stays 1 when P2 is denied (`presence.c` P2 block; the deny acts later, in the row walk). So a predicate on the pick, not on the row, fires `lone-test` with both rows off.
- With the switch alone, KO = N on all patterns I asked.
- Smallest fix: the reply field is set from the rows that decided, after their denies. Add this pair of switches to the tests.

### KROW-3 The reds table was measured on the flag prototype. The row form has other reds, and they are not listed
CONFIRMED. Maintenance. KEEP, "Reds" and "Switch". No: a text fix, but the builder will meet all of them.
- In the prototype KEEP rides on P4 (it sets `set_leads`), so `--memfn=no-pres-set-lead` also switched KEEP off. In the row form P1 tests the byte whatever P4's deny says. **P4's deny goes dead on its own pinned witnesses.**
- `deny.py`, `deny2.py`: does `--memfn=no-pres-set-lead` move the C?

| witness | N | G, the measured prototype | KO, MK: the row |
|---|---|---|---|
| `(?:user\|USER)[ \t]*=`, byte | yes | yes | **no** |
| `(?i:select)\d+x`, byte and utf8 | yes | yes | **no** |
| `(?:é.\|ü.){2,3}cat` byte and forced VM, `...(?i:cat)` utf8, `(x?)([a-z]+)+Z.@#\1` | yes | not asked | yes |

- What goes red from that, by reading: `tests/codegen/run_prechecks.sh:1708` (expects no lead under the deny); `tests/memfn/run_presence.sh` part A (one of five witnesses "moves nothing"; its floor of 4 still holds); `tests/memfn/rows.tsv:170` (row P4's witness and its deny); `tests/axes/memfn_arm.py:181` and `scripts/emit_sweep.py:603,605` (witness `(?i:select)\d+x`, floors 6 and 3).
- Also by reading, for any new row: `tests/memfn/finder_check.py:156` pins the list `PRES_ROWS`.
- Smallest fix: re-run the listed suites on a build of the row before the table is trusted, and add these lines to it now. P4's witnesses take `--memfn=no-lone-byte`, or move to `(?:é.\|ü.){2,5}((?i:cat))`.

### KROW-4 Two columns of "What moves" belong to the prototype, and the "first step" cannot read 0
CONFIRMED. Doc. KEEP, "What moves", "First step", "What each go briefing must list". No: a text fix.
- P1 asks for an OPTIONAL span. On a VM route with no DFA scan every span is REQUIRED and P0 decides it (`emit_dfa.c`, `req_pres_spans`; tuning.md §2.29¶3). So the row can move nothing there. The prototype did move the order of the tests there.
- `cnt.py`, all 6,262 corpus patterns, N against each form:

| | text | prototype `G` | row `KO` |
|---|---:|---:|---:|
| byte; ub; VM with a prefilter | 29; 25; 23 | 29; 25; 23 | 29; 25; 23 |
| utf8, no rates | 63 | 63 | **50** |
| forced VM, byte; utf8 | 7; not given | 7; 77 | **0; 0** |

- The 13 missing utf8 patterns are the 13 with "no DFA scan". On the merged tree (M to MK): byte 29, utf8 50, ub 25.
- So the first step ("compare its C with the prototype's in byte, utf8 and utf8 with (b): 0 differ") reports 13 differences in utf8 on a correct build.
- Nothing is lost: on that route every needed byte is tested today already.
- Smallest fix: 50 and 0 in the table and in the go briefing; the first step compares the patterns with a DFA scan. The utf8 price row (441 cells, x0.94) then needs its 13 patterns taken out.

### KROW-5 "The necessary run compares it exactly at some position" is not enough where only a window of the run is tested
CONFIRMED. Speed; not a regression. KEEP, "The rule". No: a text fix.
- On an OPTIONAL route a run longer than 8 positions is tested over a window of 8 (`MF_PRES_WINDOW`, `memfn/src/kit.h:376`; `finder.c`, `fd_run_modes`, P3). A byte the run holds outside that window is called implied and is tested nowhere.
- `plants.py`, utf8 without rates, `(?<=key=)[a-z]+[^#]*zbcdefghijklmnopqrs[^#]*z(?:$|^)` on `key=ab bcdefghijklmnopqrs ` repeated, no `z` in the text. Loads of one search at about 1, 2, 4 KiB: 455,223 / 1,819,989 / 7,371,793, the same on N, KO and MK. Quadratic, on a text without the needed byte: the case the section says it cures.
- With rates I found no such pattern: the pick is then the run's own scan byte unless two rates are equal.
- Smallest fix: "implied" reads the run's **verified extent**, as the coverage rule already does in `fd_pres` (`covered[]`). The run's link is decided first, so the extent is known. Or state the gap under "What it does not cure".

### KROW-6 The `pc` clause ("the test is bare") does nothing, and it breaks that table's contract
CONFIRMED by reading. Design. KEEP, "Kit side", third bullet. No: delete the clause.
- The `pc` table is asked only for a site that hands its landmark over: `kit_pres_landmark` returns -1 unless `handoff` is `MF_H_ASSIGN` (`presence.c:169-176`, `kit_pc_asks` 542). A lone test hands nothing over, so its test is bare without any change to `pc`.
- Can the clause fire elsewhere? Its condition is "the start scan stops on a byte no commoner than the pick, and the pick is the landmark". The pick is the landmark only where no run is tested, and there the same condition **is** P2's density line, so the site is already a lone test. Only `no-fd-pres-g1` can reach the clause, and there it changes today's C.
- The clause would also add rates and the proof to a table whose input is declared as the render row, the body row and the rungs, with one reason (`KIT_PCW_*`) for each way to fail. The design names no new reason; the coordinator had to borrow `RENDER`, which is false there. The independent oracle of that table (`memfn/tests/g2/pctx_oracle/`, `run_g2_pctx.sh`) would need the same rule.
- It also reads as a narrowing of the lookbehind filter's condition, which D212 (`flip-recovery-bar`) sends to the owner first. Dropping the clause removes that question.
- The need for a bare test was real for forms B and C, which kept the handoff. Form G removed it.
- The "lone test takes unit 4's context" plant then has no site. Replace it with the handoff plant, which gives the loop back (form C on `(?<=ab\|b)a`: handoff `"0"` and a loop over the hits).

### KROW-7 The plant "implied ignores the run's compared bytes" cannot be caught by its witness
CONFIRMED. Design (tests). KEEP, plants table, row 2. No: a text fix.
- `foobar(\w)\1` is a VM artifact with no DFA scan in byte, utf8 and ub (`plants.py`). Its spans are REQUIRED, P0 decides them and P1 is never asked. With the plant in, its C does not move. Its pick is also the run's own scan byte.
- A witness that reaches the site, by reading: `foo.*bar` in byte mode. The scan runs on `f`, the pick is `b`, and only the run implies `b`. Today: one search for `b`, one for `f`. With the plant a second search for `b` leads the run.
- The other four witnesses reach their site: `(?<=key=)[a-z ]*,`, `x\d*`, `(?<=ab\|b)a` and `foo\d*,` move, or stay, as the table says.

### KROW-8 The trace build's routed record will disagree on most movers
SUSPECTED: no trace build here. A trace build of the row on `foo\d*,`, reading its `MFPICK rdom` line, confirms it. Maintenance. KEEP, "The trace build's shadow ... keeps describing P2 alone". No: a text fix.
- That is true of the `dominated` record. It is not true of `rdom` (`emit_dfa.c:13042-13046`): its kit side is "every span proven", its pcrec side is `req_byte_dominated_by`. Under a lone test the first is 0 and the second is 1. `rlead` (13049) parts in the same way where P1 puts the byte in front of the run.
- `run_pres_picks.sh` stays green only because none of its 18 witnesses is a mover (`chk.py`). The corpus census over the same records would show it: 28 byte movers by `rdom`.
- Smallest fix: say what `rdom` and `rlead` compare once P1 exists, and add `foo\d*,` to `pres_pick_witnesses.tsv`.

### KROW-9 Row id, interface numbers and the chain rule are not in the text
CONFIRMED by reading. Maintenance. KEEP, "Kit side", "Building it". No: a text fix.
- **`P1` is taken.** The kit's records reserve it for the priced pre-scan, option `fd-pres-priced`, designed and not built: `finder.c:42`, `:248` and row P9's own trigger text at `:353`; `memfn/docs/finder_history.md` (2026-10-14, 10-20, 10-21); `docs/design/memfn/r17b_prime.md:787`. The table's rule is that ids are reserved and never reused. Take a new id.
- **`MF_CLASS_V` goes 11 to 12.** A row before P2 moves the `pres_row` / `pres_led` indices of every row after it. Versions 6, 7, 8 and 10 were spent on exactly that (`memfn.h`, the history at `MF_CLASS_V`).
- **`MF_SITE_ABI` goes 31 to 32** if the new answer is a field of `mf_pres_picks`, since the number covers the layout of every struct in the header. A field of `mf_class` is an `MF_CLASS_V` matter.
- **The chain head.** `fd_pres` puts only a P4 lead in front of a tested run (`led[i] && trun`). The new row must set the head too, or its byte is tested after the run. `memfn.h`'s `mf_link` text ("P2: every span of the site, or none"; "a member is tested iff it is chosen and no run is TESTED, or it leads, P4") becomes false and moves with it.
- "Abi: none" is right for pcrec's own number.

### KROW-10 The registration list is short, and two more sabotage rows go silent
CONFIRMED by grep (the list); SUSPECTED (the rows: run them). Maintenance. KEEP, "Switch", "Sabotage rows". No: a text fix.
- The design lists `options.def`, `rows.tsv`, `pins/arms.tsv`, `cloud_axes_shards.tsv`, floors in `emit_sweep.py`. By grep of `pres-set-lead`, `fd-pres-pick` and `pres-ctx`, also: `tests/axes/memfn_arm.py` (a pinned entry per layer), the option list at `scripts/emit_sweep.py:4039`, `tests/memfn/arm_fixtures.c`, `tests/memfn/finder_check.py` (`PRES_ROWS`, `B3B_DENIES`, the fixtures), the deny loop in `tests/memfn/run_presence.sh:195`, `tests/litscan/gen_presence_deny.py` with its `.rxt`, the fuzz flags in `tests/litscan/gate_growth.py:189`, `memfn/docs/finder_history.md`.
- `test-memfn-g2` holds the kit's generated pre-check family. The design neither ran it nor lists it as not run.
- **S288** plants "dominated" on `[ab]\x80[0-9]*\x81`. With P1 the byte 0x81 is tested anyway and `REQ_WHY` stays `"emitted"`, which is what the check expects. **S317** loses its run-less witnesses the same way. The text names only S458 and S1097; "the builder runs all nine" does cover them.

## PROBED-AND-HELD

- **Growth, on the coordinator's row form.** 55 patterns drawn outside the design's grid: `\K`, `\G`, multiline, backreferences, atomic groups, lookaheads and lookbehinds after the byte, long runs, two runs, `\Z`, caseless, several gates. 8 texts for each mover: the byte absent, at the end, just before the end, only at the start, alternating with the run (two ways), sparse, after a `#`. Counted loads at 1, 2, 4 KiB, by a driver that runs the whole find-all.

| | N to KO: movers, texts | new growth | M to MK: movers, texts | new growth |
|---|---:|---:|---:|---:|
| byte | 14, 112 | 0 | 14, 112 | 0 |
| utf8 without rates | 28, 224 | 0 | 28, 224 | 0 |
| utf8 with table (b) | 14, 112 | 0 | 14, 112 | 0 |
| VM with a prefilter | 16, 128 | 0 | 16, 128 | 0 |
| forced VM, byte and utf8 | 0, 0 | nothing moves | 0, 0 | nothing moves |

- In each of the eight runs one text that was superlinear before is linear after. The worst increase is one more pass over the text: 4,102 loads to 8,200.
- **Why it is bounded.** The lone test runs once a search and stops at the first hit at or after the start. A match must read a needed byte at or after that place, so the whole find-all reads at most about one more pass. Where the byte stands in front of a tested run and the start is handed over, the K192 fix keeps its last hit (`req_gates_kept`).
- **The merged tree is clean:** M to MK moves 29, 50 and 25 corpus patterns (byte, utf8, ub), as N to KO does.
- **"After the K192 fix":** holds by reading. Without kept gates the byte in front of the run is asked again at every restart. I had no tree with KEEP and without the fix, so I did not reproduce the two cells. Both, `(?<=te)\d*(?:z.|.z)` and `(?<=ab)ab[a-z]*q`, are in my grid and are clean on KO and MK.
- **Answers:** 40 patterns picked for risk, on KO and MK in byte, utf8, ub and hybrid. 84 moved builds of 22 patterns, 358,477 cells, 8,251 hits, every start offset: 0 differences from libpcre2.
- **The switch alone** gives N's C on the 15 witness cells of `deny.py`. KD was not swept over the corpus.
- **G and KO emit the same C** in byte, ub and VM with a prefilter, on 6,262 patterns each.
- **D146, D157:** held. The kit chooses, pcrec states facts it states today. KROW-1's field goes from the kit to pcrec and states what was decided.
- **The spec list:** every paragraph it names exists and says something KEEP changes. I found none missing. §2.29¶10's `dominated` row and match_api.md §6.3.7¶8's both say "at least as rare is already scanned", and both are listed.

## Answers for main

1. **Does KEEP make any search grow?** No, on no kind of scan I could reach: 0 new in 1,152 texts on two trees. A search can read the text once more, never more than that. Growth that exists today stays where the byte is present (K199) and where a long run is tested by a window (KROW-5).
2. **Accept the departure from the architecture note? Yes, with four conditions.** The rule is the right one, it sits in the kit, and it replaces a wrong question by a right one.
   - The kit's reply carries the fact `lone-test` reads, with denies applied (KROW-1, KROW-2).
   - The `pc` clause is deleted (KROW-6).
   - The row gets an unused id (KROW-9).
   - "Implied" reads the verified extent, or the window gap is written down (KROW-5).
3. **What must the go briefing add?**
   - 50 utf8 movers, not 63, and 0 on the forced VM; the first step compares only patterns with a DFA scan.
   - The reds table comes from a prototype that behaves differently under `--memfn=no-pres-set-lead`; P4's pinned witnesses go dead (KROW-3).
   - `MF_CLASS_V` 12, and `MF_SITE_ABI` 32 if `mf_pres_picks` grows.
   - The test `no-lone-byte` together with `no-fd-pres-g1` equals today's C under `no-fd-pres-g1`.
   - `foo.*bar` as the witness of plant 2; `test-memfn-g2` among the suites; the longer registration list.

## Verdict

KEEP: **ready with listed text fixes, once KROW-1 is decided.** The rule is sound: no answer moved and no search grew. What is not ready is the text a builder would follow: the condition of the pcrec row, one dead clause, one reserved id, and a reds table for a form that will not be built.
PAIR, SPAN, TABLE: not in this lens.

## Not checked

- No suite ran, and no plant or sabotage row was built. KROW-7, S288 and S317 rest on reading and on stamps.
- `rdom` and `rlead` in a real trace build (KROW-8).
- `test-memfn-g2` on the row form.
- KEEP without the K192 fix.
- Forced VM on the merged tree over the corpus: only my 55 patterns ran there, and none moved.
- Whether other readings of `lone-test` than the coordinator's three exist that need no kit field.

## End

CRITIC COMPLETE
