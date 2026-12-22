# [LOOK-LOCATE] + [UTF8-RATE] search a span by its rarest byte, and a UTF-8 rate table: architecture note

STATUS: ACCEPTED 2026-12-21 (the manager) at rev 3 (lane looklocarch3, sonnet), revised from reviews r268
(docs/dev/reviews/2026-12-21-r268-looklocate.md) and r271 (docs/dev/reviews/2026-12-21-r271-looklocate2.md). No build go.
FORM: full   (trigger: 8 existing decision sites change (S1-S5, S10, S11, S13); mechanisms added: a choice made once the engine and the machine are known, between two candidate runs; a second block in the default analysis)
TREE: `T=2e72a94bc` (lane/looklocarch2 = this note plus main 7681e1bd0; its `src`, `cli`, `lib` and `memfn` are main's).
REQUIREMENTS: D212 addenda 1, 5, 6; D191; D160; plan rows [LOOK-LOCATE], [UTF8-RATE]; all @T.
REGISTER READ: architecture.md register @T.

Commands run from the repository root as `git grep -n ... $T`. "Probe" is
`docs/dev/lanes/looklocarch_evidence/probe.sh PCREC ENC "FLAGS" PATTERN...`: it prints the `RX_REQ_*` stamps and the
literal bytes of the emitted `memchr` calls, in text order. "Today" numbers come from a build of T. "Wide" is a build
whose `rb_top_back_displaces` returns true (one line; r268's kit binary, built on unit 4's tree, whose `req.c` is the
same as T's). "30% table" is `u8g2s30` of `docs/dev/lanes/u8bench_evidence/analyses`, served with
`-I DIR --analysis u8g2s30`. All counts are instructions:u, one run each: signs, not verdicts.

## What this note found

1. **Most of [LOOK-LOCATE] is built, and withheld by one rule.** The run can already start inside a lookbehind, cross
   to the kit uncut, be searched at whichever byte the kit picks, and move the start by a negative K. The VM route
   does it today: `--engine=vm '(?<=é)x'` in byte mode searches 0xA9, `'(?<=qz)e'` searches `z`. Lookaheads do it on
   the DFA route too (`x(?=é)` searches 0xA9). On a default compile `rb_top_back_displaces` (src/facts/req.c)
   withholds the wide run whenever a forward scan might re-enter and a nearer landmark exists.
2. **That rule is a cost ruling (D191 addendum 3), and its cost has gone on most machines.** A forward re-entry at
   K < 0 is declined on an unprimed machine, so taking the wide run there trades a re-entry for a start-byte scan.
   On a primed machine (U3) the re-entry at K < 0 is allowed, and runs today: `(?<=foo)` has `REQ_HANDOFF "-3"` and
   `DFA_PREFILTER "handoff"`. The re-entry also needs the machine's fresh start proved (`DFACT_S0_STALE`), but a
   machine that fails it is refused at either sign of K (`(?<=zq)(?<!bzq)X(?:bzqX)*c`: `byte-class` today and wide),
   so for the choice of run "primed" is the whole test.
3. **Two questions are left, not one.** (a) May this machine use a run that starts before the match? A machine fact.
   (b) Which of two runs is stated when the wide one does not contain the landmark it replaces? A cost, and a
   declared row. The first draft said the wide run always contains the narrow one; that is false.
4. **This work does NOT remove unit 4's accepted loss on `(?<=é)x`.** In the 30% table `x` (277 ppm) is rarer than
   0xC3 (7,228) and 0xA9 (6,867), so searching all of `éx` still searches `x`. The owner has accepted the loss as
   permanent; the cure is the user's own `--analysis` (D212 addendum 6).
5. **Neither half depends on the other.** They are designed together (the plan row), and can land and be measured
   apart. Both wait for K192's fix: the table alone widens that hazard (below).
6. **One run value can cross the facts layer**, as D191 item 3 requires (question 6).

### What the wide run costs and gains, measured

`(?<=é)x`, `-e utf8`, 200 no-match searches of 1 MiB, subject fill included
(`signcheck.sh` with `signcheck_four_texts.c`, both in `docs/dev/lanes/looklocarch_evidence/`):

| build | half `x`, no `é` | half `é`, no `x` | `é` and `x`, never adjacent | many `é`, rare `x` |
|---|---:|---:|---:|---:|
| T (no unit 4) | 0.088 G | 0.052 G | 2.064 G | 2.060 G |
| unit 4 | 3.743 G | 0.052 G | 0.937 G | 0.047 G |
| unit 4 + 30% table | 3.743 G | 0.052 G | 0.937 G | 0.047 G |
| unit 4 + 30% table + wide run | 3.952 G | 0.052 G | 0.990 G | 0.047 G |
| unit 4 + `u8t0` (no UTF-8 mass) | 0.088 G | 2.863 G | 2.064 G | 2.071 G |
| unit 4 + `u8t0` + wide run | 0.088 G | 2.131 G | 1.068 G | 1.075 G |

- Unit 4 loses x43 on the first text and is 2.2 and 44 times LESS work on the last two. (D212 addendum 5's x25 is the
  same loss on another synthetic text.) A caller can also switch unit 4 off: `--memfn=no-pres-ctx` gives T's row back.
- On this pattern the wide run costs 5.6% more on the first text and gains nothing.
- One fixed table is wrong on some text whichever way it is weighted. All four shares of the chosen rule (2, 10, 30,
  50%) rate `x` below 0xC3, so no choice of share helps this pattern.
- In the 30% table 15 ASCII lower-case letters are rarer than 0xA9 (b c f g j k m p q u v w x y z) and 11 are
  commoner, so `(?<=é)e` DOES move to 0xA9.

Where the wide run gains, `(?<=qz)e` in byte mode (`signcheck_qz.c`, 200 searches): `q`-dense text 4.154 G to 0.085 G;
`z`-dense 0.085 G to 4.054 G; English-like letters equal.

### The hazard: a live quadratic search (K192)

Where the pre-check is a run plus a necessary byte outside the run, the engine loop's re-entry asks both again at each
run hit, and the byte's `memchr` runs to wherever that byte next occurs. It is on main today, without this feature.
`grow.sh` (same directory), one search:

| pattern, byte mode | 256 KiB | 512 KiB | 1 MiB | 1 MiB, `-fno-req-handoff` |
|---|---:|---:|---:|---:|
| `(?<=ab)ab[a-z]*q` (corpus) | 349 M | 1,375 M | 5,460 M | 21.5 M |
| `(?<=te)\d*(?:z.\|.z)` | 146 M | 566 M | 2,234 M | 22.5 M |
| `(?<=te)(?:z.\|.z)`, today | 4.4 M | 6.5 M | 10.7 M | |
| `(?<=te)(?:z.\|.z)`, wide | 146 M | 566 M | 2,234 M | |

The span half would widen it: the third pattern turns from linear to quadratic.

The table widens it too, with no change to the span: under `-e utf8` the rates add a necessary byte as a gate, and the
re-entry asks it again. `(?<=ab)ab[a-z]*q`, `-e utf8`, `abab ` repeated, last byte `q`, one search (`grow.c`, same
directory; lane/k192fix at 0937b0082 is not landed and carries unit 4):

| build | 256 KiB | 512 KiB | 1 MiB |
|---|---:|---:|---:|
| T, no table (today) | 11.8 M | 21.3 M | 40.4 M |
| T, 30% table | 660 M | 2,606 M | 10,363 M |
| lane/k192fix, 30% table | 15.1 M | 28.0 M | 53.7 M |

In T's corpus the shape is emitted by 4 patterns in byte mode and 3 in utf8 (a count of emitted text, not of slow
cases); with the wide run always stated, 8 and 3. Under utf8 the 30% table makes it 4, and table with wide run 8
(review r271's count).

**K192 is fixed by lane k192fix BEFORE either half.** Its fix is not designed here. **Requirement handed to the
design:** each half's gate runs its moved patterns at n, 2n and 4n, the table's movers under `-e utf8` and the span
unit's including the third pattern above.

## Goals served

- **Rule 1, one home per question.** "Which byte do we search for" is answered by the kit for the pre-check and,
  separately, by the machine's start escape for the engine loop. The feature makes these two one answer on the
  machines it reaches. The other choosers of question 1 stay separate; a register row is proposed for the family.
- **Rule 3, seams.** pcrec states a wider fact; the kit keeps the method (D157). No new field crosses.
- **Rule 4, remodels ride along.** One answer-identical unit lands first.
- **Traded against: D186's per-regime bar.** Every pick change loses on text dense in the newly picked byte. Such a
  regime is discussed with the owner (`flip-recovery-bar`) before any narrowing; where the row is not narrowed, the
  loss stands only as an exception the owner approves (D186 item 2).

## Requirements read

| requirement | what it fixes |
|---|---|
| D212 addendum 5 | the follow-up is [LOOK-LOCATE] plus the table, after unit 4, with `(?<=é)x` as test case. Unit 4 lands on a condition: the reach-dense cells timed 2026-12-22 show nothing new. That the follow-up is an exception to addendum 1's hold is the MANAGER'S reading |
| D212 addendum 6 | the loss on `(?<=é)x` is accepted as permanent; the follow-up goes ahead for its other gains; its build go is asked on the reviewed design |
| D191 item 2 | the scan byte may come from ANY run position; the run crosses as one uncut span; `<PREFIX>_REQ_BYTE` stays a byte every match consumes |
| D191 item 3 | a run outside the match is ONE run value, every reader raised together, never a second wider fact |
| D191 addenda 1, 2 | a fail-fast census before any build; then the remodels, then the feature; the go briefing LISTS the remodels |
| D191 addendum 3 | S1's rule. Undone by [L3-CONS-REENTRY] or [L3-BYTE-LANDMARK-WIN], "each re-measured against the base it then has"; the code comment adds a third trigger, a primed bench cell that loses for want of the wide run |
| D160 | the default utf8 prior is authored and script-neutral, and is a `cpfreq` block. Its addendum 1 sets an acceptance floor |
| the owner, 2026-12-15 (`utf8-table-form`, `utf8-weighting`) | a FIXED table at 30%, from all of Unicode; structure reaches the kit only through the frequency table; internal key first. The plan row adds, outside his quoted words: a public deny bit if it ships as default |
| manager's ruling, r268 F9 | the owner's fixed 30% table supersedes D160 addendum 1's floor (a manager's rule); D160 itself holds |
| manager's rulings, r271 F1 and F7 | order: unit 4, K192's fix, the remodel unit, then the table and the span unit in either order; the span half gets an off switch, public by D195 |
| the owner, 2026-11-18 (`context-producer-home`) | the search span reaches the kit with a negative starting index; one producer |
| the owner, 2026-11-06 | a lookaround's fixed part joins the ONE find-the-span choice set; negative lookarounds only veto at FINISH |
| D157, D167 | the kit gets facts, never methods; admission of the landmark is pcrec's |
| D172, D168 and addenda | signed start offsets; one context producer. Addendum 5's trigger does not fire: the walk stays the only reader of its item |
| D186 and addenda 2, 3 | the per-regime bar; the default prior is by encoding, and changing it is a logged data event with its census; on a blind compile the default table states no REGIME, so the kit's regime rows do not read it |
| D195, D207 | a mechanism that can be slower gets a public deny; a moved pick is no `abi` step |
| D198 (a), D210 | hull positions may filter, never prove; scalar decides |
| K189, D206 addendum 5 | the table's recorded job is to stop a lookbehind scanning a shared LEAD byte. The 30% table does that: `(?<=é)x` no longer scans 0xC3 |
| K192 | the hazard above |
| docs/spec/findings.md §2, §3a, §5, §6 | what a rate block may serve; that `-e utf8` has none by default |

**REQ-OPEN `six-table-run`.** The bench's run of six tables (granted for 2026-12-17) has no result on record. It can change
the table's NUMBERS (S10), not where the table lives nor the span half.
**Already built at T:** the signed run, its consumed extent, the kit's pick over it and the negative move (span_arms L3).
**Vocabulary with no hit at T:** a utf8 default rate block; a run chosen after the machine is built.

## Site map

| # | site | command (at T) | today | class | rule |
|---|---|---|---|---|---|
| S1 | `rb_top_back_displaces`, src/facts/req.c (the `displaces` cell of BACK's row in `rb_top_rows[]`) | `'rb_top_back_displaces' -- src` (2) | withholds the wide run when `fwd_reentry` and a nearer landmark exists; a cost rule (D191 add. 3) | CHAIN->TABLE | one home; decisions are declared tables |
| S2 | `.fwd_reentry`, `pf_derive_req_walk`, src/facts/facts.c | `'fwd_reentry' -- src` (7) | PREDICTS re-entry from the options, before the engine or machine exists | CHAIN->TABLE (with S1) | one question, one primitive |
| S2b | `.handoff`, same function, read by `rb_top_rg` | `-w 'handoff' -- src/facts/req.c src/facts/facts.c src/facts/facts_derive.h` (16 lines, comments included) | drops a lookahead's bytes from both runs under `-fno-req-handoff` | AS-IS: it reads a deny, the same for both candidates, and predicts no engine | - |
| S3 | `req_whole_run` and the facts derived from it (`req_byte`, `req_landmark_maxoff`, `run_pin`) | `'pcrec_fact_req_whole_run' -- src/gen` (26 lines) | ONE run, chosen in the walk | WIDEN (when it is chosen, not its shape) | a shape states the inputs it covers |
| S4 | `req_k_reentry_sound`, called by `pf_handoff_applies`; spelled a second time, by hand, as `pf_emit_handoff`'s internal-error test; both src/gen/emit_dfa.c | `'req_k_reentry_sound' -- src` (9); `'pcrec_bound_negative(kb) && !pcrec_dfa_primed' -- src` (1) | "may a forward re-entry start at this K": K >= 0, or primed | SHARED: from the span unit the choice asks the same question earlier | one question, one primitive |
| S4b | `decline_rows[PCREC_DSITE_RESEED]`, src/ir/dfa.c | `'decline_rows' -- src` (7) | the fresh-start half of the same admission, read by NEXT's row | AS-IS: refuses at either sign of K, so the choice need not read it | - |
| S5 | `rb_top_judged` | `'rb_top_judged' -- src` (4) | an UNSTATED one-position consumed run still blocks the wide one (finding F-1) | ROW | one question, one primitive |
| S6 | `req_pres_spans`, src/gen/emit_dfa.c | `'req_pres_spans' -- src` (9) | the one statement to the kit: members, and the run at signed `omin` | SHARED, already satisfied | one producer |
| S7 | src/facts/landctx.c | not at T; lane/u4merge | see "What unit 4's landing moves" | AS-IS | - |
| S8 | `kit_pres_picks`, `kit_run_decide`, memfn/src/presence.c | `'kit_run_decide' -- memfn/src` (22) | THE pick: rarest position of the stated run | AS-IS | D157 |
| S9 | `emit_req_move_open`, `emit_req_landmark_move`, `emit_req_handoff_rest` | `'emit_req_move_open' -- src` (5) | the move from hit to start at either sign of K | AS-IS | - |
| S10 | src/findings/default.rxt | `git show $T:src/findings/default.rxt` | one `freq` block, `serves byte-rate when byte` | ROW (a second block) | data with its code |
| S11 | the rate accessors, src/core/findings.c | `'pcrec_find_byte_rate(' -- src/facts src/gen` (10) and `'pcrec_find_set_ppm(' -- src/gen` (1, RETRY's `adaptive-dense`) | eleven readers; none gets a rate under utf8 | ROW for the default's off switch; every reader moves | accessor |
| S12 | `hors_facts` (memfn/src/finder.c), `m_margin_holds` (window) | tests/memfn/decider_census.tsv | read NONE's uniform mass as a density | AS-IS; reached less often | register 31, 32 |
| S13 | `pcrec_run_pin`, src/facts/kset.c | `'pcrec_run_pin' -- src` (5) | the engine's `run-pinned` start row, built on the same run | SHARED: reads the one run's CONSUMED extent | one run value |
| S14 | `pcrec_never_matches`, src/facts/kset.c | `'machines_final' -- src` (5; the code lines are in internal.h, compile.c and kset.c) | the precedent: a facts-layer answer that reads the finished machines and refuses to be asked earlier | AS-IS; the choice is the second of its kind (NEW-SEAM, below) | goal 3 |

### What unit 4's landing moves (lane/u4merge, abi 117)

`git diff $T...lane/u4merge -- src` touches 12 files. `src/facts/req.c`, `src/facts/kset.c`, `src/ir`,
`src/core/compile.c`, `src/core/findings.c`, `src/findings`, `src/gen/lmwalk.c` and `memfn/src` do not move, so S1, S2b,
S4b, S5, S8, S10, S12, S13 and S14 stand as mapped.

| site | what moves |
|---|---|
| S6 | `req_pres_spans` states a context left of each entry (8 positions at most) and reads the new fact `landmark_ctx`; its hits go from 9 to 11 |
| S7 | appears: src/facts/landctx.c, facts `lookbehind_descs` and `landmark_ctx`. A run at K < 0 states no context (`run=not:k-neg`); the members keep theirs (probe on unit 4's tree, wide: `120=2:[195]![169]!;run=not:k-neg`) |
| S3 | gains a fourth derived fact: `landmark_ctx` reads `req_whole_run`, so it too is derived after the choice |
| S2, S4, S9, S11 | same text and same counts; only neighbouring lines in facts.c and emit_dfa.c shift |

Lane k192fix edits the re-entry's text in src/gen/emit_dfa.c (S9's neighbour); re-check S4 and S9 once it lands.

## The questions

### 1. How many places choose the byte, and which one should they share

At least eleven (a floor: counted from the sites read, not from a shape):

| # | place | chooses among | reads rates |
|---|---|---|---|
| a | the walk's run choice, `rn_choice_rows` | whole runs | yes, as a tie-break |
| b | S1 | whether the wide run is stated at all | no |
| c | `pcrec_req_pick` | necessary bytes (`REQ_BYTE`, the member landmark) | yes |
| d | the kit's presence pick, S8 | run positions, or a member over the run | yes |
| e | `pcrec_run_pin`, S13 | the pinned run's scan position (DFA start row) | yes |
| f | the kit's window pick, at `offset-set` start rows | core positions of the window | yes |
| g | the DFA start-escape rows (`memchr`, `first-memchr`, `byte-class`) | nothing: the machine's own first byte, so for a lookbehind its FIRST byte | no |
| h | the VM's `first-class` start scan | nothing: the start set | no |
| i | the landmark walk, `pcrec_lmwalk` (src/gen/lmwalk.c, "THE CHOICE RULE") | top-level class positions: largest margin, then leftmost | yes |
| j | the attempt engine's `pred-memchr` (NEXT) | nothing: the predecessor byte | no |
| k | LOCATE's `cover` | the kit's window pick at a second site | yes |

Two more read rates to decide WHETHER to search: the re-entry admission and RETRY's `adaptive-dense`.

**(d) and (g) should share (d)**, through the row that already shares it: NEXT's `handoff-reentry`, where the engine loop
calls the pre-check's own search again. The losing case is (d) with (g): pre-check on `x`, loop on 0xC3. It is not only
utf8: `(?<=é)xy` in byte mode searches `x`, then 0xC3. (i) stays apart here because its build is declined on a primed
anchored machine (`PCREC_DSITE_LANDMARK`); [LANDWALK-WINDOW] is the row that would merge it.

By route:

| route | today | with the feature |
|---|---|---|
| DFA, primed | (d) on the consumed part; loop by re-entry, or by (g) where that is declined | (d) on the whole span, loop re-enters on it, unless the cost row keeps the consumed landmark |
| DFA, unprimed | the same | keep today's run (`(?<=x)qzjv[a-z]*\d` re-enters today, and would not with the wide run) |
| VM, no prefilter, forced | already the whole span | unchanged |
| VM, no prefilter, chosen by `auto` | withheld, because S2 predicts before the engine is known: `((?<=qz)e)\1` searches `e`, but `z` under `--engine=vm` | the same as forced |
| VM hybrid (its prefilter is never primed) | (g) or (e) on consumed bytes | keep today's run (`(?<=(foo))bar` would go from one search to two) |

**The fail-fast census** (`docs/dev/lanes/looklocarch_evidence/primed_census.py`, the rule forced open against today):

| corpus, encoding | compiled | run changes, DFA / VM | DFA that re-enter with it | of these, re-entered before too | lost a re-entry | old landmark not in the wide run (DFA) |
|---|---:|---:|---:|---:|---:|---:|
| T, byte | 720 | 139 / 69 | 105 | 84 | 0 | 11 |
| T, utf8 | 725 | 141 / 73 | 108 | 56 | 0 | 11 |
| T, utf8, 30% table | 725 | 141 / 73 | 105 | 87 | 0 | 11 |
| unit 4's tree, byte | 741 | **146** / 70 | **110** | 89 | **0** | 12 |
| unit 4's tree, utf8 | 746 | **148** / 74 | **114** | 60 | **0** | 13 |

Ruled large enough to go on (r268 F8, the bold figures). The VM column is mostly hybrids, which keep today's run: only 12
of T's in each encoding have no prefilter and would move. The DFA column is a ceiling, since unprimed machines keep
today's run too; the re-entry column is the closer count. Where a pattern re-entered before too, only the byte searched
can change: the first searched byte moves on 39 / 14 / 36 artifacts of T's corpus (byte / utf8 / utf8 with the table).
Artifacts that search two or more different literal bytes today: 30 / 103 / 29, a ceiling for disagreement; the table
alone removes most of the utf8 ones.

### 2. Does unit 4's context already carry what the kit needs

No new seam fact is needed, but the carrier is the RUN, not unit 4's context.

- The run already crosses with a set per position, a signed `omin` and up to 32 positions, and the kit already picks
  from every position. `(?<=abcdefghijkl)x` works on the VM at K -12: a presence run has no 8-byte limit.
- Unit 4's context holds at most 8 positions, some of them hull, and the kit's rule is that context never changes the
  pick. Searching from it would mean lifting that rule and adding a reply saying where the scan byte lay.
- Unit 4 stays the filter wherever the run is not widened (unprimed machine, a variable gap, a member).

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
- **Soundness.** S4 and S4b, asked of the live machine at emission. r268 ran 74 wide-run patterns on 1,500 subjects
  each against libpcre2, every start offset: 0 differences (byte mode only).

### 4. Where the UTF-8 table lives, and what moves with it

**Home:** a second block in `src/findings/default.rxt`, `serves byte-rate when utf8`. The format, resolver, digest and
kit offer need no code; `--analysis u8g2s30` exercises them today.

**It amends D160's form.** D160 names a `cpfreq` block; the chosen rule raises lead bytes by structure, which a table of
code points cannot say (u8bench_report.md, "Format and loading"), so the block is `freq`. This is recorded as amending
D160 when the table lands. D160's substance holds: the table is authored from all of Unicode and favours no script.

**Known misses, recorded.** D160 addendum 1's floor (docs/dev/optloop/lossreview/misc.md §3.1) is superseded. Two of
its six cells still search 0x80 in the pre-check, as today, because the 30% table rates 0xF0 (76,187 ppm) above 0x80
(3,977):

| cell | shape | stops today | the floor's stops | with the 30% table |
|---|---|---:|---:|---|
| `lit-1ch-4b` | `😀` | 14,582 | 2,638 | still 0x80: a miss |
| `qnt-bounded-4b` | `😀{2,4}` | 12,027 | 2,638 | pre-check still 0x80; the loop's byte moves 0x9F to 0x80: a miss; its stop count with the table is owed |

The other four shapes move as the floor wanted: `Straße` to `S`, `@é` and `user@例え.jp` to `@`, `(?i)abc` to `b`/`B`.

**Readers:** S11's eleven and, through the offer, every kit pick that is not a regime row (D186 addendum 3), for EVERY
utf8 pattern. Measured already (docs/dev/lanes/u8rules_report.md): 1,893 of 13,175 compiling utf8 cases move (14.4%),
most with ASCII-only patterns, 0 answer changes.

**The table's off switch.** Once `default` serves utf8, no caller and no test can get today's behaviour back: every
analysis chain ends in `default`. D195 gives a public deny to anything that can be slower, and the plan row's note on
`utf8-weighting` says "a public deny bit if it ships as default". (The owner's sentence "We have the pattern, can we
just use that to fudge the generic table? Use one of the optimization flags you freed up to turn it off but based on the
pattern, fudge structural bytes" is about the pattern-driven raise, which is not built.) The design supplies the switch;
tests reach NONE by it.

**The span half's off switch.** It can be slower too, so it gets its own public deny (D195). No flag brings today's pick
back: on `(?<=qz)ef\d` today's build searches `f`, and the wide build searches `z` by default, under
`-fno-req-handoff` and under `--memfn=no-pres-ctx`, and `q` under `-fno-req-run` and `-fno-req-byte`. The deny restores
the consumed landmark.

**What else moves:**
- the `<PREFIX>_FINDINGS` stamp of every utf8 artifact that asks for a rate (`byte-rate=none` becomes a digest). Byte
  artifacts keep theirs. By D207 this is no `abi` step (a value the stamp already takes); D160's "an abi event when
  built" is older. The design confirms it;
- the listing's `why` (`rate:none(utf8)->rightmost`);
- **every check whose verdict depends on a compile having no rate.** That is the population, and it is not a string
  count: 13 files under tests/ (74 lines) name `none(utf8)` or `byte-rate=none`, and others reach NONE through
  `-e utf8` without naming it. Three kinds, with witnesses found so far (a floor):
  - *go red*: S301, S308, S993, S995, S3450, S4535 stop reaching (r268's reach run);
    tests/codegen/run_prechecks.sh §3.7c (its pattern's `REQ_BYTE` moves 101 to 120);
  - *go silent*: S461 and S294 still reach (`REQ_BYTE` stays 120 and 64) but plant in a branch, or a tie, that a table
    never takes; nothing reports it;
  - *lose their tie*: S1094 (`ba`, 97 to 98), S1095 (`abcd`, 100 to 98), S1096, S1097 (`x.*abc`, 99 to 98), S458.
  Finding the rest needs the suites run with a stand-in utf8 default, plus every sabotage row that plants in a no-rate
  branch (`'!rate\|uniform_mass' -- src/core/findings.c`);
- spec: findings.md §2, §5, §6; tuning.md §2.27¶3 (the pick is the rightmost member under other encodings), §2.54¶2
  (`(*UCP)a\sb` under `-e utf8` has no prior), §2.35 (`adaptive-dense`); match_api.md §6.3.10¶10's stamp example;
- [SPAN-PICK-UTF8] is answered by this table, and its landing is the retiring trigger of register rows 31 and 32.

**Separating the two effects:** neither needs the other to be measured: the table by `--analysis`, the span by the
binary before and after. They interact in size, so the span is measured with the same table on both sides.

| effect | vary | hold fixed |
|---|---|---|
| table | `--analysis u8g2s30` against none, `-e utf8` | the binary |
| span | the binary, before and after | `-e byte` (its table does not change), then `-e utf8 --analysis u8g2s30` on both sides |

### 5. Order, by dependency only

0. The fail-fast census (D191 addenda 1 and 2): DONE at compile level, question 1. The design refines it.
1. [FLIP-LOSSES] unit 4, before either half (D212 addendum 5; S6, S7 and the fourth derived fact are its code).
2. The K192 fix, before either half.
3. Remodel RM. The build-go briefing lists it (D191 addendum 2). A span unit stopped before RM lands none of it.
4. The table and the span unit, in either order: neither depends on the other. The table's numbers wait on
   `six-table-run` or a ruling to go without.

### 6. How one run value serves every reader

D191 item 3 allows one run value across the facts layer. It is possible, by moving WHEN the run is chosen:

- **The walk ends with two candidates; the facts layer publishes one.** The second is private to the walk's result and
  dies at the choice. No accessor, no printer and no reader ever sees it. `--emit-facts` prints the chosen run.
- **Nothing asks too early.** Every reader of the run and its derived facts is in src/gen (S3's command; no hit in
  src/opt or src/ir). The first ask is the scan-edge pass's question to the emitter, in src/core/compile.c, after the
  forward machine is built (`'pcrec_dfa_scan_state_written' -- src/core/compile.c`). A VM compile with no prefilter first
  asks at emission.
- **The consumed run is not a second fact.** It is the run's own consumed extent (`cons_lo`, `cons_hi`, stored today).
  S13 already works from it: wide, `((?<=foo)bar)` lists run `666f6f626172` and `run_pin 0:3+3`, the `bar` part.
- **The walk's other facts do not depend on the choice** (`req_set`, `req_set_maxoff`, `req_pieces`).
- **Home: the facts layer**, not a slot of the start table. The facts derived from the run are the facts layer's, so a
  choice in src/gen would make them call upward. S14 is the precedent for a facts answer that reads a finished machine.

Constraints on the choice, handed to the design:

1. It may read the engine verdict, "is this forward machine primed", K's sign, the two candidates and the compile's own
   options. It may NOT read any start-table slot's answer (NEXT reads FIRST, PRESENCE and then the run: a cycle), nor a
   deny mask (`cand_nodes[]` reads NEXT under counterfactual denies, and would see another run than the artifact's).
2. "The machine is known" means the forward machine as built, not `machines_final`: the first reader comes before that.
   An ask before the forward machine is an internal error, as at S14.
3. It is made once per attempt and stored; every reader gets that answer. Primed is read live, and later passes can merge
   start states or swap the machine (`rev-end`). That can cost a re-entry, never an answer: S4 asks again at emission.
4. A compile that retries another engine has a new record and chooses again.
5. Compound artifacts need nothing extra: each part is compiled by its own `pcrec_compile_driver` call
   (src/core/compound.c), with its own `Job` and facts record, so each chooses for its own machine.
6. RM's "`--emit-facts` unchanged" gate fixes three things. `req_whole_run` stays an E2 fact, so the too-early refusal
   is a guard inside its derivation, as at S14. Its listed owner stays src/facts/req.c, or that cell moves. The walk's
   private result also carries the NEVER bit (`why` = `dead`) and the restored arms (`why` = `harness:`).

## Register rows looked up

Search: the register table for each site's file, function and tag.

| row | why it matches | disposition |
|---|---|---|
| 19 (one first-row walker) | names req.c's `RB_ROW_SCAN` (4 uses) as a ride-along on that file's next edit; RM edits req.c and adds a declared table | RIDES FIRST: req.c's walker joins as its own no-mover commit, the new table walks on the shared walker, and the row's fallback-row check comes due with them |
| 23 (record builders start from a stated value) | RM changes what the walk returns and who writes `ReqRun` | JOINS RM. At T the builders start from `rr_unit()` and `pf_req_run_none()`; RM's new record does too, and the manager can close the row there |
| 24 (offset-bound family) | the run's offset | NOT CARRIED: K is done; RM changes no bound's representation. The rest keeps its own trigger |
| 30 (K-sign family, noted deviation) | the span unit asks K's sign at a new place | NOT corrected first (its event is A-POSDOM's landing). The choice asks through S4's shared predicate, so the family gains a caller, not a hand test |
| 2 (engine identity asked one way) | the span unit's choice asks the engine | NOT CARRIED; the choice asks through one accessor shared with S14, not a new `fit.chosen` test |
| 14 (alternation folds, stage 3) | same walk in req.c | NOT CARRIED: stage 3m rides [RUN-POS-SET-REST]. The two passes serialise |
| 10 (signed start offsets in `CandRow`) | its event IS [LOOK-LOCATE], now fully fired (the plan row names the bench cell) | NOT CARRIED: the form chosen keeps the offset in the run fact, no start-table row gains one, and a presence run has no -8 limit. Re-aim proposed below |
| 12 (stream roadmap areas) | the choice could have sat in A-SEAM's start table | NOT CARRIED: it sits in the facts layer, so A-SEAM's files are not opened for it; A-PLAN's seam is unchanged |
| 1 (rows carry their recover/finish action) | event names [LOOK-LOCATE] | not carried: no new act; `handoff-reentry` is reused |
| 21 (one home for "where the search resumes") | S4, S9 | not carried: the same re-entry form on more patterns, not a second form |
| 22 (asking cadence) | the re-entry admission reads the run's mass | not carried: the rule is unchanged, only its input widens |
| 31, 32 (NONE read as a density, noted) | S12 | the table fires their trigger. NOT CARRIED here: the off switch keeps NONE reachable, so the table does not correct them. At its landing main files a kit request to re-read both |
| 37, 40, 41 (`fd_pres`, `kit_pres_picks`) | S8 | not carried: the kit's code is untouched |
| 47, 48 (deny mechanism, renderer interface) | the seam | not carried: no `MF_SITE_ABI` event |
| 56 (kit signed-offset index) | the signed-offset family | not carried: window_text.c and generic.c untouched |

**Proposed rows** (register columns; the manager writes them):

| remodel | shape (rule) | where | event | size, gate | deletes | status |
|---|---|---|---|---|---|---|
| One home for "which byte does this artifact search for" | Notice siblings; One question, one primitive | question 1's choosers: `rn_choice_rows`, `pcrec_req_pick`, `pcrec_run_pin`, the DFA start-escape rows, `first-class`, `pcrec_lmwalk`, `pred-memchr`; the kit's presence and window picks | the next new start row that picks a byte, or a bench cell lost because an artifact's pre-check and loop search different bytes | L; each member no-mover until its pick changes | each member's own pick rule, as it joins | open |
| The kit may pick its scan byte from an EXACT context position | A shape states the inputs it covers | memfn/src/presence.c (the context rule) and the reply | a bench cell whose rarest byte is an exact lookbehind position at a FIXED distance from the landmark, on an unprimed machine or a hybrid | M; an `MF_SITE_ABI` event | the rule that context never enters the pick, for exact positions | open |

A variable gap between lookbehind and landmark cannot fire the second row: the facts state no context there
(`(?<=é)\d{1,3}x` lists `120=not:gap` on unit 4's tree). It would need a second search.
**Re-aim of row 10's event:** "a bench cell that loses because an `offset-set` row cannot scan a lookbehind position", its
sentence on lookbehinds wider than 8 bytes (`-MF_MAX_BACK`) kept.
**Noted deviations proposed:** none.

## Remodels that land first

One unit, RM (r268's RM-1 and RM-2, joined: the first deleted nothing alone and existed only for the second).

| | RM: the run is chosen where the machine is known |
|---|---|
| what changes shape | (1) The walk returns its TOP answer twice, with the wide candidate admitted and with it refused, each a whole candidate (run, bound, consumed extent) with the lookahead part already judged inside it; plus today's judgement, which is `rb_top_landmark_free`'s answer for BACK's candidate, taken before AHEAD is judged. (2) S1 and S2 become one declared choice in the facts layer between the two |
| why whole candidates | the lookahead part is judged against the running best, so taking the wide run decides whether it joins: `(?<=foo)\w*[ab](?=bar)` states `[ab]bar` today and `foo` when wide |
| why the judgement is carried | today's rule reads a best run BELOW the listing floor, which no stated run shows, and the wide candidate's own consumed extent |
| rows in RM | today's answer exactly: the option prediction STAYS, as a row. It withholds the run on `auto`'s VM artifacts, and asking the real engine would move those with no prefilter (12 of T's corpus in each encoding; the 57 / 61 hybrids keep today's run) |
| gate | no-mover: byte identity on both encodings and both engines, `--emit-facts` unchanged |
| size | M |
| checks that bind it | by command, not by list: `python3 -I scripts/anchor_map.py FILE:FUNCTION...`. At T, over `rb_top_landmark_free`, `rb_top_judged`, `rb_top`, `rb_top_back`, `rb_top_rg`, `rb_top_ahead`, `rb_top_ahead_displaces`, `pcrec_req_walk` (src/facts/req.c) and `pf_derive_req_walk` (src/facts/facts.c), it names 22 sabotage rows: 20 in req.c (S3481-S3483, S3713, S3715, S3455, S3409, S3673, S3674, S3717, S3716, S3678-S3680, S3714, S3675-S3677, S1907, S3382) and 2 in facts.c (S3480, S3484). S3412, a reader of the run, is added by hand. Also `[facts-look]` in tests/codegen/run_facts_checks.sh, run_prechecks.sh [5.12a], tests/codegen/reqcube_check.py, tests/lookaround/d27_l1/check_listing.py (on d27_l1 and d27_l3), tests/lookaround/d27_l2/l2_check.py, and the KW-8 pick shadow |
| generic writers to guard | `pf_store_empty` and the denied path (an empty run, no choice made); `pf_derive_req_walk`, which today fills all four of the walk's facts in one step |
| separable | yes: rows equal to today's rule move nothing |
| deletes | `fwd_reentry` as a walk parameter (its fields in facts_derive.h and `RbWalk`); `rb_top_back_displaces`, whose body reads that field: its option clause becomes the choice's row and its other clause the carried judgement |

Speed gate: byte-identical C is the proof.

**What the span unit then does, and deletes:** it moves S4's predicate below src/gen and folds `pf_emit_handoff`'s hand
spelling into it, so the choice and NEXT ask one function; the option-prediction row and the carried judgement go. Its
declared movers include `auto`'s VM artifacts with no prefilter (12 at T in each encoding).
Sabotage rows: at RM, S3455, S3480, S3484 and S3677 are re-aimed (they plant in the `displaces` pass, the prediction's
expression and the walk parameter). At the span unit, S3455, S3480 and S3484 are retired or re-aimed;
S3481-S3483 are re-aimed at AHEAD, which still calls `rb_top_landmark_free`; and the 3 rows in `pf_handoff_applies`
(S1707, S1712, S3405) are checked against the moved predicate.

## The general form and its siblings

**General form.** The necessary run is ONE span of position sets with a signed start and a consumed extent. Each
artifact states one: the widest span its machine can restart from that still holds the consumed landmark. The kit picks
the byte. The first search and every re-search are the same site.

**Where the wide span holds the consumed landmark** (128 of T's 139 byte-mode DFA patterns, a ceiling), taking it is
still a D186 choice with a known losing regime: `(?<=qz)e` on `z`-dense text, 0.085 G to 4.054 G.

**Where the wide span does not hold the consumed landmark, a declared cost row decides.** The wide run is the lookbehind
plus the pattern's HEAD, cut to the first 32 positions; the landmark it replaces may lie further on, and the kit cannot
pick a byte it was not sent. 11 patterns of T's corpus in each encoding. Of them 8 in byte mode and 4 in utf8 re-enter
today (8 under the 30% table; review r271's count); the others gain a re-entry only with the wide run
(`(?<=foobar)\d*x`). Witnesses:

| pattern, byte mode | today | wide | cost, 1 MiB of English |
|---|---|---|---|
| `(?<=the )e[0-9]{1,3}xqz` | `[0-9]xqz` at K 3 | `the e[0-9]` at K -4, `xqz` gone | 20 searches: 12.6 M to 81.0 M |
| `(?<=te)(?:z.\|.z)` | byte `z` at K 1 | `te` at K -2, `z` only a gate | linear to quadratic (K192) |
| `(?<=foobarbaz)x.{0,3}quux` | `quux` at K 4 | `foobarbazx` at K -9, `quux` gone | not measured |
| `(?<=a{32})z` | byte `z` at K 0 | 32 x `a`, `z` gone | not measured here |

The row's safe default is today's answer, the consumed landmark, which gives up that gain where the wide run would
bring a re-entry; the design may refine it within D186's bar.

| member of the family | fit |
|---|---|
| L3 BACK (lookbehind + run) | is the form |
| L2 AHEAD (run + lookahead) | already on the DFA route; the lookahead half of [LOOK-LOCATE] needs no unit |
| unit 4's context | the same facts as a filter, where the run is not wide |
| [L3-BYTE-LANDMARK-WIN] | NOT absorbed: it is the cost row's own case. Re-measured at T on its pattern `(?<=qz)(?:a.\|.a)`, 5 searches of 1 MiB: English 11.1 M both ways, `qz`-dense 89.3 M today and 115.5 M wide. Its recorded x6 win and x4.4 loss were against the base before U3 |
| [L3-CONS-REENTRY] | needed only for unprimed machines, which keep today's run |
| [L3-BOUNDED-RUN-REFINE] | F-1 below; the span unit closes its listed cases |
| [L3-RUN-CAP], [L3-BACK-CLIP] | NOT neutral: a long lookbehind fills the 32 positions and drops consumed bytes, which is how a wide run loses its landmark. Both feed the cost row |
| [L3-CLASS-ONE], [L3-MEET-WIDE], [L3-NESTED-HEAD] | widen the producer; fit unchanged |
| [LOOK-STARTSET] | the start set and the k-set walk reading the same lookaround item: what the loop scans with wherever the wide run is refused. RM is not the second reader of the item that its body waits for |
| [CTX-FACTS-NEG] | negative lookbehinds stay out: they only veto |
| [CAND-SPAN], [CTX-SIDES-PRODUCER] | read the same positions; no conflict |

**Finding F-1 (S5), already on record as [L3-BOUNDED-RUN-REFINE]** (review r66 EMIT-1 noted `(?<=foo)b` and
`(?<=foo)[bc]`). `(?<=foo)[ab]` states no run although nothing competes with `foo`: the consumed `[ab]`, one position and
below the 16-bit floor, is never stated yet counts as "a landmark to keep". The same rule stops [LOOK-LOCATE]'s own
example, `(?<=\x00\x01)[a-z]+`, which searches 0x00. RM keeps this behaviour; the span unit corrects it, as a declared
mover, by judging STATED runs only. That is a different fix from the row's proposed dominance facts, and it also ends the
row's byte/utf8 difference: `(?<=a)(b)\1x` states `ab` in byte mode and nothing in utf8 today, and `ab` in both when wide.

**Unlocks.** (1) The `auto` VM route gains the wide run; it comes with the span unit. (2) Scanning from exact context: the
proposed row. (3) [LOOK-STARTSET], on its own trigger.

## Seams

| seam | writer | readers | facts down | facts up | new calls | contract and test | text round trip |
|---|---|---|---|---|---|---|---|
| ir -> facts, the engine verdict and `pcrec_dfa_primed` (LAYER, NEW for the run: RM's too-early guard; primed at the span unit) | src/ir/dfa.c, `Job.fit` | the choice; S4's predicate | primed or not; which engine | none | facts reads ir, down, as `pcrec_never_matches` does | the accessor's header; an ask before the machine is an internal error | two plain values, writable as text; not listed today (the listing shows the run they lead to) |
| facts -> gen, the run (LAYER) | the choice, one place | S3's readers, `run_pin`, and `landmark_ctx` after unit 4 | ONE run, bound, consumed extent | none | none | docs/spec/facts_listing.md §4.1.2; `[facts-look]` | yes: the chosen run is the listed run |
| pcrec -> kit, the pre-check site (MODULE) | `req_pres_spans` | the kit's presence rows | UNCHANGED form; a longer run at a negative `omin` | the scan position and hit, as today | none | API: `mf_site.pspans`, memfn/include/memfn.h. Checker: `pres_run_check`, memfn/src/compose.c, which puts no floor on `omin` (the forced VM sends -12 today). Test: tests/memfn/run_presence.sh | yes |
| pcrec -> kit, the rate offer (MODULE) | src/core/findings.c | every kit pick but the regime rows | a utf8 table where there was none | none | none | docs/spec/findings.md §4, §5; tests/findings/ | yes, the file is text |

## What is deleted

- RM: the `fwd_reentry` walk parameter and `rb_top_back_displaces`.
- The span unit: the option prediction, the carried judgement, `pf_emit_handoff`'s hand spelling of S4; and the second
  search of the engine loop, for each artifact that moves to the re-entry.
- The table: nothing. The NONE arms stay, for the off switch.

## What the design step must decide

1. (S1, S2) The choice's rows and their order, within question 6's constraints, and how the facts layer marks "the
   forward machine is built".
2. (S3) How the derived facts (three at T, four after unit 4) follow the choice.
3. (S4) The refined census: which of the 139 / 141 (T) DFA patterns change the byte searched, in which regimes.
4. (S1) The cost row, for runs that do not hold the consumed landmark: its condition and evidence.
5. (S9) A wide run beginning with a class position under utf8: the boundary argument. r268's answer check was byte mode
   only; utf8 is owed.
6. (S6, S7) That a pattern moving from unit 4's filter to the wide run loses no exact or hull position the filter
   tested; the run is clipped at 32 positions, the context at 8.
7. (S10, S11) The table's numbers after `six-table-run`, its generator and provenance; "internal key first"
   (`--analysis` is already a key; the shipped default is the second step); and the two off switches, the table's and
   the span unit's, each public by D195 because it can be slower; the span's restores the consumed landmark.
8. (S11) How tests reach NONE: by that switch; and the full list of checks question 4 describes.
9. The regimes for D186's bar, at least: dense in the picked byte, dense in the byte no longer picked, neither. D191
   addendum 3's condition binds: re-measured against the base as it then is. [L3-BYTE-LANDMARK-WIN]'s `qz`-dense cell
   (x4.4 when recorded, x1.29 at T) is one of them.
10. (K192) The growth check at n, 2n and 4n over the patterns each half moves (the table's under `-e utf8`), on a tree
    that holds the K192 fix.
11. The spec hunks: for the table, question 4's list; for the run, facts_listing.md §4.1.2 and match_api.md §6.3.7
    (`REQ_BYTE`, `REQ_RUN` and `REQ_HANDOFF` values move; e.g. `(?<=foobarbaz)x.{0,3}quux` 113 to 120 if made wide),
    and tuning.md for the two off switches.
12. (S4) `emit_unanchored` (src/gen/emit_dfa.c) raises an internal error when a VM artifact's pre-scan keeps a re-entry
    site at K < 0; its comment rests on the row being declined there (`req_k_reentry_sound`; that machine is never
    primed). The wide run brings K < 0 to more patterns: the span unit shows the decline still covers each of them.

## Open questions for the owner

None before the design. `loss-stays` is answered: the loss is accepted as permanent (D212 addendum 6).

One comes with the design, with measured numbers: a D186 exception (or a narrowing of the row) for text dense in the
newly picked byte, e.g. `(?<=qz)e` on `z`-dense text, 0.085 G to 4.054 G. It is discussed with him under
`flip-recovery-bar`.

## Standing questions (docs/design/CLAUDE.md)

- **Measurement regime.** Relevant. The numbers here are instruction counts on synthetic texts, no-match searches, gcc -O2,
  the dev box, one run each: signs, not verdicts. A different text flips them, as the tables show.
- **Independent control.** The census compares two compiles that share the compiler with what it counts; it sizes a
  population and proves nothing about answers. r268's answer check used libpcre2.
- **What moves when the data is regenerated.** Relevant to the table: question 4.

## Appendix: declared tables against the general form

| table | verdict |
|---|---|
| `rb_top_rows[]` (src/facts/req.c) | BACK's `displaces` cell leaves with RM; AHEAD's stays |
| `rn_choice_rows[]` (src/facts/req.c) | unchanged; still compares runs inside the walk |
| the choice (new, src/facts) | RM adds it with today's rows |
| `decline_rows[]` (src/ir/dfa.c) | unchanged; its RESEED row stays NEXT's |
| `cand_rows[]` PRESENCE, FIRST, NEXT, RETRY (src/gen/emit_dfa.c) | no new act; `handoff` and `handoff-reentry` gain patterns |
| `cand_nodes[]` (src/gen/emit_dfa.c) | no new node: the choice is not a slot |
| `lmwalk` conjuncts (src/gen/lmwalk.c) | unchanged; declined on primed anchored machines |
| `fd_rows[]`, `pc_rows[]` (memfn/src) | unchanged |
| the `PRE` row of tests/memfn/site_manifest.tsv | unchanged statement form |
| src/findings/default.rxt | one block added |
