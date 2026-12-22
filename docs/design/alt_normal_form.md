# One alternation normal form: folds are alternations, positions are sets at the seam

**Status: PROPOSED, rev 3** (lane altrev3, 2026-11-05; design only, no build go;
rev 2 was lane altrev2's).
Rev 0 was lane altdesign's; rev 1 (lane altrev1) applied the RULED critic round
`docs/dev/reviews/2026-11-05-r2-alt-normal-form.md` (every FIX-NOW fixed in
the text, PLAN items placed, DOC items fixed) and the owner's five rulings of
the same evening (§0.2). Changes from rev 0 are marked inline with **(r2)**;
the rev 0 decisions that held are kept unmarked. **Rev 2** applies the RULED
re-check `docs/dev/reviews/2026-11-05-r4-alt-normal-form-recheck.md` (and its
`verify.md`, whose PARTLY verdicts narrow SIM-1, SIM-4, RDY-4, RDY-8 and the
FIX-3 count); its changes are marked **(r4: ID)** and §15 maps every finding
to its section. Evidence for rev 2: `docs/dev/lanes/altrev2_evidence/`
(`probe.py`: span, every capture, callout count and mark, libpcre2 and pcrec;
`snd1.out`; `altnf_proc.py`). **Rev 3** applies the RULED readiness review
`docs/dev/reviews/2026-11-05-r7-alt-normal-form-ready.md` (and its `verify.md`,
whose PARTLY verdicts narrow RDY-2, RDY-6, SND-3, SND-4 and FIX-7): TEXT ONLY, no
design decision moves; its changes are marked **(r7: ID)** and §15 maps every
finding to its section. Rev 3's probes and cite re-checks (base `783a45ec0`) are
in `docs/dev/lanes/altrev3_report.md`. The build go is the owner's, after
span_pick 1e lands (§4.7); the build's CODE critic round re-checks the gates
against real output.
Plan row: [RUN-POS-SET]; siblings [LOWERENC-SEAL], [REQ-EMPTYCAT],
[REPEAT-RUN], [REQ-LOOKAROUND], [DFA-ALPHA-MERGE], [POS-ONE-DETECTOR].
Inputs: `docs/dev/lanes/altthink_report.md`, `docs/dev/lanes/rpsurvey_report.md`
(its derived москва/αβγ numbers are wrong, corrected by altthink).
Evidence: `docs/dev/lanes/altdesign_evidence/` (rev 0) and
`docs/dev/lanes/altrev1_evidence/` (rev 1: `cmp.py`, pcrec `--emit-main` +
`gcc -O1` against libpcre2-8 10.46 by ctypes, utf8 = UTF|UCP|MATCH_INVALID_UTF;
case files `*.tsv`, outputs `*.out`). Proposed decision: **D-next** (§12).

Rulings this note builds on (Frank, 2026-11-05): case folds are set up as
alternations and handled by the alternation logic (considering alternation
concatenation); for ASCII that may just be sets, for UTF-8 tries or other
reductions; the byte-encoding result may be the same as today. The kit hand-off
stays SETS unless a case is made that something richer lets SIMD do better.
The matcher's own caseless-class code (the VM's decode-and-test) is not the
target.

## 0. Premise tests and the owner's rulings

### 0.1 Premise tests (re-run)

- Rev 0's premise (`(?i)abcdÀefgh -e utf8`: the run starts AT À, `abcd` lost)
  holds; the critic round re-ran it.
- **(r2) SND-1 reproduced** before any text was written
  (`altrev1_evidence/premise.out`): `(?:ab|a|ad)` on `ad` = (0,1) in libpcre2
  and in `build/pcrec`; the width-grouped `(?:a[bd]|a)` = (0,2) in both; the
  other slot `(?:a|a[bd])` on `ab` = (0,1) against the original's (0,2);
  `(?:for|fo|fox)`/`fox` (0,2) vs (0,3); `(?:ac|x|xc)`/`xc` (0,1);
  `(?i)(?:αb|α|αd)`/`αd` (0,2) under utf8. Rev 0's stage 2b as written moves
  answers; §3.3 is the fix.
- **(r4: SND-1) Re-check SND-1 reproduced** before any rev 2 text was written
  (`altrev2_evidence/snd1.out` P0, libpcre2 and pcrec agree on every row):
  `(?:ab|a\Kd|ad)` on `ad` = (1,2), the merge rev 1's equal-width shortcut
  allowed, `(?:a[bd]|a\Kd)`, = (0,2); `(?:ab|(a)d|ad)` on `ad` sets group 1
  (0,1), the merged form leaves it unset; with `\1?` on `ada` the match moves
  (0,3) → (0,2). Rev 1's adjacency test was about STRINGS only; §3.2 now
  derives the refusal set from SIDE EFFECTS too, each row proved by a probe.

### 0.2 Owner rulings applied (r2)

| # | ruling (Frank, 2026-11-05, "Yes to all") | where |
|---|---|---|
| O1 | Run FACTS may use covering (superset) sets wider than any one alternative; facts only, never a tree rewrite | §3.1, §4.2 |
| O2 | Stage 1 = UTF-8 lowering alone; its extra movers (VM islands, dot / negated / `\p` / `\W`) listed as PREDICTED movers with gates; stage 1 classed honestly under D186 per regime | §5 stage 1 |
| O3 | Set positions ride along with the kit-seam work ([POS-ONE-DETECTOR] / D187) | §5 stage 3, §4.7 |
| O4 | Runs continue across mixed-byte-length case letters (о, Kelvin k) in PER-LENGTH PIECES now, `ci-moskva` the witness | §3.4, §5 stage 2p |
| O5 | The note NAMES the wider general form: every fixed-width piece of a pattern has ONE description; the alternation owner is one part; the siblings come in by design, staged later | §3.5, §9 |

The STOP RULE was checked against every ruling: none contradicts a CONFIRMED
finding. O4 is sound as a FACT (§3.4) but no reader pcrec ships today can
consume it; §3.4 says so prominently and designs the nearest sound form (the
fact now, its consumer through the kit), with the question in §13.

## 1. Goals

Ranked; the higher goal wins a conflict. **(r2)** each goal now names its
comparison and margin, and the ledger behind G3 is §2.3.

| # | goal | who benefits | measurable form (comparison, margin) |
|---|---|---|---|
| G1 | No answer moves | every caller | answer identity over the corpus and the bench patterns, every encoding, every axis (`make test`, `make test-axes`); libpcre2 differential (PC-3) unchanged; margin 0 |
| G2 | D186's bar per stage, per regime | users with pinned performance | each stage declares its kind PER REGIME (r2: stage 1 is no change on byte, a unit change on utf8 except the listed pick-flip cells, which are choice cells, §5); unit: no regime slower beyond noise; choice: no regime loses beyond noise, a loss narrows the flipped row; stage 1's byte emit diff is EMPTY over the named population (§5 B0, r4: FIX-4 spelled runnable) |
| G3 | One mechanism | maintainers | one owner of tree rewrites (§3.3) and one description of fixed-width pieces for facts (§3.5); the ledger §2.3 (deleted / merged / added, file:line) is the check, not "none added" (r2) |
| G4 | Caseless UTF-8 keeps its required runs | `-e utf8 (?i)` users | of the 1454 simple fold classes, those keeping the full `abcd<X>efgh` run: 513 today, EXACTLY 766 after stage 1 (r2: one form, Gate U2), about 898 after stage 2a (766 + the 132 equal-width classes whose hull is a cube of ≤ 2 members; inferred from the critic recount, the census confirms), 1403 after stage 3 at the ruled member bound 2 (1416 at 3, 1417 at 4 or more; r2, SIM-1; r4: FIX-5, a run "kept" counts continuity, the bits each reader tests are per reader, §4.4); the 37 mixed-width classes keep a full-width PIECE per length (§3.4) from stage 2p; `ci-greek-run` 0 → 3 positions at stage 1 (the seal's removal alone, §8 `s0`), 6 at stage 3 only at member bound 3 (§4.4) |
| G5 | Smaller caseless UTF-8 tables | object size, cache | no utf8 mover's DFA next-state table grows, compared PER MACHINE (r2: PREM-5/SIM-8); `(?i)москва` 1140 → 900 entries (−21%), `(?i)αβγ` 160 → 112, `(?i)Ελληνικά` 1430 → 1040 (r2: SIM-5's partial-merge figures) |

Non-goals: the VM's caseless class code; full case folding itself
([FULL-CASEFOLD], [SEQ-FOLD]); any statement of the kit's method (D157); any
reduction that enumerates a language (2^n words for n caseless letters); the
DFA alphabet re-merge (its own row, §10); **(r2)** a minimal or
language-canonical tree form (§3.3 "Order"); a trie produced by the owner for
the VM island (the island's trie stays A-ISL's, §3.3).

## 2. Where alternation facts come from today (inventory, checked)

### 2.1 Producers and readers

| site (file:function) | level | what it does with an alternation or class | role after this design |
|---|---|---|---|
| `src/parse/` (D23 fold) | code point | `(?i)x` becomes the class of x's simple fold set | unchanged: a class IS the one-symbol alternation |
| `src/opt/altcls.c` stage 1 (`altcls_walk_alt` merge), stage 2 (`altcls_factor_run`, `altcls_extend_prefix`) | code point, pre-callgraph | adjacent bare single-char class branches to one class; prefix factoring over consecutive branches, **(r4: FIX-6)** GROUPED by a shared literal first byte (`altcls_factor_run`) and keyed on the LONGEST common literal prefix of the group (`altcls_extend_prefix`, `altcls.c:200-258`: `(?:abx\|aby\|abz)q` is `ab(?:x\|y\|z)q` today, `RX_ALTCLS_FACTORED 1`), a branch that IS the key left as `A_EMPTY` in its slot; **(r2: PREM-7)** stage 1 FEEDS stage 2 (`altcls_walk_alt` merges, then factors the merged list), stage 2's remainders are never re-merged; lookaround bodies are leaves (`altcls.c:440-458`) | **caller of the owner** (stage 2b); both stages become owner rules (§3.3) |
| `src/opt/lower_enc.c` `lower_class_utf8` + `u8_box`/`u8_ranges` | byte, inside the new subtree | one branch per BOX (r2: a byte-range sequence, not a code point; PREM-7); boxes pairwise disjoint and prefix-free; wraps >1 branch in the `A_CAT(A_EMPTY, alt)` seal (`lower_enc.c:369-384`) | **caller of the owner** (stage 1); seal deleted |
| `src/facts/req.c` `rb_class_into` (`:549`) | byte | a class is a run position if it is one cube of ≤ `pos_set` members | the CLASS arm of the description (§3.5) |
| `src/facts/req.c` `rr_alt` (`:470`) + `rn_common_head`/`rn_common_tail`/`rn_hull_mask` (`:344`) | byte | cube hull of the common head and tail; `all = false` always | the ALT arm (stage 2a, 2p) |
| `src/facts/req.c` `rb_walk_at` `case A_EMPTY` (`:698`) → `rb_row_into` → `rb_assert_into` | byte | the empty string cuts the run like an assertion, because `kindrow.def:61` classes `A_EMPTY` as `ZERO` | **(r4: FIX-1/FIX-9)** the description's EMPTY arm (the unit of CAT) replaces this case; the kind row is untouched (stage 2a, §3.6) |
| `src/facts/req.c` `rb_rep_into` (`:538`) | byte | a repeat keeps only the body's best; nothing joined across an iteration | the REP arm, [REPEAT-RUN] (§9) |
| `src/facts/req.c` `rb_intersect` | byte | bytes necessary in every branch | unchanged (a different question) |
| `src/facts/kset.c` `pcrec_kset_walk`, `pcrec_span_walk`, `pcrec_width_walk`; `src/facts/startset.c` `ss_walk` | NFA / lowered AST | per-offset unions, shape-blind (measured identical) | unchanged (`pcrec_span_walk` deleted: superseded by kit_notes/cover_cap.md rev 4, 2026-11-15) |
| `src/ir/dfa.c` `refine_by` | NFA atoms | alphabet refined from class atoms, never re-merged; shape-SENSITIVE | normal form removes most of it; [DFA-ALPHA-MERGE] removes the rest |
| `src/gen/emit_vm.c` `vm_isl_words` (`:4079`) / `vm_isl_build` | AST | enumerates a literal language into a priority-tagged trie, singleton byte edges only; descends `A_WCLASS` on EVERY axis (`:4091`), and `vm_isl_single` (`:4011`) declines a multi-member class, so TODAY a wide class whose box split holds a byte RANGE (`[éè]` = one box `c3 [a8-a9]`) has no island while `[éà]` (two singleton boxes) has one | **(r4: SND-2/FIX-2, G-2)** stage 1: the `A_WCLASS` arm reads the class's code-point SET (`pcrec_wcls_set`), not its byte child, with today's admission stated as a predicate on the set (§5 stage 1); the admission's widening is [ENG-ISL-S2]'s class-member shape. **(r7: SND-1)** The arm is reached only where the walk HANDS it the class: the island's `A_ALT` and `A_CAT` spine walks (`:4115-4120`, `:4139-4144`) step the left child through `pcrec_ast_seethru` (`internal.h:2322-2326`), which unwraps `A_WCLASS`, so a class at a spine head never reaches the arm; stage 1 gives those two walks an island-local step that stops at the class (§5 stage 1) |
| **(r4: RDY-3)** `src/gen/emit_vm.c` `vm_det_seq` (`:1883`) / `vm_cursor_fits` (`:2042`) | AST | the cursor rung takes a quantifier body that is a deterministic class stride; `A_WCLASS` descends to the byte child, `A_ALT`/`A_EMPTY` decline, so a quantified multi-box class takes frames today | a READER of the stage-1 tree: a merged single box becomes a stride (`(?i)xé+y` utf8 VM `RX_VM_RUNGS 0x4u` today, the byte spelling of the merged tree `0x1u`); a predicted mover of stage 1, and of 2b at code-point level |
| `src/facts/endwin.c:301`, `src/gen/emit_vm.c:4093` | AST | private spellings of "the empty node is the identity" | **(r4: FIX-9)** unchanged by this note: each is a correct KIND test (`k == A_EMPTY`); they become readers of the description when G-1 makes the tail/island walks its readers (§3.5) |
| **(r4: FIX-7)** the DESCRIPTION (new module, `src/facts/` name at build) | code point AND byte | a pure function over a subtree, its alphabet a parameter (§3.5) | built by whichever of stages 2p and 2b lands first; read by the run walk (byte) and the owner (code point) |
| `src/core/cpset.c` `pcrec_cls_cube`, `pcrec_cube_of` | class bitmap | the cube detector | D187's one derivation |

### 2.2 Special cases this design deletes or merges (r2: corrected)

- **(1) `rr_alt`'s `o.all = false` is NOT a deleted special case** (r2: OWN-2,
  PREM-7). Its comment (`req.c:464-469`) calls `all = false` the GENERAL fact
  ("these bytes are common") and declines the same-literal `all` as a special
  case with an unmeasured population (D77). Rev 0 read it inverted. Stage 2a
  REPLACES it with a declared row (§6, rr_alt rows 1/1b/2) whose general form is
  the ALT arm of §3.5, and stage 2a is re-argued against D77 in §5: its
  population is measured BEFORE the build go.
- (2) The `A_CAT(A_EMPTY, alt)` seal in `lower_class_utf8`: a real deletion
  (two nodes and the comment). Its own comment calls it redundant since K123,
  and the abi event its comment names is real (§4.7, r2).
- (3) `A_EMPTY` walked as an assertion: **(r2: SLOT-2)** not deleted but
  re-classified at its owner. **(r4: FIX-1/FIX-9)** The owner is the
  description's EMPTY arm (§3.6), not a new kind-row value: a row value given
  to `A_EMPTY` alone would equal `k == A_EMPTY` forever (`src/core/kindrow.def`'s rule
  keeps node-dependent members such as `(?:)*` out of the row), and the
  description is the one place that can hold every member. The two private
  spellings (`endwin.c:301`, `emit_vm.c:4093`) stay correct kind tests until
  G-1 (§3.5).
- (4) `rb_class_into`'s and `rn_common_head`/`tail`'s two spellings of "a
  position" become one set-position constructor (stage 3, D187).
- (5) **(r2: OWN-1)** altcls's two stages become owner RULES (§3.3): its
  adjacent-class merge is the owner's sibling merge at width 1, its prefix
  factoring the owner's prefix rule. **(r4: FIX-6)** altcls's key is ALREADY
  the longest common literal prefix; what the owner adds there is (a) **(r7:
  SND-2)** M's reach across non-adjacent branches and over the heads and rests
  that P and S create (`(?:ab\b|ad\b)` → `a[bd]\b`: the remainder re-run is what
  merges `b|d`; for a fold shape M can already see, such as `(?:abx|aby|abz)q`,
  step M folds the whole list before P runs and the re-run is a no-op, so rev 2's
  "remainder re-merge `ab(?:x|y|z)q` → `ab[xyz]q`" named an addition that is
  not one), (b) set-valued keys (`[aA]b…`,
  a key position is any class), and (c) suffix factoring. Rev 1's "one-byte key
  widened" mis-stated the rule that moves `(?:abx|aby|abz)q`.
- Generalized, not deleted: (6) `u8_box`'s contiguous-only boxing; (7)
  `vm_isl_single`'s singleton edges (r4: SND-2: the island reads the wide
  class's SET, its admission unchanged, §5 stage 1); (8)
  [RUN-POS-SET]'s k/s first-byte handling, which is `rr_alt`'s existing common
  head/tail rule read over sets (r2: SLOT-4, OWN-7: §4.5, not "§6").

### 2.3 The ledger (r2: OWN-2; G3's check)

| change | where (file:line, base 7ffbd4deb; r4: every cite re-held at 569c57d3a and 82d95943c, no `src/` change between; r7: every cite this rev changes re-verified at `783a45ec0`; RDY-4/RDY-9: each stage brief re-greps at ITS OWN base, §4.7) | kind |
|---|---|---|
| the seal | `src/opt/lower_enc.c:369-384` | DELETED (stage 1) |
| altcls stage 1 adjacent-class merge | `src/opt/altcls.c:312` `altcls_walk_alt` | MERGED into the owner (stage 2b) |
| altcls stage 2 prefix factoring (r4: FIX-6, a longest-common-prefix key grouped by first byte) | `src/opt/altcls.c:180` `altcls_branch_peel`, `:200-258` `altcls_extend_prefix`, `:260` `altcls_factor_run` | MERGED into the owner; ADDED: remainder re-merge, set-valued keys, suffix factoring (stage 2b) |
| "empty is the identity" | `req.c:698` | (r4: FIX-9) MOVED into the description's EMPTY arm (stage 2a); `endwin.c:301`, `emit_vm.c:4093` UNCHANGED (kind tests; G-1) |
| two position spellings | `req.c:549` `rb_class_into`, `req.c:344` `rn_hull_mask` | MERGED (stage 3) |
| `o.all = false` | `req.c:470` `rr_alt` | REPLACED by a three-row table (stage 2a) |
| the owner (the one merge procedure §3.3, prefix/suffix factoring, the adjacency test §3.2) | new, `src/opt/altnf.c` (name at build) | ADDED (stage 1 merge only; 2b the rest) |
| (r4: FIX-7) the description, a pure function over a subtree with the alphabet a parameter, two call sites | new module (name at build); call sites: the run walk (`req.c`, byte), the owner (code point) | ADDED (by the first of 2p / 2b; the other adds its call site) |
| per-length pieces | the description's CAT and ALT arms | ADDED (stage 2p) |
| the island's set reading (r4: SND-2; r7: SND-1) | `emit_vm.c:4091` (`A_WCLASS` arm) and the two spine walks `:4115-4120`, `:4139-4144` | the arm moves off the byte child onto the set (a [CLS-TREE] S3 reader move), admission predicate stated; the two walks swap `pcrec_ast_seethru` for an island-local step that stops at `A_WCLASS` (the chain-size walk `:4211-4222` keeps `pcrec_ast_seethru`) (stage 1) |
| the `info` figure per reader, the member bound over `\|S\|` (r4: FIX-5) | `req.c` ranking; `limits.def:410-411` | ADDED / RE-RULED (stage 3) |
| R2 census obligation, R3 second core fact | §4.4 | ADDED (R3 only on its trigger) |
| (r4: FIX-3) deny levers | `-fno-altcls-merge` (bit 10), `-fno-altcls-factor` (bit 11), `-fno-req-run-fold` (bit 44) RE-SPECIFIED; one harness-only lever ADDED (stage 2a) | no new public bit (§11) |

Rev 0's "the special cases named deleted, none added" was false. The
simplification the owner is offered is the merge column: one rewrite owner
instead of altcls's two stages, one position constructor instead of two, the
seal gone, and **(r4)** one description read at both levels instead of a
code-point copy (FIX-7). **(code round r5, SLOT-7)** As built, "one
description at both levels" is CO-LOCATION, not one reader: the piece
description (`pcrec_pd_*`) is read only by `req.c` and the head description
(`pcrec_ph_*`) only by `altnf.c`, both in `src/facts/`. No parallel copy
exists (G3 holds); a single reader is G-1's work. Rev 1's "one unit value instead of three spellings"
is withdrawn (FIX-9): `req.c`'s spelling moves into the description, the
other two are correct kind tests until G-1.

## 3. The general form and its owners

### 3.1 The form (kept, sharpened)

A class is an alternation of one-symbol strings. An alternation of
capture-free, fixed-position branches (each position a SET over the level's
alphabet: code points above lowering, bytes inside it) is reduced
POSITIONALLY, never by enumerating its language. Two products come out of it,
with different obligations (O1):

- a **tree rewrite** must be EXACT and must keep leftmost-first preference
  (§3.2, §3.3); it is owned by the rewrite owner;
