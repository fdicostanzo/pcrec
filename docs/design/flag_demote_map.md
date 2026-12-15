# [FLAG-DEMOTE] build map: the internal deny word and the per-flag site list

Status: rev 1, refreshed at 85e96ba59 (lane flagmap, 2026-12-15, sonnet; design
map only; the owner's GO of 2026-11-12 covers the later build lane, not this
map). Rev 0: lane flagprep, 2026-11-12, cites against a1d7743bf.
Inputs: D195, `docs/dev/flag_audit_2026-11-12.md` (read-only audit), plan row
[FLAG-DEMOTE]. All file:line cites are against main 85e96ba59 and WILL drift;
the build lane re-greps (the greps are given; every count below names the
command that produced it). Spec cites are by section.

## Changes since rev 0 (read first; the detail is at each section)

Verified at 85e96ba59 (6,644 commits after a1d7743bf; `git log --oneline
a1d7743bf..HEAD | wc -l`):

1. FLAG LIST: still 20 + 1 drop. ONE deny bit was added after 11-12 and the
   audit never classed it: `PCREC_NO_LONG_LOOKAROUND_DFA` (bit 58, D206, lane
   u3s2, 7a0a8f4b9, 2026-12-08). PUBLIC by ruling; it stays public and is NOT
   in the 20. It is listed in Open questions as an unclassified-by-audit
   addition, and the bit is gone from the free pool (6 -> 5 free).
2. FREE BITS: `grep -o 'PCREC_BIT([0-9]*)' lib/pcrec.h | sort -u` gives bits
   0-54, 56, 57, 58: free 59-63 = 5 (bit 55 reserved, no macro). After the
   build: 5 + 21 = 26; the tag bit (1.1) takes 63 -> 25; releasing bit 55 -> 26.
   Rev 0's "22 fewer macros" is 21 (20 demotions + the alias; bit 55 has no
   macro): `grep -c 'PCREC_BIT(' lib/pcrec.h` is 62 at HEAD (61 at a1d7743bf:
   `git show a1d7743bf:lib/pcrec.h | grep -c 'PCREC_BIT('`), 41 expected after.
3. THE LEVER TABLE EXISTS NOW. `src/core/harness_levers.def` ([CHECKERS]
   U2e-2 R3, 2315bb54c/d2d857046) is the one declaration of the test-only
   levers, one row per `PcrecHarnessOptions` member, held by
   `tests/core/harness_levers_check.py` (every member one row, every row a
   reader, every spelling distinct). The internal deny word needs a row class
   it does not have: Open question Q1; section 1.3 item 1 and section 2.
4. THE LEVER FENCE CHANGED (R1 is largely moot). `tests/compound/
   run_lever_fence.sh` check (c) no longer scans tests/, scripts/, src/, cli/,
   memfn/ ("the harness's own side and OUT of scope", no allowlist). It scans
   only docs/guide, README*, examples, lib, and docs/spec lines lacking the
   `harness-only` marker. Re-spelling the ~131 test files needs no fence edit;
   section 5 R1.
5. COMPOUND CARRIER: rev 0's "part_compile builds `.harness = NULL`" is STALE.
   K172 (f825e8e58, 2026-12-04) made `part_compile` take the caller's whole
   harness record (`src/core/compound.c:66`, passed at `:208`). So a lever
   word placed in `PcrecHarnessOptions` reaches the parts for free. What still
   needs a carrier is the EFFECTIVE word (ladder and dial writes live on the
   attempt, not in the harness record): section 1.3 item 4.
6. All file:line cites re-derived (section 1.2, 1.3, 2, 3 tables). Large
   drifts: the DFA evaluators moved ~1,800-2,500 lines; `kept` is now
   `emit_dfa.c:3523`; the tune row `deny_flags` is `internal.h:8748`; the
   ladder rows are at `compile.c:1481-1560`; `Ctx` is `internal.h:4622`.
7. TEST POPULATION grew: 131 files under tests/ name a demoted spelling
   (rev 0: 118), plus 4 outside (Makefile, docs/testing.md, scripts/
   emit_sweep.py, scripts/tests/emit_sweep.py.test; rev 0: 3). The 7 `.rxt`
   hits are all COMMENT lines (no `flags` line): leave them, since an edit
   moves the three corpus population pins (BOILERPLATE).
8. BENCH: the contract break is bigger and the path partly paved (section 4):
   81 selfcheck.py lines (rev 0: about 25), `DENY_FLAGS` still 12 of the 21,
   BUT the adapter now has `compiler = "pcrec-harness"` with a per-pin
   `lever_pins` gate (b154prep, b159win), requiring exactly ONE `--harness=`
   word per testee.
9. NEW SERIALISATION: plan row [ARV-10-ONE-DENY] (kit, MF_SITE_ABI) waits on
   [FLAG-DEMOTE] and touches the same `deny_map`; [FLIP-LOSSES] (owner
   2026-12-15 "flip-flag-budget") says a mechanism still slower after
   discussion waits for [FLAG-DEMOTE] first.
10. PREREQUISITES landed: K38-2 (dabbff190, 2026-11-12 "K38-2 landed");
   "S1" (the plan row's wording) does not resolve by `scripts/entry S1`; the
   journal records "S1 complete" 2026-11-13 (85e1dd0ca). Open question Q5.

## GOALS

1. The 20 confident public deny flags and the dropped alias leave the PUBLIC
   flags word, yet every internal writer (size-cap ladder, tune dial) and every
   test lever can still deny the mechanism. Who: callers (smaller contract,
   [IFACE-PUSH] headroom 5 -> 25 free bits with the tag, section 1.1);
   measurable: `lib/pcrec.h` defines 21 fewer option macros,
   `grep -c "PCREC_BIT(" lib/pcrec.h` drops 62 -> 41.
2. Zero change to any DEFAULT artifact. Who: bench, identity gate; measurable:
   the default-corpus byte sweep (`make test-codegen`, the identity gate) moves 0
   bytes, abi number unchanged.
3. The answer-identity sweep (`make test-axes`) keeps reaching every demoted
   axis with no hand list. Who: the maintainers; measurable: `run_axes.sh` arm
   count unchanged (it hard-fails on an axis with no spelling).
4. A mostly mechanical build: one enabling commit with a proving pair, then
   batches that are rename + re-spell.

Priority: 2 > 1 > 3 > 4. Non-goals: the 3 medium and 6 unsure flags (stay
public, D195); `PCREC_NO_LONG_LOOKAROUND_DFA` (bit 58, public by ruling D206);
renumbering surviving public bits (not needed); a pcrec_options field for the
internal word.

## 0. What the audit got wrong or left out (read first)

- NO abi bump is expected. The audit calls the `rx_info.flags` KEPT-set change
  "a stamp/abi event". It is not for any default artifact: `emit_info_def`
  (`src/gen/emit_dfa.c`, `const uint64_t kept` at `:3523`; `strategy_denials`
  just below, `.flags` printed at `:3533-3534`) masks every axis bit not in `kept`,
  so a default artifact's `.flags` never carries bits 12 or 50. Only an
  artifact built UNDER the denial (now harness-only) loses a bit from `.flags`.
  The spec hunk (tuning.md §2¶3, the KEPT sentence; match_api.md rx_info.flags)
  is owed; the abi number is not. The build lane PROVES it (goal 2) rather than
  assumes it; if the identity gate moves, stop and bump per D94.
- The fence: SUPERSEDED, see "Changes since rev 0" item 4 and R1. `tests/
  compound/run_lever_fence.sh` check (c) now scans only the public surface, so
  re-spelling the test files trips nothing. It still forbids the spelling in
  docs/guide, README*, examples, lib and unmarked docs/spec lines, so the spec
  hunks print a spelling only on a line carrying `harness-only`.
- COMPOUND PARTS: rev 0's finding is stale (item 5). Parts now receive the
  caller's harness record. The remaining gap is the EFFECTIVE word (ladder
  and dial writes), section 1.3 item 4. `pcrec_compile_part`
  (`compound.c:107`, the harness-less entry) passes a NULL record: its only
  callers are the unit drive; it is correct that no lever reaches it.
