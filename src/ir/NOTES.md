
## [FINDALL-NEXT] lane iterland: additions carried from lane/itertri (verbatim)

- **dfa.c** — priority subset construction with byte equivalence classes; `prune` on for forward machines (leftmost-first accept-pruning), off for the reverse machine (must keep all threads to find the earliest match start); **[UCP] U2 (ucp_design.md §2.4): THE CLASS AXIS IS A PER-MACHINE CONTEXT-SET LIST.** `ctx_collect` fills `Dfa.ctx[]` from a contributor table (every A_CTX set — `\b`/`\B`'s word set, a recognized one-character lookaround's set — then the newline set of `(?m)^/$`, then the encoding's non-start set for K50's gate), `eqclasses` refines by each, and a byte's context is its ATOM (membership vector); `DState.up[]`, `s1u[]`/`s1g[]` are atom-indexed and sized to the realized count, `upc_of_class` is a table read. Overlapping sets are exact by construction (the old fixed UPC if-chain was exact only for disjoint sets). Over `PCREC_MAX_CTX_SETS`/`PCREC_MAX_CTX_ATOMS` the build is declined like a state-cap overflow. The `-DPCREC_NO_WORDCTX`/`NO_MLINECTX` reference knobs sit in `ctx_entry_live`, the list's two consumers. The closure's N_CTX arm is one truth-function read, whatever spelling produced the node. **[FINDALL-NEXT] I0 (lane i1build, 2026-10-21): THE NOTEMPTY START ROOT.** `Dfa.notempty` (an input, a memo key in `src/opt/dfamemo.c`) builds every START state as the start closure with its accepting threads removed and no accept pruning (`Mach.noacc`), closed with `\G` true, so the machine's matches are the preferred NON-EMPTY match at the start: the find-all iterator's NOTEMPTY_ATSTART retry (findall_iter.md §3.3). Every state after the first byte is the ordinary construction's.

## [CHECKERS] U7c the exact span's machines (lane bool7c, 2026-12-22)

- `A & B & ~C` is lowered by `nfa_span`: START, the left operand, TEST. One node covers all filters; `NState.chk` names the first entry, the owner's
  `u.span->n` counts them. Entries are `CHK_SPAN`, keyed (owner, operand). In a reverse build the build order puts START at the right edge.
- A member lives in the payload beside upcoming obligations. `chk_resolve`'s span line keeps an accepting one (a lookahead discharges there);
  only `pay_test` judges and drops it. No member reaches ACCEPT (asserted), so a span-only machine has no tentative accept, distance, priming or phase.
- A checker node's role says START/TEST if and only if its entry is a span's (asserted in the entry scan).
- `chk_entry` asserts body, side and polarity on a hit: START and TEST both ask, and the key does not hold them.
- Under any record but PRODUCT the span lowers to its left operand and records `NFA_ERASED_LOOK`.
- Every payload edit goes through `pay_edit`, which remembers it (r300 F2): the copies of a counted body ask for the same few edits r * r times and no
  budget sees one. A new kind of edit is a `PayEdit` value, and must be a function of (payload, kind, argument).
- `pay_add` copies the members below and above its own in one block each; one insertion per member above made today's lookaround patterns 1.7 times slower to compile (r300 F1).
- Tested by `tests/bool_ops/run_span_check.sh`; no program with an `&` compiles before U7d. Design: `docs/design/checkers/span_row.md`.
