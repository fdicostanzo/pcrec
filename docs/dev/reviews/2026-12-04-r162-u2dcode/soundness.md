# soundness findings — round u2dcode (r162)

## Findings

(started 2026-12-03: reading the dfa.c/minimize.c diff BASE..SUBJECT)

### SOUNDNESS-1 (CONFIRMED as code shape; latent, correct as built) severity maintenance, effort trivial, blast radius the reverse build only
src/ir/dfa.c:3452 `d->st[si].twin = twin_of(cx, nfa, d, &rm, si, &sc) + 1;` writes through `d->st` on the LEFT of an
assignment whose RIGHT calls `intern`, which `realloc`s `d->st` (dfa.c ~2650; twin_of's own comment: "interning ...
may move `d->st`"). C11 6.5.16p3 leaves the operands' evaluations unsequenced and 6.5.2.2p10 makes the callee's body
only indeterminately sequenced with the lvalue's `d->st` load, so a compiler may load `d->st` before the call and store
the twin into the freed array. As BUILT it is safe: objdump of worktrees/crit-u2dcode/build/obj/ir/dfa.o shows gcc
reloading `(%rbx)` (= d->st) after `call intern` (offset 0x6949) before the store (0x695a). Every sibling site in
the file goes through a temp (`int tgt = make_state(...); d->st[si].tr[c] = tgt;`, dfa.c ~3487); a grep for
`d->st[..].x = <call>(` in src/ir, src/opt finds only this line. Fix: `int tw = twin_of(...); d->st[si].twin = tw + 1;`.

### SOUNDNESS-2 (standing question: SIBLING OF A FAMILY + GENERAL FORM; not a defect) severity design, effort small-medium, blast radius dfa.c/minimize.c/scanedge.c/dfamemo.c
Two families gain their third-or-later member here, each still hand-spelled at every site:
(a) THE MACH VARIANTS: `ne` (notempty root: copy of `m`, prune off, adm = bk->notempty) and now `rm` (RESOLVE: copy of
`m`, adm NO_NEW, phase RESOLVE), dfa.c ~3338-3350, plus the worklist's per-state pick `wm` (dfa.c 3453). Three Machs
that differ only in (prune, adm, phase), selected by ad-hoc expressions (`d->notempty ? &ne : &m`, `phase == RESOLVE ?
&rm : &m`). General form: a declared row table of walk modes (name, prune, adm, phase) selected first-match by
(root?, notempty?, state phase), i.e. the house's decisions-as-tables rule. Unlock: U2e's ADMISSION-COPY (a fourth
mode) lands as a row. Trigger: the fourth Mach.
(b) THE STATE-REFERENCE FIELDS of a DState: `eolvar`, `endvar`, `scan_next`, now `twin` (plus the Dfa roots s0, s1u[],
s1g[], seedcol[]). Every remapper/reader lists them by hand: minimize.c (transition list labels ncls/ncls+1/ncls+2 +
rebuild remap), scanedge.c (in_degrees + remap, ~346-354 and ~794-798), dfamemo.c's copy (whole-struct, so safe).
Same shape for the scalar KEY members `eolvar, endvar, gchk, phase` threaded as separate params through dhash/
tab_insert/intern (the signature grew at U2c-3 and again here). General form: one `DKey` struct (scalars) hashed and
compared by one function, and one declared list of "labelled extra edges" (field, label, total/partial) that
minimize/scanedge iterate. Trigger: the next state-ref or key field (U2e's EDGE-EMIT, or any second phase).
Not a sibling: `noacc`/`zero_after` is an admission ROW (already a table, acc_admit[]); `phase` is a key member, not an
admission (the admission rides in `rm`).

## PROBED-AND-HELD

HELD (1) product-consumed notempty ZERO_AFTER -> NO_NEW is answer-identical, BY CONSTRUCTION and by witness.
- Code: the two rows differ only in clo_accept's arm (ne.prune is false, so ZERO_AFTER = CERTAIN_GO/TENTATIVE then
  accept/adist zeroed; NO_NEW = REFUSE). An obligation is created ONLY by `pay_add`, whose one caller is the
  `case CHK_UPCOMING:` arm (dfa.c 2405), so a consumed-only build has no pending payload, hence no TENTATIVE emit; `dist`
  grows only in `pay_resolve` via prod_pre's `ages` on an N_ACCEPT entry, which needs a tentative: every payload is
  dist 0. CERTAIN_GO's writes (accept bit 0, `first`, `adist`) are zeroed after the closure; the one pre-zero reader,
  the prio probe, needs >=2 accept bits and the product arm sets bit 0 only. EDGE is forward-off. So views, lists,
  `live`, projection and key are identical.
- Witness (DUAL via base vs subject, which differ in the forward machine only by this row): 34 consumed-only shapes
  (multi-char lookbehinds, positive and negative, beside `\b`/`\B`/`$`/`\Z`/`(?m)^`, empty-capable bodies, empty
  alternatives reached in the start closure, lazy/greedy loops over lookbehinds; list in soundness/dual2/pats.tsv):
  search/match-here/retry DFABUILD lines (interned, charged, minimized) IDENTICAL on all 34; retry/retry@from/find-all
  PASS vs libpcre2 on subject, 0 failed (one pattern, `\b(?<!ab)\B?`, is a compile error in both trees). A first
  pass of 32 one-char-body shapes lowered no checker (ctx-node route) and is not counted. Subjects exhaustive to the
  generator's maxlen (12 on a 2-letter alphabet, fewer on 3-4 letters) + 300 random up to maxlen+8: min witness
  length 0, max ~20.
- CARRIED RULE reachers: clo_accept is reached only by product walks; ZERO_AFTER is only the checker-free row (no
  product arm), so the rule changes behaviour only where adm is NO_NEW: (i) RESOLVE states (`rm`, the twin and its
  byte successors, incl. their eol/end variants interned under m->phase) and (ii) every product notempty root (s0,
  s1u[], s1g[], seedcol rows: all closed from `&root` with NULL prepay = payload 0, dist 0). Successors of the root are
  built under `m` (ADMIT), not `ne`. So "the notempty root never meets one" holds by grep; dist>0 is only on N_ACCEPT
  entries (prod_pre), which only a tentative creates.
- RESOLVE (carried rule live): 16 further lookbehind shapes on subject (bounded reach 2-5, alternations of unequal
  widths, `\B`/`\b` beside, nullable tails, negative+positive stacked): reverse@from PASS on all 15 with positives
  (56k-178k (subject, from) pairs each), find-all PASS, 0 failed; reverse sizes 9-35, resolve 4-17.
HELD (2) joint minimization is a correct use of pcrec_refine_coarsest, min_fast interface unchanged.
- The primitive is Valmari partial-function refinement (partition.c 166): a state absent from a label's cord is split
  from one present, and stability makes the head's block a function of the tail's block. Label ncls+2 has at most one
  transition per tail (one `twin`), so its precondition holds; `nlabel` is ncls+3 only when some twin exists, mcap adds
  nsw. Hand-trace: A, B ADMIT, equal outputs and byte rows, A.twin=T1, B.twin=T2, T1/T2 differing in a carried accept:
  the initial partition splits T1/T2, the ncls+2 cord then splits A/B; A.twin STOP vs B.twin live: A is absent from the
  cord, split. So in the rebuild `seq[part[o->twin-1]]` is the same for every block member (well-defined via the rep),
  and a STOP never merges with a live twin (an always-dead live twin stays apart: size only, never answer).
- Phase in accept_partition: refines the existing key partition by the RESOLVE set (reuses `members`, n ints),
  blocks pure, so `ns[c].phase = o->phase` is exact. The phase split is stronger than the labels need (a twin-less
  ADMIT state equivalent to a RESOLVE one would answer the same), i.e. conservative: size, never answer.
- Copiers: dfa_copy (`*s = *o`) carries phase/twin; the memo is bypassed for every `nfa->nchk` build (dfamemo.c ~398),
  so a phase-bearing machine never hits it and the hit-line's `resolve=0` argument is unreachable. intern memset-zeroes
  a new state (twin 0 until the worklist sets it). minimize's nparts==n path keeps both fields. scanedge remaps twin and
  marks it a seed target (dark: no reverse product reaches it).
- twin_of's buffers: writes sc->vb[0..natoms) (V_BASE row), interns (which COPIES lists) before the worklist's
  make_state reuses them; reads d->st[si] only before its intern. No caller holds them across. arena_regrow is
  alloc+copy (no in-place growth of a slice of `scratch`). The one hazard is the caller's lvalue, SOUNDNESS-1.
- Order at the switch (product_check rev_start_from): the position view is resolved first (view_at), the twin taken of
  that view state, then a byte step; every view state is ADMIT and gets its own twin, so a twin's eolvar -1 is never read
  at the switch position.
Runs used: ~151 (64 + 70 dual, 16 RESOLVE, 1 trace).

## End

CRITIC COMPLETE
