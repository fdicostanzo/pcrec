# Who finishes a match: one table

**Status: BUILD GO (D253, 2026-12-30); units A and B after lane/capu4d4 and lane/k283 are on main, unit C also after lane jitsteps' answer.** Unit R of [STATE-CODE]; site numbers (S11 ..) are those of `docs/design/state_code_arch.md` (ACCEPTED, r419). Tree: af1d06e55. Evidence: `docs/dev/lanes/finisher_evidence/`, `finisher2_evidence/` for the corrected shape (`trial2.diff`). F1 to F16 are from `docs/dev/reviews/2026-12-30-r427-finisher-design.md`. r433 (`2026-12-30-r433-finisher2-design.md`) is answered in the text: the build differs from `trial2.diff` in row 4, the attach and `live`.

**In short.** Six writes in two files become one table of ten rows, asked for match-here and for the search in selection, and once more when the machines are built. The refusals are rows. A split that turns out too large strikes its row and the compile asks again. A throwaway copy emitted today's bytes and messages for every pattern tried (section 8).

## 1. Goals, in order

| | goal | who gains | measured by |
|---|---|---|---|
| G1 | nothing moves | users | emitted text, refusals, notes, `--emit-ir`, `--emit-facts`, `--list-*` that differ over the arms of section 8: 0 |
| G2 | one place decides who finishes | the owner, the next lane | functions that write `fit.chosen` or `fit.search`: 1 (today 2, with 6 writes); held by a check, section 8 |
| G3 | a new way to finish is a row | [ENG-TDFA] T3 | edits outside its row and its own `when`: 0 (today S12, S13, S14, S24). Done once: T3's row, section 5. The 0 is for a row with an existing `fills`: a row whose groups are written in the scan also needs a fourth `fills`, `fill_serves` and the success writer (`group_fill_rows[]`, emit_dfa.c) (review r442 F6, by reading) |
| G4 | the answer can be seen | whoever debugs a choice | the trace names the row, for each entry |

**Not goals:** speed; T3; how a machine is written; the retry list's order or conditions; a new switch or listing.

## 2. The table

`finisher_rows[]` in `src/opt/select_engine.c`. First match. **Entry**: M = match-here, S = search. **G** = where the groups stand (`caps_verdict`). **Hosts** = the engines that can run the pattern if its groups are no reason (today's local `others`).

| # | row | entry | when | finishes | fills | strikable |
|---|---|---|---|---|---|---|
| 1 | `and-refused` | M S | the program has an `&`, and a row of `span_refusals[]` applies | refused, by that row's text | | |
| 2 | `boundary-refused` | M S | character-stepped, and a row of `island_refusals[]` applies | refused, by that row's text | | |
| 3 | `vm-asked` | M S | `--engine=vm` | VM | | |
| 4 | `empty` | M S | **asked once the machines are built:** they admit no match; no `-fprefilter`; and the VM has a prefilter | DFA (the empty artifact) | none | |
| 5 | `no-groups` | M S | hosts has the DFA; G is none or dead | DFA | none | |
| 6 | `addition` | M S | hosts has the DFA; G is fixed; `--engine=dfa`, or hosts lacks the VM | DFA | addition | |
| 7 | `group-step` | M S | `--engine=dfa`; G is moving; no row of `pattern_declines[]` applies | DFA | walk | |
| 8 | `split` | S | hosts has the DFA; G is fixed; the switch is on; a prefilter will be built, in the pattern's own language | DFA | addition | yes |
| 9 | `dfa-refused` | M S | `--engine=dfa` | refused, today's texts | | |
| 10 | `vm` | M S | hosts has the VM | VM | | |
| | (no row) | | cannot happen | internal error, today's text | | |

**`fills`: who writes the groups above 0 where the DFA finishes.** None, by addition to the match's ends, or by the second walk. `pcrec_mark_finish_attach` reads it, naming no row: it builds the walk where a standing row says `walk` and the machines admit a match. A row of the DFA must fill as G asks (fixed: addition; moving: walk; none or dead: none; live: no row of the DFA); one that does not is an internal error when it is chosen, not a wrong artifact. Row 4 is exempt: no match, no groups.

**`strikable`: may this row be struck?** After a late "no" the row is struck for the rest of the run and the table is asked again, which gives today's artifact. Two places ask it, by one function (`pcrec_finisher_strike`: the bit of the search's row if it may be struck, else 0): `decline-split`, and the size term (compile.c:4801). `split_drop` with nothing to strike is an internal error at once, not 80 attempts. Only a row for the search alone may be strikable.

