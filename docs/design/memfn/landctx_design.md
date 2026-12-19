# R-55: the landmark context on PRE presence entries (the kit's design)

STATUS: PROPOSED, rev 1 (lane landctx2, opus, 2026-12-19), fixing review r251
(docs/dev/reviews/2026-12-19-r251-memfn-landctx-design.md, verdict NOT READY, one text revision; the kit manager ruled
every disposition as drafted). Was: rev 0 (lane landctx, 03a7f61ef). Design only: no build go (R-55's own words,
"design first"; the owner's "kit-start: go" of 2026-12-19 started the kit's session, it is not a build go). A re-check
round comes before any build. Answers kit request R-55 (memfn/docs/requests.md, "R-55 (main, 2026-12-15)" and
"Priority note (main, 2026-12-19)"). Main's [FLIP-LOSSES] unit 4 (the lookbehind filter) builds on the answers in the
first section, so that section leads.

GATE MET [r251 P]: R-55's **Gate** (C-b1 first; main withdraws the request if (b) stops at the census) is met: C-b1
PROCEED (dev_journal 2026-12-18, "flipcen DONE"; docs/dev/lanes/flipcen_report.md); the order is the 2026-12-19
priority note's. The kit's ledger carries no separate verdict notice.

UNIT NAMES [r251 N]: this note's units are LC-0, LC-1a, LC-1b and LC-2 (rev 0 called them KR-0..KR-2). KR-1 (D211) =
R-55 = these units. "KR-2" in D211 and flipcand_design.md is main's R-54 amendment, not a unit of this note. "LC"
alone (no number) stays pcrec's name for the stated lookbehind context fact (flipcand).

