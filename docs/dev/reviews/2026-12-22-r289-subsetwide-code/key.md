# key

## Findings

Verdict on the question: YES. No input of `make_state` is missing from the key, by reading (table below) and by attack (0 mismatches). One claim around it is false (KEY-1) and one key cell is inert (KEY-2).

### KEY-1 CONFIRMED: a checker product with no `$` is charged LESS than BASE, so an emitted file changes at the auto budget, in a direction no document names
- Severity: doc (the answers are not at risk; for the witness the move is an improvement). Effort: S.
- Where: src/ir/dfa.c:3195 (the `$`-view skip in `make_state_t`) against src/ir/dfa.c:2406 (`clo_emit`'s `subset_charge(2 * cap)` when a closure buffer grows).
- Input: R/key/k1.pat = `(?:(?:(?=.a)|)(?:(?=.b)|)(?:(?=.c)|)(?:(?=.d)|)(?:(?=.e)|)(?:(?=.f)|)(?:(?=.g)|)(?:(?=.h)|)[a-z])+xyzuvwtsr01234`, default flags.
- Command: `R/kit/run.sh base|subject|plant:S4828 R/key/k1.pat`

| tree | search machine | artifact |
|---|---|---|
| BASE | refused at the 30 M auto budget | `RX_ENGINE "vm"`, SEL `declined-lookaround-dfa`, 70,376 bytes, sha 7315d601af7e, 59.1 G instructions |
| SUBJECT | built, charged 29,877,049 | `RX_ENGINE "dfa"`, SEL `selected`, 40,304 bytes, sha b78426768688, 7.1 G instructions |
| plant S4828 (`$` view always closed) | refused at the auto budget | BASE's bytes and sha |

- Expected from the promise "every machine, and so every emitted file, equals BASE's": the same bytes. Observed: another engine.
- Cause: a product closure can emit more threads than the NFA has states, so its buffer grows and the growth is charged. BASE grew the `$` view's own buffers too, on a machine with no `$`. SUBJECT never closes that view, so it never grows or charges them. The plant row isolates this as the cause. Below the budget only the charge moves: `...[a-z])+x` with the same eight lookaheads goes 14,964,228 -> 14,739,058 on `search`, bytes equal.
- The charge is honest (the memory really is not spent). What is wrong is the statement. limits.md 3.3.1p3 and K200's fix text describe the count as only ever RISING (work / 32), and known_issues K193 says "No machine moves".
- General form: skipping a computation also skips what it charged; a claim of byte identity needs the charge compared in BOTH directions.
- Proposed fix: no code. Say in K193's fix text that a product without `$` is charged less, by its `$` buffers' growth, so near a budget it may now build where it was declined. If the landing evidence compared only patterns whose charge rose, add this one.

### KEY-2 CONFIRMED BY READING: the key cell `K_GCHK` can never separate two pre-sets
- Severity: maintenance. Effort: XS. src/ir/dfa.c:3311, 3326.
- `gchk` is constant for a whole build at this call: 0 in `step_plain` and `island_cells`; `GCHK_PENDING` from `gchk_step` when `ncons > 0`; and when `ncons == 0` it returns the state's own `gchk`, which `gchk_project` always leaves 0. The pending pairs, which do vary, are in the key separately.
- Observed: the dual with `key[K_GCHK] = 0` exits 0 on 120/120 patterns, where dropping the pairs exits 97 on 61. So a check that removes this cell alone cannot go red (the coordinator's X1).
- Proposed fix: keep it as a declared defence and say so in one clause, or drop the cell. Not a defect in the answer.

### The inputs of `make_state`, one by one
Status: CONST = the same at every transition of one build; KEY = in the key; DERIVED = a function of the key.

| read | where | status |
|---|---|---|
| `pre`, `npre`, order and repeats of `pre` | `closure` | KEY, in sequence order (two orders are two keys, never merged) |
| `prepay` | `closure` | KEY. NULL or not is CONST (`BuildKind.payloads`; an island never bears checkers, asserted). Payload ids are interned, never renumbered |
| `gchk`; `pr->pend`/`npend` | `gchk_expand`, `gchk_project` | KEY (the pairs). `pend` is not written between the key and the call |
| `cons_atom` | `sides_of` | KEY |
| `bot_ok`, `gst_ok` | `sides_of`, N_GSTART | CONST false here; starts, `s1g[]` and the start-index column call `make_state` directly |
| `Mach` (`prune`, `reverse`, `adm`, `edge`, `phase`, `has_*`, `natoms`, `atomvec`, `make`) | all | KEY by `phase`: only `m` (ADMIT) and `rm` (RESOLVE) reach `step_target`; `ne` serves starts only |
| `nfa->st`, `chks[].m`, `near_off`/`near_slot`, `slot`, `start_q`, `wslot` | walk, product | CONST |
| `sc->cbit`, `ns_bit`, `lcyc` | N_CTX, N_CSTART, loops | CONST, final before the first start state |
| open-loop contexts, `seen`/`emit`/`memo`/`tmemo`/`temit` stamps, `cq`/`keep` stamps | walk | scratch, reset per call; ids serve equality only |
| `vb[].cap`, memo capacities | `clo_emit`, `memo_grow` | grow only; a repeat finds them grown, so it charges nothing |
| `pr->pay`, `pr->gchk` tables | `pay_make`, `gchk_project` | grow only; a repeat interns nothing |
| `d->st`, `d->tab` | `intern` | states never change identity or number after interning (`tr`, `twin` are not in the key); a repeat returns before the state cap and both charges |
| `d->prio_probe` / `prio_seen` | END view | CONST / a repeat ORs the same bit, dead pre-sets included |
| `d->notempty`, `tagged`, `island`, `ncls`, `maxstates`, `optional` | `intern`, starts | CONST |
| `PCREC_DFA_HASH_COLLIDE` | `intern` | read once per build |
| `PCREC_NO_ENDVAR`, `_WORDCTX`, `_GSTART` | | compile-time |
| `cx->chk_reads` | `slot_live` | a repeat no longer counts; its only reader is tests/core/product_check.c |
| `cx->subset_elems` | the 1/16 cap | decides what is kept, never what is answered; it is in the machine memo's key (`subset_before`), so the charge is still a function of that key |

- Tuple ambiguity: `prepay` is CONST per build and `npre` is in the key, so the length fixes `npend`. Without `K_NPRE` a product's (npre 1, npend 2) and (npre 2, npend 0) have one length, so that cell is needed in principle; no pattern of my pool met it (0 of 120).
- `has_eol`: `eol_ok` has ONE reader, the N_EOL arm of `clo_walk`. `$` and `\Z` lower to N_EOL; `(?m)$`, `\z`, `(?m)^` and the start gate read `end_ok` or the absent sides, never `eol_ok`. The scan covers every NFA state of the build, in either direction and for every site, since all of them enter `build_dfa_body`. Checker bodies cannot hold N_EOL (`checker_kind_ok`).
- `view_same`'s new pointer test: equal list pointers with equal `nlist` occur only for a copied view or a shared list, and payloads and accepts are still compared.

## PROBED-AND-HELD

- Unlimited dual, generated patterns (R/key/gen.py; up to 160 bytes, medians 38 to 83 on the first 100 of the three pools measured): 700 `look` (at least two lookarounds, both signs and sides), 700 `pos` (`\b \B (?m:^) (?m:$) $ \Z \z \G` plus lookarounds), 700 `mix` with `-i`, 700 with `-e utf8` and `\p{..}`. All 2,800 exit 0. Hits re-checked: 63.3 M, 2.56 M of them on products; `$` views re-checked: 66.3 M.
- UCP word boundaries: 260 `(*UCP)` patterns under `-e utf8` (60 with `-i --engine=dfa`): 257 exit 0, 3 refused for emitted size, 162 built an island machine, 154 k hits re-checked in those. 400 more runs of the marker build under `-e utf8` without UCP: 0 mismatches, 4 ordinary refusals, no island.
- Sites reached, first 100 patterns of a pool: `look` had 88 search, 88 reverse, 87 match-here, 50 retry, 4 attempt, and 49 with RESOLVE states; `pos` had 40 attempt and 1 landmark. NOT seen in those samples: revend sites.
- BASE against SUBJECT, wide (R/key/wide.py: 20 to 90 alternatives, 158 to 911 bytes, the same feature mix), 180 patterns: 146 compile and 34 are refused, all with equal bytes, diagnostics and interned/minimized counts. Largest machine 15,553 states. All 146 had hits under the shipped 1/16 cap (34.5 M in all). This is 180 pairs, fewer than the "few hundred" asked, for the compile budget.
- The instrument can see a fault: the dual with one key part dropped, 120 patterns each, exit 97 on 26 (atom), 34 (phase), 61 (pending pairs), 58 (payloads); with `has_eol` never set, exit 95 on 21. `K_GCHK` and `K_NPRE`: 0 (above).
- Not covered: patterns over 911 bytes for identity, and answers (no matcher was run; identity of machines and bytes only).

## End
CRITIC COMPLETE
