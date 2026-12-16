# Fixed-offset captures: stage 1 of DFA captures (no extra pass of any kind)

STATUS: DESIGN, PROPOSED, REV 3 (lane fixcap3, 2026-12-12, opus; applies review r230 as the manager ruled it,
`docs/dev/reviews/2026-12-12-r230-fixcap2.md` "Manager rulings": F1, F2 (2.1, 2.1a, 2.3, 4.5, 5), F5-F8 and F12
(1, 4.1, 4.5, 7, 9), F4, F10, F11, F13 (section 6), F3/F9 stated as two OPEN candidates awaiting pcrec-bench I-187;
rev 2 was lane fixcap2's, applying r228; rev 1 lane fixcap's). REV 3 ADDENDUM, 2026-12-15 (section 12, lane tdfau3fix, review
r240): U3's ruled deviations, the reason order as built, the sabotage rows as landed and U3's one-time numbers. No build go; nothing under `src/`, `cli/`, `lib/`,
`memfn/src/` touched. The manager's ruling splits the build go: U1-U3 (the refactors and the fact, dark) go to the
owner after the manager diff-checks this revision against r230's binding rows; U4's merge stays gated by section
6, whose rule is frozen only after the bench answers and before any data.
SCOPE (D208 addendum 6, the owner verbatim): "My concern is the overlap of ideas. Perhaps the best first course is
the capture optimization that doesn't require an extra pass of any kind. That puts the rest on even footing. From
there we can see what is worth it timed against that". This note designs ONLY that optimization. The finish pass
(operation-free or tagged), the shared-sentinel form, register row 52 and the `finish-loop-shape` question are out
of scope; where a choice here constrains them it is named in section 8 and left there.
ORIGIN: D208 addendum 5's owner observation ("would it ever be ok to use the capture dfa as the only matcher stage.
Like the capture is at the end or some other set?"; main's reply named `foo(bar)`) is answered in part here: a
captures pattern whose groups are fixed offsets of the match span needs no capture machine at all.
EARLIER ROWS ON THE SAME MECHANISM (r228 R5): [CAP-SPAN] (the owner, 2026-10-26; its member "start_landing.md U1,
FIXED-MARGIN CAPTURES: boundaries at fixed offsets from s or e" IS this stage); [CAPS-KNOWN] (the owner, 2026-10-18:
"it can work PARTIALLY", and his general form "partial evaluation, running the vm virtually on static data"; section
2.1a places the anchor table against it); D142 item 1 / [CAPTURES-DFA-MB] (the det_all whole-program skip, x1.13 on
a match-dense synthetic, x1.00 sparse, with M-B's per-call-overhead caveat: the only prior timing of this class, used
in section 6's predictions); D163 addendum 3 (already names "derivable (fixed-width A, start_landing's U1
'fixed-margin captures')" as the exception to "a DFA part produces no group spans": it AGREES with this note). D208
addendum 6 supersedes these rows' D77 waits. What stage 1 does to them at U4's landing: start_landing U1
fixed-margin captures CLOSES; [CAP-SPAN] NARROWS (its `whole` row is this stage; its other members are the finish
stage's); [CAPS-KNOWN] NARROWS (its fixed-margin fold is done; det_all and kit_proof U1b stay its members);
[CAPTURES-DFA-MB] NARROWS (det_all's skip no longer applies to the admitted population, which leaves the VM).
ARCHITECTURE NOTE (the boundary): `tdfa_arch.md` rev 3, ACCEPTED 2026-12-12; site numbers below are its site map's.
Named deviations from it are in section 4.2.
TREE: branch lane/fixcap3 cut from lane/fixcap2 at ee01dd3a5 (src identical to main a1f888264); rev 3's counts use
`build/pcrec` built in the worktree (`nice make -j2`, unlocked) and box-queue job `100-main-fixcap3-census` (the
census re-run, byte-identical to rev 2's `100-main-fixcap2-census`, plus the `EMPTY_MANIFEST` compiles).
RULINGS RELIED ON: D208 addenda 2 (`dfa-reports-captures: confirm`), 3 (`tag-default`: default on), 4
(`tag-loss-bar`: A, D186 + D206 addendum 4's frozen floor, the check GATES landing), 6 (this scope); D75, D46, D80,
D119 addendum, D158, D186, D195, D207, D26; the lane rulings R1-R7 (owner observations and manager rulings to lane
fixcap, recorded VERBATIM in `docs/dev/lanes/fixcap_rulings_record.md`, r228 R11); the r228 manager rulings
(2026-12-12): S10 PLAN, R9 (D186 governs; an all-parity outcome lands), R3/R4 resolved (section 7); the r230
manager rulings (2026-12-12): every FIX-NOW and DOC accepted, F3/F9 asked of the bench (pcrec-bench inbox I-187),
the build go split U1-U3 / U4, U4's gate prints the std1 refusal count.
INSTRUMENTS (committed, `dfa_captures/fixcap_*`): `fixcap_fact.py` (a MODEL of the fact over the capspike parser's
AST, its libpcre2 oracle check, per-arm mutants, the reason witnesses, the identity gate's option arm),
`fixcap_hand.tsv` (the fact worked BY HAND FROM THE 2.1 TEXT for the rows that parser cannot read),
`fixcap_selftest.tsv`, `fixcap_witness.tsv`, `fixcap_regimes.py`; outputs `fixcap_census_out.tsv`,
`fixcap_gatearm_out.tsv`, `fixcap_summary.txt`. Nothing timed.

## 0. Goals

| # | goal | who benefits | measurable form |
|---|---|---|---|
| G1 | a captures-only pattern whose every group is a fixed function of the match span leaves the VM hybrid and reports its groups from the span, with no pass over the subject beyond today's DFA search | callers of those patterns | admitted patterns run `RX_ENGINE "dfa"`; per-match work drops from three passes to two (structural); the timing check (section 6) shows no regime SLOWER beyond the frozen floor at the grain it was measured at |
| G2 | the fact is ONE engine-neutral per-group record computed once below the engine choice | the VM (section 5), the later finish stage | one `facts.def` row; every consumer (row 1, the writer, the listing, `PF_KIND_LIVE_CAPTURE`) reads it through its accessor; zero re-derivations (grep at review) |
| G3 | every other artifact is untouched | everyone | byte-identical artifacts outside the manifest's mover set (identity gate, `emit_sweep.py`), the mover set stated per option arm (4.5) |
| G4 | the later finish stage is designed and timed against this tree | the owner's "even footing" | the post-stage-1 tree is that stage's baseline; nothing here pre-decides its form (section 8) |

Priority on conflict: G3 > G1 > G2 > G4. Non-goals: any finish pass; tags in any machine; the reverse or forward
scan changed; a new engine value; backreferences on the DFA (D208 addendum 1 (ii)); delivered groups on the DFA.

## 1. Today (run at the tree)

`foo(bar)`, `^(ab)c`, `x([a-z]*)` each compile to `RX_ENGINE "vm"`, `RX_ENGINE_WHY "capture group at pattern offset
N"`, `RX_VM_PREFILTER "hybrid"`: the DFA prefilter's forward walk finds the end E, its reverse walk the start S,
then `rx_match_anchored` runs the VM program over [S, E] only to write the group slots (`tdfa_eval.md` section 1).
For `foo(bar)` group 1 is always (S+3, S+6); the third pass computes a constant. `(a){0}b` (D75's dead group)
already compiles to `RX_ENGINE "dfa"` with `RX_NCAPS 2`, the group filled UNSET by `emit_dead_group_fill`
(`src/gen/emit_dfa.c`) on every success path. Two more DFA artifacts with `RX_NCAPS > 1` exist today and are not
dead-group ones (r228 S2): the [NEVER-MATCH] promotion (compile.c:3552) turns a VM hybrid whose machines admit
nothing into the DFA's empty artifact (`(a|bc)[^\x00-\xff]`: `RX_ENGINE "dfa"`, `RX_NCAPS 2`), and 9
capture-bearing entries (rev 2 said 13; r230 F5, recounted by compile in 4.5) of `tests/codegen/run_dfa_stamps.sh`'s `EMPTY_MANIFEST` (`(a)\b(b)`, `((?=a)z)`, ...) are
`RX_DFA_SCAN "empty"` artifacts with live groups. Both emit today's anchored UNSET loop and never match.

## 2. The fact

### 2.1 Definition (per group, engine-neutral)

For each declared group g (1..ncap) the fact has one of three values; the first row that applies wins:

| value | when | what a consumer does |
|---|---|---|
| `tracked (read: delivered)` | g is a DELIVERED DESTINATION: g is one of the `deliver_to[]` slots (`A_CALL.u.call.deliver_to`, `deliver_n` entries, [DD-13b.W1.3]) of a delivering `A_CALL` that the PRUNING WALK REACHES (r230 F1, F2). The composer gives each delivering site FRESH caller slot numbers (`rxt_compose.c`, the `deliver_to` slot allocation: `slot = cx->ncap + 1`); those slots have NO `A_CAP` occurrence anywhere in the tree, and the callee's own exported groups (`deliver_from[]`) are NOT delivered destinations (they read UNSET to the caller after the return's restore). "Reaches" is the walk `pcrec_has_live_capture` runs today, with its `A_REP{0,0}` prune: the same walk COLLECTS the destination set D (a delivering call adds its `deliver_to` slots to D only where the walk arrives at it), so a delivering call under a zero-count repeat (`x(?:(?&s=piece)){0}y`) delivers nothing, as today | today's tracking (the VM) |
| `dead` | g is not in D and is reached by no emitted code: every `A_CAP` occurrence of g sits under a zero-count repeat, OR g has no `A_CAP` occurrence at all (a delivered destination slot whose only delivering call the walk does not reach). Read from THE SAME per-node walk `pcrec_has_live_capture` runs, BOTH of its arms: the `A_REP` prune (`rmin == 0 && rmax == 0`) and the `A_CALL` delivers arm, which is where D is collected (r228 A1: a composition injects `A_REP{0,0}(A_CAP(body))` for every definition, so the callee's groups sit under `{0}` and are `dead` here, while the caller's destination slots are `tracked (read: delivered)` through D; read with the prune arm alone every group of a delivering composition would be `dead`, the DFA would take the pattern and every delivered span would read UNSET) | fills (-1, -1) |
| `fixed (bs, ks) .. (be, ke)` | g has exactly one live occurrence; every node between the root and it is a concatenation, a group, an atomic group or a repeat with `rmin >= 1` (so g is set on EVERY accepting path, and inside a repeat the last iteration is the one that sets it); and EACH ENDPOINT, ON ITS OWN, is a fixed byte offset from S (every path from the pattern start to it consumes the same number of bytes) or from E (every path from it to the pattern end does). The group's own width is needed only when one endpoint is derived from the other (an end fixed from S as start + width). `bs`, `be` are `S` or `E`; `ks`, `ke` are non-negative constants | writes `S + k` or `E - k` |
| `tracked (reason)` | anything else; the reason is the first met: `unset-path` (an alternation, or a repeat with `rmin == 0`, between the root and g), `width` (an endpoint neither S- nor E-fixed), `repeated` (g occurs more than once live; a GUARD: every duplicate number comes from `(?|`, whose occurrences sit in alternation arms, so `unset-path` is met first today), `lookaround` (g inside an assertion body), `read` (g is read at match time: a backreference or a condition; D208 addendum 1 (ii) keeps these out), `start-reset` (the pattern contains `\K`: S is not the start of the matched text), `verb` (a backtracking verb that can end or cut the match), `callout` (a callout observes live slots mid-match, match_api §5¶7); THE ORDER AS BUILT differs (section 12 item 4) | today's tracking |

A pattern is ADMITTED to the span-derived consumers iff every group is `dead` or `fixed`. Because the definition is
universal over accepting paths, it holds for ANY match of the pattern: the leftmost-first match the DFA's forward
and reverse walks report (group 0 is PCRE2-exact by the shipped contract), the notempty retry's match, and an
anchored `_match` at a caller's position. No priority reasoning is used; that is what makes it engine-neutral and
also what makes it INCOMPLETE (section 3.3: 74 patterns whose groups are fixed only by leftmost-first priority).

THE CANONICAL SPELLING (r228 E3). When an endpoint is both S- and E-fixed (every fixed-width match), the fact
records it against S; an endpoint that is only E-fixed is recorded against E. Per endpoint: "S when S-fixed, else
E". The listing, the manifest and the identity gate compare this spelling; without it two right spellings of one
value (216 of the rev 1 manifest's rows) would turn the gate red on a non-defect. The same sentence goes into the
`facts_listing.md` hunk (4.6).

REPEATS, stated per position (r228 E3). A repeat ENCLOSING g contributes `(count - 1) x body width` to g's S offset
when its count and its body width are both fixed (the last iteration sets g), and 0 when its body width is 0
WHATEVER the count (every earlier iteration is empty: `a(?:())+b?` g1 = S+1..S+1); a repeat BEFORE g contributes
`count x width` under the same two conditions (0 for a zero-width body). The zero-width-body reading is the wider of
the two sound readings (libpcre2 agrees, r228 SOUNDNESS-3) and the one the model implements.

Byte widths, not characters: a class is width 1 in the byte encoding; in utf8 a class is fixed only when every
member encodes to the same UTF-8 length (`[\x{80}-\x{7ff}]` is 2, `.` is not fixed), and a caseless class's
members are its folded members (`(?i)k` admits U+212A, 3 bytes, in utf8, so it is not fixed there; the caseless bit
is the NODE's, set by an inline `(?i)` as much as by the pattern's flag). A spliced subroutine call is its callee's
width with the callee's groups stripped (PCRE2: groups set inside a call revert on return); a linked call is not
fixed. Zero-width nodes (anchors, `A_CTX`, lookarounds, `\G`) are width 0. A group's endpoints need no width of the
group itself: `x(.)y` in utf8 is S+1..E-1 although `.` is 1-4 bytes.

COST (r228 S9). The walk is O(n) in AST nodes: one bottom-up memoised byte width per node, then one left-to-right
pass carrying each node's offset from S and one right-to-left pass carrying its offset to E (running sums, never
re-summed per child). It runs at E1 and again in the E2 invariance (2.3), so twice per captures-on compile. U3
carries a growth check (section 9).

Worked (each also in the committed selftest, `fixcap_selftest.tsv`): `foo(bar)` g1 = S+3..S+6; `^(ab)c` g1 =
S+0..S+2; `x([a-z]*)` g1 = S+1..E-0; `(a)+b` g1 = E-2..E-1 (last iteration); `(?:(a)b){3}` g1 = S+4..S+5;
`(a|bc)d` g1 = S+0..E-1 (the alternation is INSIDE g); `(a|bc)(d|ef)` tracked (width) for both groups (g1's end and
g2's start sit at a position neither S- nor E-fixed); `(a)|b` tracked (unset-path); `^(a?)(?2)$(?(DEFINE)(a))` g1 =
S+0..E-1, g2 dead; `(?i)x(k)y` in utf8 g1 = S+1..E-1 (ADMITTED: the Kelvin sign moves neither endpoint);
`(?i)k(a)k` in utf8 tracked (width) (fold-wide text on both sides); a composition's delivered groups (deliver_forms
`selfcall`, `^(?&=piece)$`, NCAPS 6: g1..g3 are `piece`'s own groups under the injected `{0}`, `dead`; g4, g5 are the
call's `deliver_to` slots, rows `piece.kept` 4 and `piece.other` 5, `tracked (read: delivered)`; the pattern is
declined); the same call under a zero-count repeat (`x(?:(?&s=piece)){0}y`, NCAPS 6: the walk never reaches the
call, so D is empty and g1..g5 are all `dead`; the pattern stays `RX_ENGINE "dfa"` with every slot UNSET, as today).
Both read at this tree: `build/pcrec --features all FILE --target T -o T.c`, the `deliver_to` slot of each row read
off the emitted named-group table (`{ "piece.kept", 4, 4, "piece" }`); selfcall `RX_ENGINE "vm"`, zerocall
`RX_ENGINE "dfa"`, both `RX_NCAPS 6`.

### 2.1a The general shape: boundaries against declared anchors (rulings R1, R2, R5)

The record is stored per BOUNDARY, not per group, in the general form the manager ruled (R2): each of a group's two
boundaries is either `at (anchor, k)` or `unresolved`, where the anchor is a row of a DECLARED anchor table. The
table in the shape:

| anchor row | what it names | k | stage 1 |
|---|---|---|---|
| `match-start` | S, the matched text's first byte | `+k` | produced and CONSUMED |
| `match-end` | E | `-k` | produced and CONSUMED |
| `boundary (h, start\|end)` | another group's boundary, or an internal cut (the end of a variable-width node; R1 (c)) | `+k` / `-k` | DECLARED, not produced: the finish stage's |

`fixed` in the 2.1 table is "both boundaries `at` a consumed anchor"; `S`/`E` are the first two rows, not the fact
itself. Cost in stage 1: the anchor is a small enum and k a constant per boundary instead of a two-valued tag; the
listing renders `g1=S+3..S+6` (the anchor's spelling, canonical per 2.1). No narrower shape is proposed: the general
one costs one enum row per later anchor and nothing now.

Against the owner's general form for the same record ([CAPS-KNOWN]: "partial evaluation, running the vm virtually
on static data"): the anchor table is an INSTANCE of it, not a rival. Partially evaluating the capture program over
the pattern's static width structure yields, per boundary, either a constant offset from a position the matcher
already has (a consumed anchor) or a residual computation (unresolved); the anchor table is the result's type. A
richer partial evaluation (priority, the 74 of 3.3) adds anchors or finish rows; it does not replace the record.

What the record offers a later consumer, without stage 1 consuming it:

- THE SET STILL TO FIND (R1 (a), R5): `to_find = demanded - resolved`, per group. `resolved` is this fact (a group
  with both boundaries `at` a consumed anchor, or `dead`). A delivered destination (a reached call's `deliver_to`
  slot) is NEVER resolved: it is `tracked (read: delivered)` (2.1, r230 F1), so it stays in `to_find` whatever the
  callee's own groups resolve to; the callee's exported groups (`deliver_from`) are the `dead` copies and are not
  what the caller reads. `demanded` has two writers: today's `--no-captures`
  strip (`br_strip_caps`, mod_backrefs.c: it keeps a group only where a backreference or call needs its text) and
  the future per-group demand ([GROUP-DEMAND], D208 (1)-(2), label-only groups); a backreference matched without
  run-time text ([BACKREF-FINITE], D208 addendum 1) removes even that. Stage 1 uses today's demand (every declared
  group, unless `--no-captures`) and admits only when `to_find` is empty; nothing in the record is all-or-nothing:
  a declined pattern still carries its resolved groups.
- THE BRACKETING ANCHORS (R4): for each unresolved boundary, the nearest resolved anchor before it and after it in
  pattern order (a `match-start`/`match-end` row or, later, a `boundary` row). A later finish pass runs only over
  that window (section 8).

### 2.2 Home: `facts.def`, epoch E1, beside `kinds`

Two candidate homes (`tdfa_arch.md` site 28 names `facts.def`; the group table `Ctx.grouptab` is the other):

| candidate | for | against |
|---|---|---|
| a `facts.def` row (CHOSEN) | the accessor gives memo, deny, epoch guard, the `--emit-facts` listing row and ONE renderer for free (`src/facts/CLAUDE.md`); E1 is sealed before `pcrec_select_engine`, its first consumer; the E2 seal's invariance check (`pf_check_e1`) gives the fact an independent re-derivation on the lowered tree on every compile (section 2.3) | the value is per GROUP, not per pattern: the record stores an array of `ncap` entries (the first per-group fact; the listing renders it as one cell, `g1=S+3..S+6;g2=dead`) |
| `Ctx.grouptab` (`PcrecGroupTab`) | already indexed by group | built only for a pattern with a call or a deferred lookbehind; its columns are CHARACTERS for the lookbehind width rule; owned by the call graph pass; no listing, no deny, no epoch |

Row (shape, not text): `PF_FACT(GROUP_OFFSETS, "group_offsets", 1, PF_CORE, 0, <owner file>, "")`, owner a new
`src/facts/groups.c` (or `widths.c`, the E1 width family; the build unit picks by file size, one line in
`src/facts/CLAUDE.md`). No fact DENY: the selection lever is a harness lever (section 4.4), because a fact deny
would empty the fact for every consumer including the listing. The walk reads the encoding DESCRIPTOR as a
declared input (`src/facts/CLAUDE.md` carve-out (d)), never `cx->opt->encoding`.

Why E1 and not later: `pcrec_select_engine` runs at E1 (`compile.c`, before `pcrec_lower_enc`), and the captures
row is the consumer. The existing E3 `width` fact (an NFA walk) is too late and is a whole-pattern width.

THE FOUR WIDTH DERIVATIONS (r228 S10, ruled PLAN). After U3 the tree derives widths in four places: (1) mrl.c's
per-node `cwmin_walk`/`cwmax_walk`, an exact [lo, hi] interval in CHARACTERS (the lookbehind rule, endwin.c,
startanch.c); (2) the call graph's published per-call `minw`/`cwmax` on `A_CALL` (characters); (3) E3's `width`
fact, an NFA byte walk over the whole pattern (`pcrec_width_walk`, kset.c); (4) this fact's per-node BYTE width
(utf8 encoded lengths, caseless fold members). The general form is one per-node width primitive with a UNIT column
(characters | encoded bytes, the encoding descriptor as its declared input), of which (4) asks `lo == hi` in bytes.
Stage 1 does not unify them: (4) is the tree's first per-node BYTE-width reader, (1) and (2) answer in a different
unit for readers with their own pins, and (3) answers a different question (the whole pattern after lowering); a
UNIT column built now would have one byte reader, which D77 (build under a measured need) does not admit. The
register row (architecture.md part 3, written by the manager at landing; text in the lane report) carries the
trigger "a second byte-width reader" (first candidate: [DFA-WIDE]'s end-minus-width landing, or the finish stage
consuming 2.1a's internal-cut anchor, which is `lo != hi` of the same primitive).

### 2.3 Its independent re-derivation, the kind bit it now feeds, and the oracle

- E2 INVARIANCE (`pf_check_e1`, the house shape): the same walk over the LOWERED tree, where a multi-byte class is
  an `A_CAT`/`A_ALT` of byte classes and the class arm is the constant 1, must reproduce E1's value; a
  disagreement is an internal-error refusal. This checks the utf8/caseless width arm against the lowering, which
  shares no code with it. It does NOT check the unit against mrl.c (it re-runs the same walk on another tree; 2.2's
  four derivations are not cross-checked, which is the register row's business).
- THE KIND BIT DERIVED FROM THE RECORD (r228 S11, FIX-NOW; it also closes A1 by construction). `dead` and
  `PF_KIND_LIVE_CAPTURE` answer one question ("can this group be set by emitted code, or must its span survive"),
  per group vs per pattern. Rev 1 kept two walks held together by an agreement check; rev 2 derives the kind bit
  from the record: `PF_KIND_LIVE_CAPTURE = some group is not dead`. EQUAL TO TODAY'S PREDICATE BY CONSTRUCTION
  (r230 F2): today's whole-tree `pcrec_has_live_capture` answers true iff its pruning walk reaches a live `A_CAP` or
  a delivering `A_CALL`. The record's walk IS that walk (same arms, same prune, same order), and it collects D, the
  `deliver_to` slots of the delivering calls it reaches (2.1). So "some group is not dead" holds iff the walk
  reached a live `A_CAP` (that group is not `dead`) or a delivering call with at least one `deliver_to` slot (that
  slot is in D, `tracked`). The two answers differ only on a REACHED delivering call with `deliver_n == 0`, and
  that shape cannot reach E1: the composer refuses it (`tests/rxtsource/fixtures/deliver_deliver_noexport.rxtin`
  and `deliver_export_nogroup.rxtin`, both exit 1, r230's answers critic). The walk keeps it as a GUARD: a reached
  delivering call with `deliver_n == 0` is an internal-error refusal, never a silent "dead". Rev 2's claim that the
  no-group delivering call was "the only shape on which the two could differ" was wrong in both halves: that shape
  is refused, and the shape that DID differ under rev 2's text, a delivering call under a zero-count repeat
  (`x(?:(?&s=piece)){0}y`: today `RX_ENGINE "dfa"`, NCAPS 6, every slot UNSET; rev 2's unconditional delivered row
  would have declined it and moved it dfa -> vm, an artifact move outside the manifest, G3), is now `dead` on every
  group because the walk never reaches the call. THE `{0}`-CALL CLASS (named): a delivering call every path to which
  crosses a zero-count repeat. Its witness is a `.rxt`-source fixture among U3's witnesses (4.5), since the corpus
  composes nothing and a compile census over it cannot see the class. `pcrec_has_live_capture` keeps ONE reader of
  its whole-subtree form, callout.c:309's subtree question (a different question: a lookaround body's liveness),
  and its arms become the per-node walk both the fact (its `dead` row and D) and that reader call (one function,
  never a copy). U3's gate still shows, once, that the derived bit equals today's whole-tree predicate on every
  corpus and census pattern AND on every `tests/rxtsource/fixtures/deliver_*.rxtin` target (a compile census, not a
  standing check): a confirmation of the construction, not its proof.
- THE ORACLE (section 3): a committed manifest of span-derived artifacts, each with its per-group values in the
  canonical spelling, per OPTION ARM (4.5), produced by a model that shares no code with the C walk and verified
  against libpcre2; the identity gate reads it (section 4.5).

## 3. Population (re-derived at this tree)

### 3.1 How

1. The population compile: `eval_pcensus.py` (tdfaeval's instrument, unchanged) with this tree's `build/pcrec`,
   queued as box-queue job `100-main-fixcap2-census` (non-timing; green, 8,242 compiles over 6,508 patterns, 30 s
   with the build; its `census.tsv` is byte-identical to lane fixcap's: `cmp` printed nothing). Captures-only rows =
   `RX_ENGINE "vm"`, `RX_ENGINE_WHY` "capture group ...", and `RX_ENGINE "dfa"` under `--no-captures`.
2. The fact: `fixcap_fact.py census` — the definition of section 2.1 as a Python walk over the capspike parser's
   AST (`studies/dfacap_spike/tdfa.py`, read-only). Rev 2 (r228 E2) reads every spelling at its real position in
   a parser subclass: possessive quantifiers, atomic groups, `\G`, multiline anchors, lookarounds of any body, and a
   caseless bit on every class leaf built while caseless is in force (an inline `(?i)` included). Rev 1's text
   rewrites are gone (they rewrote `(?+1)` to `(?1)`, ate a greedy `+` after a literal `}`, the `\G` of an escaped
   backslash, and text inside `\Q..\E`); the `.rxt` flag `u` (UCP) is no longer read as utf8. Rows the parser cannot
   read come from `fixcap_hand.tsv`, re-derived FROM THE 2.1 TEXT (each endpoint on its own, canonical spelling,
   one value per group; r228 E1). `fixcap_fact.py selftest fixcap_selftest.tsv` holds every model bug the review
   found and every worked example: 19 rows, 0 FAIL.
3. The oracle: `fixcap_fact.py oracle` — for every admitted row, libpcre2 10.46 (the repo's ctypes binding) is
   run over generated subjects: exhaustive to length 3 over at most 12 symbols, the pattern's OWN literal bytes
   first, then the specials (in utf8 the multi-byte specials U+00E9, U+4E2D, U+10000, U+212A, U+017F enter the
   exhaustive set); 600 random strings; 600 strings sampled from the pattern's AST (a caseless leaf in utf8 emits
   its wide fold partner a third of the time) embedded in random context; the hand rows' committed witness
   subjects. Each subject is matched THREE ways, and every group of every match is compared with the fact's
   derivation from that match's (S, E): `step` (find-all stepping E+1 after an empty match, first 6), `pcre2`
   (PCRE2's own global loop: after an empty match a retry at E with NOTEMPTY_ATSTART | ANCHORED, else one
   CHARACTER forward; first 6), `anch` (an anchored match at every character position). CONTROLS, each must go red:
   `PROTO_SAB=shift` (every derived start +1: plumbing) and three per-arm mutants of the walk (`alt`: an alternation
   does not mark `unset-path`; `count`: the repeat's `(count - 1) x width` term dropped; `utf8w`: the caseless
   fold-width arm ignored), each re-generating the census fact and re-running the oracle.
4. The reason witnesses: `fixcap_fact.py witness fixcap_witness.tsv` — one witness per `tracked` reason (r228 E7):
   the value the walk would give with that reason ignored, checked against libpcre2; `red` rows must mismatch (the
   reason is load-bearing for the answer), `conservative` rows must not (the reason keeps the pattern off the span
   route for an engine or observability reason).

### 3.2 Numbers

Captures-only population: 820 rows (798 corpus, 22 pcrec-bench), the same 820 the evaluation and the arch note's
C-38 counted. All 820 get a verdict: 781 by the model's walk, 39 from the hand table.

| verdict | reason | rows | of which corpus / bench | byte / utf8 |
|---|---|---|---|---|
| ADMITTED (every group `dead` or `fixed`) | | **456** | 446 / 10 | 430 / 26 |
| declined | `unset-path` | 205 | | |
| declined | `width` | 156 | | |
| declined | `read` (a backreference: `\10` with ten groups) | 3 | | |
| declined, total | | 364 | 352 / 12 | 360 / 4 |

(command: `fixcap_fact.py census census.tsv fixcap_hand.tsv` then `summary`, `fixcap_summary.txt` "== summary".)
Against rev 1 (448): +8, the eight utf8 hand rows `x(\p{L})y`, `x(\P{L})y`, `x(\p{Xwd})y`, `x(\P{Unknown})y`,
`x([^a])y`, `x(.)y`, `x([a\x{e9}\x{4e2d}])y`, `x((?i)[k\x{e9}])y`, each S+1..E-1 by the 2.1 text (rev 1's hand
author applied "the group's width is fixed", which 2.1 does not say). The walked rows are unchanged by the model's
fixes (no census row has the shapes the review's model bugs needed). Delivered groups: none in this population
(compositions are not in the 820; the model cannot read a delivering call).

MOVERS (census option arm): all 456 admitted rows are VM hybrids today (that is the population's definition) and
all 456 move to `RX_ENGINE "dfa"`. Of the 364 declined, 50 have at least one `fixed` group (the VM consumer's reach
inside this population, section 5). The other option arms' movers are in 4.5.

ORACLE: libpcre2 10.46, 456 of 456 admitted patterns checked, 1,330,764 subjects, 1,535,576 matches compared group
by group (step 446,061; PCRE2 loop 447,301; anchored 642,214), **0 mismatches**; every admitted pattern matched at
least once. CONTROLS: `shift` 1,535,576 mismatching matches on 456 of 456 patterns; `alt` 518 admitted (62 rows new
or changed), 202,458 mismatching matches on 60 of them (the two survivors, `(?:()|a)+b` and `(?:a|()|b){9,}c`, are
priority-correct: PCRE2's empty-iteration rule sets the empty-arm group on every match); `count` 9 rows changed,
15,898 mismatches on all 9; `utf8w` 1 row changed (`(k)$`, caseless utf8), 720 mismatches on it. WITNESSES: all 8
as expected (unset-path, width, lookaround `(?!(a))b`, start-reset `a\K(b)`, verb `a(*ACCEPT)(b)` red;
lookaround `(?=(a))a`, read `(a)\1`, callout `(a)(?C1)b` conservative). (`fixcap_summary.txt` "== oracle",
"== controls", "== witnesses".)

STOP-RULE CHECK: 456 is +1.8 % against rev 1's 448 (inside the brief's 10 %) and +11.5 % against the evaluation's
409 (explained in 3.3); the oracle has no mismatch.

### 3.3 Against the evaluation's 409

The evaluation counted 409 `allfixed` of 739 measured with a MACHINE-level reading (the spike's anchored tagged
machine: a tag's value class has one function `s + k` or `e - k` at every accept). This note's fact is STRUCTURAL.
The two disagree in both directions, and both directions are understood:

- Structural admits, machine did not (121): 61 `zeroreg`, 2 `ops`, and 58 the evaluation could not measure (`out`:
  26 read by this model, 32 from the hand table): the machine reads offsets relative to the position where it
  DETECTS the accept (one-byte lookahead vs end of subject give different constants for `(\d+)$`), so it called
  whole-match groups like `(\d+)$` (S+0..E-0) "not fixed". Every one is oracle-checked here.
- Machine admits, structural does not (74): groups fixed only by leftmost-first PRIORITY: `(a+)(a+)` (greedy
  leaves exactly one byte: g2 = E-1..E), `(a|aa)+b` (the `aa` arm is never needed), `(?1)a(a+)b`, `(a*)*` (PCRE2's
  empty-iteration rule sets g1 even on zero bytes). The structural walk cannot see priority; that is the price of
  being engine-neutral and below the engine choice. These patterns are a finish-stage question (section 8), not a
  widening of this fact.

(command: `fixcap_fact.py summary`, the cross-tab block; admitted = allfixed 335 + zeroreg 61 + ops 2 + out 58.)

### 3.4 The residual, layer by layer (rulings R1 (b), R3, R4, R5)

Over the captures-only patterns the evaluation measured: 738 of its 739 are in the 820 and walked by the model (one
is not in this census); command `fixcap_fact.py residual fixcap_census_out.tsv eval_census_out.tsv captures-only`
(section 11; quoted from `fixcap_summary.txt` "== residual", r228 E4). Patterns AND groups at each layer; a `dead`
group counts as resolved.

| layer | patterns | groups | exact? |
|---|---|---|---|
| 1. every group fixed from match start / end (stage 1's DFA route) | 398 | 550 | exact (the model; oracle-checked) |
| 2. MIXED: some groups fixed from start / end, some not | 46 | 48 resolved, 61 unresolved | exact |
| 2'. no group fixed from start / end | 294 | 426 unresolved | exact |
| 3. adding group-boundary / internal-cut anchors (counted, NOT designed): unresolved groups whose both boundaries sit at a fixed offset from some cut | | 197 of the 487 unresolved | exact under this model's cuts |
| 3. still needing a finish after layer 3 | **204** | **290** (every one `unset-path`: an alternation arm or optional repeat decides whether it is set) | exact under this model |

- Tracked positions a finish would carry for layer 3's 197 groups: about 208 cuts (a greedy cover; ESTIMATE). 48
  of those boundaries are fixed text after a cut (the R1 (c) case `(a+)(bc)d`: group 2 starts where group 1 ends).
- WINDOW CLASS (R4; ESTIMATE: the width of the top-level items covering every unresolved group, of the 340
  patterns with any unresolved group): fixed 35, bounded 141, unbounded 164.
- BACKREFERENCED (R5; grep of the pattern text for a backreference spelling): 2 of the 487 unresolved groups sit
  in a pattern that carries one; demand (2.1a) barely moves this population.
- Over all 781 walked rows of the 820 (the 81 outside the measured 739 included; hand rows excluded): layer 1 424
  patterns / 576 groups; mixed 47 patterns (49 resolved, 95 unresolved groups); no group resolved 310 (447); 220
  patterns / 342 groups need a finish after layer 3; cuts 211; 49 fixed-text-after-a-cut boundaries; window class
  38 / 149 / 170.

Reading: start/end anchors alone resolve 54 % of the measured patterns; internal anchors take the residual from
487 to 290 groups; what is left is the `unset-path` class, which needs a finish to know WHETHER a group is set,
not only where. That is the finish stage's real input.

### 3.5 A second population: predicate-shaped patterns (rulings R6, R7; NEVER pooled with 3.2-3.4)

Built by `fixcap_pred.py rows` (52 patterns) from the predicate evidence, read-only (re-walked with the rev 2 model:
the fact output is unchanged row for row):

- J1 / J1C: the eight E-JSONL rows of `docs/dev/lanes/predfind1_evidence/lockstep.py` (rows 7-8 that lane's) as
  whole-line `^row$`. THE ROWS HAVE NO GROUPS: lane fixcap ADDED one field capture per row around the tested value
  (`"svc"[ \t]*:[ \t]*("(?:auth|billing)")`). J1C is the same with the optional whitespace removed (compact JSON;
  added by lane fixcap).
- JA / JB: the k-fold conjunction (k = 2..8) spelled with stacked lookaheads `^(?=row1$)...row_k$`; JA captures
  the consuming row's field only, JB every row's field (groups inside lookaheads).
- BLOW: `docs/dev/pred/graph_form_findings.md` section 6.2's predblow1 CAPTURES rows `(a|b)*(a)(a|b){n}`,
  `(a{0,n})(a{0,n})`, `((\w+)\s){n}` at n = 1, 2, 4, 8.
- F2 / F4: section 6.2's predgraph2 families, `&` spelled `(?=(?:B)\z)`: F2 `[ab]* & ([ab]*)(a[ab]*){k}` (tags
  on the right), F4 `([ab]*)(a[ab]*){k} & [ab]*b` (tags on the left), k = 1..5.

| family | patterns | layer 1 | layer 2 (mixed) | layer 3 resolvable groups | still need a finish | fixed relative to a preceding literal |
|---|---|---|---|---|---|---|
| J1 (field) | 8 | 0 | 0 | 8 of 8 | 0 | 0 (the `[ \t]*` after the key breaks it; the anchor is the end of the whitespace, k = 0) |
| J1C (compact) | 8 | 0 | 0 | 8 of 8 | 0 | 8 of 8 (start = end of `"key":`, + its length) |
| JA (k-fold, one field) | 7 | 0 | 0 | 7 of 7 | 0 | 0 |
| JB (k-fold, every field) | 7 | 0 | 0 | 7 of 35 | 28 groups (inside lookaheads; this model does not resolve them) | 0 |
| BLOW | 12 | 0 | 4 (`(a\|b)*(a)(a\|b){n}`: g2 = E-(n+1)..E-n and g3 = E-1..E-0 fixed; g1 under `*` is unset-path) | 16 of 20 | 4 (that g1) | 0 |
| F2 | 5 | 0 | 0 | 0 of 10 | 10 (lookahead) | 0 |
| F4 | 5 | 0 | 0 | 10 of 10 | 0 | 0 |

Reading: stage 1 resolves NOTHING in this population (layer 1 is 0 of 52): a field sits after a variable-length
prefix of other fields, so neither S nor E anchors it. Layer 3 (group-boundary / cut anchors, R2's declared third
row) resolves every single-field row; with compact JSON the key literal itself is the anchor. This is the case
where the third anchor row matters far more than S and E. FINISH-STAGE RISK (flagged, not designed): the k-fold
`&` with tags on the right grows 2^(k+1) tagged states (graph_form_findings section 6.2, predgraph2 F2 family);
JB's and F2's lookahead-held groups are that case.

R7, untagged machines against today's ceilings (`PCREC_MAX_DFA_STATES_TABLE` 32,000 states; `PREMUL_MAX_ENTRIES`
65,535 cells per premultiplied table). Each row names its source; pcrec's own goto-form artifact has no table, so
its classes and cells are not printed (r228 E5):

| rows | source of the count | states | classes | cells | over 32,000 states | over 65,535 cells |
|---|---|---|---|---|---|---|
| J1 k = 1 (8 rows), pcrec | pcrec `--no-captures` at this tree (`fixcap_pred.py cells`: RX_ENGINE "dfa", goto form, no table) | 52-63 | not printed (goto form) | not printed; bound 63 states x 27 classes = 1,701 | 0 | 0 |
| J1 k = 1 (8 rows), spike | the capspike's UNMINIMISED untagged search DFA (`fixcap_pred.py states`) | 68-94 | 21-27 | up to 2,350 | 0 | 0 |
| JSONL `&`, k = 1..8 | the PROTOTYPE's minimal product (`lockstep.out`; pcrec cannot build it: the lookahead spelling compiles to `RX_ENGINE "vm"`, why "(?=...) at pattern offset 1") | 63, 150, 350, 786, 1,714, 3,618, 8,258, 17,474 | 26-37 | 1,638 ... 63,418 (k = 5), 133,866, 305,546, 646,538 | 0 of 8 | 3 of 8 (k = 6, 7, 8) |
| BLOW n <= 8 (12 rows) | pcrec forward machine (premultiplied) | 3-768 | 2-3 | <= 2,304 | 0 | 0 |
| JA, JB, F2, F4 (24 rows) | pcrec: all `RX_ENGINE "vm"` (lookahead), no DFA to count | - | - | - | - | - |

The binding ceiling for the predicate shape is CELLS, not states: at 37 byte classes the premultiplied table holds
about 1,770 states, so the k = 6 conjunction (3,618 states) already overflows the cell type while staying far under
the 32,000-state limit; only k = 8 passes the ~16k-state reading (at 4 classes). Evidence for [DFA-WIDE-STATES];
no design here.

## 4. The DFA consumer

### 4.1 What changes for an admitted pattern

`RX_ENGINE "dfa"`, `RX_NCAPS` = ngroups + 1 (as today), no VM program, no `RX_ENGINE_WHY` (a DFA artifact carries
none today), the same forward and reverse walks the `--no-captures` artifact runs (the exact NFA is now lowered by
PRODUCT, as the `--no-captures` artifact's is, where the VM hybrid's prefilter used ERASE: 4.2 site 26/27), and on
every reachable success path the groups written from the found span: `caps[g] = {S + ks or E - ks, S + ke or E -
ke}` for a `fixed` group, (-1, -1) for a `dead` one. Under `--engine=dfa` an admitted pattern compiles; a
non-admitted captures pattern still refuses cleanly (D44 item 6's second half).

- OVERFLOW (r228 R8): an admitted pattern whose DFA overflows today's caps (states, cells, the size rungs) takes
  today's fallback: the selection's decline-DFA / size rungs retry onto the VM, which records the groups as today
  (answer-safe; the fact does not change the fallback). Under `--engine=dfa` the overflow refuses as today.
- GIVE-UPS (r228 R10, D158): moving an admitted pattern off the VM removes its step/frame/trail budgets (a DFA
  cannot give up), so a VM give-up (`RX_ERR_STEPS`, `RX_ERR_FRAMES`) on an admitted pattern becomes an answer:
  ONE_WAY, which D158 allows, and caller-observable. The lever twin (4.4) is D158's "denied" build; [GIVEUP-DIFF]'s
  direction check, when built, compares default against the lever and must see give-up -> answer only.
- `--engine=vm` (r228 S6): the VM records captures as today, but its `RX_ENGINE_WHY` MOVES for every admitted
  pattern, from "capture group at pattern offset N" to "--engine=vm" (select_engine.c sets the `--engine=vm` why
  only when no analysis gave one; D75 precedent: `(a){0}b` under `--engine=vm` reads "--engine=vm" today). A
  caller-observable stamp value: its spec hunk is in 4.6, its movers in 4.5.
- WHY MOVERS OUTSIDE THE CAPTURES-ONLY POPULATION (r230 F8, named class): `forces_captures` is row 2 of
  `analyses[]`, so a pattern the VM takes for a capture AND another reason reports "capture group at pattern offset
  N" today. After U4 its WHY moves in three ways, its route never: (a) every group `dead` or `fixed` -> the WHY
  becomes the next row's text (`x(a)(?!.*z)` at `--features all`: "capture group at pattern offset 1" -> "(?!...)
  at pattern offset 4"; `(a)b(?R)?`: -> "(?R) at pattern offset 4"; both read at this tree as the `--no-captures`
  build's WHY); (b) the first group resolved and a later one tracked -> the offset moves to the first TRACKED group
  (section 7's wording); (c) an admitted captures-only pattern whose DFA overflows takes the overflow row's WHY. THE
  CLASS'S POPULATION AT THIS TREE: 914 census patterns are on the VM with WHY "capture group ..." and stay on the VM
  under `--no-captures` (box-queue job `100-main-fixcap3-census`, green, `census.tsv` byte-identical to fixcap2's;
  `awk -F'\t' 'NR>1 && $6=="vm" && $7 ~ /^capture group/ && $9=="vm"' census.tsv | wc -l`; 1,734 have the capture
  WHY in all, 820 of them are the captures-only rows whose `--no-captures` build is a DFA). Their next WHY (the
  `--no-captures` build's, by construct): `\1` 264, `(?<=...)` 160, `(?=...)` 81, `\k<name>` 61, `\g{-1}` 39,
  `(?1)` 38, `(?>...)` 31, `(?!...)` 31, `\2` 29, `(?<*a)` 22, `(?*a)` 21, possessive 20, `(?<!...)` 19, `\K` 14,
  callouts 23, the rest under 10 each, and 1 `dfa overflowed: >32000 states`. HOW MANY OF THE 914 MOVE is a C-fact
  count: the model reads 26 of them (888 hold lookaround bodies with groups, backreferences or calls, outside the
  spike parser; `FIXCAP_SELECT=capvm` fails on the first `call` node), so U3 counts the movers with the C fact (a
  compile census: per pattern, the default WHY at U3's tree against the WHY the U4 rule gives from the listing) and
  U4 re-pins them BY NAME with 4.5's WHY files. Section 7's 40 is the captures-only share only.

### 4.2 Sites (the accepted note's map) this stage touches, and how

| site | stage 1 | how |
|---|---|---|
| 1 `analyses[]` row `captures` | ROW | `forces_captures` returns no constraint when the fact admits the pattern (today: when `PF_KIND_LIVE_CAPTURE` is clear). Its WHY names the first TRACKED group (section 7, `fixcap-why-offset`). Under the lever (4.4) it reads only the `dead` member (delivered groups live), which IS today's answer (2.3: the kind bit is derived from the same record) |
| 2 the override's captures branch, `island_refuse` | RF-2 | the two liveness-blind re-tests read row 1's recorded verdict; without RF-2 `--engine=dfa` would refuse every admitted pattern (D44 item 6's first half crossed, D208 add. 2) |
| 14 the success writers + emit_comb.c's fill | RF-3, then the fill reads the fact | the four writers AND `emit_anchored_match_caps_def`'s loop become one parameterised writer: start/end EXPRESSIONS and the FILL GATE are arguments per caller (r228 S1: the search fill is gated on `ncaps > 1` and a non-VM route; the anchored loop is UNGATED today, emitted on every VERIFY/NOMATCH artifact, `ncaps == 1` included, with its own naming and indent); the fill reads 4.3's table. `emit_match_caps_def` (FILTER form) copies all NCAPS pairs from `_search`, so it inherits the writer (no change) |
| 20 the contract | spec hunks | section 4.6 |
| 25 compound | WIDEN the conjunct (decline) | `a1_attempt_all` declines a part whose artifact reports a `fixed` group; such parts are VM today, so declining moves nothing; admitting them needs a witness and is left for later (section 8) |
| 26 the lowering choice (compile.c:3315) | VALUE moves, no edit | `exact_lo = fit.chosen == ENGM_DFA ? &pcrec_nfa_lower_product : &pcrec_nfa_lower_erase`: every admitted pattern SWITCHES from ERASE (as a VM hybrid's prefilter) to PRODUCT (as a DFA engine), the machine its `--no-captures` artifact already builds. An admitted pattern with a group-free lookaround (`(a)(?=b)`-shaped, groups outside the assertion) now builds a CHECKER PRODUCT where it built an erased superset: U4 carries one such answer witness and section 6's R1 prediction names the class (r228 S8) |
| 27 `fit.chosen` readers that mean "no live captures" | each checked | `--emit-ir` refusal (:3582): reads the verdict (RF-2, carries K188); [NEVER-MATCH] promotion (:3552): AS-IS, its artifacts take 4.3's `unset-loop` row (they never match; r228 S2); `pf->dfa = fit.chosen == ENGM_DFA` (:3965) is the compound part fact read by site 25; `pf->ncaps` (:3968) reads `pcrec_dfa_ncaps` and is right; emit_iter.c (:36, :41): AS-IS, the notempty machine's match is a match of the pattern, so the fill holds (2.1; both retry writers, emit_dfa.c island and DFA retry, call the fill); compound.c (:236): site 25 |
| 28 fact, lever | ROW each | `facts.def` row (2.2); one `harness_levers.def` row (4.4) |
| 29 kit site kind | VALUE moves | for admitted patterns `finish_vm`/`hybrid` flip and the kit's site kind moves off `MF_SK_HYB_PF`; no new fact (a kit seam value event: the kit is told at the build go) |
| 32 test pins | re-pin | section 4.5 |
| 33 `_match_caps` entry rows | AS-IS in shape | VERIFY/NOMATCH still delegate to `_match` (a length); the fill is site 14's writer. No new finish act, no new form (RF-7: named deviation below) |

NAMED DEVIATIONS FROM THE ACCEPTED NOTE (r228 S8), each with the event that brings it back:

- RF-7 (UNCONDITIONAL in the note's Goals): NOT built at stage 1. Its reason is a sixth finish act or an
  `acc_value_kinds[]` value, and stage 1 adds neither: the anchored `_match_caps` reports span groups
  arithmetically through site 14's writer, inside today's VERIFY/NOMATCH delegate. Returns with the finish stage's
  first finish act or value kind.
- RF-4 (PR-4 rides first): NOT built. Its event is "the first OUTPUT field" on `Dfa` (site 10, transition
  operations); stage 1 adds none (no machine changes). Returns with the finish stage's transition operations.
- RF-6 (CONDITIONAL "only on a design that adds no lowering record"): the condition IS met: stage 1 adds no
  lowering record (an admitted pattern takes PRODUCT, an existing record, by site 26's existing ternary), so RF-6 is
  not a unit and the chain stays three-armed.
- RF-1, RF-5, RF-8, RF-9 (conditional): their conditions are finish-stage ones; not built.
- Register row 19 (first-row walker): its emit_dfa.c walkers (`dfa_select`, `pcrec_revend_form`) JOIN on the first
  unit that edits emit_dfa.c, which is U2 (RF-3), per the note's own row; U2 carries them.

Not touched (deferred to the finish stage, which needs them): sites 3-13, 15-19, 21-24, 30, 31, 34, register row 52.
The note's "Stage 1's route (B)" holds trivially: the artifact is a DFA artifact and its finish is arithmetic.

### 4.3 Decisions as declared tables

The fill is a first-match table the parameterised writer reads, at two levels (no if-chain). Artifact level, per
caller (r228 S1, S2, S7):

| row | applies | writes |
|---|---|---|
| `none` | the caller is the SEARCH fill and (the artifact reports no group, `ncaps == 1`, or the route is the VM, `cand_finish_of == CAND_ROUTE_VM`) | nothing (today's gate) |
| `unset-loop` | every group is `dead`; or the artifact NEVER MATCHES (the E2 `never_matches` fact: the [NEVER-MATCH] promotion at compile.c:3552, the `RX_DFA_SCAN "empty"` artifacts); or the caller is the ANCHORED `_match_caps` and `ncaps == 1` | today's UNSET loop, byte for byte per caller (the anchored caller's naming and indent included), with today's `-fcomments` block |
| `per-group` | some group is `fixed` (admission guarantees every group is `dead` or `fixed`) | one line per group from the per-group table below; NO comment block |
| (none applies) | a reachable success path with a `tracked` group | internal error (cannot happen: row 1 admits only `dead`/`fixed` patterns, and a never-matching artifact took `unset-loop`) |

Per group, inside `per-group`:

| row | applies | writes |
|---|---|---|
| `dead` | fact value `dead` | `PCREC_UNSET`, `PCREC_UNSET` |
| `span` | fact value `fixed` | `{base(bs) + or - ks, base(be) + or - ke}` from the writer's S/E expressions |

Byte identity: every artifact that is not a span artifact keeps today's bytes (`none` and `unset-loop` are today's
two shapes, per caller); a never-matching artifact whose groups the fact admits keeps today's UNSET loop (its
success paths are unreachable; it is not a mover). THE `-fcomments` BLOCK (r228 S7; D207 counts comment blocks as
scaffolding): today's block ("every group this artifact promises is reached only through a subroutine call or sits
under a {0}, so no match can set it") stays ONLY on the `unset-loop` shape, where it stays true (a never-matching
artifact's groups are never set either); `per-group` lines carry NO comment. No new or changed comment block, so no
abi event; U4 checks the `-fcomments` bytes of a span artifact and of each `unset-loop` artifact class.

The captures row stays one `analyses[]` row whose applies reads the fact; the finish stage later turns it into a
first-match table over the `tracked` population (section 8).

### 4.4 Observable and forceable (D46)

- OBSERVABLE (r228 R7): D46 item 1 requires the selection be reported in the artifact's reflection surface. At
  stage 1 the selection is BINARY (span-derived DFA or today's VM hybrid), and `RX_ENGINE` reports it (`"dfa"` with
  `RX_NCAPS > 1`, the D75 precedent; under the lever `"vm"`). That is how D46 is met, and how the accepted note's
  register row 7a ("the tagged choice's stamp", DECIDED by D46) is discharged FOR STAGE 1; the row's event is the
  finish stage, where several routes will all read `"dfa"` and a stamp becomes necessary. The `group_offsets` row
  of `--emit-facts` shows which groups are derived and how, but the listing is ADVISORY and not the artifact
  (facts_listing §1¶1), so it is not D46's surface; the identity gate pins it as a test surface only. No new stamp:
  a new `#define` would be scaffolding (an abi event, D76/D94) for a choice `RX_ENGINE` already reports.
- FORCEABLE: ONE test-only lever, a `harness_levers.def` BIT row (`no-group-offsets`, name per D174: what the
  caller sees is "groups not derived from the span"), read by row 1: under it the captures row answers today's
  question (`dead` only; delivered groups live), so the pattern takes today's VM hybrid. It is the timing check's
  twin (section 6) and the gate line of 4.5 (sabotage (7)'s reach) proves it builds today's artifact.
- NO PUBLIC DENY (r228 R3, resolved under D195 by the manager's ruling): D195 admits a public deny only for a
  mechanism that can be SLOWER on real input; the timing gate (section 6) forbids landing a loss (a SLOWER class
  narrows the row or goes to the owner), so no slower class ships and no public flag is added; free public bits
  stay 5. Recorded for completeness, not as a question: should the gate leave an unnarrowable loss that the owner
  accepts as an EXCEPTION (D186), a slower class would then ship, which is D195's own trigger, and the accepted
  note's third outcome (a public `-fno-...` deny, one of the 5 free bits, firing [IFACE-PUSH]; D206 (2)'s
  precedent, "there are plenty of option bits now") is the route at that point. The kill-switch gap D186 addendum 2
  names is real and stated: the lever is refused by `build/pcrec`, so a caller hit by a class found after landing
  has `--engine=vm` (which also drops the prefilter) or `--no-captures` until a deny ships.

### 4.5 Checks and pins

THE MANIFEST: POPULATION AND OPTIONS (r228 S2, S3). The manifest is every captures-on artifact the DFA emitter
writes, keyed by (pattern, option arm), with each group's canonical value; it is produced by the model and
oracle-checked AT THE ARM'S OWN OPTIONS. Three arms, each with the gate that reads it:

| arm | options | rows (this tree) | read by |
|---|---|---|---|
| census | each row's own encoding/flags, `--features all` | the 456 admitted (`fixcap_census_out.tsv`), oracle 0 mismatches | the U3 C-fact agreement; the timing population (section 6) |
| gate | the identity gate's own: byte, no flags, module set std1 (`run_vm_identity.sh` compiles every distinct `pattern` line at defaults) | the census rows with no encoding or flag at their default verdict, plus the 56 option-bearing census rows RE-WALKED at defaults (`fixcap_fact.py gatearm`, `fixcap_gatearm_out.tsv`): 31 admitted (28 compile in libpcre2 at byte, oracle 0 mismatches over 112,842 matches; 3 refuse there), 12 declined, 13 unread by the model at byte (`\p`, code points over 0xff, octal `\400`; r230 F12: rev 2 swapped the two counts against its own committed file) | `run_vm_identity.sh` check (3) |
| today | today's DFA artifacts with `RX_NCAPS > 1`: D75's dead-group patterns (`DEADGROUP_PATTERNS`, 4, compiled at std1 by check (3)) and the 9 capture-bearing `EMPTY_MANIFEST` entries of `run_dfa_stamps.sh` (r230 F5: rev 2 said 13; 9 by compile, below), every one of which REFUSES at std1 | `unset-loop` rows: never movers | the 4 dead-group rows: `run_vm_identity.sh` check (3); the 9 `EMPTY_MANIFEST` rows: a NEW gate line in `run_dfa_stamps.sh` (below), NOT check (3), which skips a both-sides refusal |

At the gate's options, 23 of the 56 option-bearing rows change: 13 become model-unread and 10 change value or
verdict (`x(.)y` utf8 S+1..E-1 is S+1..S+2 at byte; `(a|\x{e9})+$` declined in utf8 is admitted E-1..E-0 at byte;
`(k)$` caseless utf8 S+0..E-0 is S+0..S+1 at byte; command: the join in the lane report). The gate's population is
NARROWER than the census arm in a second way: the gate compiles at module set std1, where about 211 of the 448
rev 1 manifest patterns refuse (r228 MEASURE-6's count, measure lens scratch `measure/comp.py`; not re-measured by
this lane: it needs about 500 compiles, a queued sweep) and so produce no artifact. r230 measured the rev 2 gate
population (415 option-free census admits + 31 gate-arm admits = 446) at the gate's options: 210 of 446 REFUSE at
std1 and 236 compile (at `--features all`, 3 refuse); U4's gate prints that std1 refusal count (the manager's
ruling). The gate therefore ACCOUNTS EVERY ROW of the gate arm as exactly one of {ASSERTED, REFUSED, UNREAD} and
fails if the three do not sum to the arm's row count (a row silently dropping out of extraction moves no count
otherwise, r230 F7), and it bounds each in the direction that catches the K35 failure, the CHECKED population
shrinking:
  - ASSERTED, FLOORED: gate-arm admitted rows compiled at std1 and asserted off the VM with exactly their values in
    the listing (236 at this tree, r230's measurement; U3 re-measures it at U3's tree and pins that number), and
    every off-VM group-promising artifact on the gate or today arm (both directions);
  - REFUSED, CEILINGED (pinned exactly, so a growth reads red and a shrink is re-pinned on purpose): the rows
    refused at std1 (210 at this tree), printed;
  - UNREAD, PINNED EXACTLY BY NAME: the 13 rows with no model verdict at byte, in a gate list (`fixcap_gatearm_out.tsv`'s
    `unread` rows).
Rev 2's "each floored" floored REFUSED and UNREAD, the wrong direction: a shrinking checked population raises them.
THE TODAY ARM'S OWN GATE LINE (r230 F5): `run_dfa_stamps.sh` already compiles every `EMPTY_MANIFEST` entry at
`--features all` (where the 9 capture-bearing rows exist) but asserts only `RX_DFA_SCAN "empty"`. U4 adds one line
there: for each `EMPTY_MANIFEST` entry with `RX_NCAPS > 1`, the artifact carries today's UNSET loop and NO
`per-group` line, and their count is pinned at 9, printed, with its extraction in the script (the `RX_NCAPS`
stamp of the compiled artifact, never a regex over the pattern text). Sabotage row (12) is its reach. Measured at
this tree (box-queue job `100-main-fixcap3-census`, green: `build/pcrec --features all -p rx --pattern P` over the
310 entries extracted from the `EMPTY_MANIFEST` literal; `RX_NCAPS` from the `.h`, `RX_ENGINE`/`RX_DFA_SCAN` from
the `.c`): 310 compile, every one `RX_ENGINE "dfa"`, `RX_DFA_SCAN "empty"`; 9 have `RX_NCAPS > 1`: `((?*[ab])z)`,
`((?*a)z)`, `((?=[ab])z)`, `((?=a)z)`, `(?<g>\w\b)(?&g)?x`, `(a)\b(b)` (NCAPS 3), `(a+)\b(?1)`, `(ab)(?<=a)c`,
`(?(DEFINE)(?<g>a\z))x(?&g)b`. Rev 2's and r228's 13 is not reproduced by any extraction this lane found; 9 is the
pinned count. `run_recursion_identity.sh` compiles with `--features all`
and its own flags: its elision control's `ELIDED_PATTERNS` STAYS the four D75 shapes (it tests `A_REP{0,0}`; r228
R6), and its comparisons (A) and (B) are re-pinned (below). A disagreement between the C fact and any arm is
resolved by NAMING it, never by regenerating the manifest from the C fact (learnings §3: a control that shares a
source with what it controls). The manifest's hash is pinned with the timing check's frozen rule (section 6).

- Answer identity: every admitted corpus pattern's `.rxt` expectations are already libpcre2-verified; `make test`
  runs them on the new artifact. `make test-axes` with `--engine=dfa`: admitted patterns now compile; their
  refusal lines leave `REFUSAL_PATTERN`'s captures entry (re-read, not widened). The `.rxt` harness compares
  `_match_caps` with `_match_caps_in` only, not with expectations (tests/harness/driver.c), so the anchored entry's
  VALUES are checked by `tests/anchored/run_anchored_diff.sh` §2 (below), not by `make test`'s corpus.
- Witness `.rxt` rows (expectations via `tests/lib/p2gen.py` against libpcre2): at least one per fact shape that
  reaches a different writer row or arithmetic arm: S-fixed, E-fixed, mixed S..E, last-iteration, fixed repeat
  count, zero-width body under a varying count (`a(?:())+b?`), utf8 2/3/4-byte class, utf8 variable-width group
  between fixed text (`x(.)y`), caseless utf8 ADMIT with a Kelvin subject (`(?i)x(k)y`, g1 = (1,4) on `xKy`),
  caseless utf8 DECLINE (`(?i)k(a)k`: fold-wide text on BOTH sides, stays VM), a non-ASCII 2-to-3-byte fold
  (`(?i)\x{23a}(a)b?` utf8 DECLINES; `(?i)x\x{23a}(a)` admits E-1..E-0, never S+3), dead + fixed mixed, a group-free
  lookaround (`(a)(?=b)`: the checker product of site 26), `_match_caps` entry, find-all with an empty match
  (notempty retry), `--engine=dfa` compile. Delivered groups (r228 A1): the three [DD-13b.W1.3] targets of
  `tests/rxtsource/fixtures/deliver_forms.rxtin` (`selfcall`, `sitecall`, `flatcall`: stay `RX_ENGINE "vm"`,
  NCAPS 6; the listing shows g1..g3 `dead` (the callee's groups under the injected `{0}`) and EXACTLY g4, g5 (the
  call's `deliver_to` slots, the rows the caller reads) `tracked (read: delivered)`, r230 F1; `plaincall`,
  non-delivering, stays `"dfa"` NCAPS 2) are U3 listing witnesses and U4 route witnesses. THE `{0}`-CALL CLASS
  (r230 F2): U3 adds the fixture `tests/rxtsource/fixtures/deliver_zerocall.rxtin` (the same `piece` definition,
  exported `kept, other`; target `zerocall` = `x(?:(?&s=piece)){0}y`, target `zerocallplain` =
  `x(?:(?&piece)){0}y`), asserting for `zerocall`: `RX_ENGINE "dfa"`, `RX_NCAPS 6`, rows `s.kept` 4 and `s.other`
  5, the listing g1..g5 all `dead`, and the derived kind bit CLEAR (today's predicate's answer; measured at this
  tree with the fixture in lane scratch: `"dfa"`, NCAPS 6, those two rows); `zerocallplain` `"dfa"` NCAPS 2. It is
  the reach of sabotage row (10) (below). A new `.rxtin` moves the rxtsource census, so U3 runs `regen_pins.py` (STRUCK: the premise is vacuous, section 12 item 3). Then `regen_pins.py` (the three population pins) and
  `AXES="--engine=dfa" SKIP_ORACLE=1 bash tests/axes/run_axes.sh` on the new files.
- Re-pins and rewritten checks (each a reader of "DFA + NCAPS > 1 = dead groups", found by grep; r228 S4, R2, R6,
  S6):
  - `tests/codegen/run_vm_identity.sh` check (3) (the arms above; its header item 3 re-worded) and
    `tests/codegen/run_recursion_identity.sh` (comparison (B) `FILEPIN` re-pinned to U4's last `src` commit at the
    same `abi`, D207; comparison (A) `ABASEPIN` re-pinned in the same change, D136 addendum [RECID-A]: U4 moves the
    call-free program region of the admitted patterns on purpose; its `--engine=vm` axis moves by the WHY stamp, 4.1).
  - `tests/codegen/run_codegen_tests.sh` [M4.4]: D42 item 2's OWN check ("RX_NCAPS>1 must imply the VM engine") on
    `a(b|c)+d`, which the fact ADMITS (E-2..E-1): rewritten to "RX_NCAPS > 1 on a DFA artifact implies every group
    is `dead` or `fixed` in the listing and the artifact is on the manifest" (D42 item 2's addendum, 4.6).
  - `tests/codegen/run_anchored_match.sh` §3: it PINS the ungated anchored loop on `foo[0-9]+bar` (RX_NCAPS 1);
    that loop is kept (the `unset-loop` row's anchored case), so the pin stays; its header premise ("RX_NCAPS > 1
    on a DFA artifact means every group above 0 is PERMANENTLY unset") is re-worded.
  - `tests/codegen/run_nomatch_caps.sh`: its reach block counts `engine == dfa && ncaps >= 2` as "DFA dead-group
    artifacts" with a floor of 24; span artifacts would meet that floor (K35): the count is SPLIT by fact value
    (dead-only vs span), each floored, and admitted witnesses (S-fixed, E-fixed, last-iteration) join its W list:
    the K78 contract it drives (all NCAPS pairs written on success, untouched on failure) is the new writer's
    contract, so it is also U4's cheapest answer witness.
  - `tests/anchored/run_anchored_diff.sh` §2: its `CAPS_WITNESSES` are eight dead-group patterns; admitted
    witnesses (S-fixed, E-fixed, last-iteration, mixed dead + fixed) join, and it compares the unwrapped anchored
    form's array with `-fno-anchored-dfa` search-and-filter slot by slot: sabotage (6)'s reach.
  - `tests/codegen/run_ir_listing.sh`'s byte-neutrality goldens compile `--engine=vm`: four fixtures the fact admits
    move their `engine vm forced by:` line (`1ebcdd80.ir` `(a*)b`, `579738e9.ir` `(a*?)b`, `1c8b0fb5.ir`
    `(ab){2,3}c`, `b936fffc.ir` `(^a$)`): re-pinned (4.1, S6).
  - The files naming "capture group at pattern offset" (19 at the arch note's census; each mover re-pinned, never
    bulk-replaced; the WHY rewording of section 7 moves the 40 declined patterns whose first group is resolved),
    `tests/bench/compare/floors.tsv` floor j (its premise "capture-bearing forces the hybrid" changes for admitted
    patterns), the facts-listing pins (a new row), the start-readers census if any start-state reader moves (it
    should not: no machine changes).
- SABOTAGE: new rows (ids from the range the build brief names), each with a reach line naming a REACHABLE success
  site (never a never-matching artifact, r228 S2): (1) an S/E offset off by one in the walk's arithmetic; (2) the
  alternation arm not marking `unset-path` (admits `(a)|b`); (3) the repeat's last-iteration rule dropping the
  `(count - 1) * width` term; (4) the utf8/caseless class arm reading code points as bytes or ignoring the node's
  caseless bit (the E2 invariance must fire); (5) the writer's `span` row writing UNSET (reach: an admitted
  corpus witness's `_search`); (6) `_match_caps`'s fill not reading the writer (reach: `run_anchored_diff.sh` §2's
  admitted witnesses; the `.rxt` driver cannot see it); (7) the lever ignored by row 1 (reach: ONE gate line, in
  `run_vm_identity.sh`, that compiles each census-arm manifest pattern under `--harness=no-group-offsets` with
  `build/pcrec-harness` and asserts today's route: `RX_ENGINE "vm"`, WHY "capture group ...", the census's
  prefilter); (8) the `lookaround` reason dropped (admits `(?!(a))b`; reach: the U3 C-fact/manifest comparison and
  a witness `.rxt` row); (9) the delivered arm dropped from `dead` (admits deliver_forms `selfcall`; reach: its
  route witness); (10) the delivered row keyed on the callee's `deliver_from` groups, or collected outside the
  pruning walk (r230 F1, F2; reach: the `selfcall` listing witness, whose `tracked` set moves off g4, g5, and the
  `zerocall` fixture, which moves dfa -> vm); (11) the `start-reset` reason dropped (r230 F6; reach: `a\K(b)` and
  `(a)b\K` compiled at `--features all`, where `\K` compiles (the census arm, the timing arms and
  `run_anchored_diff.sh` all build there): today `RX_ENGINE "vm"`, WHY "capture group at pattern offset 3" and "...
  offset 0"; with the reason dropped the groups read `fixed`, so WHY moves to "\K at pattern offset 1" / "... 4"
  (the text the `--no-captures` build shows at this tree); the gate asserts the WHY stamp and the listing's
  `tracked (start-reset)`); (12) `unset-loop`'s never-match clause dropped (r230 F5; reach: the today-arm gate line
  below, which goes red on a `per-group` line in a never-matching artifact). `\K` is refused only at std1 ("requires
  module 'match-start-reset'"); rev 2's sentence that a row "would reach nothing" was true only there and is struck.
  Plus re-runs of every row anchored in the edited
  functions (`scripts/anchor_map.py` at this tree): `emit_dead_group_fill` S510; `emit_search_success` S788;
  `emit_anchored_match_caps_def` S190; `pcrec_has_live_capture` S174; RF-3's own list (S190, S235, S3031, S510,
  S788, S82, S439, S1135, S1144, S221); RF-2's neighbours S3035, S40; `forces_captures`, `pf_check_e1`,
  `pcrec_pattern_kinds`, `a1_attempt_all`: 0 rows each. `python3 scripts/m6read_check_sab_anchors.py`,
  `tests/ci/cloud_population.sh`, `check_sab_reach_arms.py --selftest` run per the boilerplate.

### 4.6 Spec hunks (D80), in the consumer's change

The list is FOUND BY GREP, not by hand (D94's lesson; r228 R1): U4 runs `grep -rnE
'NCAPS|forces the VM|cannot run captures|needs captures|captures is refused|refuses a pattern with captures'
docs/spec docs/guide lib cli README.md` and gives every hit a hunk or a stated "unchanged". At this tree the grep's
substance is:

- match_api §5¶3 ("A DFA artifact always has `<PREFIX>_NCAPS 1` ... so `<PREFIX>_NCAPS > 1` implies the VM
  engine"): already stale since D75 (`(a){0}b`); rewritten: `<PREFIX>_NCAPS` is the pattern's group count + 1 on
  any captures-on build, whatever the engine; a DFA artifact reports groups that are dead or a fixed function of
  the match span.
- match_api §5.4¶3 ("A named group forces the VM on a captures-on build, so a delivering row is never on a DFA
  artifact"): false for admitted named groups (`a(?<b>b|c)+d`, the paragraph's own example, is admitted
  E-2..E-1); rewritten: a delivering row is on a DFA artifact when its group is span-derived.
- match_api §6¶3 (`ncaps` "pinned to `1` on any DFA or `--no-captures` build"; "the two coincide ... on a VM,
  captures-on, single-pattern artifact"): rewritten as §5¶3 (and the coincidence holds on a span-derived DFA
  artifact too).
- match_api §6.3.3 (`<PREFIX>_ENGINE_WHY`): under `--engine=vm` an admitted pattern's WHY reads "--engine=vm"
  (4.1); for a captures pattern that stays on the VM the WHY names the first TRACKED group (section 7). ¶2's "the
  construct that forced the VM" then stays true and is not reworded.
- match_api §3.3¶1: unchanged in substance (`caps_out[k]` is group k); a sentence that on a DFA artifact the
  groups come from the span.
- pattern_language §4.5¶1 ("a DFA, which cannot run captures"; "A capture-bearing pattern under `--engine=dfa`
  without `--no-captures` is refused"): rewritten to the admission rule.
- tuning §2.11, the dial table's `--engine` row ("GATE 2 (`--engine=dfa` refuses a pattern with captures)"):
  rewritten to "refuses a pattern with a tracked group".
- `lib/pcrec.h`'s NCAPS comment ("`<PREFIX>_NCAPS` is 1 on any DFA-compiled artifact ... `> 1` implies the VM
  engine"): rewritten to the same rule.
- cli.md §1.13¶1's `--engine=dfa` refusal paragraph and the refusal text (RF-2's hunk).
- `docs/spec/facts_listing.md`: the new row, its value grammar and the CANONICAL SPELLING sentence of 2.1.
- Guide tier (points, never restates): `docs/guide/tuning-and-limits.md` ("only falls back to the backtracking VM
  when a pattern actually needs it (captures, ...)") and README.md's same phrase: "captures whose groups are not a
  fixed function of the match".
- decisions.md: D42 item 2 and D44 item 6 each get an addendum pointing at D208 add. 2 (the text that becomes
  stale; D42 item 2's own check is rewritten in 4.5); D163 addendum 3 AGREES (it already names fixed-margin
  captures as derivable) and gets a pointer; client 7's "a DFA part produces no group spans" gets a note that it
  no longer holds for span-derived groups (compound declines them at stage 1, site 25).
- APPROACH.md's feature table ("VM (or tagged-DFA later)"): a clause for span-derived groups.

### 4.7 K188

RF-2 lands here, so K188 (the `--emit-ir` refusal on a DFA-routed pattern always citing "every capture slot it
promises is permanently UNSET", docs/dev/known_issues.md) is fixed in RF-2's unit: the refusal reads the recorded
verdict and gives one of three explanations (no capture slots; every slot dead; every slot dead or derived from
the match span). Its BUG ROWS (D203 add. 1): the CLI test that pins the text for `abc`, `(a){0}b` and an admitted
pattern.

## 5. The VM consumer

What it would be: the VM program skips its capture SAVEs (and their trail entries) for `fixed` groups and writes
them at success from the attempt's S and E; `dead` groups are already free. It applies to every VM artifact,
including a VM chosen for another reason and `--engine=vm`.

Separable: YES. It reads the same fact through the same accessor and touches only `src/gen/emit_vm.c`
(`vm_count_slots`, the save emission, the success write) plus the fact's `tracked` reasons that matter only to
it: `callout` (a callout reads live slots mid-match), `read` (a backreference, condition or delivering call reads
the group), `start-reset` (`\K` moves S). Its own gates: answer identity under `--engine=vm` over the corpus;
VM-program byte movers named by the census and the identity gate's (B) re-pinned; the VM stamps that count slots
or frames (`RX_TRAIL_FRAMES`, `RX_RESUME_FRAME_SIZE`) move, a caller-observable change with its spec hunk; a
class-pure timing check VM against VM (D119 addendum).

Recommendation: DESIGNED here, NOT built in stage 1 (D77, build under measurement). Reasons: (1) for an admitted
captures-only pattern the DFA consumer already removes the VM, and there is no VM-hybrid population left to skip
its finish (a pattern whose DFA overflows has no prefilter either); (2) the remaining reach (VM-resident patterns
with SOME fixed group) is unmeasured: in this census 50 of the 364 declined captures-only rows have at least one
`fixed` group (`fixcap_summary.txt`), and of the 914 patterns the VM takes for a capture AND another reason the
model reads only 26 (888 are outside the spike parser: lookaround bodies with groups, backreferences, calls); (3) a
SAVE is a store, and the cost that matters is the trail inside backtracking loops, which no measurement has
isolated. Trigger to charter it: after stage 1 lands, the fact's listing row counts the VM artifacts with a `fixed`
group over the corpus and bench (a compile census, no timing); if that population is material, a
micro-measurement of a save-heavy class (a fixed group inside a backtracking loop) decides the build. When built,
it reads the same per-group record `vm_count_slots` would read for "no SAVE for this group" (2.3's general form;
the PLAN row's text is in the lane report).

MIXED PATTERNS (R1 (b)): the VM consumer's rule is the general one of 2.1a: the VM saves only the groups in
`to_find`; every `fixed` group is written at success, and NOTHING ELSE is (r230 F1): a delivered destination is
`tracked (read: delivered)`, so it is in `to_find` and the delivering call's trailed retention copy into it is
never overwritten; a `dead` group gets no success write from this consumer (today's code is left as it is: the
callee's own exported groups, `dead` to the caller, are still saved and restored around the call). Keying the
delivered row on group occurrences instead of `deliver_to` would have marked the `deliver_from` copies tracked and
let this rule write (-1, -1) over the retention copy. Its population inside the captures-only set is section
3.4's layer 2: 46 mixed patterns of the measured 738 (48 groups it would stop saving), beside the 398 all-fixed.

## 6. The timing check (gates the landing; D186 + D206 addendum 4; D119 addendum)

ARMS (one variable). CLASS-PURE at the ARTIFACT level: the new artifact (captures on, groups from the span) against
today's capturing VM for the SAME pattern, the same compiler, the default build vs the same build with
`--harness=no-group-offsets` (`build/pcrec-harness`), BOTH arms at the census's feature set `--features all` (r228
M6: at the default feature set about 211 of the patterns refuse to compile at all). Never against the
`--no-captures` DFA as a verdict. The lever moves the engine, the prefilter machine (hybrid vs one DFA find), the
walks, the entry bodies and, for 32 of the 456 (prefilter `none` today, `fixcap_regimes.py`), the old arm's whole
strategy: the check is a GATE, not an attribution. A SLOWER cell is decomposed before any narrowing by a third,
INFORMATIONAL arm, the `--no-captures` DFA of the same patterns (it isolates the span fill from the engine swap);
the third arm never decides a verdict. Sabotage row (7)'s gate line (4.5) proves before the bench runs that the
lever arm IS today's artifact (a dead lever would time new against new and read "parity").

GRAIN AND SIZING: OPEN, AWAITING pcrec-bench I-187 (r230 F3, F9; the manager's ruling: section 6 states both
candidate grains and freezes nothing that depends on the choice before the bench's answer is quoted here). What rev
2 got wrong (r230 F3, read from the floor's PRODUCER, pcrec-bench `reduce.py` `reduce_set_cell`, keyed `(pattern_id,
regime, form)`): the bench's set-grain cell is ONE PATTERN, per trial the sum over that pattern's subjects; x1.044
(D206 addendum 4) is the p95 |d| over 684 such one-pattern cells (b154: "689 pcrec-auto cells in 7 sets"), grouped
by set for reporting. Rev 2 made a cell a SET OF PATTERNS summed, a time-weighted sum that dilutes exactly the
short, cheap patterns R4 names as the risk, and applied one floor to noise scales none of which is the measured one.
The two candidates (I-187 Q1 asks the bench dev which; the choice is recorded here verbatim from the bench's
outbox before any rule below is frozen):

| candidate | the cell | the floor | the risk classes | what it costs |
|---|---|---|---|---|
| (a) per-pattern set-grain cells | one admitted pattern x regime x length, per trial the sum over its subjects: the grain x1.044 was MEASURED at | x1.044 as measured, with the bench's stratum / multiplicity treatment for ~456 patterns x 6 regimes judged at once (its own rule, quoted from the bench, not restated here) | each named risk class (below) is a stratum whose members are each judged; a class verdict is the bench's stratum rule over them | the most cells: up to ~2,500 judged cells before lengths; sizing is Q2's |
| (b) multi-pattern cells | a set of patterns (source x encoding x regime x length, as rev 2), per trial the sum over every pattern's subjects | a floor MEASURED AT THAT GRAIN by an A/A census (same program both arms, the same cell list, before the window), never x1.044 borrowed | each named risk class is ALSO its own judged per-pattern guard (a class cell judged at (a)'s grain), so a time-weighted sum cannot hide it | fewer cells; one extra A/A census to set the floor |

WINDOW COUNT: OPEN (awaiting I-187 Q2). Rev 2's "about 53 min" priced 20 s per arm per cell, but the bench's
`--budget` is a PER-TRIAL calibration cap (`--trials 5 --budget 20` in b154: up to 100 s per arm per cell, r230
F9), so 40 cells were up to about 4.4 h before extras and re-runs, and candidate (a) multiplies the cell count.
The window count is fixed from ONE dry `quick` of one cell (the bench session's run, at its call) and the chosen
grain's cell count, then frozen with the rule, before data. What is fixed now, whatever the count: the PRECEDENCE
of the reserved window (r230 F13): a reserved window serves, in this order, (1) a re-run of a VOID window (row
0), (2) row 3's re-runs, (3) the narrowed re-time (NARROWING); if one reserved window cannot hold all three, the
later consumers take the next window, and an outcome still unresolved after the frozen count goes to the owner as
an exception (D186).

NAMED RISK CLASSES (the predictions below name them; r230 F4; each is its own judged cell or stratum under either
grain, defined by a STATED FACT of the pattern so its membership is computed, not chosen): (i) the GROUP-FREE
LOOKAROUND class in R1 (an admitted pattern with a lookaround node outside every group: its exact NFA now lowers by
PRODUCT, not ERASE, 4.2 site 26; 20 admitted corpus-byte patterns at fixcap2's census); (ii) the SHORT FIXED-WIDTH
class in R4 (an admitted pattern whose match width is fixed, lo == hi, at most 16 bytes, read from the E3 `width`
fact at the frozen tree; a text approximation, no unescaped `*`, `+`, `?`, `|` or `{n,` and at most 24 pattern
bytes, gives 85 corpus byte, 3 bench byte, 18 utf8 at this tree; the frozen list is the fact's); (iii) the 32
prefilter-`none` patterns (the old arm's whole strategy differs, 4.2), in every regime they reach.

REGIMES and their populations (r228 M3; counts by `fixcap_regimes.py` over the 456, `fixcap_summary.txt`; rev 3
prints each regime per (corpus byte | bench byte | utf8) cell, r230 F13):

| regime | what it stresses | population (corpus byte / bench byte / utf8) | prediction (before data) |
|---|---|---|---|
| R1 find-first, sparse (one match near the end of the subject; filler of bytes the start set excludes), 256 and 4,096 B | the forward scan | the 425 with a filler (31 match the empty string: no filler exists for them): 389 / 10 / 26 | parity, except RISK CLASS (i), the group-free lookaround, whose exact NFA now lowers by PRODUCT not ERASE (4.2 site 26): a different machine, either direction |
| R2 find-all, dense short matches, 4,096 B | per match: reverse walk + VM finish vs reverse walk + arithmetic | all 456: 420 / 10 / 26 | faster; the prior class timing is D142's det_all skip, x1.13 on a match-dense synthetic, with M-B's caveat that per-call overhead dominates 5-93 byte literals: expect the gain to shrink as matches shorten |
| R3 long matched span, 256 and 4,096 B | today's VM finish over the span vs nothing | the 105 with an unbounded quantifier, an UPPER BOUND (a `*`/`+` inside a class still counts; rev 2's 112 also read the relative call `(?+N)` as `+`), 16 of them lazy (the leftmost match may stay short): 101 / 0 / 4 | faster |
| R4 anchored `_match_caps` at a matching position: the bench's call-stream position form (`--anchor-explicit`), not its whole-subject `match` regime | today's anchored VM run vs the DFA `_match` table walk + fill | all 456: 420 / 10 / 26 | RISK CLASS (ii), short fixed-width patterns: the VM's direct code may beat a table walk; a possible SLOWER class, stated before data |
| R5 no match, 256 and 4,096 B | scan only | the 425 with a filler: 389 / 10 / 26 | parity (D142: x1.00 sparse) |
| R6 find-all with empty matches | the notempty retry machine vs the guarded VM matcher | the 31 that match the empty string: 31 / 0 / 0 | parity to faster |

EMPTY-BY-POPULATION cells (named in the frozen cell list with their count, so an empty cell is told apart from a
cell dropped by mistake; r230 F13): R3 bench byte at both lengths (0; rev 2's one member was the `(?+1)` false
positive), R6 bench byte (0), R6 utf8 (0). They are recorded "empty by population", not "not reached".

THE CELL LIST (frozen only after I-187, with the grain): it COUNTS EVERY TIMED CELL (r230 F11): the judged byte
cells, the advisory utf8 cells, the risk-class cells or strata (i)-(iii), the A/A cells, the positive controls and
the third (decomposition) arm's cells, each with its population and its timing cost from the Q2 sizing.

CONTROLS AND TIER (r230 F11; independent of the grain, so stated now):
- TIER: the judged records run at the bench's PINNED tier (both testees built from the landing branch at a pinned
  commit, the quiet pre-flight on, `measured` status required), the tier x1.044 was measured at. If the bench
  answers that a lane commit cannot be pinned, the gate states the cross-tier borrowing in the frozen file and row
  0's A/A cells run per (regime, source, encoding) in the judged arms' own slot order.
- PASS ORDER: the two role-swapped passes run in opposite arm order (A then B, then B then A), so a monotone drift
  over the window does not read as a loss in both.
- NULL: A/A cells (the same program both arms) per (regime, source) for byte AND per regime for utf8, so row 5's
  utf8 band exists in the window.
- POSITIVE: two cells: the gross control (one byte set timed OLD at `-O2` vs OLD at `-O0`, must read SLOWER), and a
  NEAR-FLOOR control (OLD against OLD plus a fixed per-call extra work sized in the Q2 dry run to a loss of about
  x1.06-1.10 on that cell), which must read SLOWER under the frozen rule: it shows the gate RESOLVES a loss just
  above the floor, not only a gross one.
- RECORD STATUS: a judged record whose status is `inconclusive-load` VOIDS its cell (re-run under the window
  precedence); `inconclusive-spread` is row 3.

FROZEN VERDICT RULE (stated before any data; mirrors the bench rule's rows 1-3, D206 addendum 4 / checkers.md; the
manifest's hash, the cell list and this rule are pinned together in one committed file before the window; the rows
are grain-independent; the floor F is x1.044 under candidate (a) and the A/A-measured floor under (b), fixed with
the grain):

| row | applies | verdict |
|---|---|---|
| 0 | an A/A cell shows |d| above F on a byte cell, or either POSITIVE control does not read SLOWER | the window is VOID (the floor is not moved); re-run under the window precedence |
| 1 | a NAMED CLASS has no cell: a regime x length x source x encoding cell, OR a named risk class (i)-(iii) (the bench's row 1: "a mover class the design names as a RISK ... with NO cell"), other than the frozen list's empty-by-population cells | "not reached": the landing WAITS for its cell, or the owner waives the class by name |
| 2 | a judged byte cell's two role-swapped passes BOTH show NEW median > OLD median + OLD IQR AND NEW/OLD > F | SLOWER |
| 3 | a judged cell's record carries the harness's `inconclusive-spread` status (the bench's row 3, its trial-agreement net), or the two passes disagree (one SLOWER by row 2, the other not) | re-run once under the window precedence; if still so there, DIRECTION-AWARE (r230 F10): counted SLOWER iff NEW's median > F x OLD's LOWER QUARTILE in both passes; otherwise not SLOWER, reported with its spread (a bimodal OLD arm, the VM's known shape, cannot fail a cell whose NEW arm is faster) |
| 4 | (rev 2's pooled cell, DELETED, r230 F4: a pooled ratio is a weighted mean of the cell ratios and cannot fire unless some cell already exceeds F) | a uniform loss below F on every cell is ACCEPTED under D186 (it is inside the measured noise by construction) and REPORTED: the per-regime pooled ratio is printed, never a verdict |
| 5 | a utf8 cell | ADVISORY: judged against the window's own utf8 A/A band (the record's utf8 null p95 is 9.2-11.3 %, D206 addendum 4; no frozen utf8 floor exists); a utf8 loss beyond its band goes to the owner as a report, it does not gate |
| 6 | otherwise | not SLOWER |

LANDING: the check passes iff no judged byte cell, no risk-class cell or stratum and no regime is SLOWER AND row 1
reports no unwaived "not reached" class. AN ALL-PARITY OUTCOME LANDS (r228 R9, the manager's ruling: D186 governs,
the owner's tag-loss-bar answer "A" is the D186 bar, a choice change with no regime losing beyond the frozen noise
floor; the reason is the MANAGER'S READING, reported to the owner: D208 addendum 6 makes stage 1 the baseline the
later stages are timed against, and moving the admitted patterns from the VM hybrid to the plain DFA route is a
simplification; D119 item 4's measured-gap bar applies to speedups justified by speed alone). No mean is reported
as a verdict.

NARROWING (r228 M2). Admission is per ARTIFACT, and an artifact carries every entry: stage 1 cannot route one entry
(R4's `_match_caps`) to the VM while another (R2's `_search`) takes the span route. So a SLOWER cell narrows the
admission row by a condition on STATED FACTS of the pattern (a width bound, a literal-prefix length, a group count),
chosen after the third arm's decomposition names the mechanism; the narrowed row is re-timed on the narrowed-out
and the kept classes under the same rule, under the window precedence (third consumer, after a void re-run and row
3's re-runs). A loss confined to R4 on patterns that gain on
R2/R3 is NOT traded against those gains: it narrows those patterns out, or goes to the owner as an explicit
EXCEPTION with both sides shown (D186). Add. 4's pre-registered probe on long spans inside a capturing loop is moot
at stage 1 (no register write per iteration exists).

FROM THE BOX: a cleared timing window, the dev box quiet (the bench's quiet gate; Steam/VS Code checked by presence
and the owner reminded), the bench's harness building both testees from the landing branch (scratch tier). Nothing
is timed by this lane.

## 7. Resolved questions (r228 manager rulings; no owner question remains from this note)

- `fixcap-deny`: RESOLVED under D195 (4.4): the test-only lever, no public flag; free public bits stay 5.
- `fixcap-why-offset`: the manager's answer-free wording choice. PROPOSED WORDING: for a captures pattern that stays
  on the VM, `RX_ENGINE_WHY` names the first TRACKED group ("capture group at pattern offset N", N the offset of
  the first group whose fact is not `dead` or `fixed`), so the stamp stays what match_api §6.3.3¶2 says it is ("the
  construct ... that forced the VM") and ¶2 needs no hunk; it moves the WHY of the 40 declined patterns whose
  first group is resolved (`(z(ab)*y)`: offset 0 -> 2; `((a|ab){0,4}c)`, `((|a){2,4}c)`,
  `\b(ab|cd)\b.{0,2}\b(ab|c)\b`; 37 by r228 RULING-4 over rev 1's census, plus the three `\10`/`\12` backreference rows whose leading groups the re-derived hand table resolves; count: declined rows of `fixcap_census_out.tsv` whose first value is not `var:`), re-pinned with 4.5's files. The 40 are the CAPTURES-ONLY share; the capture-plus-other-reason class (914 patterns at this tree, 4.1, r230 F8) moves its WHY too, counted by name with the C fact at U3. Under
  `--engine=vm` an admitted pattern's WHY becomes "--engine=vm" (4.1, the D75 precedent). Keeping the first group's
  offset instead would make the stamp false for those 40 against ¶2 and need a ¶2 rewording; this wording is the
  smaller contract change.
- `tag-cap-dial` (D208 addendum 5, "to be confirmed at the design round"): NOT APPLICABLE at stage 1 (no tag cap
  exists: stage 1 builds no tagged machine and no new cap); the owner's confirmation of main's reading stays OPEN
  and is carried to the finish-stage design.

## 8. Left open for the finish stage (constraints named, not decided)

- The fact's `tracked` population is the finish stage's input; this note does not split it (`zeroreg`/`ops` are
  machine-level classes, not values of this fact). The finish stage may add a machine-level admission (the 74
  priority-fixed patterns of 3.3 surface there as zero-operation finishes), never by widening this structural
  fact.
- The success writer's per-group table (4.3) gains a row for a register or final-state source when a finish
  exists; its S/E-expression interface is chosen so that row is an addition.
- The captures row becomes a first-match table (span-derived / finish / VM) at the finish stage; stage 1 writes it
  as one condition. The finish stage also brings back RF-4 and RF-7 (4.2) and register row 7a's stamp (4.4).
- Compound parts with derived groups (site 25) stay declined; admitting them is a witness-gated widening.
- The post-stage-1 tree is the finish stage's timing baseline (the owner's "even footing").
- THE SET STILL TO FIND (R1 (a), R5): a finish tracks only `to_find = demanded - resolved` (2.1a) and fills the
  rest arithmetically; both demand writers (today's `--no-captures` strip, the future per-group demand) feed it.
- MORE ANCHORS (R1 (c), R2): the `boundary` anchor row (a group boundary or an internal cut) is declared and
  unconsumed; section 3.4 counts what it would resolve (197 of 487 measured unresolved groups; every single-field
  predicate row, 3.5).
- A SURGICAL WINDOW (R4): a finish need not cover [S, E]; it can run anchored over the window between the
  bracketing anchors of the first and last unresolved boundary (2.1a), as a machine for that slice of the pattern.
  FLAGGED, NOT SETTLED (an oracle question for the finish stage): whether leftmost-first priority inside a slice
  with fixed outer bounds always equals the whole pattern's choice for the groups in it.
- The `unset-path` residual (290 groups, 3.4) needs a finish to decide WHETHER a group is set; no anchor removes
  that.
- The predicate shape's risk: tags on the right of a k-fold `&` (3.5).
- `tag-cap-dial`'s confirmation (section 7).

## 9. Build units, in order

| unit | what changes | gate | size | binding checks (grep / anchor_map at this tree) | separable |
|---|---|---|---|---|---|
| U1 = RF-2 (+ K188) | the override's captures branch and `island_refuse` read row 1's recorded verdict; `--emit-ir`'s refusal reads it (K188) | artifacts byte-identical (no-mover); refusal TEXT moves: spec hunk, `REFUSAL_PATTERN` re-read, the liveness-divergence witness (a PLAN item from r226) and K188's CLI rows | S | no row anchors the moved lines; S3035, S40 re-run; S174 upstream | yes |
| U2 = RF-3 | one parameterised DFA success writer (guard, FILL GATE per caller, line shape, naming, return expression as arguments), the four writers, emit_comb.c's fill AND `emit_anchored_match_caps_def`'s ungated loop through it; register row 19's emit_dfa.c walkers (`dfa_select`, `pcrec_revend_form`) join | byte identity (`scripts/emit_sweep.py` over the corpus, `-fcomments` included) | S-M | S788, S439, S510, S3031, S1135, S1144, S221, S190, S235, S82; a changed signature re-anchors every row on the 10 calls | yes |
| U3 the fact (dark) | `facts.def` row `group_offsets` (O(n): memoised width + two running-sum passes), the per-node live/delivered predicate shared with `pcrec_has_live_capture`, `PF_KIND_LIVE_CAPTURE` derived from the record (2.3), the E2 invariance, the listing renderer (canonical spelling), the lever row (read by nobody yet; MOVED TO U4, section 12 item 1), the manifest's three arms committed | artifacts byte-identical; the listing gains one row (facts_listing.md hunk, listing pins re-pinned); the derived kind bit equals today's whole-tree predicate on every corpus and census pattern (one census); the C fact agrees with every manifest arm or each disagreement is named; the delivered witnesses list `tracked (read: delivered)`; a GROWTH CHECK: `(a)` x N at N = 2,000, 4,000, 8,000, 16,000 compiled under `scripts/watchdog`, compile time per doubling printed and judged against the x2 a linear walk predicts (a ratio of 3 or more at two successive doublings fails); sabotage rows (1)-(4), (8)-(11); the `deliver_zerocall.rxtin` fixture (2.3, r230 F2) and `regen_pins.py`; the C-fact count of the capture-plus-other-reason WHY movers (4.1, r230 F8) | M | none anchored in `pf_check_e1`/`pcrec_pattern_kinds`; S174 (`pcrec_has_live_capture` is refactored: re-anchor); the facts include-graph check (`run_facts_checks.sh`) | yes |
| U4 the DFA consumer | row 1 reads the fact; the writer's two-level table (4.3); compound decline; lever wired and its gate line; identity-gate arms; witnesses; spec hunks (4.6, found by grep); re-pins and rewritten checks (4.5) | answer identity (make test, axes, `run_anchored_diff.sh` §2, `run_nomatch_caps.sh`); movers = the manifest's arms exactly (identity gate), the `--engine=vm` WHY movers named, and the capture-plus-other-reason WHY movers (4.1, r230 F8) named by U3's C-fact count; `FILEPIN` and `ABASEPIN` re-pinned (D207, [RECID-A]); the `-fcomments` bytes checked (no new comment block: NO abi event expected, D207); THE TIMING CHECK (section 6) gates the merge | M-L | sabotage rows (5)-(7), (12); the today-arm gate line in `run_dfa_stamps.sh` (4.5, r230 F5); the gate arm's ASSERTED/REFUSED/UNREAD accounting (r230 F7); RF-3's rows re-run; S174; `m6read_check_sab_anchors.py`; `REACH_ONLY=1` mech run (a strategy fires in new places) | no (needs U1-U3) |
| U5 the VM consumer | section 5 | its own (section 5) | M | `vm_count_slots` S177, S305 and the save emission's rows | yes; DEFERRED (D77) |

If a reviewer reads U4's per-group lines as scaffolding rather than program text, U4 is an abi event (an abi bump,
its readers found by grep, the identity gate's (B) re-pin at the new number); the number is taken at landing.

## 10. Standing questions (docs/design/CLAUDE.md)

1. Measurement regime: RELEVANT. The census numbers are compile-side counts and oracle answer comparisons on the
   dev box (libpcre2 10.46, the tree's gcc 15.2 build); a different regime cannot flip a count. The TIMING check
   is placed in the regime its floor was measured in (section 6: the bench's set-grain cell, ONE pattern summed over
   its subjects per trial, r230 F3; byte; consecutive PINNED windows; the dev box, single thread, latency of the
   regime's calls). The cell GRAIN (per-pattern at x1.044, or multi-pattern at an A/A-measured floor) and the window
   count are OPEN, awaiting pcrec-bench I-187; either choice flips what the floor means, which is why nothing
   grain-dependent is frozen before the answer. utf8 has no frozen floor and is advisory against the window's own
   utf8 A/A band.
2. Independent control: RELEVANT. The fact is checked against libpcre2 (no shared source) through three match loops,
   by a model that shares no code with the future C walk, with a plumbing control (`shift`) and three per-arm
   mutants that each go red (3.2), and one witness per tracked reason; the population is counted by tdfaeval's
   unchanged instrument; the identity gate reads a committed manifest at its OWN options, never the C fact; the
   E2 invariance re-derives the fact on a tree the lowering built. The timing check has NULL controls (A/A
   cells per (regime, source) for byte and per regime for utf8) and two POSITIVE controls (OLD -O2 vs OLD -O0, gross;
   and a near-floor loss sized to about x1.06-1.10, which shows the gate resolves a loss just above the floor), each
   voiding the window if it fails; sabotage (7)'s gate line proves the lever arm is today's artifact.
3. What moves when data is regenerated: RELEVANT for the manifest: regenerating it (model + oracle) moves the
   identity gate's expected movers and nothing emitted; a regenerated manifest that differs is reviewed like a
   pin, and its hash is pinned WITH the frozen timing rule, so a regenerated manifest re-opens the timing cell
   list. No table, calibration or stamp is added.

## 11. Reproduce

    . scripts/tmpdir.sh; S=$PCREC_TMPDIR/scratch/fixcap2; D=docs/design/dfa_engine/dfa_captures
    export SPIKE_DIR=studies/dfacap_spike
    # population (box-queue job 100-main-fixcap2-census: make, then a sweep of 8,242 compiles)
    env PCREC=$PWD/build/pcrec TESTS=$PWD/tests BENCH=/home/pcrec/projects/pcrec-bench/bench CENSUS_DIR=$D J=12 \
      nice -n 19 python3 -I $D/eval_pcensus.py > $S/census.tsv
    python3 -I $D/fixcap_fact.py census $S/census.tsv $D/fixcap_hand.tsv > $D/fixcap_census_out.tsv
    python3 -I $D/fixcap_fact.py summary $D/fixcap_census_out.tsv $D/eval_census_out.tsv
    python3 -I $D/fixcap_fact.py selftest $D/fixcap_selftest.tsv
    python3 -I $D/fixcap_fact.py oracle $D/fixcap_census_out.tsv $D/fixcap_hand.tsv
    PROTO_SAB=shift python3 -I $D/fixcap_fact.py oracle $D/fixcap_census_out.tsv $D/fixcap_hand.tsv
    for m in alt count utf8w; do PROTO_SAB=$m python3 -I $D/fixcap_fact.py census $S/census.tsv $D/fixcap_hand.tsv > $S/mut_$m.tsv
      python3 -I $D/fixcap_fact.py oracle $S/mut_$m.tsv $D/fixcap_hand.tsv; done
    python3 -I $D/fixcap_fact.py witness $D/fixcap_witness.tsv
    python3 -I $D/fixcap_fact.py gatearm $D/fixcap_census_out.tsv > $D/fixcap_gatearm_out.tsv
    python3 -I $D/fixcap_fact.py oracle $D/fixcap_gatearm_out.tsv
    python3 -I $D/fixcap_regimes.py $D/fixcap_census_out.tsv $S/census.tsv   # rev 3: per-cell counts (r230 F13)
    # rev 3 (lane fixcap3): box-queue job 100-main-fixcap3-census re-ran the census above (byte-identical) and
    # compiled the 310 EMPTY_MANIFEST entries (the literal in tests/codegen/run_dfa_stamps.sh) at --features all:
    #   build/pcrec --features all -p rx --pattern P -o e.c; RX_NCAPS from e.h, RX_ENGINE / RX_DFA_SCAN from e.c
    #   -> 9 rows with RX_NCAPS > 1 (4.5, r230 F5)
    # the capture-plus-other-reason WHY class (4.1, r230 F8):
    awk -F'\t' 'NR>1 && $6=="vm" && $7 ~ /^capture group/ && $9=="vm"' $S/census.tsv | wc -l        # 914
    awk -F'\t' 'NR>1 && $6=="vm" && $7 ~ /^capture group/ && $9=="vm"{w=$10; sub(/ at pattern offset.*/,"",w); print w}' \
      $S/census.tsv | sort | uniq -c | sort -rn                                                      # next WHY
    # the {0}-call class (2.3, r230 F2): the deliver_zerocall fixture text of 4.5, then
    #   build/pcrec --features all FIXTURE --target zerocall -o zerocall.c   # "dfa", NCAPS 6 (in zerocall.h)
    # all patterns the VM takes for a capture (section 5's reach): FIXCAP_SELECT=capvm ... census ...
    # section 3.4, the residual (R3-R5)
    python3 -I $D/fixcap_fact.py residual $D/fixcap_census_out.tsv $D/eval_census_out.tsv captures-only
    # section 3.5, the predicate-shaped population (R6, R7); FAMILY in J1 J1C JA JB BLOW F2 F4
    python3 -I $D/fixcap_pred.py rows > $S/pred_rows.tsv
    FIXCAP_SELECT=any python3 -I $D/fixcap_fact.py census $S/pred_rows.tsv > $S/pred_fact.tsv
    awk -F'\t' -v f=pred:FAMILY 'NR==1||$5==f' $S/pred_fact.tsv > $S/pf.tsv
    python3 -I $D/fixcap_fact.py residual $S/pf.tsv - FAMILY
    python3 $D/fixcap_pred.py cells build/pcrec $S/pred_rows.tsv
    python3 -I $D/fixcap_pred.py states $S/pred_rows.tsv

`fixcap_summary.txt` holds the census, summary, oracle, controls, gate arm, witnesses, selftest, regime populations
and residual of the committed run; `fixcap_pred_out.txt` holds section 3.5's population, fact, residual per family
and both R7 counts (rev 1's run; the rev 2 model re-walks the 52 rows identically).

## 12. Rev 3 addendum (2026-12-15, lane tdfau3fix; review r240's manager rulings F1, F3, F7, F8)

U3 landed with two ruled deviations and one corrected premise, and the review fixed the reason order and the
sabotage list. U4's brief reads this section, not the lane reports. Where it and sections 2.1, 4.5 or 9 differ, this
section holds.

1. R-1 (lane tdfau3, ruled by the manager): THE LEVER ROW MOVES TO U4. Section 9's U3 row says "the lever row (read
   by nobody yet)"; a lever with no reader is exactly what the standing dead-lever check fails
   (`tests/core/harness_levers_check.py` arm (2), sabotage S3994), so U3 could not add it. U4 adds the
   `no-group-offsets` row with its first reader (row 1) and its gate line (sabotage (7)).
2. R-2 (lane tdfau3, ruled by the manager): THE COMPOSITION LISTING MOVES TO U4, AND IT IS A NEW SURFACE.
   `--emit-facts` cannot list a `.rxt` composition (a file operand refuses every query surface), so the delivered
   witnesses' listing (deliver_forms `selfcall`: g4, g5 `tracked (read: delivered)`) and the `zerocall` listing (g1..g5
   `dead`, the kind bit clear) are not asserted at U3. U3 asserts their ROUTES instead (`run_facts_checks.sh`
   [facts-groups] (c): `selfcall`/`sitecall` `vm` 6 slots, `plaincall` `dfa` 2, `zerocall` `dfa` 6, `zerocallplain`
   `dfa` 2). U4 owes the listing surface for a composition: a CLI path and its `docs/spec/facts_listing.md` hunk
   (D80). That is new work outside U4's M-L sizing in section 9 (r240 F7): U4 is re-sized by the manager to carry it.
3. THE `regen_pins.py` PREMISE IS VACUOUS (r240 F7). Section 4.5 says a new `.rxtin` moves the rxtsource census, so U3
   runs `regen_pins.py`. The census counts `.rxt` corpus files and compiled fixtures; the new
   `tests/rxtsource/fixtures/deliver_zerocall.rxtin` moved none of the three pins (lane tdfau3 ran it: `lost=0`, every
   pin `no change`). The sentence is struck; a future `.rxtin` re-runs the script only to confirm that.
4. THE REASON ORDER AS RULED (r240 F1). Section 2.1's list (`unset-path`, `width`, `repeated`, `lookaround`, `read`,
   `start-reset`, `verb`, `callout`) is replaced by the order the C table meets: `read:delivered`, then `dead`, then
   `unset-path`, `lookaround`, `repeated`, `width`, `read`, `start-reset`, `callout` (`verb` has no producer: pcrec
   refuses every backtracking verb, and the row joins with the first producer, D77). WHY: a lookaround body is no part
   of the consuming path, so its groups' boundaries are never fixed; under section 2.1's order `width` would answer
   first and no group could ever list `lookaround`. The PATH reason is the first met walking down from the root, so
   the OUTER construct wins: `(?=(a)|b)x` lists `tracked (lookaround)` (2.1's order would say `unset-path`), and
   `(?=(a|bc))x` and `x*(?=(a))` list `lookaround` (2.1's order: `width`). Value-neutral today (every one is
   `tracked`), but U4's WHY stamp and gate compare reason text. Pinned by two [facts-groups] hand rows,
   `(?=(a|bc))x` and `(?=(a)|b)x` (`tracked(lookaround)` each); `src/facts/facts.h`'s `PF_GO_REASON_ROWS` comment
   states the order and why.
5. THE SABOTAGE ROWS AS LANDED (r240 F3, F5). Section 9's U3 numbering: (1) S4546, (2) S4547, (3) S4548, (4) S4549,
   (8) S4550, (11) S4551, (9) S4552 (the delivered row never answers; reach: [facts-groups] (c) `selfcall`/`sitecall`
   route), (10)'s second clause S4553 (D collected outside the pruning walk; reach: the `zerocall` route, dfa -> vm),
   plus S4554 (the `pcrec_live_arm` DELIVERS arm answers NONE, review r240's plant V1; reach: the `selfcall`/`sitecall`
   route; no row planted this load-bearing arm before) and S4555 (the manifest's one `start-reset` witness row
   deleted; reach: [facts-groups] (a)'s pinned arm counts and its reason coverage off `PF_GO_REASON_ROWS`, the
   independent control r240 F5 asked for). (10)'s FIRST clause (D keyed on the callee's `deliver_from` groups) moves
   no route, since the pattern stays live either way: it is U4's, with the composition listing (item 2). S174 is
   re-anchored on `pcrec_live_arm` and now names the `facts` suite too.
6. "EQUAL BY CONSTRUCTION" IS NOW TRUE IN THE CODE (r240 F4). Section 2.3 rests its no-agreement-check choice on the
   fact's `dead` and `pcrec_has_live_capture` sharing one per-node function. At U3's code round the fact's walk took
   only the GROUP/DELIVERS/PRUNE arms from `pcrec_live_arm` and chose its descent in a second kind switch. Since
   tdfau3fix every descent decision of `go_visit` (stop, go to `a->l`, visit a spine's elements) is `pcrec_live_arm`'s
   answer; the kind is read only for offset arithmetic and a leaf's pattern-level reasons. Byte-identical: the
   identity sweep below.
7. U3'S ONE-TIME NUMBERS, WHERE U4 READS THEM (r240 F8).
   - THE CAPTURE-PLUS-OTHER-REASON WHY MOVERS (4.1, r230 F8): of the 914 census patterns that take the VM for a
     capture and still take it under `--no-captures` (`engine=vm`, WHY "capture group ...", `engine_nc=vm`), classified
     from U3's listing by U4's rule: (a) every group `dead` or `fixed`, the WHY becomes the next row's text: 105; (b)
     g1 resolved and a later group `tracked`, the WHY's offset moves to the first tracked group: 26; unchanged (g1
     `tracked`): 783. U4 re-pins them BY NAME. ((b) reads "today's offset is group 1's", `first_cap_pos`; a
     branch-reset pattern could differ, which U4's census names by artifact.) Measured by lane tdfau3 and re-measured
     identically by tdfau3fix at its tip (command below).
   - THE GATE'S ASSERTED FLOOR (4.5): the gate population (415 option-free census admits + 31 gate-arm admits = 446)
     compiled at the gate's module set std1: 236 compile, 210 refuse (at `--features all`: 443 compile, 3 refuse).
     Re-measured at U3's tree (tdfau3fix): 236, unchanged from r230's measurement. U4 pins ASSERTED at 236 and
     REFUSED at 210.

   Reproduce (from the tree root, `build/pcrec` built; `$S/census.tsv` is section 11's `eval_pcensus.py` output):

       . scripts/tmpdir.sh; D=docs/design/dfa_engine/dfa_captures
       # the asserted floor: 446 rows, std1 then --features all
       python3 -I - build/pcrec $D <<'PY'
       import csv, os, subprocess, sys
       csv.field_size_limit(1 << 24)
       P, D = sys.argv[1:3]
       def rows(f): return list(csv.DictReader([l for l in open(os.path.join(D, f)) if not l.startswith("#")],
                                               delimiter="\t", quoting=csv.QUOTE_NONE))
       pop = [r["pattern_esc"] for r in rows("fixcap_census_out.tsv")
              if r["verdict"] == "admit" and r["enc"] == "" and r["flags"] == ""]
       pop += [r["pattern_esc"] for r in rows("fixcap_gatearm_out.tsv") if r["verdict"] == "admit"]
       for feat in ([], ["--features", "all"]):
           ok = sum(subprocess.run([P] + feat + ["-p", "rx", "-o", os.environ["PCREC_TMPDIR"] + "/floor.c", "--pattern",
                    p.encode("latin-1").decode("unicode_escape").encode("latin-1")],
                    capture_output=True).returncode == 0 for p in pop)
           print(len(pop), feat or "std1", "compile", ok, "refuse", len(pop) - ok)
       PY
       # the WHY movers: 914 = 105 (a) + 26 (b) + 783 unchanged
       python3 -I - build/pcrec $S/census.tsv <<'PY'
       import csv, subprocess, sys
       csv.field_size_limit(1 << 24)
       P, C = sys.argv[1:3]; n = {"a": 0, "b": 0, "unchanged": 0}
       for r in csv.DictReader(open(C, newline=""), delimiter="\t", quoting=csv.QUOTE_NONE):
           if not (r["engine"] == "vm" and r["why"].startswith("capture group") and r["engine_nc"] == "vm"): continue
           a = [P, "--features", "all", "--emit-facts"] + (["-i"] if "i" in r["flags"] else []) \
               + (["-e", "utf8"] if r["enc"] in ("utf8", "utf-8") or "u" in r["flags"] else []) \
               + ["--pattern", r["pattern_esc"].encode("latin-1").decode("unicode_escape").encode("latin-1")]
           out = subprocess.run(a, capture_output=True).stdout.decode("utf8", "replace").split("\n")
           go = [l.split("\t")[6] for l in out if l.split("\t")[1:3] == ["group_offsets", "pattern"]][0]
           v = [i.split("=", 1)[1] for i in go.split(";")]
           n["a" if all(not x.startswith("tracked") for x in v)
             else "b" if not v[0].startswith("tracked") else "unchanged"] += 1
       print(sum(n.values()), n)
       PY
