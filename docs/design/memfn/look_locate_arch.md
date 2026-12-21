# [LOOK-LOCATE] + [UTF8-RATE] search a span by its rarest byte, and a UTF-8 rate table: architecture note

STATUS: DRAFT (lane looklocarch, opus, 2026-12-21). No build go.
FORM: full   (trigger: 6 existing decision sites change (S1-S3, S5, S10, S13); mechanisms added: a second statement of the necessary run (consumed beside widest); a second block in the default analysis)
TREE: `T=345f7b1b7` (lane/u4tri3: [FLIP-LOSSES] unit 4, not on main; the owner lands it first).   REQUIREMENTS: D212 addendum 5; plan rows [LOOK-LOCATE], [UTF8-RATE] @main 5bd058388.   REGISTER READ: architecture.md register @5bd058388.

**On main** (merge-base 96f8bdae3): `memfn/src`, `src/facts/req.c` and `src/facts/kset.c` are the same as at T. What
differs is unit 4: `src/facts/landctx.c`, the context half of `req_pres_spans`, the `landmark_ctx` and
`lookbehind_descs` facts, and their trace and dump lines (S6 and S7 below do not exist on main).

Commands run from the repository root as `git grep -n ... $T`. "Probe" is
`docs/dev/lanes/looklocarch_evidence/probe.sh PCREC ENC "FLAGS" PATTERN...` with T's binary: it prints the `RX_REQ_*`
stamps and the literal bytes of the emitted `memchr` calls, in text order. "30% table" is `u8g2s30` of
`docs/dev/lanes/u8bench_evidence/analyses`, served with `-I DIR --analysis u8g2s30`.

## What this note found

1. **Most of [LOOK-LOCATE] is built, and switched off by one rule.** The run can already start inside a lookbehind,
   cross to the kit uncut, be searched at whichever byte the kit picks, and move the start by a negative K. The VM
   route does it today: `--engine=vm '(?<=é)x'` in byte mode searches 0xA9, `'(?<=qz)e'` searches `z`. Lookaheads do
   it on the DFA route too (`x(?=é)` searches 0xA9). On a default compile, `rb_top_back_displaces` (src/facts/req.c)
   withholds the wide run whenever the forward scan might re-enter and a nearer landmark exists.
2. **The reason for that rule has expired for most machines.** It protects against a forward re-entry at K < 0, which
   is unsound on an unprimed machine. A primed machine (U3) re-enters there soundly, and does today: `(?<=foo)` runs
   with `REQ_HANDOFF "-3"` and `DFA_PREFILTER "handoff"`. The rule's own comment names this as its trigger.
3. **The follow-up does NOT remove the accepted loss on `(?<=é)x` with the table the owner chose.** In the 30% table
   `x` (277 ppm) is rarer than 0xC3 (7,228) and 0xA9 (6,867), so searching all of `éx` still searches `x`. Measured,
   next section. This contradicts the premise under which the loss was called temporary: owner question
   **loss-stays**.
4. **The two halves are independent** and can each land and be measured alone.

### The loss, measured on five builds

`(?<=é)x`, `-e utf8`, instructions:u for 200 no-match searches of 1 MiB, subject construction included (gcc -O2,
dev box, one run each; a sign check, not a verdict;
`docs/dev/lanes/looklocarch_evidence/signcheck.sh`). "Wide run" is stood in for by `--engine=vm`, which has it today.

| build | half `x`, no `é` | half `é`, no `x` |
|---|---:|---:|
| main (before unit 4) | 0.085 G | 0.117 G |
| T (unit 4) | 3.739 G | 0.117 G |
| T + 30% table | 3.739 G | 0.117 G |
| T + 30% table + wide run | 3.949 G | 0.117 G |
| T + `u8t0` table (no UTF-8 mass) + wide run | 0.085 G | 2.150 G |

The last row does search a byte of `é`; the loss then moves to text full of `é`. One fixed table is wrong on some
text whichever way it is weighted. In the 30% table 15 ASCII lower-case letters are rarer than 0xA9 (b c f g j k m p
q u v w x y z) and 11 are commoner, so `(?<=é)e` DOES move to 0xA9.

## Goals served

- **Rule 1, one home per question.** "Which byte do we search for" is answered by the kit for the landmark and,
  separately, by the machine's start escape for the engine loop. The feature leaves one answer.
