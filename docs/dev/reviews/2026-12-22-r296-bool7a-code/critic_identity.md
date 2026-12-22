# CRITIC identity, round bool7a-code (r296)

Subject bb4b4b479, base 63f2633c1. Read-only; 156 in-process pcrec compiles (78 pairs).

## Findings

No input was found that gets a different answer, artifact, refusal, note, exit code or internal order.

### IDENTITY-1 CONFIRMED: the two accessors are layered the wrong way round for U7b's stated edit (severity: maintenance; effort: 2 lines; blast radius: none today; src/core/internal.h:6532-6545)
- Input: none today; both accessors answer the same. This is about the next use named in the design.
- Observed (by reading): `pcrec_look_product_bearing` (budgeted) is defined as `return pcrec_checker_bearing(cx)`. The design says "U7b derives the first's span half from `Ctx.span`", an edit to `pcrec_checker_bearing`.
- Consequence: made as written, that edit also makes the budgeted accessor true on a span-only attempt. All of its readers then take the lookaround budget: site A (src/opt/dfamemo.c:513), site B (src/ir/dfa.c:492), `decline-product` (src/core/compile.c:1472) and the check at compile.c:3366. D213 / "Size and limits" say the 16,384-cell budget does not apply to `&`. The comment states the intended answer ("it will answer no here") but nothing in the code holds it.
- Expected: the narrow one states its own condition and the wide one is built on it: `pcrec_look_product_bearing` = `product.first && product.dfa`; `pcrec_checker_bearing` = `pcrec_look_product_bearing(cx)`, to which U7b adds its span half. Answer-identical today.
- Not run: no span exists to run it on.

### IDENTITY-2 CONFIRMED: `chk_entry` drops the caller's body, side and polarity on a hit, unchecked (severity: maintenance, optional; effort: one assertion; blast radius: none today; src/ir/nfa.c:903-908)
- Today the three are functions of the node and the build, so a hit cannot disagree. BASE computed them only on a miss, so there was nothing to disagree with.
- In U7c two sites (START and TEST) will ask for the same entry. If one passes a wrong polarity or body, the first asker wins silently.
- Suggested for U7c rather than now: assert `body`, `side` and `pol` equal on a hit.

## PROBED-AND-HELD

### (a) key, table, order, role: from the code
- **Key.** BASE matched `look == a`; SUBJECT matches `owner == owner && operand == operand` (nfa.c:867). The one caller passes operand 0 and `a` (nfa.c:950), so the predicates are equal.
- **Hash.** With operand 0 the slot expression reduces to BASE's (nfa.c:851-856). Growth thresholds and probe loops are unchanged. The index is answer-free: entry numbers come from `nchk++`.
- **Construction order.** BASE filled the entry, made the `N_CHK` state, then incremented `nchk` and indexed. SUBJECT finishes the entry and index, then makes the state. No NFA state is made in between, so state numbers are equal. NFA states are malloc'd, so the arena order (list, then map) is also equal.
- **The one visible window of that reorder**: the NFA cap or an allocation failure at the `N_CHK` state itself. SUBJECT then leaves with `nchk` one higher. Both leave by longjmp, and `pcrec_build_nfa` resets `nchk` and the map (nfa.c:1317-1319) before any reader. Run: a first lookahead placed at 0 to 3 states around the cap under `--engine=dfa`, one on the default engine, and 60,000 copies: same text and same `decline=product site=nfa-states` trace.
- **`m`.** BASE wrote NULL; SUBJECT's compound literal zeroes it.
- **Old `look` readers.** `look->l` became `body`, set to `a->l` at entry creation; the dump checked `body == owner->l` at every host build, 0 exceptions. `look->reg_at` became `owner->reg_at`. No `chks[].look` reader remains in src/, lib/ or cli/ (the other `->look` hits are the NFA lowering record).
- **Role.** `nst` zeroes each new state (nfa.c:183), `nfa_chk` sets the role, the distance pairing copies the whole struct (nfa.c:1430 area), the memo copies the whole array. `nstate_same` does not compare it, which is sound because `nchk != 0` bypasses the memo (dfamemo.c:488). It sits in former padding: `sizeof(NState)` is 72 on both.
- **UPCOMING by name.** `ChkSide` has two values, so `side == CHK_UPCOMING` equals `!cons` (dfa.c:1719-1721); same for `reach_agree`.
- **Accessors.** Same expression as BASE; the four callers are unchanged.

