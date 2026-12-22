# [LOOK-LOCATE] + [UTF8-RATE]: search a lookbehind by its rarest byte, and a UTF-8 rate table: the design

STATUS: PROPOSED rev 1, 2026-12-21 (lane looklocdes, opus). No build go. Not reviewed.
ARCHITECTURE: `look_locate_arch.md` rev 3 (ACCEPTED); site names S1-S14 and findings F-1 are its own.
UNITS: RM (the answer-identical remodel), TABLE (the rate table), SPAN (the lookbehind span).
TREE: **M** = main d90a67e4c merged with lane/k192fix f76ec83b9, which contains lane/u4merge bdb3c77eb. The merge
conflicts in docs, ledgers and test manifests only, never in `src`, `cli`, `lib` or `memfn`. The run walk and the run
choice (src/facts/req.c) are main's; `landmark_ctx` comes from bdb3c77eb; the kept gates from f76ec83b9.
Every number below was taken on M on 2026-12-21 unless a line says otherwise. Counts are `instructions:u`, one run,
gcc -O2, the dev box: signs, not verdicts. Instruments: `docs/dev/lanes/looklocdes_evidence/` (section "Instruments").

## Goals

| # | goal | for whom | measured by |
|---|---|---|---|
| 1 | No answer moves | every caller | 0 differences from libpcre2, every start offset, over every pattern each unit moves |
| 2 | No search turns quadratic | callers with large inputs | counted loads at n, 2n, 4n grow at most x2.2 and x4.4 on every moved pattern |
| 3 | A lookbehind's rare byte is searched for | callers whose lookbehind is rarer than what follows it | at least x5 less work on text dense in the byte no longer picked; no more than 5% worse on common text |
| 4 | A `-e utf8` compile knows which bytes are common | every utf8 caller | the first searched byte is no longer a script's shared lead or continuation byte; no loss over 5% on ASCII text |
| 5 | Either half can be refused, exactly | a caller who loses; the test suites | with the off switch set, the C is byte-identical to the C before the unit |

The order is the priority in a conflict. **Non-goals:** the pattern-driven raise of structural bytes (ruled out by the
owner, 2026-12-15); lookbehinds on machines that cannot restart early (unprimed, hybrids); picking from unit 4's
context; any change to the kit's code; closing [L3-BYTE-LANDMARK-WIN].

## Premise

- S1-S5 exist on M with the behaviour the note states.
- RM's prototype compiles 7,396 patterns (6,262 corpus patterns, 1,134 generated lookbehind shapes) to the same C and the
  same `--emit-facts` as M under each of ten settings: byte, utf8, utf8 with the 30% table, forced VM (both encodings),
  VM with a forced prefilter, `-fno-req-handoff`, `-fno-req-run`, `-fno-req-byte`, `-fno-req-run-fold`.
  0 differences, 0 internal errors (`ident.py M RM byte,utf8,u30,vm,vmu8,fpf,nohand,norun,nobyte,nofold`).

**Where this design departs from the accepted note:**

| the note says | this design | why |
|---|---|---|
| a second `freq` block needs no code | the schema refuses it: "a bundle has one 'freq'" | found by building it; one word of `src/parse/rxt_schema.def` changes (item 7) |
| SPAN deletes the option prediction and the carried judgement | both stay, as the first rows of the table | they are what makes the off switch and the no-rate case exactly today (item 1) |
| the table's switch gives back utf8's behaviour | the switch silences the built-in default for either encoding | findings.md §2¶3 forbids testing the encoding next to a rate (item 7) |

## RM: the run is chosen where the machine is known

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
| `consumed` | otherwise | consumed |

**Guard.** Asking before the forward machine exists is an internal error, as at S14: if the attempt has a forward scan
(chosen engine DFA, or a prefilter) and its forward machine has no states, the compile stops. "Has a forward scan" becomes
one inline accessor beside `Job.fit`, `pcrec_job_has_forward_scan`; `pcrec_artifact_has_dfa_scan` (src/gen) and
`pcrec_never_matches` (src/facts/kset.c) call it.

**Deletes:** `rb_top_back_displaces`, `ReqWalkParams.fwd_reentry`, `RbWalk.fwd_reentry`.