**Else after a late "no"** (not in the table; the retry list keeps its conditions). Lowered limits, `ways_back.txt`:

| standing | what happens |
|---|---|
| `no-groups`, `auto`, hosts has the VM | the retry list withdraws the DFA (`decline-product`, `sel1-collapse`, `sel1-drop`, `decline-dfa-size`); hosts loses it and row 10 answers |
| `no-groups`, no VM can run the pattern (`[ab]*a[ab]{20}&.*b`) | refused, with `auto` too |
| `vm`, `auto` | the DFA can be withdrawn here too (`sel1-collapse` 36 patterns, `sel1-drop` 11): the VM loses its prefilter or gets a looser one; who finishes does not change |
| any row under `--engine=dfa`; `addition` | refused, also where `decline-product` was tried first (9 patterns); in a compound's part it is a decline, and the whole pattern takes its plain form |

**Why this order.** Rows 1 and 2: their texts win today. Row 3 above row 4: a VM that was asked for is never replaced (no input shows it today). Rows 1 and 2 settle every case with no VM, so row 3 need not ask.

**C shape** (`trial2.diff`):

```c
typedef struct FinisherRow {
    const char *name;
    unsigned    entries;                     /* FE_MATCH | FE_SEARCH */
    bool      (*when)(const FinAsk *q);
    bool        built;                       /* its facts are the built machines' */
    unsigned    finishes;                    /* an ENGM_*, or 0: refused */
    void      (*refuse)(const FinAsk *q);    /* does not return; NULL: not refused */
    FinFill     fills;                       /* FILL_NONE, FILL_ADD, FILL_WALK */
    bool        strikable;
} FinisherRow;
```

One function, `finisher_set(fit, entry, row)`, writes `fit.by[entry]` and `fit.chosen` or `fit.search`; selection and the settle both call it, and nothing else writes the two. A chosen row that neither refuses nor finishes is an internal error. When row 4 moves match-here to the DFA the settle also clears `fit.prefilter`, as today. `FinAsk` holds the compile, the tree, the fit so far, the boundary row's answer and the two explanations (`why`, `node_why`) with their places. The walk is `PCREC_FIRST_ROW_OR_NONE`.

## 3. When it is asked

| moment | asked for | facts new at that moment | rows looked at |
|---|---|---|---|
| selection, after `analyses[]` | match-here | hosts, G, the engine asked | all but `built` ones |
| selection, after the prefilter and its language | search | is there a prefilter, in which language | the same |
| the driver, where NEVER-MATCH stands today (compile.c:4669) | both | do the machines admit a match | `built` rows ABOVE the standing one |

**Order inside selection** (each line needs the ones above it):

1. `hosts`, `caps_verdict`, `dfa_over_limit` (today written after the choice; row 7 reads it) and `Ctx.island_route` (rows 2 and 7).
2. Ask for match-here. If the DFA answers, the reason goes and its place becomes 0 (section 4).
3. `prefilter_decision`, then `esel_of`.
4. Copy the fit to the job: `pcrec_job_has_forward_scan` reads it there.
5. Only where the attempt has a forward scan, ask the prefilter's language (`fit.pflw`; NULL otherwise, and then there is no prefilter either).
6. Ask for the search; copy the fit to the job again; `Ctx.product.dfa` = the search's answer is the DFA.

In the driver the settle stands where NEVER-MATCH stands today, and so before `pcrec_mark_finish_attach` (compile.c:4713), which keeps its test for "the machines admit no match": no walk is built that nothing calls.