- pcrec-bench is a contract break, not a note (section 4).
- The sweep tool compares across revisions: `scripts/emit_sweep.py --extra`
  appends the arm to BOTH sides (its usage text, `:173-176`), and the old side
  has no `--harness=no-X`. See R4.

## 1. The internal deny word

### 1.1 Shape (recommended: tagged keys, a second word in `Ctx`)

Every consumer of a denial today is one of two shapes: `pcrec_opt_has(cx->opt,
KEY)` or `pcrec_flags_has(flags, KEY)` (52 + 25 call sites outside the
accessor block: `grep -rn 'pcrec_opt_has(' src cli | grep -v internal.h | wc -l`,
same for `pcrec_flags_has(`) or a table row with a `uint64_t deny` column
evaluated by a generic function against a flags word. The design keeps BOTH
shapes and keeps the keys as `uint64_t`:

- An INTERNAL KEY is `PCREC_XTAG | PCREC_BIT(n)` with `PCREC_XTAG = PCREC_BIT(63)`,
  n in 0..22, named `PCREC_X_NO_<NAME>`, defined in `src/core/internal.h` in a
  new block beside FLAG-ACCESS (NOT in `lib/pcrec.h`). Bit 63 of the public word
  is reserved for the tag forever (cost: one of the freed bits).