**Commits, each a no-mover:** (a) `req.c`'s `RB_ROW_SCAN` joins the shared first-row walker (register row 19); (b) the
choice, with its record started from `pf_req_run_none()` (register row 23).

**Tests.** The identity sweep above, re-run on the build. `make test-codegen`, `test-prechecks`, `test-lookaround`.
New: a check in run_facts_checks.sh that the table's row names, printed by a debug listing of the harness build, each
fire on at least one corpus pattern.
**Sabotage rows** (ids at the go):

| plant | must be caught by |
|---|---|
| the choice takes the wide run when `req_keeps` | `[facts-look]` in run_facts_checks.sh |
| the guard is removed and the scan-edge pass asks before the machine | a unit check that calls the fact on a fresh attempt |
| `req_restored` is dropped, so a restored arm is not listed | tests/lookaround/d27_l1/check_listing |

Re-aimed: S3455, S3480, S3484, S3677. Checked for reach: S3713 and S3715, which plant in `rb_top_judged`
(`python3 -I scripts/anchor_map.py src/facts/req.c:rb_top_judged`, and once per function touched).
**Spec:** none. **Abi:** none, the C is byte-identical.

**Census before the build:** done here: 0 of 7,396. Stop number: 1. A remodel that moves one artifact is not a remodel.

## TABLE: rates for `-e utf8`

**Data.** `src/findings/default.rxt` gains a second `freq` block, `serves byte-rate when utf8 via unigram`: rule G1+G2 at a
30% non-ASCII share, as in `u8g2s30.rxt`.

- G1: every assigned code point from U+0080 up, except surrogates and private use, weighs the same; each credits every
  byte of its UTF-8 form.
- G2: a lead byte's count is raised to the largest count among the continuation bytes that can follow it.
- The other 70% is the byte block's own ASCII half, rescaled.

**Generator.** `third_party/ucd-16.0.0/generate.py` gains one product: the text between two marker comments in
`default.rxt`. The rest of the file stays hand-authored. Its inputs are `UnicodeData.txt` and the ASCII rows of the byte
block in the same file. `SHARE = 30` is one constant. It computes in integers (`mkanalyses.py` uses floats, which need not
round alike on every box) and must reproduce digest `dfd200e9f5675d8f`, the one a build with that block stamps. `--check`
compares, as for its other products. `PROVENANCE.md` names the new product.

**Numbers can be swapped.** If `six-table-run` picks another share, `SHARE` changes, `make gen-tables` runs, and the
digest pins move. No code, row, field or spec sentence names 30%. If it picks a table without G2, one more constant does it.
No result is recorded in the bench's outbox as of 2026-12-21.

**Code.** (1) `freq` in `src/parse/rxt_schema.def` changes from AT_MOST_ONE to REPEAT. Two blocks serving the same
(query, encoding) are still refused, by findings.md §2¶4's own rule. (2) `--list-analysis` prints two `#section freq`
and two unlabelled provenance groups, and `--list-analyses` prints `freq,freq`; the listing gains the `serves` text on
each `#section freq` comment and provenance row, and lists a kind once. (3) The off switch, below.

**Off switch, public by D195:** `-fno-default-rate`, `PCREC_NO_DEFAULT_RATE`: the built-in `default` answers no query.
A named analysis still answers. One test in `find_derive_byte_rate_status` (src/core/findings.c), after the chain
answers: the answering link is the built-in one and the bit is set, so the status is NONE. It names no encoding. Under
`-e byte` it also gives tests a way to NONE that they do not have today. Measured by a prototype: under `-e utf8` with the
switch, 6,890 compiling patterns give M's C and M's facts exactly, 0 differences.

**What moves.** 936 distinct corpus patterns change their C under utf8. Of these 928 were compared with libpcre2 on 600
random subjects each at every start offset: 7.4 million cells, 0 differences. 5 are refused by libpcre2, 2 need a callout
or a variable the driver lacks, 1 timed out.

| `-e utf8`, 20 searches of 1 MiB, M instructions | text | no table | 30% table |
|---|---|---:|---:|
| `(?<=é)e` | English-like | 105.1 | 2.0 |
| | dense in `e` | 367.5 | 2.0 |
| | dense in `é` | 2.0 | 545.5 |
| `Straße` | English-like | 114.1 | 2.0 |
| | dense in `S` | 2.0 | 388.4 |
| `(?<=é)x` | English-like, `é`-dense, `è`-dense | 2.0 | 2.0 |
| | dense in `x` | 367.5 | 367.5 |