- **The split is decided in selection, whole:** every input of its language exists there, so `pflw_rows[]` is asked there, once, and the driver reads the row.
- **The retry after an empty match** reads match-here's answer (`iter_retry_rows[]`).
- **A compound's parts** are compiles of their own, each with its own `--engine`. The outer pattern's row is asked before the compound is chosen; admission row A1 reads it.
- **An earlier attempt's "no"** arrives in two ways, both facts of the run: a struck row (`Ctx.finisher_struck`, one bit a row, in place of `split_denied`), or `dfa_disabled`, which stays the `dfa_overflow` row of `analyses[]` because it also supplies the text of `RX_ENGINE_WHY`. Each run starts with nothing struck, as today (S5987).
- **The split's switch** is read by row 8 and nowhere else.

## 4. How the texts stay (S11, S12)

The `captures` row of `analyses[]` keeps its verdict, its text and its place in the order, and **stops voting**: its mask is "no constraint". A reason is then "the row excludes the DFA, or it is the captures row and G is fixed, moving or live". So:

| finisher of match-here | `RX_ENGINE_WHY` |
|---|---|
| DFA | none, as today; **and the reason's place (`why_pos`, in the fit and the local) is set to 0** |
| VM | the first reason in the order of `analyses[]`; if there is none, `--engine=vm` |

The place is printed: `--engine=dfa -fprefilter` on `xx(a)` is refused with "(pattern offset 0)", and without that line it would say 2. Unit C adds a reject row that pins it, since no arm of the sweep and no suite sees it.

An artifact that row 4 moves keeps what selection wrote. Refusals:

| today | after |
|---|---|
| `span_refuse`, `span_refusals[]` | row 1; the list does not change |
| `island_refuse`, four tests by hand | `island_refusals[]`, four rows in the same order: no engine; groups; a construct that needs the VM; `--engine=vm`. Row 2 asks "does one apply?", so the conditions stand once |
| the `--engine=dfa` arm of the `switch` | row 9's `refuse`, moved unchanged |
| `mask == 0` | the internal error where no row answers |

## 5. S20, and the tables beside this one

**S20: one mechanism, two rows:** strike a finisher's row and ask again. Today only the split can be struck (the group step runs only when the caller named the DFA).

**T3's row tests the shape; it is not built here (D77).** "Moving groups by default" is a second row beside `split`: S; hosts has the DFA; G is moving; the switch is on; a prefilter in the pattern's own language; no row of `pattern_declines[]`; DFA; fills by the walk; strikable. Added alone to the trial (`t3row.diff`: the row and its `when`, no other edit), `(a+)b(c+)d` compiles and its groups agree with the VM's, and `(\w+)=((?:ab?|c+d){2,60});` falls back to today's bytes. `(a+)\b(b+)` with `-fprefilter` is on the same list: the attach's test keeps an uncalled walk out (`'a__groups' defined but not used`). For that the split's writer (emit_vm.c:14508) writes the walk's function where the attach has built one: one line of unit C, which no pattern reaches before T3.

What T3 finds: `decline-split`'s one retry a run is enough, since `split` needs fixed groups and T3's row moving ones, and a pattern has one verdict (F11). Each run starts with nothing struck, so a compile may strike T3's row once a run (up to 6 seen, lowered limits). T3 still owes a bound on compile cost (S19), these included, and its own switch.

**Not this table's (F13).** [ENG-DIRECT] (an automaton for one-frame VM programs): the frame count is known only after the last moment of section 3. [CAPS-KNOWN] (part DFA, part VM): who fills one match's groups, not who finishes it.

**The ways-back table (F10).** This table adds no late refusal, so `choice_ways_back.md`'s table and r420's F4 to F9 and F11 wait for T3 or [CHAR-DFA], whichever is built first.

| table | its question | what it shares with this one |
|---|---|---|
| `analyses[]` | which engines can run the pattern, and why not | writes hosts, G and the reasons; the finisher's table reads them |
| `engine_answer_rows[]` | the same for one node | nothing; it sits under `analyses[]` |
| `pattern_declines[]` | can the group step serve this pattern | asked by row 7 instead of a second copy of its five tests; its functions take the fit as an argument |
| `nfa_declines[]`, state and text limits | the same, once built | late: a refusal under row 7 |
| `pf_admits[]` | is there a prefilter | reads match-here's answer; the search's row reads its result |
| `pflw_rows[]` | in which language | asked in selection, after `pf_admits[]` |
| `fit_rungs[]` | what to try after a refusal | asks `strikable` for `decline-split`; otherwise unchanged |
| `docs/design/choice_ways_back.md` (no go) | ways back of optional parts | things that finish belong here, parts belong there |

