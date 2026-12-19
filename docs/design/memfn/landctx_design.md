# R-55: the landmark context on PRE presence entries (the kit's design)

STATUS: PROPOSED, rev 0 (lane landctx, opus, 2026-12-19). Design only: no build go (R-55's own words, "design first";
the owner's "kit-start: go" of 2026-12-19 started the kit's session, it is not a build go). A critic round (r251) comes
before any build. Answers kit request R-55 (memfn/docs/requests.md, "R-55 (main, 2026-12-15)" and "Priority note (main,
2026-12-19)"). Main's [FLIP-LOSSES] unit 4 (LC, the lookbehind filter) builds on the answers in the first section, so
that section leads (the brief's order; docs/design/CLAUDE.md's GOALS section follows it).

TREE: T = 6c2473822 (main; this lane's base). Every "today" number below carries its command, run at T in
/Users/claude/pcrec/worktrees/landctx (build: `make CC=gcc-16 -j10`; trace build: `make -s -j10 CC=gcc-16
BUILD_DIR=$PCREC_TMPDIR/scratch/landctx/trb CFLAGS="-O2 -g -DPCREC_CAND_TRACE -DMF_TRACE" all`). Mac (aarch64), so no
timing here is a verdict.

READS: R-53, R-54 (+ Amendment 1), R-55 and the 2026-12-19 priority note; the kit's responses from "ack R-53" on (kit
branch lane/memfn-r51); docs/design/dfa_engine/flipcand_design.md rev 2.4 (H7, "D186 kinds, arms and the per-regime
evidence plan", "Units", register row 47) and flipcand_arch.md rev 3; docs/dev/lanes/flipspike_report.md (b);
docs/dev/lanes/flipcen_report.md (C-b1); docs/design/spans_arch.md rev 3 (kit branch lane/memfn-spans, ACCEPTED,
r238/r239); docs/design/memfn/integration.md §14.5, §14.7, §15.3-§15.5, §17, §18, §20; memfn/include/memfn.h;
memfn/src/{compose,presence,precheck,ofsskip,finder,window_parts}.c; src/gen/emit_dfa.c and src/gen/memfn_sites.c;
memfn/docs/trace_format.md; D146, D147, D157, D168, D186, D195 (+add. 1), D198, D207, D210, D211, D212.

## Answers to R-55's Asked items

**(1) The vocabulary: YES, it is R-53's per-offset byte-set statement, read as a CHECK; a SEAM event
(`MF_SITE_ABI` 30 -> 31), not a row event.**
- The statement the kit renders from is ONE per-offset vocabulary today: `mf_pred`'s conjunction of terms, each an
  `MF_T_SET` term at an `offset` from the candidate (`offset >= -MF_MAX_BACK`, memfn.h `mf_term`; refused below it in
  compose.c's term check), each REQUIRED or OPTIONAL (§14.5). R-53's k-position find is that conjunction at offsets
  0..k-1 (spans_arch.md rev 3, "IS k = 1 THE FIRST MEMBER OF THE k-FAMILY?"). The landmark context is the SAME
  conjunction at offsets -w..-1, with need OPTIONAL (OPTIONAL is VERIFY NO in term words: "the kit may test an OPTIONAL
  term or not", §14.5), never the scanned term. §14.5's RETURN/ASSIGN rule already states R-55's semantics: the result
  is the leftmost position where the REQUIRED terms and the OPTIONAL terms the arm chose to test hold, every term read
  inside `[floor, n)`, with `floor` "0" by default (§14.7). The window spelling the RUN entry uses (`mf_wspan`: `start`,
  `len`, a set per position, a CORE, a verify fact) is the same statement in span form, and the kit already translates
  it into those terms (window_parts.c `run_part_terms`). So the goal holds: ONE per-offset statement path, R-53's.
- It is a SEAM event because the HOST seam refuses the widened entry today and does not carry the mark: a member is
  "ONE term" at offset 0 and the run is "occurrence-relative (`start` 0)" (compose.c `kit_presence_check` and
  `pres_run_check`; premise test below), and neither `mf_term` nor `mf_wspan` has an EXACT/HULL field. Relaxing two
  refusals changes the MEANING of `mf_site.pspans` and adding the mark changes its LAYOUT: both are what
  `MF_SITE_ABI` numbers ("layout and meaning of every struct below"). One step, 30 -> 31.
- THE SPELLING (one span per entry, the owner's `context-producer-home`, "foobar" at index -3): each entry widens in the
  spelling it already uses for its own positions. A MEMBER states w OPTIONAL one-position SET terms at offsets
  -w..-1, ascending, then its one byte at offset 0 as today (`nterm` w + 1). The RUN states its one span with `start`
  -w and `len` w + L, the context at span indexes 0..w-1, CORE stated over all w + L positions, verify NO as today. Both
  are one contiguous span from -w. The mark is one new field appended LAST to `mf_pred`'s presence block: `uint8_t
  ctx_exact`, bit i set iff offset -(i + 1) is EXACT (w <= MF_MAX_BACK = 8, so 8 bits hold it). w is never stated twice:
  it is the member's count of negative-offset terms, the run's -`start`.
- The mark is part of the fact (D212: "A union (hull) position (b) states crosses marked NOT exact (D168), so a later
  proof reader cannot misread it"). Its kit reader in this request is the PROOF FIREWALL (no context position, exact or
  hull, enters any kit reply: the per-offset proof rows, `proven0`/`proven_prev`, `pres_proof`, the presence links),
  plus the trace and G2. The one decision reader it is carried for is [MATCH-KNOWN]'s proof half, which is parked.

**(2) The CHOICE row: a new kit table `pc` (presence context), two rows, first form "check whenever stated, at the
landmark".**
- PC1 `ctx-check`: the entry is the site's LANDMARK (the entry whose position the ASSIGN keeps: the head member under
  `precheck_assign_byte`, or the TESTED run's derived part), its context is stated (w >= 1), the art is not denied
  `no-pres-ctx`, and the render row admits it. Then every context position is checked at every hit.
- PC2 `ctx-skip`: otherwise. The bytes are then today's exactly.
- Stated facts the row may condition on: w, each position's set (from which its information bits, 8 - log2|S|, and its
  prior pass mass under the art's `byte-rate` kind follow), the marks, the entry kind, the landmark's own prior hit
  mass. The FIRST FORM conditions on none of them beyond "stated" (flipcand's first form; D77: no condition ahead of a
  measured loss). The PRE-DECLARED narrowing candidate, NOT APPLIED: "check iff the context's information bits are at
  least b0". It goes to the owner only if a regime loses (D212 `flip-recovery-bar`: discussed before any narrowing).
- Per-regime evidence (rare, dense, LIT, random-like, 512-byte chunks; scalar the bar, D210): the verdict is
  [FLIP-LOSSES]'s (b)1 verdict, flipcand's frozen verdict rule, arm A main at unit 4, arm B "LC stated, the kit renders
  PC1". The row is the only thing that moves bytes there, so the unit's verdict IS the row's evidence; the kit adds its
  own synthetic card (below, "The per-regime evidence plan"). Already in hand: census C-b1's hand-edits of exactly this
  check shape PASS in all five regimes, 0 LOSE cells (flipcen).

**(3) Today's code: the RUN recognizers take the widened layout unchanged; no reader of the positions does; one
accessor each fixes them.**
- `kit_pres_run` (presence.c) and pcrec's `req_pres_run` (emit_dfa.c, through `pcrec_memfn_pres_kind`, memfn_sites.c)
  both recognize the run by LAYOUT: the LAST entry with `nalt == 1 && nterm == 0`. A widened run keeps that layout, and
  a widened member (`nalt` 0, `nterm` w + 1) is never mistaken for it. Both take the widened entry as is.
- Every reader of the run's POSITIONS reads span index j as offset j and would read the context as run positions:
  `kit_pres_picks` hands the whole span to `kit_run_decide` (`rs->len` positions), so the scan could land on a context
  position and the landmark admission's hit mass would multiply context masses in; `run_part_terms` writes
  `t->offset = j`; `fd_pres_run` (finder.c) and precheck.c's run length read the same span. All of them reach it through
  ONE accessor, `kit_pres_run_span` (presence.c, 4 callers: finder.c, presence.c, precheck.c, window_parts.c). Raised
  once, it returns the OWN-positions view (`start` 0, `len` L, `set` advanced by w); a second accessor gives the context.
- `kit_pres_picks` (P3, P4, P2, the landmark admission) reads a member's byte as `term[0]`: 10 reads of a pspans member's
  `term[0]` in the kit (presence.c 5, finder.c 3, compose.c 2 via `span_byte`), plus the validator. In a widened member
  `term[0]` is the outermost context position. One accessor, the term at offset 0 (the kit's mirror of pcrec's 2b
  accessor `req_pres_byte`, LANDED), fixes all of them.
- So: YES after one byte-identical kit refactor (unit KR-0 below), NO today. With it, a pick moves nothing: no context
  position enters P2, P3, P4, the run decision or the landmark admission (a firewall rule of this design, so B1 changes
  ONE axis: flipcand's V1 INVALID case (F) cannot arise from the kit).

**(4) The CORE bounds test: one compare, `c >= w`, in front of the context chain, written by the ONE verify-chain writer
(ofsskip.c `verify_chain`, shared by both landmark renders); YES, the trace names whether it checked.**
- Every context position is CORE and the positions are contiguous from -w, so `c - w >= 0` is the whole bounds test
  (reads above are below c < n). It is part of row PC1's render, not a row of its own: the render admits negative
  OPTIONAL SET terms only together with that compare (the precheck byte landmark's widened admission and
  `ofs_fn_applies`' derived scope). A failed compare rejects the hit and the search goes on from c + 1.
- Trace: today no record names a context (none exists). The `pc` table goes through the kit's shared walk, so every
  decision writes the standard `MFTRACE SEL/ROW/END table=pc` records (`chosen=PC1` is "checked"), and the define writes
  one new record per stated context: `MFTRACE PCTX art=A site=H entry=I kind=member|run role=landmark|test w=W
  exact=E bits=B row=PC1|PC2 checked=MASK render=ROW`, where `checked` is the mask of positions the text tests (all w
  under PC1, 0 under PC2) and `render` the row that wrote it. A trace build only; nothing reaches an artifact. pcrec's
  MFPRES append (`ctx_w`, `ctx_cut`, `ctx_exact`, `omin`) is pcrec's record of what it STATED; PCTX is the kit's record
  of what it CHECKED; the two join on (site, entry).

**(5) Not the same event: R-55's `MF_SITE_ABI` step (31) is its own, first; kit RM-1's walker-kind field is a later,
separate step. [FLAG-DEMOTE] is no longer in the way; register row 47's remaining trigger fires and is answered.**
- Two events, as flipcand's register row 47 defaults: R-55's step is on `mf_site.pspans` (the PRE site), kit RM-1's on
  the ADVANCE site (a new walker-kind field, D211 DIS-5 (ii)). The priority note puts R-55 first; R-54's design, which
  fixes RM-1's field and gate (byte-identical M2.1 delegation, after RM-5), is not written. Bundling would hold main's
  unit 4 on R-54's design. Each step's reader list is found by grep in its own change (D94).
- [FLAG-DEMOTE] LANDED (D195 addendum 1, main 5a55e750e). It did not carry row 47 ("the memfn deny map stays one map",
  flag_demote_map.md), so R-55 is not ordered against it any more.
- Row 47 ([ARV-10-ONE-DENY]) also triggers on "the next MF_SITE_ABI layout event", and R-55's step is that event. R-55
  adds no `MF_D_*` bit and no deny channel: its deny is an `MF_OPT_DENY` row on the existing `--memfn=` channel. So the
  design does not carry ARV-10. It asks main to re-word that trigger to a layout event that touches a deny channel
  (Q-2). The new options row also meets [KIT-DENY-CLASS]'s trigger ("the next `MF_OPT_DENY` row"). This design
  classifies its own row under D195 (caller-facing: the check can be slower on real input) and leaves the other 15 to
  that row (Q-3).

## Goals

Priority for conflicts: G1 > G3 > G2 > G4.

- G1 (every caller): no answer moves. Measure: G2's presence family with stated contexts against an independent scalar
  reference loop, 0 differences; pcrec's (b)1 gate (answer identity against libpcre2 on the corpus, `make test-axes` and
  the flip population). Margin: zero.
- G3 (the owner's `flip-recovery-bar`, D212): no regime slower than today beyond noise, judged per regime by
  flipcand_design.md's frozen verdict rule (x1.044 floor). A losing regime goes to the owner before any narrowing.
- G2 (bench users of DFA-hosted lookbehinds, [FLIP-LOSSES] (b)): the kit's render recovers what the census's hand-edit
  did. Target: (b)1's representative cells read at least flipspike's B (48% of the K3 dense cycle gap closed on 5 of 6),
  read as a goal reading, not a verdict.
- G4 (maintainers): one home per question. One per-offset statement (R-53's terms), one accessor per entry kind, one
  verify-chain writer, one CHOICE row; the unwidened entry (472 of 860 census entries carry no context) keeps today's
  bytes exactly. Measure: emit_sweep byte identity with no context stated, at every unit.

Non-goals: the proof half ([MATCH-KNOWN], D161 add. 16, parked); a check at presence-only entries or on ON_MISS sites
(no evidence; an UNLOCK below); a context to the RIGHT of an entry; any SIMD form (D210; an UNLOCK); context mass in
the landmark admission or in any pick (an UNLOCK); any public flag bit (`flip-flag-budget`).

## Today (premise test and numbers)

PREMISE TEST: HOLDS. The composer REFUSES all three widened shapes, in `kit_presence_check` (compose.c), and the
public port `mf_pres_ports` (presence.c) refuses them through it:

    gcc-16 -O1 -std=gnu11 -Imemfn/include -o $SC/premise docs/dev/lanes/landctx_evidence/premise.c build/libpcrec.a && $SC/premise
    A control: member z, omin 0 (today)          kit_presence_check: ACCEPTED | mf_pres_ports rc=0
    B member z, omin -3                          kit_presence_check: a member presence span's `omin` is below the attempt start (only the run's may be negative, MF_SITE_ABI 27) | mf_pres_ports rc=-1
    C member z widened: terms -3..0 'abcz'       kit_presence_check: a member presence span is ONE term (`pspans`, PR-5) | mf_pres_ports rc=-1
    D control: run 'done' start 0 (today)        kit_presence_check: ACCEPTED | mf_pres_ports rc=0
    E run widened: 'item done' start -5          kit_presence_check: the run presence span's positions are occurrence-relative (`start` 0) | mf_pres_ports rc=-1

The checks: B is `if (p->omin < 0)` in the member branch; C is `if (p->nterm != 1)` just before it (a widened member
in term spelling meets this first, and would next meet `if (t->offset != 0)`); E is `pres_run_check`'s
`if (w->start != 0)`. pcrec states no context today, so no pcrec compile reaches the refusal; what pcrec states, for
one flipspike (b) representative and the owner's example:

    PCREC_MF_ROUTE_TRACE=1 $SC/trb/pcrec --features all -p rx -o $SC/p.c --pattern '(?<=abc)z' 2>&1 >/dev/null | grep -E '^MFPRES|^MFROUTED.PRE'
    MFROUTED  PRE  DFA_SCAN  -
    MFPRES    PRE  DFA_SCAN  1  0  OPTIONAL  0          (one member, no run, head_max 0)
    MFROUTED  PRE  DFA_SCAN  P3  v1p0m1o0  v1p0m1o0     (the member leads: the landmark)
    ... --pattern '(?<=item )done'
    MFPRES    PRE  DFA_SCAN  4  4  OPTIONAL  0          (members d,o,n,e and the run "done")
    MFROUTED  PRE  DFA_SCAN  P3  v1p0m0o1  ...          (the run is TESTED: its derived part is the landmark)

The rendered site for `(?<=abc)z` (`build/pcrec --features all -p rx -o abcz.c --pattern '(?<=abc)z'`): one
`({ memchr(subject + search_from, 122, ...) })` at entry and the same at re-entry (`scan_position`), each kept as
`handoff_position`/`landmark_position` (precheck.c's ASSIGN byte row). Other facts at T:
- `MF_SITE_ABI 30` on main and on every kit branch (`git show <b>:memfn/include/memfn.h | grep '#define MF_SITE_ABI'`
  for main, lane/memfn-r51, lane/memfn-fix1215, lane/memfn-spans, lane/memfn-neonv); `MF_MAX_BACK 8`, `MF_CLASS_V 11`.
- `kit_pres_run_span` callers: 4 (`grep -n 'kit_pres_run_span' memfn/src/*.c`, the definition aside).
- A pspans member's `term[0]` in the kit: 10 reads plus the validator (`grep -n 'term\[0\]' memfn/src/presence.c
  memfn/src/finder.c memfn/src/compose.c`, keeping those on `s->pspans`/`sp`/`p` of a presence entry: presence.c
  `member_key`, P3's mass, `q`, P4, the admission's mass; finder.c the FD members count, the rest order, the trace;
  compose.c `span_byte` at its two calls).
- `ofs_fn_applies` (ofsskip.c) and precheck.c's `run_part` refuse a term at a negative offset; generic.c renders one.
- The census (flipcen_report.md C-b1): LC stated on 388 of 860 PRE entries; lengths 1: 145, 2: 123, 3: 66, 4: 22,
  5-8: 22, longer than 8: 10 (cut, 124 offsets lost to `MF_MAX_BACK`); information bits EXACT 5,876, HULL 812; 6 entries
  all-256 (0 bits).

## The design

### The statement (unit KR-1a, the seam event, `MF_SITE_ABI` 31)

Facts pcrec states per presence entry, appended to today's rules (memfn.h `mf_pred`'s PRESENCE CLASS paragraph and
THE RUN paragraph are re-worded in the same change):
- MEMBER, widened: `nterm` = w + 1 (1 <= w <= MF_MAX_BACK). `term[0..w-1]` are the CONTEXT: `kind` MF_T_SET, `offset`
  -w + i (ascending, contiguous), `need` MF_OPTIONAL, a non-empty set, `table_ref` 0, `ppm_lo/ppm_hi` 0/MF_PPM_FULL.
  `term[w]` is the member's own term exactly as today (offset 0, one byte, its stated need). `omin` stays >= 0 (0
  today): the member branch's refusal of a negative `omin` stays (a negative `omin` on a member is still meaningless).
- RUN, widened: `alts[0].spans[0].start` = -w, `len` = w + L, `set[0..w-1]` the context, `set[w..w+L-1]` the run as
  today; `core` STATED, `core_lo` 0, `core_len` w + L (every context position is CORE); `verify` NO as today;
  `table_ref[j]` 0. `omin` keeps its meaning for position 0 (span index w), so it bounds offsets >= 0 only (R-55).
- BOTH: `ctx_exact` (new, `uint8_t`, appended LAST): bit i set iff offset -(i + 1) is EXACT; bits at or above w
  refused. `ctx_exact` must be 0 on every non-pspans predicate (`pres_pred_clear`, `pres_span0_clear` gain it).
- Refusals added (each naming its field): a context position's empty set (D187: the entry would never hold; a pcrec
  bug, never a filter); a context term that is not OPTIONAL, not one position, not ascending-contiguous, or offers a
  table; w > MF_MAX_BACK (already refused as `offset < -MF_MAX_BACK` and as `start` below `-MF_MAX_BACK`); a widened
  run whose CORE does not cover the context. A full (256) context position is LEGAL: it states only the bound c >= w.
- UNWIDENED entries are today's statement byte for byte (w = 0, `ctx_exact` 0), and the kit's reply to them is
  unchanged: every reader goes through the two accessors below.

THE READERS RAISED (unit KR-0, before the seam, byte-identical): `kit_pres_run_span` returns the run's OWN-positions
view (a copy in the art's arena: `start` 0, `len` L, `set`/`table_ref` advanced by w); a new `kit_pres_ctx(s, i, out)`
returns entry i's context (w, the sets, the mark); a new `kit_pres_member_term(p)` returns a member's term at offset 0.
Every reader in (3) goes through them. `kit_run_floor` is unchanged (it reads `omin` only). pcrec's side (2b) is
already raised. What the kit derives (never stated): w, each position's information bits and prior pass mass, the
check order and form.

### The ASSIGN semantics and the read-bound argument

Let E be the landmark entry, c its candidate (its position 0), w its context length, S_-d its set at offset -d, and
`cfloor` today's candidate floor (`lo` for a member; `kit_run_floor`'s `max(0, lo + omin)` for the run). Under PC1 the
ASSIGNed result is the least c with `cfloor <= c < n` at which E's own positions hold as today AND c >= w AND
s[c - d] is in S_-d for every d in 1..w; no such c is a MISS, the site's `on_miss` (NOMATCH), as today. Under PC2 it is
today's result. This is §14.5's RETURN/ASSIGN rule with the context terms OPTIONAL (S = REQUIRED + the OPTIONAL terms
the arm tests, fixed when the site is emitted). A form that tests a SUBSET of the positions is also sound (a superset
of candidates); the first form tests all w, and PCTX's `checked` mask names what was tested.

Reads, at a hit c (c < n, the find's own invariant):
1. Above: every context read is s[c - d] with d >= 1, so below c < n.
2. Below 0: the render tests `c >= w` FIRST (size_t, no wrap); if it fails the hit is rejected (c - w would lie
   outside [0, n), and the position is CORE) and the find resumes at c + 1. If it holds, c - d >= c - w >= 0 for every d.
3. Between 0 and `lo`: legal. The PRE site states no `floor` (pcrec states none at OFS/PRE), so the kit's lower read
   limit is §14.7's default "0", not `lo`; Q-G2-6 bounds TERM reads by `floor` only. Context precedes the search start
   by construction (lookbehind bytes), so these reads are the point, not an edge case. (ofsskip.c's own header, "the
   function bounds its reads by `pos` and `n` only", holds today only because every term offset is >= 0; it is
   re-worded with the admission.)
4. `omin` bounds the candidate (offsets >= 0), never a context read: `kit_run_floor` is applied to c, and c - d may lie
   below it.
5. Re-entry: pcrec calls the same site with `lo` = `scan_position`; the same rules hold with that `lo`.
Who owns what: the kit owns returning exactly that c. Why skipping a context-failing hit is sound for pcrec's DFA
handoff and re-entry is pcrec's obligation (flipcand H2; T-WIN, T-RESTART), unchanged by the kit's form.

### The CHOICE table `pc`, its deny and its firewall

- A first-match table in the kit's standard shape (a `kit_table` walked by `kit_walk`, as finder.c's and ofsskip.c's
  are): PC1 `ctx-check`, PC2 `ctx-skip` (above). Asked per stated context at define (and by the pure `mf_ask` for the
  trace only: nothing crosses up, `MF_CLASS_V` stays 11). Each row has its gate contract, as every kit row does.
- THE DENY: `--memfn=no-pres-ctx` (PROPOSED name), an `MF_OPT_DENY`, `MF_B_ANY`, `MF_L_SCALAR` row in memfn/src/
  options.def, in the SAME commit as the render (D147 add. 9, D144 item 4); denied, PC1 never holds. Caller-facing
  under D195's rule (the check can be slower on real input: hits whose contexts mostly hold pay it; the census control
  `(?<=foo)(?i)bar` read x1.014-1.017 on its chunk cells, under the floor). No pcrec flag bit (`flip-flag-budget`);
  pcrec's `--harness=` lever that withholds the STATEMENT is pcrec's (flipcand).
- THE FIREWALL (one axis, G4): no context position enters P2, P3, P4, the run decision, the landmark admission, the
  FD links, `mf_class.run`, the per-offset proof rows (`proof[]`, `proven0`, `proven_prev`) or `pres_proof`. The
  context changes WHICH HIT the landmark keeps, nothing else. A G2 control holds it: every reply (`mf_ask`'s class,
  `mf_pres_ports`' picks) is identical with and without a stated context, exact or hull marks either way.

### The render at the scalar layer (unit KR-1b)

ONE writer of the check text: ofsskip.c's `verify_chain` (it already renders a SET term at any offset as a byte compare,
the kit's own set test `kit_set_test`, or a table probe), extended to put `cand >= w &&` in front of a chain holding a
negative-offset term. Both landmark renders call it. The terms come from ONE place, `wf_parts_prepare` (window_parts.c),
which already writes the derived run part's terms; under PC1 it also writes the landmark entry's context terms into
the kit's copy of the landmark part, so every renderer sees ordinary OPTIONAL SET terms.
- MEMBER LANDMARK (precheck.c, the ASSIGN byte row `precheck_assign_byte`): its admission (`single_byte`,
  `byte_landmark`) widens to "one REQUIRED byte at offset 0 plus 0..MF_MAX_BACK OPTIONAL SET terms at -w..-1". With
  context, the kept `memchr` becomes a loop. Shape for `(?<=abc)z` (illustrative; the text's spelling is the build's):

        ({ size_t rx_c = from; for (;;) {
             const void *q = subject_length > rx_c ? memchr(subject + rx_c, 122, subject_length - rx_c) : NULL;
             if (!q) { rx_c = subject_length; break; }
             rx_c = (size_t)((const unsigned char *)q - subject);
             if (rx_c >= 3 && subject[rx_c - 3] == 97 && subject[rx_c - 2] == 98 && subject[rx_c - 1] == 99) break;
             rx_c++; }
           rx_c; })

  The chain's order is the term order (ascending offset), as `verify_chain` writes every chain today; a reordered chain
  (rarest first, or a word compare) is a later UNIT change with its own evidence (KR-2). Under
  `--memfn=no-precheck-assign-byte` the generic row renders the site and PC1 does not hold (`render` in PCTX).
- RUN LANDMARK (the derived run part, ofsskip.c's FUNC): `run_part_terms` keeps writing the run's own terms from the
  own-positions view, and under PC1 prepends the context as SET terms at -w..-1; `ofs_fn_applies`' DERIVED scope (and
  precheck.c's `run_part`) admit negative OPTIONAL SET terms with the bounds compare. The scanned term is unchanged, so
  the BODY rows (`fn-memchr`, `fn-pair`, `fn-every-pos`) are unchanged; the context joins the verify chain.
- Not rendered in this request (PC2 by construction): a context on a non-landmark entry (the set rest's `memchr` loop,
  a presence-only member), ON_MISS sites, the generic row, the SIMD layer.
- Text facts: no new comment line, no new file-scope declaration, no new libc call (`memchr` is already listed), so
  `RX_MEMFN_LIBC` and `RX_MEMFN_FORMS` (SIMD forms only, §6.3.10¶4 of match_api.md) do not move.

### The per-regime evidence plan (D186; scalar the bar, D210; `flip-recovery-bar`, D212)

| evidence | arms | cells | metric | judged by |
|---|---|---|---|---|
| census C-b1 (DONE, flipcen) | today vs hand-edit of this shape (`c >= W`, a table per offset, search from c + 1) | 14 patterns x rare, dense, LIT, random, 512-byte chunks | instructions:u | PASS every regime, 0 LOSE (B1 and B2) |
| kit card `pc` (KR-1b, before unit 4) | the kit's render with PC1 vs `no-pres-ctx`, on G2-stated synthetic sites (no pattern) | a grid: w in {1, 2, 4, 8} x information bits low/high x landmark density (the five regimes' generators) + an ALL-HOLD stress column (every hit's context holds) | instructions:u, then cycles:u in a cleared Linux window | reported per regime; information only (a synthetic site is not a bench cell); a LOSE outside ALL-HOLD goes to main |
| (b)1 verdict (pcrec unit 4) | main at unit 4 vs B1 (LC stated, PC1 renders) | flipcand's population (instructions:u) and representatives (cycles:u), all five regimes | flipcand's frozen rule | V2 (any LOSE/UNDECIDED) goes to the OWNER before any narrowing; V3 lands; V4 runs (b)1+(b)2 jointly |
| layer report | scalar vs `-fmemfn-simd` | the same | as above | never a verdict (D210) |

The five regimes are flipcand's: rare (200 KB), dense (it flatters: its generator strips the lookbehind letters), LIT
(the fair K3 reading), random-like (uniform bytes), and 512-byte chunks. ALL-HOLD is not a sixth verdict regime; it
bounds the check's pure cost. What would flip the row: hits whose contexts mostly hold, at a landmark dense in the
subject. If (b)1 shows that as a LOSE, the owner sees the pre-declared candidate (an information-bits floor) with
those cells before anything narrows.

### What moves bytes, abi and spec (Q36, D207, D80)

- KR-0: nothing (byte identity; emit_sweep both bases).
- KR-1a: no emitted byte (nothing states a context until pcrec's unit 4; with nothing stated, PC2 everywhere). It is a
  kit SEAM event (`MF_SITE_ABI` 31; the number's readers found by grep in that change, D94; pcrec's site builders
  zero-initialize the new field, so pcrec needs only the rebuild in the same commit). It is NOT a pcrec `abi` event
  (no artifact interface or scaffolding byte, D207).
- KR-1b: program bytes move only where a context is stated, so not on the corpus before unit 4. At unit 4 the program
  bytes of the landmark sites move: D207 (B) re-pin at the SAME `abi` (116 at T), with pcrec's (b)1 commit. An `abi`
  step only if the render turned out to add scaffolding (a comment or declaration), which this design rules out.
  The kit's own guides still say "a kit byte move is a pcrec abi event" (memfn/CLAUDE.md, memfn/NOTES.md, Q36). That
  wording predates D207; the root CLAUDE.md's memfn row already reads it D207's way (Q-5).
- Spec (D80): the deny is caller-visible: docs/spec/cli.md's `--memfn=` list (§1.16) and the `memfn` section of
  docs/spec/registry.md §6 (its floor, per options.def's header) gain the row in KR-1b's commit. The seam is internal
  (integration.md §14 is the kit's contract: its presence paragraphs gain the widened entry in KR-1a). pcrec's MFPRES
  columns are pcrec's (flipcand H7).

### G2 tests and sabotage rows (ids at the go)

THE ORACLE (independent control): a scalar byte loop in G2's DRIVER, written from the ASSIGN rule above over the site's
STATED facts as the generator drew them (its sets, w, `lo`, `omin`): for c from `cfloor`, the entry's own test, then
`c >= w` and s[c - d] in S_-d. It reads none of the kit's derived terms, ranks or text, and none of the generator's
emitted text (learnings §3: a control never shares a source with the subject). The kit's `mf_ref_*` reference
functions are not used for it (they share the kit's source).

THE GENERATED SPACE (G2's presence family, g2_pres_gen.c, extended): entry kind (member, run) x w (1..8) x per-position
set shape (one member, a two-member cube, a wide set, all-256) x mark (exact, hull; must move no byte) x `omin`
(0, negative run) x subjects with hits at c < w, hits whose context lies below `lo`, all-hold and none-hold runs, and a
subject placed against a GUARD PAGE at index -1 (§14.7's guard-page method, mirrored to the low side). Each site is
run with PC1 rendered and with `no-pres-ctx`, both compared with the oracle's matching reading (context checked /
unchecked), the choice read off the PCTX record. THE POPULATION is counted by the driver's own reach counters per
cell of that product (K35), with floors.

SABOTAGE ROWS (each with its witness and detector; reach checked, [MECH-REACH]):
- `pctx-no-bound`: the `c >= w` compare dropped. Witness: a hit at c < w on the guard-page subject. Detector: G2
  (fault, or a context read below 0 accepted).
- `pctx-off-by-one`: the chain reads s[c - d + 1]. Witness: an exact context of distinct bytes. Detector: G2's oracle.
- `pctx-floor-lo`: context reads bounded by `lo` (a hit whose context lies below `lo` rejected). Witness: a re-entry
  site, `lo` = c - 1. Detector: G2 (a hit the oracle keeps is missed).
- `pctx-pick-leak`: `kit_pres_member_term` returns `term[0]`. Witness: a widened member whose outermost context byte
  differs from its own. Detector: the firewall control (P3's pick moves) and G2.
- `pctx-run-view`: `kit_pres_run_span` returns the widened span. Witness: a widened run. Detector: the firewall
  control (`mf_class.run`'s scan moves).
- `pctx-trace-lies`: PCTX says `checked` while the text skips. Detector: G2 (the checked reading's answer differs).
- A refusal witness per new refusal (the table of refusals, as kit_presence_check's are pinned today).

### Units, in order, with their triggers

| unit | owner | what | gate | trigger |
|---|---|---|---|---|
| KR-0 | kit | the accessors (`kit_pres_member_term`, own-positions `kit_pres_run_span`, `kit_pres_ctx`), every reader in (3) through them | byte identity (emit_sweep both bases), G2 green | met (R-55) |
| KR-1a | kit (+ pcrec rebuild) | the seam: the widened entry's rules, `ctx_exact`, the refusals, PCTX record (PC2 only) | byte identity; G2 refusal table; `MF_SITE_ABI` readers by grep | after KR-0 |
| KR-1b | kit | the `pc` table, the render (both landmarks), `no-pres-ctx`, the firewall control, G2 space and sabotage rows, the kit card | byte identity on the corpus (nothing stated yet); G2; kit card reported | after KR-1a |
| unit 4 | pcrec (main) | LC stated (with the lookbehind-descriptions fact), MFPRES append | flipcand's (b)1 verdict; (B) re-pin | after KR-1b |
| KR-2 | kit | a WORD form of the chain (one masked load of the w bytes where every position is one member or a cube; runcmp.c's spelling) or a rarest-first order: a UNIT change | D186 kind 1 per regime | unit 4's representative cells showing the chain's own cost per rejected hit above the restart it replaces (the residual K3 loss is IPC-bound, flipspike) |
| U-a | kit | a context on presence-only entries and ON_MISS sites | D186 per regime | a census of ON_MISS PRE sites with LC, counting false "present" answers a context would have refused |
| U-b | kit | context mass in the landmark admission (the FIFTH) | its own one-axis arm | (b)1 data: an entry the admission declines whose context-weighted mass would admit it |
| U-c | kit | a SIMD-layer check (D147) | reported vs scalar only | the owner's end-stage SIMD lever (D210) |

KR-0 to KR-1b may land before or after R-54's M2.1 delegation: they are independent (R-55's own priority line).

## Standing questions (docs/design/CLAUDE.md)

1. THE MEASUREMENT REGIME: RELEVANT. The verdict numbers are pcrec's (b)1 cells: instructions:u for the population,
   cycles:u for representatives (taskset, serial, a cleared Linux window, 7700X, gcc 15.2, glibc memchr counted as the
   scalar layer), the five regimes, hit-rate driven. A different regime CAN flip the decision: a landmark dense in the
   subject whose contexts mostly hold makes the check pure cost (ALL-HOLD bounds it). That case goes to the owner
   (D212). Mac numbers here are directional only; none is used.
2. THE INDEPENDENT CONTROL: RELEVANT. G2's oracle is a scalar loop over the generator's stated facts, sharing nothing
   with the kit's derivation or text. The firewall control compares the kit's replies with and without a statement.
   pcrec's answers are checked against libpcre2 (flipcand). G2's reach counters count the population (K35); each
   sabotage witness's reach is checked ([MECH-REACH]).
3. WHAT MOVES WHEN DATA IS REGENERATED: RELEVANT, narrowly. No table or calibration is introduced (the first form has
   no constant; the pre-declared information-bits floor is not applied). The kit card is reported data and moves
   nothing. A re-measured `byte-rate` kind moves no byte of this check (the first form reads no rate). The emitted
   program moves with pcrec's LC statement (unit 4): a D207 (B) re-pin, no `abi` step, no stamp value set.

## Open questions

Each with a recommended answer; the report numbers them for main and the owner.
- Q-1 (main): the member's spelling in TERMS (context terms before its byte) and the run's in its SPAN (`start` -w)
  are one span per entry each in its own vocabulary, not one host struct for both. Accept? Recommended: yes. A
  uniform window spelling for members would rewrite every member reader on both sides for no new fact.
- Q-2 (main): row 47's [ARV-10-ONE-DENY] trigger "the next MF_SITE_ABI layout event" fires on KR-1a. Recommended:
  re-word it to a layout event that touches a deny channel, or a second `MF_D_*` bit. R-55 adds no channel.
- Q-3 (main): `no-pres-ctx` meets [KIT-DENY-CLASS]'s trigger. Recommended: KR-1b classifies its own row (caller-facing,
  D195); the other 15 rows stay with [KIT-DENY-CLASS] at its BOONIES weight.
- Q-4 (main/owner): is a `--memfn=` options row a "public flag" under `flip-flag-budget`? Recommended: no. It takes no
  bit of the flags word, D147 add. 9 requires it for a byte-moving kit change, and D195's caller-effect rule admits it.
- Q-5 (kit manager): the kit guides' "a kit byte move is a pcrec abi event" (memfn/CLAUDE.md, memfn/NOTES.md) predates
  D207. Recommended: re-word to the root CLAUDE.md's D207 reading in the next kit branch (text only).
- Q-6 (main): the mark has no DECISION reader in the kit until [MATCH-KNOWN] (D77 tension). Recommended: carry it now,
  as D212 requires, with the firewall rule and a G2 control that flipping every mark moves no byte.
