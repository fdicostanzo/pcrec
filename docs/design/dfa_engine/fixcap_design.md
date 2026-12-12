# Fixed-offset captures: stage 1 of DFA captures (no extra pass of any kind)

STATUS: DESIGN, PROPOSED (lane fixcap, 2026-12-12, opus; no build go; nothing under `src/`, `cli/`, `lib/`,
`memfn/src/` touched). A design critic round follows, then the build-go request to the owner.
SCOPE (D208 addendum 6, the owner verbatim): "My concern is the overlap of ideas. Perhaps the best first course is
the capture optimization that doesn't require an extra pass of any kind. That puts the rest on even footing. From
there we can see what is worth it timed against that". This note designs ONLY that optimization. The finish pass
(operation-free or tagged), the shared-sentinel form, register row 52 and the `finish-loop-shape` question are out
of scope; where a choice here constrains them it is named in section 8 and left there.
ARCHITECTURE NOTE (the boundary): `tdfa_arch.md` rev 3, ACCEPTED 2026-12-12; site numbers below are its site map's.
TREE: branch lane/fixcap cut from main a1f888264, `make -j16` in the worktree, binary `build/pcrec`.
RULINGS RELIED ON: D208 addenda 2 (`dfa-reports-captures: confirm`), 3 (`tag-default`: default on), 4
(`tag-loss-bar`: A, D186 + D206 addendum 4's frozen floor, the check GATES landing), 6 (this scope); D75, D46, D80,
D119 addendum, D158, D186, D195, D207, D26.
INSTRUMENTS (committed, `dfa_captures/fixcap_*`): `fixcap_fact.py` (a MODEL of the fact over the capspike parser's
AST, plus its libpcre2 oracle check), `fixcap_hand.tsv` (the fact worked by hand for the rows that parser cannot
read), outputs `fixcap_census_out.tsv`, `fixcap_summary.txt`. Nothing timed.

## 0. Goals

| # | goal | who benefits | measurable form |
|---|---|---|---|
| G1 | a captures-only pattern whose every group is a fixed function of the match span leaves the VM hybrid and reports its groups from the span, with no pass over the subject beyond today's DFA search | callers of those patterns | admitted patterns run `RX_ENGINE "dfa"`; per-match work drops from three passes to two (structural); the timing check (section 6) shows no regime SLOWER beyond the frozen floor x1.044 |
| G2 | the fact is ONE engine-neutral record computed once below the engine choice | the VM (section 5), the later finish stage | one `facts.def` row; both consumers read it through its accessor; zero re-derivations (grep at review) |
| G3 | every other pattern is untouched | everyone | byte-identical artifacts outside the admitted manifest (identity gate, `emit_sweep.py`) |
| G4 | the later finish stage is designed and timed against this tree | the owner's "even footing" | the post-stage-1 tree is that stage's baseline; nothing here pre-decides its form (section 8) |

Priority on conflict: G3 > G1 > G2 > G4. Non-goals: any finish pass; tags in any machine; the reverse or forward
scan changed; a new engine value; backreferences on the DFA (D208 addendum 1 (ii)).

## 1. Today (run at the tree)

`foo(bar)`, `^(ab)c`, `x([a-z]*)` each compile to `RX_ENGINE "vm"`, `RX_ENGINE_WHY "capture group at pattern offset
N"`, `RX_VM_PREFILTER "hybrid"`: the DFA prefilter's forward walk finds the end E, its reverse walk the start S,
then `rx_match_anchored` runs the VM program over [S, E] only to write the group slots (`tdfa_eval.md` section 1).
For `foo(bar)` group 1 is always (E-3, E); the third pass computes a constant. `(a){0}b` (D75's dead group) already
compiles to `RX_ENGINE "dfa"` with `RX_NCAPS 2`, the group filled UNSET by `emit_dead_group_fill`
(`src/gen/emit_dfa.c`) on every success path.

## 2. The fact

### 2.1 Definition (per group, engine-neutral)

For each declared group g (1..ncap) the fact has one of three values:

| value | when | what a consumer does |
|---|---|---|
| `dead` | every occurrence of g is under a zero-count repeat (D75's rule, the SAME predicate `pcrec_has_live_capture` prunes on: `rmin == 0 && rmax == 0`) | fills (-1, -1) |
| `fixed (bs, ks) .. (be, ke)` | g has exactly one live occurrence; every node between the root and it is a concatenation, a group, an atomic group or a repeat with `rmin >= 1` (so g is set on EVERY accepting path, and inside a repeat the last iteration is the one that sets it); and each endpoint is a fixed BYTE offset from S (every path from the pattern start to it consumes the same number of bytes, a repeat counting only its last iteration and only when its count and body width are both fixed) or from E (every path from it to the pattern end does). `bs`, `be` are `S` or `E`; `ks`, `ke` are non-negative constants | writes `S + k` or `E - k` |
| `tracked (reason)` | anything else; the reason is the first met: `unset-path` (an alternation, or a repeat with `rmin == 0`, between the root and g), `width` (an endpoint neither S- nor E-fixed), `repeated` (g occurs more than once live, e.g. `(?|...)`), `lookaround` (g inside an assertion body), `read` (g is read at match time: a backreference, a condition, a delivering call; D208 addendum 1 (ii) keeps these out), `start-reset` (the pattern contains `\K`: S is not the start of the matched text), `verb` (a backtracking verb that can end or cut the match), `callout` (a callout observes live slots mid-match, match_api §5¶7) | today's tracking |

A pattern is ADMITTED to the span-derived consumers iff every group is `dead` or `fixed`. Because the definition is
universal over accepting paths, it holds for ANY match of the pattern: the leftmost-first match the DFA's forward
and reverse walks report (group 0 is PCRE2-exact by the shipped contract), the notempty retry's match, and an
anchored `_match` at a caller's position. No priority reasoning is used; that is what makes it engine-neutral and
also what makes it INCOMPLETE (section 3.3: 74 patterns whose groups are fixed only by leftmost-first priority).

Byte widths, not characters: a class is width 1 in the byte encoding; in utf8 a class is fixed only when every
member encodes to the same UTF-8 length (`[\x{80}-\x{7ff}]` is 2, `.` is not fixed), and a caseless class's
members are its folded members (`(?i)k` admits U+212A, 3 bytes, in utf8, so it is not fixed there). A spliced
subroutine call is its callee's width with the callee's groups stripped (PCRE2: groups set inside a call revert on
return); a linked call is not fixed. Zero-width nodes (anchors, `A_CTX`, lookarounds, `\G`) are width 0.

Worked (hand-worked from the definition; each also in the oracle-checked census): `foo(bar)` g1 = E-3..E-0;
`^(ab)c` g1 = S+0..S+2; `x([a-z]*)` g1 = S+1..E-0; `(a)+b` g1 = E-2..E-1 (last iteration); `(?:(a)b){3}` g1 =
S+4..S+5; `(a|bc)d` tracked (width); `(a)|b` tracked (unset-path); `^(a?)(?2)$(?(DEFINE)(a))` g1 = S+0..E-1, g2
dead.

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
listing renders `g1=E-3..E-0` unchanged (the anchor's spelling). No narrower shape is proposed: the general one
costs one enum row per later anchor and nothing now.

What the record offers a later consumer, without stage 1 consuming it:

- THE SET STILL TO FIND (R1 (a), R5): `to_find = demanded - resolved`, per group. `resolved` is this fact (a group
  with both boundaries `at` a consumed anchor, or `dead`). `demanded` has two writers: today's `--no-captures`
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
| a `facts.def` row (CHOSEN) | the accessor gives memo, deny, epoch guard, the `--emit-facts` listing row and ONE renderer for free (`src/facts/CLAUDE.md`); E1 is sealed before `pcrec_select_engine`, its first consumer; the E2 seal's invariance check (`pf_check_e1`) gives the fact an independent re-derivation on the lowered tree on every compile (section 2.3) | the value is per GROUP, not per pattern: the record stores an array of `ncap` entries (the first per-group fact; the listing renders it as one cell, `g1=E-3..E-0;g2=dead`) |
| `Ctx.grouptab` (`PcrecGroupTab`) | already indexed by group | built only for a pattern with a call or a deferred lookbehind; its columns are CHARACTERS for the lookbehind width rule; owned by the call graph pass; no listing, no deny, no epoch |

Row (shape, not text): `PF_FACT(GROUP_OFFSETS, "group_offsets", 1, PF_CORE, 0, <owner file>, "")`, owner a new
`src/facts/groups.c` (or `widths.c`, the E1 width family; the build unit picks by file size, one line in
`src/facts/CLAUDE.md`). No fact DENY: the selection lever is a harness lever (section 4.4), because a fact deny
would empty the fact for every consumer including the listing. The walk reads the encoding DESCRIPTOR as a
declared input (`src/facts/CLAUDE.md` carve-out (d)), never `cx->opt->encoding`.

Why E1 and not later: `pcrec_select_engine` runs at E1 (`compile.c`, before `pcrec_lower_enc`), and the captures
row is the consumer. The existing E3 `width` fact (an NFA walk) is too late and is a whole-pattern width.

### 2.3 Its independent re-derivation and its sibling checks

- E2 INVARIANCE (`pf_check_e1`, the house shape): the same walk over the LOWERED tree, where a multi-byte class is
  an `A_CAT`/`A_ALT` of byte classes and the class arm is the constant 1, must reproduce E1's value; a
  disagreement is an internal-error refusal. This checks the utf8/caseless width arm against the lowering, which
  shares no code with it.
- LIVENESS AGREEMENT: `PF_KIND_LIVE_CAPTURE` (E1 `kinds`) equals "some group is not `dead`". Two spellings of one
  question would otherwise drift; the check holds them together (the kind bit keeps its other readers,
  `src/opt/callout.c`).
- THE ORACLE (section 3): a committed manifest of admitted patterns, each with its per-group values, produced by a
  model that shares no code with the C walk and verified against libpcre2; the identity gate reads it (section
  4.5).

## 3. Population (re-derived at this tree)

### 3.1 How

1. The population compile: `eval_pcensus.py` (tdfaeval's instrument, unchanged) with this tree's `build/pcrec`,
   queued as box-queue job `main-fixcap-census` (non-timing; output in the lane scratch). Captures-only rows =
   `RX_ENGINE "vm"`, `RX_ENGINE_WHY` "capture group ...", and `RX_ENGINE "dfa"` under `--no-captures`.
2. The fact: `fixcap_fact.py census` — the definition of section 2.1 as a Python walk over the capspike parser's
   AST (`studies/dfacap_spike/tdfa.py`, read-only) after width-neutral text normalisations (possessive -> greedy,
   `(?>` -> `(?:`, `\G` removed, multiline anchors read as zero width); rows the parser cannot read come from
   `fixcap_hand.tsv` (the definition applied by hand, one note per row).
3. The oracle: `fixcap_fact.py oracle` — for every admitted row, libpcre2 10.46 (the repo's ctypes binding) is
   run over generated subjects (exhaustive to length 3 over the pattern's own bytes plus specials, 600 random, 600
   strings sampled FROM the pattern's AST embedded in random context; in utf8 the alphabet adds U+00E9, U+4E2D,
   U+10000, U+212A, U+017F); on each of the first four successive matches every group is compared with the
   fact's derivation from that match's (S, E). Control: `PROTO_SAB=shift` (every derived start moved by one) must
   mismatch.

### 3.2 Numbers

Captures-only population: 820 rows (798 corpus, 22 pcrec-bench), the same 820 the evaluation and the arch note's
C-38 counted. All 820 get a verdict: 781 by the model's walk, 39 from the hand table (the one hand row the walk now also reads, `((?=a)*)a`, agrees with it).

| verdict | reason | rows | of which corpus / bench | byte / utf8 |
|---|---|---|---|---|
| ADMITTED (every group `dead` or `fixed`) | | **448** | 438 / 10 | 430 / 18 |
| declined | `unset-path` | 205 | | |
| declined | `width` | 164 | | |
| declined | `read` (a backreference: `\10` with ten groups) | 3 | | |
| declined, total | | 372 | 360 / 12 | 360 / 12 |

MOVERS: all 448 admitted rows are VM hybrids today (that is the population's definition) and all 448 move to
`RX_ENGINE "dfa"`; no other pattern moves. Of the 372 declined, 47 have at least one `fixed` group (the VM
consumer's reach inside this population, section 5).

ORACLE: libpcre2 10.46, 448 of 448 admitted patterns checked, 1,146,462 subjects, 388,368 matches compared group by
group, **0 mismatches**; every admitted pattern matched at least once (the 12 hand rows whose bytes the generator
cannot produce carry witness subjects in `fixcap_hand.tsv`). Control `PROTO_SAB=shift`: 388,368 mismatching
matches on 448 of 448 patterns (red, as it must be).

STOP-RULE CHECK: 448 is near the evaluation's 409 (+39, explained in 3.3), and the oracle has no mismatch.

### 3.3 Against the evaluation's 409

The evaluation counted 409 `allfixed` of 739 measured with a MACHINE-level reading (the spike's anchored tagged
machine: a tag's value class has one function `s + k` or `e - k` at every accept). This note's fact is STRUCTURAL.
The two disagree in both directions, and both directions are understood:

- Structural admits, machine did not (61 `zeroreg`, 2 `ops`, 50 the evaluation could not measure: 25 read by
  this model after its normalisations, 25 from the hand table): the machine reads offsets
  relative to the position where it DETECTS the accept (one-byte lookahead vs end of subject give different
  constants for `(\d+)$`), so it called whole-match groups like `(\d+)$` (S+0..E-0) "not fixed". Every one is
  oracle-checked here.
- Machine admits, structural does not (74): groups fixed only by leftmost-first PRIORITY: `(a+)(a+)` (greedy
  leaves exactly one byte: g2 = E-1..E), `(a|aa)+b` (the `aa` arm is never needed), `(?1)a(a+)b`, `(a*)*` (PCRE2's
  empty-iteration rule sets g1 even on zero bytes). The structural walk cannot see priority; that is the price of
  being engine-neutral and below the engine choice. These patterns are a finish-stage question (section 8), not a
  widening of this fact.

### 3.4 The residual, layer by layer (rulings R1 (b), R3, R4, R5)

Over the 739 captures-only patterns the evaluation measured (all 739 read by the model's walk; command:
`fixcap_fact.py residual FACT.tsv eval_census_out.tsv captures-only`, section 11). Patterns AND groups at each
layer; a `dead` group counts as resolved.

| layer | patterns | groups | exact? |
|---|---|---|---|
| 1. every group fixed from match start / end (stage 1's DFA route) | 398 | 550 | exact (the model; oracle-checked) |
| 2. MIXED: some groups fixed from start / end, some not | 46 | 48 resolved, 61 unresolved | exact |
| 2'. no group fixed from start / end | 295 | 427 unresolved | exact |
| 3. adding group-boundary / internal-cut anchors (counted, NOT designed): unresolved groups whose both boundaries sit at a fixed offset from some cut | | 198 of the 488 unresolved | exact under this model's cuts |
| 3. still needing a finish after layer 3 | **204** | **290** (every one `unset-path`: an alternation arm or optional repeat decides whether it is set) | exact under this model |

- Tracked positions a finish would carry for layer 3's 198 groups: about 209 cuts (a greedy cover; ESTIMATE). 49
  of those boundaries are fixed text after a cut (the R1 (c) case `(a+)(bc)d`: group 2 starts where group 1 ends).
- WINDOW CLASS (R4; ESTIMATE: the width of the top-level items covering every unresolved group, of the 341
  patterns with any unresolved group): fixed 35, bounded 141, unbounded 165.
- BACKREFERENCED (R5; grep of the pattern text for a backreference spelling): 2 of the 488 unresolved groups sit
  in a pattern that carries one; demand (2.1a) barely moves this population.
- Over all 820 rows (the 81 outside the measured 739 included; hand rows excluded): layer 1 424 / 576 groups;
  mixed 47 patterns (49 resolved, 95 unresolved groups); 220 patterns / 342 groups need a finish after layer 3.

Reading: start/end anchors alone resolve 54 % of the measured patterns; internal anchors take the residual from
488 to 290 groups; what is left is the `unset-path` class, which needs a finish to know WHETHER a group is set,
not only where. That is the finish stage's real input.

### 3.5 A second population: predicate-shaped patterns (rulings R6, R7; NEVER pooled with 3.2-3.4)

Built by `fixcap_pred.py rows` (52 patterns) from the predicate evidence, read-only:

- J1 / J1C: the eight E-JSONL rows of `docs/dev/lanes/predfind1_evidence/lockstep.py` (rows 7-8 that lane's) as
  whole-line `^row$`. THE ROWS HAVE NO GROUPS: this lane ADDED one field capture per row around the tested value
  (`"svc"[ \t]*:[ \t]*("(?:auth|billing)")`). J1C is the same with the optional whitespace removed (compact JSON;
  added by this lane).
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
65,535 cells per premultiplied table):

| rows | source of the count | states | classes | cells | over 32,000 states | over 65,535 cells |
|---|---|---|---|---|---|---|
| J1 k = 1 (8 rows) | pcrec `--no-captures` at this tree (RX_ENGINE "dfa", goto form): equal to lockstep.out's per-operand minimal states | 52-63 | 21-27 | <= 2,300 | 0 | 0 |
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
none today), the same forward and reverse walks the `--no-captures` artifact runs, and on every success path the
groups written from the found span: `caps[g] = {S + ks or E - ks, S + ke or E - ke}` for a `fixed` group, (-1, -1)
for a `dead` one. Under `--engine=dfa` an admitted pattern compiles; a non-admitted captures pattern still refuses
cleanly (D44 item 6's second half). `--engine=vm` is unchanged (the VM records captures as today).

### 4.2 Sites (the accepted note's map) this stage touches, and how

| site | stage 1 | how |
|---|---|---|
| 1 `analyses[]` row `captures` | ROW | `forces_captures` returns no constraint when the fact admits the pattern (today: when `PF_KIND_LIVE_CAPTURE` is clear). Its why keeps `first_cap_pos` (no stamp mover on VM patterns; section 7 question `fixcap-why-offset`). Under the lever (4.4) it reads only the `dead` member, which IS today's answer (2.3's liveness agreement) |
| 2 the override's captures branch, `island_refuse` | RF-2 | the two liveness-blind re-tests read row 1's recorded verdict; without RF-2 `--engine=dfa` would refuse every admitted pattern (D44 item 6's first half crossed, D208 add. 2) |
| 14 the success writers + emit_comb.c's fill | RF-3, then the fill reads the fact | the four writers become one parameterised writer (start/end EXPRESSIONS as arguments); its fill writes each group from the fact; the gate at `emit_dead_group_fill` ("every group above 0 is PERMANENTLY unset", r227 AGG-6's hazard) is replaced by the per-group value. `emit_anchored_match_caps_def`'s private UNSET loop reads the same writer with S = `ctx->pos`, E = `ctx->pos + length` |
| 20 the contract | spec hunks | section 4.6 |
| 25 compound | WIDEN the conjunct (decline) | `a1_attempt_all` declines a part whose artifact reports a `fixed` group; such parts are VM today, so declining moves nothing; admitting them needs a witness and is left for later (section 8) |
| 27 `fit.chosen` readers that mean "no live captures" | each checked | compile.c lowering choice (:3315): AS-IS (the erase lowering is right: no tags); `--emit-ir` refusal (:3582): reads the verdict (RF-2, carries K188); `pf->ncaps` (:3965) reads `pcrec_dfa_ncaps` and is right; emit_iter.c (:36, :41): AS-IS, the notempty machine's match is a match of the pattern, so the fill holds (2.1); compound.c (:236): site 25 |
| 28 fact, lever | ROW each | `facts.def` row (2.2); one `harness_levers.def` row (4.4) |
| 29 kit site kind | VALUE moves | for admitted patterns `finish_vm`/`hybrid` flip and the kit's site kind moves off `MF_SK_HYB_PF`; no new fact (a kit seam value event: the kit is told at the build go) |
| 32 test pins | re-pin | section 4.5 |
| 33 `_match_caps` entry rows | AS-IS in shape | VERIFY/NOMATCH still delegate to `_match` (a length); the fill is site 14's writer. No new finish act, no new form: RF-7 is not needed |

Not touched (deferred to the finish stage, which needs them): RF-1 (no new finish act), RF-4..RF-9, sites 3-13,
15-19, 21-24, 26, 30, 31, 34, register row 52. The note's "Stage 1's route (B)" holds trivially: the artifact is a
DFA artifact and its finish is arithmetic.

### 4.3 Decisions as declared tables

The fill is the first-match table the success writer reads per group (no if-chain):

| row | applies | writes |
|---|---|---|
| `dead` | fact value `dead` | `PCREC_UNSET`, `PCREC_UNSET` |
| `span` | fact value `fixed` | `{base(bs) + or - ks, base(be) + or - ke}` from the writer's S/E expressions |
| `none` | the artifact reports no group (`ncaps == 1`) or the route is the VM (`cand_finish_of == CAND_ROUTE_VM`) | nothing |

The captures row stays one `analyses[]` row whose applies reads the fact; the finish stage later turns it into a
first-match table over the `tracked` population (section 8).

Byte identity for D75's population: an artifact whose groups are ALL `dead` keeps today's loop bytes (the writer's
`dead`-only shape is the existing loop); only artifacts with a `fixed` group get per-group lines.

### 4.4 Observable and forceable (D46)

- OBSERVABLE: the route is visible from `RX_ENGINE "dfa"` with `RX_NCAPS > 1` (the D75 precedent); which groups
  are derived and how is the `group_offsets` row of `--emit-facts` (and its `used` column). No new stamp: a new
  `#define` would be scaffolding (an abi event, D76/D94) for information the listing already carries.
- FORCEABLE: ONE test-only lever, a `harness_levers.def` BIT row (`no-group-offsets`, name per D174: what the
  caller sees is "groups not derived from the span"), read by row 1: under it the captures row answers today's
  question (`dead` only), so the pattern takes today's VM hybrid. It is the timing check's twin (section 6) and the
  identity gate's "old route" arm. D195: a test-only lever, not a public deny, because the change removes work and
  its risk is a wrong answer; a measured slower regime narrows the row (D186), it does not ship a deny (section 7,
  question `fixcap-deny`).

### 4.5 Checks and pins

- The identity gate's named exception (`tests/codegen/run_vm_identity.sh`'s `DEADGROUP_PATTERNS`, and the same
  list in `run_recursion_identity.sh`) generalises from four hand-named dead-group patterns to a COMMITTED MANIFEST
  of admitted corpus patterns with their per-group values, produced by the model + oracle of section 3 (shares no
  source with the C walk). Asserted both ways, as today: every manifest pattern is off the VM with exactly those
  values in the listing; any off-VM group-promising pattern not on the manifest is a failure. A disagreement
  between the C fact and the manifest is resolved by NAMING it, never by regenerating the manifest from the C fact
  (learnings §3: a control that shares a source with what it controls).
- Answer identity: every admitted corpus pattern's `.rxt` expectations are already libpcre2-verified; `make test`
  runs them on the new artifact. `make test-axes` with `--engine=dfa`: admitted patterns now compile; their
  refusal lines leave `REFUSAL_PATTERN`'s captures entry (re-read, not widened).
- Witness `.rxt` rows (expectations via `tests/lib/p2gen.py` against libpcre2): at least one per fact shape that
  reaches a different writer row or arithmetic arm: S-fixed, E-fixed, mixed S..E, last-iteration, fixed repeat
  count, utf8 2/3/4-byte class, caseless utf8 decline (`(?i)x(k)y` stays VM), dead + fixed mixed, `_match_caps`
  entry, find-all with an empty match (notempty retry), `--engine=dfa` compile. Then `regen_pins.py` (the three
  population pins) and `AXES="--engine=dfa" SKIP_ORACLE=1 bash tests/axes/run_axes.sh` on the new files.
- Re-pins: the files naming "capture group at pattern offset" (19 at the arch note's census; each mover re-pinned,
  never bulk-replaced), `tests/bench/compare/floors.tsv` floor j (its premise "capture-bearing forces the hybrid"
  changes for admitted patterns), the facts-listing pins (a new row), the start-readers census if any start-state
  reader moves (it should not: no machine changes).
- SABOTAGE: 7 new rows (ids from the range the build brief names), each with a reach line: (1) an S/E offset off
  by one in the walk's arithmetic; (2) the alternation arm not marking `unset-path` (admits `(a)|b`); (3) the
  repeat's last-iteration rule dropping the `(count - 1) * width` term; (4) the utf8 class arm reading code
  points as bytes (the E2 invariance must fire); (5) the writer's `span` row writing UNSET; (6) `_match_caps`'s
  fill not reading the writer; (7) the lever ignored by row 1. Plus re-runs of every row anchored in the edited
  functions (`scripts/anchor_map.py` at this tree): `emit_dead_group_fill` S510; `emit_search_success` S788;
  `emit_anchored_match_caps_def` S190; `pcrec_has_live_capture` S174; RF-3's own list (S190, S235, S3031, S510,
  S788, S82, S439, S1135, S1144, S221); RF-2's neighbours S3035, S40; `forces_captures`, `pf_check_e1`,
  `pcrec_pattern_kinds`, `a1_attempt_all`: 0 rows each. `python3 scripts/m6read_check_sab_anchors.py`,
  `tests/ci/cloud_population.sh`, `check_sab_reach_arms.py --selftest` run per the boilerplate.

### 4.6 Spec hunks (D80), in the consumer's change

- match_api §5¶3 ("A DFA artifact always has `<PREFIX>_NCAPS 1` ... so `<PREFIX>_NCAPS > 1` implies the VM
  engine"): already stale since D75 (`(a){0}b`); rewritten: `<PREFIX>_NCAPS` is the pattern's group count + 1 on
  any captures-on build, whatever the engine; a DFA artifact reports groups that are dead or a fixed function of
  the match span.
- match_api §3.3¶1: unchanged in substance (`caps_out[k]` is group k); a sentence that on a DFA artifact the
  groups come from the span.
- `lib/pcrec.h`'s NCAPS comment ("`<PREFIX>_NCAPS` is 1 on any DFA-compiled artifact ... `> 1` implies the VM
  engine"): rewritten to the same rule.
- cli.md's `--engine=dfa` refusal paragraph and the refusal text (RF-2's hunk, found by grep at the build).
- `docs/spec/facts_listing.md`: the new row and its value grammar.
- decisions.md: D42 item 2 and D44 item 6 each get an addendum pointing at D208 add. 2 (the text that becomes
  stale); D163 addenda 2-3 and client 7's "a DFA part produces no group spans" get a note that it no longer holds
  for span-derived groups (compound declines them at stage 1, site 25).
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
it: `callout` (a callout reads live slots mid-match), `read` (a backreference or condition reads the group at
match time), `start-reset` (`\K` moves S). Its own gates: answer identity under `--engine=vm` over the corpus;
VM-program byte movers named by the census and the identity gate's (B) re-pinned; the VM stamps that count slots
or frames (`RX_TRAIL_FRAMES`, `RX_RESUME_FRAME_SIZE`) move, a caller-observable change with its spec hunk; a
class-pure timing check VM against VM (D119 addendum).

Recommendation: DESIGNED here, NOT built in stage 1 (D77, build under measurement). Reasons: (1) for an admitted
captures-only pattern the DFA consumer already removes the VM, and there is no VM-hybrid population left to skip
its finish (a pattern whose DFA overflows has no prefilter either); (2) the remaining reach (VM-resident patterns
with SOME fixed group) is unmeasured: in this census 47 of the declined captures-only rows have at least one
`fixed` group, and of the 914 patterns the VM takes for a capture AND another reason the model reads only 26 (888
are outside the spike parser: lookaround bodies with groups, backreferences, calls); (3) a SAVE is a store, and
the cost that matters is the trail inside backtracking loops, which no measurement has isolated. Trigger to
charter it: after stage 1 lands, the fact's listing row counts the VM artifacts with a `fixed` group over the
corpus and bench (a compile census, no timing); if that population is material, a micro-measurement of a
save-heavy class (a fixed group inside a backtracking loop) decides the build.

MIXED PATTERNS (R1 (b)): the VM consumer's rule is the general one of 2.1a: the VM saves only the groups in
`to_find`; every resolved group is written at success. Its population inside the captures-only set is section
3.4's layer 2: 46 mixed patterns of the measured 739 (48 groups it would stop saving), beside the 398 all-fixed.

## 6. The timing check (gates the landing; D186 + D206 addendum 4; D119 addendum)

CLASS-PURE: the new artifact (captures on, groups from the span) against today's capturing VM hybrid for the SAME
pattern, the same compiler, one variable: the default build vs the same build with `--harness=no-group-offsets`
(build/pcrec-harness). Never against the `--no-captures` DFA.

POPULATION: the admitted manifest (section 3.2), split by source: the pcrec-bench patterns among it run on the
bench's own subjects; the corpus patterns run on generated subjects (one instance sampled from the pattern,
embedded in filler made of bytes the pattern's start set excludes, at the regime's lengths). Both encodings the
manifest contains.

REGIMES (each a cell family; lengths 16, 256, 4,096 where a length applies):

| regime | what it stresses | prediction (before data) |
|---|---|---|
| R1 find-first, sparse (one match near the end of a long subject) | the forward scan | parity (same scan; differences only where today's prefilter machine differs from the artifact's DFA) |
| R2 find-all, dense short matches | per-match cost: reverse walk + VM finish vs reverse walk + arithmetic | faster |
| R3 long matched span | today's VM finish over the span vs nothing | faster |
| R4 anchored `_match_caps` at a matching position | today's anchored VM run vs the DFA `_match` table walk + fill | THE RISK: for short literal-heavy patterns the VM's direct code may beat a table walk; listed before data as a possible SLOWER class |
| R5 no match | scan only | parity |
| R6 find-all with empty matches (patterns that report an empty span) | the notempty retry machine vs the guarded VM matcher | parity to faster |

FROZEN VERDICT RULE (stated before any data; mirrors D206 addendum 4's row 2): per cell, SLOWER iff NEW median >
OLD median + OLD IQR AND NEW/OLD > x1.044 (the bench's program-identical cross-window p95, D206 addendum 4 as
confirmed). The landing passes iff no cell is SLOWER. A SLOWER cell narrows the admission row's condition (a
condition on stated facts: e.g. an anchored-entry-only class, or a pattern-width bound) and the narrowed row is
re-timed on the narrowed-out and the kept classes under the same rule; a loss that cannot be narrowed goes to the
owner as an explicit EXCEPTION (D186). No mean is reported as a verdict. Known limit carried from D206 addendum 4:
the floor has no utf8 cell; utf8 cells are judged against x1.044 and reported separately.

FROM THE BOX: a cleared timing window (the bench window 01:00-08:00, or one the owner clears), the dev box quiet
(the bench's quiet gate; Steam/VS Code checked by presence and the owner reminded), the bench's harness building
both testees from the landing branch (scratch tier), a same-program A/A pair in the same window as the window's
own sanity check (an A/A p95 above x1.044 voids the window, it does not move the floor). Nothing is timed by this
lane. Cell count is about the manifest size x 6 regimes x up to 3 lengths; the bench sizes the run.

## 7. Questions for the manager

- `fixcap-deny`: a public deny flag or the test-only lever only? Leaning: lever only (D195: the change removes work,
  its risk is a wrong answer, and the gating timing check plus D186 narrowing handle a slower class); free public
  bits stay 5.
- `fixcap-why-offset`: for a captures pattern that stays on the VM, `RX_ENGINE_WHY` keeps naming the FIRST group's
  offset (no stamp mover) or names the first TRACKED group (more accurate, moves goldens)? Leaning: keep the first
  group at stage 1; the finish stage rewrites the row anyway.

## 8. Left open for the finish stage (constraints named, not decided)

- The fact's `tracked` population is the finish stage's input; this note does not split it (`zeroreg`/`ops` are
  machine-level classes, not values of this fact). The finish stage may add a machine-level admission (the 74
  priority-fixed patterns of 3.3 surface there as zero-operation finishes), never by widening this structural
  fact.
- The success writer's per-group table (4.3) gains a row for a register or final-state source when a finish
  exists; its S/E-expression interface is chosen so that row is an addition.
- The captures row becomes a first-match table (span-derived / finish / VM) at the finish stage; stage 1 writes it
  as one condition.
- Compound parts with derived groups (site 25) stay declined; admitting them is a witness-gated widening.
- The post-stage-1 tree is the finish stage's timing baseline (the owner's "even footing").
- THE SET STILL TO FIND (R1 (a), R5): a finish tracks only `to_find = demanded - resolved` (2.1a) and fills the
  rest arithmetically; both demand writers (today's `--no-captures` strip, the future per-group demand) feed it.
- MORE ANCHORS (R1 (c), R2): the `boundary` anchor row (a group boundary or an internal cut) is declared and
  unconsumed; section 3.4 counts what it would resolve (198 of 488 measured unresolved groups; every single-field
  predicate row, 3.5).
- A SURGICAL WINDOW (R4): a finish need not cover [S, E]; it can run anchored over the window between the
  bracketing anchors of the first and last unresolved boundary (2.1a), as a machine for that slice of the pattern.
  FLAGGED, NOT SETTLED (an oracle question for the finish stage): whether leftmost-first priority inside a slice
  with fixed outer bounds always equals the whole pattern's choice for the groups in it.
- The `unset-path` residual (290 groups, 3.4) needs a finish to decide WHETHER a group is set; no anchor removes
  that.
- The predicate shape's risk: tags on the right of a k-fold `&` (3.5).

## 9. Build units, in order

| unit | what changes | gate | size | binding checks (grep / anchor_map at this tree) | separable |
|---|---|---|---|---|---|
| U1 = RF-2 (+ K188) | the override's captures branch and `island_refuse` read row 1's recorded verdict; `--emit-ir`'s refusal reads it (K188) | artifacts byte-identical (no-mover); refusal TEXT moves: spec hunk, `REFUSAL_PATTERN` re-read, the liveness-divergence witness (a PLAN item from r226) and K188's CLI rows | S | no row anchors the moved lines; S3035, S40 re-run; S174 upstream | yes |
| U2 = RF-3 | one parameterised DFA success writer (guard, line shape, return expression as arguments), the four writers and emit_comb.c's fill through it | byte identity (`scripts/emit_sweep.py` over the corpus) | S-M | S788, S439, S510, S3031, S1135, S1144, S221, S190, S235, S82; a changed signature re-anchors every row on the 10 calls | yes |
| U3 the fact (dark) | `facts.def` row `group_offsets`, the walk, the E2 invariance and liveness agreement checks, the listing renderer, the lever row (read by nobody yet) | artifacts byte-identical; the listing gains one row (facts_listing.md hunk, listing pins re-pinned); the C fact agrees with the committed manifest on every corpus pattern or each disagreement is named; sabotage rows (1)-(4) | M | none anchored in `pf_check_e1`/`pcrec_pattern_kinds`; the facts include-graph check (`run_facts_checks.sh`) | yes |
| U4 the DFA consumer | row 1 reads the fact; the writer's per-group table; compound decline; lever wired; identity-gate manifest; witnesses; spec hunks (4.6); re-pins (4.5) | answer identity (make test, axes); movers = the manifest exactly (identity gate); NO abi bump expected (D207: program text of moved artifacts only; all-dead artifacts keep today's bytes); THE TIMING CHECK (section 6) gates the merge | M-L | sabotage rows (5)-(7); RF-3's rows re-run; S174; `m6read_check_sab_anchors.py`; `REACH_ONLY=1` mech run (a strategy fires in new places) | no (needs U1-U3) |
| U5 the VM consumer | section 5 | its own (section 5) | M | `vm_count_slots` S177, S305 and the save emission's rows | yes; DEFERRED (D77) |

If a reviewer reads U4's new fill lines as scaffolding rather than program text, U4 is an abi event (an abi bump,
its readers found by grep, the identity gate's (B) re-pin); the number is taken at landing.

## 10. Standing questions (docs/design/CLAUDE.md)

1. Measurement regime: RELEVANT. The census numbers are compile-side counts and oracle answer comparisons on the
   dev box (libpcre2 10.46, the tree's gcc 15.2 build); a different regime cannot flip a count. The timing
   check's regimes are section 6 (latency of one search or anchored call per subject, single thread, the dev
   box); a throughput regime would not change the verdict rule.
2. Independent control: RELEVANT. The fact is checked against libpcre2 (no shared source), by a model that shares
   no code with the future C walk, with a sabotage control that goes red; the population is counted by
   tdfaeval's unchanged instrument; the identity gate reads a committed manifest, never the C fact; the E2
   invariance re-derives the fact on a tree the lowering built.
3. What moves when data is regenerated: RELEVANT for the manifest: regenerating it (model + oracle) moves the
   identity gate's expected movers and nothing emitted; a regenerated manifest that differs is reviewed like a
   pin. No table, calibration or stamp is added.

## 11. Reproduce

    . scripts/tmpdir.sh; S=$PCREC_TMPDIR/scratch/fixcap; D=docs/design/dfa_engine/dfa_captures
    # population (box-queue job main-fixcap-census: a sweep of about 8,200 compiles)
    env PCREC=$PWD/build/pcrec TESTS=$PWD/tests BENCH=/home/pcrec/projects/pcrec-bench/bench CENSUS_DIR=$D J=12 \
      nice -n 19 python3 -I $D/eval_pcensus.py > $S/census.tsv
    SPIKE_DIR=studies/dfacap_spike python3 $D/fixcap_fact.py census $S/census.tsv $D/fixcap_hand.tsv > $D/fixcap_census_out.tsv
    SPIKE_DIR=studies/dfacap_spike python3 $D/fixcap_fact.py summary $D/fixcap_census_out.tsv $D/eval_census_out.tsv
    SPIKE_DIR=studies/dfacap_spike python3 $D/fixcap_fact.py oracle $D/fixcap_census_out.tsv $D/fixcap_hand.tsv
    PROTO_SAB=shift SPIKE_DIR=studies/dfacap_spike python3 $D/fixcap_fact.py oracle $D/fixcap_census_out.tsv $D/fixcap_hand.tsv
    # all patterns the VM takes for a capture (section 5's reach): FIXCAP_SELECT=capvm ... census ...
    # section 3.4, the residual (R3-R5)
    SPIKE_DIR=studies/dfacap_spike python3 $D/fixcap_fact.py residual $D/fixcap_census_out.tsv $D/eval_census_out.tsv captures-only
    # section 3.5, the predicate-shaped population (R6, R7); FAMILY in J1 J1C JA JB BLOW F2 F4
    SPIKE_DIR=studies/dfacap_spike python3 $D/fixcap_pred.py rows > $S/pred_rows.tsv
    FIXCAP_SELECT=any SPIKE_DIR=studies/dfacap_spike python3 $D/fixcap_fact.py census $S/pred_rows.tsv > $S/pred_fact.tsv
    awk -F'\t' -v f=pred:FAMILY 'NR==1||$5==f' $S/pred_fact.tsv > $S/pf.tsv
    SPIKE_DIR=studies/dfacap_spike python3 $D/fixcap_fact.py residual $S/pf.tsv - FAMILY
    python3 $D/fixcap_pred.py cells build/pcrec $S/pred_rows.tsv
    SPIKE_DIR=studies/dfacap_spike python3 $D/fixcap_pred.py states $S/pred_rows.tsv

`fixcap_summary.txt` holds the summary, both oracle lines and the residual of the committed run;
`fixcap_pred_out.txt` holds section 3.5's population, fact, residual per family and both R7 counts.