**K278 needs nothing:** `drop-prefilter` drops a part, not a finisher, and reads only what selection set; its wait (`dial_spent`) stays its own. K281's case also stays: after an overflow row 10 answers, and if the smaller prefilter admits nothing row 4 still gives the empty artifact, so `fit_premul_applies` keeps its test of `dfa_disabled`.

## 6. What is deleted, and the readers

| unit | deleted | added |
|---|---|---|
| A | the driver's own asking of `pflw_rows[]` | `EngineFit.pflw`; `pcrec_prefilter_language`; the tag `PflwRow` |
| B | `island_refuse()` | `island_refusals[]`; `FinAsk` |
| C | `split_open()`, `EngineFit.split_open`; the full-move test; the captures row's vote; the locals `mask` and `others`; the `switch` on `opt->engine`; the split's test and NEVER-MATCH's test in the driver; `split_denied`; `EngineFit.engines` (read by nobody) and `.dfa_but_captures` (it is "hosts has the DFA"); the second writer of `Ctx.product.dfa`; the attach's tests of engine and verdict | `finisher_rows[]`, `finisher_set`; `EngineFit.hosts`, `.by[2]` (the standing rows); `Ctx.finisher_struck`; `pcrec_finisher_settle`, `_strike`, `_walks`; `pcrec_prefilter_collapses`; `pcrec_mark_finish_pattern_why` |

`Ctx.product.dfa` stays as a latch, written once with the search's answer. Row 4 must not touch it: its readers ask what the machines were built from.

| reader (grep: `fit.chosen`, `fit.search`, `pcrec_fit_split`, `caps_verdict`, `product.dfa`) | change |
|---|---|
| `pcrec_mark_finish_attach` (mark_finish.c) | asks "does a standing row fill by the walk?" (`pcrec_finisher_walks`); keeps its "no match" test |
| `pd_*` (mark_finish.c) | take the fit; `pd_needs_vm` reads hosts |
| `fit_decline_split_applies`, `split_drop` (compile.c:1840, 2240) | ask `pcrec_finisher_strike`; the comment at :1837 (an attempt that failed "before the split was decided") goes, since selection decides it |
| the language gate (compile.c:4441 to 4479) | reads `fit.pflw` |
| the size term's split test (compile.c:4801) | asks `pcrec_finisher_strike` |
| the split's writer (emit_vm.c:14508) | writes the walk's function where there is one |
| **no change:** `prefilter_decision`, `run_possessify`, `run_revdet`; retry rows and size readers (compile.c:708, 1543, 1699, 1742, 1819, 2852, 2863, 2920, 3847, 3947); lowering, emission, notes, facts (compile.c:4275, 4495, 4714, 4949, 4978, 5065); `ir_refusals[]` (compile.c:2988) and `group_fill_rows[]` (emit_dfa.c:2268), which read G; the `fit.chosen` and split tests of emit_dfa.c and emit_vm.c; emit_iter.c:36, 41; compound.c:280; internal.h:6533, 6541, 7232, 7241 | |

## 7. How it is seen

- **Trace** (`-DPCREC_CAND_TRACE`): one record an ask, before a refusing row refuses: `CANDTRACE finisher match vm`, `.. search split`, `.. built empty`. It adds records, so a `--trace` comparison across this landing declares them (`--trace-declared`).
- **For a caller, nothing new:** `RX_ENGINE`, `RX_VM_SEARCH`, `RX_ENGINE_WHY`, `RX_ENGINE_SEL` tell it.
- **`--list-axes` does not change:** `engine-route` lists the stamp's values, `vm-free-search` its two; the second's text states row 8 in prose (axes_dump.c:975) and gets a comment naming the row.

**Worked examples** (all RUN, today's compiler for the result, the trial's trace for the row; `examples.txt`). M / S, or one name when both agree:

| pattern | default | `--engine=dfa` | `--engine=vm` |
|---|---|---|---|
| `(a+)b(c+)(?=de)` | `vm` | `group-step`, then refused: "a lookaround that is not a plain test of one byte" | `vm-asked` |
| `\G(a+)b(c+)` | `vm` | `group-step`, then refused: "\G needs the VM where groups move" | `vm-asked` |
| `\b(\d{4})\b` | `vm` / `split` | `addition` | `vm-asked` |
| `(a)(b+)(c*)d` | `vm` | `group-step` | `vm-asked` |
| `((a)\|ab){0,2047}c` | `vm` | `group-step`, then refused: its code is over 500,000 bytes | `vm-asked` |
| `(a)\1` | `vm` | `dfa-refused`: "\1 requires the VM engine" | `vm-asked` |
| `(a)$b` | `vm` / `split`, then `empty` | `addition` | `vm-asked` |
| `(((a)))` | `vm` / `split` | `addition` | `vm-asked` |

**Reach** (7,696; `rows.txt`): by default `no-groups` 4,207, `vm` 2,906 (search 2,380), `split` 526, `empty` 28, `addition` 7 (no VM can run them), `and-refused` 29; with `--engine=dfa` `addition` 581, `group-step` 450, `dfa-refused` 1,879; with `-e utf8 --ucp` `boundary-refused` 306. Every row has one.

## 8. Build units and the gate

Each is a no-mover that lands alone and runs the whole gate. r427 and r433 built A and B alone: 0 differ.

| unit | what | files |
|---|---|---|
| **A** | `pflw_rows[]` is asked in selection, by the order of section 3 (steps 4 and 5); the driver reads `fit.pflw`, so step 6's second copy of the fit to the job comes here | compile.c, select_engine.c, internal.h |
| **B** | `island_refuse()` becomes `island_refusals[]`. Before C there is no `hosts`: `FinAsk` then holds the compile, the fit, the row's answer, today's `mask`, the two explanations and their places, and `fit.caps_verdict` is written before the call. C puts `fit->hosts` in place of `mask`, adds the tree, and lets the second and third row ask G themselves, since `hosts` leaves the groups out | select_engine.c; the name in internal.h:4348, `run_core_tests.sh`:891 and :897, `run_axes.sh`:619, S5413's header |
| **C** | the table; strikes; the settle; the captures row stops voting; the attach asks the table; the trace | select_engine.c, compile.c, mark_finish.c/.h, internal.h, emit_vm.c (one line); comments in axes.def, axes_dump.c, and of the fields it changes (internal.h: `CAPV_FIXED`, `CAPV_MOVING`, `CAPV_LIVE`, `search`, the readers of `caps_verdict`, `Ctx.product.dfa`); `tests/ci/cloud_mech_shards.tsv`, planned again from the merged tree by `tests/ci/cloud_units_plan.py mech` (arguments: `cloud_kinds.tsv`, row `mech`); `run_core_tests.sh`, `run_reject_tests.sh`; `src/opt/CLAUDE.md`, `NOTES.md`; register row 62 of `architecture.md` closes |

C needs both others. Row 4 cannot follow later: while the driver still moved an empty machine by hand, the standing row would say `split` for an artifact that no longer is one.

**Planted errors.** Texts to copy: `finisher2_evidence/rows.diff`.

| row | plant after the change | seen by |
|---|---|---|
| S3035 (unit B) | the fourth row of `island_refusals[]` never applies | `reject` |
| S40 | row 5 with `auto` only where no VM can run the pattern. Not "delete row 5": that refuses `--engine=dfa abc` | `vmidentity` |
| S5445, S5918 | row 6, row 7, without "the caller asked" | `fixedcaps` |
| S5600, S5601, S5602, S5604, S5953 | row 8 without the switch; hosts; G; the language; with "at most 5 groups" | `vmfree` |
| S5605 | row 3 for match-here only | `vmfree` |
| S5606, S5607 | the strike is forgotten; the size term does not ask | `vmfree` |
| S5933 | the attach without its "no match" test (plant and anchor written again, suite run again) | `fixedcaps` |
| S5988 | its anchor holds, but its text names `split_denied`: say `finisher_struck` | `fallbacktable` |
| S6011 | the captures row gives no reason (`a(b\|c)+d`) | `core` (K180) |
| S6012 | row 4 is asked for no entry (`(a)\b(b)`) | `dfastamps` |
| S6013 | a second writer, through a pointer called `late` | `core` (below) |