- **Rule 3, seams.** pcrec states a wider fact; the kit keeps the method (D157). No new field crosses.
- **Rule 4, remodels ride along.** Two answer-identical units land first.
- **Traded against: D186's per-regime bar.** Every pick change loses on text dense in the newly picked byte (probe:
  `(?<=qz)e` in byte mode, `q`-dense 4.15 G to 0.085 G, `z`-dense 0.085 G to 3.95 G). Such a regime goes to the owner
  (`flip-recovery-bar`), not into a narrowing.

## Requirements read

| requirement | what it fixes |
|---|---|
| D212 addendum 5 | unit 4 lands with its loss; this follow-up is [LOOK-LOCATE] plus the table, `(?<=é)x` the test case; design review before a build go |
| D212 addendum 1 | the optimization hold, to which addendum 5 is read as an exception |
| the owner, 2026-11-18 (`context-producer-home`) | the search span reaches the kit with a negative starting index; one producer |
| the owner, 2026-11-06 | a lookaround's fixed part joins the ONE find-the-span choice set; negative lookarounds only veto at FINISH |
| D191.2 | the scan byte may come from ANY run position; the run crosses as one uncut span; `<PREFIX>_REQ_BYTE` stays a byte every match consumes |
| D157, D167 | the kit gets facts, never methods; admission of the landmark is pcrec's |
| D172, D168 and addenda | signed start offsets; one context producer |
| D186 and addendum 2 | the per-regime bar; the default prior is by encoding; changing it is a logged data event with its census |
| D198 (a) | hull positions may filter, never prove |
| D210 | scalar decides |
| [UTF8-RATE] rulings, 2026-12-15 | a FIXED table at 30%, from all of Unicode; structure reaches the kit only through the frequency table; internal key first |
| docs/spec/findings.md §2, §3a, §5, §6 | what a rate block may serve; that `-e utf8` has none by default |

**REQ-OPEN.** The bench's run of six tables (granted for 2026-12-17) has no result on record. It can change the
table's NUMBERS (S10), not where the table lives nor the span half.
**Not re-posed:** how many hull positions a filter may use is already with the owner; nothing here reads the answer.
**Vocabulary with no hit at T:** a utf8 default rate block; a run fact with two statements.

## Site map

| # | site | command (at T) | today | class | rule |
|---|---|---|---|---|---|
| S1 | `rb_top_back_displaces`, src/facts/req.c | `'rb_top_back_displaces' -- src` (2) | withholds the wide run when `fwd_reentry` and a nearer landmark exists | CHAIN->TABLE | one home; decisions are declared tables |
| S2 | `.fwd_reentry`, `pf_derive_req_walk`, src/facts/facts.c | `'fwd_reentry' -- src` (7) | PREDICTS re-entry from the options, before the engine or machine exists | CHAIN->TABLE (with S1) | one question, one primitive |
| S3 | `req_whole_run` and the facts derived from it (`req_byte`, `req_landmark_maxoff`, `landmark_ctx`, `run_pin`) | `'pcrec_fact_req_whole_run' -- src/gen` (26 lines) | ONE run, chosen in the walk | WIDEN | a shape states the inputs it covers |
| S4 | `req_k_reentry_sound`, `pf_handoff_applies`, src/gen/emit_dfa.c | `'req_k_reentry_sound' -- src` (9) | re-entry at K < 0 only on a primed machine | AS-IS | - |
| S5 | `rb_top_judged` | `git show $T:src/facts/req.c` | an UNSTATED one-position consumed run still blocks the wide one (finding F-1) | ROW | one question, one primitive |
| S6 | `req_pres_spans`, src/gen/emit_dfa.c | `'req_pres_spans' -- src` | the one statement to the kit: members, run at signed `omin`, unit 4's context | SHARED, already satisfied | one producer |
| S7 | src/facts/landctx.c | `git show $T:src/facts/landctx.c` | context left of a landmark at K >= 0; a run at K < 0 states none (`run=not:k-neg`) | AS-IS | - |
| S8 | `kit_pres_picks`, `kit_run_decide`, memfn/src/presence.c | `'kit_run_decide' -- memfn/src` | THE pick: rarest position of the stated run; context never enters it | AS-IS | D157 |
| S9 | `emit_req_move_open`, `emit_req_landmark_move`, `emit_req_handoff_rest` | `'emit_req_move_open' -- src` | the move from hit to start at either sign of K | AS-IS | - |
| S10 | src/findings/default.rxt | `git show $T:src/findings/default.rxt` | one `freq` block, `serves byte-rate when byte` | ROW (a second block) | data with its code |
| S11 | `pcrec_find_byte_rate`, src/core/findings.c | `'pcrec_find_byte_rate(' -- src/facts src/gen` (10) | the one accessor; none under utf8 | AS-IS, every reader moves | accessor |
| S12 | `hors_facts` (memfn/src/finder.c), `m_margin_holds` (window) | tests/memfn/decider_census.tsv | read NONE's uniform mass as a density | AS-IS; reached less often | register 31, 32 |
| S13 | `pcrec_run_pin`, src/facts/kset.c | `'pcrec_run_pin' -- src` (6) | the engine's `run-pinned` start row, built on the same run | SHARED (needs the CONSUMED run) | - |

