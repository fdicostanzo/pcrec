# verify.md (inline, by the coordinator; every CONFIRMED finding that changes the design is a quote claim or a one-call repro)
- CENSUS-1: HOLDS. emit_dfa.c:4038-4041 `cand_route_of` returns ATTEMPT or DFA only; 4049-4052 `cand_finish_of` is the one yielding VM. Repro: build/pcrec-harness -p rx -fcomments --features all -o item_d.c --pattern 'item(?= done)' (default arm) -> RX_ENGINE "vm", RX_VM_PREFILTER "hybrid", RX_REQ_HANDOFF "0", RX_DFA_PREFILTER "run-pinned" (a CT_CAND row on a hybrid with a handoff entry; the proposed conjunct is true there).
- CENSUS-2: HOLDS (mechanism). compile.c:3315-3317 `exact_lo = fit.chosen == ENGM_DFA ? product : erase`.
- CENSUS-3: HOLDS. emit_dfa.c:14340-14352: gated on `pcrec_dfa_needs_seed(d)`, loop reads d->s1u[u]/d->s1g[u] only.
- SOUNDNESS-1: mechanism HOLDS. emit_dfa.c:1137-1158 `emit_req_move_open`: K>=0 writes target only inside `if (hit - pos > k)`; else target keeps pos, so h in [hit-K, hit]. Answer consequence SUSPECTED only (no fact-TRUE K>0 CT_CAND artifact found; landing precondition vacuous today).
- EVIDENCE-1: HOLDS. lever '(?<=(?s).{64})x': rx_prime_fwd body `return at > 64 ? 64 : (unsigned)(at);`, 0 `rx_prime_fwd_class` (rd.c:88-93).
- EVIDENCE-2: HOLDS. patchD.py --keep-accept vs --skip-accept on lever 'item(?= done)' (run-pinned-bounded): cmp identical. gD.out D15: B+D keep F wrong 30, ctl 30; D29: keep 149, ctl 149.
- SOUNDNESS-3 (b): HOLDS. grep 'shape=viewed|shape=edge' in R/raw/drillB/{g5,g4,gW}.out: 0 lines.
- EVIDENCE-4: HOLDS by reading mkplant.sh's five edits (each a primed-only change or a same-bit row move).
- COST-2/3/4/6: quote claims, HOLD on reading R/subject/checkers.md (lines 1502, 1508, 1513-1514, 1520, 1489; cells.tsv end-lb-c-z whole -fno-rev-end K -2 memchr-bounded -> handoff).
