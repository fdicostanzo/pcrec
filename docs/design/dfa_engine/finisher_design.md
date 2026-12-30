# Who finishes a match: one table

**Status: design, 2026-12-30 (lane finisher); not reviewed, no build go.** Unit R of [STATE-CODE]. Architecture: `docs/design/state_code_arch.md` (ACCEPTED, r419); its site numbers (S11 ..) are used here. Tree: af1d06e55. Evidence: `docs/dev/lanes/finisher_evidence/`.

**In short.** Six writes in two files become one table of ten rows, asked twice in selection (for match-here, then for the search) and once more when the machines are built. The refusals are rows. A split that turns out too large strikes its row and the compile asks again. A throwaway copy with this table emitted the same bytes and the same messages as today for every pattern tried (section 8).

## 1. Goals, in order

| | goal | who gains | measured by |
|---|---|---|---|
| G1 | nothing moves | users | emitted text, refusals, notes, `--emit-ir`, `--emit-facts`, `--list-*` that differ over the arms of section 8: 0 |
| G2 | one place decides who finishes | the owner, the next lane | functions that write `fit.chosen` or `fit.search`: 1 (today 2, with 6 writes) |
| G3 | a new way to finish is a row | [ENG-TDFA] T3 | hand tests to edit for it: 0 (today S12, S13, S14, S24) |
| G4 | the answer can be seen | whoever debugs a choice | the trace names the row, for each entry |

**Not goals:** a faster match; T3 itself; how a machine is written; the order or the conditions of the retry list; a new switch or listing.

## 2. The table