TREE: T = 6c2473822 (main). This lane's branch carries no code change past T (`git -C
/Users/claude/pcrec/worktrees/landctx2 diff --stat 6c2473822 HEAD -- src memfn cli lib` prints nothing). Every "today"
claim below carries its command, run at T in /Users/claude/pcrec/worktrees/landctx2 (build: `make CC=gcc-16 -j10`;
trace build: `make -s -j10 CC=gcc-16 BUILD_DIR=$SC/trb CFLAGS="-O2 -g -DPCREC_CAND_TRACE -DMF_TRACE" all`, with
SC=/var/tmp/pcrec-claude/scratch/landctx2). Mac (aarch64), so no timing here is a verdict.

READS: rev 0's list (R-53, R-54 + Amendment 1, R-55 and the priority note; flipcand_design.md rev 2.4 and
flipcand_arch.md rev 3; flipspike_report.md; flipcen_report.md; spans_arch.md rev 3 on lane/memfn-spans;
integration.md §14.5, §14.7, §15.3-§15.5, §17, §18, §20; memfn.h; the kit's compose, presence, precheck, ofsskip,
finder, window_parts files; emit_dfa.c, memfn_sites.c; trace_format.md; D146, D147, D157, D168, D186, D195 (+add. 1),
D198, D207, D210, D211, D212), plus review r251 and its five critic texts, and at T: precheck.c whole, gate.c's class
rule, generic.c `pred_test`, window_text.c `wf_lower`, pffind.c `pf_use_ok`, vrun.c `vrun_applies`, ofsskip.c
`fn_define`, compose.c `define_sel`/`window_route`/`pres_layout_check`, finder.c `fd_pres`, options.def,
g2_pres_run.c's layouts, registry.md §6, tuning.md §2.43, match_api.md §6.3.7.

## REVISION 1 (r251 finding -> the section that fixes it)

| r251 | critic ids | fixed in |
|---|---|---|
| A | SOUND-1, PREMISE-1, PREMISE-2, SLOTS-1, SLOTS-2, SLOTS-3 | "The landmark, the order and the decision" (the whole cluster-A shape); (3) and (4) of the answers; "The readers raised"; "The render at the scalar layer"; "Today" (premise test) |
| B | PREMISE-3 | "The render at the scalar layer" (RUN LANDMARK, THE SIMD LAYER); "The landmark, the order and the decision" (rule P4); "What moves"; evidence table's layer row |
| C | PREMISE-4, SOUND-2 | "The render at the scalar layer" (TEXT FACTS); "What moves" |
| D | PREMISE-5 | "The statement" (refusals) |
| E | PREMISE-7 | "The readers raised" (by-value view); "The render at the scalar layer" (no context term in `run_part_terms`) |
| F | SLOTS-4 | "The ASSIGN semantics and the read bound" (THE BOUND'S HOMES) |
| G | SLOTS-6, SLOTS-7 | "The CHOICE table `pc`" (WHY NOT AN FD SLOT, WHY A PCTX RECORD) |
| H | SLOTS-5 | "General form and unlocks"; Q-1 |
| I | SLOTS-9 | "Units" (each trigger names its producer); "The per-regime evidence plan" (the card's columns) |
| J | SLOTS-8 | "Notes to main (pcrec's side)" |
| K | RULING-1 | "What moves bytes, abi and spec" (the spec hunks) |
| L | RULING-2 | "The enumerating checks the deny row meets" |
| M | RULING-3 | "Owed: the abi-wording rewording" (Q-5 withdrawn) |
| N | RULING-4 | header (UNIT NAMES); every unit reference |
| O | RULING-5 | (5) of the answers |
| P | RULING-6 | header (GATE MET) |
| Q | EVIDENCE-1 | "G2 tests and sabotage rows" (THE EXPECTED CHOICE) |
| R | EVIDENCE-2 | "G2 tests and sabotage rows" (THE PC2 IDENTITY GATE) |
| S | EVIDENCE-3, EVIDENCE-8 | "G2 tests and sabotage rows" (rows, generator cases, layouts) |
| T | EVIDENCE-4 | "The per-regime evidence plan" (the kit card, redefined) |
| U | EVIDENCE-7 | "Goals" (G2) |
| V | EVIDENCE-6 | "The CHOICE table `pc`" (INFORMATION BITS, one definition) |
| W | EVIDENCE-5 | (2) of the answers (the `b0` form dropped) |
| X | PREMISE-6, SLOTS-10, EVIDENCE-8, EVIDENCE-9 | "Today" (the command that prints 10); "General form and unlocks" (D198); "G2 tests" (layouts); evidence table (C-b1 wording) |

The one design change of rev 1 is cluster A's shape: THE CONTEXT NEVER BECOMES A TERM OF ANY RENDERED PART. The kit
reads it from the landmark ENTRY through one accessor at define, decides it once in the `pc` table AFTER the render row
(and, for a FUNC, its SIMD rungs) is fixed, records the decision on the site, and renders it through one new chain
writer. Every check rev 0 would have broken (`pres_layout_check`'s one-term head, precheck.c's `single_byte`,
`only_byte`, `byte_landmark`, the gate's NONNEG contracts and CL_BACK class, `vrun_applies`, `run_comment`,
`run_part_terms`' MF_MAX_TERM count) keeps its code and its bytes. They are listed below as KEPT readers, each with the
reason it stays true.

## Answers to R-55's Asked items

**(1) The vocabulary: YES, it is R-53's per-offset byte-set statement, read as a CHECK; a SEAM event
(`MF_SITE_ABI` 30 -> 31), not a row event.**
- The statement the kit renders from is ONE per-offset vocabulary today: `mf_pred`'s conjunction of terms, each an
  `MF_T_SET` term at an `offset` from the candidate (`offset >= -MF_MAX_BACK`, memfn.h `mf_term`; refused below it in
  compose.c's `pred_kinds`), each REQUIRED or OPTIONAL (§14.5). R-53's k-position find is that conjunction at offsets
  0..k-1 (spans_arch.md rev 3). The landmark context is the SAME per-offset statement at offsets -w..-1, need
  OPTIONAL (§14.5: "the kit may test an OPTIONAL term or not"), never the scanned term. §14.5's RETURN/ASSIGN rule
  already states R-55's semantics, with `floor` "0" by default (§14.7). The RUN entry states it in span form
  (`mf_wspan`), which the kit already reads per position. So the goal holds: ONE per-offset statement, R-53's. [r251 A]
  The statement is the HOST's per-offset vocabulary. The kit does NOT copy it into a rendered part's terms (rev 0 did,
  and that broke the kept checks). It reads it through `kit_pres_ctx` and renders it through `kit_ctx_chain`, below.
- It is a SEAM event because the HOST seam refuses the widened entry today and does not carry the mark (premise test
  below), and neither `mf_term` nor `mf_wspan` has an EXACT/HULL field. Relaxing the refusals changes the MEANING of
  `mf_site.pspans`, and adding the mark changes its LAYOUT. Both are what `MF_SITE_ABI` numbers ("layout and meaning of
  every struct below", memfn.h). One step, 30 -> 31.
- THE SPELLING (one span per entry, the owner's `context-producer-home`, "foobar" at index -3): each entry widens in
  the spelling it already uses for its own positions. A MEMBER states w OPTIONAL one-position SET terms at offsets
  -w..-1, ascending, then its one byte at offset 0 (`nterm` w + 1). The RUN states its one span with `start` -w and
  `len` w + L. The mark is one new field appended LAST to `mf_pred`'s presence block: `uint8_t ctx_exact`, bit i set
  iff offset -(i + 1) is EXACT. w is never stated twice. This is the spelling of the PSPANS ENTRY (the host's
  statement). The RENDERED parts (`preds`) do not change shape (cluster A). Whether members should take the span form
  instead is Q-1, argued under "General form and unlocks".
- The mark is part of the fact (D212). Its kit reader in this request is the PROOF FIREWALL, plus the trace and G2.
  The one decision reader it is carried for is [MATCH-KNOWN]'s proof half, which is parked (Q-6).

**(2) The CHOICE row: a new kit table `pc` (presence context), two rows, first form "check whenever stated, at the
landmark, where the scalar render admits it".**
- PC1 `ctx-check` and PC2 `ctx-skip`: the exact conditions, and the point where they are asked, are rules P1-P5 under
  "The landmark, the order and the decision" [r251 A]. Under PC1 every context position is checked at every landmark
  hit; under PC2 the site's bytes are today's exactly, held by a gate (R).
- [r251 W] The stated facts a later narrowing COULD read: w, each position's set (from which its information bits,
  defined once under "The CHOICE table", follow), and the marks. The FIRST FORM conditions on none of them beyond
  "stated" (flipcand's first form; D77). This note proposes NO narrowing form and no threshold. A regime that loses
  goes to the owner before any narrowing is designed (D212 `flip-recovery-bar`; flipcand rev 2.4 V2: "no narrowing is
  designed, proposed in a row or built, before that discussion"). Rev 0's pre-declared `b0` form is DROPPED.
- Per-regime evidence: the verdict is [FLIP-LOSSES]'s (b)1 verdict under flipcand's frozen rule (arm A = main at unit
  4, arm B = "LC stated, the kit renders PC1"). The row is the only thing that moves bytes there, so the unit's verdict
  IS the row's evidence. The kit adds its own information-only card ("The per-regime evidence plan"). [r251 X /
  EVIDENCE-9] Already in hand: census C-b1, hand-edits of THE SAME PREDICATE (`c >= W`, a table per offset, resume at c
  + 1), NOT the same instruction mix: one `rx_lc_ok` helper with a table load per position against the kit's inline
  compare chain, instructions:u only, one run per cell. It PASSES in all five regimes with 0 LOSE (flipcen). It is a
  go/no-go census. The card and (b)1 are the evidence.

**(3) Today's code: the RUN recognizers take the widened layout unchanged; the readers of the entry's positions do
not; three accessors fix them, and no RENDERED part changes shape.**
- `kit_pres_run` (presence.c) and pcrec's `req_pres_run` (emit_dfa.c, through `pcrec_memfn_pres_kind`) both
  recognize the run by LAYOUT: the LAST entry with `nalt == 1 && nterm == 0`. A widened run keeps that layout. A
  widened member (`nalt` 0, `nterm` w + 1) is never mistaken for it. (r251's premise and slots lenses re-read both,
  H2.)
- Every reader of the run's POSITIONS reads span index j as offset j: `kit_pres_picks` (P2/P3/P4, the run decision, the
  landmark admission), finder.c's `fd_pres` and its coverage rule, precheck.c's run length for `run_comment`, and
  `run_part_terms`. All reach the span through ONE accessor, `kit_pres_run_span` (4 callers: `grep -n
  'kit_pres_run_span' memfn/src/*.c` prints finder.c:815, precheck.c:273, presence.c:261, window_parts.c:143 and the
  definition presence.c:95). Raised, it returns the OWN-positions view BY VALUE [r251 E].
- `kit_pres_picks` and its siblings read a member's byte as `term[0]`. There are 10 such reads, and [r251 X /
  PREMISE-6] this command prints exactly them: `{ grep -n 'term\[0\]' memfn/src/presence.c; grep -n 'term\[0\]'
  memfn/src/finder.c | grep -v 'site->pred'; grep -n 'span_byte(&s->pspans' memfn/src/compose.c; } | wc -l` -> 10
  (presence.c 77, 268, 274, 292, 323; finder.c 850, 930, 945; compose.c's two `span_byte` calls in
  `pres_layout_check`). In a widened member `term[0]` is the outermost context position. One accessor,
  `kit_pres_member_term` (the term at offset 0; the kit's mirror of pcrec's LANDED `req_pres_byte`), fixes all 10.
- [r251 A] The RENDERED parts are NOT readers of the context. Under rev 1 they never carry it. pcrec writes `preds[0]`
  as one term from the gate byte (emit_dfa.c `req_site_define`: `pcrec_memfn_term_byte(&p[np].term[0], 0, gate,
  gate_need); p[np++].nterm = 1;`), and `run_part_terms` writes the derived run part from the own-positions view. So
  these are KEPT readers, byte for byte, whose properties stay true. Command for the precheck.c part reads: `grep -n
  'term\[0\]' memfn/src/precheck.c` -> 55, 61, 63, 124, 273.
  - precheck.c `only_byte` (:55), `single_byte` (:61, :63), `byte_landmark` (:124), `precheck_parts`.
  - compose.c `part_is_byte` (`nterm == 1`) inside `pres_layout_check`.
  - gate.c's class rule (`grep -n 'offset < 0) return CL_BACK' memfn/src/gate.c` -> :316).
  - The three NONNEG contract cells: precheck.c `[FLD_preds] = CM(NONNEG)`, `[FLD_floor] = 0`, ofsskip.c `[FLD_pred]
    = CM(NONNEG)`.
  - vrun.c `vrun_applies` (`nterm != 1` declines, :233).
  - precheck.c `run_comment` (branches on `p->nterm > 1`).
  - window_parts.c `run_part_terms`' MF_MAX_TERM count.
  - ofsskip.c `ofs_fn_applies` and precheck.c `run_part` (both refuse a negative offset).
  Two of them keep their CODE but get a COMMENT re-worded at LC-1b, because their sentence becomes incomplete under
  PC1: precheck.c's `[FLD_floor]` cell comment ("a run part's function reads nothing below `pos`") and ofsskip.c's
  header sentence ("the function bounds its reads by `pos` and `n` only"). The context reads go below `pos`, down to 0,
  under PC1's own contract ("The CHOICE table").
- So: YES after one byte-identical kit refactor (LC-0), NO today. With it, a pick moves nothing. No context position
  enters P2, P3, P4, the run decision, the landmark admission or any rendered part (the firewall). So B1 changes ONE
  axis, and flipcand's V1 INVALID case (F) cannot arise from the kit.

**(4) The CORE bounds test: one compare, `c >= w`, in front of the context chain, written by ONE new chain writer
(`kit_ctx_chain`, ofsskip.c, beside `verify_chain`) that BOTH landmark renders call, with the subject and candidate
spellings as parameters; YES, the trace names whether it checked.** [r251 A]
- Every context position is CORE and the positions are contiguous from -w, so `c - w >= 0` is the whole lower bound.
  Reads above c are below c < n. The bound is written by the kit's shared below-candidate bound helper ("THE BOUND'S
  HOMES", below), and is part of PC1's render, not a row of its own. A failed compare rejects the hit, and the search
  goes on from c + 1.
- [r251 A / PREMISE-1] Today the member landmark does NOT reach `verify_chain`. precheck.c `landmark()` prints its own
  memchr statement expression from the hooks (premise test, "Today"), and `verify_chain` hard-codes `subject[cand +
  %d]` (ofsskip.c). So rev 1 adds ONE writer of the CONTEXT chain, parameterised by the subject's and the candidate's
  text. `landmark()` calls it with `h->s` and its loop's candidate name. `verify_chain` calls it with `subject`/`cand`
  as its tail, only where the define handed the FUNC a context (`fn_in.ctx`, PC1 only). `verify_chain`'s own terms,
  its 5 callers and its bytes are unchanged. Its per-position SET spelling (a byte compare for one member,
  `kit_set_test` for a wider tableless set) is extracted at LC-0 into one helper both writers call.
- Trace: the `pc` decision writes the standard `MFTRACE SEL/ROW/END table=pc` records (`chosen=PC1` is "checked"). The
  define's close writes one `MFTRACE PCTX` record per stated context, whether checked or not (format under "The CHOICE
  table"). A trace build only. pcrec's MFPRES append is pcrec's record of what it STATED; PCTX is the kit's record of
  what it CHECKED, and why not where not; the two join on (site, entry).

**(5) Not the same event: R-55's `MF_SITE_ABI` step (31) is its own, first; kit RM-1's walker-kind field is a later,
separate step. [FLAG-DEMOTE] is no longer in the way; register row 47's remaining trigger fires and is answered.**
- Two events, as flipcand's register row 47 defaults: R-55's step is on `mf_site.pspans` (the PRE site), kit RM-1's
  on the ADVANCE site (D211 DIS-5 (ii)). The priority note puts R-55 first, and R-54's design is not written. Bundling
  would hold main's unit 4 on it. Each step's reader list is found by grep in its own change (D94).
- [r251 O] [FLAG-DEMOTE] LANDED (D195 addendum 1, main 5a55e750e) and KEPT the memfn deny map one map
  (flag_demote_map.md: "Rows 15 and 47 are carried as before (... 47: the memfn deny map stays one map)"). Row 47
  stays open ([ARV-10-ONE-DENY] not started). So R-55 is not ordered against [FLAG-DEMOTE], and R-55's step is row
  47's next event.
- Row 47 also triggers on "the next MF_SITE_ABI layout event", and R-55's step is that event. R-55 adds no `MF_D_*`
  bit and no deny channel: its deny is an `MF_OPT_DENY` row on the existing `--memfn=` channel. So the design does not
  carry ARV-10, and asks main to re-word that trigger (Q-2). The new options row also meets [KIT-DENY-CLASS]'s trigger
  (Q-3).

## Goals

Priority for conflicts: G1 > G3 > G2 > G4.

- G1 (every caller): no answer moves. Measure: G2's presence family with stated contexts against an independent
  scalar reference loop, 0 differences, and the expected CHOICE derived from stated facts (Q); pcrec's (b)1 gate
  (answer identity against libpcre2 on the corpus, `make test-axes`, the flip population). Margin: zero.
- G3 (the owner's `flip-recovery-bar`, D212): no regime slower than today beyond noise, judged per regime by
  flipcand_design.md's frozen verdict rule (x1.044 floor). A losing regime goes to the owner before any narrowing.
- G2 [r251 U] (bench users of DFA-hosted lookbehinds, [FLIP-LOSSES] (b)): the kit's render keeps the census's
  recovery. Measure: on each (b)1 cell of a pattern whose LC census C-b1 STATED (its eight K3 representatives:
  `(?<=abc)z`, `(?<*abc)z`, `(?<=abc)x`, `(?<=aaa)b`, `(?<=aaaa)x`, `(?<=ab)x`, `(?<=a[bc])x`, `x(?<=ax)`), arm B's
  instructions:u ratio B/A is at most the census's B2 ratio for the same pattern and regime times x1.044 (flipcand's
  floor). The census reads x0.43-0.52 on the dense and LIT cells and x0.82-0.83 on rare (flipcen_report.md, "Per
  pattern B/A"). It is read as a goal reading, not a verdict. EXCLUDED, with reasons:
  - `(?<=ab)c+`: LC EMPTY (flipcen item 2: the wall of `c*` at -1). (b) does not serve it.
  - `(?<=ab)(?<=b)c`: not among C-b1's stated patterns.
  - flipspike's B numbers (48-57%): a seed fact (`pv[256]` from the prime/seed/next tables), a different mechanism from
    a stated context. They are not a target of this note.
- G4 (maintainers): one home per question. One per-offset statement (the host's), one accessor per entry kind plus
  one landmark accessor, one context-chain writer, one below-candidate bound helper, one CHOICE table asked once per
  site. The unwidened entry (472 of 860 census entries carry no context) keeps today's bytes exactly. Every PC2 site
  keeps today's bytes exactly (gate R). Measure: emit_sweep byte identity with no context stated, at every unit; the
  PC2 identity gate on G2's widened sites.

Non-goals: the proof half ([MATCH-KNOWN], D161 add. 16, parked); a check at presence-only entries, on the set rest, or
on ON_MISS sites (an UNLOCK, U-a); a context to the RIGHT of an entry; any SIMD-layer check (D210; U-c), including at
a run landmark whose FUNC carries a SIMD rung (PC2 there, rule P4); context mass in the landmark admission or in any
pick (U-b); any public flag bit (`flip-flag-budget`).

## Today (premise test and numbers)

PREMISE TEST 1 (rev 0's, HOLDS; re-run by r251's premise, slots and evidence lenses): the composer REFUSES all three
widened shapes in `kit_presence_check` (compose.c), and the public port `mf_pres_ports` refuses them through it:

    gcc-16 -O1 -std=gnu11 -Imemfn/include -o $SC/premise docs/dev/lanes/landctx_evidence/premise.c build/libpcrec.a && $SC/premise
    A control: member z, omin 0 (today)          kit_presence_check: ACCEPTED | mf_pres_ports rc=0
    B member z, omin -3                          ... `omin` is below the attempt start ... | rc=-1
    C member z widened: terms -3..0 'abcz'       ... a member presence span is ONE term (`pspans`, PR-5) | rc=-1
    D control: run 'done' start 0 (today)        kit_presence_check: ACCEPTED | mf_pres_ports rc=0
    E run widened: 'item done' start -5          ... the run presence span's positions are occurrence-relative (`start` 0) | rc=-1

PREMISE TEST 2 [r251 A(i), the brief's premise test] HOLDS: precheck.c `landmark()` renders the member landmark of
`(?<=abc)z` without calling `verify_chain`. Commands:

    build/pcrec --features all -p rx -o $SC/abcz.c --pattern '(?<=abc)z'
    grep -n "_mf[0-9]*_q\|subject\[cand\|__body" $SC/abcz.c
    129: size_t handoff_position = ({ const void *rx_mf1_q = subject_length > search_from ? memchr(subject + search_from, 122, ...
    171: landmark_position = ({ const void *rx_mf1_q = subject_length > scan_position ? memchr(subject + scan_position, 122, ...
    PCREC_MF_ROUTE_TRACE=1 $SC/trb/pcrec --features all -p rx -o $SC/abcz_t.c --pattern '(?<=abc)z' 2>$SC/abcz.trace >/dev/null
    grep -o "MFTRACE [A-Za-z_]* table=[a-z_]*" $SC/abcz.trace | sort | uniq -c
       3 END table=arms / 184 END table=fd / 3 SEL table=arms / 184 SEL table=fd   (no SEL table=fn; REACH lines aside)
    grep -E "chosen=precheck|run_part_terms" $SC/abcz.trace
    MFTRACE END table=arms art=1 site=1 phase=define chosen=precheck_assign_byte ...   (and phase=use; no run_part_terms)

The text is `landmark()`'s own `<prefix>_mf<H>_q` memchr expression, at entry and at re-entry. No `subject[cand` and no
`__body` FUNC appear in the artifact. The trace shows no `SEL table=fn` walk. `verify_chain`'s callers are ofsskip.c's
BODY renders (`pair_body`, `memchr_body`, `every_pos_body`) and, through `ofs_verify_chain`, vrun.c's two FUNC renders
(`grep -n 'verify_chain(' memfn/src/*.c`: ofsskip.c 227, 372, 402, 422; vrun.c 617, 647). Each takes an `fn_in`,
which only ofsskip.c's `fn_define` builds for a render, after its `table=fn` walk. So `verify_chain` is never reached.
No `run_part_terms` record exists either: `wf_parts_prepare` does not run, because the site states no window and no
derived run part.

THE SIMD FACT [r251 B]:

    PCREC_MF_ROUTE_TRACE=1 $SC/trb/pcrec --features all -p rx -fmemfn-simd=x86-64 -o $SC/v.c --pattern '(?<=foo)(?i)bar' 2>&1 >/dev/null | grep -E "run_part_terms|END table=fn"
    MFTRACE END table=fn ... phase=define chosen=fn-pair ...                     (the BODY slot)
    MFTRACE END table=fn ... phase=define chosen=vrun-w16 ... moved_from=vrun-w32 (the PREFIX slot: a SIMD rung)
    MFTRACE run_part_terms art=1 site=1 part=0 hint=0 terms=0:RUN:3
    grep RX_MEMFN_FORMS $SC/v.c  ->  #define RX_MEMFN_FORMS "vrun@w16"   (at default: "none")

`vrun_applies` admits only a part of ONE RUN term (vrun.c:233, `if (p->nterm != 1 || p->plan_hint != 0) return 0;`).
The same command on `(?<=item )done` reads `chosen=fn-memchr` and PREFIX `chosen=none` (FORMS "none"), so the SIMD rung
depends on the run, as r251 found for its `(?i)` form.

Other facts at T (each command run at the build tree):
- `MF_SITE_ABI 30` on main and the kit branch lane/memfn-r51 (`git show <b>:memfn/include/memfn.h | grep '#define
  MF_SITE_ABI'`); r251 checked 5 of 5 branches. `MF_MAX_BACK 8`, `MF_MAX_TERM 32`, `MF_CLASS_V 11` (`grep -n '#define
  MF_MAX_BACK\|#define MF_CLASS_V\|#define MF_MAX_TERM' memfn/include/memfn.h`).
- The artifact abi: 116 (`head -1 $SC/abcz.h`: "Generated by pcrec 0.2.0-beta (abi 116)").
- `MF_OPT_DENY` rows: 15 (`grep -c 'MF_OPT_DENY,' memfn/src/options.def`); registry.md §6¶8b's `memfn` section floor:
  16.
- The run's `start` bound: `start < -MF_MAX_BACK` is refused only by window_check.c `wf_check` (over `s->alts`, `grep -n
  'start. < -MF_MAX_BACK' memfn/src/window_check.c` -> :61). A pspans run meets only `pres_run_check`'s `start != 0`
  (compose.c). A member's offsets meet `pred_kinds`' `offset < -MF_MAX_BACK` (compose.c).
- Below-candidate bound writers today: generic.c `pred_test` (`cand >= d`, or `cand >= FL + d` under a floor),
  window_text.c `wf_lower` (the hoisted core bound's lower half, `C >= |clo|` or `C >= F + |clo|`), and window_text.c's
  three-way guard for a non-core position. pffind.c `pf_use_ok` holds a below-candidate FIND term to `floor` = `lo`'s
  text (`grep -n 'offset < 0\|>= %s + ' memfn/src/generic.c memfn/src/window_text.c memfn/src/pffind.c`).
- The census (flipcen_report.md C-b1): LC stated on 388 of 860 PRE entries. Lengths: 1: 145, 2: 123, 3: 66, 4: 22,
  5-8: 22, longer than 8: 10 (cut, 124 offsets lost to `MF_MAX_BACK`). Information bits EXACT 5,876, HULL 812 (`8 -
  ceil(log2 |S|)` per offset). 6 entries are all-256 (0 bits).

## The design

### The statement (unit LC-1a, the seam event, `MF_SITE_ABI` 31)

Facts pcrec states per presence entry, appended to today's rules (memfn.h `mf_pred`'s PRESENCE CLASS paragraph and THE
RUN paragraph are re-worded in the same change):
- MEMBER, widened: `nterm` = w + 1 (1 <= w <= MF_MAX_BACK). `term[0..w-1]` are the CONTEXT: `kind` MF_T_SET, `offset`
  -w + i (ascending, contiguous), `need` MF_OPTIONAL, a non-empty set, `table_ref` 0, `ppm_lo/ppm_hi` 0/MF_PPM_FULL.
  `term[w]` is the member's own term exactly as today (offset 0, one byte, its stated need). `omin` stays >= 0.
- RUN, widened: `alts[0].spans[0].start` = -w, `len` = w + L, `set[0..w-1]` the context, `set[w..w+L-1]` the run as
  today. `core` STATED, `core_lo` 0, `core_len` w + L. `verify` NO; `table_ref[j]` 0. `omin` keeps its meaning for
  position 0 (span index w).
- BOTH: `ctx_exact` (new, `uint8_t`, appended LAST): bit i set iff offset -(i + 1) is EXACT. `ctx_exact` must be 0 on
  every non-pspans predicate (`pres_pred_clear`, `pres_span0_clear` gain it).
- [r251 D] Refusals added, each a NEW check naming its field, each with a refusal witness in G2's refusal table:
  - a context position's EMPTY set (D187: the entry would never hold; a pcrec bug, never a filter);
  - a member context term that is not OPTIONAL, not one position, not ascending-contiguous to offset -1, or offers a
    table;
  - a widened run whose `start` is below `-MF_MAX_BACK` (NEW in `pres_run_check`: today nothing bounds a pspans run's
    `start` but `start != 0`, which LC-1a relaxes to `-MF_MAX_BACK <= start <= 0`);
  - `ctx_exact` bits at or above w (NEW, both kinds);
  - a widened run whose CORE does not cover the context.
  A member's `offset < -MF_MAX_BACK` is already refused by `pred_kinds` (kept, not new). A full (256) context position
  is LEGAL: it states only the bound c >= w.
- UNWIDENED entries are today's statement byte for byte (w = 0, `ctx_exact` 0). Every reader goes through the
  accessors below.

### The readers raised (unit LC-0, before the seam, byte-identical)

- `kit_pres_run_span` [r251 E(a)]: returns the run's OWN-positions view BY VALUE, an `mf_wspan` with `start` 0, `len`
  L, `core_lo` 0, `core_len` L, and `set`/`table_ref` advanced by w. No arena, no signature change beyond the return
  type. The 4 callers change `->` to `.`, and the accessor is asked per define and per `mf_ask` at no allocation.
- `kit_pres_member_term(p)`: a member's term at offset 0 (`term[nterm - 1]`). It is the only reader of a member's own
  byte. The 10 reads go through it.
- `kit_pres_ctx(s, i, out)`: entry i's context as a by-value view `kit_ctx { unsigned w; uint8_t exact; const uint8_t
  *set[MF_MAX_BACK]; }`, `set[0]` at offset -w. It is the ONE reader of a context, for both spellings (a member's
  terms 0..w-1, the run's span indexes 0..w-1). w is 0 on every entry before LC-1a.
- [r251 A(v)] `kit_pres_landmark(s, cls)`: the ONE accessor answering "which pspans entry is this site's landmark", or
  -1. Rule, read off the class the presence decision wrote (`cls->pres[]`, finder.c `fd_pres`), never re-derived:
  - where `preds[ret_pred]` is the FUNC part, the run entry (`kit_pres_run(s)`), which pcrec makes the landmark
    exactly when the run is tested (emit_dfa.c: `if (handoff) s->ret_pred = np` on the run part);
  - where `ret_pred` is 0 and `preds[0]` is a byte part, the HEAD: the non-run entry with `cls->pres[i].verify` and
    `cls->pres[i].order == 0`. That is the entry P3's `set_pick` chose when no run is tested (finder.c's head rule),
    and pcrec wrote `preds[0]` from its byte (`req_pres_head`, `if (handoff && !nrun) s->ret_pred = np`);
  - else -1 (ON_MISS, no `ret_pred`, no pspans).
  `pres_layout_check` reads it for its `head` (its inline loop over `c->pres[i].order == 0` becomes the call; same
  answer, so byte-identical), so the part<->entry map has one home. finder.c's head loop is the WRITER of that order
  and stays. pcrec's `req_pres_head` is pcrec's own mirror (its layout), named in "Notes to main".
- `kit_back_bound(kb, cand, d, fl)` [r251 F]: the kit's one spelling of "a CORE read d below the candidate holds only
  if the candidate is at least d (above the floor)". It writes `cand >= d`, or `cand >= FL + d` when a floor text is
  given. generic.c `pred_test`'s negative-offset branch becomes its call (byte-identical).
- `set_at(o, subj, cand, d, set)`: verify_chain's per-position SET spelling, extracted (byte-identical for d >= 0,
  which is all `verify_chain` sees). A negative d spells `subj[cand - |d|]`.
- What the kit derives (never stated): w, each position's information bits, the check order and form.

### The landmark, the order and the decision [r251 A, B]

THE SHAPE, in three lines:
1. The context stays in the landmark ENTRY. The kit maps `ret_pred` to that entry through `kit_pres_landmark` and
   reads its context through `kit_pres_ctx`. `preds[0]`, the derived run part and every rendered term are never
   widened.
2. `pc` is asked ONCE per site at define, at the first point where its last input is fixed: after the render row, and
   for a FUNC after its BODY and PREFIX walks. Its outcome is recorded on the site record, and the renders read only
   that record.
3. The ONE context-chain writer, `kit_ctx_chain`, takes the subject and candidate spellings as parameters. It is
   called by `landmark()` (part 0 only) and by `verify_chain`'s tail (the FUNC's scalar BODY rows only).

THE EVALUATION ORDER at `mf_define` (compose.c `define_sel`, today's order, unchanged up to step 4):
1. `window_route` -> `wf_parts_prepare` writes the derived run part's terms from the OWN-positions view. No context is
   written; `run_part_terms` emits the same `MFTRACE run_part_terms` record as today.
2. `site_check`, then `select_arm` picks the RENDER ROW. It reads `preds` only, which carry no context, so the gate's
   classes (NONNEG, never CL_BACK) and every row's predicate answer exactly as today. This removes r251's circularity:
   the row is picked on facts the context cannot change.
3. `kit_class`, `fd_pres` (the presence links; firewall: no context), `pres_layout_check` (through
   `kit_pres_landmark`).
4. `row->define` (compose.c `row->define(art, h, def, file_scope)`):
   - the MEMBER landmark: precheck.c `precheck_define` asks `pc` where `byte_landmark(s)` holds (the row is
     `precheck_assign_byte`; part 0 only);
   - the RUN landmark: ofsskip.c `fn_define`, for the FUNC part that `ret_pred` names on a site with a landmark entry,
     asks `pc` after `fn_select(..., FN_BODY)` and `fn_select(..., FN_PREFIX)`/`fn_rungs` and BEFORE `body->render`.
     It sets `fn_in.ctx` to the context view iff PC1.
5. NEW, after `row->define`: `kit_pc_close(art, h)` asks `pc` for a landmark not yet decided (the render row is not a
   landmark row: `generic`, the ON_MISS `precheck`, a window-family plan), with that row as the render. It writes one
   PCTX record per entry with w >= 1: the landmark's decision, and PC2 `role=lead|rest|presence|test` for every other
   entry.

THE RULES of `pc` (a first-match table in the kit's standard shape, its input `pc_in` = {site, landmark entry, its
`kit_ctx`, the art's denies, the render row id, the FUNC's BODY row id and rung count, or none}):
- P1 (stated): PC1 needs a landmark entry (`kit_pres_landmark` >= 0) with w >= 1.
- P2 (deny): PC1 needs `--memfn=no-pres-ctx` absent.
- P3 (render) [r251 A, the widened admission restricted to part 0]: PC1 needs the render row to be
  `precheck_assign_byte`, whose kept part is part 0 (`byte_landmark`: `ret_pred == 0`, a byte part), or
  `precheck_assign`, whose kept part is the FUNC part. Under `--memfn=no-precheck-assign-byte` the member site goes to
  `generic`, which renders `preds` only: P3 fails, PC2, and PCTX says `render=generic why=render`. That is now TRUE by
  construction: rev 0's `generic`-renders-negative-terms contradiction cannot arise, because no negative term is ever
  in `preds`.
- P4 (body and rungs) [r251 B]: at a run landmark, PC1 needs the BODY row to be one of `fn-memchr`, `fn-pair`,
  `fn-every-pos` (scalar) AND the PREFIX walk to have chosen no rung. Where the FUNC carries a SIMD rung (vrun-w16/w32,
  or the lever-only mfind-w16/w32), or its BODY is `fn-mfind`, the site is PC2 at EVERY level. The scalar body checks
  nothing either, so every level's helper and the body return the same candidate (one function, one answer per
  level). PCTX says `why=rung` or `why=body`.
- PC1 holds iff P1-P4 hold; PC2 always holds. Each row carries its gate contract. PC1's `uses` is the hooks its
  render reads (`s`, `n`, `lo`, `result` for the member; none beyond the FUNC's for the run). Its `serves` holds
  `[FLD_floor] = 0` (a stated floor is declined): PC1's reads go below `pos` down to 0, which is right only where the
  host states no floor (§14.7 default). pcrec states none at OFS/PRE (rev 0's premise, held by r251).
- PCTX's `checked` mask is all w bits under PC1 and 0 under PC2, read off the recorded decision that the renders
  themselves read. So PCTX cannot say "checked" for a text that does not check, except through a defect the
  `pctx-trace-lies` plant targets.

THE RECORD: under PC1 the define copies the `kit_ctx` (w <= 8 sets of 32 bytes) into the site record (`site_rec.pc`,
one arena allocation per PC1 site at define, never per ask). `precheck_use` and `fn_define` read only that copy, never
host storage at use.

`mf_ask` does not ask `pc` [r251 A(iv)]: its last input (the FUNC's rungs) is fixed only inside the define, and nothing
of the decision crosses up (`MF_CLASS_V` stays 11). The trace build's §4.5 re-ask compares classes, which `pc` does not
touch.

### The ASSIGN semantics and the read bound

Let E be the landmark entry (`kit_pres_landmark`), c its candidate (its position 0), w its context length, S_-d its
set at offset -d, and `cfloor` today's candidate floor (`lo` for a member; `kit_run_floor`'s `max(0, lo + omin)` for
the run). Under PC1 the ASSIGNed result is the least c with `cfloor <= c < n` at which E's own positions hold as today
AND c >= w AND s[c - d] is in S_-d for every d in 1..w. No such c is a MISS (NOMATCH), as today. Under PC2 it is today's
result. This is §14.5's RETURN/ASSIGN rule with the context terms OPTIONAL. A form that tests a SUBSET of the positions
is also sound (a superset of candidates), but the first form tests all w, and gate S(a) holds it to all w.

Reads, at a hit c (c < n, the find's own invariant):
1. Above: every context read is s[c - d] with d >= 1, so below c < n.
2. Below 0: the chain tests `c >= w` FIRST (size_t, no wrap). If it fails, the hit is rejected and the find resumes at
   c + 1. If it holds, c - d >= c - w >= 0 for every d.
3. Between 0 and `lo`: legal (R-55: "Reads at or above 0 but below the attempt's `lo` are legal"). The PRE site states
   no `floor`, so the kit's lower read limit is §14.7's default "0", and PC1's contract declines a stated floor. r251's
   sound lens confirmed these reads are REQUIRED ("floor = `lo`" splice: 3 diffs, min witness "abcz" START 3).
4. `omin` bounds the candidate (offsets >= 0), never a context read: `kit_run_floor` is applied to c, and c - d may lie
   below it.
5. Re-entry: pcrec calls the same site with `lo` = `scan_position`; the same rules hold with that `lo`.
Who owns what: the kit owns returning exactly that c. Why skipping a context-failing hit is sound for pcrec's DFA
handoff and re-entry is pcrec's obligation (flipcand H2; T-WIN, T-RESTART).

THE BOUND'S HOMES [r251 F]: "a CORE read d below the candidate fails when c < d (or c < floor + d)" is ONE rule
(memfn.h THE CORE RULE; §14.7), spelled today by generic.c `pred_test` (per term) and window_text.c `wf_lower` (the
hoisted lower half for a core stretch). The context chain's `c >= w` is `wf_lower`'s form: one compare, valid because
the stretch is contiguous core. It is NOT a third spelling: it calls `kit_back_bound`, the helper LC-0 extracts from
`pred_test`. Moving `wf_lower` onto the same helper would make it one writer. window_text.c is outside both
architecture notes' site maps, so that move is Q-7, not this note's.

Why the presence check reads below `lo` while a context-stop FIND may not: there are not two readings of §14.7. The
rule is "reads are bounded by the STATED floor, else by 0", and the two sites differ in what the host states.
pffind.c's FIND row is held to `floor` = `lo`'s text, because pcrec states that floor at the FIND sites it routes
there (`pf_use_ok`: "a term below the candidate needs `floor` to be lo's text"). The PRE site states none, so 0
applies. If pcrec ever stated a floor at PRE, PC1's contract would decline it (PC2), never read below it.

### The CHOICE table `pc`, its deny, its firewall, its homes

- A first-match table walked by `kit_walk` (as finder.c's and ofsskip.c's are), rows PC1 `ctx-check` and PC2
  `ctx-skip`, rules P1-P4 above, asked once per site with a landmark at define (never by `mf_ask`). Home: presence.c
  (a site in flipcand_arch's branch-B map, beside the accessors).
- THE DENY: `--memfn=no-pres-ctx` (PROPOSED name), an `MF_OPT_DENY`, `MF_B_ANY`, `MF_L_SCALAR` row in memfn/src/
  options.def, in the SAME commit as the render (D147 add. 9, D144 item 4); denied, P2 fails. Caller-facing under
  D195's rule: the check can be slower on real input, since hits whose contexts mostly hold pay it. The census control
  `(?<=foo)(?i)bar` read x1.014-1.017 on its chunk cells, under the floor. No pcrec flag bit (`flip-flag-budget`; Q-4).
- THE FIREWALL (one axis, G4): no context position enters P2, P3, P4 (finder), the run decision, the landmark
  admission, the FD links, `mf_class.run`, `proof[]`/`proven0`/`proven_prev`, `pres_proof`, or any rendered part's
  terms. The context changes WHICH HIT the landmark keeps, nothing else. A G2 control holds it: `mf_ask`'s class and
  `mf_pres_ports`' picks are identical with and without a stated context, exact or hull marks either way.
- WHY NOT AN FD SLOT [r251 G / SLOTS-6]: finder.c's `fd_pres` (slot FD_PRES, rows P0/P2/P3/P4/P9) is the incumbent
  per-presence-span table. Its decisions are PROVEN presence links on the OFF layer ("a presence link is a PROVEN fact",
  finder.c's PRES header). They enter `mf_class` and cross up to pcrec's layout, and `mf_ask` walks them quietly. A
  context check is a FILTER: it is proven nothing, must cross up nothing (the firewall), and has an input (the FUNC's
  rungs) fixed only inside the define. A slot of `fd_table` would put the filter on the proof path the firewall keeps
  it off, and make `mf_ask` answer a question it cannot answer.
- WHY A PCTX RECORD [r251 G / SLOTS-7]: FD slot=PRES is printed inside `fd_pres` (define step 3), before `pc`'s inputs
  exist (step 4). Appending `pc`'s columns would need the FD record written later, or twice. PCTX is written once, at
  the define's close. It carries only facts FD does not (w, exact, bits, row, checked, render, body, rungs, why), and
  joins FD slot=PRES on (art, site, pred=entry).
- PCTX's format (trace_format.md gains it at LC-1a, PC2 only; LC-1b adds PC1):
  `MFTRACE PCTX art=A site=H entry=I kind=member|run role=landmark|lead|rest|presence|test w=W exact=E bits=B
  pbits=b1,..,bw row=PC1|PC2 checked=MASK render=ROW body=ROW|- rungs=N why=-|deny|render|body|rung|role`.
- INFORMATION BITS [r251 V], one definition, the census's: a position's bits are `8 - ceil(log2 |S|)` (one member 8, a
  2^k cube 8 - k, all-256 0). `pbits` lists them per position, `bits` is their SUM. The sum overcounts correlated
  positions (`(?<=aa)`), and it is a uniform-prior measure, not a pass mass. It is printed, and read by no decision
  (no narrowing form is proposed, W).

### The render at the scalar layer (unit LC-1b)

ONE writer of the context check: `kit_ctx_chain(o, subj, cand, ctx)` (ofsskip.c, beside `verify_chain`). It writes
`kit_back_bound(cand, w)` then, for d = w..1 (ascending offset, the pattern's own order), `&& set_at(subj, cand, -d,
S_-d)`. It is called from exactly two places:
- MEMBER LANDMARK (precheck.c `landmark()`, part 0 only, reached only where `byte_landmark` holds). Under PC1 (the site
  record says so) the kept `memchr` becomes a loop; under PC2 the text is today's, byte for byte. The admission
  predicates (`single_byte`, `byte_landmark`, `precheck_parts`) do not change: `preds[0]` is still one byte. Shape for
  `(?<=abc)z` at entry (illustrative; the exact spelling is the build's, with the `<prefix>_mf<H>_*` names
  `landmark()` already uses):

        size_t handoff_position = ({ size_t rx_mf1_c = search_from; for (;;) {
            const void *rx_mf1_q = subject_length > rx_mf1_c ? memchr(subject + rx_mf1_c, 122, subject_length - rx_mf1_c) : NULL;
            if (!rx_mf1_q) { rx_mf1_c = subject_length; break; }
            rx_mf1_c = (size_t)((const unsigned char *)rx_mf1_q - (const unsigned char *)subject);
            if (rx_mf1_c >= 3 && subject[rx_mf1_c - 3] == 97 && subject[rx_mf1_c - 2] == 98 && subject[rx_mf1_c - 1] == 99) break;
            rx_mf1_c++; } rx_mf1_c; });

  The re-entry use (`landmark_position`, from `scan_position`) is the same text with its hooks. `gate()` (part 0 not
  kept) and `set_rest()` (the rest's loop) never call the writer: a context on a non-landmark entry is PC2 (`role=`).
- RUN LANDMARK (the derived run part's FUNC, ofsskip.c). `run_part_terms` is UNCHANGED: it writes the run's own terms
  from the own-positions view, so the part `vrun_applies`, `ofs_fn_applies`, `run_part` and `run_comment` read is
  today's part [r251 B, C, E(b)]. Under PC1 (`fn_in.ctx` set, P4 held: a scalar BODY row and no rung),
  `verify_chain` appends `&& (kit_ctx_chain(subject, cand, ctx))` after its own chain. The BODY row's scan, upper
  guard (`maxk`, `max_reach`: context offsets are not terms) and table parameters (context positions carry no table)
  are unchanged.
- THE SIMD LAYER [r251 B]: "keep the context out of the part vrun admits" is the decision. The derived part never
  carries it, so `vrun_applies` admits exactly the sites it admits today, and `RX_MEMFN_FORMS` does not move at
  `-fmemfn-simd`. The cost is stated: a run landmark whose FUNC carries a SIMD rung checks no context at any level (P4,
  PC2 `why=rung`). `(?<=foo)(?i)bar` at `-fmemfn-simd=x86-64` is such a site; at the default it is PC1. A SIMD-layer
  check is U-c. The layer report (evidence table) reports these sites. The lever-only mfind rows render through
  `ofs_verify_chain`, which never sees a context, because `fn_in.ctx` is NULL wherever a rung exists. A define-time
  assertion (`fn_in.ctx` implies a scalar BODY row and zero rungs, a `kit_fail`) makes the rule a checked fact, and
  plant `pctx-rung-checked` targets it.
- Not rendered in this request (PC2 by construction, each with its PCTX `why`): a non-landmark entry's context, ON_MISS
  sites, the generic row, a window-family plan, any FUNC with a SIMD rung or a non-scalar BODY.
- TEXT FACTS [r251 C]: no new comment line and no comment byte moves. `run_comment` reads the unchanged part, so its
  branch and text are today's. `landmark()` writes no comment; pcrec's `[OPT-REQBYTE]` note before it is pcrec's
  text. Both comments stay TRUE under PC1. A run occurrence whose context fails is a position where no match's run
  begins, so "the first position at which the run ... may begin" still describes the return. The member note says
  only that every match contains the byte. They do not mention the check; that is a completeness gap, not a false
  sentence. Rewording either one is scaffolding, so an `abi` step: the kit's comment at a later unit, pcrec's note at
  its unit 4 if pcrec chooses, owned there. No new file-scope declaration (the loop's names live in the statement
  expression, as `_q` does today). No new libc call (`memchr` is already listed). So `RX_MEMFN_LIBC` and
  `RX_MEMFN_FORMS` (match_api.md §6.3.10¶4) do not move.

### The per-regime evidence plan (D186; scalar the bar, D210; `flip-recovery-bar`, D212)

| evidence | arms | cells | metric | judged by |
|---|---|---|---|---|
| census C-b1 (DONE, flipcen) | today vs hand-edit of the SAME PREDICATE (one `rx_lc_ok` helper, `c >= W`, a table per offset, search from c + 1; not the kit's instruction mix) [r251 X] | 14 patterns x rare, dense, LIT, random, 512-byte chunks, one run per cell | instructions:u | go/no-go: PASS every regime, 0 LOSE (B1 and B2) |
| kit card `pc` (LC-1b, before unit 4) [r251 T] | the kit's render with PC1 vs `no-pres-ctx` on G2-stated synthetic sites | entry kind (member loop, run FUNC body) x w {1, 2, 4, 8} x per-position bits {0 (all-256), low (a 2^7 cube), high (one member)} x HOLD RATE {0, 25, 50, 75, 90, 100 %} at the dense regime's landmark spacing | instructions:u ONLY (a fourth cell kind, "kit card": deterministic, never judged) | INFORMATION ONLY: no verdict, no LOSE rule, never narrows anything; reported to main WITH (b)1's verdict (and so to the owner at any V2) |
| (b)1 verdict (pcrec unit 4) | main at unit 4 vs B1 (LC stated, PC1 renders) | flipcand's population (instructions:u) and representatives (cycles:u), five regimes | flipcand's frozen rule | V2 (any LOSE/UNDECIDED) goes to the OWNER before any narrowing; V3 lands; V4 runs (b)1+(b)2 jointly |
| layer report | scalar vs `-fmemfn-simd` | the same, plus the count of run landmarks PC2 by rule P4 (`why=rung`), from PCTX | as above | never a verdict (D210) |

THE CARD'S COLUMNS [r251 T, I], per cell:
- `dins_hit`: (PC1 - PC2 instructions) / landmark hits;
- `dins_check`: the same / hits whose bound held and whose chain ran;
- `reject_rate`: rejected / hits, counted by G2's reference loop over the cell's subject;
- `breakeven`: `dins_hit / reject_rate`, the consumer cost a rejected hit must save for PC1 to pay.
A synthetic site has no consumer, so the card states that break-even rather than a sign. (b)1 supplies the real
consumer, the DFA restart. The 100 % column (no rejection, break-even infinite) is the pure-cost bound rev 0 called
ALL-HOLD. It is now one hold-rate cell among six and is reported like the rest. The 0-bit cells cover the census's 6
all-256 entries (hold 100 % by construction where c >= w).

The five regimes are flipcand's: rare (200 KB), dense (it flatters: its generator strips the lookbehind letters), LIT
(the fair K3 reading), random-like, and 512-byte chunks. What would flip the row: hits whose contexts mostly hold, at
a landmark dense in the subject. If (b)1 shows that as a LOSE, the owner sees it, with the card's break-even table,
before anything narrows (D212).

### What moves bytes, abi and spec (Q36, D207, D80)

- LC-0: nothing (byte identity; emit_sweep both bases).
- LC-1a: no emitted byte (nothing states a context until pcrec's unit 4; with nothing stated, PC2 everywhere). It is a
  kit SEAM event (`MF_SITE_ABI` 31; the number's readers found by grep in that change, D94; pcrec's site builders
  zero-initialize the new field, so pcrec needs only the rebuild in the same commit). NOT a pcrec `abi` event (D207).
- LC-1b: program bytes move only where a context is stated and PC1 holds: not on the corpus before unit 4. At unit 4
  the landmark sites' program bytes move: a D207 (B) re-pin at the SAME `abi` (116 at T), with pcrec's (b)1 commit.
  No comment or declaration moves (TEXT FACTS), so no `abi` step. The `-fcomments` artifacts move only by the same
  program bytes.
- THE SPEC HUNKS [r251 K] (D80; owned by pcrec's unit 4, the change where the caller-observable fact is first stated;
  the kit writes the kit-side wording, main lands it with unit 4's commit):
  - match_api.md §6.3.7¶11: the "LEAST CANDIDATE" sentence ("no occurrence of the landmark has its position 0 in
    `[max(0, startpos + min(0, K)), c)`") becomes false under PC1, because a context-failing occurrence lies in `[lo,
    c)`. Example: `(?<=abc)z` on "xz..abcz" returns c = 7 under PC1, today c = 1. It is re-worded to the least
    occurrence WHOSE STATED CONTEXT HOLDS, where the kit checks one (`--memfn=no-pres-ctx` restores today's sentence).
  - registry.md §6¶8a: the `precheck-assign-byte` row ("one `memchr` behind the empty test finds it") gains "or a
    memchr loop testing the landmark's stated context" (unit 4, where the loop first renders). The NEW `pres-ctx` row
    joins the table and the prose class list (layer `scalar`, budget `any`).
  - registry.md §6¶8b: the `memfn` section floor 16 -> 17 (§6¶8: "raised in every change that adds a kit row").
  - WHO, row by row: the `pres-ctx` row's entry in §6¶8a and the ¶8b floor are the KIT-SIDE hunks (the ruling's "the
    kit writes the kit-side ones"), and they land in LC-1b's commit, because LC-1b is the change that adds the row and
    makes `--memfn=no-pres-ctx` an accepted option. Every hunk that describes the context CHECK's effect (§6.3.7¶11,
    §6¶8a's `precheck-assign-byte` wording, §2.43¶3c) is unit 4's, where pcrec first states a context and the effect
    first exists.
  - tuning.md §2.43¶3c: the same one-memchr sentence as §6¶8a, re-worded the same way, and the new scalar row named
    beside `no-precheck-assign-byte`.
  - docs/spec/cli.md §1.16 has NO row list ("the rows are the `memfn` section of `--list-axes`"), so no cli.md hunk.
    Rev 0's cli.md hunk is DROPPED.
  - integration.md §14 (the kit's contract): the presence paragraphs gain the widened entry at LC-1a and the `pc`
    decision at LC-1b. The seam is internal.

### The enumerating checks the deny row meets [r251 L]

Each is a gate line at the unit named. A missed one goes red there (or, for (c), silently).
- (a) tests/axes/memfn_arm.py: `--list-axes`' memfn rows must equal MEMFN_CLASS's keys. LC-1b adds (`pres-ctx`,
  `default`) and (`pres-ctx`, `simd`) as ASSERT_ZERO (nothing is stated before unit 4). pcrec's unit-4 commit
  re-classes both as DIFFER, with a measured floor and a named witness (main's unit-4 row).
- (b) tests/ci/cloud_axes_shards.tsv: the row's two axes jobs sit in exactly one shard. LC-1b runs `make
  cloud-reweight KIND=axes` and `bash tests/ci/cloud_population.sh` in its commit.
- (c) registry.md §6¶8b floor 16 -> 17, plus §6¶8a's table and prose class list, in LC-1b's commit.
  axes_registry_check.sh only checks rows >= floor, so the check cannot see a missed raise. The LC-1b brief carries it
  as a rule.
- (d) tests/memfn/rows.tsv + row_floors.tsv (rows_check.py): the `pc` table joins the trace's exit REACH walk (the
  walked tables named in rows_check.py), PC1/PC2 listed with reason `pending-site:` at LC-1b and `pcrec` from unit 4.

### G2 tests and sabotage rows (ids at the go)

THE ORACLE (independent control): a scalar byte loop in G2's DRIVER, written from the ASSIGN rule above over the
site's STATED facts as the generator drew them (its sets, w, `lo`, `omin`). It reads none of the kit's derived terms,
ranks, text or trace records (learnings §3). The kit's `mf_ref_*` reference functions are not used (they share the
kit's source).

THE EXPECTED CHOICE [r251 Q]: the driver derives PC1/PC2 per site from STATED facts alone, never from PCTX:
- the landmark entry from its OWN layout of `preds` (the entry whose byte it wrote into `preds[0]` when `ret_pred` is
  that byte part, the run entry when `ret_pred` is the run part);
- w >= 1 on that entry;
- the deny set it passed;
- render admitted at the scalar layer (ASSIGN handoff, `precheck-assign-byte` not denied for a member landmark).
The oracle answers with that expected reading, and the kit's ANSWER is held to it in EVERY pass, traced or not.
Subjects are drawn so that each site's first landmark occurrence has a FAILING context and a later one holds, so the
PC1 and PC2 answers differ and an untraced pass sees a wrong choice. The trace pass additionally holds PCTX's `row`
and `checked` to the expected choice. At a SIMD level the expected choice of a run landmark is not derived (the
rung's admission is the kit's). There G2 holds that every level's answer equals the scalar body's, which rule P4 makes
the PC2 reading.

THE PC2 IDENTITY GATE [r251 R]: for every G2-generated site, the emitted site text under each PC2 cause equals,
byte for byte, the same site emitted with the context REMOVED (w = 0), member and run landmarks both. The PC2 causes:
`no-pres-ctx`, the generic row by `no-precheck-assign-byte`, a SIMD rung, a non-landmark entry's context. The text
compared is the define's file-scope text and every use's text. This is what arm A of the card and of (b)1 rests on
("denied = today's bytes"). emit_sweep cannot see it, because the corpus states no context.

THE GENERATED SPACE (G2's presence family, g2_pres_gen.c, extended) [r251 S]:
- entry kind (member, run) x w (1..8) x per-position set shape (one member, a two-member cube, a wide set, all-256) x
  mark (exact, hull; must move no byte) x `omin` (0, negative run);
- EVERY entry widened, with DISTINCT contexts, and sites whose landmark is NOT entry 0 (a set pick on a later member);
- run sites whose decision scans at run offset k >= 1;
- per-position SINGLE-FAILURE subjects: for each w and each d in 1..w, a first hit whose context fails at -d alone
  (w x w cells);
- hits at c < w; hits whose context lies below `lo`; re-entry sites with `lo` = c - 1; runs with `omin` < 0 whose
  context lies below `lo + omin` but at or above 0; all-hold and none-hold runs.
THE LAYOUTS (existing, g2_pres_run.c, reused, never re-invented [r251 X / EVIDENCE-8]): U (guard page at s + n), L
(subject at a page start, guard page below) and A (ASan build: the bytes below the subject poisoned). Each row names
its layout below. THE POPULATION is counted by the driver's own reach counters per cell of that product (K35), with
floors.

SABOTAGE ROWS (each with its witness, its detector and its layout; reach checked, [MECH-REACH]):
- `pctx-no-bound`: the `c >= w` compare dropped (in `kit_ctx_chain`, so both renders). Witness: a hit at c < w.
  Detector: G2, a fault in L, an ASan report in A.
- `pctx-bound-member-only` / `pctx-bound-run-only` [S(e)]: the compare dropped at one call site of the writer only.
  Witness: a hit at c < w on a member landmark / a run landmark. Detector: G2, L and A.
- `pctx-off-by-one`: the chain reads s[c - d + 1]. Witness: an exact context of distinct bytes. Detector: G2's oracle,
  layout U.
- `pctx-chain-short` [S(a)]: the chain tests d in 1..w-1 (omits -w). Witness: the single-failure subject at d = w.
  Detector: G2's oracle, U.
- `pctx-skip-inner` [S(a)]: the chain omits -1. Witness: the single-failure subject at d = 1. Detector: G2's oracle, U.
- `pctx-origin-scan` [S(b)]: the chain is taken relative to the scan hit rather than `cand`. Witness: a run whose scan
  sits at run offset k >= 1, with distinct context bytes. Detector: G2's oracle, U.
- `pctx-floor-lo`: context reads bounded by `lo`. Witness: a member re-entry with `lo` = c - 1. Detector: G2's oracle
  (a hit the oracle keeps is missed), U.
- `pctx-floor-run` [S(c)]: context reads bounded by the run's floor `lo + omin`. Witness: a run with `omin` < 0 whose
  context lies below `lo + omin`. Detector: G2's oracle, U.
- `pctx-wrong-entry` [S(d)]: `kit_pres_landmark` answers entry 0 rather than the head. Witness: distinct contexts, the
  landmark not at index 0. Detector: G2's oracle, U.
- `pctx-rest-leak` [S(d)]: the rest loop (`set_rest`) is handed a context. Witness: a rest member whose context fails
  everywhere while the landmark's holds. Detector: G2's oracle (a NOMATCH the oracle does not give) and the PC2
  identity gate.
- `pctx-pick-leak`: `kit_pres_member_term` returns `term[0]`. Witness: a widened member whose outermost context byte
  differs from its own. Detector: the firewall control (P3's pick moves) and G2.
- `pctx-run-view`: `kit_pres_run_span` returns the widened span. Witness: a widened run. Detector: the firewall control
  (`mf_class.run`'s scan moves).
- `pctx-trace-lies`: PCTX says `checked` while the text skips. Detector: G2's expected-choice answer (the untraced
  pass) and the trace pass's PCTX compare.
- `pctx-deny-ignored` [Q]: PC1 under `no-pres-ctx`. Witness: any widened landmark site with the deny. Detector: G2's
  expected choice (answer) and the PC2 identity gate.
- `pctx-never-pc1` [Q]: the table always answers PC2. Witness: any widened landmark site. Detector: G2's expected
  choice (answer).
- `pctx-loop-under-deny` [R]: the member landmark renders the loop form (with an empty or a true chain) under PC2.
  Witness: a widened member under `no-pres-ctx`. Detector: the PC2 identity gate (the answer may hold).
- `pctx-rung-checked` [B]: `fn_in.ctx` set while a rung exists. Witness: a vrun-shaped widened run at a SIMD level.
  Detector: the define-time assertion, and G2's per-level answer identity.
- A refusal witness per new refusal (the table of refusals, as `kit_presence_check`'s are pinned today).

### Units, in order, with their triggers

| unit | owner | what | gate | trigger |
|---|---|---|---|---|
| LC-0 | kit | the accessors (`kit_pres_member_term`, by-value `kit_pres_run_span`, `kit_pres_ctx`, `kit_pres_landmark`), `kit_back_bound`, `set_at`; every reader in (3) through them | byte identity (emit_sweep both bases), G2 green | met (R-55) |
| LC-1a | kit (+ pcrec rebuild) | the seam: the widened entry's rules, `ctx_exact`, the refusals, PCTX record (PC2 only) | byte identity; G2 refusal table; `MF_SITE_ABI` readers by grep | after LC-0 |
| LC-1b | kit | the `pc` table and its order, `kit_ctx_chain` and both renders, `no-pres-ctx`, the firewall control, the PC2 identity gate, G2 space and sabotage rows, the kit card, checks (a)-(d) | byte identity on the corpus (nothing stated yet); G2; the identity gate; kit card reported; the abi rewording (M) landed before or with it | after LC-1a |
| unit 4 | pcrec (main) | LC stated (with the lookbehind-descriptions fact), MFPRES append, the spec hunks (K), the memfn_arm re-class (L(a)), the trace readers (J) | flipcand's (b)1 verdict; (B) re-pin | after LC-1b |
| LC-2 | kit | a WORD form of the chain (one masked load of the w bytes where every position is one member or a cube; runcmp.c's spelling) or a rarest-first order: a UNIT change | D186 kind 1 per regime | [r251 I] a (b)1 LOSE/UNDECIDED cell (after the owner's discussion, D212) whose kit-card `dins_check` at that cell's (kind, w, bits) exceeds the cell's per-rejected-hit saving, where the saving is (arm A - arm B instructions:u) / rejected hits and the rejected hits come from G2's reference loop run in count mode over the cell's subject with the facts MFPRES's unit-4 `ctx_*` columns state. Producer: the kit, at that V2 |
| U-a | kit | a context on presence-only entries, the set rest, and ON_MISS sites | D186 per regime | [r251 I] the census of ON_MISS PRE sites with LC stated, counting false "present" answers a context would have refused. Run by the unit-4 lane with flipcen's census instrument plus a handoff column, and reported with (b)1 |
| U-b | kit | context mass in the landmark admission (the FIFTH) | its own one-axis arm | [r251 I] the count, over (b)1's population, of sites whose PRE admission DECLINED (`<PREFIX>_REQ_WHY` not an admission, match_api.md §6.3.7¶8) while MFPRES's unit-4 `ctx_w` is >= 1 on an entry, joined per pattern with the cell's verdict. Produced by the unit-4 lane's population run. Fires on one such site in a LOSE/UNDECIDED cell |
| U-c | kit | a SIMD-layer check (D147), including run landmarks with a rung (P4) | reported vs scalar only | the owner's end-stage SIMD lever (D210); the layer report's `why=rung` count is its population |

LC-0 to LC-1b may land before or after R-54's M2.1 delegation: they are independent (R-55's own priority line).

### Notes to main (pcrec's side, unit 4) [r251 J]

- MFPRES's `runlen` reads `alts[0].spans[0].len` (memfn_sites.c), so a widened run would print w + L in the existing
  column, which C10's presence fixtures (tests/memfn/c10_presence.tsv) pin. Proposed: `runlen` stays L (own
  positions), with `ctx_w` beside it in unit 4's append.
- MFWSTMT (memfn_sites.c `stmt_record`, `part<I>` lines) prints every pspans part's `start`/`len`/sets, read by the
  cover-cap sweep's mover prediction. Proposed: print own positions, with the context flagged (`ctx=W`), so the
  prediction's reader is unchanged.
- pcrec's `req_pres_head` mirrors the kit's `kit_pres_landmark` rule on the class (head = verified, order 0, not the
  run). It is pcrec's layout writer and stays pcrec's. A disagreement is caught by `pres_layout_check` at define, as
  today.
- `req_pres_byte` (pcrec's LANDED accessor) is the one pcrec site that becomes `term[w]` at unit 4.

### Owed: the abi-wording rewording [r251 M]

Q-5 is withdrawn as a question. D207's Consequences already hand the memfn files to the kit to reword ("The memfn
files are the kit session's to reword"). It is an OWED text change, landed before or with LC-1b (the unit that adds
the deny row), because the kit manager's skill is the brief an LC-1b build lane runs under, and today it directs an
abi bump this design rules out. Sites, found by `grep -rn -i 'abi event\|abi bump\|pcrec.s abi' memfn/CLAUDE.md
memfn/NOTES.md .claude/skills/pcrec-memfn-manager/SKILL.md` at T:
- memfn/CLAUDE.md:9 ("A kit byte move is a pcrec abi event in the SAME commit (Q36) ...");
- memfn/NOTES.md:55 (same rule), :73 (data regeneration "is a pcrec abi event"), :154 ("where it moves a pcrec byte —
  is a pcrec abi event");
- .claude/skills/pcrec-memfn-manager/SKILL.md:19 and :83-90 ("THE ONE EXCEPTION — the same-commit abi event ... with
  pcrec's abi bump"). This file is shared, so its hunk is PROPOSED to main at delivery.
The rewording reads D207's way: a kit byte move lands with its pins in the same commit, and it is a pcrec `abi` event
only when it changes interface or scaffolding bytes (the root CLAUDE.md's memfn row already reads so). integration.md's
R4e'.0b step record is history and stays. This lane edits none of these files (brief).

## General form and unlocks [r251 H, X]

THE GENERAL FORM: a context is a SIGNED-START SPAN relative to its entry's position 0: `start` -w, a set per position,
a CORE (the positions whose off-subject reading fails the candidate), and a per-position mark (EXACT/HULL). D168's
context record is {set, includes-absent, exact}. The span carries "includes-absent" as a position OUTSIDE its core
(memfn.h THE CORE RULE, `core_lo`/`core_len`). An `mf_term` has no such cell: a negative term always fails off the
subject (generic.c). The window site's negative-start spans and `MF_SPAN_CONTEXT` stops are the same family, so
`mf_wspan` is the family's one primitive with every D168 cell.

What this note builds against it: the RUN entry IS the general form, with every position core. The MEMBER entry
spells the same fact in terms, which can carry every cell but "absent". Every kit reader of a context goes through
`kit_pres_ctx`, which returns the span-shaped view (w, sets, mark) for both spellings. So moving members to the span
spelling later changes the builder (pcrec's `req_pres_spans`), the validator and that one accessor, and no other
reader. Today no stated position needs "absent": flipcand's "NEGATIVE WIDTH-1 MEMBERS: NOT TAKEN" (r251's ruling lens
held this).

UNLOCK [CTX-FACTS-NEG]'s absent cell: the first stated context with a position where absence SATISFIES (the parked
width-1 negative lookbehind, `(?<!x)` at c = 0, D168 addendum 4). Trigger: [CTX-FACTS-NEG] is unparked, or pcrec's
census shows a negative-member population worth stating. Then members move to the span spelling (Q-1's alternative),
and `kit_pres_ctx` gains the core per position.

D198 [r251 X / SLOTS-10]: its revisit trigger ("a reader of exact-plus-hull positions is proposed (N's trigger)")
FIRES on this design, the first host statement of exact plus hull positions to the kit. ANSWERED: D198's N (past N
exact positions "the hull is not needed") is a COVER/proof question, and D198 keeps the hull off the cover path. This
design reads hull positions as a FILTER only, which is sound for any hull (a superset of candidates), and the
firewall keeps them off every proof. The context's only length bound is `MF_MAX_BACK` (8; pcrec cuts past it, 10
census entries). Dropping hull positions past N exact ones would be a narrowing, so it goes to the owner first (D212).

## Standing questions (docs/design/CLAUDE.md)

1. THE MEASUREMENT REGIME: RELEVANT. The verdict numbers are pcrec's (b)1 cells: instructions:u for the population,
   cycles:u for representatives (taskset, serial, a cleared Linux window, 7700X, gcc 15.2, glibc memchr counted as the
   scalar layer), five regimes, hit-rate driven. A different regime CAN flip the decision: a landmark dense in the
   subject whose contexts mostly hold makes the check pure cost. The card's hold-rate axis maps that region, as
   information. That case goes to the owner (D212). The SIMD layer is a different regime by rule (P4: PC2 at a rung),
   reported, never judged (D210). Mac numbers here are directional only; none is used.
2. THE INDEPENDENT CONTROL: RELEVANT. G2's oracle is a scalar loop over the generator's stated facts, and its EXPECTED
   CHOICE comes from those facts, never from PCTX. Neither shares anything with the kit's derivation, text or trace.
   The PC2 identity gate compares the kit's text with its own unwidened text (a control on "no other axis moved",
   whose reference side states no context). The firewall control compares the kit's replies with and without a
   statement. pcrec's answers are checked against libpcre2 (flipcand). G2's reach counters count the population (K35);
   each sabotage witness's reach is checked ([MECH-REACH]), with its layout named.
3. WHAT MOVES WHEN DATA IS REGENERATED: RELEVANT, narrowly. No table or calibration is introduced (the first form has
   no constant; no narrowing form is proposed). The kit card is reported data and moves nothing. A re-measured
   `byte-rate` kind moves no byte of this check. The emitted program moves with pcrec's LC statement (unit 4): a D207
   (B) re-pin, no `abi` step, no stamp value set.

## Open questions

Each with a recommended answer. Q-1, Q-2, Q-3, Q-4 and Q-6 are main's to rule after the re-check round (main
2026-12-19). Q-5 is withdrawn (M).
- Q-1 (main) [r251 H]: the member's context spelled in TERMS (context terms before its byte) and the run's in its SPAN
  (`start` -w): one span per entry, each in its own vocabulary, against the general form (a signed-start span for
  both). Recommended: accept the terms spelling now. Behind `kit_pres_ctx` the spelling has one kit reader. The span
  form's only extra cell ("absent") has no stated position today. Its trigger is the [CTX-FACTS-NEG] unlock above,
  which moves the builder, the validator and one accessor.
- Q-2 (main): row 47's [ARV-10-ONE-DENY] trigger "the next MF_SITE_ABI layout event" fires on LC-1a. Recommended:
  re-word it to a layout event that touches a deny channel, or a second `MF_D_*` bit. R-55 adds no channel.
- Q-3 (main): `no-pres-ctx` meets [KIT-DENY-CLASS]'s trigger. Recommended: LC-1b classifies its own row (caller-facing,
  D195); the other 15 rows stay with [KIT-DENY-CLASS] at its BOONIES weight.
- Q-4 (main/owner): is a `--memfn=` options row a "public flag" under `flip-flag-budget`? Recommended: no. It takes no
  bit of the flags word, D147 add. 9 requires it for a byte-moving kit change, and D195's caller-effect rule admits
  it. Main's stated LEAN (not a ruling): "not a public flag", the budget concerning bits in the flags word.
- Q-6 (main): the mark has no DECISION reader in the kit until [MATCH-KNOWN] (D77 tension). Recommended: carry it now,
  as D212 requires, with the firewall rule and a G2 control that flipping every mark moves no byte.
- Q-7 (main; NEW, rev 1) [r251 F]: the kit's below-candidate bound has a third writer outside both architecture notes'
  site maps: window_text.c `wf_lower` (the window family's hoisted core bound). This note's shape needs only mapped
  sites: presence.c, precheck.c, ofsskip.c, generic.c, compose.c, finder.c, window_parts.c (flipcand_arch rev 3's
  branch-B list and spans_arch rev 3's kit map), plus options.def (flipcand_arch H9's kit deny). Moving `wf_lower` onto
  `kit_back_bound` would make the rule one writer. Recommended: NOT in R-55's units. Record it as a byte-identical
  window-family cleanup, taken when window_text.c is next in a mapped change, since R-55 does not need it.