(2.0 means the search stopped at its first pre-check.)

**Tests: how a check reaches NONE** (item 8). By the switch. A stand-in build whose `default` carries the block was run
against the suites on M. M itself passes test-findings and test-prechecks. The stand-in fails:

| suite | what fails | cure |
|---|---|---|
| test-findings §4 (2) | the utf8 stamp is a digest | expect the digest; add the same case with the switch, expecting `none` |
| §6 (1), "declares no query" | utf8 now has an answer | the case takes the switch |
| §14 (9) | `findings_ref.py` folds both blocks into one digest; row `prior-none` never fires | the reference keys blocks by encoding; one case takes the switch |
| §15, C-PERT (most of it) | the perturber edits the wrong block | `c_pert.py` keys blocks by encoding |
| test-prechecks 3.6, 3.6r, 3.7c, 5.3, 5.8, 5.11 (4) | expect the rightmost member under utf8 | keep each as is with the switch, and add its pair without |

test-registry passes on the stand-in. **Not reached:** the rest of test-codegen, test-rxtsource, test-encseam,
test-lookaround, test-startset, and every sabotage row. To find the rest: apply `table.diff`, run `make -k test`, then
run the sabotage rows whose text names `none(utf8)` or `byte-rate=none`, or that plant in `src/core/findings.c`
(`grep -ln findings.c tests/mech/sabotages/*.sh`). Known from the note and to be given the switch: S301, S308, S993,
S995, S3450, S4535 (stop reaching); S461, S294 (go silent); S1094-S1097, S458 (lose their tie).
**The silent kind needs more than a green run:** each of those rows is re-run with the switch and must go red.

**Sabotage rows:**

| plant | must be caught by |
|---|---|
| the switch is ignored | the switched utf8 stamp case |
| the switch also silences a named analysis | a case with `--analysis weblog -fno-default-rate`, expecting weblog's digest |
| the generator skips G2 | the property check below |
| a second block for the same encoding is accepted | tests/rxtsource, a two-block refusal case |

**Property check**, independent of the generator's code: read the shipped rates back and assert, for each lead byte, a
rate no lower than any continuation byte that can follow it, with "can follow" recomputed from `UnicodeData.txt` by
Python's own encoder. It shares the data file with the generator, not the code.

**Spec hunks:** findings.md §2¶7, §2¶4 (two blocks of a kind), §4's table, §5¶1, §5¶3, §5¶9, §6¶1, §6¶3; rxt_format.md
§1.10 (`freq` repeats); tuning.md §2.27¶3, §2.35, §2.41¶8a, §2.43¶3c, §2.54¶2, a new axis section for the switch with its
rows in §2 and §4; match_api.md §6.3.10¶10. **Decision:** D160 is amended in form: a `freq` block, not `cpfreq`.
**Abi:** none (D207): the `<PREFIX>_FINDINGS` stamp takes a value it can already take. The switch uses a never-used bit
(item 7).
**Closes:** [SPAN-PICK-UTF8]; fires the triggers of register rows 31 and 32.

**Census before the build.** Counted: utf8 corpus patterns whose C moves, their answers, their growth. Stop numbers:
1 answer difference; 1 pattern that newly grows more than x4.4 from n to 4n, re-read at four times the size before it
counts; fewer than 100 movers (prediction 936: under a ninth of it, the block is not being read). Here: 0, 0, 936.
The re-read was needed once. `(?<=\1)(a{300})x`, on text of 31 `a` and an `x`, read x5.1 from 2 to 8 KiB and x4.24 from
8 to 32 KiB (4,306,458, 8,951,250 and 18,240,834 loads): linear with a start-up cost. It does x35 the loads it did
before, on text dense in both its bytes; the factor is bounded by the pattern's 300.

## SPAN: the run may start inside the lookbehind

**The choice's table.** SPAN only INSERTS rows into RM's table. RM's two rows stay first.

