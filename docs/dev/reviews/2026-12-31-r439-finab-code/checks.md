# CRITIC checks, r439 finab-code

Plants are PLANTS.txt's numbers. `mutant n` is `CRITPL=n borrow.49e85404/build/pcrec`. All refusals below also ran on BASE and are identical there.

## Findings

### C1 CONFIRMED, severity maintenance (test gap), effort 2 lines. BASE has it too.
**`island_refusals[]`: nothing holds the "no construct needs the VM too" test of row `groups`, nor which construct row `needs-vm` names and where.** src/opt/select_engine.c, `ir_groups` and `refuse_island`.
Plants 3 (row `groups` without `!q->node_why`), 10 (`needs-vm` names `why`, not `node_why`) and 11 (`node_why` with `why`'s place) leave `reject` green (so are `fixedcaps` for all three and `core`). The two `reject` rows nearest have a group OR a `\K`, never both.
Command: `pcrec -e utf8 --features all -p rx -o o.c --pattern '(*UCP)\b(a+)\Kb'`
| | text |
|---|---|
| BASE, subject | `... needs the character-stepped DFA, and \K at pattern offset 12 needs the VM engine, which cannot read that word set yet; ...` |
| mutant 3 | `... which reports a group only at a fixed place; pass --no-captures, or restrict ...` (advice that does not work: `\K` still needs the VM) |
| mutant 10 | `... and capture group at pattern offset 8 needs the VM engine ...` |
| mutant 11 | `... and \K at pattern offset 8 needs the VM engine ...` |
One row catches all three (tests/reject/run_reject_tests.sh, beside "the leftmost Unicode word context named"):
`reject_char_step "a moving group and \\K: the construct is named, at its own place" 'R:needs the character-stepped DFA, and \K at pattern offset 12 needs the VM engine, which cannot read that word set yet; restrict the word set with (?aW) (pattern offset 6)' '(*UCP)\b(a+)\Kb'`

### C2 CONFIRMED, severity maintenance (test gap), effort 1 line. BASE has it too.
**No check holds that `vm-asked` is the LAST row.** Plant 7 (asked first) leaves `reject` and `fixedcaps` green, though the text moves on 24 of 63 refused patterns of my list under `--engine=vm`. The one `--engine=vm` row in `reject` is `(*UCP)\bx`, where no other row applies. The order is what the table adds, and design section 4 states it ("four rows in the same order").
Command: `pcrec -e utf8 --features all --engine=vm -p rx -o o.c --pattern '(*UCP)\b(\w+)x?\B'`
BASE and subject: `... which reports a group only at a fixed place; pass --no-captures, or restrict the word set with (?aW) (pattern offset 6)`. Mutant 7: `... which --engine=vm excludes: ...`.
Row: `reject_char_step "--engine=vm beside a moving group: the group is named first" 'R:which reports a group only at a fixed place; pass --no-captures, or restrict the word set with (?aW) (pattern offset 6)' '(*UCP)\b(\w+)x?\B' --engine=vm`

### C3 CONFIRMED, severity doc, effort small. New with this change (BASE's words were true, or only half stale).
**Comments that still say the driver's build gate decides the language.** Selection decides it now (`pcrec_prefilter_language`); the gate reads `fit.pflw`.
| place (subject) | text | now |
|---|---|---|
| src/opt/select_engine.c:1401 | "the collapse decision itself lives at `src/core/compile.c`'s build gate, where the two bits are read" | both bits are read in `pcrec_prefilter_language`, called from this same file at :1978 |
| src/opt/select_engine.c:1416 | "HERE rather than at the build gate that decides the LANGUAGE" (and "Declining the collapse at the build gate") | the gate decides no language |
| src/core/internal.h:5689 | `collapse_reason`: "the build gate reads it as 'force the collapse'" | `pcrec_prefilter_language` does; the gate reads it only for K179's `exact_unbuilt` |
| src/gen/emit_vm.c:12579 | "Both halves come off `EngineFit`, written once at `src/core/compile.c`'s gate" | the reason is written in selection, the NFA size at the gate |
| src/core/internal.h:4231 | `prefilter_collapsed`: "IT IS NOT SET BY `pcrec_select_engine` ... decided by MEASURING the exact machine" | the field is still written by the driver, but it copies the row selection chose; nothing is measured. The "measuring" half was stale on BASE; that selection does not decide it is false since unit A |
| src/core/internal.h:10699 | `pcrec_has_collapsible_rep`: "`compile.c`'s build gate reads it to decide whether rebuilding is worth an NFA" | read through the kind mask, in `pcrec_prefilter_language` (half stale on BASE) |

### C4 CONFIRMED, severity doc, effort 3 words each. The table's own header says more than the code does.
src/opt/select_engine.c, the comment above `IslandRefusal`:
- **"No row holds where the DFA can run"** is false for row `vm-asked`: `(*UCP)\b(a)b` compiles to the DFA, and with `--engine=vm` that row refuses it while `mask` still holds the DFA. True: "no row holds where the DFA can run and `--engine=vm` was not asked".
- **"The message is the set's name, `says`, ..."**: for `no-engine` it starts with "a start anchor (...) beside a word boundary ..." or "a lookaround beside ...", the exclusion's text (`island_excls[]`), not the set's name.

### C5 CONFIRMED, severity maintenance (test gap on an ANSWER), effort 5 lines. BASE has it too (`pfc_wanted`'s first conjunct).
**No suite the coordinator ran holds `fit->chosen != ENGM_DFA` in `pcrec_prefilter_language`**, which its own comment calls "THE WHOLE SAFETY ARGUMENT". Plant 16 leaves `run_prefilter_collapse.sh`, `run_prefilter_tests.sh` and `run_fallback_table.sh` green, and the compiler then gives wrong answers:
| `-fprefilter-collapse`, `a{0,3}b`, subject `aaaaaab` | match |
|---|---|
| subject, BASE | 3 to 7 |
| mutant 16 | **0 to 7** |
Why unseen: every pattern those suites compile with the flag takes the VM. The five `tests/startset` fixtures run under the flag hold one DFA pattern the plant moves (`\b[a-z_][a-z0-9_]{0,31}=...`), with no name over 32 bytes in the subjects I read. No sabotage row plants it. `make test-axes` runs the corpus under the flag, but it is opt-in; I did not run it on the mutant.
Row (tests/codegen/run_prefilter_collapse.sh, after the `lang_witness` rows):
```
# The DFA is the engine: the flag must not touch its language.
if emit "$WORK/dfa_f.c" -fprefilter-collapse -- 'a{0,3}b' && emit "$WORK/dfa_d.c" -- 'a{0,3}b' \
   && grep -q '^#define RX_ENGINE "dfa"' "$WORK/dfa_d.c" && cmp -s "$WORK/dfa_f.c" "$WORK/dfa_d.c"; then
    ok "[lang] a DFA artifact is the same bytes under -fprefilter-collapse"
else bad "[lang] 'a{0,3}b': -fprefilter-collapse moved a DFA artifact, or it is no longer one"; fi
```
Expected text, run on BASE and subject: `RX_ENGINE "dfa"`, both artifacts byte-identical. Better still beside it: the answer 3 to 7 on `aaaaaab`.

### C6 CONFIRMED, severity maintenance (house rule 1.9), effort: a sentence, or a move. New with this change.
**Selection (layer `opt`) now calls up into the driver (`compile.c`) to have a decision made.** `nm` over the two trees: `select_engine.o` takes 3 names defined by `compile.o` on BASE (`pcrec_axis_on`, `pcrec_ctx_fail`, `pcrec_xaxis_rows`), 4 on the subject: `pcrec_prefilter_language`. The first three are services (an axis test, a refusal, a list of rows); this one makes a decision. coding.md 1.9: "a new cross-layer call is invisible to every check in the tree, decide its direction yourself, at the point you write it".
The design rules WHERE it is asked and lists the files (section 8, unit A); it does not mention the direction, nor do the comments. All of the table's inputs sit left of `opt` (flags, kind mask, `nullable`, `collapse_reason`); what keeps it in compile.c is `pflw_value`'s read of `fit_rungs[]` and the `.axlist` reader at :2488. Cheapest: say so in the function's comment. A move would touch S642 and `first_row_check.py`:307 to 317, which name the file.

## PROBED-AND-HELD
**Each row and condition of `island_refusals[]`** (`reject` = tests/reject/run_reject_tests.sh)
| row, condition | a pattern (`-e utf8 --features all`) | held by |
|---|---|---|
| `no-engine` | `(*UCP)^\bfoo`; `(*UCP)\bx\|^y` | `reject`, 2 rows (plants 1, 9) |
| `groups` applies, and stands before `needs-vm` | `(*UCP)\b(\w+)x?\B`, `(*UCP)\b(a)?` | `reject`, 2 rows (plants 2, 8; 13 for the verdict written too late) |
| `groups`: no construct needs the VM | `(*UCP)\b(a+)\Kb` | nothing: C1 |
| `groups`: the groups are tracked | none can reach it (below) | none needed |
| `needs-vm` | `(*UCP)\bx\Ky` | `reject`, 1 row (plant 5) |
| `needs-vm`: which text, which place | `(*UCP)\b(a+)\Kb` | nothing: C1 |
| `vm-asked` | `(*UCP)\bx --engine=vm` | `reject`, 1 row (plant 6) |
| `vm-asked` last | `(*UCP)\b(\w+)x?\B --engine=vm` | nothing: C2 |
| the message's own place | `(*UCP)\bx --engine=vm` | `reject`, 2 rows (plant 12) |
- **Plant 4 cannot be shown.** It needs the DFA excluded, no construct to name, and groups not tracked. The rows that exclude the DFA without naming a construct are `captures` (tracked by definition), `look-declined` and `dfa_overflow`. The last two exist only on a retry: `fit_sel1_eligible` denies those retries on `island_route`, and a lookaround beside the set is refused by `no-engine` before any retry. By the same argument the arm `q->why ? q->why : "this pattern"` in `refuse_island` is never reached. Both were so on BASE. Run: 67 patterns under 4 option sets, 0 differ for plant 4 over 130 refusals.

**Each condition of `pcrec_prefilter_language`** ("suite" = it went red in STATUS; "compile" = the plant moves the stamp a named row pins, its suite had not landed when I closed)
| condition | a pattern | held by |
|---|---|---|
| a forward scan (plant 14) | `(a){2,3}b --engine=vm -fprefilter-collapse` | nothing can show it: `pflw` and the reason are read only where there is a scan. 18 comparisons (C, `--emit-ir`, `--emit-facts`): 0 differ; three suites green |
| the reason reaches the job (15) | `(a)b` | suite: `run_prefilter_collapse.sh` 11 FAIL lines, `run_fallback_table.sh` 10 |
| the DFA is not the engine (16) | `a{0,3}b -fprefilter-collapse` | nothing in the three suites: C5 |
| not denied (17) | none can reach it | with the force flag selection has refused before; with a rung, both collapse rungs carry the deny as their `.deny`, so no reason is set. Redundant, on BASE too |
| a collapsible repeat (18) | `(a)b -fprefilter-collapse` | compile: stamps "forced" for "no counted repeat"; the `[why]` row of `run_prefilter_collapse.sh`:286 |
| the rung reason (19) | `(1{0,30}?[^]abc][^abc]){28,30}0+\|a` | compile: loses its prefilter; row `pflw-sel1` |
| `-fprefilter` told to the table (20) | `^(a{2,9})*$ -fprefilter -fprefilter-collapse` | compile: "exact" for "count-collapsed". No row pins this pair of flags; `-fprefilter` on the SIZE rung has rows (`seq-pfc`, `note-pfc`, resource `FPPAT`), not run here with the plant |

**Sabotage rows.** S3035 plants what its header says: mutant 6 makes the same edit, the VM build stops at an internal error and the `reject` row "--engine=vm" goes red. S5413 anchors on `analyses[]`' `island` row, untouched; only its comment changed, truly; its suite `reject` holds `(*UCP)^\bfoo`. `scripts/m6read_check_sab_anchors.py` on the subject: 2,647 rows, 2,746 anchor sites, all resolve (without `--compile`).

**Sites still deciding outside the two tables**
| site | decides | ruled? |
|---|---|---|
| `pfa_nullable_collapsed` (select_engine.c) | IF there is a prefilter on a rung | yes, design section 5 (`pf_admits[]`) |
| `fit_collapse_can_help`, the rungs' `.deny` (compile.c) | whether the collapse is tried after a refusal | yes, section 5 (`fit_rungs[]`) |
| the driver's `split_open && !collapse && !split_denied` | who finishes, reading the row | yes, unit C |
| the refusal of both collapse flags together (`prefilter_decision`) | a contradictory request | not named; a request check, no language chosen |
| `island_excls[]` | whether the DFA can run at all beside the set | not named; row `no-engine` reads its answer, asks nothing twice |
| `span_refusals[]`' boundary row | `&` beside a boundary | yes, row 1 before row 2 |
| the driver's "a start anchor reached the character-stepped DFA" | an internal error only | backstop |
No condition of either table is spelled a second time in the added code.

**Words.** Every comment and NOTES.md line the diff adds or edits read against the code: true, but for C4. The names `island_refuse` and `pfc_*` are gone from src/ and tests/; left in design documents (`dec_fallback.md`, `eng_compose_arch.md`, `wide_class_arch.md`, `state_code_arch.md`), which describe earlier trees. docs/spec names neither, and needs no edit. House rules 1.4, 1.5, 1.8, 1.10 and the first-row walker: held.

NOT DONE: plants 18 to 20 in the suites; `make test-axes` on plant 16; `--compile` of the anchor check.

## End
CRITIC COMPLETE