### (a) runs
- `identity/dump.c` wraps `pcrec_build_min_dfa` and prints, at every host build, the checker list (owner and body offsets, side, polarity, built or not, reach), every `N_CHK` state and every seventh other state, the subset charge and DFA sizes, then the rc, message, and length and hash of the C text. `PCREC_DFA_BUILD_TRACE=1` goes to stderr.
- 78 patterns: 3 to 40 hosted lookarounds in one pattern (both sides of 4, 8, 16 and 32), counted and nested repeats, both polarities of one body, lookbehinds and reverse builds, a DEFINE body and calls, `{0}`, `^` and `(?m)`, UTF-8, the NFA cap.
- Result: stdout identical (9,015 lines) and trace identical (3,322 lines), no non-zero role, no non-zero operand. Largest checker list 40; most `N_CHK` states summed over one compile's builds 240.
- The coordinator's corpus sweep: 0 movers in 8,148 patterns on three arms (read, not repeated).

### The key and hash for U7c
- Right for several operands: the full pair is compared, so a slot clash only costs a probe.
- `sizeof(Ast)` is 96, so neighbouring owners are 6 slots-before-hashing apart; operands 0 to 5 cannot clash with the next node, 6 and up can.
- Simulated with the subject's slot formula (4 to 2,000 owners, 1 to 20 operands, 0 to 6 nodes between owners): worst mean 3.81 probes, worst single 14, at 200 adjacent owners with 20 operands each. With one or more nodes between owners, no case passed 8. This used synthetic addresses, not a real parse.
- A span owner reaching `checker_build` before U7c changes it is loud: `pcrec_look_is_product` (dfamemo.c:334) gives an internal error.

### (b) the decline table, nine rows, both routes
`identity/table.c` includes each tree's own dfa.c, overrides its three exits and calls `decline_arrival` directly: 9 rows x 2 routes x optional or mandatory x 3 or 4 arguments = 120 cells. The outputs are byte-identical (535 lines), covering flags, refusal, `why`, `pcrec_decline_render`, the site name and the recorded fields. The arguments are synthetic (limit 32, noun "context sets"), so the nouns below are the probe's, not the row's; each call site's argument is unchanged in the diff.

Mandatory arrivals:

- **context-sets**, route vm
  - BASE:    `pattern too complex for the DFA engine (more than 32 context sets on one machine; try --engine=vm)`
  - SUBJECT: `pattern too complex for the DFA engine (more than 32 context sets on one machine; try --engine=vm)`
  - why BASE / SUBJECT: `dfa overflowed: >32 context sets` / `dfa overflowed: >32 context sets` (SAME)
- **context-sets**, route island
  - BASE:    `pattern too complex for the DFA engine (more than 32 context sets on one machine; restrict the word set with (?aW))`
  - SUBJECT: `pattern too complex for the DFA engine (more than 32 context sets on one machine; restrict the word set with (?aW))`
  - why BASE / SUBJECT: `dfa overflowed: >32 context sets` / `dfa overflowed: >32 context sets` (SAME)
- **context-atoms**, route vm
  - BASE:    `pattern too complex for the DFA engine (more than 32 context sets on one machine; try --engine=vm)`
  - SUBJECT: `pattern too complex for the DFA engine (more than 32 context sets on one machine; try --engine=vm)`
  - why BASE / SUBJECT: `dfa overflowed: >32 context sets` / `dfa overflowed: >32 context sets` (SAME)