S6011 to S6013 replace `rows.diff`'s placeholders; no deny bit, no abi bump, no spec change. S4481, S4530, S5412, S5416, S5608, S5609, S5610, S5616, S5917, S5987, S739 keep anchor and text. Check with `scripts/m6read_check_sab_anchors.py` **and again with `--compile`**: only the second sees a plant that no longer compiles (S5988).

**Two checks, unit C.**
- *One writer* (`run_core_tests.sh`): under `src/`, `(\.|->)(chosen|search)[[:space:]]*=[^=]` finds the two lines of `finisher_set` and nothing else, but for `p.chosen =` in core/ksrc.c, another record, excused by file and name. Whole-struct copies of the fit are not writes of it.
- *The offset* (`run_reject_tests.sh`): `-e utf8 --features all --engine=dfa -fprefilter`, `xx(a)`: "... or drop -fprefilter) (pattern offset 0)".

**The gate** is the sweeps below AND `make strict`, the full suite and the sabotage rows above. A split struck by the size term is seen by `vmfree` alone.

The sweeps, from the tree's root; `BASE` is the commit the unit starts from, `TIP` the unit's own commit. Green: every run ends `emit_sweep: DONE rc=0` with `movers=0 asymmetric=0` on every line.

```sh
E=docs/dev/lanes/finisher2_evidence
sweep() { python3 scripts/emit_sweep.py --ref $BASE --tree-rev $TIP --no-self-check --jobs 8 "$@"; }
sweep                                                        # every stream, --engine=vm among them
for o in --engine=dfa -fno-vm-free-search -fprefilter-collapse "-e utf8 --ucp" "-e utf8 --ucp --engine=dfa"
do sweep --no-differ-floor --streams c-default,stderr --extra="$o"; done
for o in --engine=auto --engine=dfa                          # lowered limits
do sweep --variant lowboth --bases byte --no-variant-floor --streams c-default,stderr --extra=$o; done
for o in "" --engine=dfa --engine=vm "-e utf8 --ucp" "-e utf8 --ucp --engine=vm"
do sweep --no-differ-floor --streams c-default,stderr --no-corpus --patterns-file $E/and_patterns.txt \
         --extra="--features all,bool-ops $o"; done
scripts/borrowtree --lane <lane> --ref $TIP -- bash -c "make -j8 CFLAGS='-O2 -DPCREC_CAND_TRACE' >/dev/null &&
    python3 -I $E/and_reach.py count build/pcrec $E/and_patterns.txt"      # unit C only: it reads the trace
```

**On the corrected trial** (`finisher2_evidence/runs.txt`): 13 sweeps, 0 movers, 0 asymmetric; `&` patterns reaching row 1: 52, 52, 248, 59, 249 of 359; 21 minutes at 8 jobs.

- **The first run needs all its streams:** only `--emit-ir -fprefilter` sees row 4 lose "no `-fprefilter`" (23 movers).
- **`-fprefilter-collapse` is needed:** the only way to a split with a loosened prefilter.
- **So is `&` with `-e utf8 --ucp`:** only there do rows 1 and 2 both apply. The last command fails below its floor of patterns reaching row 1: without `bool-ops` an `&` is a letter and every sweep is green.
- **`--engine=auto` is the default, said aloud:** with no extra option the lowered-limits run is held to its own pins, one stale at the base (`((ab)+c)+`): red with 0 movers.
- **While building:** the first run alone, with `--bin build/pcrec` for `--tree-rev`.

**Planted, once each** (`finisher2_evidence/plants.txt`, `finisher_evidence/plants.txt`): every row of the table above (S5933 in its old form) goes red in the suite named, and the trial without a plant is green in all seven. By the sweep: no row 4, 32 movers; row 8 without the language condition, 143 patterns refused on one side only; rows 1 and 2 swapped, 8 messages. By the new reject row: the reason's place not set to 0.

## 9. The standing questions of docs/design/CLAUDE.md

1. **Regime:** not relevant; nothing is timed.
2. **Independent control:** relevant. The gate compares with the compiler of the unit's base, which shares no source with the table. The sweep's floors count the corpus; the trace counts each row's reach.
3. **Regeneration:** not relevant; no data file.