`finisher_rows[]` in `src/opt/select_engine.c`. First match. **Entry**: M = match-here, S = search. **G** = where the groups stand (`caps_verdict`). **Hosts** = the engines that can run the pattern if its groups are no reason (today's local `others`).

| # | row | entry | when | finishes | a late "no" (`back`) |
|---|---|---|---|---|---|
| 1 | `and-refused` | M S | the program has an `&`, and a row of `span_refusals[]` applies | refused, by that row's text | |
| 2 | `boundary-refused` | M S | character-stepped, and a row of `island_refusals[]` applies | refused, by that row's text | |
| 3 | `vm-asked` | M S | `--engine=vm` | VM | `refuse` |
| 4 | `empty` | M S | **asked once the machines are built:** they admit no match; no `-fprefilter`; and there is something to change: the VM has a prefilter, or `group-step` stands | DFA (the empty artifact) | none possible |
| 5 | `no-groups` | M S | hosts has the DFA; G is none or dead | DFA | `ladder` |
| 6 | `addition` | M S | hosts has the DFA; G is fixed; `--engine=dfa`, or hosts lacks the VM | DFA | `refuse` |
| 7 | `group-step` | M S | `--engine=dfa`; G is moving; no row of `pattern_declines[]` applies | DFA | `refuse` |
| 8 | `split` | S | hosts has the DFA; G is fixed; the switch is on; a prefilter will be built, in the pattern's own language | DFA | `strike` |
| 9 | `dfa-refused` | M S | `--engine=dfa` | refused, today's texts | |
| 10 | `vm` | M S | hosts has the VM | VM | `refuse` |
| | (no row) | | cannot happen | internal error, today's text | |

**`back`, a column of the row:**

| value | meaning | who acts on it |
|---|---|---|
| `strike` | the row is struck for the rest of this run and the table is asked again: today's artifact | `decline-split` asks "does a standing row say `strike`?" instead of "is it a split?" |
| `ladder` | with `auto`, the retry list withdraws the DFA (`decline-product`, `sel1-collapse`, `sel1-drop`, `decline-dfa-size`): hosts loses the DFA and row 10 answers. With `--engine=dfa`: refused | those rows, unchanged |
| `refuse` | the refusal stands. In a compound's part it is a decline and the whole pattern takes its plain form (`pcrec_mark_finish_refuse`, unchanged) | nobody |

The retry list keeps its own conditions; this column does not repeat them. Measured with lowered limits (`ways_back.txt`): with `auto` the DFA is withdrawn only from `no-groups`; `decline-split` follows only `split` (32 patterns); with `--engine=dfa` every way ends in `refuse`, also where `decline-product` was tried first (9 patterns). (Rows that drop a part of an artifact, `drop-anchored` for example, do not change who finishes.)

**Why this order.** Rows 1 and 2 come first because their texts win today. Row 3 stands above row 4, so a VM that was asked for is never replaced. Rows 1 and 2 also settle every case with no VM, so row 3 need not ask.

**The C shape** (as tried, `trial.diff`):

```c
typedef struct FinisherRow {
    const char *name;
    unsigned    entries;                     /* FE_MATCH | FE_SEARCH */
    bool      (*when)(const FinAsk *q);
    bool        built;                       /* its facts are the built machines' */
    unsigned    finishes;                    /* an ENGM_*, or 0: refused */
    void      (*refuse)(const FinAsk *q);    /* set exactly where finishes is 0 */
    FinBack     back;                        /* 0 is unstated, never an answer */
} FinisherRow;
```

One function, `finisher_set(fit, entry, row)`, writes `fit.by[entry]` and `fit.chosen` or `fit.search`; selection and the settle both call it (the trial wrote them in both places). When row 4 moves match-here to the DFA the settle also clears `fit.prefilter`, as today. `FinAsk` holds the compile, the tree, the fit so far, the boundary row's answer and the two explanations (`why`, `node_why`) with their places. The walk is `PCREC_FIRST_ROW_OR_NONE`.

## 3. When it is asked

| moment | asked for | facts new at that moment | rows looked at |
|---|---|---|---|
| selection, after `analyses[]` | match-here | hosts, G, the engine asked | all but `built` ones |
| selection, after the prefilter and its language | search | is there a prefilter, in which language | the same |
| the driver, where NEVER-MATCH stands today (compile.c:4669) | both | do the machines admit a match | `built` rows ABOVE the standing one |

- **The split is decided in selection, whole.** The note thought its language was known "only later (machines being built)". Every input of that choice exists in selection (the driver's own comment says so), so its table `pflw_rows[]` is asked there, once, and the driver reads the row. S24's first hand test goes.
- **The retry after an empty match** has no answer of its own: `iter_retry_rows[]` reads match-here's. That stays.
- **A compound's parts** are compiles of their own; each walks the table with its own `--engine`. The outer pattern's row is asked before the compound is chosen, and admission row A1 reads it.
- **An earlier attempt's "no"** arrives in two ways, both facts of the run: a struck row (`Ctx.finisher_struck`, one bit a row, in place of `split_denied`), or `dfa_disabled`, which stays the `dfa_overflow` row of `analyses[]` because it also supplies the text of `RX_ENGINE_WHY`. Each run starts with nothing struck, as today (S5987).
- **The split's switch** is a condition of row 8, read there and nowhere else.

## 4. How the texts stay (S11, S12)

The `captures` row of `analyses[]` keeps its verdict, its text and its place in the order, and **stops voting**: its mask is "no constraint". A reason is then "the row excludes the DFA, or it is the captures row and G is fixed, moving or live". So:

| finisher of match-here | `RX_ENGINE_WHY` |
|---|---|
| DFA | none: the artifact has none today either, and the undoing in S12 did nothing else |
| VM | the first reason in the order of `analyses[]`; if there is none, `--engine=vm` |

An artifact that row 4 moves keeps what selection wrote, as today. Refusals:

| today | after |
|---|---|
| `span_refuse`, `span_refusals[]` | row 1; the list does not change |
| `island_refuse`, four tests by hand | `island_refusals[]`, four rows in the same order: no engine; groups; a construct that needs the VM; `--engine=vm`. Row 2 asks "does one apply?", so the conditions stand once |
| the `--engine=dfa` arm of the `switch` | row 9's `refuse`, moved unchanged |
| `mask == 0` | the internal error where no row answers |

## 5. S20, and the tables beside this one

**S20: one mechanism, two rows.** The split and the group step can each be dropped, separately, but the way to drop is one: strike the row and ask again. Today only the split can be struck, because the group step runs only when the caller named the DFA.

**T3's row (named, not designed):** "moving groups by default" is a row beside `split` with `back = strike`. No new test in the driver, no new retry row. Two things to know then: `decline-split` retries once a compile, and two rows that can be struck need two; and T3 owes a bound on compile cost (S19).

| table | its question | what it shares with this one |
|---|---|---|
| `analyses[]` | which engines can run the pattern, and why not | writes hosts, G and the reasons; the finisher's table reads them |
| `engine_answer_rows[]` | the same for one node | nothing; it sits under `analyses[]` |
| `pattern_declines[]` | can the group step serve this pattern | asked by row 7 instead of a second copy of its five tests; its functions take the fit as an argument |
| `nfa_declines[]`, state and text limits | the same, once built | late; row 7's `back` |
| `pf_admits[]` | is there a prefilter | reads match-here's answer; the search's row reads its result |
| `pflw_rows[]` | in which language | asked in selection, after `pf_admits[]` |
| `fit_rungs[]` | what to try after a refusal | reads `back` for `decline-split`; otherwise unchanged |
| `docs/design/choice_ways_back.md` (no go) | ways back of optional parts | things that finish belong here, parts belong there |

**K278 needs nothing.** `drop-prefilter` drops a part, not a finisher: it reads "the VM finishes match-here" and "there is a prefilter", both written by this table's one writer before any attempt can fail for size. Its wait (`dial_spent`) stays its own. K281's case also stays: after an overflow row 10 answers, and if the smaller prefilter admits nothing row 4 still gives the empty artifact, so `fit_premul_applies` keeps its test of `dfa_disabled`.

## 6. What is deleted, and the readers

**Deleted, by name:** `split_open()` and `EngineFit.split_open`; the full-move test; the captures row's vote; the locals `mask` and `others` (one `hosts` is left); the `switch` on `opt->engine`; `island_refuse()`; the split's test in the driver; NEVER-MATCH's test in the driver; `split_denied`; `EngineFit.engines` (written, read by nobody); `EngineFit.dfa_but_captures` (it is "hosts has the DFA"); the second writer of `Ctx.product.dfa`; `pcrec_mark_finish_attach`'s three conditions.

**Added:** `finisher_rows[]`, `island_refusals[]`, `EngineFit.hosts`, `.by[2]` (the standing rows), `.pflw`; `Ctx.finisher_struck`; `pcrec_finisher_settle`, `_strike`, `_is_group_step`; `pcrec_prefilter_language`, `pcrec_prefilter_collapses`. Trial, without comments: 226 lines in, 238 out.

`Ctx.product.dfa` stays as a latch, written once with the search's answer. Row 4 must not touch it: its readers ask what the machines were built from.

| reader (grep: `fit.chosen`, `fit.search`, `pcrec_fit_split`, `caps_verdict`, `product.dfa`) | change |
|---|---|
| `pcrec_mark_finish_attach` (mark_finish.c:166) | asks "does `group-step` stand?" |
| `pd_*` (mark_finish.c:44 to 48) | take the fit; `pd_needs_vm` reads hosts |
| `fit_decline_split_applies`, `split_drop` (compile.c:1840, 2240) | read `back` and the row's bit |
| the language gate (compile.c:4441 to 4479) | reads `fit.pflw` |
| `size_term_applies`' split test (compile.c:4801) | calls the new `split_drop`; its condition stays |
| `prefilter_decision`, `run_possessify`, `run_revdet` (select_engine.c) | none |
| the retry rows and size readers (compile.c:708, 1543, 1699, 1742, 1819, 2852, 2863, 2920, 3847, 3947) | none |
| lowering, emission, notes, facts out (compile.c:4275, 4495, 4714, 4949, 4978, 5065) | none |
| `ir_refusals[]` (compile.c:2988), `group_fill_rows[]` (emit_dfa.c:2268) | none: they read G |
| `cand_finish_of`, `dfa_writes_entries`, two `fit.chosen` and three split tests in emit_dfa.c; eight split tests in emit_vm.c | none |
| `retry_*_applies` (emit_iter.c:36, 41), `a1_dfa_chosen` (compound.c:280), the inlines at internal.h:6533, 6541, 7232, 7241 | none |

## 7. How it is seen

- **Trace** (`-DPCREC_CAND_TRACE`): one record an ask, before a refusing row refuses: `CANDTRACE finisher match vm`, `.. search split`, `.. built empty`. It adds records, so a `--trace` comparison across this landing declares them (`--trace-declared`).
- **For a caller, nothing new.** `RX_ENGINE`, `RX_VM_SEARCH`, `RX_ENGINE_WHY` and `RX_ENGINE_SEL` already tell the answer.
- **`--list-axes` does not change:** `engine-route` lists the stamp's values, `vm-free-search` its two; the second's text states row 8 in prose (axes_dump.c:975) and gets a comment naming the row. Listing the table itself would change output: a line for [IFACE-PUSH].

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

By hand, `(a)$b` with `--engine=dfa`: G is fixed and there is no prefilter, so row 4 has nothing to change and `addition` stands; the artifact is empty either way.

**Reach** (7,696 patterns, `rows.txt`): by default `no-groups` 4,207, `vm` 2,906 (search 2,380), `split` 526, `empty` 28, `addition` 7 (no VM can run them), `and-refused` 29; with `--engine=dfa` `addition` 581, `group-step` 450, `dfa-refused` 1,879; with `-e utf8 --ucp` `boundary-refused` 306. No row is without a pattern.

## 8. Build units and the gate

Each is a no-mover and lands alone. The trial held all three together; A and B were not run by themselves, so each runs the gate at its own landing.

| unit | what | files | sabotage rows |
|---|---|---|---|
| **A** | `pflw_rows[]` is asked in selection; the driver reads `fit.pflw` | compile.c, select_engine.c, internal.h | none moves |
| **B** | `island_refuse()` becomes `island_refusals[]`, with `FinAsk` as its argument | select_engine.c | S3035: its fourth row |
| **C** | the table, all ten rows; strikes; the settle; the captures row stops voting; the attach asks the row; the trace | select_engine.c, compile.c, mark_finish.c/.h, internal.h; comments in axes.def and axes_dump.c | new anchor, same meaning: S40 (delete row 5), S5445 (row 6), S5918 (row 7), S5600, S5601, S5602, S5604, S5953 (row 8), S5605 (`vm-asked` for match-here only), S5606 (the strike), S5933 (row 4 without its group-step half). **New, 2 ids:** the captures row gives no reason; row 4 deleted |

A and B are independent; C needs both. Row 4 cannot follow in a later unit: while the driver still moved an empty machine by hand, the standing row would say `split` for an artifact that no longer is one.

S4481, S4530, S5412, S5416, S5607, S5608, S5609, S5610, S5616, S5917, S5987, S739 keep their anchors (checked on the trial with `m6read_check_sab_anchors.py`). Needed: 2 sabotage ids; no deny bit, no abi bump, no spec change.

With C: one line in `tests/core/run_core_tests.sh` counts the functions that write `fit.chosen` or `fit.search` (1), register row 62 closes, and `src/opt/CLAUDE.md`, `src/opt/NOTES.md` and `src/core/internal.h`'s comments on the split and on `product` are brought up to date.

**The gate is `scripts/emit_sweep.py`; no new script.** `--ref <the unit's base> --bin build/pcrec --no-differ-floor`, and `--streams c-default,stderr` with every `--extra`. Trial against the base, 9,633 patterns, 14 jobs of 16 cores (`runs.txt`):

| arm | seconds | movers |
|---|---|---|
| all streams: default, `--engine=vm`, `--emit-ir`, facts, listings, `--source` files | 62 | 0 |
| `--extra=--engine=dfa` | 52 | 0 |
| `--extra=-fno-vm-free-search` | 33 | 0 |
| `--extra=-fprefilter-collapse` | 31 | 0 |
| `--extra="-e utf8 --ucp"`, and the same with `--engine=dfa` | 83, 105 | 0 |
| limits lowered as in the sweep's variant `lowboth` (32 splits are struck), and the same with `--engine=dfa` | 18, 50 | 0 |
| patterns with `&` (`--no-corpus --patterns-file`, `--extra="--features all,bool-ops"`), three engines | 5 | 0 |

About seven and a half minutes in all; the first row is the one-minute loop while building. **`-fprefilter-collapse` is not optional:** it is the only way to a split whose prefilter is loosened, since every other loosening follows a "no" that already took the split or the DFA away.

**The sweep sees mistakes.** Planted in the trial: no row 4, 32 movers; the captures row gives no reason, 2,697 movers and 8 messages; row 8 without the language condition, 0 by default and 0 with lowered limits, 143 patterns refused on one side only with `-fprefilter-collapse` (`plants.txt`).

## 9. The standing questions of docs/design/CLAUDE.md

1. **Regime:** not relevant; nothing is timed and no number decides a row.
2. **Independent control:** relevant. The gate compares with the compiler of the unit's base, which holds the old tests and shares no source with the table. The corpus is counted by the sweep's own floors; the reach of each row is counted from the trace.
3. **Regeneration:** not relevant; there is no data file.
