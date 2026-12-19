# [FLAG-DEMOTE] build map: the internal deny keys and the per-flag site list

Status: rev 2.1 (lane flagbuild C0, 2026-12-15): rev 2 plus review r243's G1-G11 text
fixes as ruled (section "Rev 2.1" below; inline edits marked [r243 Gn]). Rev 2 (lane
flagmap2, 2026-12-15), from r241. Design map only; the owner's
GO of 2026-11-12 ("Let's do the 20 plus drop. Agree with plan") covers the later
build lane, not this map. Rev 1: lane flagmap, 2026-12-15 (sonnet), reviewed by
r241 (`docs/dev/reviews/2026-12-15-r241-flagmap.md`, NOT READY). Rev 0: lane
flagprep, 2026-11-12.
Inputs: D195, D206, D207, D80, `docs/dev/flag_audit_2026-11-12.md`, plan row
[FLAG-DEMOTE], review r241 and its critic texts. All file:line cites are against
26e1361ae (lane/flagmap2 = main 8b09c1121 + rev 1; the code is identical to main)
and WILL drift; the build lane re-greps. Every count names its command. Spec and
plan cites are by section and tag. Scratch regexes used below: `RX` = the 21
macro names `PCREC_NO_(POSSESSIFY|REVDET|...|REV_END_ONEWALK|REQ_SET_LEAD)\b`;
`SP` = the 21 spellings `-fno-(possessify|...|req-set-lead)([^a-z-]|$)`.

## Changes since rev 1 (read first)

1. THE KEY ENCODING CHANGED (r241 F1/F3/F4, one class). Rev 1's tagged key
   (`PCREC_XTAG | PCREC_BIT(n)`, a `uint64_t`) is WITHDRAWN. An internal key is
   now the ADDRESS of its own `axes.def` row (`PcrecXKey`, a pointer type), and
   the internal word is a one-member struct (`PcrecXSet`). A pointer cannot be
   OR-ed into, AND-ed with or passed as a `uint64_t`, so an internal key cannot
   meet a public-bit primitive at all; the compiler refuses the mix. Section
   1.0 is the decision with its census; 1.1 the shape.
2. Bit 63 is no longer reserved (no tag): free public bits after the build are
   5 + 21 = 26, bit 55 still the kit's (F16 ruling). Rev 1's "25 free with the
   tag" is superseded by the encoding, not by a re-count.
3. Every r241 finding is disposed as ruled: the index is the report
   (`docs/dev/lanes/flagmap2_report.md`, "Finding by finding"); the text is in
   the sections named there. The rev 1 rulings Q1-Q7 stand except: the MIN_BITS
   line (superseded by r241 F9), Q2 (restated by r241 F14 (A)), Q7's figures
   (item 2 above).
4. Superseded rev 1 body lines are struck, not kept: "spec lines may print a
   spelling on a `harness-only` line" (sections 0, R1, 6); "deny_macro works,
   ~5 lines for x<n>"; "lower MIN_BITS"; "the DIAL half does not reach parts";
   "if the identity gate moves, stop and bump per D94"; "release bit 55".

## Rev 2.1: r243 text fixes (build lane, C0; read with section 1-6)

Review r243 (`docs/dev/reviews/2026-12-15-r243-flagmap2.md`) ruled READY WITH LISTED
TEXT FIXES; these are those fixes. Where they contradict a rev 2 line below, this
section wins (the plainly wrong lines are also edited inline, marked [r243 Gn]).

- G1 POSITIONAL TABLES (AS BUILT, r245 F17: `FitSets` kept its positional rows and appended
  an `xdeny_or` cell last, section 1.3 item 3; `TUNE_TABLE` took the record, designated).
  `FitSets` rows (`.sets = { ..., 0, FIT_CARRY_OVW, ...}`, 13
  rows in compile.c) and `TUNE_TABLE` rows (`tune.c:76-110`) are positional; retyping
  their deny cell to the `PcrecDenyWrite` struct would let brace elision move every
  later cell (a carry figure becomes internal key x0 denied), refused only by `make
  strict`. C1 rewrites EVERY row of both tables DESIGNATED before retyping, and spells
  a constant set by ONE initializer macro in the FLAG-ACCESS block,
  `PCREC_XSET_INIT(NAME)` = `{ .bits = PCREC_XBIT(NAME) }` with `PCREC_XBIT(NAME)` =
  `(1u << PCREC_XI_##NAME)` (the macro reads `.bits` inside the block; use sites never
  do, so rule 2 holds). 1.0's "what it does NOT refuse" gains: a struct member in a
  positional table (strict only).
- G2 FACTS.DEF CAST. Its `(uint64_t)(deny)` cast would accept a pasted `PCREC_XKEY`.
  The assert form is fixed in 1.0 item 1 (address-dependent "at most two bits"), and
  BUILD-REFUSED gains the row "a `PCREC_XKEY` in a facts.def deny cell".
- G3 WHAT "REFUSED" MEANS. Errors under default gcc 15.2 flags: `mask | key`,
  `mask & key`, a key into a `uint64_t` parameter/column/local/return,
  `flags |= set`, `set == set`, a set as a boolean, a key in a `PCREC_AXIS` row, an
  includer without `PCREC_XAXIS`, `switch (key)`. WARNINGS by default (refused only by
  `make strict`): `key == bit`/`!=`/`<` (pointer-integer pedwarn), brace elision in a
  positional row (G1). `pcrec_opt_has(opt, key)` is an error only on gcc >= 14
  (`-Wint-conversion`); on gcc 13 a warning. BUILD-REFUSED rows build with default
  flags (`run_sabotage_matrix.sh`), so the compare shape is NOT a BUILD-REFUSED row;
  the `pcrec_opt_has` row states the gcc >= 14 premise (the box: 15.2; CI: its image's
  gcc, read at C1 and recorded in the report). Every per-commit gate runs `make strict`.