| # | row | condition | takes | from |
|---|---|---|---|---|
| 1 | `one-run` | the two candidates are equal | either | SPAN |
| 2 | `no-reentry` | the options rule a forward re-entry out | wide | RM |
| 3 | `landmark-free` | `!req_keeps` | wide | RM |
| 4 | `denied` | the off switch | consumed | SPAN |
| 5 | `no-rate` | no byte rate is served | consumed | SPAN |
| 6 | `no-scan` | the attempt has no forward scan (a VM chosen by `auto`, no prefilter) | wide | SPAN |
| 7 | `no-landmark` | the consumed candidate states no run and no necessary byte has a static bound; or its run has none and the wide run keeps a consumed position | wide | SPAN (F-1) |
| 8 | `no-restart` | the machine cannot restart at the wide run's K: `req_k_reentry_sound` | consumed | SPAN |
| 9 | `nothing-rarer` | the wide run's rarest position is not in the lookbehind | consumed | SPAN |
| 10 | `holds` | the wide run contains the consumed landmark: the consumed run as a contiguous stretch, or the picked necessary byte as an exact position | wide | SPAN |
| 11 | `landmark-out` | otherwise | consumed | SPAN |

**Rows 1-4 are exactly RM.** So with the switch set nothing moves: measured, 0 movers in byte and in utf8.

**Row 5, `no-rate`.** SPAN moves nothing under `-e utf8` until a table is served (0 of 3,205). Without rates the pick is
the rightmost position, so widening the run hands the search a byte nobody chose. My first version had no such row and
cost, on 1 MiB of English-like text without the table, x71 on `(?<=Content-Length: )\d` (it searched the space, not `C`)
and x11 on `(?<=foobar)\d*x`. Both are named tests of this row.
- *Which compiles reach it:* `-e utf8` before TABLE lands; `-fno-default-rate` after it; any later encoding no block
  serves. A chain always ends in `default`, so naming an analysis never reaches it.
- *What it needs carried from the walk:* nothing new. RM's `req_keeps` in row 3 already holds today's judgement, so it is
  kept, not deleted. No simpler form was found: without row 3, 17 patterns of the corpus lose the wide run they have.

**Row 9, `nothing-rarer`.** It asks pcrec's own pick, `pcrec_run_scan_index`, over the whole wide run. Evidence: without
it 128 byte-mode patterns move; with it 55. The 73 it removes keep their searched byte and gain only a longer
comparison: most paid 3 to 11%, `(?<=e{10})eeeeeqzx` x4.4 where the consumed part is common, and the best gained 15%,
except two run-pinned shapes (`(?<=xy)xy/users\d+`) that did x0.27 on text of near-misses. That gain is given up.
There is no margin: a position in the lookbehind must be strictly the pick, and a tie goes to the consumed part. No
margin was measured. Trigger to add one: a bench cell where the two rates are within x1.5 and the wide run loses.

**Row 11, `landmark-out`** is the note's cost row. Eight corpus patterns in byte mode. It keeps today's search on the
note's witnesses: `(?<=the )e[0-9]{1,3}xqz`, `(?<=te)(?:z.|.z)`, `(?<=foobarbaz)x.{0,3}quux` and `(?<=qz)(?:a.|.a)` do the
same instructions before and after on every text tried.

**Moved below src/gen:** `req_k_reentry_sound` becomes a facts-layer predicate over (K, machine); row 8, NEXT's
`handoff-reentry` row and `pf_emit_handoff` call it, and the last one's hand spelling goes.

**Off switch, public by D195:** `-fno-lookbehind-scan`, `PCREC_NO_LOOKBEHIND_SCAN`: row 4.

**What moves.**

| | byte | utf8, 30% table | utf8, no table |
|---|---:|---:|---:|
| compiled patterns with a `(?` | 3,193 | 3,205 | 3,205 |
| movers | 55 | 53 | 0 |
| of them, DFA / VM without prefilter | 40 / 15 | 38 / 15 | 0 |
| first searched byte changes | 30 | 27 | 0 |
| DFA movers that re-enter, before / after | 19 / 36 | 20 / 34 | 0 |
| lost a re-entry; engine or verdict changed | 0; 0 | 0; 0 | 0; 0 |

Forced VM and `-fno-req-handoff`: 0 movers. `--engine=vm -fprefilter`: 6, all row 7.

**Cost by regime**, movers' instructions after over before, fill subtracted, 1 MiB, three searches, byte mode. Texts are
a two-byte unit repeated, except English-like (a 70-byte sentence repeated).