- a **fact** may be a SUPERSET (a covering set wider than any one branch:
  `(?i)β`'s second byte `{92,b2,90}`); it is owned by the facts walk, as the
  description of §3.5, never by the rewrite owner (r2: SLOT-3, the owner's
  hull output is dropped; it had no reader).

### 3.2 Preference: when moving a branch is safe (r2: SND-1, SND-2)

Leftmost-first answers `min{ i : branch i matches here and the continuation
succeeds }`. Two branches matching at one start consume either the SAME span
or spans where the SHORTER is a proper prefix of the LONGER (both start at one
offset of one subject). So moving branch j up past an intervening branch m
changes an answer only if m and j can match at one start with different
lengths. Hence the one adjacency test every rewrite uses:

~~Rev 1's test~~ (r4: SND-1, withdrawn: it spoke of STRINGS only, and its
shortcut "capture-free branches of EQUAL width always pass" let `j` move past
an equal-width `m` holding `\K`). **(r4: SND-1) The adjacency test, rev 2.**

Only a sibling MERGE moves a branch (prefix and suffix factoring work on
CONSECUTIVE / ADJACENT branches and reorder nothing). The owner merges a later
branch `j` into an earlier slot `i` (§3.3); `j` is then a fixed-position set
sequence (width `w`, positions `J[0..w)`), effect-free by construction, and it
moves up past every branch `m` between the two slots. Which `m` can tell?

- At a start where the subject begins with a string `s` of `j`, `m` changes
  the answer only by MATCHING there (if `m` fails, the original goes on to `j`
  exactly as the merged form does). A match of `m` at that start consumes a
  string `t` with `t` a prefix of `s`, `s` a prefix of `t`, or `t = s`, since
  both start at one offset of one subject.
- `t` a PROPER prefix or extension: the original answers `m`'s span, the
  merged form `j`'s (the premise shape `(?:ab|a|ad)`, P6b).
- `t = s`: same span. The two answers then differ only by what `m` WRITES on
  the winning path: a capture group anywhere in `m` (inside a lookaround
  included: P2), or `\K` (P0). Captures that `m` set and then lost by failing
  are restored by backtracking, so a write matters only on `m`'s winning path.
- Testing `m` against `i` is not needed: `i` keeps its place before `m`; every
  string of `i` meets `m` exactly as before (P6: `m = abc`, a proper extension
  of `i = ab` and unrelated to `j = ad`, holds on five subjects).

> **The adjacency test** (first match, per `m` strictly between the slot `i`
> receiving `j` and `j`'s old slot; `m`'s HEAD is the description's consumed
> positions from `m`'s start, read through zero-width nodes, `h` of them, all
> present in every match of `m`):
>
> | row | condition on `m` | result | why, witness (`snd1.out`) |
> |---|---|---|---|
> | 1 | some `p < min(h, w)` with `head(m)[p] ∩ J[p] = ∅` | PASS | `m` cannot match at a start where `j` matches, whatever follows `p` (`x\Kd`, `(x)d`, `a(x)`, `abc` vs `ad`: P1, P6) |
> | 2 | every way of `m` consumes exactly `w` (one width group, width `w`) and `m` WRITES nothing (no capture, no `\K`, no lookaround holding a capture) | PASS | only `t = s` is possible and nothing observable differs (`(?=a)ad`, `(?>ad)`, `^ad`, `\bad`, `a[dx]`: P5) |
> | 3 | otherwise | REFUSE | `a` (proper prefix, P6b), `a\Kd` and `(a)d` (same span, a write, P0), `(?=(a))ad` (P2); `m` with no head to decide by (a backreference, a variable, a subroutine call, a `consume` callout, an empty-able `m`) |