- **context-atoms**, route island
  - BASE:    `pattern too complex for the DFA engine (more than 32 context sets on one machine; restrict the word set with (?aW))`
  - SUBJECT: `pattern too complex for the DFA engine (more than 32 context sets on one machine; restrict the word set with (?aW))`
  - why BASE / SUBJECT: `dfa overflowed: >32 context sets` / `dfa overflowed: >32 context sets` (SAME)
- **island-sets**, route vm
  - BASE:    `pattern too complex for the DFA engine (more than 32 context sets on one machine; try --engine=vm)`
  - SUBJECT: `pattern too complex for the DFA engine (more than 32 context sets on one machine; try --engine=vm)`
  - why BASE / SUBJECT: `dfa overflowed: >32 context sets` / `dfa overflowed: >32 context sets` (SAME)
- **island-sets**, route island
  - BASE:    `pattern too complex for the DFA engine (more than 32 context sets on one machine; restrict the word set with (?aW))`
  - SUBJECT: `pattern too complex for the DFA engine (more than 32 context sets on one machine; restrict the word set with (?aW))`
  - why BASE / SUBJECT: `dfa overflowed: >32 context sets` / `dfa overflowed: >32 context sets` (SAME)
- **island-atoms**, route vm
  - BASE:    `pattern too complex for the DFA engine (more than 32 context sets on one machine; try --engine=vm)`
  - SUBJECT: `pattern too complex for the DFA engine (more than 32 context sets on one machine; try --engine=vm)`
  - why BASE / SUBJECT: `dfa overflowed: >32 context sets` / `dfa overflowed: >32 context sets` (SAME)
- **island-atoms**, route island
  - BASE:    `pattern too complex for the DFA engine (more than 32 context sets on one machine; restrict the word set with (?aW))`
  - SUBJECT: `pattern too complex for the DFA engine (more than 32 context sets on one machine; restrict the word set with (?aW))`
  - why BASE / SUBJECT: `dfa overflowed: >32 context sets` / `dfa overflowed: >32 context sets` (SAME)
- **states**, route vm
  - BASE:    `pattern too complex for the DFA engine (>32 states; try --engine=vm)`
  - SUBJECT: `pattern too complex for the DFA engine (>32 states; try --engine=vm)`
  - why BASE / SUBJECT: `dfa overflowed: >32 context sets` / `dfa overflowed: >32 context sets` (SAME)
- **states**, route island
  - BASE:    `pattern too complex for the DFA engine (>32 states; restrict the word set with (?aW))`
  - SUBJECT: `pattern too complex for the DFA engine (>32 states; restrict the word set with (?aW))`
  - why BASE / SUBJECT: `dfa overflowed: >32 context sets` / `dfa overflowed: >32 context sets` (SAME)
- **k7**, route vm
  - BASE:    `pattern too complex for the DFA engine (subset construction exceeds 32 state-set elements; try --engine=vm, or raise with --max-subset-elems)`
  - SUBJECT: `pattern too complex for the DFA engine (subset construction exceeds 32 state-set elements; try --engine=vm, or raise with --max-subset-elems)`
  - why BASE / SUBJECT: `dfa overflowed: subset construction exceeds 32 state-set elements (K7)` / `dfa overflowed: subset construction exceeds 32 state-set elements (K7)` (SAME)
- **k7**, route island
  - BASE:    `pattern too complex for the DFA engine (subset construction exceeds 32 state-set elements; restrict the word set with (?aW), or raise with --max-subset-elems)`
  - SUBJECT: `pattern too complex for the DFA engine (subset construction exceeds 32 state-set elements; restrict the word set with (?aW), or raise with --max-subset-elems)`
  - why BASE / SUBJECT: `dfa overflowed: subset construction exceeds 32 state-set elements (K7)` / `dfa overflowed: subset construction exceeds 32 state-set elements (K7)` (SAME)