| | text | patterns | better than x0.95 | within 5% | worse than x1.05 | median |
|---|---|---:|---:|---:|---:|---:|
| the byte changes | English-like | 30 | 11 | 11 | 8 | 1.00 |
| | dense in the byte no longer picked | 29 | 28 | 1 | 0 | 0.01 |
| | dense in the newly picked byte | 30 | 0 | 1 | 29 | 196 |
| the byte stays | English-like | 25 | 12 | 13 | 0 | 1.00 |
| | dense in the picked byte | 21 | 16 | 2 | 3 | 0.57 |

Summed over all 55 movers on English-like text: 488 M to 107 M. Of the 8 worse there, 7 are +6 to 8%; one,
`(?<=ab)(?i:cdef)`, is x3.8 (0.7 M to 2.5 M) because that sentence holds a `b` and no `f`. The worst same-byte loss is
`(?<=a)a(\w)\1` on the VM, x2.2 on `a`-dense text.

**Tests.** Per row, one pattern whose stamps show the row, and its pair under the switch:

| row | pattern | before | after |
|---|---|---|---|
| `no-rate` | `(?<=Content-Length: )\d`, `(?<=foobar)\d*x`, `-e utf8 -fno-default-rate` | today's stamps | the same |
| `no-scan` | `((?<=qz)e)\1` | searches `e` | `z` |
| `no-landmark` | `(?<=abc)\d`; `(?<=\x00\x01)[a-z]+` | no run; searches 0x00 | `616263[30-39]`; searches 0x01 |
| `no-restart` | `(?<=x)qzjv[a-z]*\d`, `(?<=(foo))bar` | today's run | the same |
| `nothing-rarer` | `(?<=foo)bar` | `626172` | the same |
| `holds` | `(?<=item )done`, `(?<=é)x` in byte mode | searches `d`, 0xC3 | `m`, 0xA9 |
| `landmark-out` | the four witnesses above | today's run | the same |

Answers: the movers against libpcre2 at every start offset (the driver of tests/litscan/gate_growth.py). Here: byte 55
movers, utf8 with the table 53, hybrids 6; 1.0 million cells, 0 differences; 3 patterns refused by libpcre2 in each of
the first two. Class-led lookbehinds are item 5.
**Sabotage rows:**

| plant | must be caught by |
|---|---|
| each of rows 4 to 10 disabled, one at a time | its pattern in the table above |
| row 5 moved below row 7 | the `Content-Length` test |
| row 8 always lets the wide run through | `(?<=x)qzjv[a-z]*\d` keeps its re-entry |
| the moved predicate returns true for an unprimed machine | S3405's check, re-aimed |
| the start is taken as hit instead of hit + the size of K | the answer check |

Retired: none. Re-aimed: S3455, S3480 and S3484 at rows 2 and 3; S1707, S1712, S3405 at the moved predicate;
S3481-S3483 stay on AHEAD, which still calls `rb_top_landmark_free`.
**Spec hunks:** facts_listing.md §4.1.2¶8 (which run is listed, and that it can depend on the machine), match_api.md
§6.3.7¶6 and ¶10 (`REQ_RUN` and `REQ_HANDOFF` may begin in a lookbehind on a default compile), tuning.md §2.41¶1, and a
new axis section for the switch with its rows in §2 and §4.
**Abi:** none (D207): the stamps take values they already take under `--engine=vm`; the switch uses a never-used bit.

**Census before the build.** Stop numbers: 1 answer difference; 1 lost re-entry; 1 mover under either switch; 1 newly
growing pattern; fewer than 10 patterns whose first searched byte changes (a third of the 30 seen here; below that,
eight rows and a flag are not paid for). Here: 0, 0, 0, 0, 30.

## The note's twelve items

1. **Rows, order, "machine built".** RM's and SPAN's tables above. "Built" means the forward machine has states. The
   choice reads the engine verdict, the options, the two candidates, primed, the rates and the set facts. It reads no
   start-table slot and no counterfactual deny. It runs once per attempt.
2. **Derived facts.** `req_byte`, `req_landmark_maxoff`, `run_pin` and `landmark_ctx` ask `req_whole_run` as today, so
   they follow the choice with no edit. `req_whole_run` gains two edges in facts.def, `req_set` and `req_set_maxoff`,
   both from the same walk, so there is no cycle.
