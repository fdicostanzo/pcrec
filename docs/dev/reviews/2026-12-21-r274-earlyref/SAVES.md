# SAVES: critic findings, round earlyref

## Findings

SAVES-1. CONFIRMED (by reading) | doc | effort trivial | blast radius: comments only
  `Ast.u.call.save` no longer holds W for a spliced call, and its contract does not say so.
  src/core/internal.h, the comment above `const int *save` (~2511-2536): "`save` is the ascending list of their INDICES ... WRITTEN by
  `src/opt/callgraph.c`'s `W` fixpoint ... READ by `vm_emit`'s save/restore emission". In SUBJECT `vm_publish_saves` (src/gen/emit_vm.c:8126)
  stores `rgn_w[i]`, which is NULL for every spliced target at that moment, while `nsave` is nonzero; the list is `vm_splice_w`'s
  (emit_vm.c:8255). BASE stored a real list on both kinds. No reader is wrong today: the only remaining read of `u.call.save` is
  `vm_call` (emit_vm.c:8548), linked sites only. A future reader that trusts "nsave slots at save" on a spliced node dereferences NULL.
  Also the comment names the wrong writer (callgraph.c; already wrong in BASE).
  The comment over `vm_publish_saves` (emit_vm.c:8115) has the same gap ("Publish W onto every A_CALL node: save/nsave").
  Fix: one sentence at the field: NULL on a spliced call, whose list is built at the site.

SAVES-2. CONFIRMED (by reading) | doc | effort trivial | blast radius: comments only
  Two header comments describe code this change removed.
  (a) src/gen/emit_vm.c:7913-7926, `vm_walk_caps`: "`vm_grp_set` and `vm_w_caps` were the same walker ... The two callers answer in
      different index spaces, GROUP numbers before the slot layout exists, SLOT indices after, which is exactly why they are two callbacks".
      There is now ONE callback (`vm_own_group`, group numbers); slot indices come from `vm_w_caps`, which no longer walks the AST and
      reuses the name of the retired walker the comment talks about.
  (b) src/opt/callgraph.c:756-759: "a cyclic target is settled FIRST at `exp = LLONG_MAX / 4` ... the same 'settle the cycles, then
      evaluate the DAG' shape `emit_vm.c`'s region-cost memo uses". Both are now one callees-first pass that skips cyclic targets.
      The recurrence above it still names `site[i][j]`, a matrix that is gone (`emul[]`).

No answer, size or acceptance finding.

## PROBED-AND-HELD

By reading (SUBJECT against BASE):
- W(i): BASE = base(i) | union of base(j) over the closure. SUBJECT = the same families over `vm_reach`'s queue (i itself always in it), so
  equal for i in or out of a cycle. A spliced j reached by a linked i adds only its groups in both (empty snapshots).
- The shared list: targets of one component are consecutive in Tarjan's order and all linked, and reach the same set; `same_cycle` gates it.
- `rgn_w`/`spl_nw` order: totals and `pend_of` are fixed before the first `vm_splice_nw`; `vm_slot_pend` reads totals, so W built at
  emission equals W built before it. No walk is started while another's scratch is live.
- Memory the change no longer clears by hand (cnt, seen stamps) is zeroed by `pcrec_arena_alloc`.
- cg_eligibility: a callee is settled before its caller; the sort (contribution descending, index descending) is BASE's repeated
  `c >= worstc` scan. BASE's saturating sum differs only at 2^40, out of reach. exp >= 1 always, so `exp - 1` cannot wrap.
- `vm_restore`'s line is above 64 bytes for every prefix (`-p a`, `-p x --trace` compiled without the internal error).

By bytes, `diff base subject`: 69 patterns compared, 63 accepted and IDENTICAL, 6 refused by both trees with equal texts
(3 unimplemented constructs, 1 lookbehind, 1 size, 1 bad flag use; those 6 prove nothing about saves). The 63:
- 28 hand-made shapes: cycles entered from outside, two and three cycles in a chain, target nested in a cycle's body, self, (?R)/(?0) with
  families, {0} and DEFINE, duplicate names, marked/pending, lookbehind/guard/counter/cut/look families in regions, spliced reaching
  linked, splice chains and the same under -fno-splice-calls, --no-captures, utf8, --trace, --unroll=1 (one of the 28, under --engine auto, took the DFA and has no saves).
- SCC chains of 10 two-target cycles, forward and reversed (1103 restores each); a 40-target cycle with the limit raised to 2,000,000.
- 20 budget patterns; edges seen to flip: exp 512 (0 linked calls) / 513 (2); total 8192 (0 linked) / 8193 (64 linked: one of two tied targets dropped);
  12 tied targets x 40 calls (320 linked); 24 targets of mixed size with nested calls (150 linked).
- 12 random recursion patterns of 3-9 groups (seed 7).
Listing (`lib ir`): 1 pattern, base and subject byte-equal.
lowbase vs lowstress (stop at 1x), cycles of 4, 6, 8, 9, 10, 11 targets: both refuse all six; none accepted, so no acceptance evidence.
Oracle, all captures, ASan+UBSan: 4 patterns, 298,538 cells, 42,289 hits, 0 diffs, maxlen 99.
Positive controls (`diff base plant:`): S149, S150, S152, S175 all detected.
NOT reached: DELIVERING calls. The kit takes --pattern only and `(?&=name)` needs a .rxt definition (3 tries, refused by both trees; not in the 69).
Read only: `vm_splice`'s delivery loop is unchanged, and the refusal of a cyclic or unspliced callee reads `cyc[]`/`splice[]`.
The coordinator's corpus run is the only byte evidence there.

## End
CRITIC COMPLETE
