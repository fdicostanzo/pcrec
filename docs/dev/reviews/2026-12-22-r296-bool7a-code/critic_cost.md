# critic COST, round bool7a-code (r296)

Subject bb4b4b479, base 63f2633c1. Scratch: R/cost (run.sh, gen.py, probe.c, nfa_probe.c, span.c). `nfa_probe.c`, `nfa_hi.c` and
`dfa_span.c` are MY edited copies, linked ahead of the subject's libpcrec.a; the subject tree is untouched.

## Findings

### COST-1 CONFIRMED: a route with no advice cell prints "(null)" to the caller, and nothing catches it (severity: design; effort XS; blast radius: U7d's refusals; src/ir/dfa.c:301, :394-407, :418)
Not reachable today: no row whose text reads `advice` has a NULL cell. It is wrong for the stated next use (U7d gives a span its own advice).
- Input: a copy of dfa.c with `ROUTE_SPAN` added to `DfaRoute` before `ROUTE_N` and read by `decline_arrival`; the `ADVICE` macro left as is.
- Observed: compiles clean under `-Wall -Wextra -Wshadow -Werror` (make strict's flags). `(?:a|b)*a(?:a|b){15}`, engine dfa, prints
  `pattern too complex for the DFA engine (>32000 states; (null))`.
- Expected: a build error or a loud internal error. NULL means "the text names its options itself" on three rows and, silently, "forgotten"
  on the other six; the two are not told apart.
- Fix: one flag or an invariant in `decline_arrival` (a row that reads advice has a non-NULL cell for this route).
- Same column, second limit for U7d: `refuse_list` and `refuse_states` hard-code "; %s)". span_row.md "Size and limits" wants context sets/atoms as
  "today's text without try --engine=vm" (no cell gives that: "" leaves "machine; )") and a wholly different sentence for states ("this '&' needs
  more than N DFA states; ..."). So U7d edits those render functions too; the column alone does not carry the third route.

### COST-2 SUSPECTED: the two accessors are derived in the direction that makes U7b's edit wrong by default (severity: design; effort XS; blast radius: sites A, B, C and `decline-product`; src/core/internal.h:6532-6545)
`pcrec_look_product_bearing` (budgeted) RETURNS `pcrec_checker_bearing` (any). U7b is to add the span to the second. That one edit then also makes
"budgeted" true for a span, and span_row.md's table wants it FALSE when a span is present. The comment says so; the code default is the opposite.
- Would confirm: U7b's diff adding the span half to `pcrec_checker_bearing` only.
- Fix: let the budgeted accessor state its own condition (`product.first && product.dfa`), and let "any checker" be derived from it. Same answers today.

### COST-3 CONFIRMED: the (owner, operand) hash uses only its low bits, so the multiplier does nothing, and one ordinary body length puts every owner in one slot (severity: speed, very small; PRE-EXISTING, kept by the re-key; effort XS; blast radius: compile time only; src/ir/nfa.c:852-856)
`(x * odd) & (2^k - 1)` depends only on the low k bits of x. Consecutive lookarounds sit a constant stride apart in the arena.
- Command: `probe` over `BODY(?:(?<=BODY)...n times){m}z`, real owner addresses, BODY of length L.

| case | owner stride (16-byte units) | mean probes | max |
|---|---|---|---|
| L=5, n=32, m=128 | 243 | 1.46 | 2 |
| L=6, n=32, m=128 | 256 | 9.78 | 30 |
| L=6, n=64, m=256 | 256 | 9.14 | 30 |
| L=6, n=64, m=256, slot taken from bits 16 up | 256 | 1.09 | 3 |

- The max stayed at 29-30 for n = 64, 128 and 256, so it did not grow with n there. I read that as arena block boundaries breaking the run; not checked.
- Cost: SUBJECT/BASE is 1.0008 on the same input, so this is no regression, and 9 probes per lookup do not show in the total. internal.h:3103's "O(1)" is
  not what this family does.
- Fix: take the slot from the product's high bits.

### COST-4 CONFIRMED: a node-keyed open-addressing table is written four times (severity: maintenance; effort S; blast radius: compile-side only, no-mover; the change re-keys one member)
Members: `chk_slot`/`chk_find`/`chk_map_add` nfa.c:852-891; `go_memo_slot`/`go_memo_put` src/facts/groups.c:117-141 (the same low-bit multiply);
`lc_slot` src/facts/landctx.c:59-80 (no multiply); `lj_slot`/`lj_id` src/parse/mod_lookaround.c:581-592 (mixes and takes high bits: the good one).
- The guide's rule: at about three dispersed members, propose the unified table. No register row names it (grep of architecture.md for hash / node map / pointer-keyed: no such row).
- General form: one map from (node, small int) to int, in src/core, storage given by the caller. It unlocks one hash fix (COST-3) for all four.
- Trigger: the fifth member, or U7c if it needs to look up a node's operands. Not a reason to hold U7a: propose a register row.

### COST-5 CONFIRMED: sentences the change left stale (severity: doc; effort XS; no blast radius)
New facts contradicting live text:
- src/core/internal.h:2966 (the PcrecChk comment this change rewrote): "an `N_CHK` carries only its index". It now carries `role` too.
- docs/design/checkers/checkers.md: "the node carries only `chk`". Same.
- docs/design/checkers/checkers.md: "a back-pointer per checker (`PcrecChk.look`)". Now `owner`.
Old function named (`nfa_chk` no longer looks up, writes the entry or sets the machine NULL; `chk_entry` does):
- src/opt/dfamemo.c:508 "nfa_chk writes it NULL at each NFA build".
- tests/core/product_check.c:447-448 and :494-495 "`nfa_chk`'s node-keyed lookup".
- tests/mech/sabotages/S3789_nchk_not_counted.sh:1 and S4414_chk_node_lookup_skipped.sh:2 (headers; both SAB_DESC lines were updated).
- docs/design/checkers/checkers.md "node-keyed `nfa_chk`".
At landing: span_row.md ("U7a starts once ..."), :164 and :299 (their "today" columns describe the base).

### COST-6 CONFIRMED: PcrecChk is 40 bytes where 32 would do (severity: size, negligible; effort XS; src/core/internal.h:2978-2984)
24 before, 40 after: `operand` (int) and `side, pol` each sit alone in an 8-byte slot. `operand` beside `side, pol` gives 32 (arithmetic, not built). One per
hosted node, so it is worth doing only if the struct is edited anyway.

## PROBED-AND-HELD

**Compile cost: flat.** `perf stat -e instructions:u`, `setarch -R`, least of 3 runs, `pcrec-harness --features all`. S/B = SUBJECT/BASE; spread = BASE max over min.

| pattern | BASE | SUBJECT | S/B | spread |
|---|---|---|---|---|
| `[a-z]+@[a-z]+\.com` | 55,789,828 | 55,790,599 | 1.00001 | 0.019% |
| `foo(?=bar)[a-z]+` | 115,664,575 | 115,665,258 | 1.00001 | 0.009% |
| `(?<=foo)bar` | 70,265,211 | 70,265,935 | 1.00001 | 0.013% |

| family (gen.py) | sizes | SUBJECT, ratio per doubling | S/B at each size |
|---|---|---|---|
| same: n distinct nodes in a row | 200, 400, 800 | 1.84, 6.81 (800 is refused on code bytes on both sides, after retries) | 1.00003, 1.00009, 0.99992 |
| alt: n alternatives, each a lookahead | 32, 64, 128 | 1.39, 1.72 | 1.00002, 1.00000, 0.99999 |
| rep: one lookbehind, n copies | 1000, 2000, 4000 | 1.10, 1.17 | 1.00065, 1.00115, 1.00194 |
| both: n/8 nodes, n copies | 64, 128, 256 | 1.26, 1.77 | 1.00020, 1.00040, 1.00125 |

Six more pairs from COST-3's family (up to 128 nodes under 256 copies): S/B 1.00042 to 1.00093. The worst, rep-4000, is about 14 more instructions per copy.
The growth ratios are BASE's too.

**Touched loops.**
- `chk_find` nfa.c:861: one call per lowered copy of a hosted node per NFA build; probes bounded by the full run (table under half full), measured above.
- `chk_map_add` nfa.c:877: re-inserts all k entries at each doubling, so amortised constant per entry.
- `chk_entry` nfa.c:903: `chks[]` copied at each doubling, same.
- `prod_open` dfa.c (the per-checker loop) and `build_dfa_body`'s entry scan: one constant test more or changed per item, same bounds.
- `look_lb_pass` dfamemo.c and `checker_build`: a field read changed; bounds unchanged.

**Probe lengths, operand 0, real addresses:** same-200 mean 0.79 max 4; same-800 1.04, 6; alt-128 0.34, 1; rep-1000 1.00, 1; both-128 2.31, 4 (a lookup in an
empty slot counts 0). **Operands, stand-alone fill of the same hash with those owners (an insert into an empty slot counts 1):** k = 2 to 8 on those five sets: mean 1.00 to
1.84, max 9. On COST-3's stride-256 owners, for the k printed (2, 4, 8): mean 2.90 to 10.44, max 31, against 4.99 to 9.78 and 30 at k = 1. Adding the operand makes no set clearly worse.

**Sizes:** NState 72 -> 72 (`role` took a padding byte; `chk` still at 52). Nfa 112 -> 112. PcrecChk 24 -> 40. Ast 96.

**Siblings that are fine as they are.**
- `ChkRole` beside `ChkSide`/`ChkPol`: a node fact, not an entry fact; START and TEST of one owner share an entry, so it cannot live there.
- `DfaRoute`: a sibling of the bools `Dfa.island`, `NfaLower.island` and `Ctx.island_route`. The question "can the VM take this instead" is also asked at `fit_sel1_eligible`
  (compile.c:1442) and in `--emit-ir`'s refusal (compile.c:3764 on). General form: one accessor they all read. Trigger: U7d, which must add the span to each. Not for U7a.

**Register rows.** None that I found fires. Row 3 (refusal table) is the neighbour, but its event is the next force flag and its sites are in select_engine.c and compile.c. Row 5
(kind defaults) is U7b's. Row 54 (recorded-value column) is not touched. COST-4 would be a new row.

**Not checked:** wall time; optimizer flags other than the build's; patterns with captures; the corpus (the coordinator's sweep).

## End
CRITIC COMPLETE