3. **Refined census.** The "What moves" and "Cost by regime" tables. Lists: `cen_S2_byte.tsv`, `cen_S2_u30.tsv`.
4. **Cost row.** `landmark-out`, to the consumed run. A refinement by comparing rates is not built (D77);
   [L3-BYTE-LANDMARK-WIN] stays open and is its trigger.
5. **Class-led runs under utf8.** The run is a stretch of bytes that ends where the lookbehind ends, and a lookbehind
   ends on a character boundary, so for every true match hit + the size of K is a boundary. A false hit can land inside a
   character only if the position sets admit a byte mix no character has; `emit_req_landmark_move` then rounds up to the
   next boundary, which skips no start, since no match starts inside a character. Checked: 156 patterns (six
   non-ASCII or ASCII classes leading the lookbehind, plus the note's witnesses) against libpcre2. 100 move under utf8
   with the table and 47 in byte mode; 1.6 million cells, 0 differences, 0 growing.
6. **Nothing lost against unit 4's filter.** Where the wide run is chosen its lookbehind positions are compared exactly,
   and it holds up to 32 of them; unit 4's context holds 8. A lookbehind over 32 bytes is clipped at its far end, and the
   near 8 always survive. Hull positions the context would have filtered on are not in the run; they filter and never
   prove (D198), so speed alone can change. Members keep their own context. This is an argument from the code, not a count.
7. **Numbers, generator, switches.** TABLE's section. Bits: the two switches take the lowest positions never used (59 up,
   on M), not positions freed by D195, since re-using one needs an abi step and a CHANGELOG line. That leaves 24 free,
   above [IFACE-PUSH]'s trigger of 4. `--analysis` was the internal key; the shipped block is the second step.
8. **Tests and NONE.** TABLE's test table and the command for the rest.
9. **Regimes.** The verdict table below, with [L3-BYTE-LANDMARK-WIN]'s cell: `(?<=qz)(?:a.|.a)` on `qz`-dense text does
   the same work before and after (314.6 M), since row 11 keeps today's run.
10. **Growth.** Loads counted at 2, 4 and 8 KiB over each moved pattern on four kinds of text, with and without a
    match at the end. SPAN: 0 of 55, 53 and 6 grow. TABLE: 934 of 936 measured (2 need a callout or a variable the
    driver lacks); 1 needed a re-read at a larger size, in TABLE's census. The instrument can fail: a forced-VM
    `(?<=qz)[a-z]*7x` reads 1.06, 4.22 and 16.8 million. The note's third pattern, `(?<=te)(?:z.|.z)`, keeps today's
    run and stays linear.
11. **Spec hunks.** Listed per unit.
12. **The pre-scan's own guard** (`emit_unanchored`). A hybrid's machine is never primed, so row 8 keeps today's run on
    all 222 that reach it when the corpus is compiled with a forced prefilter. In that same sweep 23 hybrids do take a run at K < 0: 17 by row 3, as today, and 6 by row 7. All compile
    with no internal error, because NEXT's row asks the same predicate and declines, and their answers match libpcre2.

## Complexity

| walk or loop | bound in the pattern | bound in the subject |
|---|---|---|
| `rb_top`, twice | 2 x 2 rows x 32 positions | none |
| `holds` | 32 x 32 set comparisons | none |
| `no-landmark` | 256 bytes | none |
| `nothing-rarer` | 32 positions x 256 | none |
| the generator | 155,000 code points, at development time | none |
| the emitted search | unchanged form; a hit costs at most 32 compared positions | linear, by the re-entry K192 fixed; checked in item 10 |

## Timing verdicts, written before the data

First match; the rules were run on 11 constructed outcomes that reach every verdict (`verdict_drill.py`). A 5% band.
Before and after differ in one thing only: the binary for SPAN, the switch for TABLE.

| verdict | condition |
|---|---|
| STOP | an answer differs |
| no verdict | a regime has no cell |
| STOP (RM) | any cell moves more than 5% either way |
| STOP | a common text, a text dense in neither byte, or (TABLE) ASCII text loses more than 5% |
| STOP | fewer than half the cells dense in the byte no longer picked gain x5 |
| to the owner | a cell dense in the newly picked byte loses more than 5%, and `dense-in-new-byte` is not yet answered |
| GO | otherwise |