- The internal bits live in ONE new word `uint64_t xdeny`, in `Ctx`
  (`struct Ctx` at `src/core/internal.h:4622`, next to `const pcrec_options
  *opt` at `:5195`), and in `FitSel` (`compile.c:914`, the struct's `flags`
  field) for the ladder predicates. NOT in `pcrec_options` (public ABI; the
  harness precedent in `internal.h` "outside `pcrec_options` and outside the
  caller contract") and not a 128-bit word (every `uint64_t deny` column, every
  `%llu` print and `pcrec_axis_on` would change type for nothing). The
  FLAG-ACCESS comment (`internal.h:716-737`) already names this: "Two words, a
  bitset or a separate deny set is a change to this block (plus the key
  macros' encoding), not to the ~60 sites that ask".
- ONE primitive and ONE reader-facing accessor, in the FLAG-ACCESS block
  (`internal.h:738-755`), so `tests/core/flag_access_check.py` still exempts only
  that block:

      #define PCREC_XTAG PCREC_BIT(63)
      static inline bool pcrec_key_has(uint64_t flags, uint64_t xdeny, uint64_t key)
      { return (key & PCREC_XTAG) ? (xdeny & key & ~PCREC_XTAG) != 0
                                  : (flags & key) != 0; }
      static inline bool pcrec_cx_has(const Ctx *cx, uint64_t key)
      { return pcrec_key_has(cx->opt->flags, cx->xdeny, key); }

  `pcrec_cx_has` is the ONE accessor for denial readers and works for public and
  internal keys alike, so a flag that is later demoted or promoted changes its
  macro name only, never its call shape. A composite key mixing a tagged and an
  untagged bit is forbidden (a `_Static_assert` beside the existing one at
  `compile.c:117-124`, which already asserts every `axes.def` key is a single
  bit; the one existing composite that would mix is the FIT_TRACE mask,
  section 1.3 item 3).
- `flag_access_check.py` gains two rules: `pcrec_opt_has`/`pcrec_flags_has` on a
  `PCREC_X_` token is a finding (it would read the public word and answer "not
  denied", silently), and a raw `->xdeny` read outside the block is a finding.
  ALSO: its key population is parsed from `lib/pcrec.h`'s `PCREC_BIT(n)` with
  a floor `MIN_BITS = 50` (`flag_access_check.py:30,136`; the comment says
  55). After 21 macros leave the header the parse yields about 41: the floor
  must be lowered AND the key population must also read the `PCREC_X_` block
  of `internal.h`, or the check fails on its own floor (not in rev 0).
  Likewise `tests/axes/run_axes.sh`, `tests/axes/run_ksweep.sh` and `tests/
  registry/axes_registry_check.sh` derive from `PCREC_BIT(`
  (`grep -rln 'PCREC_BIT(' tests scripts --include=*.py --include=*.sh`).

Why tagged keys: `src/core/axes.def`, `axes_dump.c`'s `deny_cols`/`axis_macro_name`,
the `--list-axes` columns, `run_axes.sh`'s macro->spelling pairing, and
`facts.def`/`DfaCand`/`ctxnode.c`/`clskit.c` tables all carry a key as a
`uint64_t` token and stringify it with `#macro`. They keep working with a tagged
key; only the three evaluators that apply a key to a word change (1.2).

Rejected: (a) "park in place": keep the 20 bits at their old positions in the
working word and only stop accepting them from callers. Zero reader edits, but the
freed positions are not free (the working word still owns them), which falsifies
D195's "about 27 free"; it is the cheap fallback if the manager prefers D77
(build under measurement) to the headroom. (b) a second table column per row:
doubles every table. (c) `unsigned __int128` keys: a type change everywhere.

### 1.2 Writers and readers: touch points (all `src/`)

Evaluators that apply a key to a flags word, each takes `cx` (or gets `xdeny`):

| site | today | change |
|---|---|---|
| `src/gen/emit_dfa.c:6460` (the `DFA_SELECT` macro; its `dsr_->c.deny` walk) | `pcrec_flags_has((flags), dsr_->c.deny)` | `pcrec_key_has(flags, xdeny, ...)`: the macro gains an `xdeny` parameter; its callers pass `cx->xdeny` (`grep -n 'DFA_SELECT(' src/gen/emit_dfa.c`) |
| `src/gen/emit_dfa.c:12353` (candidate-table walk, `r->c.deny`) | `pcrec_flags_has(flags, r->c.deny)` | same |
| `src/gen/emit_dfa.c:15669` (rev-end-form rows, `r->deny`) | `pcrec_flags_has(cx->opt->flags, r->deny)` | `pcrec_cx_has(cx, r->deny)` |
| `src/parse/ctxnode.c:265` (`r->deny`; the row at `:177`) | `pcrec_opt_has(cx->opt, r->deny)` | `pcrec_cx_has` |
| `src/gen/clskit.c:726,809,890` and `:855-862` (`DENY_FLAG[]`, `pcrec_clskit_deny_of`), `:899-901` (`pcrec_clskit_tabdeny_of`); callers `emit_vm.c:1606,1674,1879`, `emit_dfa.c:14199` | `pcrec_clskit_deny_of(flags)` maps flags -> mask via `DENY_FLAG[]` | take `(flags, xdeny)`; its callers pass both |
| `src/gen/memfn_sites.c:42-62` (`deny_map[]`, `pcrec_memfn_denies`, callers `:223,:503`) | flag -> `MF_D_*` | key becomes `PCREC_X_NO_RUN_OVERLAP`; `pcrec_memfn_denies(flags, xdeny)`; the reverse `pcrec_memfn_deny_flags` (`axes_dump.c:710`) unchanged in shape. SERIALISES with [ARV-10-ONE-DENY] (the same map) |
| `src/facts/facts.c:176` (`pf_deny[]` at `:44`; rows `facts.def:47,50`) | `pcrec_flags_masked(cx->opt->flags, pf_deny[f])` | key-aware masked variant |
| `src/opt/possessify.c:2248-2249` | `fl`, two `pcrec_flags_has` | `pcrec_cx_has(cx, ...)` |
| `src/core/compile.c:90-93` (`pcrec_axis_on`) and `:100-107` (the `axes.def` loop) | `pcrec_axis_on(flags, deny, force)` | unchanged: no demoted key is read through it today (the callers are `memfn_targets.c:88`, `axes_dump.c:846`, `compile.c:2683`, all on public comments/SIMD keys; grep proves it at build time) |

Direct readers (`pcrec_opt_has(cx->opt, K)` -> `pcrec_cx_has(cx, X_K)`) are listed
per flag in section 3.

Other places `Ctx.opt` is assigned (the new word must not be lost or left
stale): `compile.c:2567` (the attempt, `cx.opt = &defo`) and `:3978` (the facts
view `hopt = defo`, a copy: `xdeny` stays on `cx`, so unaffected), `parse.c:2364`
(`cx->opt = &s->subopt`, a sub-parse's option copy: `xdeny` is attempt-constant
on `Ctx`, not swapped), `frame.c:149` (recovery restore), `internal.h:5325`
(`ParseSave` restore), `syntax_dump.c:874,1208,1705` (probe contexts: xdeny 0).
`grep -rn 'cx->opt = \|cx\.opt = ' src`.

### 1.3 Who sets the word, per attempt

The driver builds the word once per ATTEMPT beside `cx.opt = &defo`
(`src/core/compile.c:2567`; rev 0's second and third sites, the facts view and
a count-groups `Ctx`, no longer exist as separate assignments: `grep -n 'cx.opt
= ' src/core/compile.c` gives only `:2567` and `:3978`) from three sources,
OR-ed:

1. THE LEVER: `--harness=no-<axis>` sets a new `PcrecHarnessOptions.xdeny`
   member (`typedef struct {` at `internal.h:193`, `} PcrecHarnessOptions` at
   `:228`). The driver reads it through the emit input: `emit_in->harness ?
   emit_in->harness->xdeny : 0` (the `harness` member of `PcrecEmitIn` is at
   `internal.h:319`, struct ends `:369`). Reading `harness->xdeny` covers every
   CLI mode that already passes `.harness` (`cli/main.c:2542` file compiles,
   `:3102` listing modes, `:3680-3692` the `--pattern` compile) with no
   argument plumbing. NO new global in libpcrec.a (fence check (a): still
   exactly `pcrec_harness_compile`). `harness_any` (`cli/main.c:648`) is a
   whole-record `memcmp` against zero, so the new member joins the `.rxt`
   compile gate by existing. THE LEVER TABLE, not rev 0's assumption: the new
   member needs a row in `src/core/harness_levers.def` and the check
   (`harness_levers_check.py`) holds one row per member, one reader per row
   and one distinct spelling per row; twenty `no-<axis>` spellings are not
   twenty members. Q1 decides the row class.
2. THE DIAL: `TUNE_TABLE` (`src/core/tune.c:75-`) column `deny_flags`
   (`internal.h:8748`, `PcrecTuneRow`) holds only `PCREC_NO_PREMUL_TABLE` (row
   -2, `tune.c:81`). After the flag demotes every public cell is 0, so retype
   the column as the internal word (`xdeny`) and rename `pcrec_tune_deny_flags`
   (`tune.c:266`, `internal.h:8781`, applied at `compile.c:2220`) to
   `pcrec_tune_xdeny`. OR-ed, never assigned (the spec sentence "a caller who
   typed -fno-premul-table at +1 keeps their denial" becomes "a lever").
3. THE LADDER: `FitSets` (`compile.c:964-976`, field `flags_or` at `:971`)
   gains a LAST field `xflags_or`; the two rows that write internal keys carry
   it (the rows now write it as a positional cell of `.sets`): `drop-premul`
   (`compile.c:1502-1504`, `PCREC_NO_PREMUL_TABLE`) and `drop-islands`
   (`compile.c:1559-1560`, `PCREC_NO_ALT_ISLAND`). `drop-landmark-walk`
   (`:1481`, bit 57) and `drop-prefilter` (`:1537`, bit 8) stay public KEEP
   flags and keep `flags_or`. The apply site `compile.c:2912` (`defo.flags |=
   w->flags_or`) gains `xdeny |= w->xflags_or`. `FitSel` (`compile.c:914`,
   built at `:2780`: `const FitSel fs = { .cx = &cx, .flags = defo.flags, ...`)
   gains `.xdeny`; predicates `fit_premul_applies` (`:1223-1227`) and
   `fit_islands_applies` (`:1158`) read it through `pcrec_key_has`. The
   FIT_TRACE mask (`compile.c:2108-2112`, `PCREC_NO_PREMUL_TABLE |
   PCREC_NO_PREFILTER`) splits into two masked terms (a composite of a tagged
   and an untagged bit is forbidden).
4. COMPOUND PARTS (revised): the lever half rides the harness record
   (`part_compile`, `compound.c:62-82`, `.harness = harness`, handed
   `w->cx->emit_in->harness` at `:208`). The LADDER and DIAL half does not:
   `part_compile` takes `w->cx->opt` as its parent and copies only
   `parent->flags`, and the effective `xdeny` lives on `Ctx`, not on `opt`. So
   `part_compile` still needs the parent's EFFECTIVE `xdeny` handed in and
   OR-ed into the part's emit input (a new `.xdeny` on `PcrecEmitIn`, or the
   walk builds a part-local harness copy with the OR). `walk_arms` has its own
   bypass (the `restore` lever; do not copy it). Without this a size-cap rung
   that dropped premul or islands on the shell would not reach its parts (the
   silent-no-op shape in `docs/dev/learnings.md` §3). Note the ladder and dial
   today reach the part for free because they write `defo.flags` which is
   `cx->opt`.

Sequencing hazard (audit section 6, confirmed): the word must exist and be
witnessed BEFORE any demotion lands, or the ladder and the dial stop denying.

### 1.4 Stamps, rx_info, listings

- Stamps (`<PREFIX>_VM_STRATS`, `RX_DFA_*`, ...) record EFFECT, not the flag word;
  none reads the deny word. The only emitter of option bits is `emit_info_def`
  (`emit_dfa.c:~3480-3535`; `grep -n 'strategy_denials' src/gen/emit_dfa.c`).
- `rx_info.flags`: delete `PCREC_NO_ATOMIC_DISCHARGE` and `PCREC_NO_POSS_CTX_FOLLOW`
  from `kept` (`emit_dfa.c:3523-3526`; `PCREC_NO_SPLICE_CALLS` stays KEPT).
  `axis_bits` ORs the tagged keys too (the X-macro includes the rows); filter
  `& ~PCREC_XTAG` there so the intent is explicit. Decision R3: drop
  (recommended, nothing public can set them) or add a harness-only stamp
  (rejected: a new emitted line is an abi event for a thing nobody reads).
- `--list-axes` (`src/dump/axes_dump.c`): `deny_cols` (`:257-271`) prints
  `deny_macro` from `#macro` (works) and `deny_bit` from the bit index
  (`bit_of`; it loops all 64 bits, so a tagged key prints two numbers, 63 and
  n): print `x<n>` instead, n = ctz of the key without the tag; ~5 lines. The
  `cli_flag` column carries the harness spelling for these rows (no schema
  change: `--engine=` already lives in that column).
- `--emit-facts` `deny:%s` (`src/dump/facts_dump.c:67-104`, `fd_deny_flag`)
  prints the key name: prints `PCREC_X_NO_VM_ANCHOR_BOUND` etc. (wording only; D26).

## 2. The CLI and the registry

- `cli_axis_apply` (`cli/main.c:1171-1182`) is one X-macro loop over
  `axes.def`, called from `:1503`. For a row whose `dm` is tagged, the shipped
  build must NOT accept `-fno-X` (it has no `df` once the row is re-spelled);
  under `-DPCREC_HARNESS` the lever path accepts `df` = `--harness=no-<axis>`
  and does `st->harness.xdeny |= dm & ~PCREC_XTAG`. The harness arm is
  `cli/main.c:1643-1648` (`harness_lever_arg`, `:704`); the axis loop either
  gets the harness pointer or its own fallback after `harness_lever_arg`
  returns -1 (this is where Q1's row class lands). One loop, no 21 `strcmp`
  arms ("add an axis by adding the row", `cli/CLAUDE.md:12`). An unknown
  `-fno-possessify` on the shipped binary falls through to the existing
  unknown-option diagnostic (D26: no new wording). The retired alias accept
  `:1180` leaves with the drop.
- Spelling rule: `--harness=no-<flag minus "-fno-">`: `no-possessify`,
  `no-revdet`, `no-counter`, `no-length-prune`, `no-atomic-discharge`,
  `no-premul-table`, `no-anchored-dfa`, `no-start-pinned`, `no-alt-island`,
  `no-cls-fold`, `no-vm-anchor-bound`, `no-end-window`, `no-ctx-node`,
  `no-view-edge`, `no-run-overlap`, `no-poss-ctx-follow`, `no-poss-bref-first`,
  `no-start-width`, `no-start-landing`, `no-rev-end-onewalk`. No collision with
  today's lever spellings (`harness_levers.def`: `no-compound`, `arm-reach`,
  `kit-proof`, `run-tie-left`, `no-min-width`, `mfind`, and the valued
  `measures=`, `span-head=`, `restore=`; the exact-`strcmp` bit rows and the
  prefix rule of check clause (3)).
- `src/core/axes.def`: each demoted row keeps its place (46 rows at HEAD,
  `grep -c '^PCREC_AXIS(' src/core/axes.def`; rev 0: 45, the new row is bit
  58) and changes only the two tokens, e.g. the row at `:94`:
  `PCREC_AXIS(PCREC_X_NO_POSSESSIFY, "--harness=no-possessify", 0, "", DEFAULT_ON)`.
  The header comment at the top of the file (the "lib/pcrec.h is the only home of
  bit VALUES" paragraph) gains one sentence naming `internal.h` for internal keys.
  Keeping the rows is what keeps `run_axes.sh` complete for free (3 below).
  The `:228` comment about bit 45 leaves with the drop.
- `tests/axes/run_axes.sh`: the pairing awk (`:337-352`) skips a `cli_flag`
  that starts with `--` (`f[1] !~ /^--/`, written for `--engine=`); the
  `--harness=` rows need their own branch: collect them into a second map and
  run those arms with `build/pcrec-harness`. Its `bit_macro` derivation
  (`:256-268`) reads `lib/pcrec.h`; the demoted macros vanish from the header,
  so the "every derived bit macro has a spelling" guard (`:366-372`) would
  stop covering them. Re-aim it to ALSO derive the internal keys from
  `internal.h` (grep `PCREC_X_`), keeping the hard-fail on zero (learnings §3).
  The `tuning.md` §2 "(bit N)" cross-check (`:378-393`: `doc_bits` vs
  `reg_bits`) must compare the same union.
- `tests/registry/axes_registry_check.sh`: `check_cli_flag_accepted` (`:306`,
  called `:344`, `:364`) drives the parser live; run it for `--harness=` rows
  against `build/pcrec-harness` and assert the SHIPPED binary REJECTS each old
  `-fno-X` (new control: a demotion that left the public spelling alive passes
  everything else). The fence's own comment says this registry check is what
  "refuses the lever on build/pcrec" for `harness-only` spec lines.
- `tests/ci/cloud_axes_shards.tsv`, `tests/ci/measured_axes.tsv`,
  `tests/ci/cloud_units_plan.py`, `tests/ci/fixtures/run_s8.green.txt` (all
  four exist at HEAD): keyed by flag spelling; re-key (mechanical).
- `Makefile:153`: `make` (the default target `all`) already builds
  `build/pcrec-harness` (rule at `:439`), so `make test` needs no new
  dependency. Every re-spelled driver must resolve the harness binary the way
  `tests/axes/run_axes.sh` does.

## 3. Per flag (bit, macro, readers, tests, spec, bench)

"Direct" = `pcrec_opt_has(...)` single call sites to rewrite as `pcrec_cx_has(cx,
PCREC_X_...)`; "table" = reaches through an evaluator of section 1.2. Tests =
files under tests/ naming `-fno-<flag>`, by top-level directory with counts
(command: `git grep -lE -e '-fno-<flag>([^a-z-]|$)' -- tests`; the full-tree
union is 131 files, 7 of them `.rxt` COMMENTS). Mech = `tests/mech/sabotages/S*`
that name the spelling or the macro (re-aim, do not delete). Bench = pcrec-bench
code (not prose reports) naming it (section 4). All have an `axes.def` row and a
`src/dump/axes_dump.c` stamp-site mention (omitted below unless the line
matters). Spec = `docs/spec/tuning.md` section (heading carries "(bit N)", see
R2) plus other spec files.

| bit | flag | readers | tests / mech / pins | spec | bench (selfcheck lines; other) |
|---|---|---|---|---|---|
| 4 | possessify | direct `emit_vm.c:10031`, `select_engine.c:711` | tests 17: possessify(4) mech(4) codegen(2) ci(2) vm recursion prefilter axes atomic_groups; Makefile, docs/testing.md; S92 S98 S217 | §2.1; ir_listing §3 (`possessify` row), match_api (`RX_VM_STRATS`), limits §7¶4 | list_axes.tsv only |
| 5 | revdet | direct `select_engine.c:733` | tests 15: rungselect(3) codegen(2) ci(2) vm registry prefilter possessify mech lib counterk axes; Makefile | §2.2 | list_axes.tsv only |
| 6 | counter | direct `emit_vm.c:2492,3230,6853` | tests 18: counterk(5) codegen(2) ci(2) vm registry prefilter mech lib harness axes; Makefile | §2.3 (replication cap refusal is a documented give-up the sweep classifies) | list_axes.tsv only |
| 7 | length-prune | direct `emit_vm.c:10692` | tests 17: mrl(4) mech(2) ci(2) bench(2) atomic_groups(2) prefilter litscan lib base axes; `emit_sweep.py` DIFFER_PINS 4 cells (`:512-513`, `:565-566`); Makefile; S59 | §2.4; match_api (`prune ceiling` "none"), ir_listing §3.1.2 | list_axes.tsv only |
| 12 | atomic-discharge | direct `atomic.c:550`; KEPT mask `emit_dfa.c:3523` | tests 4: ci(2) codegen atomic_groups | §2.8 + §2¶3 (KEPT set); cli.md 1.18 (generic) | list_axes.tsv only |
| 15 | premul-table | LADDER `compile.c:1227,1504,2112`; DIAL `tune.c:81`, `internal.h:8748`; table `emit_dfa.c:6785` | tests 19: mech(7) codegen(4) lookaround(2) ci(2) uprops size resource axes; S249 S250 S251 S252 S634 S4172 S4230 S4231 S4251; the tune-dial and ladder drivers | §2.13, §5.4 table row; limits §8 ladder row | selfcheck 3; bench/altwide/NOTES.md |
| 17 | anchored-dfa | direct `compile.c:397`; table `emit_dfa.c:12166` (route list) | tests 28: mech(6) codegen(5) revend(3) landwalk(3) endmark(3) ci(2) assertions(2) anchored(2) axes; S190 S439 S741 S888 S890 S1073 S1824 | §2.15; match_api (anchored `_match`) | selfcheck 1; adapter.py |
| 22 | start-pinned | table `emit_dfa.c:12105` | tests 10: codegen(5) ci(2) resource registry mech; DIFFER_PINS 4 cells (`:494-495`, `:547-548`); `emit_sweep.py`; S221 | §2.19 | `DENY_FLAGS` "nopin"; selfcheck 7; report.py, test_report.py |
| 23 | alt-island | LADDER `compile.c:1560`; direct `emit_vm.c:4436` | tests 11: mech(3) island(3) codegen(3) registry ci; Makefile; S1880 S1881 S1894 | §2.20; limits §8 rung 6, §8.5¶1b | `configs.toml:661` (pinned testee flags, `:647` hint), `DENY_FLAGS` "noisland", selfcheck 17; driver.c, shim.c, gen_patterns.py, report.py, interpret.py |
| 24 | cls-fold | table `clskit.c:855` (`DENY_FLAG[]`) | tests 7: codegen(4) ci(2) registry | tuning.md §2.22; match_api (`"fold"` stamp) | `configs.toml:726,732` (hint `:709`), `DENY_FLAGS` "noclsfold", selfcheck 6; driver.c, shim.c, report.py |
| 28 | vm-anchor-bound | table `emit_dfa.c:12074,12080`; fact `facts.def:47` | tests 5: codegen(3) mech ci; DIFFER_PINS 4 cells (`:500-501`, `:553-554`); S295 | §2.25; match_api (`"unanchored"`), registry | selfcheck 3 |
| 29 | end-window | table `emit_dfa.c:11776`; fact `facts.def:50` | tests 7: ci(3) mech(2) codegen(2); scripts/tests; DIFFER_PINS 4 cells (`:502-503`, `:555-556`) + `ASSERT_ZERO` (`emit_sweep.py:645`); S295 S551 | §2.26; match_api (end window), registry | selfcheck 3; adapter.py |
| 35 | ctx-node | table `ctxnode.c:177,265` | tests 16: ucp(3) mech(3) codegen(3) registry(2) ci(2) lookaround core axes; S342 S4423 | §2.32; cli.md | `DENY_FLAGS` "noctxnode", selfcheck 10; shim.c |
| 42 | view-edge | direct `scanedge.c:666` | tests 5: ci(2) registry codegen assertions | §2.37 | `DENY_FLAGS` "noviewedge", selfcheck 1 |
| 43 | run-overlap | table `memfn_sites.c:42` | tests 11: codegen(4) mech(3) memfn(2) registry ci; S267 S570 S571 | §2.38; match_api (`RX_RUN_WORDS`) | `DENY_FLAGS` "norunoverlap", selfcheck 2; shim.c |
| 50 | poss-ctx-follow | direct `possessify.c:2248`; KEPT mask `emit_dfa.c:3524` | tests 7: possessify(3) codegen(2) ci(2) (`run_recursion_identity.sh`) | §2.44; §2¶3 | `DENY_FLAGS` "nopossctxfollow", selfcheck 6; catalogue/rules.toml, shim.c |
| 51 | poss-bref-first | direct `possessify.c:2249` | tests 9: possessify(3) codegen(2) ci(2) registry reject(1: the reject table names it) | §2.45 | `DENY_FLAGS` "nopossbreffirst", selfcheck 2; catalogue/rules.toml, shim.c |
| 53 | start-width | table `emit_dfa.c:12112` | tests 12: codegen(5) ci(3) mech(2) axes(2) (`start_landing_movers.tsv`); S220 S227 | §2.47 | `DENY_FLAGS` "nostartwidth", selfcheck 10 |
| 54 | start-landing | table `emit_dfa.c:12118` | tests 18: codegen(8) ci(3) mech(2) axes(2) uprops resource prefilter; S220 S252 | §2.48 | `DENY_FLAGS` "nostartlanding", selfcheck 10 |
| 56 | rev-end-onewalk | direct `emit_dfa.c:15615`; table `:15634-15638` | tests 8: endmark(3) codegen(2) mech ci; S772 S888 | §2.50; limits §8 row 0a | `DENY_FLAGS` "norevendonewalk", selfcheck 5 |
| DROP 45 | req-set-lead (alias) | `cli/main.c:1180` accept; `compile.c:2262-2283` strip+rewrite (the alias comment starts `:2262`); `lib/pcrec.h:1108` macro; `axes.def:228` comment; `memfn/src/options.def:68-69,78` comments | tests 9: mech(3) codegen(3) axes(2) memfn(1); `emit_sweep.py:588` comment; S462 S596 S1110 | §2.40 + registry.md (`pres-set-lead` row) | `DENY_FLAGS` "noreqsetlead", selfcheck 3 |

Totals (`git grep -lE -e '-fno-(<the 21>)([^a-z-]|$)' -- tests | wc -l` = 131
files under tests/, 7 of them `.rxt` comment lines; outside tests/: Makefile,
docs/testing.md (20 mentions), `scripts/emit_sweep.py`,
`scripts/tests/emit_sweep.py.test`). Spec mentions outside tuning.md (107):
`git grep -c` over docs/spec gives cli.md 1, ir_listing.md 2, limits.md 4,
match_api.md 8, pattern_language.md 1 (§4.5¶1, not in rev 0), registry.md 2,
CLAUDE.md 1 (its table-row note); also `docs/guide/tuning-and-limits.md` (one mention)
(NOT in rev 0: the guide names `-fno-possessify` as an example of a public
flag; the build lane must re-word it) and `cli/CLAUDE.md:12,18`, `lib/CLAUDE.md:12-13`.

Bit 55: no macro, no reader (verified: `git grep -n 'bit 55\|PCREC_BIT(55)\|kit-size-drop'
-- lib src cli docs/spec` finds only `lib/pcrec.h:1207`'s comment sentence).
Release = delete that comment sentence and the audit table row; nothing else.
`memfn/` is read-only for this lane; `memfn/docs/responses.md` records the rung
as dead (rev 0 cited `:2871`; re-grep `kit-size-drop`).

Per-flag extras (from the audit, confirmed):
- 15, 23: the only two flags the ladder/dial write (section 1.3); they are the
  proving pair for the enabling commit.
- 12, 50: the KEPT mask (1.4). `--engine=dfa` plus the denial must still REFUSE
  (tuning §2.8¶2, §2.44¶2): keep those refusal tests, now through the lever.
- 29: spec §2.26 names a wrong-answer risk. The denial is today the only
  field-usable bisect for a suspected end-window miscompile. Demoting removes it
  from the shipped CLI (`build/pcrec-harness` is built by `make`; there is no
  install target, `grep -n 'install' Makefile`). That is the rule's intended
  consequence (wrongness risk gets a test lever), noted so Frank's go is informed.
- 17 and 15: the audit's section 3 flags these as the strongest size knobs; D195
  chose demote. They remain reachable by `--tune=-2` (15) and the size cap ladder.
- 28/29 appear as `facts.def` deny columns: the fact is stored empty under the
  deny; the evaluator is `facts.c:176`, row 1.2.

## 4. pcrec-bench: a contract break (STOP RULE case)

Re-checked read-only at pcrec-bench 98d87a23. The audit (section 3) found 2
pinned configs (cls-fold, alt-island). Reading pcrec-bench code shows more, and
they are code, not prose:

- `testees/pcrec/adapter.py:3497` `DENY_FLAGS` (tuple through `:3935`) is a
  closed tuple of (flag, word, why). 12 of the 21 are in it (22, 23, 24, 35,
  42, 43, 45, 50, 51, 53, 54, 56; the same 12 as rev 0). The word joins the
  DERIVED `testee_id` (`effective_denies`, `:3938`): the spelling is part of a
  testee's IDENTITY. Re-spelling to `--harness=no-X` without a stable word
  mapping would change stored ids.
- NEW SINCE REV 0, the harness binary has a bench precedent: `COMPILER_BINARIES
  = ("pcrec", "pcrec-harness")` (`adapter.py:4169`), `compiler =
  "pcrec-harness"` per config, which REQUIRES EXACTLY ONE `--harness=WORD` and
  composes the token `harness-<WORD>` LAST in `config_extra` (b154prep report
  section 2); `HARNESS_LEVER_PINS` (`:4175`) gates a config to the pins whose
  build has its lever (b159win: the `product` lever was RETIRED by U3 step 4,
  9d90cb691). That is the "spelling and binary by pin" mechanism rev 0 said the
  bench would need; what it lacks: one-lever-only (a testee denying two
  mechanisms, e.g. `-fno-start-pinned` with `-fno-anchored-dfa`, cannot be
  expressed) and the stable-word mapping for ids.
- `tools/selfcheck.py` (the bench's gate) names the 21 spellings on 81 lines
  (`git grep -nE -e '<the 20+1 spellings>' -- tools/selfcheck.py | wc -l`; rev 0
  said about 25): the heaviest are alt-island 17, ctx-node 10, start-width 10,
  start-landing 10, start-pinned 7, cls-fold 6, poss-ctx-follow 6,
  rev-end-onewalk 5.
- `testees/pcrec/configs.toml`: `:661` (`-fno-alt-island`), `:726,:732`
  (`-fno-cls-fold`), plus `$PCREC_LOCAL_FLAGS` hints at `:647,:709`.
  Other code naming them: `testees/pcrec/driver.c`, `shim.c`,
  `pcrecbench/report.py`, `interpret.py`, `tests/test_report.py`,
  `bench/capability/gen_patterns.py:492`, `catalogue/rules.toml:101-102`
  (comments); `scripts/` and `pin.sh` name none.
- `testees/pcrec/list_axes.tsv` is `--list-axes` archived VERBATIM per pin, with
  the [B18] gate comparing; the `cli_flag` and `deny_bit` cells of 19 rows
  change at the first pin after the demotion (33 lines of the 450-line archive
  match a demoted spelling; the count is lines, `grep -cE`).
- `pin.sh` runs plain `make` (so `build/pcrec-harness` exists at new pins), and
  the adapter now has a path to it (above). `scripts/findings_tiers.sh` and
  `docs/dev/measurements/probe_engabs_longsubject_match.py:292` pass
  `PCREC_LOCAL_FLAGS="-fno-anchored-dfa"` to `build/pcrec`: scratch-tier
  readers of a demoted spelling (historical probe; the script is bench-owned).
- OLD PINS ARE UNAFFECTED: a pin built before the demotion keeps `-fno-X`. The
  adapter must pick the spelling and the binary by pin (an abi or commit
  threshold the bench owns). That is the bench's change, not ours.
- NO bench inbox item for [FLAG-DEMOTE] exists yet (`git grep -in
  'FLAG-DEMOTE' -- docs/dev/inbox_from_pcrec.md docs/dev/outbox_to_pcrec.md`
  finds nothing). Rev 0's draft I-nn (below) is still the item to send; the
  manager numbers it.

Draft inbox item (the manager sends it; one-file `[inbox]` commit):

> I-nn (pcrec to bench): [FLAG-DEMOTE] (D195, Frank 2026-11-12). From pin P
> (the first main commit after the demotion lands; we will tell you the sha),
> 20 deny flags stop being public options and become test-only levers on a SECOND
> binary, `build/pcrec-harness` (already built by `make`, same libpcrec, same
> generated code; your adapter's `compiler = "pcrec-harness"` already reaches
> it). Old spelling -> new: `-fno-X` -> `--harness=no-X` for X in
> possessify, revdet, counter, length-prune, atomic-discharge, premul-table,
> anchored-dfa, start-pinned, alt-island, cls-fold, vm-anchor-bound, end-window,
> ctx-node, view-edge, run-overlap, poss-ctx-follow, poss-bref-first, start-width,
> start-landing, rev-end-onewalk. `-fno-req-set-lead` is removed (use
> `--memfn=no-pres-set-lead`). Pins before P are unchanged. Default artifacts are
> byte-identical across P (we check this), no abi change expected. What this
> breaks on your side: `adapter.py` DENY_FLAGS entries for 12 of these, their
> derived testee_id words (keep the WORDS stable, change the spelling per pin),
> the one-`--harness=`-per-testee rule where a testee denies two, `configs.toml`
> `:661,:726,:732`, about 81 selfcheck.py lines, and the `list_axes.tsv` archive
> at the first new pin. Please reply either way: when you can take the adapter
> change and whether you want the new binary path exposed as a field in
> pin.sh's output.

## 5. Rulings needed before the build go

Status of R1-R5 at HEAD (accepted by the manager 2026-11-12 as recommended; this
column re-checks each against today's code, the verdict also in the report):

| id | question | recommendation | at 85e96ba59 |
|---|---|---|---|
| R1 | The lever fence (`run_lever_fence.sh` check c) forbids `--harness=` in tests/, scripts/, cli/ outside an allowlist and in docs/spec. | Split by FAMILY: keep (a) and (b) as they are; in (c) allow `--harness=no-<axis>` for axes.def-derived spellings in tests/, scripts/, cli/ (not docs/spec, docs/guide, README, examples, lib). The spec says "a test-only lever" and points at `cli/CLAUDE.md`. Sabotage row: plant a `--harness=no-` mention in docs/spec, must fail. | MOOT, SATISFIED BY TODAY'S FENCE: tests/, scripts/, src/, cli/, memfn/ are out of scope with no allowlist, so no fence edit is needed; the planted-spec control already exists (`run_lever_fence.sh` `(c) control: a planted unmarked spec mention is seen`, and the tests/ mention control). The accepted intent holds; its mechanism is obsolete. Spec hunks print a spelling only on a `harness-only` line (none exists in docs/spec today: `git grep -c harness-only -- docs/spec` is empty). Manager to confirm: Q2. |
| R2 | tuning.md §2 headings carry "(bit N)" and `run_axes.sh` cross-checks them against the header. | Demoted headings read "(internal key X-n)"; the check compares the union of header bits and `internal.h` keys. | HOLDS: `run_axes.sh:382-385` still compares `doc_bits` with `reg_bits`; 20 headings carry "(bit N)" (list in section 3, `grep -n '(bit [0-9]*)' docs/spec/tuning.md`). New heading §2.57 (bit 58) stays public. |
| R3 | `rx_info.flags` for 12 and 50 | Drop from `kept`; spec hunk only; no new stamp. | HOLDS: `kept` at `emit_dfa.c:3523-3526` still names 12 and 50 (and 13, 25, 40, 39). |
| R4 | `emit_sweep.py --extra` goes to BOTH sides; a ref older than the demotion lacks `--harness=no-X`. | Resolve the spelling per side from that side's own `--list-axes` (the `cli_flag` column) or run demoted arms only on the working side; 16 DIFFER_PINS cells (length-prune, start-pinned, vm-anchor-bound, end-window x byte/utf8 x c-default/c-vm) re-spelled. | HOLDS: usage text `emit_sweep.py:173-176`; 16 cells re-counted at `:494-495,:500-503,:512-513` (byte) and `:547-548,:553-556,:565-566` (utf8); `ASSERT_ZERO` `:645`. The `cli_flag` column exists on both sides. |
| R5 | Old callers setting a freed bit (4, 5, ...) are silently ignored (there is no unknown-bit refusal in `compile_driver`; grep finds none). | Leave it: pre-1.0, the macro is gone so source callers fail to compile. Reserve the freed positions in `lib/pcrec.h` with one comment block so none is reassigned in the same release. | HOLDS: `grep -nE 'unknown (option|flag)|PCREC_FLAGS_(ALL|KNOWN|VALID)' src/core/compile.c lib/pcrec.h src/core/internal.h` finds no unknown-bit refusal. |

## 6. Order of work (commits for the build lane)

Each commit leaves `make strict` clean and the default-corpus byte sweep at 0
movers; validation per RUNS.md (background, queue). `make test` at the end of
each batch; `REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh` at C1.
Plus, every commit under `src/`/`cli/`/`lib/`: `python3
scripts/m6read_check_sab_anchors.py` (BOILERPLATE).

- C0 spec and decisions: docs/dev decisions D195 addendum for R2-R5 (R1 needs
  no fence edit; Q2). No src. Owner note: coordinate with [ARV-10-ONE-DENY]
  (touches `deny_map`) and [FLIP-LOSSES] before C5.
- C1 THE INTERNAL WORD + THE PROVING PAIR (premul 15, alt-island 23), one commit:
  `PCREC_XTAG`, `pcrec_key_has`, `pcrec_cx_has`, `Ctx.xdeny`, `PcrecEmitIn`
  carry, `PcrecHarnessOptions.xdeny` + its `harness_levers.def` row class (Q1)
  and `harness_levers_check.py` extension, the driver's per-attempt assembly,
  the compound EFFECTIVE-word carry (1.3 item 4), `FitSets.xflags_or`/
  `FitSel.xdeny`, the dial column, the CLI loop, axes_dump `x<n>`,
  `flag_access_check.py` rules AND its `MIN_BITS` floor, run_axes/registry
  re-aim, and the two flags' macros moved out of `lib/pcrec.h`. Sabotage rows
  (each needs a witness that REACHES its site, [MECH-REACH]): ladder
  `xflags_or` write blanked; dial `xdeny` cell blanked; part drops the carried
  effective word; an evaluator reading the public word only; `pcrec_opt_has` on
  an X key (the checker). Re-aim S249-S252, S634, S4172, S4230, S4231, S4251,
  S1880/S1881/S1894 and the dial/ladder drivers (`run_tune_dial`,
  `run_premul_table`).
- C2 batch A, direct single-reader VM/opt: 5, 6, 7, 42 (+ S59, mrl/counterk
  drivers, DIFFER_PINS length-prune cells).
- C3 batch B, possessify/atomic: 4, 12, 50, 51 and the KEPT-set change (R3);
  `run_recursion_identity.sh`, atomic diff, reject table.
- C4 batch C, DFA candidate tables: 17, 22, 53, 54, 56, 28, 29 (+ facts rows);
  `start_landing_movers.tsv`, DIFFER_PINS start/vm-anchor/end-window cells
  (R4), `ASSERT_ZERO`, S190 S220-S227 S295 S439 S551 S741 S772 S888 S890 S1073
  S1824 (see section 3).
- C5 batch D, tables outside DFA: 24 (clskit), 35 (ctxnode), 43 (memfn deny_map;
  also S267 S570 S571).
- C6 the drop and the release: 45 (alias, bit, `cli/main.c:1180`,
  `compile.c:2262-2283`, kit comment, §2.40, registry.md) and bit 55's comment;
  `lib/pcrec.h` freed-position block (R5); `lib/CLAUDE.md:12-13`;
  `cli/CLAUDE.md:12,18`; `docs/testing.md` (20 mentions); `docs/guide/
  tuning-and-limits.md`.
- Last: spec sweep and a grep gate: `grep -rn "PCREC_NO_<20 names>" lib/ docs/spec
  README.md docs/guide` empty. Then the manager sends the bench item (section 4).

Spec hunks (D80), one per batch not one at the end: `tuning.md` §2.N for each
flag, §2¶3 (KEPT), §2¶4 table (bit column), §4 `pcrec_options` mirror, §5.4 row
(premul); `cli.md` §1.18; `match_api.md` and `ir_listing.md` prose that spells
`-fno-possessify`, `-fno-anchored-dfa`, `-fno-end-window`, `-fno-length-prune`,
`-fno-vm-anchor-bound`, `-fno-run-overlap`; `pattern_language.md` §4.5¶1;
`limits.md` §7¶4, §8 rungs 0a and 6 and §8.5¶1b; `registry.md` (deny_bit `x<n>`
rule, `cli_flag` may carry a lever). Prose in spec prints a harness spelling
only on a line carrying `harness-only` (the fence's rule), else says "a
test-only lever".

## 7. The three standing questions

1. Measurement regime: RELEVANT only as the claim "no default artifact moves".
   That is a byte comparison, regime-free (identical gcc, identical corpus,
   before/after the same commit pair); no timing is read or produced. No speed
   number in this note is new; the audit's figures are quoted there.
2. Independent control: the control for "the lever denies what the flag denied" is
   the answer-identity sweep plus the stamp that each deny moves (`DIFFER_PINS`
   floors, form census), which read the ARTIFACT, not the flag word, so they do
   not share a source with the word they exercise. The control for the new word
   itself is the five sabotage rows in C1; their witnesses must reach the site
   (`REACH_ONLY=1`). The coverage population is counted by `run_axes.sh`'s
   hard-fail on an axis without a spelling (K35); `flag_access_check.py`'s own
   population floor (`MIN_BITS`) is the second population that moves.
3. What moves when data is regenerated: `--list-axes` output (20 rows' `deny_bit`
   and `cli_flag` cells; `tests/registry` pins, `tests/ci/*axes*.tsv`), the
   bench's `list_axes.tsv` archive, `DIFFER_PINS` spellings, the tuning.md §2¶4
   table. No emitted byte, no stamp value, no abi number.

## Open questions (rev 1)

- Q1 LEVER ROW CLASS. `harness_levers.def` is one row per struct member with a
  distinct spelling, and its check rejects a member without a row and a VALUE
  row whose spelling lacks the trailing `=`. The 20 `no-<axis>` spellings
  derive from `axes.def`, so 20 BIT rows (20 struct members) would duplicate
  the registry. Recommendation: ONE member `xdeny`, ONE new row KIND `AXIS`
  (spelling prefix `no-`, resolved against `axes.def`'s tagged rows by an
  X-macro loop in `harness_lever_arg`), and `harness_levers_check.py` taught
  that kind (member read through a harness pointer, spellings distinct from
  every other row's). Alternative: a VALUE row `"deny="` taking `+`-joined
  names (as `restore=`), which costs no check change but breaks the
  `--harness=no-<axis>` spelling rev 0 and the bench message use.
- Q2 R1 reframed: the accepted fence edit is not needed. Confirm R1 is
  discharged by today's fence and that spec lines may carry `harness-only`
  spellings, or keep spec prose spelling-free.
- Q3 UNCLASSED DENY: `PCREC_NO_LONG_LOOKAROUND_DFA` (bit 58, `-fno-long-
  lookaround-dfa`, D206, 2026-12-08) was added after the audit and is not in
  `docs/dev/flag_audit_2026-11-12.md`. It is PUBLIC by ruling and is neither
  in the 20 nor to be demoted here. Its guideline fit (can it be slower?) was
  not audited; the manager should confirm no addendum to D195 is wanted.
- Q4 Bench adapter one-lever-per-testee rule (section 4): a testee denying two
  demoted mechanisms cannot be expressed; bench-owned, but it shapes the inbox
  item.
- Q5 "S1" in the plan row and D195 ("after S1 and K38-2") resolves to nothing
  by `scripts/entry S1`; K38-2 landed 2026-11-12 (dabbff190); a journal entry
  "S1 complete" is 2026-11-13 (85e1dd0ca). Confirm that is the S1 meant.
- Q6 Serialisation with [ARV-10-ONE-DENY] (the kit's one-deny seam, same
  `deny_map` and `MF_D_*` bit) and the [FLIP-LOSSES] note ("a mechanism still
  slower after the discussion waits for [FLAG-DEMOTE] first"): confirm the
  order before C5.
- Q7 Rev 0's "22 fewer option macros" is 21; the "[IFACE-PUSH] about 27 free"
  is 25 with the tag (26 with bit 55 released). The plan row and D195's
  "about 27" are unchanged text; no action unless the manager wants them
  re-stated.

## Manager's rulings on rev 1 (2026-12-15, session 159)

- Q1: ONE harness member `xdeny` and ONE new lever row KIND `AXIS` (spelling `no-<axis>`, resolved against `axes.def`'s tagged rows), `harness_levers_check.py` taught the kind. Reason: the spellings already have one source (`axes.def`); 20 BIT rows would be a second. The `deny=` VALUE alternative is declined (it breaks the `--harness=no-<axis>` spelling the bench message uses).
- Q2: R1 is discharged by today's fence (it no longer scans tests/). Spec prose stays SPELLING-FREE for harness levers: the spec names the internal key and says "a test-only lever", never `--harness=` text.
- Q3: `-fno-long-lookaround-dfa` (bit 58) stays PUBLIC: the flip it denies is slower on named cells (D206 add. 5), so it meets "public only if it can be slower" (memory pcrec-flag-follows-caller-effect). No D195 addendum.
- Q4: bench-owned. The build lane greps the bench configs (read-only) for any testee that denies two demoted mechanisms; the inbox item states the one-lever-per-testee limit and the count found.
- Q5: S1 is the set closed 2026-11-13 (85e1dd0ca); K38-2 landed dabbff190. Both prerequisites are met.
- Q6: [FLAG-DEMOTE] goes BEFORE any [FLIP-LOSSES] build (none started). Before commit C5 (the `deny_map`/`MF_D_*` touch) main asks the kit whether [ARV-10-ONE-DENY] is in flight; the build lane stops at C5 and reports if the answer is not in its rulings file.
- Q7: the landing re-states the figures (21 macros; 25 free with the tag, 26 with bit 55 released) in the plan row and as a D195 addendum line.
- `flag_access_check.py`'s MIN_BITS=50 floor: lowered in the same commit that removes the macros, to the new count with the command that derives it (a floor moves with its population, learnings §3).
