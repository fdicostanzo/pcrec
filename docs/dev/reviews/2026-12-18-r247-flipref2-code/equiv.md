# CRITIC equiv: flipref2-code (r247)

## Findings

None. All three joined loops are exactly equivalent to their BASE loops on every machine (argument in PROBED-AND-HELD). EQUIV-0: no finding filed.

## PROBED-AND-HELD

No findings: all three joins are exactly equivalent to BASE on every machine, by reading (backed by probes below).

READING (SUBJECT 0a19bf20d vs BASE 4cf0c3a1a):
- Cells yielded. pcrec_dfa_seed_iter computes rows = pcrec_dfa_seed_rows(d) once, before the walk, as BASE's `const int rows` did. _next with per = rows (+1 with_g), starting at k=-1, u=0, yields (u, k) for u in [0,natoms), k in [0,per), atom-major. k==rows -> gstart, row 0, state d->s1g[u]; otherwise pcrec_dfa_seed_of(cx,d,k,u). So the multiset is exactly rows x natoms (+ s1g[u] per atom when opted in). unanch_start and reseed_cell_accepts pass false, as BASE (BASE never read s1g there). Pre8 passes true. Pre8's order is identical to BASE (u outer, rows inner, then s1g with row 0), so the first failing (t, fam, u, row) and the internal-error text are unchanged. seed_cell_not_edge_head is untouched (byte-identical to BASE). The fam string is "s1g" when gstart, else "seed". It passes it.u and it.row (0 for s1g), as BASE did.
- Edge cases. natoms==0: the first call wraps or tests u>=0 and returns false, yielding nothing, as BASE's empty u loop did. rows==1 unprimed: one cell per atom, which is seed_cell(d,0,u) = seedcol[u] or s1u[u], the same accessor as BASE. rows==0 cannot occur (seed_rows returns nprime only when primed, and primed needs nprime*natoms > natoms). Even if it did, the walk would still be correct: per=0 just steps u to natoms. Calling _next after false: u keeps rising, so it still returns false. Side effects are harmless (no reader does this).
- s1g absent/NULL: BASE pre8 read d->s1g[u] without a check, and so does SUBJECT. The read happens in the same place and under the same guard (nscan>0 && pf_reseed_can_fire).
- Side effects and the internal-error path in pcrec_dfa_seed_of. Its only effect is DFA_INVARIANT (pcrec_ctx_fail longjmp) on row >= (seedcol ? nprime : 1) or u out of range. The iterator never trips it: row < seed_rows <= nrows, since primed implies seedcol != NULL (pcrec_dfa_primed's loop needs seedcol), and an unprimed machine reads row 0 only. The invariant is therefore unreachable from all three joins. So reseed_cell_accepts' change from row-major to atom-major, with its early return, alters only WHICH pure seed_of reads happen before the return, never the result: the result is an existential over the same set. unanch_start uses || accumulation over the same set and still evaluates seed_of on every cell. state_acc_any is pure and only short-circuits, so its result is identical.
- Guards carried exactly: reseed's `it.state >= 0 && it.state < d->n && acc_cell(...)`, and unanch's `it.state >= 0 && state_acc_any(...)`. The `fseed` gate in unanch_start and the `nscan>0 && pf_reseed_can_fire` gate in pre8 are both unchanged.
- Removed `const int rows` declarations: `grep -nw rows` in emit_dfa.c finds no reader left in unanch_start (5056..), reseed_cell_accepts (8788) or dfa_form_derive (14540..). There is no file-scope `rows` that a stale reader could silently bind to. The only nearby `rows` (emit_dfa.c:4703) is a local of a different function.
- Out of my question, for the genform lens if wanted: hand row-x-seed loops remain at emit_dfa.c:4703 (rd rows x classes, early return), dfa.c:3580, 4294 and 4574. The design names three joiners, so this is not filed.

PROBES (kit/pc, same basename, cmp of rx.c + rc + rx.stderr): 30 crafted patterns (primed lookbehind/neg-lookbehind incl. the coordinator witness, `\G` hosts, scan-edge ranges/negated-class runs, `\b`/`\B`, utf8 lookbehind on é, (?m)) x 5 arms (--features all; + -e utf8; + -fno-scan-edge; harness --engine=dfa --features all; + -e utf8) = 150 pairs = 300 compiles. Result: 146 byte-identical, 0 differ, 0 rc/stderr differ, 4 pairs rejected identically by both trees (rc=1: `(?<=^|,)[^,]*` and `(?<=\G)a` under --engine=dfa). Of the SUBJECT outputs, 25 carry a priming/start-index column and 146 carry prefilter/reseed text. Site reach is taken from the coordinator's SAB_REACH fact. Minimum witness size probed: 4-byte pattern `\Gabc` / `(?<=a)b`. Script: equiv/probe.sh, outputs equiv/p/.


## End
CRITIC COMPLETE