- **auto-budget**, route vm
  - BASE:    `auto-route DFA attempt exceeds the work budget (32 state-set elements; raise with --max-auto-dfa-elems, or use --engine=dfa for the full 0-element cap)`
  - SUBJECT: `auto-route DFA attempt exceeds the work budget (32 state-set elements; raise with --max-auto-dfa-elems, or use --engine=dfa for the full 0-element cap)`
  - why BASE / SUBJECT: `dfa overflowed: subset construction exceeds 32 elements (N1 auto budget)` / `dfa overflowed: subset construction exceeds 32 elements (N1 auto budget)` (SAME)
- **auto-budget**, route island
  - BASE:    `auto-route DFA attempt exceeds the work budget (32 state-set elements; raise with --max-auto-dfa-elems, or use --engine=dfa for the full 0-element cap)`
  - SUBJECT: `auto-route DFA attempt exceeds the work budget (32 state-set elements; raise with --max-auto-dfa-elems, or use --engine=dfa for the full 0-element cap)`
  - why BASE / SUBJECT: `dfa overflowed: subset construction exceeds 32 elements (N1 auto budget)` / `dfa overflowed: subset construction exceeds 32 elements (N1 auto budget)` (SAME)
- **nfa-states**, route vm
  - BASE:    `pattern too large (NFA exceeds 32 states; raise with --max-nfa-states)`
  - SUBJECT: `pattern too large (NFA exceeds 32 states; raise with --max-nfa-states)`
  - why BASE / SUBJECT: `dfa overflowed: >32 context sets` / `dfa overflowed: >32 context sets` (SAME)
- **nfa-states**, route island
  - BASE:    `pattern too large (NFA exceeds 32 states; raise with --max-nfa-states)`
  - SUBJECT: `pattern too large (NFA exceeds 32 states; raise with --max-nfa-states)`
  - why BASE / SUBJECT: `dfa overflowed: >32 context sets` / `dfa overflowed: >32 context sets` (SAME)
- **lookaround-cells**, route vm, arg 0
  - BASE:    `the lookaround DFA exceeds its cells budget (lower bound 0 cells > 32; raise with --max-lookaround-dfa-cells, or deny it with -fno-long-lookaround-dfa)`
  - SUBJECT: `the lookaround DFA exceeds its cells budget (lower bound 0 cells > 32; raise with --max-lookaround-dfa-cells, or deny it with -fno-long-lookaround-dfa)`
  - why BASE / SUBJECT: `dfa overflowed: lower bound 0 cells > budget 32` / `dfa overflowed: lower bound 0 cells > budget 32` (SAME)
- **lookaround-cells**, route vm, arg 1
  - BASE:    `the lookaround DFA exceeds its cells budget (lower bound 12345 cells > 678; raise with --max-lookaround-dfa-cells, or deny it with -fno-long-lookaround-dfa)`
  - SUBJECT: `the lookaround DFA exceeds its cells budget (lower bound 12345 cells > 678; raise with --max-lookaround-dfa-cells, or deny it with -fno-long-lookaround-dfa)`
  - why BASE / SUBJECT: `dfa overflowed: lower bound 12345 cells > budget 678` / `dfa overflowed: lower bound 12345 cells > budget 678` (SAME)
- **lookaround-cells**, route island, arg 0
  - BASE:    `the lookaround DFA exceeds its cells budget (lower bound 0 cells > 32; raise with --max-lookaround-dfa-cells, or deny it with -fno-long-lookaround-dfa)`
  - SUBJECT: `the lookaround DFA exceeds its cells budget (lower bound 0 cells > 32; raise with --max-lookaround-dfa-cells, or deny it with -fno-long-lookaround-dfa)`
  - why BASE / SUBJECT: `dfa overflowed: lower bound 0 cells > budget 32` / `dfa overflowed: lower bound 0 cells > budget 32` (SAME)