## The five questions

### 1. How many places choose the byte, and which one should they share

At least eight (a floor: counted from the sites read, not from a shape):

| # | place | chooses among | reads rates |
|---|---|---|---|
| a | the walk's run choice, `rn_choice_rows` | whole runs | yes, as a tie-break |
| b | S1 | whether the wide run is stated at all | no |
| c | `pcrec_req_pick` | necessary bytes (`REQ_BYTE`, the member landmark) | yes |
| d | the kit's presence pick, S8 | run positions, or a member over the run | yes |
| e | `pcrec_run_pin`, S13 | the pinned run's scan position (DFA start row) | yes |
| f | the kit's window pick (`offset-set` start row) | core positions of the window | yes |
| g | the DFA start-escape rows (`memchr`, `first-memchr`, `byte-class`) | nothing: the machine's own first byte, so for a lookbehind its FIRST byte | no |
| h | the VM's `first-class` start scan | nothing: the start set | no |

Three more read rates to decide WHETHER to search, not for what: the re-entry admission, the landmark walk's margin,
and RETRY's `adaptive-dense`.

**They should share (d)**, through the row that already shares it: NEXT's `handoff-reentry`, where the engine loop
calls the pre-check's own search again. The losing case is (d) with (g): pre-check on `x`, loop on 0xC3. The
disagreement is not only utf8: `(?<=é)xy` in byte mode searches `x`, then 0xC3.

By route:

| route | today | with the wide run |
|---|---|---|
| DFA, primed | (d) on the consumed part; loop by re-entry, or by (g) where that is declined | (d) on the whole span, loop re-enters on it |
| DFA, unprimed | the same | re-entry at K < 0 stays declined: keep today's run |
| VM, no prefilter, forced | already the whole span | unchanged |
| VM, no prefilter, chosen by `auto` | withheld, because S2 predicts before the engine is known: `((?<=qz)e)\1` searches `e`, but `z` under `--engine=vm` | the same as forced |
| VM hybrid (its prefilter is never primed) | (g) or (e) on consumed bytes | keep today's run |

Census over the corpus (`docs/dev/lanes/looklocarch_evidence/withheld_census.py`; 854 distinct patterns with `(?<=`):

| | byte | utf8 | utf8, 30% table |
|---|---:|---:|---:|
| compiled | 720 | 725 | 725 |
| wide run withheld | 212 | 218 | 218 |
| of these DFA / VM | 142 / 70 | 144 / 74 | 144 / 74 |
| first search byte would move | 41 | 20 | 38 |
| artifacts searching two or more literal bytes (a ceiling for disagreement) | 30 | 103 | 29 |

The table alone removes most of the utf8 disagreements; the span is what moves the pick into the lookbehind.

### 2. Does unit 4's context already carry what the kit needs

No new seam fact is needed, but the carrier is the RUN, not unit 4's context.

- The run already crosses with a set per position, a signed `omin` and up to 32 positions, and the kit already picks
  from every position. `(?<=abcdefghijkl)x` works on the VM at K -12: a presence run has no 8-byte limit.
- Unit 4's context holds at most 8 positions, some of them hull, and the kit's rule is that context never changes the
  pick. Searching from it would mean lifting that rule and adding a reply saying where the scan byte lay.
- The two do not double up: when the run is wide, `landmark_ctx` says `run=not:k-neg` and states nothing. Unit 4 stays
  the filter wherever the run cannot be widened (unprimed machine, a gap between lookbehind and landmark, a member).

What is missing is on pcrec's side of the seam: knowing, when it states the run, whether THIS machine can use it.

