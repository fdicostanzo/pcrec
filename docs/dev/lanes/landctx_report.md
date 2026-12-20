# landctx report: R-55's design, the landmark context on PRE presence entries (kit, design only)

Lane landctx (opus, Mac), 2026-12-19, branch lane/landctx, base main 6c2473822. Deliverable:
docs/design/memfn/landctx_design.md (PROPOSED rev 0). No code was written: no build go. Next step: critic round r251,
then a build go.

Summary. The landmark context is R-55's per-offset statement, the one R-53 uses: OPTIONAL SET terms at offsets -w..-1,
read as a CHECK. §14.5's RETURN/ASSIGN rule already gives its semantics. Two things make it a seam event
(`MF_SITE_ABI` 30 -> 31). First, the host seam refuses the widened entry. Second, nothing carries the EXACT/HULL
mark. The kit's run recognizers take the widened layout as it is. Its position readers do not; one byte-identical
accessor refactor fixes them (KR-0). The check is one CHOICE table, `pc`, with the first form "check whenever stated,
at the landmark". Its bounds test is a single compare, `c >= w`, written by the one verify-chain writer. A new
`MFTRACE PCTX` record names what was checked. The deny is `--memfn=no-pres-ctx` (PROPOSED). Rendered program bytes
move only once pcrec states a context (unit 4). That move is a D207 (B) re-pin with no abi step.

## Answers to R-55 Asked

(1) VOCABULARY. Yes: this is R-53's per-offset byte-set statement, read as a check. The kit's statement is `mf_pred`'s
term conjunction. Each term is an `MF_T_SET` at an offset, the offset may be as low as -MF_MAX_BACK, and the term is
REQUIRED or OPTIONAL. R-53's k-find is that conjunction at offsets 0..k-1. The context is the same conjunction at
-w..-1, each term OPTIONAL (that is VERIFY NO) and never the scanned term. The run's window spelling translates into
the same terms (`run_part_terms`). So there is one statement path. It is a SEAM event, `MF_SITE_ABI` 31, for two
reasons. `kit_presence_check` refuses a widened member, and `pres_run_check` refuses a run with `start != 0`. And no
struct carries the mark. Spelling: each entry widens in its own vocabulary, one span from -w. A member gets context
terms before its byte. The run gets `start` -w with CORE over all positions. The mark is a new `uint8_t ctx_exact`
appended LAST (bit i means offset -(i+1) is EXACT). In this request the mark's kit reader is a proof firewall (no
context position enters any reply), plus the trace and G2. The decision reader it is carried for is [MATCH-KNOWN]
(D212).

(2) CHOICE ROW. A new table `pc` with two rows. PC1 `ctx-check` fires when the entry is the landmark, a context is
stated, `no-pres-ctx` is not set, and the render admits it. PC2 `ctx-skip` gives today's bytes. The first form checks
whenever a context is stated and conditions on nothing else (D77). A narrowing candidate is declared in advance and
NOT applied: an information-bits floor. It goes to the owner only if a regime loses (D212). The evidence is the census
C-b1 (done: all five regimes PASS, 0 LOSE on this shape), then the kit's own synthetic card `pc` (five regimes plus an
ALL-HOLD stress column, reported only), then pcrec's (b)1 verdict under flipcand's frozen rule. The row is the only
thing that moves bytes in (b)1, so the unit's verdict is also the row's evidence. Scalar is the bar; the SIMD layer
is reported only.

(3) TODAY'S CODE. `kit_pres_run` (presence.c) and `req_pres_run` (emit_dfa.c, via `pcrec_memfn_pres_kind`) both
recognize the run by layout (`nalt == 1 && nterm == 0`, last). They take a widened run unchanged and never mistake a
widened member for it. The position readers do NOT take it. `kit_pres_picks` hands the whole span to `kit_run_decide`,
so the scan and the admission mass would include context positions. `run_part_terms` writes `offset = j`. P3, P4, P2
and the admission read a member's `term[0]`, which in a widened member is the outermost context position. That is 10
reads: presence.c 5, finder.c 3, compose.c 2. The fix is KR-0, a byte-identical refactor. The single accessor
`kit_pres_run_span` (4 callers) returns the run's own positions. A new `kit_pres_member_term` mirrors pcrec's
already-landed 2b accessor. A new `kit_pres_ctx` returns the context. After KR-0 a pick moves nothing.