The refusal set, derived: a proper prefix/extension of `j`; a same-span `m`
that writes a capture or `\K`; an `m` the description cannot decide (TEXT
`ANY` kinds, `A_CALL`, an `m` whose head is shorter than the first position
that could separate it). **Held, not in the set:** zero-width assertions,
lookarounds without captures, atomic groups (P5), and **check callouts**: a
callout in `m` fires when `m` is merely TRIED, so moving `j` past it changes the
fire COUNT (P3: one fire in the original, none merged, both engines), but
`match_api.md` §11.6¶1 leaves fire count and order unspecified and gives a
PURE callee the backtracking-order answer; a check site only narrows `m`
(it consumes nothing), so the spans agree on every P3 row. A `consume`
callout is TEXT `ANY` and falls to row 3. **(r7: SND-5) The give-up case.**
"The spans agree on every P3 row" holds for callees that return pass or fail
only. A callee that GIVES UP (a negative return, libpcre2 rc -50) on a fire the
merge skips changes the answer: `(?:ab|(?C1)x|ad)` on `ad` returns -50 after one
fire, the merged-style `(?:a[bd]|(?C1)x)` matches (0,2) with none (libpcre2
10.46, `verify.md`; pcrec's own behaviour with a give-up callee was not
re-run). `match_api.md` §11.5¶1 propagates a give-up unchanged and §11.6¶1
gives a pure callee the backtracking-order answer, so a rewrite that skips a
fire a backtracking order would make is outside what §11.6¶1's answer covers
once the callee gives up. The `match_api.md` §11.6¶1 clarification (a
pure callee's answer is the backtracking-order answer for pass/fail returns;
fire count and order, and whether a fire that would have ended the match by a
give-up is made, are unspecified) travels as stage 2b's spec hunk (D80). **Verbs:** a backtracking verb
executed by a FAILING `m` moves the answer even when row 1 passes
(`(?:ab|a(*COMMIT)x|ad)` on `ad`: NOMATCH in libpcre2, the merge (0,2); P4,
also `(*PRUNE)`, `(*SKIP)`; `(*MARK)` moves the reported mark). pcrec refuses
`(*COMMIT)`, `(*PRUNE)`, `(*SKIP)`, `(*THEN)` and `(*MARK)` as outside its
scope with no module to come, and `(*ACCEPT)` requires module `verbs` (an
`(*ACCEPT)` ends `m`'s head, so row 1 cannot pass across it). A future module
that admits a backtracking verb adds a row 0 above row 1: `m` holds such a
verb → REFUSE, with P4 as its witnesses.

Budgets: moving `j` up never makes the merged form try `m` more often than the
original did, so step and callout-fire counts can only fall (the island's
budget argument, `tuning.md` §2.20¶5, has the same direction).

It is the boundary rev 0 lacked: "a maximal adjacent run" let width grouping
move `ad` past `a` (SND-1 of r2). In lowering the test is satisfied for every
pair by construction (UTF-8 boxes are pairwise disjoint and prefix-free, and
all of one class's boxes are effect-free), which is why stage 1 held 3112
soundness checks; in altcls it is computed (§3.3, its cost).

**(r7: SND-4) What row 2 reads.** Row 2's "consumes exactly `w`" is the CONSUMED
min/max width of `m`, never the group's width: a positive lookaround arm
(later, [REQ-LOOKAROUND]) gives a branch a group width that is not what it
consumes (`(?:ab|(?=ad)a|ad)` on `ad` is (0,1); the merged `(?:a[bd]|(?=ad)a)`
is (0,2), libpcre2). Row 1 reads non-consuming positions only at their
offsets. Not reachable at stages 1, 2p, 2b; stated so the later arm cannot
borrow the wrong width.

Factoring rules and the condition each needs (r2: SND-2, C2 in §8a):
- **prefix factoring** `K X1 | ... | K Xn → K(?:X1|...|Xn)` over CONSECUTIVE
  branches: K must be capture-free and FIXED-WIDTH (every way of matching K
  consumes the same span, so the original's order "every way of K with X1,
  then with X2" and the factored order agree on the first success). A branch
  that is exactly K stays as an EMPTY branch IN ITS SLOT (`(?:ab|a|ad)` →
  `a(?:b||d)`, measured equal on every probe, `premise.out`). The rests are
  arbitrary (`frank|fr(?:x*)ed` stays in the domain). A variable-width key
  moves answers: `(?:a|ab)c|(?:a|ab)b`/`abc` (0,3) vs factored (0,2).
  **(r4)** Callouts in the rests do not restrict the key: a key with two ways
  (`(?:a|a)`) re-orders the TRIED paths and so the fire count
  (`(?:(?:a|a)(?C1)b|(?:a|a)c)` on `ac`: libpcre2 2 fires, factored 1; P7),
  which §11.6¶1 leaves unspecified, while the first success is the same (two
  ways of a fixed-width capture-free key consume one span, so the first rest
  that succeeds succeeds with the first way). pcrec already merges `(?:a|a)` at
  altcls stage 1 and fires once on the unfactored pattern too (P7 row 1, the
  one DIFF in `snd1.out`, a count §11.6¶1 allows).
- **suffix factoring** `A C | B C → (?:A|B) C` over ADJACENT branches holds
  for any A, B (right distributivity keeps the TRIED order exactly, so callout
  fires agree too: P8) and **(r4: SND-4)** a C that is IDENTICAL AS A NODE,
  every capture index included: `(?:a(x)|b(x))` → `(?:a|b)(x)` moves group 2
  to group 1. pcrec refuses branch reset, so in pcrec a shared C is
  capture-free.
- **sibling merge** (two branches of equal width identical except at one
  position become one branch with the union there; **(r4: SIM-1)** identical
  at EVERY position is the zero-difference case: the later copy is absorbed)
  is prefix factoring on the fixed-width head, suffix factoring on the tail,
  and "a one-symbol alternation is a class" in the middle. It needs the
  adjacency test above for the moved branch; it is no longer a separate
  grouping step.

### 3.3 The rewrite owner (r2: OWN-1, OWN-4, SLOT-3, SIM-2)

One module, proposed `src/opt/altnf.c` (name at build): a pure function from a
branch list (each branch a node, with **(r4: FIX-7)** its description, §3.5,
computed at the caller's level) and the caller's RULE SET to a rewritten list,
applying THE PROCEDURE below: sibling merge under §3.2's adjacency test, prefix
factoring on a fixed-width key, suffix factoring. It reads no option and no
prior (a denied rule is removed from the rule set by the caller, §11),
allocates only new nodes, and knows no encoding (the alphabet is a parameter).

**(r4: SIM-1) THE PROCEDURE — the one specification of sibling merge.** Rev 1
had two (§6's first-match rule table and the "declared strategy" below), and
they disagreed (`aaa|aab|aba|bba`: the table's prefix rule fired first and left
3 leaf paths, the strategy 2). Rev 2 keeps ONE procedure; §6 now points here.
Over one alternation's branch list `L`, a ROUND is:

1. **M, sibling merge, to its fixpoint.** The MERGEABLE branches are the
   fixed-position set sequences (each position one class node; effect-free by
   construction). For each width `w` present, ascending; for `p` from `w − 1`
   down to 0 (*position-major, last position first*): group the mergeable
   branches of width `w` by their all-but-`p` key (hashing; sets compared by
   equality). Walk each group in list order keeping its HEADS (slots that
   received or may receive a fold); a member folds into the EARLIEST head it
   can reach (the adjacency test passes for it against every branch between
   that head and its own slot), taking the union at `p`; a member that reaches
   no head becomes one. Reach is monotone (a member that reaches a head reaches
   every later head), so the walk tries heads from the last backwards and stops
   at the first refusal. A member identical to a head at every position is the
   zero-difference fold: it is absorbed (`ab|ab` → `ab`). **(r7: SIM-1)** A mergeable
   branch identical at every position to an EARLIER mergeable branch is dead
   whatever lies between (the same string meets the same continuation and fails
   as the earlier copy did), so it is DROPPED with no reach test; without this
   a duplicate that reaches no head survives and pollutes P and S (`bba|bb|bba|bb`
   → `bb(?:a||a|)`, answers equal, `verify.md`). Sweep the positions
   again until a full sweep folds nothing.
2. **P, prefix factoring.** Over maximal runs of AT LEAST TWO CONSECUTIVE branches (r7: RDY-10) whose
   first position (a class node) is EQUAL, the key is the longest run of equal
   leading positions (each a class node, so the key is fixed-width,
   capture-free and single-way; set-valued positions allowed); the run becomes
   `K(?:rests)`, a branch equal to the key an EMPTY in its slot. THE RESTS ARE
   A BRANCH LIST: the procedure runs on them (r4: FIX-6; **r7: SND-2** the
   re-run serves P/S recursion and M over the heads and rests they create:
   `(?:ab\b|ad\b)` → P `a(?:b\b|d\b)` → S on the rests `a(?:b|d)\b` → M `a[bd]\b`.
   It is NOT a re-merge of what M already saw: `(?:abx|aby|abz)q` folds whole in
   step M, `ab[xyz]q`, before P runs, so no rule-P/S factoring occurs there).
3. **S, suffix factoring.** Over maximal runs of AT LEAST TWO ADJACENT branches (r7: RDY-10, SIM-7) ending in
   an identical node sequence `C` (§3.2, capture indices included), `C` the
   LONGEST common suffix of the run and runs cut by an equal LAST position (P's
   mirror, r7: SIM-7), the run becomes `(?:heads)C`; the procedure runs on the
   heads. A run of one branch is no run (it would give `K(?:)` and loop, r7:
   RDY-10). A branch holding a non-class item (a nested alternation from an
   earlier round, `a(?:b||d)`) is not a fixed-position set sequence, so M cannot
   fold it and only P and S re-run over it (r7: SIM-7). A width-0 branch is the
   empty sequence: step M's loop over `p` is empty at `w = 0`, so a zero-width
   duplicate (`(?:|)`, two EMPTY arms in a rests list) is dropped by the
   duplicate rule above, not by a fold (r7: SIM-5).
4. **Re-run rule.** If P or S changed `L`, run another round on `L`; stop when
   a round changes nothing.

Order M → P → S, argued: a merge removes whole branches, and a factoring
performed first can hide a merge forever (P's `a(?:a[ab]|ba)` keeps `aba` and
`bba` in different lists, which M alone would join); S last because it is the
only rule that shortens branches from the right, and M over the shortened heads
then runs inside its own recursive call. Termination: every rule strictly
lowers the number of position occurrences in the list (runs of at least two;
r7: RDY-10, so the sentence is true), so the fixpoint exists
and is reached. Witnesses (the review's three cells, recomputed from this text
by `altrev2_evidence/altnf_proc.py`, M modelled, 0 mismatches against a
brute-force leftmost-first oracle on every string up to length 4 with four
continuations): `aaa|aab|aba|bba` → `aa[ab]|[ab]ba` (M, then P and S find
nothing); `aab|bbb|bab` → M gives `aab|b[ab]b`, S then `(?:aa|b[ab])b`;
`ab|ab` → `ab`. **(r7: SIM-4)** Arrows in this paragraph name their rule set:
the first three are the full {M, P, S} result; the ones after "Also" are
step M's result alone (the lowering's rule set), and under {M, P, S} they
continue: `ab|abc|ad` → `a(?:[bd]|bc)`, `aaa|ab|aab` → `a(?:a[ab]|b)`, `ab|a|ad`
→ `a(?:b||d)` (§3.2). Also `ab|a|ad` unchanged (row 3 refuses), `ab|xy|ad` →
`a[bd]|xy`, `ab|abc|ad` → `a[bd]|abc`, `aaa|ab|aab` → `aa[ab]|ab` (row 1:
`ab` and `aab` differ at position 1).

**Rule sets per caller.** Lowering (stage 1) calls with {M} only (O2: its boxes
gain nothing from factoring that the class spelling does not already have, and
the stage stays "lowering alone"); altcls (stage 2b) calls with {M, P, S}. A
deny removes rules: `-fno-altcls-merge` removes M at both callers,
`-fno-altcls-factor` removes P and S (§11).

**(r4: SIM-5) The cost bound the build lane states.** Per sweep: O(n·w) to
hash the keys, plus the adjacency checks of each attempted fold. Each branch's
facts the test reads (its width group, head sets, `h`, WRITES) are computed
once per round; a prefix count over the list of branches that are NOT
"width-`w`, WRITES-free" makes row 2 an O(1) check over a whole span, so the
common case (a word list of one width) costs O(1) per fold, and only spans
holding a branch of another width or a writer pay O(span · w). The critic's
205k tests for 1,296 words become one prefix-count lookup per fold. The lane
measures the worst case over the corpus, the bench and the widest UCP classes
and states it.

**(r7: SIM-3) What that bound does not cover, and the declared bound that
does.** The O(1) path is for same-width writer-free spans only. A mixed-width
keyword list (the common user shape) pays O(span · w) per attempted fold:
random mixed-width lists of n = 200, 400, 800 branches cost 994, 5,327 and
35,719 adjacency calls in the verifier's count (the critic's own, 1,600
branches: 209k), quadratic; "computed once per round" goes stale inside a sweep
because each fold deletes a branch and shifts slots; and at code-point level a
position is an interval list of unbounded length, so set equality and
intersection cost O(intervals), which the branch-and-position count above
does not see. Stage 2b therefore states (a) an INCREMENTAL structure: the
per-branch facts (width, head, WRITES) are computed once per round and
maintained at a fold, never recomputed per attempt, and the prefix counts
survive slot shifts (the structure is the lane's choice, the property is
stated); (b) a WORK BOUND, a `limits.def` row (tier "compile budget", value set
by the 2b census over corpus and bench, no presumed value) counting adjacency
calls plus interval comparisons per alternation (since K198 also what the merge
passes read, at a price of its own; `src/opt/altnf.c`'s header lists what is
charged and what is not), over which the owner leaves
the REST of that list as it is (sound, today's form; a decline, never a
refusal); (c) the lane's measured worst case, as above.

**(r7: RDY-8/FIX-5) The recursion keeps its declared depth bound.** THE
PROCEDURE recurses on P's rests and S's heads (and M over them). Today's
factoring recursion is bounded by `PCREC_MAX_ALTCLS_FACTOR_DEPTH`
(`limits.def:173`, 64 levels, "compile budget"; `altcls.c:258-264`: it counts
SPLITS, and past the cap the remaining sub-groups DECLINE and stay as they
are, never a refusal; `limits.h:315` and `src/opt/CLAUDE.md:70` describe it).
Stage 2b KEEPS the row and re-words it to the procedure's recursion
("how deep the procedure may recurse into a rest or head list that a rule
just created"), value 64 unchanged until the 2b census says otherwise; the
limit's description in `limits.def`, `limits.h` and `src/opt/CLAUDE.md` are
its readers (D80). Length-shaped axes (a long common key, a long spine)
stay iterative (D10), as `altcls.c:78-85` states for today's loop; only
split depth recurses.

**(r7: SIM-2) P and S factor only CONSECUTIVE (S: ADJACENT) branches, M
reaches across the branches the adjacency test passes.** The asymmetry is
stated, not fixed: a branch that passes the test can still block factoring
(`frank|xyz|fred` stays as written, while `frank|fred` becomes
`fr(?:ank|ed)`; today's altcls agrees, `FACTORED 0` / `1`). The
never-picked drill (add one fresh branch that cannot merge and passes row 1
against everything) leaves the others' merging unchanged for M (0 of 6,000
lists) and changes it for P/S (about 1,300 of 6,000). A move-then-factor rule
(M's reach applied to the factoring) is a LATER row, its trigger a corpus or
bench keyword list that loses its trie to an unrelated branch (no row is
filed by this note; the manager files it).

**(r7: SND-3) What "position" means in M, P and S.** A position in M, P and S is
a CLASS NODE on the branch's CAT spine and nothing else. Only the adjacency
test's row 1 reads THROUGH zero-width nodes (to bound the head, §3.5). A lane
that borrowed the through-zero head as P's key would cross `\K` and
lookaheads and move answers (`(?:x\Kac|xab)` on `xac` is (1,3) in libpcre2;
the factored `xa(?:c|b)` is (0,3)).

**(r4: SND-5) Reach: lookaround bodies are not entered.** The owner walks the
alternation spines altcls walks today, which treat `A_LOOK` as a leaf
(`altcls.c:440-458`). It does NOT enter lookaround bodies until [VLOOKBEHIND]
lands: prefix factoring inside a lookbehind turns accepted patterns into
refused ones (`(?<=ab|a)x` compiles and matches (2,3) on `abx`; its factored
`(?<=a(?:b|))x` is refused "variable-length lookbehind is not implemented",
libpcre2 accepts both: `snd1.out` P9, also `(?<=xab|xc)y`). After
[VLOOKBEHIND], entering a lookbehind body is its own row: factoring there needs
equal-width rests or the bounded-variable support the row brings. Lookahead
bodies stay leaves for altcls's own reason (no producer, D77). The byte-level
call (stage 1) is unaffected: a merge keeps every box's width, so a class
inside `(?<=[aé])` stays fixed-width (K123).

| site | relation |
|---|---|
| `lower_class_utf8` | caller, byte level, over `u8_box`'s boxes; sibling merge only (stage 1); the adjacency test is true by construction |
| `altcls` | caller, code-point level, over every alternation spine it walks today, lookaround bodies excluded (stage 2b); its two stages become the owner's merge and factoring rules (r4: FIX-6: its key is already the longest literal prefix; the owner adds set-valued keys, suffix factoring and M's reach over the heads and rests P and S create; r7: SND-2) |
| `req.c` | NOT a reader of the owner. Facts come from the description (§3.5); the owner's output is a tree like any other |
| the description (§3.5) | (r4: FIX-7) the owner READS it at code-point level (merge candidacy, the adjacency test's head and WRITES); the run walk reads it at byte level |
| VM island | NOT a reader of the owner (r2: SLOT-3). The island's priority-tagged trie stays `vm_isl_build`'s until A-ISL (roadmap R04, HELD) replaces it; (r4: SND-2) stage 1 moves its `A_WCLASS` arm onto the class's code-point set, admission unchanged (§5) |
| kset, startset | shape-blind; nothing to change |
| NFA/DFA tables | (r2: PREM-4) shape-SENSITIVE: table size follows the spelling; the owner shrinks them as a side effect, [DFA-ALPHA-MERGE] is the general fix |

**Tries (criterion 2).** Prefix factoring applied recursively IS a trie with
set edges (`fr(?:ank|ed)`, `a(?:b||d)`), so the owner produces trie-shaped
TREES for user alternations at stage 2b; for UTF-8 classes it produces the
"other reduction" (sibling merge, prefix sharing being already implicit in
`u8_box`). No separate trie OUTPUT is promised to any reader (r2: OWN-4).

**Order (r2: SIM-2).** The fixpoint is EXACT whatever the merge order, but not
confluent: the critic's drill found grids whose final branch count depends on
the order (**(r4: SIM-4)** `\p{Lu}`: 664 boxes → 67 last-position-first, 105
first-position-first; over all 24 position orders the counts are
{67, 68, 81, 82, 90, 91, 104, 105}, so the declared order is the best of the
24 there; rev 1's "76 vs 66" does not reproduce under any order and is
withdrawn). Decision: the owner is called **a reproducible reduction, not a
canonical form**, with ONE declared order, *position-major, last position
first*, which is step M of THE PROCEDURE above (the critic's 13M pair compares
for `\p{L}` are the pair scan's, which hashing replaces). Fold classes are
confluent under every order **in their box COUNT** (**r7: SIM-6** 0 of 1454 differ; the
FORM differs for one class, {U+0395, U+03B5, U+03F5}: `CE[95 B5]|CF B5` declared
vs `CE 95|[CE CF] B5` first-position-first, same count, different emitted
bytes; and `\p{Nd}`'s 39 is not the best order, 38 under 5 of the 24), so
nothing but a gate on the wide classes holds
the declared order in place: stage 1's Gate U1b pins it. In lowering the input is itself a function of the class's
code-point SET (normalized intervals → ordered boxes), so the output is a
function of the set: canonical PER SET, which is all G5 and Gate U3 need.
Last-first matches the measured partial merges (β → `ce [92 b2] | cf 90`).
At code-point level (2b) the input order is the user's priority order and no
canonicalization is possible or wanted.

### 3.4 Concatenation and per-length pieces (r2: OWN-3, ruling O4)

**What the owner does with concatenation: nothing, by design.** The byte-level
owner sees one class at a time (§4.1's splice argument forbids neighbours), and
the code-point owner one alternation. Concatenation is composed in the FACTS,
by the description's CAT arm (§3.5), which is where "considering alternation
concatenation" is answered: `(?i)αβγ`, `(?i)abcdÀefgh` and every fold beside
literals become one run because the CAT arm joins the ALT arms' exact or hull
positions. Tables (G5) get no cross-alternation rewrite; [DFA-ALPHA-MERGE] is
the general answer for them.

**Concatenation through a mixed-width alternation (O4).** A mixed letter
(`(?i)о` = `d0 be | d0 9e | e1 b2 82`; Kelvin `(?i)k` = `6b | 4b | e2 84 aa`;
37 simple-fold classes) has WIDTH GROUPS (per byte length) and no position
product across them. Distributing the neighbours into the groups gives one
fixed-width PIECE per total length:

    X (G2 | G3) Y   =   X G2 Y  |  X G3 Y

The CAT arm therefore carries, per subtree, a small set of width groups, each a
position-set sequence (a hull per width: a superset, O1); CAT is the product
(widths add, sequences concatenate, groups of one total width hull-merge),
ALT the union (same-width groups hull-merge). `(?i)москва` (о, с, в mixed:
U+1C82, U+1C83, U+1C80) gives four pieces, widths 12 to 15; the width-12 piece
is `d0[9c bc] d0[9e be] [d0 d1][81 a1] d0[9a ba] d0[92 b2] d0[90 b0]`, which
the run walk ALREADY reports as a 12-position run when the piece is spelled as
a byte pattern (`req_whole_run d09cd09ed081d09ad092d090/ffdfffdffedfffdfffdfffdf`,
measured, cube domain, no stage 3 needed). Kelvin in `(?i)xyzkabc` gives a
7-byte and a 9-byte piece.

**(r7: RDY-6) A piece position's domain.** "Hull" in this section means the
position-wise UNION of the merged groups' byte sets, never a cube hull. A piece
position is the exact union SET of its alternatives' bytes at that offset
(D187's position form: inert, with no member bound, since `pos_set` 2 belongs
to scan candidates and the single run, and nothing scans a piece); it is
rendered in `--emit-facts` (`facts_listing.md` §4.1.2) as a set list, one
sorted byte list per position, not as a value/mask pair: ι's width-2 group has
`{85,99,b9}`, whose cube hull (mask `0xc3`) has 16 members, and `{cd,ce}`,
whose hull (`0xfc`) has 4, so the two renderings differ. Bit 44
(`-fno-req-run-fold`) does not touch pieces (it denies run positions). EMPTY
inside a piece is a CUT until stage 2a, exactly as in the single run (the
piece reader does not read the unit); 2a flips both together.

**The soundness statement of a piece set**: every match contains, at
contiguous offsets, a substring in ONE of the pieces' position products. A
single-run reader cannot use it (no one piece is in every match); it keeps
reading the single run, derived as today (the common head and tail across the
groups, `off` from `maxw`).

**PROMINENT (stop-rule check on O4).** The piece set is sound and computable
now, but **no consumer that pcrec ships can use it**: every pcrec run reader
needs ONE run in every match, and searching for "one of these runs" is a scan
FORM, which is the kit's choice (D157). The nearest sound form, adopted:
stage 2p computes and states the piece set as a core fact (the description's
CAT/ALT arms), shows it in `--emit-facts`, and the manager files a request to
the kit asking whether a form exists that consumes it. **(r4: G-4, FIX
ruling check)** The fact stays on pcrec's side (the facts listing) at 2p: it
crosses the seam with its consumer, as a field the kit's `fields.def` declares
(`docs/design/memfn/row_contracts.md`: a field added later is DECLINED until declared; `memfn/src/fields.def`), and that
crossing is the kit's `MF_SITE_ABI` event, not 2p's.
`ci-moskva`'s witness at stage 2p is therefore a FACT witness (§5 S-p), and
its speed witness arrives with the consumer. If Frank wants pcrec's own
derived pick to consume pieces before the kit does, that is a new pcrec-side
scan form and a question (§13 q1).

**Bound.** The group count is bounded by a declared limits row whose value the
stage 2p census sets (no silent default: the census reports the distribution
over corpus and bench; `ci-moskva` needs 4). Over the bound a subtree's groups
collapse to today's common head/tail (sound, today's answer). **(code round
r5, TRD-5; doc aligned by lane altfix)** The code reads the bound more weakly
and as soundly: over `PCREC_MAX_REQ_PIECES` (10, equal to the bench's peak,
21 altwide files at exactly 10, no headroom) it DROPS the subtree's piece
description and keeps the facts it had without one, rather than collapsing
the groups. Inert today (no consumer reads the pieces); the bound is
re-derived with headroom, and the collapse built if a consumer needs it,
when the first consumer lands (a plan item filed at landing). **(r4: RDY-6a)**
The census runs BEFORE the `limits.def` row lands (provenance tier, its value
the census's), so the row never holds a presumed value.

### 3.5 The wider general form: one description per fixed-width piece (r2: SLOT-6, ruling O5)

Every fixed-width, capture-free piece of a pattern has ONE description: a small
set of width groups, each a sequence of position SETS with an `exact` bit,
built bottom-up over the lowered tree. The arms:

| node | description | stage / row |
|---|---|---|
| CLASS | one group, width 1, one position (the set) | today (`rb_class_into`); sets at stage 3 |
| EMPTY | one group, width 0: the UNIT of CAT | stage 2a ([REQ-EMPTYCAT] direct half); (r4: FIX-9) this arm IS the unit's owner, the kind row untouched (§3.6) |
| CAT | product: widths add, sequences concatenate, same-width groups hull-merge | today for one group (`rr_cat`); several groups at stage 2p |
| ALT | union: equal-width groups hull-merge (`all` survives iff every branch exact and the union exact); this note's normal form is ALT's REWRITE side | (r4: RDY-6b) 2p builds the group list, the equal-width hull merge included; 2a's single run reads its one-width group (rows 1/1b) |
| REP{n,n} | power: the body's description n times (truncated at the run storage bound) | [REPEAT-RUN] (later) |
| REP{m,n}, m < n | head = body^m and tail = body^m as affixes, nothing exact across | [REPEAT-RUN] (later) |
| positive LOOKAROUND | a NON-CONSUMING piece at an offset: a lookahead's fixed prefix at offset 0, a lookbehind's fixed suffix at offset −width; it INTERSECTS position-wise with the consumed pieces it overlaps and extends the run where it reaches past them | [REQ-LOOKAROUND] (later) |
| negative lookaround, backref, variable, call | walls (no description) | unchanged |
| a variable-width subtree | no description; its fixed head and tail affixes are descriptions at its edges (`rr_alt`'s common head/tail rule) | today |

**(r7: FIX-1/RDY-5) The adjacency head uses TODAY's arms.** The head arms the
adjacency test reads at stages 1, 2p and 2b are today's: a repeat with
`rmin >= 1` contributes NO head (`req.c:650-662`: only the body's best run
survives, never its head or tail), so `(?:ab|ax+|ad)` has head `a` (h = 1), row 1
cannot pass and row 3 refuses (answer (0,2) either way). A REP head (the body's
head across a repeat) is [REPEAT-RUN]'s, not 2b's: building it in the SHARED
module would give the run walk, its reader after 2p, heads across repeats, a run
mover both 2b and 2p deny. Taken: (a), no REP head until [REPEAT-RUN]. The
alternative (b), a head-only column the run never reads, is not taken (FIX-2
would then apply twice).

Readers: the required run (the best stretch of a group; one run when one
group; the piece set when several), the VM island (a small exact description
is a word list: A-ISL's decision), altcls/the owner (the `exact` bit and the
fixed-position sequence decide whether a rewrite is legal). The note's rewrite
owner is the ALT arm's rewrite side. Neither API is frozen ALT-only: the
stage 2a/2p build lands the description with its group list even though only
CLASS/EMPTY/CAT/ALT fill it.

**(r4: FIX-7) Phase and home: one pure function, two levels, two call
sites.** altcls runs BEFORE the call graph and the lowering
(`compile.c:2819` → `:2854` → `:2962`), at code-point level; the run walk runs
over the LOWERED tree (`req.c:107`). Rev 1 named the owner a reader of a
description it built only over the lowered tree, which would have forced either
a second, code-point description (the parallel mechanism G3 removes) or an
unstated two-level one. Decision, rev 2: **the description is a pure function
over a subtree, its alphabet a parameter**, in its own module (name at build,
under `src/facts/`): a position is a set over the level's alphabet (the
class's code-point set above lowering; a 256-bit byte set inside it, which is
D187's position form and which the run reads as a cube through
`pcrec_cube_of` until stage 3; **(r7: RDY-9)** `pcrec_cube_of` takes an
interval list (`cpset.c:394`, `internal.h:2301`), not a 256-bit set, so a
byte-set position reaches it through its interval list, a conversion the
stage-3 build states). Two call sites: the owner (code point, inside
altcls, before the call graph; it allocates nothing in the tree, so the
splice argument of §4.1 is untouched) and the run walk (byte, `req.c`), which
becomes a READER of the byte-level description (best stretch, `off`, ranking,
truncation stay the run's). Argued against the other option the review named
(the owner keeps its own smaller width/position test): the adjacency test
needs the HEAD of an arbitrary intervening branch (a quantifier, a nested
alternation, a lookaround read through, §3.2 row 1), which is the
description's head affix over every arm; a "smaller test" grows into the same
arm table, a second copy of it. Cost: one module with a set-ops parameter
instead of a function inside `req.c`; the ledger row is ADDED (§2.3).
Which stage builds it: the first of 2p (byte call site, the group list) and
2b (code-point call site); the other adds its call site. Columns the module
carries beyond rev 1's: per group `exact`; per subtree the head/tail affixes
and min/max width; and **(r4: SND-1) WRITES** (the subtree holds a capture or
`\K`, a lookaround's body included), the one fact the adjacency test reads
that no run reader needs. The head is read through zero-width nodes for the
adjacency test (they consume nothing, so the consumed positions are a
superset bound); the run reader keeps cutting at ZERO kinds (§3.6).

**(r7: FIX-2) Two head columns and WRITES, each node kind's rule stated per
column.** One module carries TWO heads with OPPOSITE rules, and they must not
be one column:

| node | run head (byte level; the run reader) | adjacency head (code-point level; the owner) | WRITES |
|---|---|---|---|
| `A_LOOK` | CUT: contributes nothing and ends the head (`req.c:55-60`: a lookbehind's bytes sit BEFORE the match start, so joining across it claims contiguity through bytes the run refuses to look at; `req.c:698-716`) | read THROUGH: consumes nothing, the head goes on past it; its body's bytes are not head positions | yes iff the body holds a capture or `\K` (the body is descended) |
| `A_KRESET` (`\K`) | CUT | read through | yes |
| `A_CTX`, `A_EOL`, `A_GSTART` (assertions) | CUT | read through | no |
| check callout | CUT (`A_CALLOUT`, `req.c:698-716`) | read through (§3.2: held) | no |
| `consume` callout, `A_BREF`, `A_VAR` | declined (empty set) | no head: row 3 | unknown = yes |
| `A_CAP` | transparent | transparent | yes |
| `A_CALL` | wall | wall (reads no cached field, FIX-3) | unknown = yes |

WRITES has a third state, UNKNOWN (`A_CALL`, a node whose arm the module does
not know); unknown is treated as writes, so row 3 refuses. The leak of the
adjacency head into the run is a sabotage witness of its own: **S-L** (stage 2p
or 2b, whichever builds the module first): `(?<=foo)bar` against `foobar`
searched from offset 3 ((3,6) expected; the correct run is `bar@0`, 24 bits,
measured via `--emit-facts` at `783a45ec0`); a sabotaged run head that reads
through the lookbehind joins `foo` into a 48-bit run `foobar@0`, both clear the
floor and the domain, and the sabotaged pre-check, searching `foobar` from the
start offset, rejects the subject (NOMATCH). Hand-derived, not built.

**(r7: FIX-3) Width unit, the module's own widths, the `A_CALL` wall.** The
description's min/max width columns count the SYMBOLS of the alphabet
parameter: characters at code-point level, bytes at byte level. `req.c:96-102`
names the confusion as a bug that deletes matches ("NOT `pcrec_cwmax`, which
counts characters: on the lowered tree a `(?i)s` under utf8 is up to two
bytes"). The module computes its OWN widths per call; it does not call
`mrl.c`'s `pcrec_minw`/`pcrec_cwmax`, because `src/facts/CLAUDE.md:7` already
records the `facts -> opt` back-edge, and an opt -> facts -> opt call cycle on top
of it is the exact shape that note warns against. At altcls's phase `A_CALL`'s
cached widths are unset (`internal.h:2036-2060`: a walker may run before the
fixpoint, so the arena's zero must be the sound answer), so the `A_CALL` arm is a
WALL at code-point level and reads no cached field.

**(r7: FIX-4) The module's home and interface.** `src/facts/CLAUDE.md:7` says a
derivation reads the SEALED IR; the code-point call runs BEFORE E1's seal
(before the call graph), so the module is not a derivation in that sense but a
node-grain pure function over an unsealed subtree that reads no sealed fact. Home:
`src/facts/`, with a stated carve-out in that directory's CLAUDE.md for
node-grain pure functions of that kind (the layer direction is opt -> facts,
the allowed one; the module reads no sealed fact at code-point level). The
interface is ARM COMBINATORS (class, empty, cat, alt), not a whole-subtree
call: `req.c`'s iterative spine walk calls the combinators as it already walks
(one walk, no parallel copy, 2p's claim), and the owner calls them per branch.
A whole-subtree call at every `A_ALT` node of a left-nested spine would re-walk
the spine below it, O(n²) on a 20,000-branch alternation, and a second walk.

**(r7: FIX-8, NOTED) The description with its alphabet a parameter is the third
member of a family nobody has named**: "the alphabet is a parameter and every
caller states it" (parse's fold parameter; the exposed `u8_ranges`/`u8_box`;
this description). General form: ONE alphabet descriptor (set operations,
information, `cube_of`) beside the encoding descriptor. It unlocks
[DFA-ALPHA-MERGE] and G-1 on their own triggers, nothing here builds it. The 2a
lever (§5) is the first TEST-ONLY lever on a core FACT; the general form of that
is `facts.def`'s deny admitting a harness source, its trigger a second such
change. No plan row is filed by this note.

**(r4: G-1..G-4) The family and its general form.** This note is the third
member of a "canonical set, derived spelling" family: [CLS-TREE] S3 (the
`A_WCLASS` holds the code-point SET, the byte tree is its derived spelling),
D187 (a position is a SET, a cube is derived), and this note (a fixed-width
piece has one description, the owner's trees are derived spellings). The
general form, its pieces named with triggers (no plan row is filed: each
trigger is inside a row that exists):

| id | general form | trigger | where it lands |
|---|---|---|---|
| G-1 | ONE anchored position-set description whose readers are the run, the start set (offset 0), kset (head offsets), the end window (tail) and D172's spans: kset/startset/endwin become readers and their parallel walks go | a census showing the description's head positions equal (or refine, through width groups) kset's on corpus + bench | the stream manifesto's "cross-engine pieces"; [REQ-LOOKAROUND] reads the same pieces |
| G-2 | the island reads the `A_WCLASS` SET, not the byte tree (shape-blind words) | ADOPTED for its reading at stage 1 (SND-2); its admission widening, [ENG-ISL-S2]'s class-member shape, was TRIGGERED by code round r5 EMIT-1 (bench altwide w-256, ~60x) and built by lane altfix: a byte class is read as its member words, the size row counting the chain before rule M's folds (EMIT-3) | stage 1; review r5 altcode EMIT-1/EMIT-3 |
| G-3 | the information of a position is a property of the READER (a set reader `info(S)`, a cube reader the popcount of what it tests) | the first stage-3 R2 listing where a picked run's cube-reader information is under the floor | §4.4 (adopted as the rule for stage 3) |
| G-4 | the piece set crosses the kit seam only as a field the kit's `fields.def` declares | the kit's answer to §3.4's request | §3.4 (2p keeps it pcrec-side) |

### 3.6 The unit's owner is the description's EMPTY arm (r2: SLOT-2; r4: FIX-1, FIX-9 revise it)

~~Rev 1: a new kind-row TEXT value `UNIT` for `A_EMPTY`, "`-Wswitch`-complete,
so a missed reader is a compile error".~~ **(r4: FIX-1)** That claim was false
for a new TEXT value: the `-Werror=switch` pragma covers only
`pcrec_kind_row`'s switch over `AKind` (`internal.h:2477-2492`); the four
`.text` switches (`req.c:581`, `startset.c:82`, `nfa.c:596-610`, `mrl.c:486`)
only WARN outside `make strict`, and `possessify.c:446/501/924` are
`== KTEXT_ZERO` tests nothing catches (a missed one silently declines
possessification or the whole Glushkov build and moves BYTE artifacts).
**(r4: FIX-9)** And the value would have one member forever: `src/core/kindrow.def`
states kind-level answers only, so the unit's other members (`(?:)*`,
`(?:){3}`: a repeat whose body has a width-0 exact description) are
node-dependent and can never be rows; `UNIT` would equal `k == A_EMPTY` at the
cost of a value seven readers must learn.

**Decision, rev 2: the kind row is untouched.** `src/core/kindrow.def:61` keeps
`A_EMPTY` at TEXT `ZERO`; no reader of `.text` changes, so the possessify
exposure and the kind-row mech plants (`S1638`-`S1641`, `S1653`'s KIND_ROW
reading) do not move. The unit lives in the description's EMPTY arm (§3.5,
already "the UNIT of CAT"): the run walk's `case A_EMPTY` (`req.c:698`) becomes
the description's EMPTY arm (width 0, exact, no positions), which CAT treats as
its identity. The node-dependent members join through the same arm table when
[REQ-EMPTYCAT]'s quantified half decides them (§9 S2). `endwin.c:301` and
`emit_vm.c:4093` keep their `k == A_EMPTY` tests (correct kind tests, not
special cases of a general fact) until G-1 makes those walks readers of the
description. Assertions stay a cut for the RUN reader: treating a zero-width
test as the unit is sound for the run (consumed bytes stay contiguous) but its
population is unmeasured (D77), so it stays a decline with its own census
question in [REQ-EMPTYCAT]; the adjacency test reads through them (§3.5).

## 4. The seven questions, decided

### 4.1 Where the normal form lives (Q1) — kept

**Decision: one owner (§3.3), two callers, staged: lowering first, altcls
second.** A single post-lowering pass over USER alternations is ruled out: it
would rebuild nodes that contain group roots, and `pcrec_callgraph_build`
caches `u.call.body` pointers into the tree; `pcrec_lower_enc` is legal below
the call graph only because it SPLICES IN PLACE. So the byte-level call sits
inside `lower_class_utf8` (new nodes only) and the code-point-level call sits
in `altcls`, which already runs before the call graph and already rebuilds.
Lowering-only would leave user alternations on the old path, the parallel
mechanism Frank asked to remove; hence both callers, in two stages with
different kinds (§5).

### 4.2 Exact vs superset, and what `all` means (Q2) — kept, ruled (O1)

**Decision: superset hulls ARE allowed into facts; exactness is required only
for rewriting.** The run is already a product of position sets (`rr_pos` sets
`all` for a cube; `frank|fred` reports `fr[ae]`, measured). The statement every
reader relies on: *every match contains, at contiguous offsets, a substring
whose i-th byte is in position i's set; the run begins at most `off` bytes into
the match*. `all` (internal to `req.c`) means "every match of this subtree is
exactly `head.n` bytes and its i-th byte lies in `head` position i". Stage 2a
corrects the stale `RbRuns` comment ("EXACTLY the one literal string") and
extends `all` to alternations per §6.

**(r2: SND-6)** A cube-wanting reader of a non-cube set position (stage 3)
takes the cube HULL (the closure `K' = Ka & Kb & ~(Ta ^ Tb)` over the members,
a superset, sound) or declines the position; it never uses
`pcrec_cube_of`'s `false` as "no constraint" and never ANDs members without the
hull mask. **(r4: FIX-5, FIX-8)** Which of the two (hull or decline) is the
OPEN owner question of §13 q5: a hull is a second, lossy cube shape of one
position, which D187 was written to prevent. Whichever is ruled, three things
hold: (a) a hull is only ever TESTED, never SCANNED (a scan member is a
position whose set IS a cube within the member bound; `pcrec_req_pick`'s
`mask == 0xFF` rule and the two-arm pair scan of `tuning.md` §2.39¶2 read
only such positions); (b) a reader's information is the information of what
IT tests (§4.4); (c) the member bound counts the SET's members `|S|`, never
the hull's (the hull of ſ's `{53,73,c5}` has 32 members).

**Reader audit** (every reader of `ReqRun`/`RbRun`; r2: PREM-6 adds the rows
marked +):

| reader | reads | exactness assumed? |
|---|---|---|
| `src/facts/facts.c` `pf_derive_req_walk` | bit count vs `PCREC_MIN_REQ_RUN_BITS` | no |
| + `src/facts/facts.c` `pcrec_fact_stamp_req_run`, `pcrec_fact_stamp_req_byte` | rendering; the byte stamp exact positions only | no |
| `src/facts/req.c` `pcrec_req_window` → `src/core/findings.c` `pcrec_find_run_scan_index`, `pcrec_find_run_window_start` | rate over (byte, mask) via `cube_mass` | no |
| `src/facts/req.c` `pcrec_req_pick` | the scan member only if `mask == 0xFF` | no |
| `src/facts/kset.c` `pcrec_run_pin` | exact positions only | no |
| `src/facts/facts.c` landmark / `req_landmark_maxoff`; `src/gen/emit_dfa.c` `req_handoff_applies`, `req_handoff_entry_applies`, `req_handoff_k`, + `req_handoff_attempts_applies` | `maxoff`/`whole_maxoff` bounds | no |
| `src/gen/emit_dfa.c` `req_run_tests`/`ofs_test_run`, `req_pres_spans`, `req_site_define`, `emit_req_handoff_rest`, + `req_part_window`, + `req_run_member` | masked compare / kit presence spans / position cubes to the kit | no |
| `src/gen/memfn_sites.c` `pcrec_memfn_wpos_cube` | (T, K) to a 256-bit set | no |
| `src/gen/emit_dfa.c` `ofs_test_verifies_run`, + `walk_proves` | members ⊆ cube | no |
| `src/gen/emit_dfa.c` `req_whole_holds_byte`, `req_parts_in_whole`, `req_set_leads_own`, `req_rest_own_sig` | exact positions only | no |
| `src/gen/emit_dfa.c` `req_landmark_hit_ppm` | product of position masses | no (conservative) |
| `src/gen/emit_dfa.c` `pf_window_of`, `pf_run_applies_common`, `ofs_test_of`, `req_byte_dominated_by`, `req_none_applies`, `req_set_leads_applies`, `req_pick_shadow`, `emit_orientation_block`, + `req_note_run`, + `pcrec_emit_prologue` (stamps) | length, index, pin, rendering | no |

NOTED (r2: PREM-6, SUSPECTED, unreached in 6 probes): `ofs_test_of` builds the
C-pin run term with `run_mask` NULL, so `ofs_test_at` renders a walk-proven
masked position as the exact byte T in the `<PREFIX>_DFA_PREFILTER_OFFSETS`
stamp/comment (answers unaffected: T is a member). Stages 1-3 create more
masked positions beside exact stretches; the stage 1 build lane re-probes it.

### 4.3 Cube domain first, or wait for D187 set positions (Q3) — kept, ruled (O3)

**Decision: do not wait for stage 1; stage 3 rides with [POS-ONE-DETECTOR].**
Stage 1's rewrite is a property of the tree: cube domain first gives 513 → 766
(exactly, Gate U2) with no `req.c` change; set positions are stage 3 (+253
exact non-cube, +398 superset hull at an unbounded member count; 1403 at the
ruled bound 2, 1416 at 3, 1417 at 4: r2, SIM-1).

### 4.4 The information of a set position, the floor, and the member bound (Q4)

**Decision: `info(S) = 8 − ⌈log2 |S|⌉`; the floor stays 16 bits.** It equals
`popcount(K)` for every cube, so every run representable today ranks exactly
as today; it never overstates a position **for a SET reader**.

**(r4: FIX-5, G-3) Information per reader.** The floor's ruled meaning
(`limits.def:410`, `PCREC_MIN_REQ_RUN_BITS`: "the sum over its positions of
popcount(K)") is the information of what the reader TESTS. A cube reader of a
non-cube position tests its hull, worth up to 3 bits less than `info(S)`
(python, hull = AND of `~(a ^ b)`): Kelvin `{4b,6b,e2}` `info(S)` 6, hull
popcount 4; ſ `{53,73,c5}` 6 vs 3; β `{92,b2,90}` and σ `{a3,83,82}` 6 and 6.
So: **a run is ranked and floor-admitted with the figure of the reader that
will test it**: `info(S)` once every reader of the run reads sets, the hull's
popcount (or nothing, if §13 q5 rules decline) while a cube reader remains.
Three ſ-like positions are 18 bits to a set reader and 9 to a cube reader:
under the floor for the latter, so a cube-read run of them is not admitted.
The cube readers are §4.2's table; [POS-ONE-DETECTOR] moves pcrec's
seam-side ones to sets; the emitted pre-check compares (`req_run_tests` /
`ofs_test_run`) stay cube readers until a set-membership compare is emitted,
which is stage 3's own choice cell.

**(r2: SIM-1) The member bound.** `PCREC_MAX_REQ_RUN_POS_SET` = 2 is RULED
(`limits.def:411`): "every position must be a scan candidate and the emitted
scan has two arms". Stage 3 keeps 2 as its starting value and states every
figure at 2 (1403). It proposes, as a CHOICE row with evidence, to decouple
the FACT bound from the SCAN bound once positions cross the seam as sets
(D187): the ruled reason is about scan candidates, and after [POS-ONE-DETECTOR]
which positions are scanned is the kit's choice (D157); a 3-member position
can be a verify-only position. The evidence that moves it: stage 3's census at
bounds 2, 3 and unbounded, and a bench cell whose pick changes because of a
wider position, under the per-regime bar. Until then 1416/1417 are not
promised.

**Ranking risk**, declared table:

| row | condition | action |
|---|---|---|
| R1 | today's runs (no non-cube position) | today's `rn_better`: higher info, `a` on a tie |
| R2 | a candidate carries a set (non-cube) or superset-hull position | same ranking, AND the stage census LISTS every compile whose picked run changed from all-exact to one with such a position (r2: SIM-7: a listing, no pass/fail of its own) |
| R3 | R2's listing shows a regime where the flipped pick loses beyond noise | narrow (D186): the walk carries the best all-exact run beside the best run as a second core fact, and the rate-aware derived pick chooses; built only then (D77) |

**(r2: SIM-7)** The real-text regime (Cyrillic and Greek prose) is a REQUIRED
regime of stage 3's D186 evidence BEFORE it lands, not a later R3 trigger:
lead-byte-heavy text is exactly where a long superset run (5 caseless betas,
65 bits) outranks a shorter exact one.

### 4.5 Mixed widths (Q5) — revised (r2: SLOT-4, OWN-3, O4)

**Decision: two mechanisms, both existing rules read over more input, none
new.** (a) The single run's affix across a mixed letter is `rr_alt`'s existing
common head/tail rule read over set positions (stage 3); rev 0's separate stage
3m duplicated it and capped it at one position (SLOT-4: today
`abcd(?:ab|Abyz)` already keeps two affix positions across widths 2/4), so 3m
is folded into stage 3. For о the rule gives head `{d0,e1}{9e,b2,be}` and tail
`{d0,b2}{82,9e,be}` at a member bound ≥ 3; at bound 2 head 1 position, tail
none. (b) The full-width run per length group is the piece set (§3.4,
stage 2p, O4). [SEQ-FOLD]'s 1:n folds are later inputs to the same width
groups (ß ↔ ss is a two-group alternation); they are no longer the trigger for
the simple-fold mixed letters (r2: OWN-3).

### 4.6 The string-set fact for the kit (Q6) — revised (r2: OWN-5)

**Decision: the hand-off stays SETS.** For an exact product the per-position
sets lose nothing. A "one of these N strings" fact carries strictly more only
for non-product languages (user keyword alternations, and mixed-width folds:
the correlation between positions). Stated as a fact (D157): "every match
contains (or begins with) one of these N strings"; nothing about how it is
consumed. Stage 2p's piece set is the bounded-width case of exactly this fact
(one position-set sequence per length instead of one string per branch).

The case for it, pcrec-side and measurable, then a question to the kit:
1. on a bench cell, the hull window's candidate rate exceeds the string set's
   own rate on the cell's text by enough that the excess verify work is a
   measurable share of the cell's time (both rates from the same text,
   computed by pcrec from the facts; no kernel needed);
2. the manager files a REQUEST to the kit with that measurement, asking
   whether a form consuming the fact does better; the kit answers (its scalar
   or its SIMD layer alone may make the case, D144 add. 4: a SIMD-only win
   qualifies, as criterion 4 says);
3. the gain survives a random-like regime (D186 add. 2).
Mixed-width folds are a candidate population for item 1 (`ci-moskva`), not
excluded (r2: rev 0's "folds alone never make the case" and its named kernel
family are dropped). The cap N is the kit's request, not set here.

### 4.7 Sequencing and the abi question (Q7) — abi call REVERSED (r2: PREM-2, SLOT-1)

- **No stage lands inside span_pick unit 1e's window** (D153 remodel first).
  **(r7: RDY-4)** 1e had NOT landed at this rev's base (`783a45ec0`: the last
  span_pick landing is 1d, `39e7b20c5`; 1e is not cut), and rev 2's reason for the
  fence was wrong: 1e is a KIT unit (T-FRAME/T-FIND renderers,
  `docs/design/memfn/span_pick.md`'s 1e row, no `MF_SITE_ABI` event) and does not
  rewrite the window walk in `emit_dfa.c`. The real reason is 1e's REACH-EQUALITY
  witness (the declared `wfD` → `fd` row map): any change to `req_run` content
  moves the run positions handed to the kit (`pcrec_memfn_wpos_cube`), its arms
  and witnesses, and would contaminate that equality. The fence, as a rule: **no
  stage that moves `req_run` or emitted bytes lands inside 1e's window** (from its
  cut to its landing). Stage 1 moves both, so do 2b and 3. Stage 2p (a fact, no
  emitted mover) is bound only through stage 1, which it depends on. The
  stage-1 brief re-greps §4.2's reader list and §2.3's ledger lines at its OWN
  base, and checks whether 1e has landed by then.
- **Stages 1, 2a, 2p and 2b do not wait for [POS-ONE-DETECTOR]**; stage 3 rides
  WITH it (O3; manifesto principle 4).
- **Every stage that moves emitted bytes is an abi event.** `match_api.md`
  §6¶19 fixes the emitted output byte-exact, whole-file, within one `abi`;
  §6¶18 lists a moved table among bump causes; the ruled readings that key
  the abi on emitted text are D76 and D94 with `match_api.md` §6¶17-19
  (r4: RDY-4; rev 1 cited D168 add. 3, whose P2e note is an INSTANCE of the
  reading, not its source); the precedents are [OPT-REQRUN-ENC] (37 → 38,
  a utf8-only `REQ_RUN` value and `memchr` target move) and R-30 (93 → 94,
  program text alone). Stage 1 moves `RX_REQ_RUN` values and tables on utf8
  artifacts and, under `-fno-cls-kit`, the VM's `empty` label the seal emits
  (`(x)(?i)À`: `L2 label empty`, `RX_VM_PROGRAM_BYTES 1502ULL`). Rev 0's "NOT
  an abi event" is withdrawn; the lowering comment and [LOWERENC-SEAL]'s row
  were right. Each stage brief carries, as REQUIRED steps: the bump to the next
  number at landing, the abi changelog entry, the D94 grep of every reader of
  the number (the `.abi` stamp, test expectations, every spec sentence, the
  identity gate's (B) pin), re-pins in the same change, `make test-codegen`
  and the suites that count (registry, codegen, rxtsource). The (B) identity
  population compiles at `byte`, so stage 1 turns neither pin red; the
  obligation is the contract, not the gate. Stages may land under one bump if
  they land together.

## 5. Staging (each stage: kind per regime, change, gates, predicted movers, sabotage witnesses, deletions)

All stages: no edits until Frank's build go; each stage is its own branch and
landing (2a and 2p may share one); `make test`, `make strict`,
`make test-axes` (answer identity on every axis, including `-fno-cls-kit`),
REACH for every new mech row, and the abi ritual of §4.7. **(r2: lesson 1)**
Every sabotage witness below states why it can FAIL: for an answer witness on a
tree rewrite, the sabotaged rewrite spelled as a pattern and run against
libpcre2 (no floor applies: the rewritten tree IS the matcher); for a fact
witness, the run it targets clears the 16-bit floor and the position domain in
BOTH the correct and the sabotaged build, and the tested window covers the
position (a REACH line per position).

### Stage 1 — UTF-8 lowering calls the owner (r2: kinds per regime, O2)

- **Kind.** Byte: NO change (B0). Utf8: a UNIT change (the same language,
  smaller tables, longer runs) except on the cells whose derived scan pick
  FLIPS, which are CHOICE cells under D186 (r2: OWN-6): predicted
  `ci-greek-run` (offset-set → handoff); others listed by Gate U4's census. On
  a loss in such a cell the narrowing applies to the pick row that flipped
  (its condition gains the regime fact), never to the lowering. **(r4:
  RDY-3)** The VM's quantifier RUNG also flips on a quantified multi-box class
  (frames → cursor, `vm_det_seq` accepting the merged stride): a choice cell
  per D186, listed by Gate U4's rung census. **(r7: RDY-1) A third family of choice
  cells: the merge DELETES the island on a BARE wide class.** A wide class that
  is not a branch of an enclosing alternation (`a[éÉ]b`, `(?i)aéb`,
  `(?i)xé+y`) is, on the byte-lowered axis, an alternation of its boxes, and
  that alternation is itself an island when every box is a single string
  (`RX_VM_ALT_ISLANDS`, utf8, `--engine=vm -fno-cls-kit`, measured at
  `783a45ec0`: `a[éÉ]b` 1, `(?i)aéb` 1, `(?i)xé+y` 2). Once the boxes merge
  the child is ONE box holding a multi-member class: no alternation is left to
  hand `vm_isl_build`, and `vm_isl_single` declines the class, so the island is
  gone (byte controls of the merged tree: `a\xc3[\x89\xa9]b` 0,
  `x\xc3[\x89\xa9]+y` 0). The set reading cannot restore it: it governs an
  ENCLOSING alternation's branch, and here there is none. Each is a D186
  CHOICE cell (the island was a choice, not a fact): listed by U4's census
  with its per-regime VM number, restored by `-fno-altcls-merge` (bit 10,
  which denies the merge at both callers), and if a loss is beyond noise the
  narrowing is on the merge's admission (a bare class whose unmerged child is
  an island keeps its boxes), a row to add then and not now (D77). Deny
  lever: **(r4: FIX-3)** `-fno-altcls-merge` (bit 10) RE-SPECIFIED to deny the
  owner's sibling merge at both callers (§11); no new bit.
- **Change.** `lower_class_utf8` hands `u8_box`'s boxes to the owner (rule set
  {M}, §3.3) and returns the merged form; the seal is deleted; `req.c` is
  untouched. **(r4: SND-2/FIX-2, G-2; replaces r2's PREM-1 fix)** Rev 1's
  "read a set position inside an `A_WCLASS` as its members, so the island's
  word list is today's" was false: it also admits TODAY's range boxes, which
  `vm_isl_single` declines (`x(?:[éè]1|q2|r3)y` and
  `x(?:[\x{100}-\x{17f}]1|q2|r3)y`: `RX_VM_ALT_ISLANDS 0` today, would become
  1), and the post-merge tree cannot tell a merged set from a `u8_box` range.
  Rev 2: the island's `A_WCLASS` arm stops walking the byte child and reads the
  class's code-point SET (`pcrec_wcls_set`; a [CLS-TREE] S3 reader moving off
  the child, the move that kind was built for), and states TODAY'S admission
  as a predicate on that set: **the class is admitted iff every box of the
  set's canonical UTF-8 split (`u8_ranges`/`u8_box` over the set, a function of
  the set alone) is a single string**; its words are then the members'
  encodings in ascending code point, one per box exactly as today, under the
  same budget charges. The word list is then today's for every class, merged or
  not, so U4's island census is an EQUALITY (run on both axes and both engine
  routes, it is what proves the set predicate equals today's child reading
  wherever the child is spelled differently; the splitter is the lowering's
  own, `u8_ranges`/`u8_box` exposed from `lower_enc.c`, not a copy). The predicate's only purpose is to
  keep today's admission, and it is named so: widening it (range boxes, caseless
  sets) is [ENG-ISL-S2]'s CLASS-MEMBER shape, untriggered (D77), which deletes
  the predicate when it fires. Options not taken: admitting every set within
  the word cap now (an island choice change inside stage 1, ahead of
  [ENG-ISL-S2]'s trigger), and keeping the singleton test on the merged tree
  (`[éà]`'s island 1 → 0, a VM loss with no measured need). Outside an
  `A_WCLASS` the island still declines a multi-member class, so byte artifacts
  cannot move (no `A_WCLASS` under `-e byte`). Spec: `tuning.md` §2.20¶2's
  first decline row gains "an `A_WCLASS` is read as its set; admitted when its
  canonical split is all single strings" (D80), wording only, no artifact
  moves.
  **(r7: SND-1) WHERE the set reading must sit.** Moving the `A_WCLASS` arm is
  not enough: it is reached only for a class the walk hands it RAW. The
  island's two spine walks (`vm_isl_words`' `A_ALT` walk `emit_vm.c:4115-4120`
  and its `A_CAT` walk `:4139-4144`) step the LEFT child with
  `pcrec_ast_seethru` (`internal.h:2322-2326`, `while (a->k == A_WCLASS) a =
  a->l`), so a class at a spine head (`[éà]1`: the CAT head of a branch;
  `[éà]|q2|r3`: the first ALT branch) is replaced by its BYTE CHILD before the
  switch sees it, and only a class in a right slot (`t->r`: the later ALT
  branches, the later CAT elements) reaches the arm. After the merge that child
  is `CAT(c3, [a0 a9])`, which the CAT walk unrolls into the spine and
  `vm_isl_single` declines: `x(?:[éà]1|q2|r3)y` is `RX_VM_ALT_ISLANDS 1` today
  and the merged byte spelling `x(?:\xc3[\xa0\xa9]1|q2|r3)y` is 0 (verifier's
  controls; the stage is not built). So the stage gives those two walks an
  ISLAND-LOCAL spine step that STOPS at `A_WCLASS` (the model is the VM's own
  `vm_seethru`, `emit_vm.c:1587`, which is `pcrec_ast_seethru` narrowed per
  class); a class at a spine head then reaches the set arm exactly as one in a
  right slot does. `pcrec_ast_seethru` ITSELF stays: other readers of a spine
  need it, among them the island's chain-size walk (`:4211-4222`, which counts
  THROUGH a wide class on purpose: the chain emits the child, and a count that
  saw the wrapper as a leaf would move the island-versus-chain ratio).
  **(r7: FIX-7) The set arm's budget charges** are the child path's: one unit
  per materialised word, the cross-product `len` charge in the CAT walk, and
  the `VM_ISL_MAX_WORDS` cap; a class whose canonical split already exceeds
  the cap (`\p{L}`, 827 boxes unmerged) declines on the SET's box count before
  the words are materialised. Stated as the requirement; U4's equality is its
  check (the counter equivalence was not read in the tree).
  **(ERRATUM, stage-1 build, lane altbuild 2026-11-06; manager rulings R1/R2
  in `docs/dev/lanes/altbuild_rulings.md`)** U4 is NOT an equality inside an
  enclosing alternation. The WORD list is unchanged, but the chain-size walk
  above counts the MERGED child the chain now emits, so an island near the size
  knee (`isl_bytes > chain_bytes * VM_ISL_SIZE_FACTOR`) flips island -> chain
  when its chain got smaller: `x(?:[éà]|q2|r3)y` under `--engine=vm`
  `RX_VM_ALT_ISLANDS` 1 -> 0, bit 10 restores it. A D186 choice-cell family,
  listed two-sided by U4's census; no corpus or bench pattern is in it. The S-i
  head witness is `x(?:[éà]1|q2|r3)y` (not near the knee). Measured cost and
  disposition: `docs/dev/lanes/altbuild_report.md` stage 1, "R1/R2".
  **(r7: RDY-2) The stamp unit.** `<PREFIX>_ALTCLS_MERGES` counts alternation
  RUNS altcls folded today (`match_api.md` §6.3.11¶3; measured at `783a45ec0`:
  `x(?:a|b|c)y` 1, `x(?:a|b|cd|e|f)y` 2). Stage 1 leaves the stamp exactly as it
  is: **the lowering's merges are NOT counted** (counting them would move the
  stamp of every multi-box utf8 artifact for a fact the program bytes and the
  tables already record). Two sentences say so, in `tuning.md` §2.6¶1 and
  `match_api.md` §6.3.11¶3 (D80). D46's do-or-die for bit 10 on the lowering is
  met by those bytes and tables moving under `-fno-altcls-merge` (the
  unmerged-lowering `make test-axes` differential reads them), not by the
  stamp; the pass's own header already accepts that shape (`internal.h:3510-3520`:
  a denied build's stamp is indistinguishable from "nothing to merge here").
  The unit at stage 2b is stated there.
  **(r7: RDY-8/FIX-5) Bit 10's readers at stage 1**, re-read in the same
  change (D80), because the stage re-specifies it and rev 2 listed none:
  `src/dump/axes_dump.c:625-631` (the `altcls-merge` row's text, "a maximal run
  of single-character alternation branches qualifies"), `lib/pcrec.h:194-229`
  (the bit's comment, "stage 1 (single-char runs → one class)"),
  `src/core/internal.h:3506-3521` (the stamp-source comment and the
  `altcls_merges` field note), `lib/CLAUDE.md:12` (the deny family and its
  do-or-die sentence), `src/opt/CLAUDE.md:70` (the altcls entry), `cli/CLAUDE.md:17`
  (the deny axes), `tests/axes/run_axes.sh:592-596` (the `-fno-altcls-merge`
  refusal expectation on the size tower), `docs/spec/match_api.md` §6.3.11¶3
  (`:2896-2902`) and its table row (`:1961`), and `tuning.md` §2.6 (`:117`,
  `:229`).
  Closes [LOWERENC-SEAL] with the bump.
- **Gate B0 (zero byte movers, REQUIRED).** (r2: OWN-6, K35; **r4: FIX-4/RDY-2,
  spelled runnable**: rev 1's `--bases byte` is read only in `--variant` and
  `--data` modes, the facts stream is hard-wired `--emit-facts=byte,utf8`, and
  the composition stream compiles utf8 `.rxt` files with their own
  directives, so its named population was red on a correct build.) Three
  parts, each with its population counted:
  1. `scripts/emit_sweep.py --ref BASE --streams
     c-default,c-vm,emit-ir,emit-ir-auto,stderr,dumps` (no `--extra-base`: the
     argv streams run at the byte base, `--features all`; the stderr stream
     compares every refusal verbatim, so a pattern refused under byte, e.g.
     `(*UTF)`, is refused identically and counted). **(r7: RDY-3)** The dumps
     stream is whole-file identity-required, and stage 1 re-specifies bit 10
     and so MUST move its `--list-axes` text (`axes_dump.c:625-631`, §11): a
     correct build is red unless the delta is declared. Part 1 therefore adds
     `--dumps-declared-rows=--list-axes:altcls-merge`, judged both ways (that
     surface's `altcls-merge` row 1 must differ, every other line byte-identical,
     no other dump moves). The key names two rows (`merged`, `denied`) and only the
     first moves; if the judge cannot take a two-row key the stage-1 lane says so
     and adds the narrowest option. Identity required, the
     script's own floors the population.
  2. The same at `--no-corpus --patterns-file BENCH.txt`, BENCH.txt holding
     every `pcrec-bench/bench/*/patterns/*.rx` pattern (one per line; one
     holding a newline is listed and compiled by hand). Identity required.
  3. Facts and composition, whose streams mix encodings: `--streams
     facts,composition`, and the identity is held to the BYTE half by a
     stated post-filter: every moved facts row is a `utf8` row, and every
     moved composition file is one whose directives select `utf8`. If the
     facts stream cannot report moved rows per encoding, the stage-1 lane adds
     a `--facts-encodings LIST` option (default `byte,utf8`, today's pins
     unchanged) and runs `--facts-encodings byte`, identity required, its
     population reported.
  The utf8 halves of all three go to U1. The ASCII clause (empty for every
  `-e utf8` compile whose classes are all ≤ 0x7F: `.`, negated classes,
  `\D\W\S` and `(?i)k`/`(?i)s` reach above 0x7F) is U1's model's: such a
  pattern is predicted a non-mover on every observable.
- **Gate U1 (movers predicted from an independent model, per observable,
  two-sided).** (r2: SIM-3; **r4: SIM-2** rev 1's predicate ">1 box or a merge
  fires" over-predicted, 223 predicted vs 142 observed in a 364-class sample,
  and "mover" was undefined.) A script that shares no code with the compiler
  splits each class's code-point set into UTF-8 boxes, runs step M of §3.3,
  and predicts PER OBSERVABLE:

  | observable | instrument | predicted to move iff |
  |---|---|---|
  | the run | `--emit-facts` utf8 rows (`req_whole_run`, `req_run`) | the model's run over the byte spelling of today's tree differs from its run over the stage tree's (the `pred.py` method) |
  | DFA next-state entries | per machine (Gate U3's counter) | a merge fires in some class (the merged box count is below the unmerged) |
  | VM program bytes | `RX_VM_PROGRAM_BYTES` on the VM route | the class is lowered to its byte tree on that axis (not kit-routed) AND it has more than one box (the seal's `empty` label goes) or a merge fires |
  | VM rungs | `RX_VM_RUNGS` | a quantified class whose merged split is ONE box while its unmerged split has several (RDY-3) |
  | VM islands | `RX_VM_ALT_ISLANDS` | **(r7: RDY-1)** a class inside an enclosing alternation: never (the set reading keeps today's admission, wherever the class sits in the spine); a BARE wide class (no enclosing alternation island) lowered to bytes on that axis, whose unmerged child is an island the VM admits and in which a fold fires (every fold leaves a multi-member class that `vm_isl_single` declines, or fewer than `VM_ISL_MIN_BRANCHES` boxes): `RX_VM_ALT_ISLANDS` falls, 1 → 0 only |
  | the utf8 refusal set (FIX-3) | rc + stderr of the utf8 compiles | a size-cap refusal (K45's kind) whose class merges; only FEWER refusals are expected |

  An unpredicted mover is a failure; a predicted mover that does not move is
  listed with its reason (a reason from the model's own table: the
  observable is blind to that change, e.g. a seal-only class whose DFA is
  unchanged), and a reason not in the table is a finding. Populations with an
  exact prediction: the 1454 fold classes in `abcd<X>efgh` and the
  `bench/utf8` patterns, compiled `--features all` (classes extracted by the
  script; a pattern it cannot parse, or one refused, is listed as UNPREDICTED or
  REFUSED and counted, K35). **(r4: SIM-3)** The bench/utf8 mover list is the
  script's output, not this note's: rev 1's "20 of 76" listed
  `cls-neg-allhigh` (ASCII-only), `prp-ingreek` (not implemented) and
  `prp-l-anchored` (refused, size), and omitted `cls-d-ucp` (71 → 39 boxes),
  `cls-s-ucp` and `ci-class-range`; `cls-w-ucp` is refused; `asr-*` need
  `--features all`. The corpus beyond these populations: movers listed with
  the class predicate, gated one-sided through B0.
- **Gate U1b (the declared order, pinned).** (r4: SIM-4) Fold classes are
  confluent under every order in their box COUNT (r7: SIM-6: not in their FORM,
  §3.3 Order), so nothing above holds step M's order in
  place. Pinned box counts after the merge, from the independent model and
  read from the stage build (the stage-1 lane names the instrument: the VM
  `--emit-ir` alternation entry count of the bare class under
  `-fno-cls-kit`, or a harness counter): `\p{Lu}` 664 → 67, `\p{Nd}` 71 → 39,
  `\p{L}` 827 → 330, utf8 `.` 10 → 8 (first-position-first would give 105 for
  `\p{Lu}`). A different count is red.
- **Gate U2 (the fold census, independent control).** (r4: FIX-10) The stage-1
  brief commits ONE keep-count script (rev 1 named `foldsweep.py`, which
  computes no keep verdict; the rule lived in `rpsurvey_report.md` prose): the
  fold classes in (from CaseFolding.txt), each compiled `(?i)abcd<X>efgh -e
  utf8 --emit-facts`, the keep rule stated in the script (`req_whole_run`'s
  position count `== 8 + len(utf8(X))`), the count out. On the stage build the
  count is 766 EXACTLY, pinned against `shapes2.py`'s (`docs/dev/lanes/altthink_evidence/shapes2.py`) category sum (24 + 489 +
  253) by shape, the one decomposition (rpsurvey's by-length split is not
  reused).
- **Gate U3 (no table growth, per machine).** (r2: PREM-5, SIM-8) Every utf8
  mover's next-state entry count ≤ base, compared machine by machine
  (forward, reverse, anchored); a whole-pattern class's machine SET can change
  (the `landing` start needs `land_char`, which a byte spelling cannot have), so
  totals are not compared. Growth is a finding to explain.
- **Gate U4 (speed, per regime).** Bench on every utf8 mover: no regime slower
  beyond noise (unit cells); no regime loses beyond noise (the pick-flip choice
  cells, listed with per-regime numbers and the row each would narrow).
  (r2: PREM-1) Plus a VM island census: `RX_VM_ALT_ISLANDS` equal base vs stage
  on every utf8 corpus and bench compile, default and `-fno-cls-kit` axes,
  `--engine=vm` and auto (r4: SND-2: an equality again, by the set reading's
  admission predicate). **(r7: SND-1/RDY-1) Re-derived, two-sided against U1's
  island row:** with the set reading at every walk position, head and raw slot
  alike (stage 1 Change), the census is an EQUALITY for every class inside an
  enclosing alternation (`x(?:[éà]1|q2|r3)y` 1 → 1, `x(?:1[éè]|q2|r3)y` 0 → 0),
  and its ONLY movers are U1's bare-class islands, each listed as a choice cell
  (stage 1 Kind). Without the island-local step the same census would read
  1 → 0 on every head-position class whose merge leaves a multi-member box, red
  on a correct build of rev 2's text, which is why the head cases are census
  cases below. **(r4: RDY-3)** Beside it, an `RX_VM_RUNGS` census on
  the same compiles and axes: every flip is on a U1-predicted rung mover and is
  a choice cell with its per-regime VM number (the cursor rung's "strict
  improvement", `emit_vm.c:1870-1873`, is a claim this census measures).
- **Predicted movers** (r2: O2, SIM-4, SIM-5; byte spellings of the stage-1
  tree, §8): runs `(?i)abcdÀefgh` 6 → 10, `(?i)Ελληνικά` 0 → 10,
  `(?i)привет мир` 0 → 7, `(?i)naïve café` 8 → 12, `(?i)αβγ` 0 → 3; tables
  `(?i)москва` 1140 → 900, `(?i)Ελληνικά` 1430 → 1040, `(?i)αβγ` 160 → 112,
  `(?i)é` 12 → 9. CERTAIN movers beyond the folds: every utf8 compile with
  `.`, a negated class, `\p{..}`, `\W`, `\D`, `\S` or another multi-box wide
  class (dot's 3-byte bands differ at one position: byte-spelled `x.y`
  480 → 448, `.*foo` 495 → 462; directions only, the byte control is not exact
  for dot); the bench/utf8 patterns U1's script lists (r4: SIM-3, rev 1's
  "20 of 76" list withdrawn: it held three non-movers and missed `cls-d-ucp`,
  `cls-s-ucp`, `ci-class-range`). **(r4: RDY-3)** VM rung flips on quantified
  multi-box classes (`(?i)xé+y` utf8 VM `RX_VM_RUNGS 0x4u`, 3319 B program
  under `-fno-cls-kit`; the merged tree spelled as bytes `0x1u`, 1078 B;
  **r7: RDY-1** the same compile's `RX_VM_ALT_ISLANDS` falls 2 → 0, the bare
  class's island going with the merge). Bare-class island losses on the
  `-fno-cls-kit` VM axis: `a[éÉ]b`, `(?i)aéb` 1 → 0 (a D186 choice cell with its
  VM number each, bit 10 restoring them).
  **(r4: FIX-3)** Possibly fewer utf8 size-cap refusals (U1's last row).
  Bench/utf8 cells:
  `ci-greek-run` (run and pick), `ci-moskva`, `ci-strasse`, `ci-e-acute`,
  `ci-ucp-invariance` (tables), `ci-kelvin`/`ci-long-s` (tables, compared per
  machine), `ci-sigma` (none predicted). Any pinned utf8 whole-file fixture
  holding one of these re-pins under the abi bump.
- **Sabotage witnesses.**
  - S-a (merge accepts pairs differing in TWO positions): `(?i)β`
    (`ce 92|ce b2|cf 90`) against `ΐ` (`ce 90`): NOMATCH expected; the
    sabotaged `[ce cf][92 b2 90]` matches. Answer witness; held by the critic
    round.
  - S-b (the merge aligns branches of unequal width, (r2: SND-5) subjects
    widened): `(?i)k` against `K`, `k`, the Kelvin sign `e2 84 aa` (expected
    (0,3), measured; a truncating `[4b 6b e2]` sabotage gives (0,1)) and the
    truncated `e2 84` (NOMATCH, measured).
  - S-i (r2: new, PREM-1; r4: the set reading enumerates only the lowest
    member; **r7: SND-1, re-picked: the class sits in a RIGHT slot**):
    `x(?:1[éà]|q2|r3)y` under `--engine=vm -e utf8 -fno-cls-kit` against
    `x1éy`: (0,5) expected; the sabotaged island has no `é` word. REACH:
    `RX_VM_ALT_ISLANDS 1` in both builds (measured `1` today). Rev 2's
    `x(?:[éà]1|q2|r3)y` put the class at a CAT HEAD, which the island's walks
    unwrapped before the arm: the sabotaged arm was never entered and the
    witness could not fail in the correct build.
  - S-i2 (r4: new, SND-2; the admission predicate dropped; **r7: SND-1,
    re-picked to the same right slot**): a COUNT witness, no answer can move
    (enumerating a range box's members is sound): `x(?:1[éè]|q2|r3)y` under the
    same axes stamps `RX_VM_ALT_ISLANDS 0` in the correct build (measured `0`
    today) and 1 in the sabotaged one, so U4's equality goes red. Stated as a
    census witness (lesson 1: it cannot fail an answer test).
  - **S-i, head variant (r7: SND-1; the walks keep `pcrec_ast_seethru`)**: a
    COUNT witness at the census cases that rev 2 used as S-i: `x(?:[éà]1|q2|r3)y`
    and `x(?:[éà]|q2|r3)y` stamp `RX_VM_ALT_ISLANDS 1` in the correct build
    (measured `1` each today) and 0 in a build whose walks still unwrap the class
    (the byte spelling of the merged child is `CAT(c3, [a0 a9])`, declined); the
    answer cannot move. It is the witness that the new step is reached at a CAT
    head and at the first ALT branch.
  - K123: `(?<=[a\x{3b1}])x` keeps compiling and matching `αx` with the seal
    gone (the `A_WCLASS` wrapper is load-bearing, keep it).
  S-ids from the range the build brief names.
- **Existing mech rows the stage re-anchors or retires** (r4: RDY-8; REACH
  re-run on each, beside the new rows): `S366_wclass_island_default.sh`
  (anchor `case A_WCLASS: return vm_isl_words(v, a->l, …)`, the arm this stage
  moves onto the set; **r7: SND-1** the two spine walks' `pcrec_ast_seethru`
  steps are the second anchor family: re-check whether any row plants them), `S302_e1_kind_mask_moves_under_lowering.sh` and
  `S303_e1_nullability_moves_under_lowering.sh` (`lower_enc.c`: `if (repl)
  *slot = repl;`, `res = seal;`, the latter deleted with the seal),
  `S-U7_surrogates_encodable.sh`, `S-U8_mrl_bound_loosened_utf8.sh`
  (`lower_enc.c`, re-check each anchor against the seal deletion and the owner
  call). `S-U3` anchors `fold.c`, which this stage does not edit.
- **Deletes.** The seal (two nodes and its comment).

### Stage 2a — the ALT and EMPTY arms: `rr_alt` reads the hull, `A_EMPTY` is the unit (CHOICE, byte and utf8)

- **Why now, against D77** (r2: OWN-2, OWN-6): the population is MEASURED
  BEFORE the build go, as the stage's first deliverable and its trigger: an
  independent model (the description's arms re-implemented in a script, run
  over byte spellings of the lowered trees, the method of `pred.py`) over the
  corpus and bench, both encodings, listing every compile whose run moves.
  The trigger is a bench cell among them. The fold population it should find
  is the 132 equal-width classes whose hull is a cube of ≤ 2 members (766 →
  about 898, G4); `ci-greek-run` is NOT among its movers (β's second-byte
  hull `{92,b2,90}` is out of the cube domain, so its 3-position run comes
  from stage 1 and its 6 from stage 3 at bound 3). If the census lists no
  bench cell, stage 2a waits (D77) and 2p goes alone (r4: RDY-6b: 2p does not
  depend on 2a, see 2p).
- **Change.** `rr_alt` per §6's table (rows 1, 2; 1b if adopted), reading the
  description's single-width ALT group; **(r4: FIX-1/FIX-9)** the run walk's
  `case A_EMPTY` becomes the description's EMPTY arm (the unit of CAT, §3.6);
  the kind row is untouched. Cube domain (`pos_set` 2).
- **Deny lever (r4: FIX-3).** The cube positions row 1 produces are already
  under `-fno-req-run-fold` (bit 44: its text names "an alternation's one-bit
  hull", `tuning.md` §2.39¶1), unchanged. The rest of the stage (the exact
  `all` across an alternation of exact branches, the EMPTY unit) is a FACT
  change whose risk is a WRONG answer (an over-claimed run, S-c) and whose
  speed reaches a caller only through the pick rows, each of which has its own
  deny and is where D186 narrows a loss: so ONE harness-only lever (a
  `build/pcrec-harness` option under `cli/CLAUDE.md`'s lever rules, run by
  `tests/axes/run_axes.sh` as an internal arm) that restores today's ALT
  outcome and today's EMPTY cut, and no public bit. **(r7: FIX-6, PLAN)** The
  lever would be the first harness lever on a CORE FACT, and `--emit-facts` never
  carries harness options (`cli/main.c:3108-3111` builds `pin` without
  `.harness`; the facts walk reads no harness field, `facts.c:203` reads only the
  public bit), so the lever's effect is INVISIBLE where facts are listed: S-c and
  S-g are stated on emitted artifacts, not on the facts listing, and the
  stage-2a census-first brief decides whether the fact listing carries a
  harness source (FIX-8's general form). §11's count is unaffected.
- **Existing mech rows** (r4: RDY-8): `S268_req_run_alt_overclaim.sh` (anchor
  `o.head = rn_common_head(w, l.head, r.head);` in `rr_alt`, which the row
  table replaces: re-anchored on the row-2 arm with its intent re-verified);
  `S1653_callout_consume_read_empty.sh` (its `req.c` anchor `case KTEXT_ANY:
  rb_gap_into(…)` sits in the row reader the EMPTY arm leaves: re-check).
  `S1638`-`S1641` (KIND_ROW plants) do not move: the kind row is untouched.
- **Predicted movers** (r2: SIM-6/SLOT-7 moves the flagship here): `abcd()efgh`
  4 → 8, `abcd(?:|)efgh` 4 → 8, `abcd(?:ab|ab)efgh` 6 → 10,
  `(?:ab|Ab)(?:cd|Cd)(?:ef|Ef)` 4 → 6, `(?:ab|aB)xy` 3 → 4 (altcls leaves
  `a(?:b|B)xy`; row 1 reads `a[bB]xy`), plus the census list.
- **Gates.** The census (observed movers = the model's list, two-sided); R2's
  listing; per-regime bench on every cell whose pick moved (choice bar).
- **Sabotage witnesses.**
  - S-c (r2: PREM-3, SND-5; `all` set without the equal-width test):
    `xy(?:ab|abc)zw` against `xyabczw` (expected (0,7), measured) and against
    `xyabzw` ((0,6), measured; catches the form that takes the LONGER width).
    Correct run `xyab` (32 bits, measured today); sabotaged `xyabzw` (48
    bits); all exact bytes, so both clear the floor and the domain; the
    sabotaged pre-check rejects `xyabczw`. Rev 0's `xy(?:ab|cde)zw` could not
    fail (`[bd]` is out of the cube domain).
  - S-g (r2: new, SND-5; r4: re-spelled for the EMPTY arm: the description's
    dispatch sends a consuming kind, `A_BREF` (TEXT `ANY`), to the EMPTY arm):
    `(ab)x\1y` against `abxaby` (expected (0,6), measured). Correct run `abx`
    (24 bits, measured today); sabotaged `abxy` (32 bits); the subject has no
    `abxy`, so the sabotaged pre-check answers NOMATCH.
  - **(r4: FIX-1)** Gate: `make strict` and a base-vs-stage BYTE emit diff
    (B0's instrument, part 1) whose movers are only the census's run movers:
    no possessify or Glushkov mover may appear (the kind row is untouched, so
    none is expected; the diff proves it).
- **Deletes.** `o.all = false` (replaced by the row table); `req.c:698`'s
  private "empty is the identity" (now the description's EMPTY arm).

### Stage 2p — per-length pieces (r2: new, O4; CHOICE when a consumer exists, a fact until then)

- **Change.** The description's CAT and ALT arms carry width groups (§3.4);
  the piece set is a core fact in `--emit-facts` (name at build); the single
  run is derived exactly as before, so no pcrec artifact moves. The manager
  files the kit request (§3.4). **(r4: FIX-7)** If 2p lands before 2b it builds
  the description module (§3.5) with the byte call site; the run walk reads
  the module's groups for the pieces and keeps today's rules for the single
  run (one walk, no parallel copy). **(r4: RDY-6b)** 2p builds the
  equal-width hull merge at ALT INSIDE the group list itself (the ALT arm's
  same-width groups hull-merge, §3.5): `москва`'s width-12 piece needs it,
  since `(?i)с`'s two width-2 forms (`d1 81`, `d0 a1`) differ at both
  positions and stage 1 cannot merge them. The single run keeps today's ALT
  outcome (row 2); stage 2a later reads the single-width group as its row 1.
  So 2p depends on stage 1 only (r7: RDY-4: 1e is a fence on landing, not a
  dependency, §4.7).
- **Kind.** A new FACT with zero pcrec emitted-byte movers (no abi event while
  inert; `--emit-facts` names are advisory, `facts_listing.md` §1¶1); it
  becomes a choice change, with its own bar and witness, when a consumer row
  lands. No deny lever (no caller effect while inert, §11). **(r4: FIX ruling
  check, O4 vs D77)** 2p builds a fact, a limits row, a facts row, an
  independent model and a gate AHEAD of any consumer, which D77 ("build under
  measurement") would hold back; O4 (the owner's "now") overrides D77 for 2p,
  and §13 q1 says so in plain words.
- **Contract readers (r4: RDY-6a, D80, in the same change).**
  `docs/spec/facts_listing.md` §4.1.2 gains the fact's paragraph (its format
  is promised); `tests/codegen/run_facts_checks.sh` check 3 (one listing row
  per `facts.def` row per encoding) counts the new row, and check 4 (every
  deny's `deny:` set equals `tuning.md`'s "Facts emptied" line) needs the fact
  ADDED to the run-derived lines it is emptied under (`tuning.md` §2.27¶5,
  §2.28¶8); the `facts.def` row states its `deny` and `depends` fields; the
  group bound is a `limits.def` row (§3.4: the census first), so the
  `--list-limits` dump moves (emit_sweep's dumps stream, a declared row via
  `--dumps-declared-rows`) and every listing gains one row (the facts stream,
  a declared delta). No seam field (G-4, §3.4).
- **Identity gate (r7: RDY-7).** 2p claims zero emitted movers and needs an
  instrument that SEES a run, pick or table move that keeps answers: B0's
  `scripts/emit_sweep.py` identity (every stream, both encodings, the corpus and
  the bench list; the utf8 half is not exempt here, because 2p predicts no utf8
  mover at all) except two DECLARED rows: the facts stream's one new row per
  encoding (`--facts-declared-moves`) and the `--list-limits` row
  (`--dumps-declared-rows`). Anything else moved is red.
- **Gate.** The piece lists over the 37 mixed-width fold classes in
  `abcd<X>efgh` and over `bench/utf8` equal an independent model's (from
  CaseFolding.txt, no compiler code); `ci-moskva`: 4 pieces, widths 12 to 15,
  the width-12 piece the 12-position run of §3.4 (measured by spelling).
- **Sabotage witness S-p** (a CAT product that keeps only the shortest group):
  `(?i)москва`'s piece list loses widths 13 to 15 and differs from the model.
  It is a FACT witness and cannot move an answer while the fact is inert
  (lesson 1, stated); the answer witness ships with the consumer.
- **Existing mech rows** (r4: RDY-8; **r7: RDY-8, as a grep rule**):
  `S268_req_run_alt_overclaim.sh`'s anchor sits in `rr_alt`; where 2p's group
  list edits that function the row is re-anchored with its intent re-verified,
  REACH re-run. The list is not hand-enumerated: for EVERY `req.c` function the
  stage edits (`rr_alt`, `rr_cat`, `rb_walk_at`, `rb_class_into`, `rn_*`, ...)
  the lane greps `tests/mech/sabotages/*.sh` for that function's anchors and
  re-anchors or retires each hit with REACH re-run (known hits: S268, S466
  `S466_alt_width_left`, S451, S456, S1339; the grep, not this list, is the
  rule), and reports the grep line and its hits.

### Stage 2b — altcls calls the owner (CHOICE, byte and utf8)

- **Change.** altcls's merge and its prefix factoring become the owner's
  rules over its alternation spines, lookaround bodies excluded (§3.2, §3.3,
  r4: SND-5): THE PROCEDURE of §3.3 with rule set {M, P, S}: sibling merge
  under the rev 2 adjacency test (r4: SND-1), prefix factoring on a key of
  equal class positions over consecutive branches with the rests re-run
  through the procedure (r4: FIX-6; r7: SND-2, the re-run serves P/S recursion
  and M over the lists they create, not a re-merge of what M saw; a branch equal to
  the key stays as EMPTY in its slot, today's behaviour), suffix factoring over
  adjacent branches on a node-identical tail (r4: SND-4). The owner reads the
  description at code-point level (r4: FIX-7); if 2b lands before 2p it builds
  the description module with the code-point call site.
- **Deny levers (r4: FIX-3/RDY-5).** No new bit: `-fno-altcls-merge` (bit 10)
  denies rule M (at both callers since stage 1), `-fno-altcls-factor` (bit 11)
  denies rules P and S. Can be slower (tree movers: VM program, tables,
  islands), so both stay public, as today. Their contracts move with the
  stage (D80, same change): `tuning.md` §2.6¶1 ("merging a maximal run of
  single-character alternation branches into one class") and §2.7¶1
  ("prefix-factoring a maximal run of branches that share a literal first
  byte") are re-written to the owner's rules; §2.6¶2 (the denial moves the
  refusal set, K45) re-measured; the axes table rows (`tuning.md` §2¶4) and
  the bit names in `lib/pcrec.h` (`PCREC_NO_ALTCLS_MERGE`,
  `PCREC_NO_ALTCLS_FACTOR`, comments only) and `src/core/axes.def` rows
  re-read. Stamps: **(r7: RDY-2) `<PREFIX>_ALTCLS_MERGES` counts the BRANCH LISTS in which
  rule M folded at least one branch** (the top alternation and each rest or head
  list the procedure recurses into, once each; the lowering's merges are not
  counted, stage 1), not folds and not today's runs: `x(?:a|b|cd|e|f)y` is 2
  today (measured) and 1 here (M folds `a|b|e|f` across `cd`, row 1), a stamp
  mover the spec hunk lists, with `(?:ab\b|ad\b)` → `a[bd]\b` at 1 (the nested
  heads list; today 0) and `(?:abx|aby|abz)q` at 1;
  rev 2 said "counts rule-M folds",
  `<PREFIX>_ALTCLS_FACTORED` counts rule-P AND rule-S factorings (r4: FIX-6:
  today it is defined as prefix factoring only, `match_api.md` §6.3.11¶3, so
  suffix factoring had no instrument; the spec hunk redefines it), their
  emitters (`emit_dfa.c:468-471` `emit_altcls_macros`, called at `:15699`;
  `stamp_kinds.c:46-47`) and the island
  activity count tied to them (`emit_vm.c:572`) re-read; abi ritual (§4.7).
- **Readers of what 2b changes (r4: RDY-5)**, re-read in the same change:
  `tests/altcls/run_altcls_tests.sh`, `tests/altcls/run_altdiff.sh`,
  `tests/island/run_island_tests.sh`, `tests/axes/run_axes.sh`,
  `tests/codegen/run_form_census.sh`, `tests/recursion/run_specimen_identity.sh`.
  **(r7: RDY-8/FIX-5) Also:** `axes_dump.c:636-640`'s bit-11 `altcls-factor` text
  ("a maximal run sharing a literal first byte qualifies, on stage 1's own
  output") and the `altcls-merge` text again for the rule-M reading;
  `tests/registry/run_registry_tests.sh:447-456` (the activity-count stamp
  shape of `RX_ALTCLS_MERGES`/`_FACTORED`, whose pair-count guard stays right
  only if the stamps stay value-pair-free); the [DD-14] codegen fixture
  `tests/codegen/run_codegen_tests.sh:2915-2918` (`((?:a|b))(?1)` must still
  stamp `RX_ALTCLS_MERGES` above zero, the fixture "measures nothing" otherwise);
  `scripts/alt_census.py` (`:36-39`, its stage-1 qualifier); `tests/altcls/altcls.rxt`
  and the stamp pins in `tests/altcls/run_altcls_tests.sh`; `limits.def:173`,
  `limits.h:315-322` and `src/opt/CLAUDE.md:70` for the depth row (§3.3).
- **Predicted movers** (r2: SIM-6/SLOT-7): TREE-level, not runs: VM program
  bytes, DFA table entries, the VM island census (altcls collided with the
  island once: `w-256` got 11 islands, 3.0% larger); M's reach over what P and S
  create and the whole-list fold
  (`(?:abx|aby|abz)q`: today `ab(?:x|y|z)q`, `MERGES 0`/`FACTORED 1`; 2b
  `ab[xyz]q`, `MERGES 1`/`FACTORED 0` (r7: SND-2, hand-executed: step M folds the
  whole list before P runs, so no rule-P/S factoring is counted; rev 2's
  `FACTORED 1` was today's value; r4: FIX-6, rev 1 called this a "key
  widened"), and `(?:ab\b|ad\b)`: today `a(?:b\b|d\b)`, `MERGES 0`/`FACTORED 1`; 2b
  `a[bd]\b`, `MERGES 1`, `FACTORED` per the stage's own definition, 2 by hand
  (P once, S once) and measured by the build lane), set-valued keys, sibling merge across non-adjacent branches
  (`(?:xing|ying)` → `[xy]ing`, today `FACTORED 0`), suffix factoring
  (`(?:xyr|zr)` → `(?:xy|z)r`, `FACTORED` 0 → 1), and **(r4: RDY-3)** VM rung
  flips where a merged branch becomes a deterministic stride under a
  quantifier. The census is the stage's first deliverable.
- **Overlap** (r2: slots): A-ISL (roadmap R04, HELD) — 2b changes the tree
  `vm_isl_words` enumerates; listed in the D153 remodel-overlap column.
  **(r4: SND-5)** [VLOOKBEHIND] (design rev 2, `docs/design/vlookbehind.md`, `4a0fcc859`; r7: RDY-9, the stale "rev 1" label): the owner stays out of
  lookbehind bodies until it lands, then a row of its own (§3.3).
- **Gates.** Answer identity; `tests/altcls/` and its stamps; the census;
  per-regime VM evidence. **(r4: SIM-5)** The build lane states the measured
  worst case of the procedure (§3.3's bound) over corpus, bench and the widest
  user alternation in either.
- **Existing mech rows** (r4: RDY-8): `S66_altcls_merge_drops_union.sh`
  (`altcls.c`'s merge, which becomes rule M) and `S67_altcls_flags_mask.sh`
  (the flags-mask anchor in `emit_dfa.c`): re-anchored or retired with a
  replacement, REACH re-run.
- **Sabotage witnesses** (r2: SND-4; measured against libpcre2, `premise.out`):
  - S-d (a merge crossing an unequal-width sibling): `(?:ab|a|ad)` against
    `ad`: (0,1) expected; the correct owner gives `a(?:b||d)` ((0,1),
    measured); the sabotaged `(?:a[bd]|a)` gives (0,2). Also `(?:for|fo|fox)`
    / `fox` (0,2) vs (0,3); the suffix form `(?:ac|x|xc)` / `xc` (0,1) vs (0,2).
    These reach altcls today (`RX_ALTCLS_FACTORED 1` on all three).
  - S-k (a variable-width prefix key admitted): `(?:a|ab)c|(?:a|ab)b` against
    `abc`: (0,3) expected; the sabotaged `(?:a|ab)(?:c|b)` gives (0,2).
  - **S-w (r4: new, SND-1; the adjacency test's row 2 ignores WRITES)**:
    `(?:ab|a\Kd|ad)` against `ad`: (1,2) expected (libpcre2 and pcrec,
    `snd1.out` P0); the sabotaged merge `(?:a[bd]|a\Kd)` gives (0,2). Its
    capture twin: `(?:ab|(a)d|ad)\1?` against `ada`: (0,3) expected, sabotaged
    (0,2). Both reach the owner (equal-width branches around a writer).
  - **S-h (r4: new, SND-1; row 1 reads the head past a missing position)**:
    `(?:ab|a|ad)` is S-d's; S-h is its variable-width form `(?:ab|a(?:x)?|ad)`
    against `ad`: (0,1) expected (`a(?:x)?` matches `a`, a proper prefix of
    `ad`, so row 1 must not pass on its optional `x`: `h` = 1); a sabotaged
    head that counts the optional position passes row 1 and merges to (0,2)
    (`sh.out`; **r7: FIX-1/RDY-5** the control `(?:ab|ax+|ad)` is REFUSED, not
    passed: with today's arms a repeat at `rmin >= 1` contributes no head (§3.5),
    so its head is `a` (h = 1), row 1 cannot pass, row 3 refuses, and the answer
    is (0,2) either way. Rev 2's "head `a x`, passes row 1" described a REP head
    arm that waits for [REPEAT-RUN]).
  - **S-m (r4: new, FIX-6; r7: SND-2, REPLACED — rev 2's witness was dead)**:
    rev 2's `(?:abx|aby|abz)q` folds whole in step M, before P exists, so a
    build whose P does not re-run its rests stamps the same (`MERGES 1`,
    `FACTORED 0`) and S-m could not fail. The witness is now a COUNT witness on
    a shape only the re-run reaches: `(?:ab\b|ad\b)` stamps `ALTCLS_MERGES 1` in
    the correct build (P → `a(?:b\b|d\b)`, S on the rests → `a(?:b|d)\b`, M on the
    heads → `a[bd]\b`) and 0 in a build whose rests are not re-run (hand-executed,
    verifier; today's stamps for it `MERGES 0`/`FACTORED 1`, measured). No answer
    can move. A nested-trie shape (`ab(?:x\b|y\b)`-style rests) is an alternative
    the build lane may pick.
    And S-s (suffix rule's reach): `(?:xyr|zr)` stamps `ALTCLS_FACTORED 1`, 0 if
    the S rule is dropped.
- **Deletes/merges.** altcls stage 1 and stage 2 as their own mechanisms; the
  first-byte grouping (the key becomes equal class positions).

### Stage 3 — set positions in the run (CHOICE; rides with [POS-ONE-DETECTOR], O3); 3m folded in (r2: SLOT-4)

- **Change.** `RbRun` positions become 256-bit sets (D187); a cube is derived
  by `pcrec_cube_of` where a reader wants one, and a non-cube position is
  read by its hull or declined (§4.2; WHICH is the open §13 q5, r4: FIX-8);
  `info` per READER per §4.4 (r4: FIX-5); the member bound per §4.4 (2 unless
  its evidence moves it), counting `|S|`.
- **Deny lever (r4: FIX-3).** `-fno-req-run-fold` (bit 44) RE-SPECIFIED: it
  denies every multi-member run position, a cube (today's) or a set (stage 3),
  so the denied build is today's exact-only run. Stage 3 can be slower (R2's
  ranking risk), so the lever is public; it is the existing bit, so no new one.
  Spec hunk `tuning.md` §2.39¶1 in the same change. `rr_alt`'s common head/tail rule over
  sets IS the mixed-letter affix (rev 0's 3m). The two spellings of "a
  position" in `req.c` merge; the hull's home (`cpset` or the kit's side) is
  left to the kit-split ruling (r2: SLOT-8; until stage 3 there is one hull in
  the facts, `req.c`'s cube closure, since the owner no longer has one).
- **Predicted movers** (at bound 2): fold classes keeping the run about 898 → 1403 (1416 at bound 3);
  `ci-greek-run`: at bound 2 the run stays the 3 positions `ce[91 b1][ce cf]`
  (22 bits) that stage 1 already gives; 0 → 6 needs bound 3 (β's
  tail `{92,b2,90}`); `ci-strasse`, `(?i)select`, `(?i)information_schema` affixes per the
  re-derived model (r2: SLOT-4: `pred.py`'s s3 column modelled a cut, its s3m
  one position; the stage census re-derives both with today's head/tail rule).
- **Gates.** Every §4.2 membership reader moves to sets in the same change
  (one detector); the R2 listing; per-regime evidence INCLUDING real
  Cyrillic/Greek text before landing (§4.4).
- **Sabotage witnesses.**
  - S-e (r2: SND-5; the hull drops a member): `(?i)xyzβw` against `xyzϐw`
    (`78 79 7a cf 90 77`, (0,6) measured). Correct run at bound 3:
    `[xX][yY][zZ]{ce,cf}{90,92,b2}[wW]` (41 bits); sabotaged without `cf`
    (42); both ship; the 6-byte run lies inside the 8-byte emitted window, and
    REACH shows position 3 tested. At bound 2 the run is `[xX][yY][zZ]` either
    way and S-e cannot fail: S-e is a bound-3 witness, stated.
  - **S-e2 (r4: new, SND-3; the bound-2 witness stage 3 lands with)**:
    `(?i)xyzłw` (Ł/ł = `c5 81`/`c5 82`: one box `c5 [81-82]`, xor 0x03, outside
    the cube domain today; today `req_whole_run 58595ac5/dfdfdfff`, measured)
    against `xyzłw` = `78 79 7a c5 82 77`, (0,6) in libpcre2 and pcrec. At
    bound 2 the correct run `[xX][yY][zZ] c5 {81,82} [wW]` is 43 bits to a set
    reader (21 + 8 + 7 + 7) and 42 to a cube reader of the hull (`{81,82}`'s
    hull mask `0xfc`, popcount 6); the sabotaged run with the `82` member
    dropped is 44 bits; all clear the floor, and the sabotaged pre-check
    rejects `xyzłw`. Computed, not built.
  - S-f (r2: SND-3; the mixed-letter affix misses the long member's first
    byte): `(?i)xyzk` against `78 79 7a e2 84 aa` ((0,6) measured). Today's run
    `[xX][yY][zZ]` (21 bits, measured). At bound 3 the correct affix
    `{4b,6b,e2}` gives 27 bits, the sabotaged `{4b,6b}` 28: both ship, the
    sabotaged one rejects the Kelvin subject. At bound 2 the correct build
    keeps 21 bits (the 3-member affix is out of bound) while the sabotaged
    2-cube is IN bound (28 bits): S-f fails the sabotage at either bound.
    Rev 0's `(?i)xk` was under the floor in both builds. **(r4: FIX-5)** "27
    bits" is the set reader's figure (21 + `info(S)` 6); a cube reader of the
    hull counts 25 (21 + 4). Both clear the floor; the witness holds under
    either.
- **Existing mech rows** (r4: RDY-8): `S451_req_hull_keeps_left.sh` (anchor
  the `rn_hull_mask` call stage 3 merges into one position constructor):
  re-anchored on the constructor, REACH re-run.

## 6. Decisions as declared tables

The stages add rows, never branches in code:
- ~~(r2) the rewrite owner's rule table~~ **(r4: SIM-1)** withdrawn as a
  second specification: the owner's rules are THE PROCEDURE of §3.3 (rounds of
  M → P → S to a fixpoint), and the declared table it reads is the adjacency
  test of §3.2 (rows 1-3, first match).
- `rr_alt`'s outcome table: (1) every branch `all`, equal untruncated width,
  hull in domain at every position → `all`, run = hull; **(1b, r2: SLOT-5,
  named later piece)** equal width, every branch `all`, hull out of domain
  somewhere → best = the best in-domain hull stretch at its offset, `all`
  false (`(?:xabcy|qabcw)` → `abc` at 1); adopted only if stage 2a's census
  lists a bench cell it moves; (2) otherwise → common head and tail (today's
  rule).
- the description's group table (stage 2p): one width → today's arms; several
  widths ≤ the bound → per-width hull groups; over the bound → common
  head/tail only.
- the ranking table of §4.4 (R1-R3).

## 7. Standing questions (docs/design/CLAUDE.md)

1. **Measurement regime: RELEVANT.** Run lengths, table entries and artifact
   bytes in §8 are compile-time facts of this box's compiler (gcc 15.2, Zen 4).
   Every speed claim is owed per stage, per regime (bench/utf8 strata, a
   random-like regime, and real Cyrillic/Greek text for stage 3, before
   landing); a different regime can flip a run pick (§4.4). Table sizes are
   compared per machine (r2).
2. **Independent control: RELEVANT.** Stage 1: base-vs-stage emit diff over
   `emit_sweep.py`'s byte populations as B0 spells them (r4: FIX-4) plus the
   bench (the base compiler cannot contain the owner); U1's per-observable
   mover prediction, U1b's pinned box counts and U2's keep count from scripts
   that share no code with pcrec; PC-3. Stages 2a/2p/3: the census and
   the piece lists against an independent re-implementation of the arms
   (K35: the population is the corpus + bench list, counted). Every sabotage
   witness states why it can fail in both builds (§5 preamble) and reaches its
   site (REACH per row, per position for run witnesses).
3. **What moves when data is regenerated: RELEVANT.** CaseFolding.txt (a
   `third_party/ucd-*` regeneration) changes fold classes and so the owner's
   input; the owner holds no table. A UCD bump moves utf8 caseless artifacts
   and the census numbers (1454/766/1403 are UCD 16.0.0's), and **(r4:
   SIM-6)** every property-derived class too (`\p{..}`, UCP `\d`/`\s`/`\w`):
   their code-point sets move, so their box splits, merges and U1b's pinned
   counts (`\p{Lu}` 67, `\p{Nd}` 39, `\p{L}` 330) re-pin. **(r2)** That move
   IS an abi event by §6¶19 (emitted bytes move), carrying the D94 grep; no
   spec change beyond the abi entry (no caller-visible surface moves;
   `--emit-facts` values move as for any fact change).

## 8. Measured and inferred numbers

`altdesign_evidence/stage_pred.tsv` (`pred.py`). Columns: `today` = MEASURED
`-e utf8 (?i)TEXT`; `s0` = MEASURED control, today's lowering spelled as a
byte pattern (no seal, altcls denied); `s1` = MEASURED, the stage-1 tree
spelled; `s3` = INFERRED. **(r2)** The `s1` column spells partial merges
unmerged and so under-states stage 1 on β-like letters: the corrected
entries (SIM-5, spelled with the owner's real output) are in the last column;
`s3` is inferred at NO member bound and models mixed letters as cuts, so it is
superseded by stage 3's census (SLOT-4, SIM-1); rev 0's `s3m` column is
withdrawn with stage 3m.

| pattern | today | s0 | s1 | s3 (unbounded, cut model) | entries today → s1 (r2 corrected) |
|---|---|---|---|---|---|
| `abcdÀefgh` | 6 | 6 | 10 | 10 | 132 → 121 |
| `москва` | 0 | 0 | 0 | 0 (pieces: 4, width-12 piece 12 positions, §3.4) | 1140 → 900 |
| `αβγ` | 0 | 3 | 3 | 6 | 160 → **112** |
| `straße` | 3 | 3 | 3 | 3 | 462 → 429 |
| `é` | 0 | 0 | 0 | 0 | 12 → 9 |
| `σ` | 0 | 0 | 0 | 0 | 40 → 40 |
| `select` | 5 | 5 | 5 | 5 | 216 → 192 |
| `information_schema` | 12 | 12 | 12 | 12 | 1020 → 960 |
| `Ελληνικά` | 0 | 4 | 10 | 10 | 1430 → **1040** |
| `привет мир` | 0 | 4 | 7 | 7 | 1620 → 1296 |
| `naïve café` | 8 | 10 | 12 | 12 | 169 → 143 |

Readings: `s0` isolates the seal (αβγ, Ελληνικά, привет мир, naïve café gain
from its removal alone); `s1` adds the merge. **(r2: PREM-5/SIM-8, the k/s
caveat traced)** the byte spelling of a WHOLE-PATTERN `(?i)k`/`(?i)s` emits
72 entries against utf8's 48 because the utf8 compile takes the `landing`
start (the `land_char` fact: every one-character path ends dead or
accepting), which the byte spelling cannot (the one-byte path through `e2` is
neither), so it adds a reverse machine; per-machine tables are identical, and
an embedded class (`xk`, `kx`) controls exactly. The same artefact can hit any
prediction whose first character is non-ASCII whenever the utf8 compile takes
`landing`; the rows above match today because theirs did not.

## 8a. The owner's candidate solutions C1-C4, vetted (r2: OWNER ADDENDUM)

Probes: `altrev1_evidence/premise.tsv`, `c4.tsv`, `c4b.tsv` (outputs `.out`),
pcrec against libpcre2-8 10.46; capture vectors from libpcre2.

| id | candidate | verdict | evidence and condition | adopted as |
|---|---|---|---|---|
| C1 | facts are order-free: a run/set fact describes the string SET, not which branch wins, so stages 1, 2, 3 cannot meet SND-1 | **SOUND** | a fact is a necessary condition on every match; which branch wins changes the match, never the set of strings a match is drawn from (each match's matched text belongs to the alternation's language). The critic round's stage-2 and hull probes found no pattern whose real match the run rejects; SND-1/SND-2 reproduce only on tree rewrites | §3.1 (rewrite vs fact), O1; SND-1 confined to stage 2b |
| C2 | tree rewrites exact-only: prefix factoring on a FIXED-WIDTH key keeps a shorter branch as EMPTY in its slot (`(?:ab|a|ad)` → `a(?:b||d)`); merge only adjacent branches with no sibling between them matching a prefix or extension of either | **SOUND-UNDER-CONDITION**: the key capture-free as well as fixed-width; factoring over CONSECUTIVE branches; the "between" test decided on fixed-position set sequences and FAILED for any branch it cannot decide | `a(?:b||d)` = original on `ad` (0,1), `ab` (0,2), with continuation `adc` (0,3), with a following capture `(d?)` (0,2) both; `fo(?:r||x)x`/`foxx` (0,3) both; equal-width intervening sibling `(?:ab|xy|ad)z` → `(?:a[bd]|xy)z` equal. The prefix/extension test is complete FOR STRINGS: two matches at one start differ only by one being a prefix of the other. **(r4: SND-1)** It is not complete for side effects: a same-span intervening branch that WRITES (a capture, `\K`) moves the answer; rev 2's test (§3.2 rows 1-3) adds that condition, tests only the moved branch, and decides by the head through any `m` the description covers. altcls stage 2 is already C2 with a longest-literal-prefix key (r4: FIX-6) | §3.2 (adjacency test), §3.3 (the procedure), stage 2b |
| C3 | priority-sensitive tries stay in the matcher: the VM island's sorted trie with priority-tagged accepts answers the lowest original branch index | **SOUND, already built** for singleton edges (`emit_vm.c` `vm_isl_build`: each end node's accepts tried in ascending ORIGINAL index, the continuation backtracking into the next; `alt_dispatch_study.md` §3.2). **SOUND-UNDER-CONDITION for set edges**: sibling edges must stay disjoint so the walk is one path (the emitted candidate list is a compile-time constant per node); overlapping set edges need a refinement into disjoint member sets first | (r4: SND-2) stage 1 reads a wide class as its code-point SET, admitted by today's rule stated on the set (every box of its canonical split a single string), so today's island is unchanged, merged or not, for a class inside an enclosing alternation (r7: RDY-1: a BARE class's own island goes with its merge, a choice cell; r7: SND-1: the set reading sits at the island's walks, head slots included); set edges beyond that are [ENG-ISL-S2]; caseless set edges for user words are U4, riding A-ISL | §3.3 (island not an owner reader), stage 1 S-i/S-i2, U4 |
| C4 | a zero-width lookahead after the shorter branch | **UNSOUND** in its local form; the exact form is sound but buys no rewrite | local `a(?!d)`: `(?:ab|a(?!d)|ad)` on `ad` = (0,2) vs the original's (0,1); with a continuation `(?:x|dy)` on `ady` it loses the match entirely (NOMATCH vs (0,3)); with a capture `(d?)` the group moves (1,2) → (2,2). Exact form `a(?=X)`, X the WHOLE continuation: `(?:ab|a(?=X)|ad)X` equals the original on every probe, but it does not license the merge: `(?:a[bd]|a(?=X))X` with `X = (?:d|ddd)` on `addd` = (0,3) vs (0,2), because `ad·X` still runs before `a·X`. Guarding the merged branch with the negated continuation `(?:a(?!X)[bd]|a)X` is wrong for the `b` member: `X = (?:x|b)` on `abx` gives (0,2) vs (0,3). A correct guard needs a per-member guard holding the continuation, i.e. the continuation spelled again per branch: no reduction | not adopted; recorded here |

## 9. Unlocks and the general form's siblings (each with its trigger; r2: O5)

| id | unlock / sibling | stage and decision points | witness / trigger |
|---|---|---|---|
| U1 | [RUN-POS-SET] subsumed (stages 1, 2a, 2p, 2b, 3) | §5 | fired (rpsurvey); build waits for span_pick 1e and Frank's go |
| S1 | **[LOWERENC-SEAL]** — absorbed fully | stage 1 deletes the seal with the abi bump; nothing else to decide | stage 1's gates; the row closes with stage 1 |
| S2 | **[REQ-EMPTYCAT]** — the direct half is stage 2a (an empty node directly in a CAT or ALT: `abcd()efgh`, `abcd(?:|)efgh`, altcls's two-empties residue, derive's pruned nodes); the QUANTIFIED half is later | later follow-up decides: (1) DECIDED here: the unit lives in the kind row (§3.6); (2) whether a REP whose body is a width-0 `all` description is the unit for every {m,n} (`(?:)*`, `(?:){3}`; [REPEAT-RUN]'s rule at width 0); (3) whether a zero-width ASSERTION under a repeat (`(?:\b)+`, `pcrec_wrap_bare_anchor`'s `<anchor EMPTY>`) stays a D77 decline or gets its census; (4) the producer census over corpus and bench; (5) whether the row closes into stage 2a or stays open for the REP half. The row's FLAG-SPELL symptom (`a(?i)bc`) is already gone | trigger: stage 2a's census listing REP-cut runs on bench cells, or [REPEAT-RUN]'s census; witness: `abcd(?:)*efgh` 4 → 8 |
| S3 | **[REPEAT-RUN]** — the REP arm (power) | later follow-up decides: (1) REP as the description's power arm (this note's position) vs a `req.c`-local rule; (2) the iteration-boundary join's soundness and its sabotage witness (literal_scan/reqpos_2b.md §2.4 declined it for want of one); (3) a declared size bound on n (run storage truncation, `head.trunc`), no silent default; (4) the VM half (counter loop vs one memcmp) as a separate CHOICE row with per-regime evidence and its A-ISL overlap; (5) the prefilter's count collapse (`NFA_ERASED_COUNT`) is unaffected, the run being AST-derived; (6) the population census (D77) | trigger: the row's census (`A{4}` none vs `AAAA` 4; `abcd(?:ab|Ab){2}efgh` 4 vs 6 spelled out); witness: `xy(?:ab){2}zw` 2 → 8 |
| S4 | **[REQ-LOOKAROUND]** — the positive-lookaround arm (O5) | later follow-up decides: (1) the non-consuming piece's offset, its INTERSECTION with the consumed pieces it overlaps (`a(?=b)[bc]` narrows `[bc]` to `b`; `a(?=bc)bc` keeps `abc`) and its EXTENSION past them (`a(?=bc)` → `abc` as a search condition; `bar(?=baz)` → `barbaz`, the piece `baz` at offset 3); (2) the fixed part of a VARIABLE lookaround adjacent to the cursor (the lookbehind body's fixed-width suffix, the lookahead's fixed-width prefix: `(?<=fo+)bar` → `obar` at −1); (3) every reader that assumes the run lies INSIDE the match (the landmark handoff, `req_whole_holds_byte`, the span verify) gets a flag or a separate fact: a lookahead run can end past the match, a lookbehind run begin before it; (4) the window: the scan may start before the start offset by up to the lookbehind width (PCRE2 lets a lookbehind read there; D172's negative span offsets); `req.c`'s header names this exact reason for not descending today; (5) negative lookarounds stay walls; (6) the span check (D172 spans to the kit) reads the same pieces | trigger: the row (filed and scheduled 2026-11-05); witness: `(?<=foo)bar` run `bar` → `foobar` at −3, and a subject where `bar` sits at the start offset with `foo` before it (`search_from` = 3 on `foobar`): MATCH expected, a window not widened back loses it |
| U2 | [SEQ-FOLD]'s 1:n folds become width-group inputs to the same description | §4.5 | [SEQ-FOLD]'s design note |
| U3 | the string-set / piece-set fact consumed by the kit | §4.6, §3.4 | §4.6's item 1 on a bench cell, then the kit's answer to the request |
| U4 | caseless VM islands for user words (set edges read from the description) | rides A-ISL (roadmap R04, HELD); C3's disjoint-edge condition | a VM cell with a caseless keyword alternation in the bench or a user report |
| U5 | [DFA-ALPHA-MERGE] | its row | an object-size or cache-pressure cell, or stage 1 landing |
| G-1..G-4 | (r4) the "canonical set, derived spelling" family's general form | §3.5's table | each row's trigger there |
| U6 | (r4: SND-2) the island's admission widened to every set within its budgets (range boxes, caseless sets): deletes stage 1's admission predicate | [ENG-ISL-S2] (its CLASS-MEMBER shape) | that row's trigger (a nonzero OPTLOOP score; its decline-reason census) |

## 10. What this note does NOT decide

- Any build go, or the order of the stages against other work beyond §4.7.
- The owner's file name and API spelling (the build lane, against
  `docs/dev/guide/coding.md`); only that the description is not ALT-only.
- The member bound's move above 2 (stage 3's choice row with evidence, §4.4).
- The piece-group bound's value (stage 2p's census) and the piece fact's name.
- The string-set / piece-set fact's consumer (the kit's answer, §4.6).
- [SEQ-FOLD]'s per-group offsets and captures across a fold image.
- The DFA alphabet re-merge (its own row).
- The hull primitive's home after stage 3 (the kit-split ruling, SLOT-8), and
  (r4: FIX-8) whether a hull exists at all: the owner's §13 q5.
- ~~Whether each stage's deny lever is public~~ (r4: FIX-3: decided in §11 by
  the standing rule).
- The follow-up notes of [REQ-EMPTYCAT]'s quantified half, [REPEAT-RUN] and
  [REQ-LOOKAROUND] (their decision points are listed in §9, not decided).

## 11. Deny levers

~~Rev 1: "stage 1 … gets a public deny; 2a, 2b and 3 likewise … spelled at
build."~~ **(r4: FIX-3 = RDY-7, + RDY-5) Decided here by the owner's standing
rule** (2026-10-29, "flag follows caller effect"): a PUBLIC deny only for a
change that can be SLOWER; a change whose risk is a WRONG answer gets a
TEST-ONLY lever; a refactor or a bug fix gets none. Where an existing public
bit already names the mechanism a stage changes, the stage re-specifies that
bit rather than adding one (one mechanism, one lever). **(r7: RDY-9)** The rule
has no decision row; its home is review 2026-10-29 r3 vmtrail F11 and the
owner's ruling of that date.

**The bit budget.** `lib/pcrec.h` defines `PCREC_BIT(0..54)`, 56 and 57, and
bit 55 is the kit's (`-fno-kit-size-drop`, R17-b): 58 of 64 used, 6 free
(verify.md's count; the readiness critic's "7 free" counted the kit's bit as
free). [IFACE-PUSH]'s hard trigger (Frank, 2026-10-10) opens the interface push
at ≤ 4 free. Rev 1's four new public bits would have tripped it at the second.

| change | can it be slower? | wrongness risk? | lever | public bits added |
|---|---|---|---|---|
| stage 1: the seal's deletion | no (two nodes go; an abi event) | no | none (a refactor) | 0 |
| stage 1: the island's set reading | no (today's admission, U4 an equality for a class inside an alternation) | no | none (a reader moved, a refactor) | 0 |
| stage 1: bare-class island loss (r7: RDY-1) | yes (a choice cell: `a[éÉ]b`, `(?i)xé+y`) | no | `-fno-altcls-merge` (bit 10) restores the unmerged boxes and so the island | 0 |
| stage 1: sibling merge in lowering (tables, runs, program bytes, VM rung flips, pick flips) | yes, in choice cells (pick flips, rung flips) | yes (S-a, S-b) | `-fno-altcls-merge` (bit 10) RE-SPECIFIED: "denies the alternation owner's sibling merge, at both callers" (`tuning.md` §2.6¶1 and ¶2 hunks at stage 1, `match_api.md` §6.3.11¶3, its `--list-axes` row declared in B0, and the readers listed in stage 1 (r7: RDY-8)); the stamp does not count the lowering's merges (r7: RDY-2); the merge is ONE rule with two callers, so one lever; `make test-axes` then also runs the unmerged lowering, the stage's stock-form differential | 0 |
| stage 2a: cube positions from the ALT hull | yes (picks) | yes | already `-fno-req-run-fold` (bit 44: its text names "an alternation's one-bit hull"), unchanged | 0 |
| stage 2a: the exact `all` across an ALT, the EMPTY unit | only through pick rows, each with its own deny, where D186 narrows a loss | yes (S-c, S-g) | ONE harness-only lever (`build/pcrec-harness`, `cli/CLAUDE.md`'s lever rules, an internal arm of `tests/axes/run_axes.sh`) | 0 |
| stage 2p: the piece set | no (an inert fact) | no answer can read it | none (its gate is the independent model) | 0 |
| stage 2b: rule M at code-point level | yes (tree movers, islands) | yes (S-d, S-w, S-h) | `-fno-altcls-merge` (bit 10), already public; spec re-written (§5 2b) | 0 |
| stage 2b: rules P and S | yes | yes (S-k) | `-fno-altcls-factor` (bit 11), already public; spec re-written | 0 |
| stage 3: set positions in the run | yes (R2's ranking risk) | yes (S-e, S-e2, S-f) | `-fno-req-run-fold` (bit 44) RE-SPECIFIED: "denies every multi-member run position, cube or set" (`tuning.md` §2.39¶1) | 0 |

**Count: 0 new public bits; 3 re-specified (10, 11, 44); 1 harness-only
lever; 6 free before and after**, so [IFACE-PUSH]'s ≤ 4 trigger is not
reached by this note. ([FLAG-ACCESS] is archived; its residue lives in
[IFACE-PUSH] and is untouched.) The re-specification of bit 10 at stage 1 is
the one choice an owner might weigh differently: a caller who wants altcls's
code-point merge but not the lowering's cannot say so. The leaning holds
because the stage-1 merge's speed effects arrive through pick and rung rows a
caller can already deny one by one, so bit 10 is the coarse escape and the
fine ones exist. Every re-specified bit carries its spec hunk, its axes-table
row, its `--list-axes` text and its stamp text in the stage that moves it
(D80).

## 12. Proposed decision (D-next)

**Alternations have one rewrite owner and fixed-width pieces have one
description.** The owner rewrites exactly by ONE procedure (rounds of sibling
merge, prefix factoring on a key of equal class positions, suffix factoring on
a node-identical tail, to a fixpoint; r4), every move of a branch past a
sibling gated by one adjacency test that reads the moved branch against each
branch it passes, by STRINGS and by WRITES (a capture, `\K`; r4); it is
called above the call graph (altcls, code points; lookaround bodies not
entered) and inside the lowering's new subtree (bytes, merge only). Facts come
from the description, a pure function over a subtree with the alphabet a
parameter, read at both levels (r4) (CLASS = position, EMPTY = unit, CAT =
product, ALT = union with per-width hulls, later REP = power and a positive
lookaround = a non-consuming piece), which may use superset sets and never
rewrites; a position's information is the information of what its reader tests
(r4). Positions cross the kit seam as sets (D187); the hand-off stays sets
until §4.6's case exists; mixed-width letters give per-length pieces, stated as
a fact. Every stage that moves emitted bytes is an abi event. The stages add no
public flag bit: they re-specify bits 10, 11 and 44 (r4). Staged as §5, each
stage with its D186 kind per regime.

## 13. Open questions for Frank (plain words)

1. **Per-length pieces have no reader yet.** For `(?i)москва` pcrec can now
   say "every match contains one of these four byte patterns" (one per total
   length; the all-two-byte one is 12 bytes long). None of pcrec's own search
   code can use a "one of these" fact today; searching for one of several
   patterns is a search method, which is the kit's choice. Leaning: compute
   and state the fact now (as you ruled), ask the kit whether it can use it,
   and do NOT build a pcrec-side "search for one of several" form. The cost of
   the leaning: `ci-moskva` gets faster only when the kit answers yes.
   **(r4) Said plainly:** this builds something before anything uses it (a
   fact, a limit, a facts row, a model to check it), which the usual rule
   "build only under a measured need" (D77) would hold back; your "now" (O4)
   is what lets it go first, and the note treats your ruling as overriding D77
   for this one stage only.
2. **Wider sets per position after stage 3.** Today a run position may hold at
   most two byte values, because the old scan had two arms. Once positions go
   to the kit as sets, that reason is the kit's, not the run's. Should stage 3
   be allowed to propose three or more (it gets `(?i)αβγ` its full run, and 13
   more fold letters keep theirs), judged on its own measurements? Leaning: yes, as a
   measured choice, starting from two.
3. **Stage 2a only if the count shows a bench cell.** The change that lets an
   alternation of equal-width words keep its run (and the empty node stop
   cutting runs) has never been counted. Leaning: count first (a small
   measurement lane, no build), and build it only if a bench cell moves;
   about 132 more fold letters keep their runs by it, but which bench cells
   move is not yet known.
4. **(r4: FIX-3) The "turn this off" switches: decided by your standing rule,
   for you to see.** Four new public switches would have used up the spare flag
   bits and opened the interface push early. Under your rule (a public switch
   only for what can be slower), the stages add none: the lowering's merge
   and altcls's merge share the existing "no altcls merge" switch, altcls's
   factoring keeps "no altcls factor", and the wider run positions reuse "no
   run fold". The one piece whose risk is a wrong answer but which is never
   slower by itself (the alternation/empty run change of stage 2a) gets a
   test-only switch. Six bits stay free. The trade-off you may weigh: one switch
   now turns off merging in two places (user alternations and the UTF-8
   lowering), so nobody can keep one and drop the other; the leaning is that
   this is fine, because the slow-downs it could cause each already have their
   own switch.
5. **(r4: FIX-5/FIX-8) OPEN, for you to decide: a "covering cube" for a
   position the compiler cannot spell exactly.** After stage 3 a run position
   is a set of byte values. Some of pcrec's own checks can only test a "cube"
   (a byte with some bits ignored). For a set that is not a cube, such a check
   has two honest choices, and your D187 ("a cube is derived from the set,
   never carried beside it, so two shapes of one position cannot disagree") is
   written against the first:
   - **(A) Allow a covering cube as a named, lossy derivation (a D187
     addendum).** The check tests the smallest cube that covers the set. It is
     always sound (it lets through everything the set does, and more), but it
     is weaker, and the note counts it at its true strength. Kelvin `k`
     (`{4b,6b,e2}`): 4 bits tested instead of 6; long s (`{53,73,c5}`): 3
     instead of 6, and its covering cube has 32 members where the set has 3.
     Kept: every stage-3 run stays continuous for every reader (the 1403 fold
     letters at bound 2), pcrec's own pre-check tests a non-cube position weakly
     (`(?i)xyzłw` at the ruled member bound 2: 42 bits instead of today's 4-position
     `58595ac5`, 29 bits; the Kelvin affix `(?i)xyzk` only at bound 3, 25 bits), and three long-s positions
     alone (9 bits) do not clear the 16-bit floor, so they are not used where
     only a cube check would read them. Cost: a second shape exists, with a
     rule that it is only tested, never scanned, and is deleted when the last
     cube-only check moves to sets.
   - **(B) Cube-only checks decline such positions.** No second shape; D187
     stands as written. Kept: every set-reading consumer (the kit's side
     already takes 256-bit sets) gets the full stage-3 gain; pcrec's own
     cube-only pre-check treats a non-cube position as a gap, so for it the
     Kelvin affix and every long-s position cut the run as today (`(?i)xyzłw`
     keeps today's 4-position run, 29 bits, there; the 1403 holds only for set readers, about 898 for
     cube readers). Cost: the cube readers need "the best all-cube stretch" of
     a run, a reader-side choice, until they move to sets.
   **Leaning: (A)**, because it is sound, keeps pcrec's own pre-check
   continuous across caseless letters (which is what stage 3 is for), and is
   temporary by construction; it would be written as a D187 addendum naming
   the covering cube, its one derivation beside `pcrec_cube_of`, the
   "tested, never scanned" rule and its deletion trigger. (B) is the simpler
   answer if you would rather not have a second shape at all, at the price of
   pcrec's own pre-check keeping today's cuts until its checks take sets.

## 14. Disposition table (r2; every finding of review 2026-11-05-r2)

| id | disposition | where changed |
|---|---|---|
| SND-1 | FIX-NOW: adjacency test replaces width grouping; witnesses | §0.1, §3.2, §6, stage 2b S-d |
| SND-2 | FIX-NOW: prefix key fixed-width capture-free; suffix any | §3.2, §6, stage 2b S-k |
| SND-3 | FIX-NOW: S-f replaced (`(?i)xyzk`), fails at either bound | stage 3 S-f |
| SND-4 | FIX-NOW: S-d given SND-1's shapes, measured | stage 2b S-d |
| SND-5 | FIX-NOW: S-b subjects widened; S-c second subject; S-e reach per position; S-g for the unit arm | stage 1 S-b, stage 2a S-c/S-g, stage 3 S-e |
| SND-6 | DOC: cube reader of a non-cube position takes the hull or declines | §4.2 |
| PREM-1 | FIX-NOW: island reads set edges inside `A_WCLASS`; island census gate; S-i | §2.1, stage 1 change/U4/S-i |
| PREM-2 = SLOT-1 | FIX-NOW: abi call reversed; ritual required per stage; UCD bump too | §4.7, §7 q3, §2.2 (2) |
| PREM-3 | FIX-NOW: S-c replaced | stage 2a S-c |
| PREM-4 | DOC: NFA/DFA shape-sensitive | §3.3 table |
| PREM-5 = SIM-8 | DOC: k/s caveat traced; per-machine comparison | §8, Gate U3, G5 |
| PREM-6 | DOC: audit rows added; `ofs_test_of` NOTED | §4.2 |
| PREM-7 | DOC: boxes not code points; altcls stage 1 feeds stage 2; comment reading | §2.1, §2.2 (1) |
| SIM-1 | FIX-NOW: figures per bound (1403 at 2); one form of 766 | G4, §4.3, §4.4, stage 3 |
| SIM-2 | PLAN: decided here: "reproducible reduction", position-major last-first strategy, its cost; canonical per set in lowering | §3.3 "Order" |
| SIM-3 | FIX-NOW: U1 computable from an independent box model, two-sided on named populations | stage 1 U1 |
| SIM-4 | FIX-NOW: dot / negated / `\p` / `\W` certain movers, 20 of 76 cells | stage 1 predicted movers, O2 |
| SIM-5 | DOC: partial-merge figures corrected | G5, stage 1, §8 |
| SIM-6 = SLOT-7 | DOC: `(?:ab|aB)xy` moved to stage 2a; 2b's own tree-level movers | stages 2a, 2b |
| SIM-7 | DOC: R2 is a listing; real-text regime before stage 3 lands | §4.4 |
| SLOT-2 | FIX-NOW: the unit lives in the kind row | §3.6, stage 2a |
| SLOT-3 (+ OWN-4) | FIX-NOW: owner's hull and trie outputs dropped; island stays A-ISL's | §3.1, §3.3, U4 |
| SLOT-4 | FIX-NOW: 3m folded into stage 3; s3 re-derived by the census | §4.5, stage 3, §8 |
| SLOT-5 | PLAN: rr_alt row 1b, named later piece, census-gated | §6 |
| SLOT-6 | PLAN + ruling O5: the general form named, arms staged | §3.5, §9 |
| SLOT-8 | DOC: one hull until stage 3; home left to the kit split | stage 3 |
| OWN-1 (+ OWN-4, SLOT-3) | FIX-NOW: factoring is an owner rule; altcls's two stages merge into it | §2.2 (5), §2.3, §3.2, §3.3, §6 |
| OWN-2 | FIX-NOW: §2.2 (1) corrected; G3 ledger; stage 2a re-argued against D77 | §1 G3, §2.2, §2.3, stage 2a |
| OWN-3 | FIX-NOW (text) + ruling O4: concatenation paragraph; per-length pieces designed | §3.4, §4.5, stage 2p |
| OWN-5 | FIX-NOW (text): evidence bar pcrec-side + a request; F10 and "folds never" dropped; SIMD-only qualifies | §4.6 |
| OWN-6 | FIX-NOW (text): stage 1 kinds per regime; B0 population named; stage 2a predicted movers via census; G5 per machine | §1 G2/G5, stage 1, stage 2a |
| OWN-7 | DOC: cite §4.5 | §2.2 (8) |
| SIM-2 lesson / lesson 1 / lesson 3 | applied | §3.3, §5 preamble, §4.7 |
| [LOWERENC-SEAL] / [REQ-EMPTYCAT] / [REPEAT-RUN] / [REQ-LOOKAROUND] | siblings: stage, decision points, witness | §9 S1-S4 |
| C1-C4 | vetted | §8a |

## 15. Disposition tables (r4, then r7; every finding of the two reviews, as ruled)

### r4 (review 2026-11-05-r4)

| id | ruled | what rev 2 did | where |
|---|---|---|---|
| SND-1 | FIX-NOW | the adjacency test re-derived from side effects: tests the MOVED branch only; row 1 (a disjoint head position) / row 2 (same width, no WRITES) / row 3 refuse; callouts held by `match_api.md` §11.6¶1, verbs out of scope (a row 0 for a future verbs module); every row probed in libpcre2 and pcrec (`snd1.out` P0-P10); witnesses S-w, S-h; 2b ready on it | §0.1, §3.2, §3.5 (WRITES), §8a C2, stage 2b |
| SND-2 = FIX-2 | FIX-NOW | the island reads the wide class's SET (G-2) with today's admission stated as a predicate on the set; U4 an equality again; widening left to [ENG-ISL-S2]; count witness S-i2; `tuning.md` §2.20¶2 wording hunk | §2.1, §2.2 (7), §2.3, stage 1 Change/U4/S-i2, §8a C3, §9 U6 |
| RDY-3 | FIX-NOW | `vm_det_seq`/`vm_cursor_fits` in §2.1; rung flips listed as stage-1 movers and choice cells; an `RX_VM_RUNGS` census beside the island census; U1 row; 2b moves the same reader | §2.1, stage 1 Kind/U1/U4/movers, stage 2b movers |
| FIX-4 = RDY-2 | FIX-NOW | B0 spelled as three runnable parts (byte argv streams + refusals; the bench list; facts/composition held to their byte half by a stated post-filter or a `--facts-encodings byte` option), the utf8 halves to U1 | stage 1 B0, §7 q2 |
| FIX-1 = RDY-1 | FIX-NOW | the `-Wswitch` claim dropped; option taken: no new TEXT value (FIX-9's alternative), so the possessify `==` sites cannot be missed; stage 2a gate adds `make strict` + a byte emit diff limited to the census's movers | §3.6, stage 2a |
| FIX-3 = RDY-7 (+ RDY-5) | FIX-NOW + QUESTION | the standing rule applied: 0 new public bits (bits 10, 11, 44 re-specified, one harness-only lever); 58 of 64 used, 6 free before and after, [IFACE-PUSH]'s ≤ 4 trigger not reached; 2b's readers of bits 10/11 listed (spec, stamps, tests, S66/S67); utf8 refusal set in U1; told to Frank as §13 q4 | §11, §2.3, stage 1 Kind, stage 2a/2b/3 levers, U1 |
| FIX-7 | FIX-NOW | chosen: the description is a pure function over a subtree with the alphabet a parameter, one module, two call sites (owner at code point, run walk at byte); argued against the owner's own smaller test (it would grow into the same arm table); ledger ADDED | §2.1, §2.3, §3.3 table, §3.5 |
| FIX-5 (+ FIX-8) | FIX-NOW + QUESTION | information per READER (set `info(S)`, cube the hull's popcount); ranking and the floor use the testing reader's figure; the member bound counts `\|S\|`; a hull is tested, never scanned; the hull itself is §13 q5 (OPEN, both options with costs on the Kelvin/ſ cells, leaning A) | §4.2, §4.4, stage 3, §13 q5 |
| SIM-1 | FIX-NOW | ONE procedure (rounds M → P → S, re-run rule, fold-target rule, duplicates absorbed, termination); §6's rule table withdrawn; the three cells recomputed from the text (`altnf_proc.py`) | §3.2, §3.3, §6 |
| RDY-6 | FIX-NOW | (a) 2p's contract readers: facts_listing §4.1.2, run_facts_checks checks 3/4 and the Facts-emptied lines, facts.def fields, the limits row after its census, the declared dump/facts deltas; (b) 2p builds the equal-width ALT hull merge inside the group list, so it does not depend on 2a | §3.4 Bound, stage 2p |
| FIX-6 | FIX-NOW | altcls's key described as the longest common literal prefix; 2b's additions named (remainder re-merge, set-valued keys, suffix factoring); `ALTCLS_FACTORED` redefined to count prefix and suffix factorings; count witnesses S-m, S-s (baselines measured, `stamps.out`) | §2.1, §2.2 (5), §2.3, §3.3, stage 2b |
| SND-5 | FIX-NOW | the owner does not enter lookaround bodies until [VLOOKBEHIND] lands, then a row of its own; [VLOOKBEHIND] in 2b's overlap column; reproduced (`snd1.out` P9) | §3.3, stage 2b Overlap |
| RDY-8 | FIX-NOW (PARTLY) | each stage lists the existing rows it re-anchors or retires with REACH re-run (stage 1 S366/S302/S303/S-U7/S-U8; 2a S268/S1653; 2p S268; 2b S66/S67; 3 S451); S1638-S1641 do not move (kind row untouched) | stages 1, 2a, 2p, 2b, 3 |
| SIM-4 | FIX-NOW (PARTLY) | Gate U1b pins the declared order's box counts on the widest classes; "76 vs 66" withdrawn, the verified 67/105 and the 24-order spread stated | §3.3 Order, stage 1 U1b, §7 q3 |
| SIM-2 | FIX-NOW | U1 predicts per observable (run, DFA entries, VM program bytes, rungs, islands, refusals); "mover" defined; a predicted non-mover carries a reason from the model's table | stage 1 U1 |
| SND-3 | FIX-NOW | S-e2 `(?i)xyzłw`, the bound-2 witness (43/42 vs 44 bits; subjects measured, `se2.out`) | stage 3 |
| SND-4 | DOC | suffix factoring needs C identical as a node, capture indices included | §3.2 |
| SIM-3 | DOC | rev 1's "20 of 76" list withdrawn; U1's script produces the list; the three mis-listed and three omitted cells named | stage 1 U1, movers |
| FIX-10 | DOC | U2's keep-count script committed by the stage-1 brief, its rule stated, 766 pinned against `shapes2.py` by shape | stage 1 U2 |
| RDY-4 | DOC (PARTLY) | cites D76/D94 and `match_api.md` §6¶17-19; D168 add. 3 named an instance | §4.7 |
| RDY-9 | DOC | the stage-1 brief re-greps §4.2 and §2.3 at span_pick 1e's landing commit | §2.3, §4.7 |
| SIM-6 | DOC | property-derived classes named as UCD-bump movers, U1b's pins with them | §7 q3 |
| FIX-9 | DOC (decided with FIX-1) | no `UNIT` row value; the unit is the description's EMPTY arm | §2.2 (3), §3.6, stage 2a |
| O4/D77 (ruling check) | DOC | §13 q1 says in plain words that O4 overrides D77 for 2p; the kit-side crossing (`MF_SITE_ABI`) is the consumer's, 2p keeps the fact pcrec-side | §3.4, stage 2p, §13 q1 |
| SIM-5 | PLAN | the build lane's bound stated: O(n·w) hashing per sweep, O(1) per fold over same-width writer-free spans by a prefix count, O(span·w) otherwise, worst case measured | §3.3, stage 2b Gates |
| G-1..G-4 | PLAN | named in the general-form section with triggers; no new plan row (each trigger sits in an existing row or stage); G-2 adopted for stage 1's reading, G-3 adopted for stage 3 | §3.5, §9 |
| Owner questions (a), (b) | QUESTION | (a) answered by the standing rule, reported as §13 q4; (b) OPEN as §13 q5 | §13 |

### r7 (review 2026-11-05 r7, readiness of stages 1, 2p, 2b; every FIX-NOW ruled, all text)

| id | ruled | what rev 3 did | where |
|---|---|---|---|
| SND-1 | FIX-NOW | the island's two spine walks unwrap `A_WCLASS` at a spine head before the set arm sees it (premise test: read `emit_vm.c:4115-4120` and `:4139-4144` against `internal.h:2322-2326`; `x(?:[éà]1|q2|r3)y` 1 and `x(?:1[éè]|q2|r3)y` 0 re-measured at `783a45ec0`); stage 1 states the island-local step that stops at `A_WCLASS` (`pcrec_ast_seethru` stays; the chain-size walk keeps it); S-i and S-i2 re-picked to a right slot, the head cases kept as a census witness; U4's prediction re-derived | §2.1, §2.3, stage 1 Change/U4/S-i/S-i2/S-i head, §8a C3 |
| RDY-1 | FIX-NOW | the merge deletes islands on BARE wide classes (`a[éÉ]b` 1 → 0, `(?i)aéb`, `(?i)xé+y` 2 → 0): a third family of D186 choice cells with bit 10 restoring them; U1's island row predicts them (1 → 0 only), U4 two-sided against it; §11 row | stage 1 Kind/U1/U4/movers, §11 |
| RDY-3 | FIX-NOW | B0 part 1 declares the `--list-axes` `altcls-merge` row with `--dumps-declared-rows=--list-axes:altcls-merge` (judged both ways; the two-row key caveat stated) | stage 1 B0 |
| SND-2 | FIX-NOW | S-m was dead (step M folds `(?:abx|aby|abz)q` whole before P runs; the "remainder re-merge" is a no-op for fold shapes): the witness is now `(?:ab\b|ad\b)` (MERGES 1 vs 0); the FIX-6 sentences in §2.2 (5), §3.3 step 2, the ledger and 2b movers re-worded; `(?:abx|aby|abz)q` predicted `MERGES 1`/`FACTORED 0` | §2.2, §3.3, stage 2b movers/S-m |
| RDY-2 | FIX-NOW (PARTLY; one choice) | the lowering's merges are NOT counted (stage 1 leaves the stamp as is; two spec sentences; D46's do-or-die met by program bytes and tables); at 2b the unit is stated: branch lists in which M folded at least one branch (`x(?:a|b|cd|e|f)y` 2 → 1, a listed stamp mover) | stage 1 Change, stage 2b Stamps |
| RDY-4 | FIX-NOW | span_pick 1e had not landed (last 1d `39e7b20c5`); 1e is a kit unit with no `emit_dfa.c` window-walk rewrite; §4.7's fence re-stated as "no stage that moves `req_run` or emitted bytes lands inside 1e's window"; each stage brief re-greps at its own base; 2p bound only through stage 1 | §4.7, §2.3, stage 2p |
| RDY-5 = FIX-1 | FIX-NOW (choice (a)) | the adjacency head uses today's arms: a REP at `rmin >= 1` contributes no head; S-h's control `(?:ab|ax+|ad)` is "refused, (0,2) either way"; a REP head waits for [REPEAT-RUN] | §3.5, stage 2b S-h |
| FIX-2 | FIX-NOW | two head columns (run head cuts at `A_LOOK`/`A_KRESET`/assertions/check callouts; adjacency head reads through), WRITES a third column with an UNKNOWN state; a new leak witness S-L (`(?<=foo)bar` from offset 3) | §3.5 |
| FIX-3 | FIX-NOW | the width unit is the alphabet parameter's symbol; the module computes its own widths (no `mrl.c` reuse: it would close an opt -> facts -> opt cycle on the known back-edge); `A_CALL` is a wall at code-point level | §3.5 |
| FIX-4 | FIX-NOW | home stated (`src/facts/` with a node-grain carve-out; layer direction opt -> facts); the interface is arm combinators, not a whole-subtree call (O(n²) on a 20,000-branch spine, a second walk) | §3.5 |
| RDY-6 | FIX-NOW (PARTLY) | a piece position is the exact union SET (D187 form, inert, no member bound), rendered as a set list not val/mask (ι's `{85,99,b9}` and `{cd,ce}` cube hulls differ from the sets); bit 44 does not touch pieces; EMPTY in a piece is a cut until 2a | §3.4 |
| RDY-7 | FIX-NOW | 2p's identity gate: B0's `emit_sweep.py` identity, both encodings, corpus and bench, except the two declared rows (a facts row, a `--list-limits` row) | stage 2p |
| RDY-8 + FIX-5 | FIX-NOW (FIX-5 part verified) | bit 10's readers listed at stage 1 (`axes_dump.c:625-631`, `lib/pcrec.h:194-229`, `internal.h:3506-3521`, `lib/CLAUDE.md:12`, `src/opt/CLAUDE.md:70`, `cli/CLAUDE.md:17`, `run_axes.sh:592-596`, `match_api.md` §6.3.11¶3, `tuning.md` §2.6); 2b's missing readers added (bit-11 text, `run_registry_tests.sh:447-456`, the DD-14 fixture, `alt_census.py`, `altcls.rxt`); the factoring depth limit `PCREC_MAX_ALTCLS_FACTOR_DEPTH` kept and re-worded for the procedure's recursion; 2p's mech list is a grep rule | stage 1 Change, stage 2b, stage 2p, §3.3 |
| SIM-3 (= FIX-7 part) | FIX-NOW | the O(1) bound's scope stated (same-width writer-free spans); mixed-width lists are quadratic (verifier: 994 / 5,327 / 35,719 calls at n = 200 / 400 / 800); an incremental structure and a declared work bound (a `limits.def` row, its value the 2b census's, over which the list is left as is) | §3.3 |
| SND-3 | DOC (PARTLY) | M/P/S positions are class nodes on the CAT spine; only row 1 reads through zero-width nodes | §3.3 |
| SND-4 | DOC (PARTLY, latent) | row 2 reads CONSUMED width; row 1 non-consuming positions only at their offsets | §3.2 |
| SND-5 | DOC | §3.2 states the give-up case (libpcre2 rc -50 vs (0,2), re-read from `verify.md`; pcrec's half not re-run); the `match_api.md` §11.6¶1 clarification is 2b's spec hunk | §3.2 |
| SIM-1 | DOC | step M drops a duplicate of an EARLIER mergeable branch with no reach test | §3.3 step 1 |
| SIM-2 | DOC + PLAN | the P/S-consecutive vs M-reach asymmetry stated with the drill numbers; a move-then-factor rule is a later row, trigger a keyword list losing its trie (no row filed here) | §3.3 |
| RDY-10 | DOC | P and S act on runs of at least two branches; the termination sentence is now true | §3.3 steps 2-3 |
| RDY-9 | DOC | `vm_det_seq` `:1883`; `emit_altcls_macros` `emit_dfa.c:468` (called `:15699`), `stamp_kinds.c:46-47`; `src/core/kindrow.def`; `pcrec_cube_of` takes an interval list; the "flag follows caller effect" rule's home is review 2026-10-29 r3 vmtrail F11; `shapes2.py`'s path; [VLOOKBEHIND] is rev 2 | §2.1, §2.3, §3.5, §11, stage 1 U2, stage 2b |
| SIM-4..7 | DOC | arrows name their rule set; width-0 duplicates are dropped by the duplicate rule; S's `C` is the longest common suffix, runs cut by an equal last position; non-class heads/rests are only P/S's. SIM-6: the confluence sentence is now "of COUNTS" (one fold class differs in FORM; `\p{Nd}`'s 39 is not the best order, 38 under 5 of the 24; the declared order stays pinned by U1b) | §3.3 |
| FIX-6 | PLAN (2a, out of scope) | the 2a harness lever is invisible to `--emit-facts` (`cli/main.c:3108-3111`, `facts.c:203`): carried to 2a's census-first brief; §11's count unaffected | stage 2a |
| FIX-7 rest | DOC (PARTLY) | the set arm's budget charges stated as a requirement (U4's equality its check; the counter not read in the tree); WRITES' UNKNOWN state for `A_CALL` | stage 1 Change, §3.5 |
| FIX-8 | NOTED | the "alphabet is a parameter" family and the first test-only fact lever named; no row | §3.5 |

Owner question §13 q5 (stage 3's covering cube, A lossy shape vs B readers skip)
stays OPEN; no r7 finding depends on its answer.

Readiness after rev 3: **stage 1**, **stage 2p** and **stage 2b** carry every
listed text fix; the review's verdict (READY WITH LISTED TEXT FIXES, no
answer-level hole) now applies to this text. The build go is the owner's after
span_pick 1e lands; the build's CODE critic round re-checks the gates against
real output. No `[RUN-POS-SET]` staging change.

### Readiness after rev 2 (history)

Readiness after rev 2 (for the re-read): **stage 1** and **stage 2p** carry
every listed text fix. **Stage 2b**: SND-1 is closed by a derived, probed
test and SIM-1 by one procedure; with FIX-7, FIX-6, SND-5, SND-4 and the
lever/reader lists, 2b reads READY for a build go on this text (it still
waits for span_pick 1e, Frank's go, and the description module from whichever
of 2p/2b lands first). **Stage 2a** stays census-first (§13 q3). **Stage 3**
stays with [POS-ONE-DETECTOR] (O3) and §13 q5.