### 3. What a hit on a lookbehind byte must give back

The kit gives back the run's first position, whichever byte it scanned for. pcrec turns that into a start. All of it
is emitted today for `(?<=foo)`:

- **Start.** Lower bound = hit + |K|. A hit too near the end to leave |K| bytes is a miss.
- **Matches starting inside the span.** The search for starts at or after `from` begins at `max(0, from - |K|)`, so a
  lookbehind that ends at `from` is found.
- **Reading before the caller's start.** Required: a lookbehind sees bytes before the start offset. The floor is 0,
  never the start offset.
- **Re-use.** A kept hit is stale only once `position - hit > |K|`, not when `hit < position`.
- **Character boundary (utf8).** A run of whole characters lands on a boundary; `emit_req_landmark_move` also rounds
  up. The design confirms this for a run that begins with a class position.
- **Soundness.** Re-entry at K < 0 only on a primed machine whose fresh-start fact holds. Sabotage S3405 is the
  counterexample, `(?<=foobar)\d*x`.

### 4. Where the UTF-8 table lives, and what moves with it

**Home:** a second `freq` block in `src/findings/default.rxt`, `serves byte-rate when utf8`. The format, resolver,
digest and kit offer need no code; `--analysis u8g2s30` exercises them today. A `cpfreq` block cannot express the
chosen rule. The 30% share and its generator are data with provenance (official Unicode data only).

**Readers:** the ten call sites of S11 and, through the offer, every kit pick, for EVERY utf8 pattern. Measured
already (docs/dev/lanes/u8rules_report.md): 1,893 of 13,175 compiling utf8 cases move (14.4%), most with ASCII-only
patterns, 0 answer changes.

**What else moves:**
- the `<PREFIX>_FINDINGS` stamp of every utf8 artifact that asks for a rate (`byte-rate=none` becomes a digest). Byte
  artifacts keep theirs: the digest is over the served rates;
- the listing's `why` (`rate:none(utf8)->rightmost`);
- docs/spec/findings.md §2, §5 and §6, which state that utf8 has none;
- **tests that use `-e utf8` as their way to reach NONE**: 13 files under tests/ name `none(utf8)` or
  `byte-rate=none` (74 lines), among them sabotages S301, S308, S314, S993, S995 and S4535. They need another route to
  NONE or they stop testing it silently;
- [SPAN-PICK-UTF8] is answered by this table, and its landing is the retiring trigger of register rows 31 and 32.

**Separating the two effects:** each has a switch today, so neither needs the other.

| effect | vary | hold fixed |
|---|---|---|
| table | `--analysis u8g2s30` against none, `-e utf8` | the binary (T) |
| span | the binary, before and after | `-e byte` (its table does not change), then `-e utf8 --analysis u8g2s30` on both sides |

### 5. Order, by dependency only