| cell | unit | regime | predicted, after over before |
|---|---|---|---|
| any three moved nothing | RM | any | 1.00 |
| `(?<=item )done`, English log | SPAN | common | 0.95 to 1.05 |
| `(?<=ab)(?i:cdef)`, English | SPAN | common | at risk: 0.8 to 1.5 |
| `(?<=ab)c`, English | SPAN | common | at risk: 1.00 to 1.08 (counts read 1.06) |
| `(?<=qz)e`, `q`-dense | SPAN | no longer picked | under 0.1 |
| `(?<=qz)e`, `z`-dense | SPAN | newly picked | over 10 |
| `(?<=qz)(?:a.\|.a)`, `qz`-dense | SPAN | neither | 1.00 |
| `(?<=é)e`, French text | TABLE | common | under 0.5 |
| `(?<=é)e`, `é`-dense | TABLE | newly picked | over 10 |
| `(?<=é)e`, `e`-dense | TABLE | no longer picked | under 0.1 |
| `foo[a-z]+bar`, English, `-e utf8` | TABLE | ASCII | at most 1.00 |

Predicted verdict of both: to the owner, then GO. SPAN's two cells at risk can turn it to STOP; the first remedy is then the
margin in row 9.

## Order

Unit 4, K192's fix, RM, then TABLE and SPAN in either order. SPAN first means it reaches byte mode only until TABLE lands.
SPAN is timed with the same rates on both sides. The go briefing lists RM's two commits and SPAN's move of
`req_k_reentry_sound` as the answer-identical refactors (D191 addendum 2).

## Standing questions

- **Regime.** Every count here is a no-match or one-match search over synthetic repeated text, throughput, on one box and
  compiler. The dense texts flip the sign, as the tables show. Timing must settle the 5% calls.
- **Independent control.** Answers: libpcre2. Growth: loads counted by a driver that shares nothing with the emitter,
  and shown able to fail. The censuses share the compiler with what they count: they size a population and prove nothing
  about answers. The table: the property check shares the data file, not the code.
- **Regenerating the data.** The utf8 block moves on a new UCD version, a new `SHARE`, or an edit to the byte block's
  ASCII rows, which it is computed from. Then the digest in every utf8 artifact's stamp moves, and the picks of up to 936
  corpus patterns. No abi event. SPAN's rows read the rates, so its movers under utf8 move too.

## Questions for the owner

One. `dense-in-new-byte`: may both halves lose on text dense in the byte they newly search for?

- *Example, SPAN.* `(?<=qz)e`, 20 searches of 1 MiB. On text full of `q` it goes from 661 M instructions to 2 M. On text
  full of `z` it goes from 2 M to 399 M. On English-like text it is 2 M both ways.
- *Example, TABLE.* `(?<=é)e` under `-e utf8`. English-like text 105 M to 2 M, text full of `e` 368 M to 2 M, text full
  of `é` 2 M to 546 M.
- *Why it cannot be designed away.* The compiler picks one byte without seeing the text. Whichever byte it picks, some
  text is full of it. The loss is bounded: the search stays linear.
- *Leaning: yes*, as an exception under D186 for both, because the byte chosen is the rarer one by the rates, each half
  has an off switch that gives today's code back exactly, and `--analysis` lets a caller supply their own rates. He
  accepted the same kind of loss on `(?<=é)x` (D212 addendum 6), but for that pattern only.

## Instruments

In `docs/dev/lanes/looklocdes_evidence/`. Paths inside point at the lane's scratch directory; edit `S`.

| file | does |
|---|---|
| `rm.diff`, `span.diff`, `table.diff` | the prototypes: M to RM, RM to SPAN (switch by environment), M to the stand-in table |
| `corp.py`, `ident.py` | the pattern population; C and facts identity of two builds |
| `cen.py`, `cen_S2_*.tsv` | the movers by row; their lists |
| `reg.py`, `reg.c`, `named.py` | instruction counts by regime; the named cells |
| `ans.py` | answers against libpcre2, and growth |
| `verdict_drill.py` | the verdict table over constructed outcomes |
| `ident_rm.log`, `table_ans.txt`, `table_reds.txt` | outputs quoted above |
