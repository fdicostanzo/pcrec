# [LOOK-LOCATE] + [UTF8-RATE]: search a lookbehind by its rarest byte, and a UTF-8 rate table: the design

STATUS: PROPOSED rev 5, 2026-12-22 (lane looklocdes5, opus), after reviews r275, r277, r278 and r280. The design steps are done. RM has landed (71e5379cc, r281). KEEP, PAIR, SPAN and TABLE have the build go, in that order (D221).
ARCHITECTURE: `look_locate_arch.md` rev 3 (ACCEPTED); site names S1-S14 and findings F-1 are its own. Two departures: the price of a pair (PAIR, site S8; accepted by main at 2, 2026-12-22) and the needed byte's test (KEEP, site S8 and the start table's PRESENCE slot; accepted by main, r280).
UNITS: RM (the answer-identical remodel; LANDED), KEEP (a needed byte's early test stays), PAIR (a pair of bytes priced as two searches), SPAN (the lookbehind span), TABLE (the rate table).
OWNER ANSWERS IN: `table-order`, table (b) (D215 addendum 2); `dense-in-new-byte`, yes (D186 addendum 4). Neither is a build go. `pair-and-longer-compare`, yes to all three (D220).
WAITS ON: KEEP building (lane keepbyte, 2026-12-22; it no longer waits for K195's fix, which did not land). PAIR, SPAN and TABLE each on the unit before it.
TREE: **N** = main eeedb8a06 plus the `src`, `cli`, `lib`, `memfn` and test changes of lane/k192fix2 56e4670f8, which contains
lane/u4merge bdb3c77eb. **M** is rev 1's older tree (no 56e4670f8). A number is from N unless it says M.
Counts are `instructions:u`, gcc -O2, the dev box: signs, not times and not verdicts. "x0.5" is after over before; under 1 is faster.
Evidence: `docs/dev/lanes/looklocdes5_evidence/` for what rev 5 counted, `looklocdes4_evidence/` for rev 4, `looklocdes3_evidence/` for rev 3, `looklocdes2_evidence/` for rev 2, `looklocdes_evidence/` for rev 1 (section "Instruments").

## Goals

| # | goal | for whom | measured by |
|---|---|---|---|
| 1 | No answer moves, and no search newly gives up | every caller | 0 differences from libpcre2, every start offset, over every pattern each unit moves; the two give-up cells of SPAN's tests |
| 2 | No search turns quadratic | callers with large inputs | counted loads at n, 2n, 4n grow at most x2.2 and x4.4 on every moved pattern, and on crafted text for every row **on every kind of scan it can reach** |
| 3 | A lookbehind's rare byte is searched for | callers whose lookbehind is rarer than what follows it | less work over the drawn population on real files (geometric mean under x0.95); a loss only where the new bytes, each counted as one search, are commoner in that text than the old ones, or is named in the owner's question |
| 4 | A `-e utf8` compile knows which bytes are common | every utf8 caller | the same two measures, for the table |
| 5 | Either half can be refused, exactly | a caller who loses; the test suites | SPAN: with its switch, the C is byte-identical to the C before it. TABLE: the same under `-e utf8`. KEEP and PAIR: their kit rows. "Before it" includes the units landed before |

The order is the priority in a conflict. Two limits of these goals:

- Goal 4 does not promise that a script's shared byte is never searched. `(?<=é)e` searches 0xC3, a lead byte. `😀` still
  searches 0x80, and `é+`-like bounded repeats of one character still search a shared byte (the note's known misses).
- TABLE's switch removes the built-in rates under **both** encodings. So with `-e byte` it does not give today's C: `foo\d+bar`
  changes. That is on purpose (findings.md §2¶3 forbids testing the encoding next to a rate).

**Non-goals:** the pattern-driven raise of structural bytes (not built: the owner chose a fixed 30% table, 2026-12-15); lookbehinds on machines that
cannot restart early (unprimed, hybrids); picking from unit 4's context; any change to the kit's code beyond KEEP's one row, PAIR's one price and one question each that pcrec may ask it (PAIR's switch, SPAN's "findable"); closing K199 (KEEP cures its own text and no more); tables for one language
([UTF8-LANG-TABLES], D215); closing [L3-BYTE-LANDMARK-WIN].

## Premise

- S1-S5 exist on N with the behaviour the note states.
- RM is answer-identical. On M its prototype compiled 7,396 patterns to the same C and the same `--emit-facts` under ten settings.
  On N, SPAN's prototype with its switch set runs RM's rows only: 0 of the 6,262 corpus patterns move, in byte and in utf8, and 0 of 2,799 generated ones under six settings (`dead.py`).

**Where this design departs from the accepted note:**

| the note says | this design | why |
|---|---|---|
| a second `freq` block needs no code | the schema refuses it: "a bundle has one 'freq'" | one word of `src/parse/rxt_schema.def` changes |
| SPAN deletes the option prediction and the carried judgement | both stay, as rows 2 and 3 | they make the switch and the no-rate case exactly today's |
| the kit's pick (S8) is as it is | PAIR changes how it compares positions | a caseless pair costs two searches; one rule then serves both units. Rev 2 had "any change to the kit's code" as a non-goal |
| the kit's pick (S8) is as it is | KEEP adds one row, so a needed byte that nothing implies is tested | K199, r277 F5, r278 F1, F2 and F10 are one class |
| the start table gets no new row | KEEP adds one PRESENCE row, `lone-test`. Both KEEP rows are accepted by main (r280) | the handoff must know that the test stands alone, and may not ask the kit itself |
| pcrec never reads the kit's "findable" rule (kit.h says so) | SPAN's row 8 asks the kit for it, through one function | the row estimates the kit's pick; without it the estimate is wrong both ways, see SPAN |
| the choice may read the verdict, primed, K's sign, the candidates and the options | rows 5 and 9 also read the byte rates | without rates the choice cannot know which byte is rare |
| the artifact states the widest span that still holds the consumed landmark | row 9 states the narrower run when the wide one would not change the search for the better | a longer comparison bought nothing on 73 patterns (M) |
| TABLE's switch gives back utf8's behaviour | the switch silences the built-in default for either encoding | findings.md §2¶3 |

## RM: the run is chosen where the machine is known

This section is complete on its own: it can be built first and alone. It waits on no owner answer, on no other unit, and on no timing.

**Data.** The walk returns both whole candidates; the facts layer keeps them private.

```c
typedef struct {            /* facts_derive.h; the walk's TOP answer */
    RbCand cand[2];         /* [0] BACK refused ("consumed"), [1] BACK admitted ("wide") */
    bool   keeps;           /* rb_top_landmark_free's answer for BACK's candidate, negated */
} RbTops;
```

`PatFacts` gains a private group: `req_top[2]` (each a `ReqRun`, the listing floor already applied), `req_keeps`,
`req_never`, `req_restored`, `req_walked`. No accessor, printer or reader outside `facts.c` names them.

**Algorithm.**

1. `pf_derive_req_walk` runs once and fills `req_set`, `req_set_maxoff`, `req_pieces` and the private group. It no longer
   writes `req_whole_run`.
2. `pf_choose_req_run`, the derivation of `req_whole_run`, walks one declared table, first match, and stores the winner.
3. `rb_top` runs twice, once per value of "is BACK admitted". AHEAD is judged inside each run, so each candidate is whole.

| RM's rows, in order | condition | takes |
|---|---|---|
| `no-reentry` | the OPTIONS rule a forward re-entry out: `-fno-req-handoff`, or `--engine=vm` without `-fprefilter` | wide |
| `landmark-free` | `!req_keeps` | wide |
| `consumed` | always | consumed |

**The guard.** While no engine is chosen (`fit.chosen` unset, r281 F2), the choice stops the compile with an internal error of its own
wording. It also stops it if the attempt has a forward scan (chosen engine DFA, or a prefilter), its forward machine has no states **and
`Job.machines_final` is not set**. That last condition matters:
a finished machine can have no states, when the pattern can match nothing. Without it `^\B\b` and `^\B\bx`, which compile
today, were refused, and so were 154 of 2,799 generated patterns made of contradicting assertions. "Has a forward scan" becomes one inline accessor beside
`Job.fit`, `pcrec_job_has_forward_scan`; `pcrec_artifact_has_dfa_scan` (src/gen) and `pcrec_never_matches` (src/facts/kset.c) call it.

**Commit (a): one first-row walker with a fallback policy** (register row 19; a no-mover).

| policy | spelling | what it does | who uses it |
|---|---|---|---|
| LAST-ROW-UNTESTED | `PCREC_FIRST_ROW(tab, row, test)`, unchanged | tests every row but the last, and answers the last untested | every table that walks on it today, and RM's new table |
| NONE | `PCREC_FIRST_ROW_OR_NONE(tab, row, test)`, new | tests every row, the last too; answers NULL when none holds | `req.c`'s four restore tables |

- Both are spellings of one macro in `src/core/internal.h` that takes the number of rows to test: the row count less one, or the row count.
- `RB_ROW_SCAN` is deleted. Its four uses (`rn_choice_rows`, `rr_alt_rows`, `rb_rep_rows`, `rb_zero_rows`) move to NONE. A plain swap to `PCREC_FIRST_ROW` would be wrong: it would take a row nobody tested.
- The restored-arm test, which `RB_ROW_SCAN` made for its caller, moves into each use's row test, first: `!(row->arm & w->restored) && ...`. A skipped row's own test still never runs, and each test still runs at most once per row, so a captured answer stays valid.
- Where the scan ran off the end, the caller now sees NULL and takes the same separate default as today.
- `RB_ROW_EACH`, the all-rows walker, stays in `req.c`.
- **The fallback-row check** that row 19 plans lands in this commit, as the accepted note asks: every table walked by LAST-ROW-UNTESTED ends in a row that no option denies and whose test is always true. A table under NONE is not in its population. The check counts the tables it read against a grep of the macro's uses.
- Register row 46 (one declared list of the tables whose rows are checked for reach) names the same event. It is answered "not taken" here: none of its three triggers fires, since the new table's rows are checked by the trace below.

**Commit (b): the choice** (a no-mover), with its record started from `pf_req_run_none()` (register row 23).
It deletes `rb_top_back_displaces`, `ReqWalkParams.fwd_reentry`, `RbWalk.fwd_reentry`, and every comment that names them. Outside `src/` these name `fwd_reentry` and are edited with it:
the comment above `[facts-look]` in tests/codegen/run_facts_checks.sh, the headers of S3480, S3484 and S3677, and docs/design/span_arms.md, which gets one dated note and no rewriting. `src/core/facts.def`'s owner cell for `req_whole_run` names the new derivation.

**Tests.**

- *Identity.* The sweep, re-run on the build, over the corpus **and** `dead.py`'s generated patterns: 0 moved artifacts. No corpus sweep could find the guard's fault, because the corpus holds no such pattern. `make test-codegen`, `test-prechecks`, `test-lookaround`.
- *Each row is reached.* The mechanism is a **harness lever**: member `run_choice` of `PcrecHarnessOptions`, row `PCREC_LEVER(RUN_CHOICE, BIT, "run-choice", run_choice, 0)` in `src/core/harness_levers.def`, read by `pf_choose_req_run`, which then
  prints one line `RUNCHOICE` and the row's name to stderr. The model is `kit_proof` and its `KITPROOF` line (`src/gen/known.c`). tests/core/harness_levers_check.py already holds every lever to one row and a reader. It is not on the public command line and moves no byte of C.
  run_facts_checks.sh asks for each row by name on one pattern: `no-reentry` on `(?<=nop)st --engine=vm`, `landmark-free` on `(?<=key=)[a-z]+[^#]*d(?:$|^)`, `consumed` on `(?<=ab)cd`.
- *The guard.* A core test in tests/core/product_check.c's style. No core test calls `pcrec_facts_seal_e2` today, so this one does, and it must build the state the guard is for: seal both, set `fit.chosen` to `ENGM_DFA`, leave the forward machine empty and `machines_final` unset, ask for `req_whole_run`, and expect the guard's own words.
  With `fit.chosen` not set the same ask is refused too (r281 F2). Two controls: with the VM chosen it answers; with `machines_final` set it answers. Without the first line of that setup the guard never fires and the test would pass on nothing.

| plant | must be caught by |
|---|---|
| the choice takes the wide run when `req_keeps` | `[facts-look]` in run_facts_checks.sh |
| the guard is removed | the core test above. Asking before the second seal proves nothing: the epoch check already refuses |
| the guard asks for states only | run_dfa_stamps.sh's witness `^\B\b` |
| `req_restored` is dropped, so a restored arm is not listed | `[facts-look]`'s `h look` rows. The blinded listings cannot see it: they never pass `--harness=restore=` |
| a `req.c` table walks by LAST-ROW-UNTESTED | the identity sweep under `--harness=restore=` settings, which reaches the "none holds" answer |
| a table's last row gets a real test | the fallback-row check |

**Sabotage rows.** Re-aim S3455, S3480, S3484, S3677. S3677's planted text names the deleted field, so it needs new text. `SAB_BEFORE` stays; the new `SAB_AFTER` is

```c
    return w->cx->opt->engine == PCREC_ENGINE_VM || c->run.off < PCREC_W_UNBOUNDED || rb_top_landmark_free(best, set, c);   /* SABOTAGE S3677 */
```

Its witness runs `--engine=vm`, where this is the same plant as today's. It was not built; the builder confirms that the walk record reaches the options by that path and that the row goes red. Until then test-codegen's `[SABAFTER]` is red on it.
Re-anchor S474 (its anchor is the `RB_ROW_SCAN` line) and S494 (the body of `pcrec_artifact_has_dfa_scan`). Check S3713 and S3715 for reach. Run `python3 -I scripts/anchor_map.py FILE:FUNCTION` for every function either commit touches.

**Spec:** none. **Abi:** none, the C is byte-identical. **Timing:** none: identical C has nothing to time.
**Stop number:** 1 moved artifact.

## KEEP: a needed byte's early test stays unless something else makes it

The general cure of r278's findings; rev 5 corrects the row (r280 F1, F2, F4). This section is complete on its own. **It is a departure from the architecture note**, which has the kit's presence pick (site S8) as it is and does not map the start table's PRESENCE slot, which gains one row. **Main accepted it** (r280).
**Kind of change:** a CHOICE change (D186): one row in each of two choice tables. Its loss is an exception that only the owner can approve, point 3 of the question. **K199 stays open** (D203): KEEP is not its fix. **D212's hold:** the pcrec row needs an exception. Addendum 5's covers the lookbehind change and the table only; addendum 4 is the model, for small pcrec hunks of the kit's work. Main asks for it with the go.

**The fault.** A search first tests whether a byte that every match needs is in the text at all. The kit drops that test when it calls it redundant, and it decides that by comparing two byte rates. That is not the same as the byte being tested elsewhere.

| pattern, on its own text without the needed byte | dropped by | test kept, instructions a byte | dropped | with KEEP |
|---|---|---:|---:|---:|
| `(?<=key=)[a-z ]*,` on `key=on ` | P2's density line, on N | | 15.0 | 0.09 |
| `(?i:t)e +y` on `te ` | P2's identity line, once PAIR is in | 0.09 | 17.0 | 0.09 |
| `(?<=id=)[a-z ]*,` on `id=on ` | P3 and P4, once SPAN is in: a tested run leaves a member untested unless the member is strictly rarer | 0.09 | 20.0 | 0.09 |
| `(?<=key=)[a-z]+[^#]*d(?:$\|^)` (K199), 64 KiB of `key=ab ` | P3 and P4, on N; quadratic | | 187,000 | 0.1 |

So it is one class and **not one line of code**: three places, one wrong question. The brief's literal cure, "not redundant while the dropped byte is rarer", cures one of the four, because in the other three the dropped byte is rated the commoner one.

**The rule.** The set's pick is tested unless something already implies it. Two things imply a byte: it is the byte the start scan runs on, or the necessary run holds it exactly at a position **that is really compared**. Rates choose the pick. They no longer decide whether it is tested.

"Really compared" (r280 F2): a run longer than 8 positions is tested over 8 of them. A byte outside those 8 is tested nowhere.

| the run is | positions that imply a byte |
|---|---|
| tested by the pre-check | `[run.ver_lo, run.ver_lo + ver_len)`, the tested stretch |
| proven by the start scan | all |
| neither | none |

The second line is built without code of its own (r293 C9): the scan proves a run only where it runs on that run's own scan byte, so its byte already implies the pick. Without the branch 0 corpus patterns move.

Witness: `(?<=key=)[a-z]+[^#]*zbcdefghijklmnopqrs[^#]*z(?:$|^)` with `-e utf8`, on `key=ab bcdefghijklmnopqrs ` repeated (no `z`): 7.4 million loads at 4 KiB and 29.7 million at 8 KiB today, growing four times a doubling; 4,082 and 8,190 with the tested stretch.

**Who owns it.** The kit (D146, D157). pcrec already states everything the rule needs: the members, the run, and what the start scan proves (`pres_proof`). `req_pres_spans` (S6) does not change.

**Kit side.** One new PRES row after P0 and before P2:

| row | condition | does |
|---|---|---|
| `PL` `lone-byte` | OPTIONAL; the span is the set's pick; not implied | tests the byte |

- The id: `P1` is reserved in the kit's records for `fd-pres-priced`, designed and not built. `PL` is the prototype's; the builder checks that it is still free.
- **The chain head.** The code that puts one test in front of the run reads P4's lead only. The new row sets the head too where the run is tested, or its byte is tested after the run.
- Rows are asked per span, so the rest follows from the table as it is. Where the scan proves the run, the run's own span still takes P2 and is not searched twice. P3 and P4 are unchanged below it.
- P4 stays. With the new row on, it still decides 4 corpus patterns in byte mode and 5 in utf8 with table (b), all with a pick that is the scan's own byte.
- **The test is bare**, one `memchr`: a lone test hands no start over, so the `pc` table (which gives a test its lookbehind context) is not asked. That table does not change (r280 F4: rev 4's clause there did nothing). With unit 4's context form C became a loop over every hit: x9.1 at worst on real files.
- **The reply gets one field**, `pres_lone` in `mf_class`: true when the new row decided the pick **and** P2, asked with P2's own switch in force, would have dropped it. So `MF_CLASS_V` goes from 11 to 12. `MF_SITE_ABI` does not move, since nothing in the request changes. The text at `mf_link` in memfn.h becomes false and is edited with it.

**pcrec side.** One PRESENCE row, `lone-test`, after `dominated` and before `untestable`. Its condition is that field and nothing else. `<PREFIX>_REQ_WHY` stays `"emitted"`, so no value is added. Its record says "no start handed over".

- **Why a field** (r280 F1). Rev 4 had pcrec work it out from "every other lead span is proven". Where the pick is the only needed byte there is no other span, and the reply looks like any one-byte pre-check: read one way 21 corpus patterns differ from the prototype, read the other way 220. A form that reads the kit's pick and not its row fails when the new switch and `no-fd-pres-g1` are both set.
- FIRST's `handoff` row reads that record and declines. That is a choice, not a need (r293 C2). The landmark would be the needed byte, whether a run is stated or not, and the scan does not run on it; with a bounded `K` its hit could be handed over with the bare test. What cost form C x9.1 was its context loop, not the handoff.
- **It must be a row.** The prototype first asked the kit again from `req_handoff_applies`. That reads NEXT's choice from FIRST, which the slot graph forbids, and the trace build aborted (`CANDORACLE undeclared-read FIRST NEXT`).
- **The trace build's `rdom` record** compares pcrec's old rule (`req_byte_dominated_by`, P2 alone) with "every span proven". On every lone test the two would now differ. The record reads the field too, "every span proven, or a lone test", since the field says that P2 would have dropped the pick. Counted on a trace build over every second corpus pattern: `rdom` agrees on all 948 sites in byte and 996 in utf8. The `rlead` record asks whether P4 leads; the new row now leads on 9 of those utf8 patterns in its place, so `rlead` is compared with the switch set. `foo\d*,` joins `pres_pick_witnesses.tsv`.

**Built.** Review r280 built the corrected row on two trees, and this lane counted on it: 0 of 6,262 corpus patterns differ from rev 4's prototype in byte, in utf8 with (b) and in the hybrid. The code is `keep_row.diff`.

**Forms tried**, against one criterion written before any count (`cure_rule.txt`):

| form | movers, byte | fails |
|---|---:|---|
| A: the brief's words | 11 | cures one of four |
| C: the rule, with unit 4's context | 29 | price: 21% of cells slower, x9.1 at worst |
| M: the rule, for the rarest byte that nothing implies | 110 | 28 to 41 patterns refused by an internal check |
| B: C with a bare test | 29 | dense matches: mean x1.107 and x1.128, bar x1.10 |
| **G: B, and the proven run is not searched again: this section** | 29 | nothing by the lenient reading, two price bars by the strict one; see below |

B and G were thought of after C's counts, and G after B's. The bars did not move. G's dense bar was judged on a fresh draw of patterns.

**The price bars: main's record** (r280 F6), word for word:

> KEEP meets bars 1, 2, 3, 4b, 5 and 6 and misses 4a on the raw mean (x1.023 on JSON, x1.005 over all). The reading that passes it was chosen after the counts and is not relied on. Main takes the unit all the same: its cost has a bound, the fault it removes has none, and no narrower rule tried cures all four faults. Its loss is a D186 exception for the owner.

Bar 4a asked for a mean of at most x1.02 on every file and x1.00 over all. The two figures read a cost under 0.02 instructions a byte as 0.02. Without that floor they are x1.018 and x0.998, by one pattern, `(?m:^a)$`, which costs next to nothing either way. This too was seen after the counts and is not relied on. In utf8 with (b) the JSON mean is x1.027 with the floor and without.
The criterion also says that a form failing only on bars 4 or 5 "is reported with its price and is not proposed as the unit". Main's decision above overrides that sentence.

**Narrower rules** (r280): seven were scored and an eighth reasoned. Most miss one of the four faults. Two of those also need a tuned number with no source. Testing only when a search starts at position 0 is the cheapest on dense text, and turns quadratic again after one early match.

### What moves, and what it costs

| | byte | utf8, no rates | utf8, table (b) | forced VM, all three | forced VM with a prefilter: byte; utf8 (b) |
|---|---:|---:|---:|---:|---:|
| corpus patterns moved, of 6,262 | 29 | 51 | 25 | 0 | 23; 22 |
| of them: the lone test in front of a scan that proves the rest | 28 | 21 | 24 | | 22; 21 |
| of them: the byte put in front of the run | 1 | 30 | 1 | | 1; 1 |

Rev 4 printed 63 and 7 for utf8 and the forced VM. Those were the prototype's: where there is no forward DFA scan every needed byte is already REQUIRED, P0 decides first and the row is not reached (r280 F3).

**The corpus is feature tests, so it hides the reach.** Of 166 patterns written as people write them, **27 move, 16%**: `<[^>]+>`, `\([^)]*\)`, `\[[^\]]*\]`, `key=[^;]*;`, `return +\w+;` are among them. Those 27 on 7 real files, byte mode (utf8 with (b) reads the same to 0.002):

| | cells | mean | slower than x1.05 | worst |
|---|---:|---:|---:|---|
| the whole file as one subject | 189 | x0.70 | 9 | x1.62, `q=[^&]*&` on English; then x1.34, `(?<=@)\w+\.` on JSON; x1.32, `</?\w+>` on English |
| of these (r280): needed byte absent; present, few matches; a match every 200 bytes or more often | 71; 112; 6 | x0.37; x1.02; x1.03 | | x1.00; x1.62; x1.04 |
| each line its own subject | 189 | x0.84 | 21 | x1.24 |
| crafted, matches back to back; a match every 60 bytes or so | 25; 25 | x1.09; x1.09 | | x1.26; x1.15 |
| crafted (r293 C7, 29 patterns of its own, one search): 4 KiB without the pattern's first byte, then one match | 29 | | 10 above x1.65 | x1.83, `(?m)^a`; x1.85 on a generated utf8 pattern, `foo[^#]*q[a-z]*;` |

Every pattern ran on every file, also on files it was not written for. That favours KEEP: the needed byte is then often absent.

| find-all, KEEP over N | cells | mean | slower than x1.05 | faster | worst |
|---|---:|---:|---:|---:|---|
| corpus movers, 7 real files, byte | 203 | x1.005 | 4 | 1 | x1.26, `(?<=\x00\xff)z` on JSON |
| the same, utf8 without rates, 51 patterns | 357 | x0.99 | 2 | 4 | x1.07 |
| the same, utf8 with (b) | 175 | x1.005 | 5 | 1 | x1.26 |
| rev 4's counts, the same C: 167 generated movers (150 read), byte: English | 150 | x1.025 | 27 | 0 | x1.15 (0.10 to 0.11 a byte) |
| C source; web log | 150 each | x1.004; x1.001 | 1; 0 | 0 | x1.16 |
| key=value lines | 150 | **x0.41** | 0 | 58 | x1.00 |
| matches back to back, fresh draw, byte; utf8 | 150; 278 | x1.076; x1.088 | nearly all | 0 | x1.15; x1.20 |
| a match every 60 bytes or so, the same | 150; 278 | x1.0995; x1.073 | nearly all | 0 | x1.20; x1.18 |

- **The price is one more `memchr` a search**: about 27 instructions, plus 0.094 a byte up to the next needed byte, or to the end of the text. Where that byte is far away this is a second reading of the text. So the limit is **x2**: `foo\d*,` on 256 KiB of `a` with one `,` at the end is x2.00. It buys nothing where the byte is always near.
- **Find-all as a whole stays linear:** each test stops inside the next match, so together they read the text about once.
- **Growth:** the corrected row, 1,200 texts on 300 generated movers (byte and utf8 with (b), 54 of them on the attempt scan): 0 newly quadratic. Review r280: 0 new in 760 texts on the merged tree. On main plus unit 4 **without the K192 fix**, form C made two utf8 cells quadratic (`(?<=te)\d*(?:z.|.z)`, `(?<=ab)ab[a-z]*q`). So KEEP lands after that fix.
- **Answers:** 0 differences from libpcre2: 103 corpus mover builds (226,187 cells) and 240 generated ones (464,707); libpcre2 refuses 2 more; and 991,369 cells in review r280 on the merged tree.

**What it does not cure.**

- **K199 stays open.** KEEP makes its own text linear. With one `d` at the end of the text the test passes and the attempt scan is quadratic again: 47.9, 766.8 and 12,271 million instructions at 4, 16 and 64 KiB. The fix shape in K199's entry, REQUIRED on the attempt scan, does not cure that either.
- **Only the cheapest needed byte is tested.** `(?<=key=)[a-z]+[^#]*d[^#]*;(?:$|^)` on `key=ab ;` has its `;` and lacks its `d`, and stays quadratic. K199's fix shape does cure that one. Both belong to K199's own fix.

**With KEEP, SPAN's kept test (`req_keep1`) is gone.** See SPAN.

### Building it

**Switch.** A `--memfn=` row, `lone-byte`, spelled `--memfn=no-lone-byte` (D195, since it can be slower; D212 addendum 3 for the place). Denied, the row is not asked and the C is today's exactly: 0 of 6,262 corpus patterns differ from the build without the row, in byte, utf8 and utf8 with (b), and 0 of 2,088 under each of three VM and handoff settings; the same with `no-fd-pres-g1` on both sides. Every new `MF_OPT_DENY` row fires plan row [KIT-DENY-CLASS]. The places it needs:

- `memfn/src/options.def`; tests/memfn/rows.tsv and pins/arms.tsv; tests/ci/cloud_axes_shards.tsv; `scripts/emit_sweep.py`, its option list and floors per encoding and engine;
- `tests/axes/memfn_arm.py`; `tests/memfn/arm_fixtures.c`; `tests/memfn/finder_check.py` (`PRES_ROWS`, `B3B_DENIES`, its fixtures); the deny loop in `tests/memfn/run_presence.sh`; `tests/litscan/gen_presence_deny.py` and its .rxt; the fuzz flags in `tests/litscan/gate_growth.py`; `memfn/docs/finder_history.md`;
- the registry's floor of kit rows, 17, which becomes 18 with this row and 19 with PAIR's (registry.md §6¶8b).

**First step:** build the row and compare its C with `keep_row.diff`'s over the corpus. Byte, utf8 with (b) and the hybrid: 0 differ, from that build and from rev 4's prototype. Utf8 without rates differs from rev 4's prototype on 14 patterns: 13 with no DFA scan, and `(b)(a){200,}?b` by the tested stretch.
Then a full `make test` and `make test-axes`, before any cure is written: **the reds below come from the prototype's form, not from the row** (r280 F8).

**Reds, from running the suites on the prototype:**

| suite | what fails | cure |
|---|---|---|
| run_prechecks `[5.11]`, `(?i:xqz).+e` | `e` is now tested first | new expectation; the old one takes the switch |
| run_encoding_checks: 6 pairs | `(?m)^a` and others have `REQ_HANDOFF` "none" in byte and "0" in utf8 with the same `REQ_WHY`: only the byte side has a lone test | those pairs are compared with the switch on both sides, and counted by a floor |
| the same: the presence-order witness `ab(c)\1x` | both encodings now test the byte first | the witness takes the switch |
| test-memfn-finder, "L", 2 lines | `pre-lead`, `pre-lead-run`, `pre-opt` render alike with and without rates | the fixtures take the switch, and one new fixture has two members whose order the rates decide |
| test-cand-oracle | row `lone-test` has no witness | `foo\d*,` |

**P4's switch goes dead on two pinned witnesses** (r280 F8; the prototype hid it): `(?:user|USER)[ \t]*=` and `(?i:select)\d+x` give the same C with `no-pres-set-lead` as without, because the new row decides first. Their readers: run_prechecks.sh, part A of tests/memfn/run_presence.sh, tests/memfn/rows.tsv, `tests/axes/memfn_arm.py`, and two floors (6 and 3) in `scripts/emit_sweep.py`. Each takes `--memfn=no-lone-byte` beside it, or moves to `(?:é.|ü.){2,5}((?i:cat))`.

test-memfn-finder's "backstop hits" line and test-memfn-rows fail on N in the same way. Green on it: test-memfn-deleg, -stamps, -rank, -forms, run_facts_checks, run_offset_skip, run_landmark_walk, run_startset_checks, run_dfa_stamps, test-fallback-table, test-registry, test-rxtsource, and both blinded listings. Of these -stamps, -rank and -forms ran on the prototype's first form, which emits the same C.
test-lookaround was cut by a limit of 420 s, on N and on the prototype alike, with no failure up to there. **Not run on it:** test-memfn-g2, the rest of test-lookaround, test-corpus, test-vm, test-axes, mech.

**Tests.** The four patterns above, by loads on their texts at 2, 4 and 8 KiB, each with its pair under the switch. `foo\d*,`: one test for `,`, no second search for `foo`, no handoff. `(?m)^ab*c` for the attempt scan. A dense text for the price. The witness of "really compared", by loads. The new switch together with `no-fd-pres-g1`, against the tree before the row.

| plant | must be caught by |
|---|---|
| the row never applies | `(?<=key=)[a-z ]*,` by loads |
| "implied" ignores the run's bytes | `foo.*bar`, byte mode, gains a test (`foobar(\w)\1` cannot show it: P0 decides there) |
| "implied" reads the whole run, not the tested stretch | the witness above, `-e utf8`, by loads |
| the field is set from the pick and not from the row | the two switches together |
| the chain head is not set | `(?:alpha\|alps\|alp)x`, `-e utf8`: its test for `x` must stand before the run's search |
| "implied" ignores the scan's byte | `x\d*` gains a second `memchr` for `x` |
| the start is handed over under `lone-test` | `(?<=ab\|b)a` stamps `REQ_HANDOFF "0"` and its pre-check becomes a loop (`foo\d*,` does not move: its `K` is unbounded) |

**Sabotage rows.** S265, S270, S286, S288, S317, S457, S458, S1097 and S3114 sit on P2, P4 or their picks. S458 and S1097 plant "an equal rate leads"; the new row now leads there anyway, so they go silent and take the switch. S288 and S317 probably do too (by reading). The builder runs all nine and re-aims what no longer goes red.

**Spec:** tuning.md §2.29¶1, ¶5, ¶6 and ¶7 (`dominated` is about the run and the pick that something implies), §2.29¶10's rows `emitted` and `dominated`, §2.40¶1, §2.41 (a lone test hands no start over), §2.58¶1 (it takes no context), and a new section for the switch with its rows; match_api.md §6.3.7¶8 and ¶10; registry.md §6¶3a, §6¶8b and the kit options table. **Abi:** none (D207): no stamp value is new. **Kit:** a request, which main files at the owner's go. It names the row, `pres_lone`, the tested stretch, `MF_CLASS_V` 12 and the text at `mf_link`.
**Stop numbers:** 1 answer difference; 1 newly growing cell; 1 mover under the switch; more than 60 byte-mode movers.

## PAIR: a pair of bytes is priced as two searches

**Changed after its timing (D221 addendum 3, 2026-12-24; lane pairland).** The price is in cycles, not "rate times the number of bytes": 0.041 a byte for each pass over the text, 19.9 a hit for one byte and 24.8 for a pair, and three bytes or more as the table walk they are, 1.1 a byte (`mf_search_cost`, asked where this section says `kit_find_cost`; `mf_search_price` replaces `mf_pair_price`). And after a hit the text is tested before the byte in front (`text-first`). `docs/spec/tuning.md` §2.60 and §2.61 are the contract; the counts below are those of the first price.

New in rev 3 (r277 F5). A departure from the architecture note, which has the kit's pick (its site S8) as it is: **accepted by main at the price of 2** (r278). Its losses and its build go are the owner's (D186), and are in the question at the end.
**It needs KEEP**, which lands first: without it `(?i:t)e +y` loses its test for `y` (17.0 instructions a byte for 0.09).

**The fault.** A caseless letter is a pair of bytes. Both the kit and pcrec compare positions by the summed rate alone, so with a rate table `(?i)panną` gives up a search for one byte for a search for two at the same share, and runs x1.65. Looking for two bytes costs about twice as much.
Counted on 695 one-byte and 624 pair searches: an extra 0.364 instructions a byte for each percent of share for one byte, 0.645 for a pair, x1.77.

**The rule.** A position is compared by **its summed rate times the number of its bytes**. With no rates every form orders positions as today, so no-rate C does not move.

The number of bytes is the number of searches **for one byte and for two**. Three or more are one table walk, whatever their number, and there the rule is only a rough guide: `x[\x01-\x08]y` keeps searching for the class at 8.0 instructions a byte, before and after, where `x` alone is under 0.7. The general form is the cost of the search that will run. It is not built (D77); the kit request carries it as a register row, and its trigger is a real pattern whose window stops on a class beside a single byte.

**Who owns it.** The kit chooses the method and pcrec states facts (D146, D157), so the rule is the **kit's**: one function, `kit_find_cost`, asked by `kit_run_member`, by `kit_run_decide`'s "after" member, by the set-leads compare in `presence.c`, and by the window's mass pick in `window_stop.c`.
pcrec states the same rates as before. Its own **estimate** of the pick (`pcrec_find_pos_mass`, src/core/findings.c) uses the same price, or the estimate and the pick would part; `req_byte` and SPAN's row 8 ask that estimate.
**The run choice does not** (r313 F1, ruled by main 2026-12-23; this text had it ask the priced estimate). Which run of equal information is stated stays with the summed rate. Priced, it bought nothing: of 277 drawn patterns 30 changed run, x1.005 on average, 82 cells slower and 75 faster. And it can give up a run whose find hands its position on: ` *(?i:g)e +(?i:e)c(?:(\w+)\1)?` on spaces then `ecx` went from 0.3 instructions a byte to 12,300, 24,600 and 49,200 at 4, 8 and 16 KiB.
One rule then serves TABLE's pick and SPAN's row 8.
**The estimate takes the price from the kit** through one new kit function, `mf_pair_price(opts)`: 2, or 1 with the row denied (r313 F5; it was `mf_opt_denied(opts, id)`, which left the number written on both sides). pcrec asks it once at intake and keeps it beside the options; `pcrec_find_pos_mass` and the picks over it take that price as an argument. SPAN asks the kit one more question the same way, `mf_pos_findable`. In both the kit answers and pcrec copies nothing.

**How it was chosen.** Three forms: today's; *refuse* (never trade a byte for a pair); *price*. The first criterion was written before any count (`pair_rule.txt`).

| against no table; table (b), `-e utf8` | today's rule | refuse | price |
|---|---|---|---|
| 440 caseless words, 11 languages: slower / faster, mean | 158 / 100, x1.06 | 6 / 17, x0.95 | 53 / 52, x0.97 |
| 220 caseless phrases: slower / faster, mean | 54 / 90, x0.80 | 16 / 51, x0.79 | 31 / 84, x0.74 |
| 60 caseless English phrases, three ASCII texts | x0.20 | **x1.00** | x0.20 |
| the same in byte mode, against today's rule | | **x5.4, 60 of 60 slower** | x1.00 |

- *Refuse* is out: the only byte in a caseless phrase that is not a pair is the space, the commonest byte of a text, and refuse searches for it.
- *Price* did not pass the first criterion either: it leaves 44 of today's 94 "unexplained" losses, where a tenth was asked. That criterion counted a pair as one search, which is the thing in question.
- A second criterion, again written before its counts, on fresh words (660 searches): today's rule 207 slower, 200 faster, mean x0.95; **price 80 slower, 146 faster, mean x0.87**. Pricing a pair at 3 or 4 is 2% better on the mean, under the 5% that was asked for a tuned number. So 2 stays: it is a count of searches.
- That criterion too asked for a tenth of today's "unexplained" losses. By its new definition today's rule has 6 and price 7, so the test says nothing, and price does not pass it by the letter.
- **So price is a judgement on the parts that do tell the forms apart, not the output of a passed rule.** Review r278 drew 418 more words and phrases: today's rule 147 slower, 116 faster, x0.97; price 59, 80, x0.90; no rival more than about 1% better. A factor of 4 has fewer losses (49 of the 660 against 80), but 3 and 4 fail the design's own bar on English phrases (x1.06 where x1.02 was allowed). Main accepted 2.

**What it moves with no other unit** (rev 3's 15 and 14 were counted with SPAN on): **13** byte-mode corpus patterns of 6,262, **12** under utf8 with table (b), 0 without rates. The same with KEEP on both sides. Find-all on English, C source and a web log:

| | cells | faster | slower | mean | worst |
|---|---:|---:|---:|---:|---|
| byte | 39 | 26 | 6 | x0.68 | x2.44 |
| utf8 with (b) | 36 | 23 | 6 | x0.84 | x2.44 |

The six in byte mode: `a[\18]b` x2.25 and x2.44 (a pair at 0.05% given up for one byte at 0.96%), `(a(?i)b)c` x1.50 and x1.29,
`(?:x(?<=ax)|y)cd` x1.23 and x1.10. In each the new byte is commoner in the text.

**The 660 caseless searches again, on the final rules of all units:** the table alone 207 slower and 200 faster, x0.95, x8.5 at worst; with the price 80 and 146, x0.87, x8.5. KEEP and SPAN move none of these figures. The 80:

| cause | searches | worst |
|---|---:|---|
| the new byte or pair is commoner in the text (accepted, `dense-in-new-byte`) | 37 | x8.5 |
| a pair for one byte, rarer but dearer | 38 | x1.7 |
| the same byte, then another stretch compared: TABLE's own, see there | 5 | x1.7 |

Rev 4 had 2 of the 38 as "no cause found". Their C gives it: a Polish phrase of two words (no. 27) finds `z` or `Z` (4.5% of the text) where it found the space (12.0%). A find of the pair costs 62 instructions there and a find of the space 15, so counting the pair double is too little. The other is x1.05. No rule for them is proposed (D77).
**The example that led here still loses:** `(?i)hallábamo` in Spanish text is x1.6 with the price and without.

**Reds, from running the suites on the prototype:**

| suite | what fails | cure |
|---|---|---|
| run_prechecks `[3.1r]`, `(ab\|cd)e` | the run's scan position is `@2`, expected `@0`: `e` for a pair | new expectation |
| run_encoding_checks, 4 lines | byte mode now picks `s` in `(?:cat\|bat)s`, as utf8 does, so the pairs that fed the "run pick position" admission no longer differ, and 5 pairs differ outside the named places | a new witness for that admission; the 5 pairs are read and named by the builder |
| test-memfn-rows | a plant's anchor in `window_stop.c` moved | re-anchor |

`(?i:t)e +y` would lose its test for `y` here (x36, r278 F10). KEEP lands first and it does not.

Green on it: test-memfn-rank, -finder, -stamps, -forms, -deleg, test-cand-oracle, run_offset_skip, run_facts_checks, run_landmark_walk, run_startset_checks, run_dfa_stamps, test-registry, test-prefilter-collapse, test-fallback-table, test-possessify and both blinded listings. Not run on it: every other section.

**Switch.** A kit row, `--memfn=no-pair-price` (D195, D212 addendum 3; ruled by main), of the `MF_OPT_DENY` kind. Both sides read it, as above. Denied, the C is that of the build before PAIR. Its registration is KEEP's list: another `MF_OPT_DENY` row, so [KIT-DENY-CLASS] fires, and the registry's floor of kit rows goes from 18 to 19.

| plant, one per site | must be caught by |
|---|---|
| `kit_run_member` ignores the price | `(ab\|cd)e`: the run's scan position, the new `[3.1r]` expectation |
| `kit_run_decide`'s "after" member ignores it | the builder finds a pattern whose `after` member changes; if there is none, the row is recorded as unreached |
| the set-leads compare ignores it | the same rule. KEEP decides most of these first, so its witness takes `--memfn=no-lone-byte` |
| the window's mass pick ignores it | `[0-9]e` |
| the run choice asks the price (r313 F1) | `(?i:z)ee.*qq(?i:e)`: the run stated is `zee` |
| pcrec's estimate ignores it | `e(?i:t)(\d+)y`: `REQ_BYTE` 101, and 121 without the price. (`(ab\|cd)e` and `(?i)panną` give the same `REQ_BYTE` both ways and catch nothing) |
| pcrec's estimate ignores the switch | the same pattern with the switch: 121 |

**Sabotage rows:** S458, S461 and S1097 sit on lines this unit rewrites; re-anchor and re-run them.
**Abi:** none (D207). **Spec:** findings.md §4 (PICK's cost, the scan member's row, "least mass": three places), tuning.md §2.27 and §2.28 ("least-mass exact position"), and a section for the switch.
**Comments that become false:** src/core/findings.h at `pcrec_find_pick` ("the two answer alike"), and the ranking text in `memfn/include/memfn.h`, which says the order is by rate. `rank_ppm` keeps the raw sum and nothing reads it. Main ruled (r280): that text and KEEP's reply field are a kit interface step (`MF_CLASS_V` 12) and no abi event of pcrec's (D207).
**Stop numbers:** 1 answer difference; 1 no-rate artifact moved; more than 30 byte-mode corpus movers.

**If the owner refuses it,** SPAN's row 8 compares summed rates and is counted again, and TABLE ships with today's rule and 207 slower searches of the 660, not 80.

## TABLE: rates for `-e utf8`

**It needs KEEP** (r280 F9). With rates, the kit's old rule drops tests that a utf8 build makes today: 22 of KEEP's 25 movers under (b) lose one. The witness is `(?<=key=)[a-z ]*,` with `-e utf8` on `key=on ` for 1 MiB: 0.09 instructions a byte today, 15.0 with the table alone, 0.09 with KEEP. It is a named test of this unit.

**Five losses are its own** (r280 F12). Of the 660 caseless searches, five look for the same byte with the table and without, and get slower. None has a lookbehind. Read in their C: the byte is found at the same place, but with rates the kit compares **another stretch of the word** after it, and turning down a false find then takes more instructions. Four of the five have the same C with the table alone. The table's switch undoes all five; the lookbehind's does not.

| search | text | stretch compared: no table; (b) | instructions a byte | more instructions a find | |
|---|---|---|---:|---:|---:|
| a Greek phrase of two words, no. 192 | Greek | positions 2 to 9; 7 to 14 | 11.7 to 20.0 | 28 | x1.72 |
| a Greek phrase of two words, no. 189 | Greek | 6 to 13; 7 to 14 | 18.2 to 20.2 | 7 | x1.11 |
| `(?i)rklärunge` | German | 1 to 8; 0 to 7 | 0.71 to 0.77 | 5 | x1.08 |
| a Russian phrase of two words, no. 173 | Russian | 2 to 9; 3 to 10 | 12.1 to 12.8 | 2 | x1.05 |
| a Ukrainian phrase of two words, no. 201 | Ukrainian | 4 to 11; 7 to 14 | 11.4 to 12.0 | 2 | x1.05 |

The phrases come from the language sentences, so this text gives their place in `pair2_PHRASE` (`pairb.py`) and not their words. In all four the old stretch holds the space between the two words and the new one does not. This is point 2 of the owner's question.

### The two tables

Both are a second `freq` block of `src/findings/default.rxt`, `serves byte-rate when utf8 via unigram`. They share every lead-byte
row and every ASCII row. They differ in the 64 continuation bytes only.
**(b) ships** (D215 addendum 2, "lets go with b"). (a), the table as first ruled, stays here as history: it is why (b) exists. Every red, mover and digest below is read on (b) unless marked.

| | (a), history | (b), ships: one rate for continuation bytes |
|---|---|---|
| continuation bytes 0x80-0xBF | each by its own count: 3,371 to 7,228 ppm | all 4,895 ppm |
| lead bytes | 7,228 (0xC3 and others) to 76,187 ppm (0xF0) | the same |
| ASCII letters rated commoner than every continuation byte | a d e h i l n o r s t | the same and c u |
| ASCII letters rated rarer than every continuation byte | b j k q v x z | the same and f g m p w y |
| share of the byte mass held by non-ASCII | 72.2% | 72.2% |

**How it is computed**, in integers (steps 1 to 3 are both tables'):

1. Count: every code point from U+0080 up that `UnicodeData.txt` assigns, except surrogates and private use, weighs 1. The 32 C1
   controls are in. Each credits every byte of its UTF-8 form. That is 154,935 characters and 562,349 bytes, 407,414 of them
   continuation bytes.
2. Raise each lead byte's count to the largest count among the continuation bytes **of any character that starts with it** (all of them, not only the byte next to it: the other reading gives 254 of 256 rows).
3. Scale. ASCII bytes keep the byte block's ASCII rows, scaled to 70% of the **characters**; the counts are scaled so that the
   characters of step 1 are the other 30%. Scale 10^12, round half up.

The 30% is a share of characters, before step 2. Step 2 and the longer forms of non-ASCII characters are why the bytes come to
72.2%, and why 0xF0 is the commonest byte of all, at twice the space. This reproduces `u8g2s30`: 256 of 256 rows, digest
`dfd200e9f5675d8f`.

**(b) adds one step:** the total of the continuation bytes' counts, 407,414, is divided evenly over the
64 of them, and scaled as in step 3. The rate comes from the same data and the same 30%; no measured word or text enters it. Digest
`6811cc0157aee659`.

**Why the order of continuation bytes matters.** With no rates, the search takes the last byte of the word. For most scripts that is a good
choice, because the last byte says which letter it is. A tie also goes to the last byte, by the kit's TIE table (`memfn/src/kit_pick.c`). So (b) keeps today's choice
between continuation bytes, and changes only the choice between them, the ASCII bytes and the lead bytes. (a) ranks them by how many
characters are assigned to each, which says nothing about use. In Thai that picks 0xB8, the middle byte of every Thai letter.

**The check the owner's ruling asks for:** with the default table, `ตลาด`, `日本語` and `Москва` still search for their last bytes, 0x94, 0x9E and 0xB0 (run positions 11, 8 and 11). It holds on the prototype with PAIR's price too. It lands in run_prechecks.sh beside `[3.6]`.

### What each does to ordinary text

The rule was written before (b) was counted (`tables_rule.txt`): a cell loses above x1.05, gains under x0.95; a language is **harmed**
when more than a quarter of its words lose. Words come from the odd lines of the Common Voice sentences (CC0) and are searched for in
the even lines; 40 words a language, seed 1221, 32 languages, find-all.

"Harmed" is that rule and no other: in four of (a)'s 17 languages, and in (b)'s Polish, the average word still gets faster. By average, (a) slows 13 languages and (b) none. All of these are counts; the bench has never timed (b).

| 1,280 cells | lose | even | gain | geometric mean | worst | languages harmed |
|---|---:|---:|---:|---:|---:|---|
| (a) | 445 | 239 | 596 | x0.88 | x33.4 | 17: Amharic, Arabic, Greek, Hebrew, Hindi, Georgian, Lao, Marathi, Polish, Russian, Sinhala, Thai, Ukrainian, Vietnamese, the three Chinese sets |
| (b) | 27 | 961 | 292 | x0.74 | x5.3 | 1: Polish |

- **Who wins under both:** languages in Latin letters, which hold most of the gain. German x0.16, Spanish x0.20 and x0.21, Portuguese
  x0.22, French x0.34 and x0.32, English x0.36, Turkish x0.47, Czech x0.63.
- **Who loses under (a):** Lao x6.18, Thai x4.56, Sinhala x3.69, Georgian x2.61, Chinese (mainland set) x1.34, Amharic x1.33,
  Russian x1.19 (means over 40 words). Cause in each: the shared middle byte, or the byte of a common letter (0xBE, `о`).
- **What only (a) gives:** gains on some words of the other scripts: Korean x0.65, Persian x0.69, Tamil x0.70, Japanese x0.71, Arabic x0.80.
  Under (b) these stay at x1.00.
- **Who loses under (b):** Polish, 17 of 40 words, x5.3 at worst, and 6 Czech words. Both tables' ASCII rows are English, so `z` is called
  rare; it is 4.5% of the Polish text. (a) has the same loss, 16 of 40. A language table is the cure (D215).
- **For these plain words no loss is unexplained:** in every losing cell of both tables the byte now searched is commoner in that text than the old one. Caseless words are another matter: PAIR.
- **Word length** (review r277 F4): outside Latin letters (a) slows short words by about a quarter and speeds long words and phrases, so on a wider mix of words the two tables tie on the mean. (a) is large wins and large losses; (b) is mostly no change.

**A second, independent text** (translated messages, nine scripts, 180 words) agrees: (a) 86 lose, mean x1.23, worst x20.2; (b) 0
move. Review r275's 15 words: (a) 10 lose, worst x16.2; (b) 0 move.

**The bench's own patterns** (history: they are about (a)). The bench timed (a) on 2026-12-17 (the run rev 1 did not know; it settles the note's
`six-table-run`). On the 20 patterns that move, over its 7 long texts, the times' geometric mean is x0.78: 9 faster, 7 slower. The counts here agree
in direction on 17 of the 19 distinct ones. The two that do not:

| pattern | bench, (a) | counts, (a) | counts, (b) | reading |
|---|---:|---:|---:|---|
| `(?<=é)x` | x0.36 | x1.00 | x1.00 | on the bench's older pcrec the counts agree; unit 4 has since made both sides fast |
| `(?i)straße` | x0.94 | x0.96 | x0.96 | either side of the 5% line |
| `日本語` | x1.71 | x1.64 | x1.00 | (a) searches 0x9C for 0x9E |
| `\bМосква\b`, `Москва` | x1.50, x1.46 | x1.45, x1.44 | x1.00 | (a) searches 0xBE |
| `(?<!日)本`, `(?:日本){2,}` | x1.22 | x1.19 | x1.00 | the middle byte |
| `日本語\|日本国` | x1.14 | x1.12 | x1.00 | the middle byte |
| `Straße` | x0.12 | x0.16 | x0.16 | `S` for `e` |
| `@é`, `user@例え.jp` | x0.20, x0.47 | x0.23, x0.48 | the same | `@` for a non-ASCII byte |
| `café` | x0.75 | x0.79 | x0.79 | `f` for 0xA9; x7.8 on its ASCII-only text |
| `\bcat\b`, `(?i)abc` | x0.64, x0.60 | x0.66 | x0.66 | an ASCII choice |
| `(?i)москва` | x0.60 | x0.84 | x1.00 | **(b) gives this gain up:** caseless pairs tie with the lead byte 0xD0 |

Over these 133 cells: (a) 38 lose, mean x0.83; (b) 8 lose, mean x0.76.

That is one of the bench's four pattern sets. The others, timed on (a), are ASCII patterns, where the two tables do the same: log lines x0.26, 36 cells, none slower; two sets of wide alternations x0.96 and x0.97;
literals on near-miss text **x2.37, 82 of 243 cells slower, x302 at worst**, on 9 of 14 patterns: such text is full of the literal's rare byte.

**ASCII patterns under `-e utf8`** (20 English words, 37 corpus patterns, three ASCII texts): the two tables do the same. 20 of 171 cells
lose. Mean x0.42 on words, x0.48 on corpus patterns. The worst are `(?<=(?:a{1,300}){0}x|b{1,2})y` x7.1, and among plain words `second`
x1.95 on a web log. `x86_64` is x3.4 on English, from very little to little. Today such a compile searches the last byte whatever it is.

**One observation, counted before PAIR and not offered as a third table.** With lead bytes raised further, above any two continuation bytes together, (b) keeps
everything above and also wins caseless Cyrillic: 20 of 20 Russian words, mean x0.20; 14 of 20 Greek, 2 lose, x1.8 at worst. Those words were chosen after
the `(?i)москва` cell was seen, so this illustrates and does not test.

### By regime

`(?<=é)e` stands for a non-ASCII lookbehind; `none` is instructions per byte of text without a table.

| pattern, `-e utf8` | text | none | (a) | (b) |
|---|---|---:|---:|---:|
| `(?<=é)e` | English; French; German | 3.08; 4.10; 4.39 | x0.03; x0.50; x0.23 | the same |
| | `e~` repeated | 17.5 | x0.01 | the same |
| | `é~` repeated | 0.09 | x277 | the same |
| | key=value lines; random printable; random characters | 3.00; 0.58; 0.09 | x0.03; x0.16; x1.10 | the same |
| `Москва` | Russian; random characters | 1.41; 0.80 | x1.36; x0.66 | x1.00 |
| `ตลาด` | Thai; random characters | 0.50; 0.65 | x19.8; x0.78 | x1.00 |
| `日本語` | Japanese; random characters | 0.19; 0.61 | x2.09; x0.96 | x1.00 |
| `café` | French; English; random printable | 0.77; 0.10; 0.09 | x0.59; x8.4; x6.6 | the same |

### Code, generator, switch

**Generator.** `third_party/ucd-16.0.0/generate.py` gains one product: `src/findings/default.rxt`, whole. It reads the file, keeps everything
up to the second line that reads `freq` at bundle depth, and writes the block after it to the end of the file. With one block it appends the second (the first run, since today's file has one); with two it
replaces the second; with more it refuses. There is no marker comment, because a comment inside a bundle is a parse error. Its other inputs are
`UnicodeData.txt` and the first block's ASCII rows. One constant, `SHARE = 30`. It computes in integers.
`--check` compares, as for its other products; `--list-products` names the file. `PROVENANCE.md` names the product.

**Provenance.** The block says `source authored`: the kit must be told a prior, not a measurement. A named source would need `bytes`, and without
`fidelity synthesized` the kit would read the rates as measured. Because the source is `authored`, §12 of run_findings_tests.sh does
not check this block against its generator; `make test-uprops`, which runs `--check`, does. Its sandbox must copy `src/findings` too.

**Code.**
1. `freq` in `src/parse/rxt_schema.def` changes from AT_MOST_ONE to REPEAT. Two blocks serving the same (query, encoding) are still
   refused, by findings.md §2¶4's own rule.
2. `--list-analysis` prints two `#section freq`; each comment and provenance row gains its `serves` text. `--list-analyses` lists a kind once.
   Both keep printing the default's rates whatever the switch says: they list the store, not a compile.
3. The note "declares no query under -e X" asks a new question: does any link **other than the built-in default** answer? Otherwise it could never print again, since the default now
   answers both encodings. Its text becomes: "analysis 'A' declares no query under -e X; the built-in default's rates are used", or, with
   the switch, "...; every rate reader takes its no-information answer". For the note, "the built-in default" means only the link at the end of the chain (`PCREC_FIND_STOP_DEFAULT`): with `--analysis default` the caller named
   it and it answers, so no note is due. The stand-in excluded that link too and printed a false note there (`sw.txt`).
   **When the switch silenced the bundle the caller named** (`--analysis default -fno-default-rate`, either encoding), "declares no query" would be false. The text is then: "analysis 'default' is switched off by -fno-default-rate; every rate reader takes its no-information answer".
   **One new note under `-e byte`:** a bundle that serves utf8 only prints none today, because the default answers for byte and any answer counts. By the new question it prints one. It is in the spec hunks, and it gets a test.
4. **One identity rule, used by the note and by the switch** (r277 F9). A caller's bundle may `include <default>`, and then the built-in default is a link of the caller's own chain. The switch silences the built-in default **wherever it stands in the chain**, so such a bundle gets no rates from that link, and the note must say so:
   with the switch, every link that is the built-in default counts as not answering. Without it, only the one at the end of the chain does. Two test cases: such a bundle with the switch (stamp `none`, note printed) and without (the default's digest, no note).
5. `analyze/count.c`: `pcrec-analyze --dump-doc` keeps every block of a kind, in order, where today it keeps the last. Found by test-knowledge; it is product code outside `src/`.
   The structure has one slot a kind (`blocks[KIND__COUNT]`, `order[]`, analyze/analyze.h), so this changes the structure and its other users in count.c and main.c. A slot becomes a list of blocks, each with its `serves` line.
   `--check` checks each block by itself. `--merge` adds two blocks only when kind and `serves` are both the same, and otherwise keeps both. The renderer prints the blocks in file order. The three counters in main.c read the first block, which is all that `pcrec-analyze` itself ever writes.
6. **The prior's log** (D186 addendum 2: a changed default prior is logged, and the log is filed with the first such change; this is the first). New file `src/findings/DEFAULT.log`, on the model of `measure_store/DEFAULTS.log`: a line each with sequence, date, encoding, old digest, new digest, ruling, census. First row: `1`, the landing date, `utf8`, none, `6811cc0157aee659`, D215 addendum 2, and the mover list the build commits.

**Off switch, public by D195:** `-fno-default-rate`, `PCREC_NO_DEFAULT_RATE`: the built-in `default` answers no query. One test in
`find_derive_byte_rate_status` (src/core/findings.c), after the chain answers. "Built-in" is decided by identity, never by name alone: the link's stop is
`PCREC_FIND_STOP_DEFAULT`, or `PCREC_FIND_STOP_STORE` with the name `default` (`--analysis default` reaches it that way). A caller's own
file named `default.rxt` still answers. On both stand-ins: with the switch, 0 of 6,262 utf8 corpus patterns give other C than today's; `-I DIR` with a caller's own `default.rxt`, and `--analysis weblog`, keep their digests; `--analysis default` gives `none`.

**What moves**, of 5,756 utf8 corpus patterns that compile, on (b); with PAIR on both sides in the second column:

| what | (b) | (b), after PAIR |
|---|---:|---:|
| C moves | 898 | 890 |
| the same with KEEP on both sides too: 902 | | |
| the first `memchr` byte or another moves | 740 | 731 |
| `REQ_BYTE`; `REQ_RUN` (rarest member; tie-breaks) | 607; 502 | 607; 496 |
| `DFA_PREFILTER`, mostly from `offset-set` to `run-pinned` and from `memchr` to `handoff`; `DFA_PREFILTER_OFFSETS` | 236; 138 | 235; 137 |
| `REQ_WHY`; `REQ_HANDOFF` | 156; 131 | 155; 130 |
| `MEMFN_LIBC` (the kit's picks and forms); `RUN_WORDS` | 59; 15 | 59; 15 |
| `DFA_SCAN` (landmark admission and the landmark walk); `DFA_SCAN_EDGE` | 24; 1 | 23; 1 |
| `VM_RESEED`, from `adaptive` to `adaptive-dense` | 10 | 10 |
| `ENGINE_WHY`; `DFA_TABLE`; `DFA_START`; a member's own `REQ_BYTE`; `DFA_UNIFORM_FOLDS` | 2; 2; 2; 2; 1 | 2; 1; 1; 2; 1 |

(a) moved 936 and differs from (b) on 41 patterns. No engine choice and no accept or refuse moves.

**Who reads a rate.** All go through `find_derive_byte_rate_status`:

| reader | uses |
|---|---|
| the run choice, `req_byte`, the run pin (src/facts) | rarest member, tie-breaks by mass |
| landmark admission, set pick, run and byte leads, the walk's rarity row (src/gen) | mass, not member count |
| the hybrid retry's `adaptive-dense` row (src/gen) | mass times a fixed gap, against 1,000,000 |
| the kit's presence, finder and window code | picks, ranks, and the fixed `HORS_MIN` |
| the findings stamp, `rx_info.findings`, `--emit-facts`' why, both listings | text |

**Two fixed thresholds** (`adaptive-dense`, `HORS_MIN`) were fitted to byte-mode masses. A utf8 table holds ASCII at 27.8% of the mass, so ASCII reads 3.6
times rarer. The first does flip: on 10 patterns, 8 of which byte mode sends the same way. The two it does not,
`((?:a+){0}b)(?<=(?1))x` and `-{2,}(?!\b)\b`, cost x1.12 at worst over six texts. `HORS_MIN` flips too: `\b[a-z]{8}\b` goes from 21.3 to 7.1 instructions a byte on English, a gain. **No stamp shows it**; its sign in the C is a `_sh[256]` table. Re-fitting
either is not in this unit (D77); the trigger is a timed utf8 loss on a pattern whose stamp shows `adaptive-dense`, or whose C holds that table on one side only.

**Private-use characters.** 0xEE and 0xF4 get no row, so they read as the rarest bytes. With the table an icon-font character moves **to** its shared lead byte, away from its last byte: x1.94 on text full of icons. Accepted as a limit; raising
them would move the digest, so it is decided now or not at all.

**Bits.** This switch and SPAN's take the lowest positions never used (59 up). 24 stay free, above [IFACE-PUSH]'s trigger of 4. Only five positions were never used, 59 to 63; after these two, three are left, and any other free one was used before, so taking it is an abi step (D195 addendum 1).

### Tests

**Reds, from running the suites on (b)'s stand-in** (N itself passes each; some ran in review r277 or in rev 2):

| suite | what fails | cure |
|---|---|---|
| test-findings, whole: 1,566 lines | the next four rows are all of them | |
| §4 (2) | the utf8 stamp is a digest | expect the digest, as a literal; add the case with the switch, expecting `none` |
| §6 (1), "declares no query" | the note prints, the stamp is the default's | expect both; add the case with the switch |
| §14 (9) | `findings_ref.py` folds both blocks into one digest; row `prior-none` never fires | key blocks by encoding; one case takes the switch |
| §15 (1,554, one cause) | `c_pert.py` reverses both blocks' rows as one pool and adds a utf8 block of its own, now the second for utf8, so every compile is refused | reverse each block separately and add nothing. Run that way on (b) (`c_pert2.py`): passes, all floors held; `default/utf8` moves 130 artifacts, floor 26. Re-measure the utf8 floors |
| test-prechecks 3.6, 3.6r, 3.7c, 5.3, 5.8, 5.11: 8 lines | expect the last member under utf8 | keep each as is with the switch, and add its pair without |
| test-rxtsource `freq-two` (1) | two `freq` blocks are accepted | the case becomes two blocks for one encoding, still refused |
| test-lookaround, the blinded listings: 1 row of l1, 20 of l3 | the `why` cell says `rate:builtin-prior` for `rate:none(utf8)->rightmost` | a re-judgement, below |
| test-knowledge R5 (2) | `pcrec-analyze --dump-doc` keeps one block per kind and loses the first `freq` | **product code**: `analyze/count.c` keeps every block, in order. `findings_ref.py bundle-digest` takes the encoding |
| test-codegen, run_landmark_walk.sh (2), `a+b` | the picks have rates now | keep with the switch, add a pair without |
| test-memfn-finder, run_presence.sh (1), `(?:é.\|ü.){2,3}(?i:cat)` | the same | the same |
| test-cand-oracle, run_pres_picks.sh (3), `ba` and `x.*abc` | the same | the same |
| run_encoding_checks.sh, DD12a(i) (11) | see the pair check | see the pair check |
| tests/codegen/run_size_term.sh (came with lane/earlyrefuse2; read, not run) | it compiles `-e utf8 --analysis default` and wants the note exactly once; this design prints none | its witness names an analysis that serves byte only |

**The pair check** (run_encoding_checks.sh, DD12a(i)): 11 lines fail. It compiles each pattern for byte and for utf8 and allows the C to differ only in named places; several of its buckets, floors and the [K50] manifest exist
because only byte has a prior. Cure: its utf8 side takes the switch, so its inputs are exactly today's and every floor keeps its meaning. What it then no longer sees is an encoding condition that shows only when utf8 has rates.
So the build adds a second pass over the strict-identity pairs, **both** sides with the switch, which differ in the encoding alone; its exceptions are read once and named. No such pass was prototyped.

Green on (b)'s stand-in: test-registry (whole), test-memfn-deleg, run_facts_checks, test-encseam, run_startset_checks. Green on (a)'s only: run_offset_skip, run_vmhat_checks, run_dfa_stamps, run_product_emit, run_decline_pins, the blinded `l2_promise` table,
and the list "Green on both" in review r277, "Sections run by this round".
**Never run on (b)'s stand-in:** everything not named above; test-corpus, test-vm, test-prefilter, test-axes and mech on neither. **So the build's first step, before any cure is written, is a full `make test` and `make test-axes` on the stand-in**, and every red not listed here is explained first.
Two floors are expected to move there: the utf8 `-fno-offset-skip` floor (376) in `scripts/emit_sweep.py`, and tests/memfn/d3_floor.tsv lines `utf8`; both are planned re-pins. The switch's own arm needs new floors in `scripts/emit_sweep.py` for every engine, **for byte as well as utf8**, since it moves byte mode.

**The blinded listings** are never edited to suit. For each of the 21 rows someone other than the builder checks the row's own specification column against the new
listing. In all 21 the run, its K and its set are unchanged; only the source of the rate moves.

**Sabotage rows.** S3485 stops reaching: it needs `(?<=a)(b)\1x -e utf8` to list no run, and it now lists one. S311's anchor sits in the function this
unit edits. Known from the note, to be given the switch: S301, S308, S993, S995, S3450, S4535 (stop reaching); S461, S294 (go silent); S1094-S1097,
S458 (lose their tie). To find the rest, run on the build every row whose reach line, detector or witness has `-e utf8`, and compare with N. A row given the switch is re-run and must go red.

| plant | must be caught by |
|---|---|
| the switch is ignored | the switched utf8 stamp case |
| the switch also silences a named analysis | `--analysis weblog -fno-default-rate`, expecting weblog's digest |
| the switch tests the name only | `-I DIR` with the caller's own `default.rxt` and the switch: its digest is stamped |
| the switch tests the terminal only | `--analysis default -fno-default-rate`: `none` |
| the generator skips step 2 | the property check |
| the generator gives continuation bytes unequal rates | the property check, and the three-word check |
| the note ignores a default that a caller included | the two `include <default>` cases |
| `--dump-doc` keeps one block | test-knowledge R5 |
| two blocks for one encoding are accepted | test-rxtsource |

**Property check**, independent of the generator's code: read the shipped rates back and assert, for each lead byte of an assigned character, a rate no lower than any continuation byte
of any character that starts with it, recomputed by Python's own encoder; and 64 equal continuation rates. **Its home** is tests/findings/run_findings_tests.sh §1, and the block's digest is a literal in §4, `6811cc0157aee659`. It cannot see a wrong share or a wrong
weight: only the digest pin and `--check` do.

**Spec hunks:** findings.md §1 ("at most one data block per kind"), §8.1, §8.2, §8.5, §2¶7, §2¶4 (two blocks of a kind), §4's table, §5¶1, §5¶3, §5¶9, §6¶1, §6¶3, §9's table row on the note (both texts, and the new note under `-e byte`), and one sentence in §8 that the listings ignore the
switch; rxt_format.md §1.10 (`freq` repeats); tuning.md §2.27¶3, §2.35, §2.41¶8a, §2.43¶3c, §2.54¶2, a new axis section for the switch with its rows in §2 and §4;
match_api.md §6.3.10¶10.
**Other texts that become false:** third_party/CLAUDE.md step 3; the header of third_party/ucd-16.0.0/generate.py; tests/knowledge/CLAUDE.md and tests/findings/CLAUDE.md; lib/pcrec.h's comment at `PCREC_NO_REQ_BYTE` ("`-e byte` only"); the `adaptive-dense` row's description in the axis listing; the header of
`src/findings/default.rxt` ("the one bundle with no generator", "answers NONE") and its `description` line, which calls it the hand-assigned byte table (the generator keeps that line, so it is edited by hand); the header of `src/core/findings.c`; `src/findings/CLAUDE.md`; `src/opt/NOTES.md`; the products
column of `third_party/README.md`.
**Decision to record:** D160 is superseded in shape. It rated continuation bytes common and alike, and its addendum 1 asked for an order (two-byte lead, continuation, four-byte lead)
and an acceptance floor; the owner's choices of 2026-12-15 and 2026-12-21 (D215 addendum 2) replace both. (b) is close to D160's own text.
**At the landing** main files the kit request the note asks for: re-read register rows 31 and 32. [SPAN-PICK-UTF8] is re-scoped, not closed: it now has rates, and what is left of it is the known misses.
**Abi:** none (D207): the findings stamp takes a value of a form it can already take.

**Answers.** (b), on N: 890 of its 898 movers, 7.2 million cells, 0 differences
(5 are refused by libpcre2, 2 need a callout or a variable the driver lacks, 1 timed out). (a) gave the same on M. One pattern reads above the growth bar, `(?<=\1)(a{300})x` on text of `a` and `x`: x5.1 from 2 to 8 KiB. Rev 1 read it again to 32 KiB at x4.2: linear, with a start-up cost bounded by the pattern's 300.
**Stop numbers:** 1 answer difference; 1 pattern that newly grows more than x4.4 from n to 4n, re-read at four times the size before it counts; fewer than 100 movers (the block is not being read).

## SPAN: the run may start inside the lookbehind

**The choice's table**, first match. SPAN only INSERTS rows into RM's table, and like RM's it is walked by LAST-ROW-UNTESTED.

| # | row | condition | takes | from |
|---|---|---|---|---|
| 1 | `one-run` | the two candidates are equal | either | SPAN |
| 2 | `no-reentry` | the options rule a forward re-entry out | wide | RM |
| 3 | `landmark-free` | `!req_keeps` | wide | RM |
| 4 | `denied` | the off switch | consumed | SPAN |
| 5 | `no-rate` | no byte rate is served | consumed | SPAN |
| 6 | `no-landmark` | the consumed candidate states no run, no necessary byte has a static bound, **and the forward scan, if there is one, is not the attempt scan** (`PCREC_ENG_ATTEMPT`) | wide | SPAN (F-1) |
| 7 | `no-restart` | the artifact has a forward scan, and its machine cannot restart at the wide run's K (`req_k_reentry_sound`) | consumed | SPAN |
| 8 | `nothing-better` | among the wide run's positions **that a byte search can find** (the kit is asked), the cheapest at PAIR's price, the last on a tie, is not in the lookbehind; or there is none | consumed | SPAN |
| 9 | `holds` | the wide run still contains the consumed landmark, looked for **from its first consumed position on**: the consumed run as one stretch, or the picked necessary byte as an exact position | wide | SPAN |
| 10 | `landmark-out` | always | consumed | SPAN |

**What changed from rev 2, and why:**

- **Row 6 gained its last condition** (r277 F1). The attempt scan, used when a `^`, `\A` or `\G` can be reached inside the pattern, starts again at every position. On `(?<=key=).*d(?:$|^)` today's search looks for `d`, finds none and stops. With the wide run the kit drops that test, because `=` is rated rarer, and nothing ends the search.
  Loads on `key=ab ` at 2, 4 and 8 KiB: today 2,044, 4,095, 8,190; rev 2 2.1, 8.4, 33.5 million; now today's. The pattern then falls to row 7 and keeps today's C.
  On the ordinary scan, which reads the text once, the dropped test costs nothing of this kind.
- **SPAN avoids K199 and does not cure it:** `(?<=key=)[a-z]+[^#]*d(?:$|^)` is quadratic today through row 3, `landmark-free`, and stays so on the same C.
- **Row 8 is one rule, PAIR's, where it was two.** Rev 2 also refused a position that admits more bytes than the one searched today; the price now does that job and is less blunt. The corpus gains two movers by it, `(?:(?<=xw)a|(?<=yw)b)cd`, which now searches for `w`, and `(?<=foo)(?i)bar`; it loses none.
- **Row 8's condition is back, and the kit answers it** (r280 F10; D186: a losing regime narrows the row). The kit's byte searches can look for a position that is one byte, or two bytes that differ in one bit. Row 8 estimates the kit's pick, so it must leave the other positions out. Rev 3 did that with a private copy of the kit's rule (r278 F2), and rev 4 dropped the condition with the copy.
  Now the kit gets one function, `int mf_pos_findable(const uint8_t set[32])`, which returns its own `kit_pos_spelled`. src/facts does not include memfn.h, so pcrec reaches it by a door, `pcrec_memfn_pos_findable`: declared in `src/core/internal.h`, defined in `src/gen/memfn_sites.c`, as `pcrec_memfn_opts_check` is today. The comment at the rule in the kit's kit.h ("no host reads it") changes: a host may ask, and does not copy (D157).
  **What it changes against rev 4's text**, KEEP and PAIR on both sides, byte and utf8 with (b) alike:

  | lookbehinds | rev 4's text, no condition | with the condition |
  |---|---|---|
  | corpus, 6,262 | 44 and 41 movers | the same C |
  | `(?<=[=:] )host` and 8 more of 144 that end in a class | the wide run, for the same search and a longer compare: x1.06 in the mean, x1.14 at worst on six real files, x1.22 on crafted text | today's C |
  | 252 of 2,340 generated, as `(?<=key=)[;#]up` | today's C: `[;#]` looks cheap, though no byte search can find it, so row 8 says "nothing better" | the wide run: x0.51 in the mean over six files, x0.15 on English, x3.5 on the key=value file |

  So the text without it was wrong both ways. The counts in this section, rev 4's included, were made with the condition in force, so they stand.
- **Row 9 lost "with no landmark at all: yes".** Without a landmark the case is row 6's, or row 7's.

**The needed byte's test** (r277 F5; r278 F1, F2). `holds` and `no-landmark` keep the landmark's bytes **compared**. They do not keep every byte that is **tested** today: with the wide run the kit dropped the comma's test of `(?<=key=)on[a-z ]*,`, x211 on a text without a comma. Rev 3 had pcrec name one member as required, for row 9 only, and so lost it on row 6 and on a run led by a class.
**KEEP cures it in the kit, for every row, and the kept test is gone:** no recorded byte, no mixed needs, and `req_pres_spans` states what it states today. Against the round's own fix for rows 6 and 9:

| | byte | utf8 with (b) |
|---|---:|---:|
| generated lookbehinds that compile; SPAN moves | 2,340; 1,042 | 2,340; 1,002 |
| the kept test applies; KEEP gives the same C there | 408; **408** | 360; **360** |
| KEEP also keeps a test that the kept test missed | 136 | 119 |

Those are rev 4's counts, on its prototype. KEEP's corrected row emits other C on 258 of the 2,340 in byte mode, all on the VM with no forward scan. The same bytes are tested there on all 258, in another order. **Asked directly of rev 5's build:** of 1,150 movers in byte mode and 1,107 in utf8 with (b) (generated, class-ended and corpus), none drops a byte that today's C tests, except letters of the run itself, which the new run still compares (16 and 10). Without KEEP 384 and 346 do.

`(?<=id=)[a-z ]*,`, `(?<=key=)[a-z ]*,`, `(?<=key=)on[a-z ]*,` and `(?<=ref=)[;#]up[a-z ]*,`, on 1 MiB without a comma: 20.0 instructions a byte with SPAN alone, 0.09 with KEEP, 0.09 with the round's fix. What SPAN then costs on 60 of the generated movers, find-all, KEEP and PAIR on (counted again on rev 5's build):

| text | over today with PAIR, byte: mean, slower of 60, worst | utf8 with (b) |
|---|---|---|
| English | x0.10, 2, x1.24 | x0.12, 4, x1.17 |
| C source | x0.15, 0, x0.79 | x0.21, 0, x1.01 |
| web log | x0.26, 8, x2.52 | x0.34, 9, x2.63 |
| synthetic log | x0.26, 8, x2.16 | x0.51, 7, x2.03 |
| JSON | x0.23, 12, x16.5 | x0.41, 14, x4.18 |
| key=value lines | x1.04, 23, x37.3 | x0.89, 14, x36.4 |

In this sample "today" has no KEEP, so a few of the gains are KEEP's. On a fresh sample of 60 with KEEP on both sides: English x0.10 and x0.11, C source x0.19 and x0.19, web log x0.30 and x0.33, synthetic log x0.44 and x0.40, JSON x0.27 and x0.34, key=value x1.05 and x0.91; x37 at worst, `(?<=id=)(?i:t)e(\w)\1,` on key=value.
Rev 4 printed x0.81 and x0.70 for the key=value file, x14.6 at worst. The condition did not move them; **KEEP's corrected row did**, on 8 of the 60, all on the VM with no forward scan, as `(?<=te=)on(\w)\1,`. There the comma is REQUIRED and tested after the run, today as well. Rev 4's prototype tested it first, which the row does not (r280 F3). So such a search now reads the file by `=`, 8.75% of it: the accepted cause, linear.

**Rows 1-4 are exactly RM.** So with the switch nothing moves: measured, 0 movers in byte and in utf8 with a table.

**Row 5, `no-rate`.** Without rates the pick is the last position, so a wider run hands the search a byte nobody chose. Without this row (M), on English-like text and utf8 without a table, `(?<=Content-Length: )\d` was x71 and
`(?<=foobar)\d*x` x11. *Which compiles reach it:* `-e utf8` before TABLE lands; `-fno-default-rate`; an encoding no block serves; and a named analysis when no bundle on its chain serves the encoding and the default does not either
or is switched off.

**Row 8 is an estimate.** pcrec computes it, with the kit's "findable" and the shared price; the byte searched is the kit's choice (D157). A check counts the movers by `holds` whose emitted search is for a byte outside the lookbehind. On rev 5's build: 0 of 883 in byte mode (corpus 35, generated 796, class-ended 52) and 0 of 840 in utf8 with (b); 3 more corpus patterns in each stamp no search position. Pinned at 0. There is no margin on the rates and none was measured. Trigger to add one: a timed cell where the two rates are
within x1.5 and the wide run loses.

**Row 10** keeps today's search on the note's witnesses: `(?<=the )e[0-9]{1,3}xqz`, `(?<=te)(?:z.|.z)`, `(?<=foobarbaz)x.{0,3}quux`, `(?<=qz)(?:a.|.a)`.

**Limit: long lookbehinds.** A run holds 32 positions and the lookbehind fills them first. From 32 bytes on (11 Thai or Japanese characters) no consumed position is left, so row 10 keeps today's search. Stated in the switch's tuning.md
section; test `(?<=[a-z]{33}q)ab`.

**Moved below src/gen:** `req_k_reentry_sound` becomes a facts-layer predicate over (K, machine), called by row 7 and by NEXT's `handoff-reentry` row. `pf_emit_handoff` **keeps** its hand-written test: it is the independent check
on the predicate, and an unprimed DFA has no other.

**Fact edges** (SPAN's, not RM's): `req_whole_run` gains `req_set` and `req_set_maxoff` in facts.def, for rows 6 and 9, and both rows read them through `pf_ask`, so that a denied fact is seen as denied. The prototype has neither.

**The record it replaces** (r278 F9). D191 addendum 3 says that the lookbehind's run never displaces a landmark that a forward re-entry keeps. The landing files a new addendum: rows 6, 8, 9 and 10 replace that rule on machines that can restart; rows 2, 3 and 7 keep it elsewhere; its un-do trigger [L3-BYTE-LANDMARK-WIN] stays open, and [L3-CONS-REENTRY] is not used here.

**Off switch, public by D195:** `-fno-lookbehind-scan`, `PCREC_NO_LOOKBEHIND_SCAN`: row 4.

### What moves

**On the final prototype: 44 movers in byte mode** (38 by `holds`, 6 by `no-landmark`) **and 41 under utf8 with (b)** (35 and 6), the same with KEEP and without; 0 with the switch. The split below was read on rev 2's, which had the same patterns less two.

| | byte | utf8, (a) | utf8, (b) | utf8, no table |
|---|---:|---:|---:|---:|
| compiled patterns with a `(?` | 3,193 | 3,205 | 3,205 | 3,205 |
| movers | 42 | 40 | 39 | 0 |
| of them DFA / VM | 38 / 4 | 36 / 4 | 35 / 4 | 0 |
| by `holds` / by `no-landmark` | 36 / 6 | 34 / 6 | 33 / 6 | 0 |
| first searched byte changes | 29 | 26 | 25 | 0 |
| DFA movers that re-enter, before / after | 17 / 34 | 18 / 32 | 17 / 31 | 0 |
| lost a re-entry; engine or verdict changed | 0; 0 | 0; 0 | 0; 0 | 0; 0 |

Forced VM, in both encodings, and `-fno-req-handoff`: 0 movers. `--engine=vm -fprefilter`: 6, all by `no-landmark`.

**Answers:** every mover, and 156 chosen lookbehinds led by classes and non-ASCII letters, against libpcre2 at every start offset under byte, (a), (b) and the hybrids: 3.7 million cells, 0 differences, 0 newly growing.
3 patterns are refused by libpcre2.

**On rev 5's build,** the corpus movers, 120 generated ones, 60 class-ended and the everyday ones: 236 patterns in byte (751,308 cells) and 233 in utf8 with (b) (777,332), every start offset, 0 differences; 3 refused by libpcre2 in each.

**On rev 4's prototype,** 3,796 patterns were asked (the corpus's with a `(?`, and chosen ones), 207 moved: 204 compared at every start offset, 999,732 cells, 292,000 matches, 0 differences; 3 refused by libpcre2.

The generated patterns add 118 movers in byte mode: 1.2 million cells, 0 differences, 0 growing.

**Growth, by row and by kind of scan** (r277 F1). A corpus census cannot clear a row of growth, and cells per row were not enough either: rev 2 had them and missed the attempt scan. `rowshape.py` takes each row on each kind of scan it can reach, 672 pattern-and-setting pairs on three crafted texts, loads at 2, 4 and 8 KiB:

| row | default, ordinary scan | default, attempt scan | no forward scan | hybrid |
|---|---|---|---|---|
| `one-run` | 12 | 1 | 6; forced VM 14 | ordinary 5, attempt 4 |
| `no-reentry` | not in the grid (`-fno-req-handoff`) | the same | forced VM 202 | cannot: it can re-enter |
| `landmark-free` | 28 | 37 | 34 | ordinary 26, attempt 26 |
| `denied`, `no-rate` | not in the grid: they give today's C | | | |
| `no-landmark` | 16 | **excluded by its condition** | 9 | ordinary 9 |
| `no-restart` | 14 | 72 | cannot: no scan to restart | ordinary 36, attempt 55 |
| `nothing-better` | 3 | 0 | 6 | 0 |
| `holds` | 28 | cannot: that machine is not primed, so `no-restart` comes first | 23 | cannot: the same |
| `landmark-out` | 0 | 0 | 3 | 0 |

(Counts are pattern-and-setting pairs, byte and utf8 together; four on the compound artifact are left out. A 0 is a cell this grid did not reach.)

**Rev 5's build, on a new run of the same grid** with `(?<=[=:] )`, `(?<=[ab]c)` and `(?<=key[=:])` added: 1,065 pattern-and-setting pairs, 146 moved, 438 texts, **0 newly growing**. It reaches `nothing-better` 42 times, `holds` 95, `no-landmark` 51 (none on an attempt scan), `no-restart` 277.

**Rev 4's prototype adds no growth on any cell. Rev 2 grows newly on 26, all by row 6 on the attempt scan,** so the instrument sees the fault. `landmark-out` and `nothing-better` give today's C. Moves by `holds` cost up to x9 the loads on such texts (`(?<==)abcdefgh(\w)\1`) and stay linear. Some patterns are quadratic today and stay so, on the same C: K199's, a forced VM on r275's F1 shape, and VM patterns whose text holds the landmark throughout.

**Give-ups.** `(?<=therein)(?:[a-z ]|[a-z ][a-z ])*quux(\w)\1` on `quux#` and 40 `therein `: today 0 (no match, as libpcre2 with its limit raised); rev 1 -2, the step-limit error; rev 2 0, rev 5 0. The same for
`(?<=token=)(?:[a-z= ]|[a-z= ][a-z= ])*path(\w)\1`. Both are named answer tests.

### Cost by regime

**Rev 5's build** (KEEP and PAIR on both sides), against its own switch. Find-all, its corpus movers and the same 15 everyday lookbehinds as rev 3's table; every figure came out as in rev 4, 0 answers differ. A reading under 0.02 instructions a byte counts as 0.02.

| text | byte, 59 patterns: faster / slower, mean, worst | utf8 with (b), 56: faster / slower, mean, worst |
|---|---|---|
| English | 47 / 0, x0.44, x1.00 | 46 / 0, x0.43, x1.00 |
| C source | 47 / 0, x0.47, x1.00 | 46 / 0, x0.47, x1.00 |
| web log | 44 / 3, x0.59, x2.30 `(?<=: )true` | 43 / 3, x0.59, x2.30 |
| synthetic log | 45 / 2, x0.32, x1.55 | 44 / 2, x0.30, x1.52 |
| JSON (a file of this repository) | 43 / 3, x0.55, x3.05 `(?<=price: )\d+` | 42 / 3, x0.56, x3.00 |
| key=value lines | 20 / 19, x0.61, x7.58 | 19 / 19, x0.61, x7.46 |
| random printable | 23 / 7, x0.74, x1.07 | 22 / 6, x0.75, x1.09 |
| random bytes (rev 3's count) | 25 / 3, x0.70, x1.08 | not valid UTF-8, not run |

Searched line by line, the same patterns: x0.74 in the mean in both encodings, 30 of 413 and 31 of 392 slower, x2.7 at worst (`(?<=price: )\d+` on JSON).

These everyday patterns are not JSON lookbehinds. Of eight that are, six run slower on such a file, x47 at worst (rev 5's count; review r277 F2 had seven): `"` is 12.8% of it. `(?<="engine": ")vm` is a named timing cell for that reason (x46.9).

The tables below were counted on rev 2's prototype. The corpus movers added since are the two named above.

**Real files**, rev 2's count, find-all, the movers and 15 everyday lookbehinds fixed before the run:

| byte mode, first searched byte changes | movers (29): gain / even / lose | mean | everyday (11): gain / even / lose | mean | worst |
|---|---|---:|---|---:|---|
| English (this repo's guide) | 26 / 3 / 0 | x0.36 | 11 / 0 / 0 | x0.18 | x1.00 |
| C source | 26 / 3 / 0 | x0.35 | 11 / 0 / 0 | x0.32 | x1.00 |
| web log | 25 / 3 / 1 | x0.48 | 10 / 0 / 1 | x0.44 | x1.77 `(?<=item )done` |
| synthetic log | 26 / 3 / 0 | x0.18 | 10 / 0 / 1 | x0.15 | x1.55 `(?<=price: )\d+` |
| key=value lines | 11 / 4 / 14 | x0.45 | 3 / 0 / 8 | x0.87 | x7.58 `(?<=key=)[a-z]+` |
| random bytes | 11 / 16 / 2 | x0.63 | 6 / 5 / 0 | x0.79 | x1.08 |
| random printable | 9 / 13 / 7 | x0.67 | 6 / 4 / 1 | x0.74 | x1.07 |

Movers whose searched byte stays: none loses on any of these files; means x0.67 to x1.00.
The utf8 run under (b) reads the same on these files. On Russian and Japanese text, where Latin letters are rare, 15 of 25 movers lose a little (each under 0.1 instruction a byte), and `(?<=é)e` is x3.8 on Japanese.

**The losses where the byte changes have one cause:** the lookbehind's byte is commoner in that text than what follows it. `=` is 8.75% of the key=value file and 0.06% of the English one.

**Crafted texts**, a short unit repeated for 1 MiB, all five classes measured, byte mode / utf8 with (b):

| | text | patterns | gain | even | lose | median | worst |
|---|---|---:|---:|---:|---:|---:|---:|
| the byte changes | one 70-byte English sentence | 29 / 25 | 10 / 9 | 11 / 10 | 8 / 6 | 1.00 / 1.02 | 3.80 / 3.87 |
| | half of it the byte no longer searched | 28 / 24 | 27 / 23 | 1 / 1 | 0 / 0 | 0.01 / 0.01 | 1.00 / 1.00 |
| | half of it the byte newly searched (on nothing but that byte: about x400) | 29 / 25 | 0 / 0 | 1 / 1 | 28 / 24 | 193 / 198 | 204 / 209 |
| | the lookbehind, never what follows | 29 / 25 | 6 / 3 | 1 / 1 | 22 / 21 | 128 / 132 | 199 / 199 |
| | what follows, never the lookbehind | 28 / 24 | 23 / 22 | 4 / 1 | 1 / 1 | 0.01 / 0.01 | 5.02 / 5.02 |
| the byte stays | one 70-byte English sentence | 13 / 14 | 3 / 3 | 10 / 11 | 0 / 0 | 1.00 / 1.00 | 1.00 / 1.00 |
| | half of it the searched byte | 9 / 10 | 9 / 10 | 0 / 0 | 0 / 0 | 0.57 / 0.59 | 0.60 / 0.60 |
| | the lookbehind, never what follows | 9 / 10 | 8 / 9 | 0 / 0 | 1 / 1 | 0.57 / 0.59 | 1.14 / 1.27 |
| | what follows, never the lookbehind | 13 / 14 | 0 / 0 | 13 / 14 | 0 / 0 | 1.00 / 1.00 | 1.00 / 1.00 |

The sentence is rev 1's "English-like" text, and its x3.8 on `(?<=ab)(?i:cdef)` misled: it holds one `b` and no `f`. On real English that pattern is x0.45.

### Tests

A row's witness must get a different answer from the rows below it, or disabling the row shows nothing (F14).

| row | pattern | before | after |
|---|---|---|---|
| `denied` | `(?<=item )done -fno-lookbehind-scan` | today's stamps | the same |
| `no-rate` | `(?<=Content-Length: )\d` and `(?<=foobar)\d*x` under `-e utf8`; from TABLE on with `-fno-default-rate` | today's stamps | the same |
| | the same with a named analysis that serves byte only: needs no switch until TABLE lands | today's stamps | the same |
| `no-landmark` | `(?<=abc)\d --engine=vm -fprefilter` (a hybrid, so row 7 would refuse it) | no run | `616263[30-39]` |
| `no-landmark`, **the negative** | `(?<=key=).*d(?:$\|^)`: the attempt scan; row trace `no-restart`, and loads at 2, 4 and 8 KiB of `key=ab ` | today's | the same |
| `one-run` | any pattern without a lookbehind, by the row trace only: its answer is the same as every row's below it | | |
| `no-restart` | `(?<=z)ee*` (an unprimed DFA); `(?<=(zq))bar` (a hybrid) | today's run | the same |
| `nothing-better` | `(?<=foo)bar` | `626172` | the same |
| `nothing-better`, **the condition**, both ways | `(?<=[=:] )host`; `(?<=key=)[;#]up` | `686f7374`; `[233b]7570` | the same; `6b65793d[233b]7570`, searched at `=` |
| `holds` | `(?<=item )done`, `((?<=qz)e)\1` | searches `d`, `e` | `m`, `z` |
| `holds`, by the price of a pair | `(?:(?<=xw)a\|(?<=yw)b)cd` | searches `c` | `w` |
| KEEP under `holds` | `(?<=key=)on[a-z ]*,`; `(?<=ref=)[;#]up[a-z ]*,` | tests `,` first | searches the lookbehind's byte and still tests `,`; loads on `key=on `, `key=` and `ref=#up ` as today |
| KEEP under `no-landmark` | `(?<=id=)[a-z ]*,` | the same | the same, on `id=on ` |
| `holds`, the negative pair | `(?<=qx)a.{3}x` beside `(?<=qz)a.{3}x` | today's run | the same for both, by `landmark-out` |
| `landmark-out` | the four witnesses of row 10 | today's run | the same |

Named answer tests: the two give-ups. Named growth tests: `rowgrow.py`'s cells and `rowshape.py`'s grid, with `(?<=key=).*d(?:$|^)` first and then r275's four shapes.

**Reds, from running the suites on the prototype** (N passes each; the first five rows were run again on the final one):

| suite | what fails | cure |
|---|---|---|
| run_facts_checks `[facts-look]` | `(?<=foobar)\d*x` lists `666f6f626172`, expected none | new expectation; the old one moves to the switch. The comment above the table states the old rule |
| run_facts_checks `[facts-landctx]`: 3 rows of tests/lookaround/landctx_fixtures.tsv (`(?<=ab)c+`, `cd(?<=bcd)`, `(?:(?<=ab))+cd`), and through them its floor (19 of 22) and its planted copy | unit 4 states no context for a run that starts in the lookbehind (`not:k-neg`); its bytes are in the run now | the three rows take the switch, so the fixture keeps testing unit 4; three new rows state the default |
| run_prechecks `[5.12l]`, `(?<=ab)(?i:cdef)` | the check's own comment says no artifact restarts at K < 0 there | the arm it says is owed: at K < 0 the restart re-asks from the scan position less the size of K |
| test-memfn-deleg, 3 fails: `(?<=xy)abc+` in tests/memfn/c10_presence.tsv, and with it two of the check's own planted controls | the run starts at -2 | the row takes the switch, which gives the controls back; a new row states the default |
| test-lookaround, the blinded listings: 1 row of l1 (`(?<=nop)st`), 25 of l3 (24 on rev 2; the new one is A09, `(?<=foo)(?i)bar`) | the run now starts in the lookbehind | a re-judgement, below |
| not run, expected: the switch's own arm in test-axes | a new arm has no floor | a floor in `scripts/emit_sweep.py` (its pins of patterns that differ), read from the run |

Green on rev 2's prototype: test-rxtsource, test-encseam, test-findings, test-registry, run_startset_checks, run_vmhat_checks, run_dfahat_checks, run_decline_pins, run_product_emit, `l2_check`, run_offset_skip, run_encoding_checks, run_dfa_stamps (with RM's corrected guard; again on the final one); run_codegen_tests but for RM's `[SABAFTER]`; and r277's lists "Green on both" and "SPAN only, green".
**Not run on any SPAN prototype:** test-corpus, test-vm, test-prefilter, test-axes, mech, and every section neither list names. As for TABLE, a full `make test` and `make test-axes` on the prototype is the build's first step.

**The blinded listings** are re-judged, never re-pinned to suit: someone other than the builder checks each moved row against its specification column. In 22 of the 26 rows that column is empty or still true. In four it states
today's rule and SPAN breaks it: A06 `(?<=ab)cd` (`run:6364:0`), A09 `(?<=foo)(?i)bar`, A10 and A12 `(?<=é)x` (`nojoin`, all three). For those the contract changes first (facts_listing.md §4.1.2), and a blinded author derives the cells again from the new text.

| plant | must be caught by |
|---|---|
| each of rows 4 to 9 disabled, one at a time | its witness above |
| row 6 without its attempt-scan condition | its negative |
| KEEP's row is off | the three KEEP patterns above, by loads |
| row 8 without "findable" | the condition's two witnesses, each alone |
| `mf_pos_findable` answers yes to all; no to all | the first witness; `(?<=item )done`, which then keeps today's run |
| row 5 moved below row 6 | `(?<=foobar)\d*x` without rates |
| `holds` looks in the whole wide run | the negative pair |
| the moved predicate returns true for an unprimed machine | `(?<=z)ee*`: `pf_emit_handoff`'s own test refuses the compile |
| the start is taken as hit instead of hit + the size of K | the answer check |

Re-aimed: S3455, S3480 and S3484 at rows 2 and 3 (S3484 shows again now that `no-scan` is gone); S3405 at the moved predicate. S1707 and S1712 are not at that predicate and need nothing unless their lines change.
S3481-S3483 stay on AHEAD, which still calls `rb_top_landmark_free`.
**Spec hunks:** facts_listing.md §4.1.2¶8 (which run is listed, and that it can depend on the machine) and ¶8e (new with unit 4: the contexts of such a run), tuning.md §2.41¶8a, §2.57 (its timed rows marked as older than SPAN), match_api.md §6.3.7¶6 and ¶10 (`REQ_RUN` and `REQ_HANDOFF` may begin in a lookbehind on a default compile), tuning.md §2.41¶1, and a new
axis section for the switch with its rows in §2 and §4 and the 32-byte limit.
**Kit:** a request for `mf_pos_findable`, which main files at the owner's go: one function, no struct moves. It says what its answer means and that a host asks at compile time.
**Abi:** none (D207): the stamps take values they already take under `--engine=vm`; the switch uses a never-used bit.
**Stop numbers:** 1 answer difference; 1 lost re-entry; 1 mover under the switch; 1 newly growing cell; fewer than 10 patterns whose first searched byte changes. Here: 0, 0, 0, 0; 29 on rev 2's prototype.

## Registering the two switches

KEEP's and PAIR's are kit rows (`--memfn=no-lone-byte`, `--memfn=no-pair-price`) and take no bit; their list is in KEEP. Each of the two here needs all of: the macro in lib/pcrec.h; a row in src/core/axes.def (else the CLI refuses the spelling); the bit in `PCREC_FLAGS_KNOWN`, src/core/internal.h (else it is masked off at intake and does nothing); its place in the strategy
mask of `rx_info.flags`, masked, since neither changes an answer; two rows in `emit_predicate_axes`, src/dump/axes_dump.c, on the model of `req-run-fold`; `AXES_PIN` in run_registry_tests.sh (317 on N; the new value is read from the run);
tests/ci/cloud_axes_shards.tsv, regenerated; floors in `scripts/emit_sweep.py`, for each encoding and engine the switch moves; lib/CLAUDE.md; a CHANGELOG line.

| axis | rows | the row that carries the bit |
|---|---|---|
| `default-rate` | `served`: the built-in default answers where no named analysis does; `none`: denied, or no block serves the encoding | `served` |
| `lookbehind-scan` | `wide`: the run may start in the lookbehind (rows 6 and 9); `consumed`: otherwise | `wide` |

## The note's twelve items

1. **Rows, order, "machine built".** RM's and SPAN's tables. "Built" means the forward machine has states, or the machines are final. The choice reads the engine verdict, the options, the two candidates, primed, the rates and the set facts. It runs once per attempt.
2. **Derived facts.** `req_byte`, `req_landmark_maxoff`, `run_pin` and `landmark_ctx` ask `req_whole_run` as today, so they follow. With SPAN, `req_whole_run` gains two edges in facts.def, `req_set` and `req_set_maxoff`, both from the same walk: no cycle.
3. **Refined census.** "What moves" and "Cost by regime". Lists: `cen_S4_*.tsv`, plus the two patterns named under row 8.
4. **Cost row.** `landmark-out`, to the consumed run. Comparing rates there is not built (D77); [L3-BYTE-LANDMARK-WIN] stays open and is its trigger.
5. **Class-led runs under utf8.** The run ends where the lookbehind ends, and a lookbehind ends on a character boundary, so for every true match hit + the size of K is a boundary. A false hit can land inside a character only if the position
   sets admit a byte mix no character has; `emit_req_landmark_move` then rounds up to the next boundary, which skips no start. Checked in the 156 patterns above.
6. **Against unit 4's filter** (and KEEP's: a lone test states no context). Where the wide run is chosen its lookbehind positions are compared exactly. Unit 4 then states no context for the run, so what it would have checked **after** the run is no longer checked for the run; the set members keep theirs. Contexts filter and never prove
   (D198), so only speed can change; the counts above include it.
7. **Numbers, generator, switches.** TABLE's section and "Registering".
8. **Tests and NONE.** By TABLE's switch, or by a named analysis that does not serve the encoding.
9. **Regimes.** The verdict table. [L3-BYTE-LANDMARK-WIN]'s cell, `(?<=qz)(?:a.|.a)` on text full of `qz`, keeps today's C by row 10.
10. **Growth.** "Growth, by row and by kind of scan"; and every mover at n, 2n, 4n on four kinds of text.
11. **Spec hunks.** Per unit.
12. **The pre-scan's own guard** (`emit_unanchored`). A hybrid's machine is never primed, so row 7 keeps today's run on all 222 hybrids that reach it when the corpus is compiled with a forced prefilter. 23 take a run at K < 0: 17 by row 3, as today, and 6 by row 6 (none of the six is an attempt scan). All compile, because NEXT's row
    asks the same predicate and declines.

## Complexity

| walk or loop | bound in the pattern | bound in the subject |
|---|---|---|
| `rb_top`, twice | 2 x 2 rows x 32 positions | none |
| `holds` | 32 x 32 set comparisons | none |
| `no-landmark` | 256 bytes | none |
| `nothing-better` | 32 positions x 256, and 32 questions to the kit | none |
| KEEP's "implied" test | 32 positions x 256, once a site | the test it keeps reads the text once a search, up to the first hit |
| the generator | 155,000 code points, at development time | none |
| the emitted search | unchanged form; a hit costs at most 32 compared positions | linear, by the re-entry K192 fixed; checked by row and by kind of scan |

## Timing verdicts, fixed before the data

SPAN: before is the build with its switch set, after without. TABLE: the same with its own switch, so either way one binary and one difference, with PAIR on both sides. PAIR and KEEP: the same, each with its own kit row; PAIR with KEEP on both sides. RM is not timed.
**A cell whose C differs in the findings stamp only is not timed.**

**Each cell's class is computed from its file before any timing.** O and N are the percent of the file's bytes in the set the first search looks for, before and after; where nothing is searched for, the set is all 256 bytes. "The first search" is the one the necessary run's scan makes (`<PREFIX>_REQ_RUN`'s `@`), and the first `memchr` of the C only where there is none (r313 F20): the early test of a lone needed byte that runs before it does not give the class.

| class | condition, first match |
|---|---|
| same | the set is the same |
| pair | the set has more bytes after than before |
| new-dense / commoner | N above O, and N at least 5% / under 5% |
| old-dense / rarer | otherwise: O at least 5% and N at most a tenth of O / the rest |

| # | verdict | condition, first match |
|---|---|---|
| 1 | STOP | an answer differs |
| 2 | no verdict | the noise rule fails |
| 3 | no verdict | no old-dense, new-dense, real, random or population cell. A "real" cell is a **named** cell on a real file |
| 4 | STOP | a rarer or old-dense cell loses, or a same cell loses on a file that is not crafted: a loss the searched byte does not explain |
| 5 | STOP | fewer than half the old-dense cells gain x5 |
| 6 | STOP | the population's geometric mean is above x0.95 |
| 7 | to the owner, with every loss listed (O, N, ratio) | a cell loses by more than **1.5 times its counted ratio** |
| 8 | GO | otherwise |

- **Loses** means a ratio above 1.05. The counted ratio is the one from instruction counts, fixed in `cells3.txt` before the timing. A pair cell cannot give row 4; it can give row 7.
- **The drill** (`verdict3.py`): the design's own prediction ran first and gives row 8. Then 21 other constructed outcomes; together they reach all eight rows, and every one gave the row written beside it. One expectation was mine to correct: a single pair cell of x8.1 among two population cells moves the mean and gives row 6, so that outcome now has four more population cells.
- **Noise.** A cell is the median of 9 before/after pairs, the order alternating, at least 20 ms a run. Every file also gets three null cells, the same binary against itself. The run is good when at least **95% of the null cells lie within 0.97 to 1.03 and none outside 0.90 to 1.10**.
- **Re-reads.** A cell between 1.02 and 1.08, **and every cell that would give row 4**, is read once more with 27 pairs, and the second reading stands. No other cell is re-read.
- **Repeats.** A run without a verdict may be repeated twice. After the third the unit goes to main with the three null tables; no verdict is made from them. A run with a verdict is never repeated.
- **Not known:** the noise of this protocol on the quiet box. The two null limits are choices, not measurements. The first run's null cells are reported whichever way it goes.
- **Population** (row 6; never the named cells, or whoever picks them decides): TABLE, the 1,280 drawn words on their own language's file; SPAN, its movers and the 15 everyday patterns on the real files; PAIR, the 660 fresh caseless searches of `pairb.py`, **with table (b) given by `--analysis` on both sides**, since it lands before the table and moves nothing without rates, plus its 12 byte-mode movers on English, C source and the web log (13 until r313 F18: `(dog|cat|bird|fish)` moved by the run choice alone, and only in a stamp).

**Files.** `cells3.txt` lists all 47 with length, sha256 and address; a different hash voids the run. Nothing is taken from a working tree or from the box's own system files.

| files | address |
|---|---|
| English, C source, web log, synthetic log, JSON | `git show 98e1a5253:<path>`, cut as listed. The C source is a file SPAN edits, so only the named commit will do |
| 32 language texts | Common Voice, commit `bc5d2c4cc31f`, `server/data/<language>/sentence-collector.txt` (names tree `7a8ddd6eb`): the lines of `tables.py`, the even ones, 256 KiB. All 32 now have a hash. The text is not committed (D215 addendum 3) |
| key=value, random bytes, random printable | `spanreg.py`, seed 1221 |
| 7 crafted | the unit in quotes, repeated for 1 MiB |

**KEEP has its own verdict, first match**, because it is not a speed-up and the table above would stop it at row 6:

| # | verdict | condition |
|---|---|---|
| 1 | STOP | an answer differs |
| 2 | no verdict | the noise rule fails |
| 3 | no verdict | no cure, real, dense or population cell |
| 4 | STOP | a cure cell gains less than half of its counted gain, on a log scale: its ratio is above the square root of the counted one |
| 5 | STOP | the population's geometric mean is above x1.03: its 29 byte-mode corpus movers on the real files |
| 6 | to the owner, with every loss listed | a cell other than a cure loses (above x1.05) by more than 1.5 times its counted ratio, **or by more than the owner was shown**: above x1.65 on a real file, above x1.35 on dense text |
| 7 | GO | otherwise |

Row 6's second half is r280 F8's: with the first half alone a dense cell counted at x1.08 could lose x1.6 and read GO. The two limits are the question's x1.6 and x1.3 with their rounding.

| KEEP's named cell | file | kind | predicted |
|---|---|---|---:|
| `(?<=key=)[a-z ]*,` | `key=on ` for 1 MiB; key=value | cure | 0.006; 0.23 |
| `(?<=key=)[a-z]+[^#]*d(?:$\|^)` | `key=ab ` for 16 KiB | cure | under 0.001 |
| `q=[^&]*&`, the worst counted | English | real | 1.62 |
| `(?<=key=)[a-z ]*,`; `foo\d*,` | English | real | 1.00; 1.00 |
| `(?<=ab\|b)\d*e`; `(?<=ab\|b)a` | C source; JSON | real | 1.05; 1.04 |
| `foo\d*,` | `foo12,` for 1 MiB; the same with 48 other bytes between | dense | 1.08; 1.12 |

**The drill** (`keepverdict.py`): the counts give row 7, GO. With 18 other constructed outcomes all seven rows are reached, and each outcome gave the row written beside it.

**Named cells, PAIR**, table (b) and KEEP on both sides. The predicted column was counted on the ASCII bytes of the English and C source files, cut at 256 KiB; `counted.tsv`, which the verdict uses, is counted on the whole files, and the C source is another revision, so the two differ in the second digit (r313 F20). The counted population is 225 utf8 cells that move, x0.76, 60 slower, and 39 byte-mode ones, x0.68, 6 slower; every loss is to a commoner byte.

| pattern | file | O to N, % | class | predicted |
|---|---|---|---|---:|
| `(ab\|cd)e` | English; C source | 8.96 to 8.75; 7.16 to 7.05 | rarer | 0.96; 0.98 |
| | random printable | 2.07 to 1.04 | rarer | 0.34 |
| | `e~`; `c~` | 0 to 50; 50 to 0 | new-dense; old-dense | 106; under 0.01 |
| `a[\18]b` | C source | 0.05 to 0.94 | commoner | 2.44 |
| `(?i)ab(?-i:c)` | English; C source | 1.02 to 3.38; 1.10 to 3.00 | commoner | 1.50; 1.29 |
| `(?:x(?<=ax)\|y)cd` | English | 1.50 to 3.38 | commoner | 1.10 |

The table on these counts gives **row 8, GO** (`pairk.py`). Review r278 found one cell that would have stopped it, x1.07 with the same searched set. It is `(?i)belasısın` in Turkish: the price had made the kit call its test for a needed byte redundant differently. With KEEP on both sides its C no longer moves. The timing protocol is unchanged for the crafted files, which are the named unit repeated for 1 MiB.

**Named cells, SPAN.** The predicted ratios are counts on rev 4's prototype. Rev 5's build gives the same C for every one of them, and its own run over these cells and a population of 378 (byte) and 357 (utf8) gives row 8, GO, twice. `/L` is one search per line.

| pattern | file | O to N, % | class | predicted |
|---|---|---|---|---:|
| `(?<=status=)failed` | English; web log | 1.52 to 0.06; 0.64 to 0.26 | rarer | 0.17; 0.49 |
| | key=value; key=value/L; `status=~` | 0.70 to 8.75, twice; 0 to 12.5 | new-dense | 3.41; 1.94; 50.7 |
| `(?<=key=)[a-z]+` | C source; key=value | 0.46 to 0.49; 0.36 to 8.75 | commoner; new-dense | 0.62; 7.58 |
| `(?<=item )done` | English; web log | 2.73 to 1.93; 0.75 to 1.62 | rarer; commoner | 0.80; 1.77 |
| `(?<=ab)c` | English; English/L; random printable | 3.35 to 0.95, twice; 1.05 to 1.05 | rarer; rarer; commoner | 0.43; 0.81; 1.06 |
| `(?<=\xc3\xa9a)bc` | random bytes | 0.37 to 0.40 | commoner | 1.08 |
| `(?<=abc)\d` | English; C source | 5.53 to 0.95; 4.20 to 0.88 | rarer | 0.16; 0.19 |
| **the same as a hybrid**, `--engine=vm -fprefilter` | English; C source | 100 to 0.95; 100 to 0.88 | old-dense | 0.08; 0.07 |
| `((?<=qz)e)\1` (VM) | English; `e~`; `z~` | 8.67 to 0.11; 50 to 0; 0 to 50 | old-dense; old-dense; new-dense | 0.02; under 0.01; 197 |
| `(?<=Content-Length: )\d` | C source; `Content-Length: ~` | 0.60; 5.88 | same | 0.73; 1.14 |
| `(?<="kind": ")compile`; `(?<="engine": ")vm` | JSON | 0.40 to 13.05; 0.02 to 13.05 | new-dense | 14.8; 46.9 |
| `(?<=: )true` | JSON; web log | 0.96 to 3.63; 0.54 to 1.77 | commoner | 2.62; 2.34 |
| `(?<=key=)on[a-z ]*,` (**KEEP's test**) | English; key=value; `key=on ` | 4.69 to 0.06; 1.57 to 8.75; 14.3 to 14.3 | rarer; new-dense; rarer | 0.07; 1.00; 1.00 |
| `(?<=foo)(?i)bar` | English | 1.01 to 1.52 | commoner | 0.86 |
| `(?<=(?i:ab))done` | web log; random printable | 0.75 to 0.92; 1.07 to 2.11 | pair | 1.92; 3.06 |
| utf8 with (b): `(?<=é)e` | French; Japanese; `é~` | 2.44 to 1.48; 0.00 to 0.44; 33.3 to 33.3 | rarer; commoner; rarer | 0.47; 3.63; 0.51 |
| utf8: `(?<=status=)failed` | key=value; German | 0.70 to 8.75; 1.21 to 0.00 | new-dense; rarer | 3.38; 0.14 |

**Named cells, TABLE** (b).

| pattern | file | O to N, % | class | predicted |
|---|---|---|---|---:|
| `(?<=é)e` | French; German; `e~`; `é~` | 11.3 to 2.44; 12.5 to 1.27; 50 to 0; 0 to 33.3 | rarer; rarer; old-dense; new-dense | 0.50; 0.23; 0.01; 277 |
| `café` | French; English | 1.48 to 0.67; 0.00 to 1.52 | rarer; commoner | 0.59; 8.41 |
| `Straße`; `porzuć` | German; Polish | 12.5 to 0.46; 0.47 to 4.49 | old-dense; commoner | 0.07; 5.26 |
| `Москва`; `ตลาด`; `日本語` | its own | unchanged | same | 1.00 each; timed only if the C differs beyond the stamp |
| `x86_64` | English; key=value | 0.02 to 0.51; 2.00 to 0.00 | commoner; rarer | 3.38; 0.10 |
| `second`; `foo[a-z]+bar`; the same /L | English | 2.73 to 3.35; 4.27 to 0.95 | commoner; rarer | 1.21; 0.33; 0.69 |
| `\b[a-z]{8}\b` (`HORS_MIN`) | English | 68.8, unchanged | same | 0.34 |
| `error` | key=value; random printable | unchanged | same | 1.00; 1.00 |
| `(?i)hallábamo`; `(?i)Beğendiği`; `(?i)pójdzie` (**one byte to a pair**) | Spanish; Turkish; Polish | 1.73 to 1.45; 4.30 to 3.66; 0.54 to 4.50 | pair | 1.61; 1.70; 8.11 |
| `(?i)panną`; `(?i)récupère` | Polish; French | unchanged | same | 1.00; 1.00 |

**Predicted verdicts, by running the table on the counts:** SPAN byte **row 8, GO** (318 population cells, 262 faster, 26 slower, mean x0.41); SPAN utf8 **row 8, GO** (400 cells, 264 and 27, x0.49). TABLE (b) **row 8, GO**, from its named cells above and rev 2's population (x0.74, 27 of 1,280 slower, each to a commoner byte); it was not run through the script as one set.
Closest to a STOP: row 4, on a rarer cell that a noisy reading puts above 1.05.

## Order of the build

Main holds unit 4 and the K192 fix first. Each unit is its own go.

1. **RM**, two commits. LANDED (71e5379cc). Nothing below but SPAN needs it.
2. **Recount gate** (r275 F19), before each later unit, on main's own tip: the census, and rev 5's `mv.py` (movers of every unit), `k5.py` (KEEP: price, dense texts, growth, answers), `span5cost.py` and `grow5.py` (SPAN: price, answers, growth, give-ups), with `last.py` and `gen.py` of rev 4, on the prototypes. A mover count that differs from this text is explained before the build goes on.
3. **KEEP**, after the K192 fix has landed (without it two utf8 patterns turn quadratic), after the owner's yes to point 3 and to the exception to D212's hold, and after main files the kit request. The kit's row, pcrec's PRESENCE row and the pins land in one commit.
4. **PAIR**, after KEEP (without it `(?i:t)e +y` loses its test). The kit's change and pcrec's estimate land in one commit with their pins.
5. **SPAN**, after RM, KEEP and PAIR, and after the kit's `mf_pos_findable`. First step: the full `make test` and `make test-axes` on the prototype. It reaches byte mode only until TABLE lands. Its `no-rate` tests use plain `-e utf8`.
6. **TABLE**, after KEEP and PAIR. First step: the same, on the stand-in. It adds the switch to SPAN's `no-rate` tests, re-runs SPAN's census under utf8 (41 movers predicted), and times SPAN's utf8 cells.

5 and 6 can swap; SPAN's `no-rate` tests then use the switch from the start. If only one of KEEP, PAIR, SPAN and TABLE gets a go, KEEP can stand alone; the others need it.

**What each go briefing must list:**

- **KEEP:** the departure (accepted) and the kit request; the reply field `pres_lone` and `MF_CLASS_V` 12; "implied" by the tested stretch; no clause in the `pc` table; a row id that is not `P1`; 29, 51 and 25 movers (byte, utf8, utf8 with (b)) and 0 in the forced VM; the reds come from another form, so all suites run first on the row; one more `memchr` a search, x1.62 at worst on real files, x2 the limit, about x1.1 on dense text; the record on bar 4a; the owner's exception (D186) and the exception to D212's hold; K199 stays open; the switch, and that it makes P4's dead on two witnesses.
- **PAIR:** it needs KEEP; the departure (accepted) and the kit request; 13 byte-mode movers, 6 of 39 runs slower, x2.44 at worst; that no written criterion chose the price; its lead example still loses x1.6; the switch; the timing cells.
- **SPAN:** a row that reads the machine owes the swap argument (r281 F5: the guard proves the forward machine was built once, not that it is final); the condition in row 8 and `mf_pos_findable`, with its two witnesses; the move of `req_k_reentry_sound` (answer-identical, D191 addendum 2, with RM's two commits); about x400 on text of only the new byte; on JSON 6 of 8 JSON lookbehinds slower, x47 at worst (accepted, D221); four blinded contract rows change first; byte mode only until TABLE; the switch.
- **TABLE:** it needs KEEP, with `(?<=key=)[a-z ]*,` under `-e utf8` as the witness; the five "same byte" losses are its own; about 900 utf8 movers; the switch also changes `-e byte`; the note's new words and the new note; `pcrec-analyze` changes; D160 superseded; the prior's log; Polish loses; (b) was never timed; the switch.
- **All:** no full suite has run on any prototype. It is each build's first step.

## Standing questions

- **Regime.** Counts, not times: throughput, mostly few matches, one box, one compiler. Dense texts flip the sign, as the tables show.
- **Independent control.** Answers: libpcre2. Growth: loads counted by a driver that shares nothing with the emitter, shown able to fail on r275's F1, on r277's, and on KEEP's form C before the K192 fix. The censuses share the compiler with what they count: they size a population and prove nothing about answers. The table's words and its texts are
  different lines of the same source, and neither enters the table.
- **What a check here cannot see.** The per-block check behind the ruled 30% called any continuation byte good, so it could not see the Thai loss. The property check cannot see a wrong share. The growth cells see the scan kinds in their table and no other. No corpus pattern loses a needed byte's test by SPAN, so only named patterns guard that.
- **Regenerating the data.** The utf8 block moves on a new UCD version, a new constant, or an edit to the byte block's ASCII rows. Then the digest in every utf8 artifact's stamp moves, and the picks of about 900 corpus patterns. No abi event. SPAN's rows read the rates, so its utf8 movers move too.

## Questions for the owner

### Answered

- **`table-order`** (2026-12-21, D215 addendum 2): "lets go with b".
- **`dense-in-new-byte`** (2026-12-21, D186 addendum 4): "absolutely. We are only providing defaults. Users have the tools to analyze their subjects." It covers a loss explained by how common the new byte is in the text. It does not cover growth, another cause, or a moved answer.

What was asked was short in three places, and the record should have the right figures. On text of nothing but the new byte, either half is about **400 times** slower (rev 2 said 200 and 280, measured on text that was half that byte). On a real JSON file 6 of 8 everyday JSON lookbehinds run slower, the worst x47 (x46.9), and 2 about twice as fast (rev 5's count, results5.txt; r277 had 7 of 8).
How often, for what rev 2 did not give: lookbehinds under `-e utf8`, 61 of 343 slower, mean x0.48; the table, 27 of 1,280 words slower, mean x0.74. The owner was told about the 400 on 2026-12-21. For JSON the record says he was shown x12, on indented JSON; the x47 is a later count, and he accepted it on 2026-12-22 (D221).

### `pair-and-longer-compare`: ANSWERED 2026-12-22, yes to all three (D220)

For all units at once. Every figure in it was counted again on rev 5's build. Final text:

> **`pair-and-longer-compare`: may some searches get slower for three reasons you have not seen yet?** You can answer 1, 2 and 3 separately.
>
> You accepted that a search may lose on text full of the byte it newly looks for. I showed you x12 on JSON, and about x400 on text made of nothing but that byte. On real JSON the worst since is x47. Three other causes are left. All figures are counted work, not times.
>
> **1. Looking for a letter in both cases.** With the new UTF-8 table, `(?i)hallábamo` looks for `b` and `B`; today it looks for the first byte of `á`. The pair is rarer, but looking for two bytes costs about twice as much, so it runs 1.6 times slower.
> We now count such a pair double when we choose. Over 660 caseless words and phrases, the table alone makes 207 slower and 200 faster. With the double count it is 80 slower and 146 faster. The example above stays slower.
> Of the 80, 37 are the kind you accepted (x8.5 at worst), 38 are this kind (x1.7 at worst), and 5 belong to point 2.
> Without the table, 13 of our 6,262 test patterns change. On three real files that is 26 runs faster and 6 slower, x2.4 at worst.
>
> **2. The same byte, then a different or longer comparison.** `(?<=Content-Length: )\d` looks for the same byte as today, then compares the whole header name. On seven real files it got faster or stayed the same. On text made only of near misses it is up to x1.27 slower.
> The 5 searches from point 1 also find the same byte as today. With the table we then compare another part of the word, and turning down a false find takes longer. They are x1.7 slower at worst.
>
> **3. One extra look.** `(?<=key=)[a-z ]*,` can only match where there is a comma. For some patterns we skip looking for one first, and a text without a comma then costs 160 times the work it needs. We would now look first.
> The price is one extra look before each search. I tried 27 everyday patterns on 7 real files: the work fell by 30% on average, because the needed byte is often missing. Searching line by line it fell by 16%. The worst was x1.6, where today's search was almost free, and x2 is the limit. Where matches come every few bytes it is about x1.1, and x1.3 at worst.
> It just missed a limit I had set beforehand: x1.023 on one JSON file, against x1.02.
> It does not cure everything. One rare shape takes 12 billion instructions on 64 KiB, and still does if the byte stands at the end. That is a separate open bug.
>
> **If no to 1,** the table can ship without the double count, with the 207 slower searches. The lookbehind change must then be counted again. **If no to 2,** the lookbehind change and the table wait for a rule that avoids those cases. **If no to 3,** the double count, the lookbehind change and the table all wait, because each would skip the look in new places. So a yes to 1 needs a yes to 3.
> A caller can switch each change off, or supply their own rates.
> **My leaning: yes to all three.**

A yes to 3 is also the D186 exception for KEEP. The exception to D212's hold is asked with the build go (`search-choice-go`).

## Instruments

Paths inside the scripts point at each lane's scratch directory. Rev 5's, in `docs/dev/lanes/looklocdes5_evidence/`:

| file | does |
|---|---|
| `keep_row.diff` | KEEP as review r280 built it, alone, on main plus the K192 fix and RM (the row id there is `PL`) |
| `span5.diff` | that row on rev 4's prototype, to rev 5: `mf_pos_findable`, its door, row 8, the `rdom` line |
| `lab5.py` | the arms, compiles and readings that the others share |
| `mv.py`, `d252.py`, `agree.py` | movers of every unit; what the condition changes; row 8's estimate against the kit's pick |
| `k5.py`, `j3.py`, `sw2.py`, `rdom.py`, `keepverdict.py` | KEEP: price, dense texts, growth, answers, named cells; bar 4a with and without the floor; the switch; the trace record; the verdict table and its drill |
| `span5cost.py`, `f252.py`, `grow5.py`, `span_verdict.py`, `nmc.py`, `lost.py`, `kv.py`, `deny.py` | SPAN: price and answers; the moves the condition gives back; growth and give-ups; the verdict table; whether a test is lost; the key=value file |
| `q5.py`, `same5b.py`, `same5c.py`, `two.py` | every figure of the owner's question; the five "same byte" searches; the two once without a cause |
| `results5.txt` | the printed results |

Rev 4's, in `docs/dev/lanes/looklocdes4_evidence/`:

| file | does |
|---|---|
| `cure_proto.diff` | rev 3's prototype to KEEP's (levers by environment; `CURE=G` is the design's form) |
| `cure_rule.txt` | KEEP's criterion with the time it was written, and its dated amendment |
| `lab.py`, `ag.py` | the arms and readings; answers against libpcre2 and growth of the corpus movers |
| `movg.py`, `price.py`, `exact.py` | movers; the price on real files; the two readings of the JSON bar |
| `gen.py` | the generated patterns (two draws): dense texts, real files, growth, answers |
| `last.py`, `k2.py`, `nm.py` | the four patterns, K199's shapes, the named cells |
| `pg.py`, `p4.py` | the row form against the first form; what P4 still decides |
| `spank.py`, `r8.py`, `r8g.py` | SPAN with KEEP against the round's fix; row 8 without the findable copy |
| `final2.py`, `pairk.py`, `tabg.py` | the later units counted again with KEEP on both sides; PAIR through the verdict table; TABLE's movers |
| `results4.txt`, `suites4.txt` | the printed results; which suites ran and every red |

Rev 3's, in `docs/dev/lanes/looklocdes3_evidence/`:

| file | does |
|---|---|
| `proto3.diff` | N to rev 3's prototype: RM, SPAN with row 6's condition, the price on both sides, row 8, the kept test (levers by environment) |
| `pair_rule.txt` | PAIR's two criteria, dated before their counts, with the results |
| `pair.py`, `pairb.py`, `psum.py`, `psumb.py`, `bymov.py`, `bymovb.py` | the pair counts on words, phrases and corpus movers |
| `keep.py`, `keepcost.py` | the kept test: who reaches it, loads, cost |
| `r8.py`, `r8b.py`, `fin.py` | row 8's forms; the final prototype on the texts |
| `ansgrow.py`, `growk.py`, `rowshape.py` | answers against libpcre2; growth by mover, by row and kind of scan |
| `tabmov.py` | TABLE's movers by stamp |
| `verdict3.py`, `cells3.py`, `cells3.txt` | the verdict table with its drill; the named cells, the files with sha256 and address, the predictions |
| `cpert_b.txt`, `suites3.txt` | §15 with its cure on (b); which suites ran on which stand-in |

Rev 2's, in `docs/dev/lanes/looklocdes2_evidence/`:

| file | does |
|---|---|
| `span2.diff`, `table2.diff` | the prototypes: N to SPAN rev 2 (RM inside; switch by environment), N to the stand-in table (a) |
| `mkflat.py` | both tables, from UCD, in integers |
| `tables_rule.txt` | the comparison rule, with its dated amendments |
| `tables.py`, `fa.c`, `tabsum.py`, `cvsum.py`, `tab_*.tsv` | the table counts and their summaries (`tables_result.txt`, `cvsum.txt`) |
| `regime.py`, `stamps.py`, `trans.py`, `dense10.py` | TABLE by regime; the stamps that move; the threshold flips |
| `corp.py`, `cen.py`, `cen_S4_*.tsv`, `sub.py`, `trap.py` | SPAN's movers by row; row 8's second half; the trap |
| `rmall.py`, `dead.py` | RM's identity over the whole corpus and over generated contradicting patterns (`ansdead.txt`: their answers) |
| `rowgrow.py`, `giveup.py`, `ans.py` | growth by row; the give-ups; answers and growth of the movers |
| `spanreg.py`, `reg.py`, `reg.c`, `regsum.py` | SPAN on real files; on crafted texts |
| `verdict2.py`, `cells.py`, `fl.c`, `cells.txt` | the verdict table and its drill; the named cells, their files and predictions |
| `sw.py`, `sw.txt`; `c_pert2.py`, `cpert2.txt` | TABLE's switch: today's C, identity, the note; §15 with its cure |
| `suites.txt` | which suites ran on which stand-in, and every red |