1. [FLIP-LOSSES] unit 4 (the owner's order; S6 and S7 are its code).
2. RM-1, then RM-2 (RM-2 reads what RM-1 stores), then the span unit.
3. The table depends on none of RM-1, RM-2 or the span unit, nor they on it. Its numbers wait on the REQ-OPEN result
   or a ruling to go without it.

## Register rows looked up

Search: the register table of architecture.md for each site's file, function and tag.

| row | why it matches | disposition |
|---|---|---|
| 10 (signed start offsets in `CandRow`) | its event IS [LOOK-LOCATE]; its missing bench cell is now `asr-lb-fixed` | NOT CARRIED: the form chosen keeps K in the run fact, no start-table row gains an offset, and the presence run has no -8 limit. Propose re-aiming the event at "a WINDOW-site locate at a negative offset" |
| 1 (rows carry their recover/finish action) | event names [LOOK-LOCATE] | not carried: no new act; `handoff-reentry` is reused |
| 21 (one home for "where the search resumes") | S4, S9 | not carried: the same re-entry form on more patterns, not a second form |
| 22 (asking cadence) | the re-entry admission reads the run's mass | not carried: the rule is unchanged, only its input widens |
| 24 (offset-bound family) | S3 holds two bounds after RM-1 | joins RM-1: both use `PfBound` |
| 30 (K-sign tests, noted deviation) | S9 | not carried: no new test of K's sign |
| 31, 32 (NONE read as a density, noted) | S12 | the table fires their trigger; the kit re-reads both at that landing |
| 37, 40, 41 (`fd_pres`, `kit_pres_picks`) | S8 | not carried: the kit's code is untouched |
| 47, 48 (deny mechanism, renderer interface) | the seam | not carried: no `MF_SITE_ABI` event |
| 56 (kit signed-offset index) | the signed-offset family | not carried: window_text.c and generic.c untouched |

**Proposed row (one).** Remodel: the kit may pick its scan byte from an EXACT context position. Shape rule: a shape
states the inputs it covers. Where: memfn/src/presence.c (the context rule) and the reply. Event: a bench cell whose
rarest byte is in a lookbehind separated from the landmark by a gap, or on an unprimed machine. Size M, an
`MF_SITE_ABI` event. Deletes: the rule that context never enters the pick, for exact positions only.
**Noted deviations proposed:** none.

## Remodels that land first

| unit | what changes shape | gate | size | checks that bind it | separable | deletes |
|---|---|---|---|---|---|---|
| RM-1 | the walk stores BOTH the best consumed run and the wide (BACK) run, with bounds and consumed extents; the accessor answers today's choice | no-mover: byte identity on both encodings and both engines, `--emit-facts` unchanged | S-M | `[facts-look]` in tests/codegen/run_facts_checks.sh; S3480-S3484, S3675-S3677 (anchored in the moved lines) | yes: nothing reads the second run | nothing alone; it exists for RM-2 |
| RM-2 | S1 and S2 become one declared choice, "which stated run is this machine's landmark", asked where the engine and machine are known; its rows first reproduce today's answer | the same | M | the same, plus S3405 and the KW-8 pick shadow | yes: rows equal to today's rule move nothing | the `fwd_reentry` prediction in facts.c and BACK's `displaces` cell |

Speed gate: byte-identical C is the proof for both.
Hazards for RM-2: `req_landmark_maxoff`, `landmark_ctx`, `req_byte` and `run_pin` derive from the run, so they must
derive after the choice; `run_pin` and the hybrid's `run-pinned` row need the consumed run whatever is chosen
(`((?<=foo)bar)` pins `bar` today); a compile that retries another engine must choose again. No code under src/opt
reads the run, so the later choice has no reader ahead of it (`'pcrec_fact_req_whole_run' -- src`: src/facts and
src/gen only).

## The general form and its siblings

**General form.** The necessary run is ONE span of position sets with a signed start and a consumed extent. pcrec
states the widest span this artifact's machine can restart from. The kit picks the byte. The first search and every
re-search are the same site.

With the widest sound span stated there is no cost choice left in pcrec between BACK and the consumed run: the wide
one contains the narrow one and the kit may still pick a consumed byte. S1's question becomes soundness, a machine
fact.

| member of the family | fit |
|---|---|
| L3 BACK (lookbehind + run) | is the form |
| L2 AHEAD (run + lookahead) | already on the DFA route; the lookahead half of [LOOK-LOCATE] needs no unit |
| unit 4's context | the same facts as a filter, where the run cannot be wide |
| [L3-BYTE-LANDMARK-WIN] | absorbed for primed machines: the kit picks by rate |
| [L3-CONS-REENTRY] | needed only for unprimed machines, which keep today's run |
| [L3-RUN-CAP], [L3-BACK-CLIP], [L3-CLASS-ONE], [L3-MEET-WIDE], [L3-NESTED-HEAD] | widen the producer; fit unchanged |
| [CTX-FACTS-NEG] | negative lookbehinds stay out: they only veto |
| [CAND-SPAN], [CTX-SIDES-PRODUCER] | read the same positions; no conflict |

**Finding F-1 (S5).** `(?<=foo)[ab]` states no run although nothing competes with `foo`: the consumed `[ab]`, one
position and below the 16-bit floor, is never stated yet counts as "a landmark to keep". `(?<=foo)[ab]*` does state
`foo`. The same rule stops [LOOK-LOCATE]'s own example, `(?<=\x00\x01)[a-z]+`, which searches 0x00, the lookbehind's
first byte. RM-2's choice sees only STATED runs, which corrects it as the feature's first mover. Class: a choice row
reading a value its own listing floor discards; one sibling was fixed (the running best, review r140), this is the
other.

**Unlocks.** (1) The `auto` VM route gains the wide run once the choice is asked after engine selection; trigger: the
span unit's census. (2) Scanning from exact context: the proposed register row.

## Seams

| seam | writer | readers | facts down | facts up | new calls | text round trip |
|---|---|---|---|---|---|---|
| facts -> gen, the run (LAYER) | req.c, one walk | RM-2's choice; `run_pin` | two runs, bounds, consumed extents | none | none against the layers | yes, `--emit-facts` |
| ir -> gen, `pcrec_dfa_primed` (LAYER) | src/ir/dfa.c | S4 today, RM-2's choice added | primed or not | none | gen calls ir, down | existing accessor |
| pcrec -> kit, the pre-check site (MODULE) | `req_pres_spans` | the kit's presence rows | UNCHANGED form; a longer run at a negative `omin` | the scan position and hit, as today | none | yes |
| analysis -> every rate reader | default.rxt | S11, then the kit | a utf8 table where there was none | none | none | yes, the file is text |

## What is deleted

- RM-2: the `fwd_reentry` walk parameter and its prediction; BACK's `displaces` cell; the duplicate "is there a
  landmark to keep" judgement for BACK.
- The feature: the second search of the engine loop, for each artifact that moves to the re-entry.
- The table: nothing. The NONE arms stay, for a caller's analysis that serves no utf8 rate.

## What the design step must decide

1. (S1, S2) RM-2's home: a new slot of the start table, or a choice in front of PRESENCE; and its row order.
2. (S3) How the four derived facts follow the choice, and what `--emit-facts` prints for the run not chosen.
3. (S4) The fail-fast census (D191 addendum 1): of the 142 / 144 withheld DFA patterns, how many are primed with the
   fresh-start fact. This count is NOT known here; if it is small, the span unit stops.
4. (S5) Whether F-1 lands with the span unit or as its own choice change.
5. (S9) A wide run beginning with a class position under utf8: the boundary argument.
6. (S7) That a pattern moving from unit 4's filter to the wide run loses no exact or hull position the filter tested;
   the run is clipped at 32 positions, the context at 8.
7. (S10) The table's numbers after the REQ-OPEN result, its generator and provenance; and how the owner's "internal
   key first" is met: `--analysis` is already a key, the shipped default would be the second step.
8. (S10) How tests reach NONE once utf8 has rates.
9. The regimes for D186's bar, at least: dense in the picked byte, dense in the byte no longer picked, neither.
10. The spec hunks: docs/spec/findings.md for the table; docs/spec/facts_listing.md and match_api.md for the run.

## Open questions for the owner

**loss-stays.** You accepted unit 4's loss on `(?<=é)x` as temporary, expecting this work to remove it. It will not,
with the table you chose.
- TODAY: with unit 4, text full of `x` and with no `é` is about 44 times more work than before it.
- EXAMPLE (run): add the 30% table and search all of `éx`: still `x`, because your table says `x` is rarer than either
  byte of `é`. The same text costs the same. A table that treats UTF-8 bytes as never seen does search `é`, and then
  text full of `é` is about 18 times more work.
- Recorded so far: "accept some losses; users can analyze their own text" ([UTF8-RATE], 2026-12-15) covers a wrong
  table guess in general. It was not said of this loss, which D212 addendum 5 calls temporary.
- LEANING: keep the 30% table, record this loss as the ordinary price of a fixed table (cure: `--analysis` on the
  user's own text), and build the follow-up for what it does give: one search instead of two, and the lookbehind's
  byte wherever it is the rarer one (`(?<=é)e`, `(?<=qz)e`).

## Standing questions (docs/design/CLAUDE.md)

- **Measurement regime.** Relevant. The numbers here are instruction counts on two or three synthetic texts, one run
  each: signs, not verdicts.
- **Independent control.** The census compares two compiles by one binary, so it shares the compiler with what it
  counts; it sizes a population and proves nothing about answers.
- **What moves when the data is regenerated.** Relevant to the table: question 4.

## Appendix: declared tables against the general form

| table | verdict |
|---|---|
| `rb_top_rows[]` (src/facts/req.c) | BACK's `displaces` cell leaves; AHEAD's stays |
| `cand_rows[]` PRESENCE, FIRST, NEXT, RETRY (src/gen/emit_dfa.c) | no new act; `handoff` and `handoff-reentry` gain patterns |
| `fd_rows[]`, `pc_rows[]` (memfn/src) | unchanged |
| the `PRE` row of tests/memfn/site_manifest.tsv | unchanged statement form |
| src/findings/default.rxt | one block added |
