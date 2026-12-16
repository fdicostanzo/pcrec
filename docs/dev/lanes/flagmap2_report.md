# flagmap2 report: [FLAG-DEMOTE] build map rev 2 from review r241

Lane flagmap2 (opus), 2026-12-15. Branch lane/flagmap2 (= lane/flagmap + main
8b09c1121 merged, tip at launch 26e1361ae). Design only: no src/, cli/, lib/,
tests/ edit. Deliverable: `docs/design/flag_demote_map.md` rev 2.
Scratch regexes (under `$PCREC_TMPDIR/scratch/flagmap2/`): `RX` = the 21 macro
names, `SP` = the 21 `-fno-` spellings (both spelled out in the map header).

## Summary

Rev 2 disposes all 23 r241 findings as the manager ruled. The heart (F1/F3/F4,
one class: an internal key encoded into the public 64-bit word is read as bits
by mask, walk, compare and assert primitives) is removed by CHANGING THE
ENCODING (option (b)), not by patching consumers: an internal key is now
`PcrecXKey`, the ADDRESS of its own `axes.def` `PCREC_XAXIS` row, and the
internal word is `PcrecXSet`, a one-member struct. Neither can be OR-ed,
AND-ed, compared with or passed as a `uint64_t`, so the compiler refuses every
mix (int-conversion is an error since gcc 14; `make strict` covers older gcc).
The remaining gaps are explicit casts (closed by the existing single-bit
`_Static_assert`, a new facts.def assert and a new `flag_access_check.py` rule)
and an evaluator that ignores the new member, which only makes a TEST lever a
no-op and is caught by the per-axis lever witness. Separate row macro
`PCREC_XAXIS` + an `#error` in `axes.def` force each of the 8 includers to
state what an internal row means; `axis_bits` and `cli_axis_apply` define it
empty, which removes F1 and F2 by construction. Bit 63 is no longer reserved:
26 free bits after the build (bit 55 stays the kit's). A resuming agent reads
the map's "Changes since rev 1", section 1.0 and section 6.

## Premise test

REPRODUCED by reading at 26e1361ae: `src/gen/emit_dfa.c:3527-3530`

    const uint64_t axis_bits = 0
    #define PCREC_AXIS(dm, df, fm, ff, defst) | (uint64_t)(dm) | (uint64_t)(fm)
    #include "core/axes.def"

ORs every row's `dm`. With rev 1's `PCREC_X_NO_POSSESSIFY = PCREC_XTAG |
PCREC_BIT(0)` (n in 0..22 assigned from 0), bit 0 lands in `axis_bits`; rev 1's
`& ~PCREC_XTAG` filter removes only bit 63; `strategy_denials` (`:3531-3532`)
then contains bit 0, which is `PCREC_CASELESS`, and `:3534`'s
`pcrec_flags_without(cx->opt->flags, strategy_denials)` drops `-i` from
`.flags` on every artifact (today `-i 'abc'` gives `.flags = 1ULL`, r241
CONTRACT lens). F1 holds. The census command
`grep -rn '#include "core/axes.def"' src cli` gives 8 includers at HEAD
(cli/main.c 1, compile.c 2, axes_dump.c 3, facts_dump.c 1, emit_dfa.c 1), as r241
said.

## Finding by finding (F1-F23)

- F1 (FIX-NOW): removed by the encoding. `axis_bits`' includer defines
  `PCREC_XAXIS` empty; a pointer key cannot be OR-ed into a mask (compile
  error); FIT_TRACE, `pcrec_memfn_deny_flags` and `emit_dfa.c:14035`'s OR are
  refused and rewritten (map 1.0, 1.2 A6/A8/C). Rev 1's "Why tagged keys" is
  replaced by 1.0.
- F2 (FIX-NOW): `cli_axis_apply`'s `PCREC_XAXIS` is empty, so neither binary
  accepts a lever there; the AXIS lever arm is the only path; the registry
  check asserts the shipped binary rejects each new `--harness=no-X` and each
  old `-fno-X`; a sabotage row makes `cli_axis_apply` accept XAXIS rows (map 2,
  6 C1).
- F3 (FIX-NOW): renderers take `(deny, PcrecXSet)`; the public part renders as
  today, each internal key is one unit rendered from its row (`PCREC_XKEY(NAME)`,
  `x<n>`, lever cell); registry.md's `|` convention says so; re-sized to ~30
  lines (map 1.4).
- F4 (FIX-NOW): the single-bit `_Static_assert` (`compile.c:117-124`) stays as
  is and now also REFUSES an internal key pasted into a `PCREC_AXIS` row (a
  cast address is not an integer constant expression); its includer gains an
  XAXIS index assert; BUILD-REFUSED rows plant a two-bit public `dm` and an
  XKEY in a PCREC_AXIS row (map 1.1, 6 C1).
- F5 (FIX-NOW): `cand_select`, `DFA_SELECT`, clskit, memfn and the fact gate
  take `PcrecDenies` (public word + internal set), so the compiler names all 24
  `cand_select` calls (30 grep lines less prototype, definition, 4 comments),
  the composed words (`:10268`, `:13336`, public keys only), the NULL-cx path
  (`:12522`), `dfa_form_derive`'s copy (`:14486`), the trace twin
  (`cand_eval_flags[]`, compare `:13312` via `pcrec_denies_eq`) and
  `cand_ask_check`. Rule stated: xdeny lives on Ctx, never on opt (map 1.1,
  1.2 C).
- F6 (FIX-NOW): arm manifest (`tests/axes/xaxis_manifest.tsv`, 20 names), the
  ident gate's arm count pinned (50 through C5, 49 after C6) with lever arms
  derived from `cli_flag` cells and run on pcrec-harness; per-batch two-binary
  comparison (parent `-fno-X` vs HEAD `--harness=no-X`, c-default/c-vm/emit-ir,
  byte and utf8); `--dumps-declared-rows` per commit; header spelling-neutral;
  `--arms-ref-predates` forbidden for demoted arms; test-codegen dropped from
  goal 2 (map GOALS, 5 R4, 6.2).
- F7 (FIX-NOW): the 20 arms run through run_axes' existing INTERNAL_ARMS runner
  (`:1870-1891`), derived from XAXIS rows; XAXIS row set == manifest == tuning
  internal headings; PLAN row text for folding no-compound/no-min-width (map 6.2).
- F8 (FIX-NOW): `registry_check.c:2119`, `run_facts_checks.sh:268`,
  `run_prechecks.sh` [6b] (`:2232`) and KEPT_ALWAYS (`:2236`, at C3),
  `run_arm_floors.sh`, mech anchors S393/S810/S282, 12 SAB_REACH probes, the
  retired-bit rule (replaced by the reserved-block rule) are placed in their
  batches; REACH_ONLY at every batch; the per-commit red/blind table adopted
  (map 6, 6.1).
- F9 (RULING AMEND applied): union population (pcrec.h keys + XAXIS rows),
  MIN_BITS stays 50 (58 today by `python3 -I tests/core/flag_access_check.py`,
  57 after C6); rule 2 as "`.bits` outside the block", rule 3 casts; masked
  accessors join rule 1; new accessors counted; MUST_FLAG/MUST_PASS fixtures
  (map 1.1). Note under Open questions.
- F10 (FIX-NOW): the axes.def cell is the spelling; the AXIS row carries none,
  matches by exact strcmp after every BIT/VALUE row, -1 on no match; clause (3)
  checks the 20 spellings against every lever spelling incl. `no-compound`/
  `no-min-width`; self-test plants (map 2).
- F11 (FIX-NOW): 1.3 items 3-4 corrected (dial reaches parts via `o = *parent`;
  only the ladder set needs a carrier; `fit_islands_applies` reads no flag,
  FitSel.xdeny is premul's alone); APPLY-site row; `seq-premul-denied` witness
  and FitSel row; compound ladder witness built or UNREACHED with its count;
  one row per converted evaluator (map 1.3, 6 C1).
- F12 (FIX-NOW): `PfWhy` stores the whole public mask plus the internal key;
  facts_listing.md §4.1.1¶2, §4.1.3¶2/¶5 hunk, spelling-free (map 1.2 F, 1.4).
- F13 (FIX-NOW): hunk list extended (pcrec.h `:275,:283,:377,:675,:1228`;
  tuning §5.4's 14 lines, TOC, §1, §1¶3, §2.18/2.29/2.35/2.57; five src
  literals); closing gate on the 21 spellings too, over lib, docs/spec,
  docs/guide, README*, examples, src/cli literals (map 1.4, 6).
- F14 ((A) applied): listing's `cli_flag` may name the lever, the `--harness=`
  prefix marks it test-only, registry.md says so; spec prose spelling-free;
  superseded body lines struck (map 0, 1.4, 5 R1, rulings annotation).
- F15 (DOC): D195 addendum in C0 (no abi event per D207, no new column); First-step
  line re-worded at landing; stop rule restated (a moved default is a defect,
  a moved lever-built pin a re-pin) (map 0, 6 C0).
- F16 (ruling applied): no bit 55 release; bit 55 the kit's; free count 26 (no
  tag bit under encoding (b); 25 under the withdrawn tag) (map 3, Changes 2).
- F17 (FIX-NOW): inbox item rewritten: open-ended per-pin `cli_flag` rule, the
  local tier named, two-deny testees "none today" (0 of 64 flags lines; 3 deny
  one), both id inputs named, "retired" text flagged, 26 listing rows (37
  archive lines match a spelling today, `grep -cE -f SP
  testees/pcrec/list_axes.tsv`) (map 4).
- F18 (FIX-NOW): `defo.flags &= PCREC_FLAGS_KNOWN` at intake
  (`compile.c:2194`), KNOWN internal and held equal to the parsed key set;
  spec hunk (match_api rx_info.flags, tuning §4) at C1; reserved-block registry
  rule (map 2).
- F19 (FIX-NOW): one `PcrecDenyWrite { flags_or; xdeny_or }` for ladder and
  dial, one apply; the dial keeps its public half (map 1.3).
- F20 (FIX-NOW): `PcrecEmitIn.xdeny`; CompPart narrowing NOTED with trigger
  (map 1.3 item 4).
- F21 (PLAN): BOONIES row text given, filed at C0; kit answer recorded (map 4.3).
- F22 (DOC): register row 3 NOT CARRIED with reason; its event updated at C0
  (map 6).
- F23 (DOC): Ctx.opt swaps `emit_dfa.c:13368/13398` added; run_axes extraction
  `:280-282` (`:256-268` a comment); clskit `:726,809` no change; FitSel opens
  `:904`; the check's population is 58 distinct keys -> 57 union (62 -> 41 counts
  header lines) (map 1.1, 1.2 A5, 5 R2, GOALS 1).