- G4 THE `#error` GUARD. `axes.def` ends `#undef PCREC_AXIS` and `#undef PCREC_XAXIS`,
  so each later include in the same TU must define both again; the BUILD-REFUSED row
  "an includer without `PCREC_XAXIS`" plants on a NON-FIRST includer
  (`axes_dump.c:238`'s, the second in its TU).
- G5 KEY TABLE LINKAGE. `pcrec_xaxis_rows[]` is defined ONCE (compile.c) with external
  linkage, declared `extern` in internal.h beside the complete `struct PcrecXAxis`
  (`{ unsigned n; const char *name; const char *lever; ... }`); the set primitives
  index by `k->n`, never by address arithmetic. A `static const` copy per TU would make
  cross-TU key `==` silently false. Cast-rule numbering: it is rule 3 everywhere.
- G6 THE TWO-BINARY COMPARISON'S DECLARED DIFFERENCES (goal 2 (b)): exactly four
  levers may differ from the parent flag, each only in the named lines; any other
  difference, or a ZERO count of the named lines over the corpus for these four, is
  red:
  1. possessify: the emit-ir line printed under the denial (`emit_vm.c:10037`'s
     string), which names the denying spelling;
  2. length-prune: the emit-ir line at `emit_vm.c:10095`, same;
  3. atomic-discharge: the `.flags = ...ULL` artifact line (bit 12 leaves `kept` at
     C3, so the lever-built `.flags` no longer carries it);
  4. poss-ctx-follow: the `.flags = ...ULL` line (bit 50, same).
  3/4 carry ONE DERIVED LINE CLASS (declared by lane flagtri, 2026-12-15): the
  measured size a DECLINED attempt quotes (`dfa over the emitted-size cap: N
  bytes` and `lookaround DFA: emitted size N >`, in `<PREFIX>_ENGINE_WHY` and
  `.engine_why`). limits.md §8.1 measures every non-comment byte, so the
  declined attempt's N counted its own `.flags` line and moves by exactly that
  value's digit-count change (bit 12: 3 bytes, bit 50: 15). Only 3/4 show it
  because only bits 12 and 50 were KEPT; only an over-cap compile quotes N.
  The instrument normalizes exactly those lines (the spelling text, the `.flags`
  value, N less the digit-count change) and counts them.
- G7 EVALUATOR SABOTAGE ROWS MOVE TO THEIR BATCH. At C1 only premul and alt-island are
  keys. C1 keeps the DFA_SELECT row (premul's A1 row `emit_dfa.c:6785`) and the
  ladder/dial/FitSel/apply/compound/cli rows; `cand_select`, rev-end and the fact gate
  rows land at C4, the look-row, clskit and memfn rows at C5, each with a one-lever
  witness from that batch.
- G8 EVERY ROW IS PLANTED. Each commit that adds or re-aims sabotage rows runs them
  solo (`bash tests/mech/run_sabotage_matrix.sh S<id> ...`, background or the cloud
  mech kind) and records DETECTED / BUILD-REFUSED per row in the report; REACH_ONLY
  alone does not prove a row.
- G9 THE MANIFEST'S OWNER. `tests/axes/xaxis_manifest.tsv` (C0) has columns `axis`,
  `n`, `batch`, `landed`; each batch commit flips its own rows' `landed` to `yes`.
  `tests/axes/run_axes.sh` (armed from C1, FATAL) checks: the `PCREC_XAXIS` row set ==
  the manifest's `landed=yes` set (names and `n`) == tuning.md's "(internal key x<n>)"
  headings.
- G10 READERS THE MAP OMITTED (all loud at C1):
  - facts.def: the new `xdeny` parameter goes LAST (after `depends`), so
    `run_facts_checks.sh:147`'s field 6 (owner) holds; facts.def's header row-shape
    comment gains the column; S296/S298/S299 anchors re-checked by
    `m6read_check_sab_anchors.py`.
  - `pcrec_harness_lever_on` (`internal.h:244-256`) expands every lever row to
    `h->FIELD != 0`, which does not compile for a struct: the expansion dispatches on
    KIND (`AXIS` -> `pcrec_xset_any(h->FIELD)`, a new FLAG-ACCESS primitive);
    `cli/main.c:707-713`'s `LEVER_ARG_*` gains `LEVER_ARG_AXIS`.
  - A4's listing reader `axes_dump.c:894-897` and its comment take the key; registry.md
    §6's sentence "a test-only lever is never listed" is REPLACED by F14 (A)'s sentence
    (in the commit that first lists a lever, C1).
  - `axes_registry_check.sh`: `check_macro_bit` (:288-299),
    `check_tuning_bit_documented` (:314-321), the multi-bit split (:333-346) and
    direction 2 (:324, :351, :432) learn the `x<n>` unit; plus an INDEPENDENT
    internal-triple check: each listing row's (`deny_macro`, `deny_bit`, `cli_flag`)
    for an internal key equals the triple read from `axes.def`'s TEXT
    (`PCREC_XAXIS(n, NAME, "lever", ...)`), r241 F3's wrong-key shape.
  - tuning.md demoted headings read `### 2.N <axis words> (internal key x<n>)` with no
    spelling; [facts-why] (`run_facts_checks.sh:274-276`) joins by AXIS NAME (the
    `PCREC_XAXIS` NAME / heading words), not by spelling.
  - compound carrier: `compound.c:66` (the part's harness record), `:76-81` (the
    part's options), `:208` (the call that passes the shell's state): the shell's
    effective `xdeny` is set into the part's `PcrecEmitIn.xdeny` there.
- G11 CLOSING GATE AND DOC.
  - `emit_dfa.c:11809` (a literal naming the alias) leaves at C6.
  - The Last gate's expected count is 0 over string literals; it skips comment lines
    or C2-C6 re-word the 5 comment hits (`compile.c:1156`, `internal.h:9296`,
    `emit_vm.c:11960`, `emit_dfa.c:496`, `:4705`) in their batch: re-worded.
  - `lib/pcrec.h:288` (names `PCREC_NO_ATOMIC_DISCHARGE`, states the KEPT rule R3
    reverses): re-worded at C3.
  - NAME -> n (dense at every commit, so the batch order fixes it; `PCREC_XI_COUNT` is
    the row count by construction, the enum's last member): x0 premul-table, x1
    alt-island (C1); x2 revdet, x3 counter, x4 length-prune, x5 view-edge (C2); x6
    possessify, x7 atomic-discharge, x8 poss-ctx-follow, x9 poss-bref-first (C3);
    x10 anchored-dfa, x11 start-pinned, x12 start-width, x13 start-landing, x14
    rev-end-onewalk, x15 vm-anchor-bound, x16 end-window (C4); x17 cls-fold, x18
    ctx-node, x19 run-overlap (C5). The manifest carries the same table.
  - goal 3's "public arms 29" is the identity gate's count; `run_axes.sh` runs 31
    public arms at Last (its own count line, `bash tests/axes/run_axes.sh` header).
  - C0's register edit writes row 15's event explicitly ("[FLAG-DEMOTE]") instead of
    "as row 3"; rows 15 and 47 are marked at landing.

## GOALS

1. The 20 confident public deny flags and the dropped alias leave the PUBLIC
   flags word, yet every internal writer (size-cap ladder, tune dial) and every
   test lever can still deny the mechanism. Who: callers (smaller contract,
   [IFACE-PUSH] headroom 5 -> 26 free bits). Measurable: `lib/pcrec.h` defines 21
   fewer option macros, `grep -c 'PCREC_BIT(' lib/pcrec.h` drops 62 -> 41, and
   `grep -o 'PCREC_BIT([0-9]*)' lib/pcrec.h | sort -u | wc -l` drops 58 -> 37.
2. Zero change to any DEFAULT artifact, and each lever produces exactly what its
   old flag produced. Who: bench, identity gate. Measurable: (a) the identity
   gate (`scripts/emit_sweep.py`, the ident arms) at the parent and at each batch
   commit moves 0 default bytes, abi number unchanged; (b) per batch, the
   two-binary comparison (section 6.2) reads parent `build/pcrec -fno-X` and HEAD
   `build/pcrec-harness --harness=no-X` byte-identical for every demoted X.
   (`make test-codegen` is one-tree; it is NOT this goal's measure, r241 F6.)
3. The answer-identity sweep (`make test-axes`) keeps reaching every demoted axis
   with no hand list. Who: the maintainers. Measurable: the arm manifest
   (section 6.2) holds: 20 lever arms run through pcrec-harness, public arms 29,
   and the derived sets equal the manifest.
4. A mostly mechanical build: one enabling commit with a proving pair, then
   batches that are rename + re-spell, the compiler naming the sites.

Priority: 2 > 1 > 3 > 4. Non-goals: the 3 medium and 6 unsure flags (stay
public, D195); `PCREC_NO_LONG_LOOKAROUND_DFA` (bit 58, public by ruling, Q3);
renumbering surviving public bits; a `pcrec_options` field for the internal
word; classing the kit's `--memfn=no-*` denies (r241 F21: a BOONIES row, 4.3).

## 0. What the audit got wrong or left out (read first)

- NO abi event, on D207's ground: `abi` marks the interface (entries, rx_info
  layout and members, stamp names and value sets, scaffolding), not the
  `.flags` VALUE an artifact built under a test lever prints. The audit's
  "stamp/abi event" and D195's Consequences ("an abi event where rx_info's
  kept-flag set changes") are retracted by a D195 addendum in C0 (r241 F15).
  `emit_info_def` (`src/gen/emit_dfa.c:3523-3534`) masks every axis bit not in
  `kept`, so a default artifact's `.flags` never carries a demoted bit; only an
  artifact built under the denial (now lever-only) loses bits 12/50 from
  `.flags`. STOP RULE (restated, r241 F15): a moved DEFAULT artifact is a
  DEFECT against goal 2, never an abi bump: stop and report. A moved
  lever-built pin is a re-pin with no abi step (D207).
- The fence: R1 is discharged by today's fence (rev 1 Q2 ruling): check (c) of
  `tests/compound/run_lever_fence.sh` scans only docs/guide, README*, examples,
  lib and unmarked docs/spec lines. Spec PROSE stays spelling-free: it names the
  axis and says "a test-only lever of pcrec-harness" (Q2 as restated by r241
  F14). The caller-facing `--list-axes` MAY name the lever in its `cli_flag`
  cell (F14 (A), section 1.4); no spec line carries a `--harness=` spelling.
- COMPOUND PARTS: parts receive the caller's harness record (K172,
  `src/core/compound.c:66`, passed at `:208`) and re-run the dial
  (`o = *parent` at `compound.c:72` copies the tune position). Only the
  LADDER's effective set needs a carrier (section 1.3 item 4, corrected by r241
  F11).
- pcrec-bench is a contract break, not a note (section 4).
- `scripts/emit_sweep.py --extra` appends the arm to BOTH sides; a ref older than
  the demotion has no `--harness=no-X` (R4).

## 1. The internal deny keys

### 1.0 Key encoding decision (r241 F1/F3/F4 class)

THE CLASS. Rev 1 encoded an internal key into the same 64-bit word as a public
key (a tag bit plus a payload bit). Every primitive that consumes a key AS BITS
then reads the payload as a PUBLIC bit: OR-into-mask (F1: `axis_bits` puts the
payload on `-i`'s bit 0, so `.flags` drops it), per-bit walk (F3: `--list-axes`
spells another axis's flag), whole-key compare against a single bit (F3/F12),
single-bit assert (F4). The failure is silent and lands on PUBLIC behaviour
(goal 2, the first priority).

THE CENSUS (at 26e1361ae). Key consumers that read a key as bits:

| family | sites | command |
|---|---|---|
| `axes.def` X-macro includers | 8: `cli/main.c:1176` (`cli_axis_apply`), `src/core/compile.c:110` (`pcrec_axis_on`), `:123` (`_Static_assert`), `src/dump/axes_dump.c:208` (`axis_macro_name`), `:232`/`:238` (`axis_cli_flag`), `src/dump/facts_dump.c:73` (`fd_deny_flag`), `src/gen/emit_dfa.c:3529` (`axis_bits`) | `grep -rn '#include "core/axes.def"' src cli` |
| explicit `(uint64_t)` casts on a key cell | 11 lines in 6 functions over 2 tables (axes.def: the includers above; facts.def: `src/facts/facts.c:46`, `pf_deny[]`) | `grep -rnE '\(uint64_t\)\s*\((dm\|fm\|deny\|d\|k\|key\|flag\|f)\)' src cli` |
| other OR-of-keys masks over a key column | `emit_dfa.c:14035` (`r->c.deny \| l->fact_deny`), `compile.c:2111-2112` (FIT_TRACE), `src/gen/memfn_sites.c:53-58` (`pcrec_memfn_deny_flags`), `src/facts/facts.c:176` (`pf_deny` masked) | read of the key-column readers below |
| per-bit walks / lowest-bit | `axes_dump.c:220-276` (`axis_cli_flag`, `bit_of`, `deny_cols`), `:439-449` (`emit_kind_row`'s `bit_of`), `facts.c:178` (`d & (~d + 1)`) | `grep -n 'bit_of\|~d + 1' src/dump/axes_dump.c src/facts/facts.c` |
| whole-word compares | `emit_dfa.c:13312` (`cand_eval_flags[k] == want`) | `grep -n 'cand_eval_flags' src/gen/emit_dfa.c` |
| key columns holding a demoted key | 11 carriers (1.2 table A) | `grep -rnE "$RX" src cli` (73 non-comment lines with `src/opt/NOTES.md`) |

THE CHOICE: (b), a SEPARATE KEY TYPE THE COMPILER REFUSES TO MIX.

- `PcrecXKey` is `const PcrecXAxis *`: the address of the key's row in
  `pcrec_xaxis_rows[]`, an array generated from `axes.def`'s new
  `PCREC_XAXIS` rows (1.1). Spelled `PCREC_XKEY(NAME)` =
  `(&pcrec_xaxis_rows[PCREC_XI_##NAME])`: an address constant, valid in every
  static initializer under ISO C (no compound literal, so `make strict` has
  nothing to say), NULL = no key, so designated-init zero is "none".
- `PcrecXSet` is `struct { uint32_t bits; }` (20 keys; a `_Static_assert` holds
  the row count <= 32). A struct, not a bare `uint32_t`, so `defo.flags |=
  xdeny` cannot compile either: the set can no more alias the public word than
  the key can.
- What the compiler refuses: `mask | key`, `mask & key`, `key == bit` with an
  OR (constraint violations, every gcc); `pcrec_opt_has(opt, key)` and every
  `uint64_t` parameter or column fed a key (`-Wint-conversion`: an ERROR by
  default since gcc 14; the box's gcc is 15.2; on an older gcc a warning that
  `make strict` and CI turn into a failure); `flags |= set`, `set == set`,
  `set` in a boolean context (struct operands).
- What it does NOT refuse, and how each is closed:
  1. an EXPLICIT cast (`(uint64_t)(cell)`): the 11 cast lines above. The
     `axes.def` ones never see an internal key, because internal keys are a
     separate row macro (`PCREC_XAXIS`, 1.1) and `axes.def` `#error`s on an
     includer that does not define it (each of the 8 includers states what an
     internal row means to it, table in 1.1). A `PCREC_XKEY` pasted into a
     `PCREC_AXIS` row is refused by the EXISTING single-bit `_Static_assert`
     (`compile.c:117-124`): a cast address is not an integer constant
     expression. `facts.def` gains its own column (1.2 row F, the LAST macro
     parameter, r243 G10) and an ADDRESS-DEPENDENT `_Static_assert` on its
     public `deny` cell [r243 G2]: "at most two bits",
     `(d & (d - 1) & ((d & (d - 1)) - 1)) == 0` with `d = (uint64_t)(deny)`,
     a value that depends on every bit of the cell, so an address is not an
     integer constant expression there and the build stops (`D == D` /
     `D >= 0` are folded by gcc 15.2 and pass an address: never those). `flag_access_check.py`
     gains rule 3 [r243 G5; was "rule 4"]: no integer cast of an expression naming `PCREC_XKEY`,
     `xdeny` or `xkey` outside the FLAG-ACCESS block.
  2. a reader that IGNORES a new `xdeny` member and evaluates only the public
     column: the lever becomes a no-op. That is a test lever failing, never a
     public bit corrupted, and the per-axis lever witness (6.2: each of the 20
     levers must move at least one witness artifact against the default, and
     match its parent flag byte for byte) goes red on it.
  3. a "row is deniable" truthiness test that reads only the public column
     (`emit_dfa.c:12972`, `:13092`, `:13146`: `last->c.deny`): converted to
     `pcrec_row_deniable(deny, xdeny)`; listed in 1.2 row A as vigilance sites.

WHY (b) OVER (a) (every consumer key-aware). (a) keeps the projections and
listings free but leaves about 26 consumer sites (the table above) to be kept
key-aware by vigilance, every miss silent and landing on a public bit; the
census is a grep that the next consumer will not join. (b) edits more lines
(the 11 carriers gain a member, 4 projections gain a set, about 40 sites in
all, 1.2) but each is NAMED BY THE COMPILER, a miss in the one uncovered shape
(item 2) degrades a test lever and is caught by an artifact witness, and a
future consumer cannot reintroduce the class without an explicit cast that rule
4 refuses. Rev 1's map touched about 35-40 sites (1.2 evaluators, 15 direct
readers, ladder/dial/compound sites); (b) is about 15 more, under the stop
rule's "the map's site count again". Rev 1's rejected options stand rejected:
park-in-place (no headroom), a second public column per row in every table
(not needed: only the 11 carriers that hold a demoted key gain a member, by
designated initializer), `unsigned __int128` (a type change everywhere).

### 1.1 Shape

- `src/core/axes.def` gains a second row macro. Each demoted row moves from
  `PCREC_AXIS(dm, df, fm, ff, defst)` to
  `PCREC_XAXIS(n, NAME, "--harness=no-<axis>", defst)`, in place (same
  position, so the listing order holds). `n` is EXPLICIT (0..19), dense, and
  never reused: the listing's `x<n>` and the bench archive cite it (4).
  `"--harness=no-<axis>"` is THE ONE HOME of the lever spelling (r241 F10): the
  CLI resolver, the listing's `cli_flag` cell and the tests all derive from it.
  The file's header paragraph ("lib/pcrec.h is the only home of bit VALUES")
  gains: "internal keys have no bit value; `PCREC_XAXIS` rows are their one
  home". The row at `axes.def:228` (bit 45's comment) leaves with the drop.
  `axes.def` opens with `#ifndef PCREC_XAXIS / #error ... #endif` so every
  includer decides what an internal row means.
- The 8 includers' decisions:

  | includer | `PCREC_XAXIS` defined as | why |
  |---|---|---|
  | `emit_dfa.c:3529` `axis_bits` | empty | an internal key contributes nothing to a public-word mask (F1 removed by construction) |
  | `cli/main.c:1176` `cli_axis_apply` | empty | the shipped binary never accepts a lever (F2 removed by construction; 2) |
  | `compile.c:110` `pcrec_axis_on` | empty | its `deny`/`force` are `uint64_t`; no internal key can be passed |
  | `compile.c:123` `_Static_assert` | `_Static_assert((n) < 32 && (n) < PCREC_XI_COUNT, ...)` | the single-bit asserts stay as they are (they now also refuse a key in a `PCREC_AXIS` cell, 1.0) |
  | `axes_dump.c:208` `axis_macro_name` | empty | public-bit lookup only; internal keys render from their row (1.4) |
  | `axes_dump.c:232/238` `axis_cli_flag` | empty | same |
  | `facts_dump.c:73` `fd_deny_flag` | empty | public bits only; the internal half renders from `PfWhy.xdeny` (1.4) |
  | new: `internal.h` / `compile.c` generators | the enum `PCREC_XI_##NAME = n`, `PCREC_XI_COUNT`, and `pcrec_xaxis_rows[n] = { n, "PCREC_XKEY(NAME)", lever, defst }` | the key type's one table |

  New readers of `PCREC_XAXIS` rows: the lever resolver (2), the listing (1.4),
  the tests (6). The census command `grep -rn '#include "core/axes.def"' src cli`
  rises to 10 includers at C1; the `#error` makes the count self-checking.
- The internal word: `PcrecXSet xdeny` in `struct Ctx` (`src/core/internal.h:4622`,
  beside `const pcrec_options *opt` at `:5195`). RULE (r241 F5): xdeny lives on
  `Ctx`, NEVER on `opt`; every `cx->opt` swap leaves it alone: `compile.c:2567`
  (the attempt), `:3978` (the facts view `hopt`), `parse.c:2364` (sub-parse),
  `frame.c:149` (recovery), `internal.h:5325` (ParseSave), `emit_dfa.c:13368`
  and `:13398` (`pcrec_cand_lmwalk_next_cf`'s swap and restore; omitted by rev 1,
  r241 F23), `syntax_dump.c:874,1208,1705` (probe contexts: empty set).
  `grep -rn 'cx->opt = \|cx\.opt = ' src`.
- The FLAG-ACCESS block (`internal.h:738-755`) gains the type and its
  primitives (the only place `.bits` is read):

      typedef const struct PcrecXAxis *PcrecXKey;
      typedef struct { uint32_t bits; } PcrecXSet;
      typedef struct { uint64_t flags; PcrecXSet x; } PcrecDenies;  /* 1.2 */
      typedef struct { uint64_t flags_or; PcrecXSet xdeny_or; } PcrecDenyWrite;  /* 1.3 */
      static inline bool pcrec_xset_has(PcrecXSet s, PcrecXKey k);   /* k NULL: false */
      static inline void pcrec_xset_add(PcrecXSet *s, PcrecXKey k);
      static inline PcrecXSet pcrec_xset_or(PcrecXSet a, PcrecXSet b);
      static inline bool pcrec_cx_xhas(const Ctx *cx, PcrecXKey k);  /* the direct reader */
      static inline PcrecDenies pcrec_cx_denies(const Ctx *cx);       /* NULL cx: all zero */
      static inline bool pcrec_denied(PcrecDenies d, uint64_t deny, PcrecXKey xdeny);
      static inline bool pcrec_row_deniable(uint64_t deny, PcrecXKey xdeny);

  Public readers keep `pcrec_opt_has`/`pcrec_flags_has` unchanged; a demoted
  flag's readers move to `pcrec_cx_xhas` because the compiler refuses the old
  call (1.0). A later promotion or demotion changes the call (key type), and
  the compiler names every site.
- `tests/core/flag_access_check.py` (r241 F9, ruled):
  - population: the UNION of `lib/pcrec.h`'s `PCREC_BIT(n)` keys and the
    `PCREC_XAXIS` rows of `axes.def` (the internal keys' one home; the ruling's
    "internal `PCREC_X_` keys" are, under encoding (b), these rows). Today 58
    (`python3 -I tests/core/flag_access_check.py`: "58 option keys"); after
    each batch 58 (C1: 56 public + 2 internal) ... 57 at C6 (37 + 20; the alias
    leaves). `MIN_BITS = 50` UNCHANGED; its comment re-stated with the command.
  - rule 1 (existing) widened to the masked forms: `pcrec_flags_masked`,
    `pcrec_flags_without` and `pcrec_axis_on` join `pcrec_flags_has`/`opt_has`
    as accessors (r241 F9).
  - rule 2 (ruled "xdeny under a mask"): a read of `.bits` of a `PcrecXSet`
    outside the FLAG-ACCESS block is a finding; passing `cx->xdeny` or a
    `PcrecDenies` by value is not (the rev 1 "raw ->xdeny read" rule would have
    red-lined the design's own argument passing).
  - rule 3 (new): an integer cast of `PCREC_XKEY`/`xdeny`/`xkey` (1.0 item 1).
    Its reach [r243 G5]: NEW hand-written casts only; none of the census's 11
    cast lines names those words (each casts an X-macro parameter), so the
    `axes.def` casts are closed by the separate row macro and the facts.def
    cast by the G2 assert, not by rule 3.
  - `MIN_ACCESSOR_USES` counts the new accessors (`pcrec_cx_xhas`,
    `pcrec_denied`, `pcrec_xset_has`) too.
  - MUST_FLAG and MUST_PASS fixtures for rules 2 and 3 in its self-test.
  The rev 1 rule "`pcrec_opt_has` on an internal key is a finding" is now the
  compiler's (a BUILD-REFUSED mech row, 6.1).

### 1.2 Readers: carriers, evaluators, projections (all `src/`)

A. CARRIERS: columns that hold a demoted key today. Each gains a `PcrecXKey
xdeny` member (designated initializer; the demoted rows move their key there
and set the public cell to 0). `grep -rnE "$RX" src cli` lists the rows.

| carrier | rows today | evaluator (becomes) | other readers of the column |
|---|---|---|---|
| A1 `DfaCand` (`emit_dfa.c:4132-4136`), as `CandRow.c` and in `DfaRepr` etc. | `:6785` premul; `:12105` pinned; `:12112` end-minus-width; `:12118` landing | `cand_select` (`:12347`, test at `:12353`) and `DFA_SELECT` (`:6458-6460`): `pcrec_denied(d, r->c.deny, r->c.xdeny)` | deniable tests `:12972`, `:13092`, `:13146` -> `pcrec_row_deniable`; projections `:13942`, `:14035`, `:14070-14079` (C) |
| A2 `CandList.fact_deny` (`:6112-6117`) | `:11776` end-window; `:12074`, `:12080` vm-anchor-bound; `:12166` anchored | listing only (the fact deny is evaluated by F) | projection `:14035` (`r->c.deny \| l->fact_deny`: an OR of keys, refused once a demoted key moves; becomes the C set) |
| A3 `RevendFormRow` (`:15605-15611`) | `:15634`, `:15636`, `:15638` rev-end-onewalk | `:15669` `pcrec_denied(pcrec_cx_denies(cx), r->deny, r->xdeny)` | projection `:15689` (C) |
| A4 `PcrecLookRow` (`internal.h:6228-6234`) | `ctxnode.c:177` ctx-node | `ctxnode.c:265` `look_row_admits` | `registry_check.c` (test, 6) |
| A5 clskit `DENY_FLAG[]` (`clskit.c:853-856`) | `[CLSD_BYTE_FOLD]` cls-fold (beside public `CLS_KIT`) | becomes `{ uint64_t flag; PcrecXKey xkey; }` entries; `pcrec_clskit_deny_of(PcrecDenies)` (`:858`), callers `emit_vm.c:1606,1674,1887`, `emit_dfa.c:14199` (`grep -n 'pcrec_clskit_deny_of(' src -r`) | projection `pcrec_clskit_byte_tests` (`:871`, copy at `:890`) (C); `:726`, `:809` read the derived `unsigned` mask, no change (r241 F23) |
| A6 memfn `deny_map[]` (`memfn_sites.c:41-43`) | run-overlap (its only row) | `pcrec_memfn_denies(PcrecDenies)` (`:45`), callers `:223`, `:503` | `pcrec_memfn_deny_flags` (`:53`, an OR of keys, refused) becomes `pcrec_memfn_deny_keys(mf)` returning a `PcrecXSet`; its reader `axes_dump.c:710` (C). Kit answer 2026-12-15: [ARV-10-ONE-DENY] not in flight, C5 is clear |
| A7 `PcrecTuneRow.deny_flags` (`internal.h:8748`) | `tune.c:81` premul (row -2) | 1.3 item 2 | `pcrec_tune_deny_flags` (`tune.c:266`, `internal.h:8781`, applied `compile.c:2220`) |
| A8 `FitSets.flags_or` (`compile.c:964-976`) | `:1504` drop-premul; `:1560` drop-islands | 1.3 item 3 | apply `compile.c:2912`; FIT_TRACE `:2108-2112` |
| A9 `PF_FACT` deny column (`facts.def`) | `:47` start_anchor (vm-anchor-bound); `:50` end_window | F below | 8 includers (`grep -rn 'facts/facts.def' src cli`): a new macro parameter `xdeny`, so every includer is named by the preprocessor; 20 rows gain the cell (`grep -c '^PF_FACT(' src/facts/facts.def`) |
| A10 `PredAxis`/`emit_pred_row` (`axes_dump.c:413-421`, `:453`) | 11 call lines `:508-933` (`grep -nE "$RX" src/dump/axes_dump.c`) | listing only | 1.4 |
| A11 `axes.def` | 20 rows + the alias | 1.1 | 1.1's 8 includers |

B. DIRECT READERS (15): `pcrec_opt_has(cx->opt, K)` -> `pcrec_cx_xhas(cx,
PCREC_XKEY(K))`, each refused by the compiler until converted:
`select_engine.c:711,733`; `scanedge.c:666`; `atomic.c:550`;
`possessify.c:2248,2249` (on `fl`, `:2243`: `fq_init` takes `cx`, so
`pcrec_cx_xhas(cx, ...)`); `compile.c:397`; `compile.c:1227` (FitSel, 1.3 item
3); `emit_vm.c:2492,3230,4436,6853,10031,10692`; `emit_dfa.c:15615`.
Command: `grep -rnE "pcrec_(opt|flags)_has\([^)]*$RX" src`.

C. THE WORD PASSED TO AN EVALUATOR (r241 F5). Every function that takes "the
flags word" to evaluate a deny column takes a `PcrecDenies` instead; changing
the parameter type makes the compiler name every call:
- `cand_select(slot, s, PcrecDenies d)` (`emit_dfa.c:240`, `:12347`): 24 calls
  (`grep -c 'cand_select(' src/gen/emit_dfa.c` = 30 lines, less the prototype,
  the definition and 4 comment lines `:4919,:9294,:9337,:11115`); 20 pass
  `cx->opt->flags` -> `pcrec_cx_denies(cx)`; the
  composed words OR only PUBLIC keys and keep doing so on `.flags`:
  `:10268` (`| PCREC_NO_REQ_HANDOFF`), `:13336` (`| cand_nodes[reader].under[slot]`);
  the NULL-cx path `:12522` becomes `pcrec_cx_denies(s->cx)` (NULL: zero);
  `dfa_form_derive`'s local copy `:14486` becomes a `PcrecDenies`.
- `DFA_SELECT(T, list, sel, d)` (`:6458`): callers `:6799`, `:14238`,
  `:14528-14531`.
- the trace twin `cand_eval_flags[]` (`:12300`, written `:12336`, `:13372`,
  compared `:13312`) becomes `PcrecDenies[]` with `pcrec_denies_eq` (a struct
  `==` does not compile); `cand_ask_check` (`:9487`, `:13304`, call `:9506`).
- `pcrec_clskit_deny_of`, `pcrec_memfn_denies` (A5, A6); the fact gate (F).
- PROJECTIONS (listing records copied off rows) gain a `PcrecXSet xdeny`:
  `PcrecAxisCand` (`internal.h:9675-9678`), `PcrecCandListRow`
  (`internal.h:10055-10061`), `PfWhy` (`facts.h:501`, a `PcrecXKey`). `FbList`
  and `FbTabRow` carry no demoted key (`grep -nE "$RX" src/core/compile.c`
  names none in an `axlist` or a fit row's `.deny`) and stay.

F. THE FACT GATE (`facts.c:176-178`, r241 F12). `pf_deny[]` keeps the public
column; `pf_xdeny[]` (new, from A9). Denied when either hits; `PfWhy` stores
the WHOLE public mask (not `d & (~d + 1)`) and the internal key, so the
`deny:` token names every denying axis (1.4).

D. UNCHANGED: `pcrec_axis_on` (`compile.c:90-108`; callers
`memfn_targets.c:88`, `axes_dump.c:846`, `compile.c:2683`, all public keys);
`fit_rung_denied` (`compile.c:2526`; fit rows' `.deny` hold no demoted key);
`pcrec_clskit_tabdeny_of` (public keys only).

### 1.3 Who sets the word, per attempt

ONE deny-write record (r241 F19): `PcrecDenyWrite { uint64_t flags_or;
PcrecXSet xdeny_or; }`, shared by the ladder and the dial, applied by ONE
function `pcrec_deny_write_apply(&defo.flags, &xdeny, w)`. The driver builds
`xdeny` once per ATTEMPT beside `cx.opt = &defo` (`compile.c:2567`) from three
sources, OR-ed:

1. THE LEVER: `PcrecHarnessOptions.xdeny` (`PcrecXSet`; struct ends
   `internal.h:228`), read through the emit input (`emit_in->harness`,
   `internal.h:319`). Covers every CLI mode that passes `.harness`. `harness_any`
   (`cli/main.c:648`, a whole-record compare) joins the `.rxt` compile gate by
   existing. Row class: Q1 as ruled, AXIS kind, section 2.
2. THE DIAL: `PcrecTuneRow.deny_flags` (A7) becomes `PcrecDenyWrite deny`;
   row -2 (`tune.c:81`) writes `.xdeny_or` = premul. The public half stays, so
   D206 add. 2's pending public dial deny (bit 58) is not foreclosed (r241
   F19). `pcrec_tune_deny_flags` -> `pcrec_tune_deny` returning the record,
   applied at `compile.c:2220` by `pcrec_deny_write_apply`. The spec sentence
   "a caller who typed -fno-premul-table at +1 keeps their denial" becomes
   "a test lever's denial is kept".
3. THE LADDER (AS BUILT, r245 F17, ruled 2026-12-16: this shape replaces the
   `PcrecDenyWrite deny` conversion below and G1's "rewrite every row
   designated"): `FitSets` KEEPS its positional rows and its `uint64_t flags_or`
   cell, and APPENDS the internal half as one last cell `PcrecXSet xdeny_or`; the two
   writing rows (`drop-premul`, `drop-islands`) set it through the
   `PCREC_XSET_INIT` macro, the other 11 rows are untouched, and the apply site
   takes the deny-write record BY POINTER (`pcrec_deny_write_apply`, since
   flagtri3). The append-last form avoids brace elision moving a later cell; the
   13-row designated conversion buys nothing today. The text below is the
   ORIGINAL ruling: THE LADDER: `FitSets.flags_or` (A8, `compile.c:971`) becomes `PcrecDenyWrite
   deny`; `drop-premul` (`:1504`) and `drop-islands` (`:1560`) write
   `.xdeny_or`; `drop-landmark-walk` (bit 57) and `drop-prefilter` (bit 8) keep
   `.flags_or`. The apply site `compile.c:2912` becomes the one apply call.
   `FitSel` (opens `compile.c:904`, built `:2780`) gains `.xdeny`, read by
   `fit_premul_applies` (`:1223-1227`) ONLY: `fit_islands_applies` (`:1158`)
   reads no flag; alt-island's denial reaches the VM through `emit_vm.c:4436`'s
   `cx` (corrected, r241 F11). FIT_TRACE (`:2108-2112`) prints the two halves as
   two fields.
4. COMPOUND PARTS (corrected, r241 F11/F20): the lever reaches parts with the
   harness record; the DIAL reaches them because the part re-runs the driver
   with the parent's tune (`o = *parent`, `compound.c:72`). Only the LADDER's
   effective set needs a carrier: `PcrecEmitIn.xdeny` (`PcrecXSet`, struct ends
   `internal.h:369`), set by the shell to its effective `xdeny`, OR-ed into the
   part's driver set (ruled: the one-home answer; a part-local harness copy
   would put a production fact in the test-only record and trip
   `harness_any`). NOTED (r241 F20): `CompPart.flags_set/flags_clear`
   (`internal.h:10308-10309`, dormant, a test plant only) can no longer deny the
   20 per part; trigger to revisit: the first compound row that wants a
   per-part denial. `walk_arms`' `restore` bypass is not copied.

Sequencing hazard (audit section 6, confirmed): the set must exist and be
witnessed BEFORE any demotion lands, or the ladder and the dial stop denying.

### 1.4 Stamps, rx_info, listings

- Stamps record EFFECT, not the deny word; the only emitter of option bits is
  `emit_info_def` (`emit_dfa.c:3523-3534`).
- `rx_info.flags`: `PCREC_NO_ATOMIC_DISCHARGE` and `PCREC_NO_POSS_CTX_FOLLOW`
  leave `kept` (`:3523-3524`) at C3 (R3: drop, no new stamp). `axis_bits` needs
  no filter: its includer defines `PCREC_XAXIS` empty (1.1). F18: the driver
  masks undefined public bits at intake (section 2).
- `--list-axes` (`src/dump/axes_dump.c`), r241 F3, re-sized (~30 lines, not
  ~5): the renderers take `(uint64_t deny, PcrecXSet xdeny)`; the public part
  renders exactly as today (`axis_cli_flag`, `deny_cols`, `bit_of` over
  `PCREC_AXIS` rows); the internal part is appended, one unit per key in index
  order, never split: `deny_macro` = the row's `PCREC_XKEY(NAME)`, `deny_bit` =
  `x<n>`, `cli_flag` = the row's lever cell. registry.md's multi-bit `|`
  convention gains: public bits lowest first, then internal keys by index; an
  internal key is one unit. Producers: `emit_kind_row`/`emit_pred_row` (A10),
  the candidate projections (1.2 C), `axes_dump.c:710` (A6).
- F14 (A), ruled: the caller-facing listing names a test-only lever of
  pcrec-harness in its `cli_flag` cell; the `--harness=` prefix marks it as
  test-only, and registry.md says so in one sentence (no spelling in spec
  prose). The listing header comment stays spelling-neutral (r241 F6).
- `--emit-facts` `deny:` token (`facts_dump.c:67-104`, r241 F12): renders the
  stored whole public mask (`|`-joined spellings) and the internal key's lever
  cell. facts_listing.md §4.1.1¶2 and §4.1.3¶2/¶5 get their hunk: "the
  denying axis's `cli_flag` cell(s)", spelling-free.
- String literals that print a demoted spelling into a listing or a lever-built
  artifact (r241 F13), derived from the row where possible (`"%s"` of the
  `PCREC_XAXIS` lever cell): `emit_vm.c:10037` and `:10095` (artifact comment
  under the denial only: lever-built artifacts, a re-pin, no abi, D207),
  `emit_dfa.c:15633` (a `desc`), `axes_dump.c:132` (an `AXIS_DESC` line),
  `ctxnode.c:195` (a row's `applies_desc`). Command:
  `grep -rnE "\"[^\"]*$SP" src cli | grep -v axes.def`.

## 2. The CLI and the registry

- `cli_axis_apply` (`cli/main.c:1171-1182`, called `:1503`, no `#ifdef`): its
  `PCREC_XAXIS` is empty, so neither binary accepts a lever there (r241 F2
  removed by construction). The retired alias accept `:1180` leaves at C6.
  An old `-fno-possessify` falls to the existing unknown-option diagnostic
  (D26).
- THE LEVER (Q1 ruled; r241 F10): `harness_levers.def` gains ONE row,
  `PCREC_LEVER(XDENY, AXIS, "", xdeny, 0)`: kind AXIS, NO spelling (the
  `axes.def` cell is the spelling). `harness_lever_arg` (`cli/main.c:704`,
  reached from `:1643-1648` under `PCREC_HARNESS`) runs the AXIS arm AFTER every
  BIT and VALUE row: an exact `strcmp` of `x` against each `PCREC_XAXIS` lever
  cell minus its `--harness=` prefix, `pcrec_xset_add(&h->xdeny,
  PCREC_XKEY-of-row)`, return 0; no match returns -1 (the unknown-option path).
  `tests/core/harness_levers_check.py` (`ROW_RE` at `:44` learns `AXIS`):
  clause (1) a member's row may be kind AXIS; clause (2) the AXIS row's reader
  is the driver's `xdeny` read (one reader for 20 spellings: the per-axis
  witness in 6.2 is what proves each one acts); clause (3) the 20 lever cells
  are distinct from each other and from EVERY lever spelling, including exact
  equality with a BIT row (`no-compound`, `no-min-width`) and a prefix match by
  a VALUE row; an AXIS row carrying a spelling is a finding. Self-test plants:
  a duplicate lever cell, an AXIS row with a spelling, a lever cell equal to a
  BIT row's.
- Spelling rule: `--harness=no-<flag minus "-fno-">` for the 20: possessify,
  revdet, counter, length-prune, atomic-discharge, premul-table, anchored-dfa,
  start-pinned, alt-island, cls-fold, vm-anchor-bound, end-window, ctx-node,
  view-edge, run-overlap, poss-ctx-follow, poss-bref-first, start-width,
  start-landing, rev-end-onewalk.
- F18 (ruled): the driver masks undefined public bits at intake, right after
  `defo = *opt` (`compile.c:2194`): `defo.flags &= PCREC_FLAGS_KNOWN`, the OR of
  every public key, in the FLAG-ACCESS block (internal, no new public macro).
  It moves no default byte (a default word has only defined bits) and it is a
  caller-observable change (a freed bit set by an old caller is ignored and
  never echoed in `rx_info.flags`), so its spec hunk rides C1: match_api.md
  (`rx_info.flags`) and tuning.md §4 (the `pcrec_options` mirror).
  `flag_access_check.py` holds `PCREC_FLAGS_KNOWN`'s operands equal to its
  parsed public key set (two writings, compared). The registry rule for the
  RESERVED block (r241 F18): a bit with no `lib/pcrec.h` macro is in no
  `PCREC_AXIS` row, not in KNOWN and on no listing row; it replaces the
  retired-bit rule (`axes_registry_check.sh:469-487`), whose population (bit 45)
  empties at C6 (r241 F8).
- `tests/registry/axes_registry_check.sh` (r241 F2): `check_cli_flag_accepted`
  (`:306`) runs `--harness=` cells against `build/pcrec-harness`, and asserts
  the SHIPPED `build/pcrec` REJECTS each NEW `--harness=no-X` and each OLD
  `-fno-X` of the demoted rows. The fence comment that names "the registry
  check refuses the lever on build/pcrec" becomes true at C1.
- `tests/ci/cloud_axes_shards.tsv`, `measured_axes.tsv`, `cloud_units_plan.py`,
  `fixtures/run_s8.green.txt`: re-keyed per batch (mechanical).
- `Makefile:153`: `make` builds `build/pcrec-harness`; no new dependency.

## 3. Per flag (bit, macro, readers, tests, spec, bench)

Readers are 1.2's rows (B direct, A carrier). Tests = files under tests/ naming
`-fno-<flag>` (command: `git grep -lE -e '-fno-<flag>([^a-z-]|$)' -- tests`;
union 131 files, `git grep -lE -f SP -- tests | wc -l`; 7 are `.rxt` COMMENT
lines, `git grep -lE -f SP -- 'tests/*.rxt' | wc -l`, left alone). Mech = rows
naming the spelling or macro (34 files, `grep -rlE -f SP tests/mech/sabotages |
wc -l`). Spec = tuning.md section (heading "(bit N)" -> "(internal key x<n>)",
R2) plus others.

| bit | flag | readers | tests / mech / pins | spec | bench (selfcheck lines; other) |
|---|---|---|---|---|---|
| 4 | possessify | B `emit_vm.c:10031`, `select_engine.c:711`; listing A10 | tests 17; Makefile, docs/testing.md; S92 S98 S217 | §2.1; ir_listing §3, match_api (`RX_VM_STRATS`), limits §7¶4 | list_axes.tsv only |
| 5 | revdet | B `select_engine.c:733` | tests 15; Makefile | §2.2 | list_axes.tsv only |
| 6 | counter | B `emit_vm.c:2492,3230,6853` | tests 18; Makefile | §2.3 | list_axes.tsv only |
| 7 | length-prune | B `emit_vm.c:10692`; literal `:10095` | tests 17; DIFFER_PINS 4 cells; Makefile; S59 | §2.4; match_api, ir_listing §3.1.2 | list_axes.tsv only |
| 12 | atomic-discharge | B `atomic.c:550`; KEPT `emit_dfa.c:3523` | tests 4 | §2.8 + §2¶3; cli.md §1.18 | list_axes.tsv only |
| 15 | premul-table | A1 `emit_dfa.c:6785`; A7 `tune.c:81`; A8 `compile.c:1504`; B `compile.c:1227`; FIT_TRACE `:2112` | tests 19; S249-S252 S634 S4172 S4230 S4231 S4251; tune-dial and ladder drivers | §2.13, §5.4; limits §8 | selfcheck 3; altwide NOTES |
| 17 | anchored-dfa | B `compile.c:397`; A2 `emit_dfa.c:12166` | tests 28; S190 S439 S741 S888 S890 S1073 S1824 | §2.15; match_api | selfcheck 1; adapter.py |
| 22 | start-pinned | A1 `emit_dfa.c:12105` | tests 10; DIFFER_PINS 4 cells; S221 | §2.19 | DENY_FLAGS; selfcheck 7; report.py |
| 23 | alt-island | A8 `compile.c:1560`; B `emit_vm.c:4436`; A10 | tests 11; Makefile; S1880 S1881 S1894 | §2.20; limits §8, §8.5¶1b | configs.toml `:661`; DENY_FLAGS; selfcheck 17 |
| 24 | cls-fold | A5 `clskit.c:855`; A10 | tests 7 | §2.22; match_api | configs.toml `:726,:732`; DENY_FLAGS; selfcheck 6 |
| 28 | vm-anchor-bound | A2 `emit_dfa.c:12074,12080`; A9 `facts.def:47` | tests 5; DIFFER_PINS 4 cells; S295 | §2.25; match_api, registry | selfcheck 3 |
| 29 | end-window | A2 `emit_dfa.c:11776`; A9 `facts.def:50` | tests 7; DIFFER_PINS 4 cells + `ASSERT_ZERO`; S295 S551 | §2.26; match_api, registry | selfcheck 3; adapter.py |
| 35 | ctx-node | A4 `ctxnode.c:177,265`; literal `:195` | tests 16; `registry_check.c:2119`; S342 S4423 | §2.32; cli.md | DENY_FLAGS; selfcheck 10 |
| 42 | view-edge | B `scanedge.c:666`; A10 | tests 5 | §2.37 | DENY_FLAGS; selfcheck 1 |
| 43 | run-overlap | A6 `memfn_sites.c:42` | tests 11; S267 S570 S571 | §2.38; match_api | DENY_FLAGS; selfcheck 2 |
| 50 | poss-ctx-follow | B `possessify.c:2248`; KEPT `emit_dfa.c:3524`; A10 | tests 7; `run_prechecks.sh` KEPT_ALWAYS | §2.44; §2¶3 | DENY_FLAGS; selfcheck 6 |
| 51 | poss-bref-first | B `possessify.c:2249`; A10 | tests 9 (reject table) | §2.45 | DENY_FLAGS; selfcheck 2 |
| 53 | start-width | A1 `emit_dfa.c:12112` | tests 12; S220 S227 | §2.47 | DENY_FLAGS; selfcheck 10 |
| 54 | start-landing | A1 `emit_dfa.c:12118` | tests 18; S220 S252 | §2.48 | DENY_FLAGS; selfcheck 10 |
| 56 | rev-end-onewalk | B `emit_dfa.c:15615`; A3 `:15634-15638`; literal `:15633` | tests 8; S772 S888 | §2.50; limits §8 | DENY_FLAGS; selfcheck 5 |
| DROP 45 | req-set-lead (alias) | `cli/main.c:1180`; `compile.c:2262-2283`; `lib/pcrec.h` macro; `axes.def:228`; `memfn/src/options.def:68-69,78` (comments) | tests 9; S462 S596 S1110 | §2.40; registry.md | DENY_FLAGS; selfcheck 3 |

Per-test-directory splits are rev 1's (unchanged; re-derive per flag with the
command). Spec mentions outside tuning.md: cli.md 1, ir_listing.md 2, limits.md
4, match_api.md 8, pattern_language.md 1 (§4.5¶1), registry.md 2, CLAUDE.md 1
(`git grep -cE -f SP -- docs/spec`); tuning.md 107 lines
(`grep -cE -f SP docs/spec/tuning.md`), of them 14 in §5.4
(`awk '/^### 5.4/,/^### 5.5/' docs/spec/tuning.md | grep -cE -f SP`; rev 1 said
1, r241 F13). Also `docs/guide/tuning-and-limits.md` (1), `cli/CLAUDE.md:12,18`,
`lib/CLAUDE.md:12-13`.

Bit 55: STAYS THE KIT'S (r241 F16 ruling): `lib/pcrec.h:1207` keeps its
sentence; C6 releases nothing. Free bits after C6: 59-63 plus the 21 freed =
26 (`grep -o 'PCREC_BIT([0-9]*)' lib/pcrec.h | sort -u` then count the gaps in
0..63 other than 55).

Per-flag extras: 15/23 are the proving pair (ladder/dial writers). 12/50: the
KEPT mask; `--engine=dfa` plus the denial must still REFUSE (tuning §2.8¶2,
§2.44¶2), now through the lever. 29: the denial is today the only field-usable
bisect for a suspected end-window miscompile; demoting moves it to
pcrec-harness (built by `make`, no install target): the rule's intended
consequence. 28/29: `facts.def` deny cells (A9).

## 4. pcrec-bench: a contract break (read-only at 98d87a23)

### 4.1 What breaks

- `testees/pcrec/adapter.py` `DENY_FLAGS` (12 of the 21: 22, 23, 24, 35, 42, 43,
  45, 50, 51, 53, 54, 56); the deny WORD joins the derived `testee_id`
  (`effective_denies`), and so does the harness token: re-spelling moves ids
  unless the words are kept stable (r241 F17).
- `HARNESS_LEVER_PINS = ("6a59f8296", "8ebbb8813")` (`adapter.py:4176`) is a
  CLOSED per-pin allowlist, and its refusal text (`:4839`) says the lever was
  "retired". No abi threshold can mark the demotion (goal 2: abi does not move).
- A LOCAL testee (`compiler = pcrec`, `$PCREC_LOCAL_FLAGS`) refuses any
  `--harness=`: the local tier cannot express a demoted deny at all.
- Two-deny testees: NONE today (0 of 64 `flags =` lines in
  `testees/pcrec/configs.toml` name two demoted spellings; 3 name one:
  `grep -E '^flags *=' testees/pcrec/configs.toml` counted per line against SP).
  Q4's one-lever-per-testee limit binds no current config.
- `tools/selfcheck.py`: 81 lines name a spelling (`grep -cE -f SP
  tools/selfcheck.py`). `configs.toml` `:661`, `:726`, `:732` (+ hints `:647`,
  `:709`).
- `testees/pcrec/list_axes.tsv` (450 lines): 37 lines match a spelling today
  (`grep -cE -f SP testees/pcrec/list_axes.tsv`); the build changes 26 listing
  rows (r241 F17: `cli_flag`, `deny_macro`, `deny_bit` = `x<n>` cells).
  `scripts/findings_tiers.sh` names no demoted spelling; the probe
  `docs/dev/measurements/probe_engabs_longsubject_match.py:292` does (bench-owned,
  scratch tier).

### 4.2 Draft inbox item (the manager sends it; one-file `[inbox]` commit)

> I-nn (pcrec to bench): [FLAG-DEMOTE] (D195, owner 2026-11-12). From pin P (the
> first main commit after the demotion lands; we will tell you the sha), 20
> deny flags stop being public options and become test-only levers of the
> second binary `build/pcrec-harness` (built by `make`, same libpcrec, same
> generated code). `-fno-X` -> `--harness=no-X` for X in possessify, revdet,
> counter, length-prune, atomic-discharge, premul-table, anchored-dfa,
> start-pinned, alt-island, cls-fold, vm-anchor-bound, end-window, ctx-node,
> view-edge, run-overlap, poss-ctx-follow, poss-bref-first, start-width,
> start-landing, rev-end-onewalk. `-fno-req-set-lead` is removed (use
> `--memfn=no-pres-set-lead`, byte-identical today). Default artifacts are
> byte-identical across P and the abi number does NOT move, so no abi threshold
> can find P. We suggest an OPEN-ENDED rule instead of extending
> `HARNESS_LEVER_PINS` by hand: at each pin, read that pin's own `--list-axes`
> `cli_flag` cell for the axis (it names `-fno-X` before P and
> `--harness=no-X` from P) and pick the binary by the cell's family. The LOCAL
> tier (`compiler = pcrec`, `$PCREC_LOCAL_FLAGS`) cannot express a demoted deny
> from P; it needs a local `pcrec-harness` path. Two-deny testees: none today
> (0 of 64 configs; 3 deny one), so the one-`--harness=`-per-testee rule binds
> nothing yet. What moves on your side: `DENY_FLAGS` (12 entries) and their
> testee_id words (both the deny word and the harness token feed the id: keep
> the WORDS stable), `configs.toml` `:661,:726,:732`, about 81 selfcheck.py
> lines, the `HARNESS_LEVER_PINS` refusal text ("retired" is wrong for these),
> and 26 rows of the `list_axes.tsv` archive at the first new pin (`deny_bit`
> reads `x<n>` for the 20). Please reply either way: when you can take the
> adapter change, and whether you want the harness binary path exposed by
> pin.sh.

### 4.3 Sibling family (r241 F21, PLAN)

A BOONIES plan row, filed at C0 with the D195 addendum: "[KIT-DENY-CLASS] class
the kit's 15 caller-facing `--memfn=no-*` `MF_OPT_DENY` rows under D195's
caller-effect rule; trigger: [ARV-10-ONE-DENY] opening or the next
`MF_OPT_DENY` row". The kit already answered (2026-12-15 19:00): ARV-10 is not
in flight and not planned before R-53/R-54; when it opens it takes the lever
channel, not an options row, so run-overlap is not re-published.

## 5. Rulings before the build go (R1-R5, re-checked at 26e1361ae)

| id | question | status |
|---|---|---|
| R1 | the lever fence | DISCHARGED by today's fence (Q2). Spec prose spelling-free (F14 (A) restates); the listing may name the lever. |
| R2 | tuning.md §2 "(bit N)" headings | Demoted headings read "(internal key x<n>)"; `run_axes.sh`'s cross-check (`doc_bits` vs `reg_bits`, `:382-386`; the header extraction is `:280-282`, `:256-268` is a comment, r241 F23) compares public bits with public headings AND internal headings with `PCREC_XAXIS` rows (and the manifest, 6.2). |
| R3 | `rx_info.flags` for 12 and 50 | drop from `kept` at C3; spec hunk only. |
| R4 | `emit_sweep.py --extra` both sides | resolve each side's spelling from its own `--list-axes` `cli_flag` cell; 16 DIFFER_PINS cells re-spelled (`:494-495,:500-503,:512-513` byte, `:547-548,:553-556,:565-566` utf8); `ASSERT_ZERO` `:645`. `--arms-ref-predates` is FORBIDDEN for demoted arms (r241 F6). |
| R5 | freed bits set by old callers | SUPERSEDED by r241 F18: masked at intake, spec hunk at C1; reserved-block registry rule (2). |

## 6. Order of work (commits for the build lane)

Every commit: `make strict` clean; the identity gate at 0 default movers;
`python3 scripts/m6read_check_sab_anchors.py`; validation per RUNS.md
(background, queue). `make test` at the end of each batch. `REACH_ONLY=1 bash
tests/mech/run_sabotage_matrix.sh` at EVERY batch over the rows the batch
re-aims (r241 F8; rev 1 said C1 only).

- C0 docs only: D195 addendum (R2-R5 dispositions as re-checked; no abi event
  per D207; no new column: the listing's `cli_flag` cell carries the lever;
  21 macros; 26 free bits, bit 55 the kit's), the [FLAG-DEMOTE] First-step line
  re-worded at landing, the BOONIES row (4.3), the ride-along register row 3
  update (below), the arm manifest committed (6.2). Run
  `python3 -I scripts/doc_census.py --emit` with the decisions.md line.
- C1 THE KEY TYPE + THE PROVING PAIR (premul 15, alt-island 23), one commit:
  `PCREC_XAXIS` + `#error` + the 8 includers' decisions + the generators; the
  FLAG-ACCESS types and primitives; `Ctx.xdeny`; `PcrecDenies` through
  `cand_select`/`DFA_SELECT`/clskit/memfn/fact gate (1.2 C: the compiler names
  the call sites); `PcrecDenyWrite` for ladder and dial; `FitSel.xdeny`;
  `PcrecEmitIn.xdeny` (compound); `PcrecHarnessOptions.xdeny` + the AXIS lever
  row + `harness_levers_check.py`; the listing renderers (1.4); `PfWhy` and
  the facts token; F18 intake mask + its spec hunk; `flag_access_check.py`
  (union, rules 2-3, accessor count, fixtures); run_axes/registry re-aim (6.2);
  the two macros out of `lib/pcrec.h`. Sabotage rows (each needs a witness
  that REACHES its site, [MECH-REACH]; ids at the build):
  - ladder `xdeny_or` write blanked (S634 re-aimed);
  - the ladder APPLY site skips `xdeny_or` (`compile.c:2912`'s successor; own row);
  - dial `xdeny_or` cell blanked;
  - `FitSel` built without `.xdeny` (witness `seq-premul-denied`: a ladder
    sequence where premul is lever-denied, so drop-premul must not fire);
  - part drops the carried effective set: needs a compound pattern whose SHELL
    takes drop-premul or drop-islands; the build lane searches the corpus for
    one (bounded census) and builds the witness, or records the row UNREACHED
    with the count that proves no compound shell reaches those rungs;
  - one row per converted evaluator (cand_select, DFA_SELECT, rev-end, look
    row, clskit, memfn, fact gate): the evaluator reads the public column only;
  - `cli_axis_apply` accepts `PCREC_XAXIS` rows (r241 F2): the registry
    check's shipped-binary rejection must go red;
  - BUILD-REFUSED rows (`SAB_EXPECT=BUILD-REFUSED`): a two-bit public `dm` in a
    `PCREC_AXIS` row (r241 F4); a `PCREC_XKEY` in a `PCREC_AXIS` row; an
    `axes.def` includer without `PCREC_XAXIS`; `pcrec_opt_has(cx->opt,
    PCREC_XKEY(...))`; `flags |= cx->xdeny`.
  Re-aim S249-S252, S634, S4172, S4230, S4231, S4251, S1880/S1881/S1894 and
  the dial/ladder drivers (`run_tune_dial`, `run_premul_table`).
  D27 spec-first CLI-contract author (ruled YES, small): after C1, from the
  spec hunks alone: the shipped binary refuses both spellings of each demoted
  axis; pcrec-harness's lever changes a witness artifact; default bytes and
  `rx_info.flags` unchanged, `-i` included.
- C2 batch A, direct VM/opt readers: 5, 6, 7, 42 (+ S59, mrl/counterk drivers,
  DIFFER_PINS length-prune cells, `emit_vm.c:10095` literal).
- C3 batch B, possessify/atomic: 4, 12, 50, 51, the KEPT change (R3),
  `run_prechecks.sh` KEPT_ALWAYS (12 and 50 leave it, per R3 and tuning §2¶3),
  `run_recursion_identity.sh`, atomic diff, reject table, `emit_vm.c:10037`.
- C4 batch C, DFA candidate tables: 17, 22, 53, 54, 56, 28, 29 (+ facts rows A9);
  `start_landing_movers.tsv`, DIFFER_PINS cells (R4), `ASSERT_ZERO`, S190
  S220-S227 S295 S439 S551 S741 S772 S888 S890 S1073 S1824, `emit_dfa.c:15633`.
- C5 batch D, tables outside DFA: 24 (clskit), 35 (ctxnode; `registry_check.c:2119`
  moves to the harness record; `ctxnode.c:195`), 43 (memfn; S267 S570 S571).
  The kit's answer is in hand (C5 clear).
- C6 the drop: 45 (alias, bit, `cli/main.c:1180`, `compile.c:2262-2283`, kit
  comment, §2.40, registry.md); the reserved-block registry rule replaces the
  retired-bit rule; `lib/pcrec.h` freed-position comment block; bit 55
  unchanged; `lib/CLAUDE.md:12-13`, `cli/CLAUDE.md:12,18`, `docs/testing.md`,
  `docs/guide/tuning-and-limits.md`.
- Last: the closing gate (r241 F13): empty for the 21 macro names AND the 21
  `-fno-` spellings over `lib/`, `docs/spec`, `docs/guide`, `README*`,
  `examples/`, and src/cli string literals (`grep -rnE "\"[^\"]*$SP" src cli`).
  Then the manager sends the bench item (4.2).

Spec hunks (D80), one per batch: tuning.md §2.N per flag (heading "(internal
key x<n>)"), §1 and §1¶3 (the engine-selecting class), the TOC, §2¶3 (KEPT),
§2¶4 table, §2.18/§2.29/§2.35/§2.57 cross-mentions, §4 (`pcrec_options`
mirror; F18), §5.4's 14 lines; cli.md §1.18; match_api.md and ir_listing.md
prose; pattern_language.md §4.5¶1; limits.md §7¶4, §8 rungs 0a and 6,
§8.5¶1b; registry.md (`x<n>`, the internal-key unit of the `|` convention,
`cli_flag` may name a test-only lever of pcrec-harness); facts_listing.md
§4.1.1¶2, §4.1.3¶2/¶5. `lib/pcrec.h` surviving comments that spell a demoted
flag: `:275`, `:283`, `:377`, `:675`, `:1228` (re-worded to name the axis).
Spec prose names no `--harness=` spelling.

Ride-along register row 3 (refusal table; `docs/dev/guide/architecture.md`
row 3 names [FLAG-DEMOTE] as its event; r241 F22): NOT CARRIED. The demotion
adds, removes and re-words no refusal arm (`prefilter_decision`,
`compile_driver`); the `--engine=dfa` refusals for 12/50 keep their arms and
are reached by a lever. Carrying it would widen an admin refactor into a
decision-family remodel. C0 updates the row's event to "the next force flag".
Rows 15 and 47 are carried as before (15: `xdeny` names its writer, the driver;
47: the memfn deny map stays one map).

### 6.1 Per-commit red/blind table (r241 F8, CHECKS-12 adopted)

| defect at commit | goes red | blind |
|---|---|---|
| an internal key in a public mask, walk or assert | the COMPILER (BUILD-REFUSED rows, built with default flags: only shapes that are ERRORS by default, r243 G3) | an explicit NEW integer cast: `flag_access_check.py` rule 3; a key in a facts.def deny cell: the G2 assert (BUILD-REFUSED row) |
| a key COMPARED with an integer (`key == bit`), or a struct member in a POSITIONAL table row | `make strict` only (pedwarn / -Wmissing-braces by default, r243 G1/G3) | the default build: hence `make strict` per commit and every touched table written designated |
| the shipped binary accepts a lever, or an old `-fno-X` survives | `axes_registry_check.sh` (both spellings, shipped binary) | none |
| a lever is a no-op (evaluator ignores `xdeny`) | 6.2 per-axis witness; the evaluator rows | none once 6.2 runs per batch |
| a lever differs from its old flag | 6.2 two-binary comparison | none on the corpus it sweeps |
| a default artifact moves | the identity gate (parent vs commit) | none |
| a demoted arm vanishes from a sweep | the arm manifest (6.2) | none |
| a check's population shrinks silently: `run_facts_checks.sh:268` (axes.def `"-fno-` parse, 45 -> 25), `run_prechecks.sh` [6b] (`:2232` floor 40, 51 -> 31), `run_arm_floors.sh` (one binary) | each re-aimed in its batch: derive from `PCREC_AXIS` + `PCREC_XAXIS` rows and run lever arms on pcrec-harness; the [6b] floor counts `-f` AND `--harness=no-` cells (51 today, 31 + 20 = 51 after; the alias is on no listing row) | until re-aimed: red at C2/C4 (run_arm_floors), silently weaker (run_facts_checks): hence the batch rule |
| a mech anchor drifts | `m6read_check_sab_anchors.py` (S393, S810, S282 named by r241) | none |
| a SAB_REACH probe spells a demoted flag on `$PCREC` (12 probes) | REACH_ONLY at every batch | until re-spelled to pcrec-harness in its batch |
| the reserved block gains a macro or a row | reserved-block registry rule (2) | none |

### 6.2 The lever's controls (r241 F6/F7)

- ARM MANIFEST: `tests/axes/xaxis_manifest.tsv`, committed at C0: the 20 axis
  NAMES (no spellings: `axes.def` is their one home) with the batch that
  demotes each. Checked per run: the `PCREC_XAXIS` row set == the manifest's
  demoted-so-far set == tuning.md's "(internal key x<n>)" headings (r241 F7).
  The identity gate's arm population is pinned: `ident_axes`
  (`scripts/emit_sweep.py:3752-3765`) derives today 50 `-f` arms from the
  shipped binary; it also derives `--harness=no-*` arms from the listing's
  `cli_flag` cells and runs them on pcrec-harness, and asserts public + lever
  arms == 50 through C5 and 49 after C6 (the alias leaves), so a spelling that
  leaves the shipped binary cannot shrink the gate silently.
- INTERNAL ARMS: the 20 lever arms run through `run_axes.sh`'s existing
  INTERNAL_ARMS runner (`tests/axes/run_axes.sh:1870-1891`, pcrec-harness),
  DERIVED from the `PCREC_XAXIS` rows, not hand-listed (r241 F7). PLAN (general
  form): fold `no-compound`/`no-min-width` into the same family; trigger: the
  next test-only deny lever.
- TWO-BINARY COMPARISON (goal 2 (b)), per batch: the parent commit's
  `build/pcrec -fno-X` against the batch commit's `build/pcrec-harness
  --harness=no-X`, `c-default`, `c-vm`, `emit-ir`, byte and utf8, over the
  identity corpus: byte-identical for every X the batch demotes. A build-lane
  instrument (its evidence directory), not a permanent suite: the old spelling
  dies with the batch.
- PER-AXIS WITNESS: each lever moves at least one witness artifact against the
  default (DIFFER cells cover 4 of the 20 today; the rest get one witness each
  from the axis's existing tests, found per batch).
- Per-commit gate command uses `--dumps-declared-rows` for the `--list-axes`
  rows the batch moves; the listing header stays spelling-neutral.

## 7. The three standing questions

1. Measurement regime: RELEVANT only as "no default artifact moves" and "a
   lever equals its old flag": byte comparisons, regime-free (same gcc, same
   corpus, parent vs commit). No timing.
2. Independent control: the lever is checked against the PARENT's public flag
   (two-binary comparison), which shares no source with the lever's code; the
   default against the parent's artifact (identity gate). Populations: the arm
   manifest (names, written by hand from D195's list, not derived) against the
   derived row set; `flag_access_check.py`'s union (58/57, floor 50);
   `run_axes.sh`'s hard-fail on an axis without a spelling (K35). The type
   barrier is checked by BUILD-REFUSED rows; each other sabotage row needs a
   reaching witness (REACH_ONLY per batch).
3. What moves when data is regenerated: `--list-axes` (26 rows' `cli_flag`,
   `deny_macro`, `deny_bit` cells), `tests/registry` pins, `tests/ci/*axes*.tsv`,
   the bench's `list_axes.tsv`, DIFFER_PINS spellings, tuning.md §2¶4, `--emit-facts`
   `deny:` tokens under a lever, and the comment text of lever-built artifacts
   (re-pins, D207). No default emitted byte, no stamp value, no abi number.

## Open questions (rev 2)

None blocks the build go. Two notes for the manager:
- F9's ruling names the internal population as "internal `PCREC_X_` keys"; under
  encoding (b) the internal keys are the `PCREC_XAXIS` rows (spelled
  `PCREC_XKEY(NAME)`), and the check reads those. Same population, same floor;
  confirm the re-reading if it matters.
- Q7's ruled figure "25 free with the tag" becomes 26: encoding (b) needs no tag
  bit. The landing re-states 21 macros, 26 free, bit 55 the kit's.

## Manager's rulings on rev 1 (2026-12-15, session 159; kept as ruled)

- Q1: ONE harness member `xdeny` and ONE new lever row KIND `AXIS` (spelling `no-<axis>`, resolved against `axes.def`'s tagged rows), `harness_levers_check.py` taught the kind. Reason: the spellings already have one source (`axes.def`); 20 BIT rows would be a second. The `deny=` VALUE alternative is declined (it breaks the `--harness=no-<axis>` spelling the bench message uses). [rev 2: "tagged rows" are the `PCREC_XAXIS` rows; the AXIS row carries no spelling, r241 F10.]
- Q2: R1 is discharged by today's fence (it no longer scans tests/). Spec prose stays SPELLING-FREE for harness levers: the spec names the internal key and says "a test-only lever", never `--harness=` text. [restated by r241 F14 (A): the listing may name the lever; the spec prose may not.]
- Q3: `-fno-long-lookaround-dfa` (bit 58) stays PUBLIC: the flip it denies is slower on named cells (D206 add. 5), so it meets "public only if it can be slower" (memory pcrec-flag-follows-caller-effect). No D195 addendum.
- Q4: bench-owned. The build lane greps the bench configs (read-only) for any testee that denies two demoted mechanisms; the inbox item states the one-lever-per-testee limit and the count found. [rev 2: 0 of 64 today, 4.1.]
- Q5: S1 is the set closed 2026-11-13 (85e1dd0ca); K38-2 landed dabbff190. Both prerequisites are met.
- Q6: [FLAG-DEMOTE] goes BEFORE any [FLIP-LOSSES] build (none started). Before commit C5 (the `deny_map`/`MF_D_*` touch) main asks the kit whether [ARV-10-ONE-DENY] is in flight; the build lane stops at C5 and reports if the answer is not in its rulings file. [answered 2026-12-15 19:00: not in flight; C5 clear.]
- Q7: the landing re-states the figures (21 macros; 25 free with the tag, 26 with bit 55 released) in the plan row and as a D195 addendum line. [rev 2: 21 macros; 26 free with no tag; bit 55 stays the kit's (r241 F16).]
- ~~`flag_access_check.py`'s MIN_BITS=50 floor: lowered in the same commit that removes the macros~~ SUPERSEDED by r241 F9: read the union; MIN_BITS stays 50.