(4) BOUNDS TEST. One compare, `c >= w`, ahead of the context chain. ofsskip.c's `verify_chain` writes it, and both
landmark renders use that writer: precheck.c's ASSIGN byte row and the derived run part. It belongs to PC1's render,
not to a row of its own. It is enough because the context is contiguous and CORE, and every other read lies below
c < n. Reads in [0, lo) are legal: the PRE site states no `floor`, so §14.7's default "0" applies. For the trace, the
`pc` table's SEL/ROW/END records plus `MFTRACE PCTX ... row= checked=MASK render=ROW` name what was checked. Today no
record mentions a context.

(5) EVENTS. These are two separate events, R-55's first (`MF_SITE_ABI` 31). Kit RM-1's walker-kind field comes later,
on the ADVANCE site. R-54's design, which fixes that field, is not written yet, and bundling the two would make main's
unit 4 wait for it. [FLAG-DEMOTE] has landed (D195 add. 1) and did not carry row 47, so no ordering against it
remains. Row 47's other trigger, [ARV-10-ONE-DENY]'s "next MF_SITE_ABI layout event", fires on R-55. R-55 adds no deny
channel, so the design does not carry it; the trigger's wording goes to main (Q-2). The new options row meets
[KIT-DENY-CLASS]'s trigger (Q-3).

## Design note

docs/design/memfn/landctx_design.md:
- The statement (KR-1a): the field rules, the refusals, and the readers raised by KR-0.
- The ASSIGN semantics: the least c from today's candidate floor whose own positions hold, with c >= w and every
  context position holding. A miss is NOMATCH.
- The five-step read-bound argument: above, below 0, between 0 and `lo`, `omin` (applies to offsets >= 0 only), and
  re-entry.
- The `pc` table, the deny, and the firewall. The firewall keeps the context out of every pick and reply, so B1 moves
  one axis.
- The scalar render for a member landmark and for a run landmark, with an illustrative shape for `(?<=abc)z`.
- The evidence plan, what moves bytes and the spec hunks, the G2 oracle and generated space, the sabotage rows, and
  the units KR-0 -> KR-1a -> KR-1b -> pcrec unit 4, then KR-2/U-a/U-b/U-c, each with its trigger.

Premise test: HOLDS. The probe is docs/dev/lanes/landctx_evidence/premise.c, built against build/libpcrec.a. It states
three widened shapes, and `kit_presence_check` refuses each one with the expected text (`omin` below the attempt
start; "ONE term"; `start` 0). `mf_pres_ports` returns rc -1 for all three. The two controls are accepted. The trace
build's MFPRES for `(?<=abc)z` shows that pcrec states no context today. The note's "Today" section has the commands.

## Standing questions

All three are RELEVANT; answers are in the note.
- Regime: pcrec's (b)1 cells, five regimes, Linux box. A dense landmark whose contexts mostly hold can flip the
  decision; that case goes to the owner.
- Control: G2's oracle is a scalar loop over the generator's stated facts and shares nothing with the kit. A firewall
  control compares replies with and without a statement. Reach counters count the population (K35), and every
  sabotage witness's reach is checked.
- Regenerated data: no table or constant is introduced. The program moves with pcrec's statement as a D207 (B)
  re-pin.

## Open questions

- Q-1 (main): each entry widens in its own spelling: a member in terms, the run in its span. Recommend: accept.
- Q-2 (main): re-word [ARV-10-ONE-DENY]'s trigger to "a layout event that touches a deny channel, or a second
  `MF_D_*` bit". Recommend: yes.
- Q-3 (main): `no-pres-ctx` meets [KIT-DENY-CLASS]'s trigger. Recommend: KR-1b classifies its own row as
  caller-facing under D195 and leaves the other 15 rows to that plan row.
- Q-4 (main/owner): is a `--memfn=` row a "public flag" under `flip-flag-budget`? Recommend: no. It takes no flags-word
  bit, and D147 add. 9 requires it.
- Q-5 (kit manager): memfn/CLAUDE.md and memfn/NOTES.md still say "a kit byte move is a pcrec abi event", which
  predates D207. Recommend: a text fix in the next kit branch.
- Q-6 (main): the mark has no decision reader until [MATCH-KNOWN]. Recommend: carry it now, as D212 requires, with the
  firewall and a G2 control showing that flipping marks moves no byte.

## STATE AT HANDOFF

- Done: the design note and this report are committed on lane/landctx. The premise probe is committed under
  docs/dev/lanes/landctx_evidence/. docs/design/memfn/CLAUDE.md has the new file's line, and the history index has
  this report's line.
- Not run: any timing (Mac directional only, none needed), any suite (no code changed).
- Scratch: /var/tmp/pcrec-claude/scratch/landctx/ (trace build, probe binary; safe to delete).
- Rulings file landctx_rulings.md: re-read before commit and report; it is empty, so last entry applied: none.
- OWED: none.