## Key encoding decision

Choice (b): a separate key type the compiler refuses to mix, chosen because it
removes the class rather than enumerating it. Census at 26e1361ae (commands in
map 1.0): 8 `axes.def` includers; 11 explicit-cast lines over 2 tables; 4 other
OR-of-keys masks; 3 per-bit/lowest-bit walkers; 1 whole-word compare; 11 key
carriers holding a demoted key (73 non-comment `RX` lines). Under (a) about 26
consumer sites must stay key-aware by vigilance, every miss silent and landing
on a public bit (goal 2). Under (b) about 40 sites are edited (rev 1's ~35-40
plus ~15 carrier/projection members, within the stop rule), each named by the
compiler; the uncovered shapes are explicit casts (assert + check rule 3) and
"evaluator ignores the member" (a test-lever no-op, caught by the per-axis
witness). Key = `const PcrecXAxis *` because an address constant is a valid
static initializer under ISO C (a struct compound literal is a GNU extension
that `make strict` could flag) and NULL gives designated-init "none" for free.

## Open questions

No stop condition hit; none blocks the build go.
1. F9's ruling says "internal `PCREC_X_` keys"; under (b) the internal keys are
   the `PCREC_XAXIS` rows (`PCREC_XKEY(NAME)`) and the check reads those. Same
   population and floor; confirm the re-reading if it matters.
2. Q7's ruled "25 free with the tag" becomes 26 (no tag bit). The landing states 26.
3. The encoding is a design change the r241 rulings permitted but no critic has
   seen: the planned one-critic readiness re-check (sections 1.1-1.4, 2, 6)
   should include 1.0.

## STATE AT HANDOFF

Rulings file `docs/dev/lanes/flagmap2_rulings.md`: empty at launch and at each
re-read; last R-n applied: none. Committed on lane/flagmap2: the map rev 2 and
this report, plus this report's line in the lanes history index
(docs/dev/history/claude_md/docs__dev__lanes.md, N-1/D149). No runs owed
(design only).

OWED: none