- **lookaround-cells**, route island, arg 1
  - BASE:    `the lookaround DFA exceeds its cells budget (lower bound 12345 cells > 678; raise with --max-lookaround-dfa-cells, or deny it with -fno-long-lookaround-dfa)`
  - SUBJECT: `the lookaround DFA exceeds its cells budget (lower bound 12345 cells > 678; raise with --max-lookaround-dfa-cells, or deny it with -fno-long-lookaround-dfa)`
  - why BASE / SUBJECT: `dfa overflowed: lower bound 12345 cells > budget 678` / `dfa overflowed: lower bound 12345 cells > budget 678` (SAME)

Optional arrivals (first line printed; the record stays empty in every one, on both trees):

- context-sets: BASE `FRAME-DECLINE` / SUBJECT `FRAME-DECLINE` (island=0)
- context-sets: BASE `FRAME-DECLINE` / SUBJECT `FRAME-DECLINE` (island=1)
- context-atoms: BASE `FRAME-DECLINE` / SUBJECT `FRAME-DECLINE` (island=0)
- context-atoms: BASE `FRAME-DECLINE` / SUBJECT `FRAME-DECLINE` (island=1)
- island-sets: BASE `FRAME-DECLINE` / SUBJECT `FRAME-DECLINE` (island=0)
- island-sets: BASE `FRAME-DECLINE` / SUBJECT `FRAME-DECLINE` (island=1)
- island-atoms: BASE `FRAME-DECLINE` / SUBJECT `FRAME-DECLINE` (island=0)
- island-atoms: BASE `FRAME-DECLINE` / SUBJECT `FRAME-DECLINE` (island=1)
- states: BASE `FRAME-DECLINE` / SUBJECT `FRAME-DECLINE` (island=0)
- states: BASE `FRAME-DECLINE` / SUBJECT `FRAME-DECLINE` (island=1)
- k7: BASE `FRAME-DECLINE` / SUBJECT `FRAME-DECLINE` (island=0)
- k7: BASE `FRAME-DECLINE` / SUBJECT `FRAME-DECLINE` (island=1)
- auto-budget: BASE `refuse@0: internal error: an optional machine met a mandatory-only cap (auto-budget)` / SUBJECT `refuse@0: internal error: an optional machine met a mandatory-only cap (auto-budget)` (island=0)
- auto-budget: BASE `refuse@0: internal error: an optional machine met a mandatory-only cap (auto-budget)` / SUBJECT `refuse@0: internal error: an optional machine met a mandatory-only cap (auto-budget)` (island=1)
- nfa-states: BASE `refuse@0: pattern too large (NFA exceeds 32 states; raise with --max-nfa-states)` / SUBJECT `refuse@0: pattern too large (NFA exceeds 32 states; raise with --max-nfa-states)` (island=0)
- nfa-states: BASE `refuse@0: pattern too large (NFA exceeds 32 states; raise with --max-nfa-states)` / SUBJECT `refuse@0: pattern too large (NFA exceeds 32 states; raise with --max-nfa-states)` (island=1)
- lookaround-cells: BASE `refuse@0: internal error: an optional machine met a mandatory-only cap (lookaround-cells)` / SUBJECT `refuse@0: internal error: an optional machine met a mandatory-only cap (lookaround-cells)` (island=0)
- lookaround-cells: BASE `refuse@0: internal error: an optional machine met a mandatory-only cap (lookaround-cells)` / SUBJECT `refuse@0: internal error: an optional machine met a mandatory-only cap (lookaround-cells)` (island=1)

- Cells no test case reaches, all covered above: context-sets and context-atoms on the island route, island-sets and island-atoms on the vm route, and the second route of the three one-text rows.
- The three rows with NULL advice never read it (`(void)advice`).

### For the COST lens (not counted here)
- `nfa_chk` is still named as the writer or keeper of the entry in src/opt/dfamemo.c:508 and tests/core/product_check.c:447 and :494; that is `chk_entry` now.

## End
CRITIC COMPLETE
