# identity findings — critic round gfu1fix (r145)

## Findings

None. No emitted-C, `RX_*` stamp, facts, IR, `--list-axes` or diagnostic byte moved between SUBJECT 768355583 and BASE
139ec8a97 in any probe, and none of the three new internal-error texts was reached (0 hits over all SUBJECT stderr).
The equivalence argument of every code change in fixup.diff held on reading (see PROBED-AND-HELD).

## PROBED-AND-HELD


(a) Sweeps, base vs subject, kit sweep.sh logic plus a stderr log of every row (identity/bin/sweep2.sh); verdicts
from summary.tsv, 0 DIFF / ERR-A / ERR-B / ERR-BOTH-DIFFMSG in every run:
- population_look (1,650 rows), emitted C, default route: 1,590 SAME, 60 ERR-BOTH (identical message).
- population_look, `--engine=dfa` (the refusal/WHY path): 406 SAME, 1,244 ERR-BOTH, all with byte-identical
  "X requires the VM engine ... (pattern offset N)" / captures-advice texts.
- `-e utf8 -futf-check` on every 4th byte-default lookbehind row (214): 204 SAME, 10 ERR-BOTH (rx_VALID_LB present).
- `-fno-ctx-node` on every 6th look row (275): 265 SAME, 10 ERR-BOTH.
- `--emit-facts` on a disjoint every-6th look slice (275): 265 SAME, 10 ERR-BOTH.
- non-lookaround sample, every 44th of population_unique (149): 139 SAME, 10 ERR-BOTH.
- `--list-axes`: byte-identical (ctx-node rows numbered 1 ctx-node, 2 lookaround, as BASE).
- 59 crafted witnesses (nested lookarounds, lookarounds in DEFINE / called / recursive groups, conditions — refused
  identically, conditionals not implemented —, `(?*`, `(*napla:`, `(*naplb:`, `(?<*`, `(*pla:`/`plb`/`nla`/`nlb`,
  ctx-node candidates with callouts before/after/inside (the as-written copy), `\K` inside/after, quantified and
  atomic-wrapped lookarounds, `^`/`\A`/`\G`/`(?m)^` + lookbehind (the stripped attempt-look shape), UTF bodies,
  deferred-width lookbehinds over calls, backref in lookbehind) x 11 routes (default, dfa, vm, -fno-ctx-node,
  -fno-ctx-node+dfa, utf8+check, utf8+check+dfa, --no-captures+dfa, facts, facts+utf8, facts+-fno-ctx-node): all
  SAME or identical ERR-BOTH; `--emit-ir` x 3 routes on the same 59: 177/177 identical.
- Control: the same sweep, base vs plant:S126 on 30 look rows `--engine=dfa`: 16 ERR-A, 10 ERR-BOTH-DIFFMSG — the
  harness sees a moved byte.
- Witness length over the pool: min 2, max 1,529 characters. About 9,000 compiles in total (6,600 + 1,826 + 1,298
  crafted/IR + 60 control).

(b) Equivalence arguments read and held:
- Accessor on the reach raise: A_LOOK is built only in ctxnode.c (look_build_look, and look_build_ctx's unstamped
  as-written copy); both set `row` before any reader; every other A_LOOK is a whole-struct copy (derive.c, revdet.c,
  altcls.c, callgraph's `*r=*a`), so `row` travels; no field-by-field copy of `u.look` exists. The fail is reachable
  only by a skipped writer.
- `stamp` row refusal: `look-row` applies to every A_LOOK, so `ear_stamp` never sees one; the single port
  (mod_lookaround.c:631) always passes the dispatch row `rw`, so the new "no registry stamp" fail is unreachable; the
  as-written copy (unstamped) hangs off `u.ctx.written`, is not in the tree selection walks, and its row mask is ANY.
- A_LOOK erase cell: restored to BASE's `NFA_ERASED_LOOK` (diff vs BASE is comment-only); its only readers (frag_row,
  nfa_erase_by_row) are never called for A_LOOK.
- `pcrec_look_erased` switch: both remaining hosts return NFA_ERASED_LOOK, as before.
- Strip of `attempt-look`: it answered ANY for every input before (no checker row admitted), so removal moves
  nothing; `forces_registry` inlines `why_of_node` unchanged (same `syntax`/possessive text, `reg_at`).
- axes_dump.c: with the NULL rows gone, `i + 1` equals the old `++listed` numbering (confirmed byte-identical).

CRITIC COMPLETE
