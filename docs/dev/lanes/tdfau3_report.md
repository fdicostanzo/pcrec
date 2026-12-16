# tdfau3 — [ENG-TDFA] U3: the `group_offsets` fact, DARK

Lane tdfau3 (opus), 2026-12-15, branch lane/tdfau3 cut from main a244b66ae.
Design: docs/design/dfa_engine/fixcap_design.md rev 3, section 9 row "U3 the
fact (dark)", with sections 2.1-2.3, 4.1, 4.5 and r230 F2/F8; architecture
tdfa_arch.md rev 3. Rulings applied: R-1, R-2 (last: R-2).

## Unit

The `group_offsets` pattern fact: per capture group, first match of `dead`,
a FIXED pair (`S+k`/`E-k` endpoints, canonical spelling S where S-fixed),
or `tracked(<reason>)` with reasons `read:delivered`, `unset-path`,
`lookaround`, `repeated`, `width`, `read`, `start-reset`, `callout` (design
2.1; `verb` has no producer in pcrec). E1, sealed with the kind mask,
re-derived on the lowered tree at E2 (`pf_check_e1` refuses on
disagreement). `PF_KIND_LIVE_CAPTURE` is now DERIVED from the record (some
group not dead). Read by nobody but the `--emit-facts` listing: dark.

DESIGN DEVIATIONS (both ruled by the manager):
- R-1: the `no-group-offsets` lever row is NOT added here. The harness
  levers check's dead-lever arm fails a lever with no reader; U4's row 1 is
  its first reader. Carried on plan.md's [ENG-TDFA] U4 CARRIES line.
- R-2: `--emit-facts` cannot list a `.rxt` composition at this tree (a file
  operand refuses every query surface), so the delivered witnesses
  (`tracked(read:delivered)`) and the zerocall listing (`g1..g5 dead`, kind
  bit clear) are NOT asserted on the listing, and sabotage rows (9)/(10) are
  deferred to U4. Their ROUTES are asserted instead ([facts-groups] (c)):
  selfcall/sitecall `vm` 6 slots, plaincall `dfa` 2, zerocall `dfa` 6,
  zerocallplain `dfa` 2. The delivered arm IS built and exercised by every
  composition compile (the identity sweep's composition stream, 0 movers).
  Carried on plan.md's U4 CARRIES line.

## Changes

- src/opt/atomic.c, src/core/internal.h: the liveness walk's per-node arm
  `pcrec_live_arm` (NONE/GROUP/DELIVERS/PRUNE/BODY/SPINE), shared by
  `pcrec_has_live_capture` (one reader left: callout.c) and the fact walk,
  so the two cannot disagree on what is reached.
- src/facts/groups.c (new): `pcrec_group_offsets` — one O(n) walk
  (memoised per-node byte width; a cat's two running sums), the first-match
  row table `go_rows`, `pcrec_group_offsets_live`, `_equal`.
- src/facts/facts.h, facts_derive.h, facts.def, facts.c, kinds.c: the
  value types (anchor and reason X-lists), the row `group_offsets` (E1,
  core, no deny), accessor, E1 seal ask, E2 re-derivation and comparison,
  the one renderer (`g1=S+3..S+6;g2=dead;g3=tracked(width)`, `none`), and
  `pcrec_pattern_kinds` taking the live bit from the record.
- docs/spec/facts_listing.md: 1¶2 names the fact; new 4.1.2¶5b (value
  grammar, canonical spelling, byte unit, reasons in order). D80.
- tests/codegen/group_offsets_check.py (new) + run_facts_checks.sh
  section [facts-groups]: (a) the four manifest arms, (b) 21 hand rows from
  design 2.1, (c) five composition routes. [facts-e1]'s kind-bit count now
  reads only the `PF_KIND_ROWS` list (facts.h holds a second X-list of the
  same row shape).
- tests/rxtsource/fixtures/deliver_zerocall.rxtin (new): `zerocall`
  `x(?:(?&s=piece)){0}y`, `zerocallplain` `x(?:(?&piece)){0}y`.
- tests/mech/sabotages: S4546-S4551 (new); S174 re-anchored onto
  `pcrec_live_arm`'s prune line; tests/ci/cloud_mech_shards.tsv
  re-weighted (`make cloud-reweight KIND=mech`).
- docs/dev/plan.md: the two R-1/R-2 carries on [ENG-TDFA]'s U4 line.
- src/facts/CLAUDE.md, tests/codegen/CLAUDE.md: file lines (size-limited).

REGISTER ROW TEXT (fixcap_design.md 2.2, the four width derivations, for
the manager to write into architecture.md part 3 at landing): "WIDTHS
DERIVED FOUR WAYS (after [ENG-TDFA] U3): mrl.c per-node character interval;
the call graph's per-call minw/cwmax (characters); E3 `width`, the NFA byte
walk (kset.c); `group_offsets`' per-node BYTE width (src/facts/groups.c,
`go_width`). General form: one per-node width primitive with a UNIT column
(characters | encoded bytes, the encoding descriptor its declared input).
Not unified: one byte reader today (D77). Trigger: a second per-node
byte-width reader."

## Identity

`scripts/emit_sweep.py --ref a244b66ae --facts-declared-moves
group_offsets:row:>new`, population 8088 (+489 composition files):
- default: every stream movers=0 asymmetric=0; facts stream: the declared
  new row on all 7436 listed patterns and nothing else; all tag floors held;
  DELIVER witness OK. rc=0.
- `--extra=-fcomments`: every stream movers=0. rc=0.
- `--arms start`: every main stream movers=0; 46 arms x 2 streams over 6227 patterns, every arm's differ/stamp/refusal counts equal on both sides (the per-arm table, scratch sweep3/arms.tsv). rc=0 (the four floors re-pinned on main by u3floor hold).

No emitted byte moved: no abi event (D207).

KIND BIT. The facts stream compares the `kinds` row on every corpus
pattern (unchanged on all 7436). Census (scratch/fixcap3/census.tsv, 6508
rows, corpus + bench, each at its own encoding and flags): today's binary vs
U3's, 6004 compared (504 refused by both), `kinds` differ 0, and U3's
`live_capture` bit agrees with its own record (some group not dead) on all
6004. The deliver_*.rxtin targets: the composition stream's routes and
stamps are byte-identical (0 movers over 40 producing files, 94 artifacts),
and the kind bit's only reader is engine selection.

GROWTH CHECK, `(a)` x N under `scripts/watchdog -s 120 -m 4g`, the whole
compile (each refuses at the emitted-size cap after the fact is sealed):
N=2000 0.74 s, 4000 1.33 s (x1.78), 8000 2.22 s (x1.67), 16000 3.06 s
(x1.37). Today's binary on the same: 1.09, 2.33 (x2.13), 2.93 (x1.25),
3.89 s (x1.32). No ratio reaches 3: PASS. (Measured while the identity
sweep ran: the absolute times are noisy, the ratios are the judged figure.)

## Fact agreement

`tests/codegen/group_offsets_check.py` against the committed manifest:
census 820 rows, gate 43 (its 13 `unread` rows skipped, counted), selftest
19, witness 8: 0 failures, 8 NAMED:
- THREE MANIFEST ROWS ARE WRONG (hand table): `^\10(a)..(j)$`,
  `\10(a)..(j)` and `^\12(a)..(l)$`. The hand table reads the leading `\10`
  / `\12` as a backreference; PCRE2 reads `\NN` (NN >= 10) as a reference
  only when NN groups PRECEDE it, so it is octal 0x08 / 0x0A. libpcre2
  10.46 (tests/lib/p2probe.c) at byte: `^\10(a)..(j)$` on 08 `abcdefghij`
  gives g1 1..2 ... g10 10..11; `^\12(a)..(l)$` on 0A `abcdefghijkl` g1
  1..2 ... g12 12..13; `\10(a)..(j)` on `z` 08 `abcdefghij` g1 2..3 (start
  1). Exactly the C fact's all-`S+` offsets with no group read. The C fact
  is right; the manifest's three rows need correcting at U4's re-pin.
- FOUR GATE-ARM ROWS pcrec refuses at byte (`(?<_é>a)(?&_é)`, `(?<a٣>a)`,
  `(?J)(?<é>a)|(?<é>b)`, a 64-`é` name): non-ASCII group names without
  UTF; libpcre2 refuses all four at byte too (errors 142/162). The gate
  arm's model walked them anyway; they belong in the gate arm's REFUSED
  accounting (r230 F7, U4).
- ONE WITNESS ROW pcrec refuses: `a(*ACCEPT)(b)` (the `verb` reason;
  requires module 'verbs' — no producer, design 2.1).
Model vs C reason ORDER: the model checks `repeated` before the path
reasons; the C follows the design text (path reasons, then repeated). No
manifest row has `repeated`, so no row disagrees on it.

WHY MOVERS, the capture-plus-other-reason class (4.1, r230 F8): the 914
census patterns (`engine=vm`, WHY "capture group ...", `--no-captures`
still vm), classified from U3's listing by the U4 rule: (a) every group
dead or fixed, the WHY becomes the next row's text: 105; (b) g1 resolved
and a later group tracked, the offset moves to the first tracked group:
26; unchanged (g1 tracked): 783. ((b) reads "today's offset is group 1's",
`first_cap_pos`; a branch-reset pattern could differ — U4's census names
them by artifact.) Design 4.1's examples `x(a)(?!.*z)` and `(a)b(?R)?`
both list g1 fixed: class (a).

## Witnesses and sabotage

[facts-groups] hand rows (design 2.1's worked examples, byte and utf8),
manifest arms, routes. Sabotage rows (design section 9 numbering):
S4546 (1) S-endpoint off by one; S4547 (2) alternation not unset-path;
S4548 (3) repeat drops (count-1) x width; S4549 (4) utf8 class counted as
one byte (E2 invariance refuses); S4550 (8) lookaround reason dropped;
S4551 (11) start-reset dropped. (9)/(10) deferred to U4 (R-2).
S174 re-anchored. Local mech at 7d44239a0 (`run_sabotage_matrix.sh`, one
row each): S4546 facts 2fail/19pass DETECTED; S4547 2/19 DETECTED; S4548
2/19 DETECTED; S4549 3/18 DETECTED (the utf8 hand rows refused by the E2
seal, plus the manifest); S4550 2/19 DETECTED; S4551 2/19 DETECTED; S174
corpus 2fail/43pass, codegen 2fail/363pass DETECTED (its figure unchanged:
the plant now sits on the shared arm, so it reaches engine selection
through the derived kind bit). unexpected 0, undetected 0, unreached 0.

## Pins

`scripts/regen_pins.py --base a244b66ae` (under boxlock): `SUMMARY: lost=0, problems=0`; rxtsource, startset, d3 all `no change`; pin files vs HEAD no diff (the census counts `.rxt` corpus files and compiled fixtures, and the new `.rxtin` moved none).
`make cloud-reweight KIND=mech`: 90 shards hold 1724 ids;
`tests/ci/cloud_population.sh` green. No listing pin file exists beyond
the identity sweep's facts stream (declared move) and [facts-cli]/
[facts-complete] (row count from facts.def, passes).

## Checks run

- `make strict`: clean.
- `bash tests/codegen/run_facts_checks.sh`: 21 passed, 0 failed.
- `python3 scripts/m6read_check_sab_anchors.py`: all anchors resolve
  (1724 rows). `check_sab_reach_arms.py`: green. `check_sab_after_idents.py`:
  green. `make test-plan-lint`: green. `check_claudemd_size.sh --all`: green.
- emit_sweep x3 (Identity). Kind census and WHY-mover count (scratch
  script `scratch/tdfau3/kindcensus.py`).
- `AXES="--engine=dfa" SKIP_ORACLE=1 bash tests/axes/run_axes.sh
  tests/rxtsource/fixtures/deliver_zerocall.rxtin`: NOT RUNNABLE on this
  file, named. The axes harness refuses a source with no test blocks
  (`declared 2 target(s) but only built 0 — a target whose definition names
  no block in this file is exercised by nothing`; FATAL baseline rc=1), and
  every `tests/rxtsource/fixtures/` file is compile-only (deliver_forms.rxtin
  the same). 0 `UNDOCUMENTED refusal` lines. The fixture is exercised by
  [facts-groups] (c) (routes, NCAPS, the `s.kept` 4 / `s.other` 5 rows) and
  by the identity sweep's composition stream. Answer-level subjects for the
  {0}-call class belong with U4's route witnesses.
- `make test` (box queue job 100-tdfau3-test, at 4096cd3ff): RED, rc=2,
  6627 s. Red sections test-codegen, test-resource, test-cpset-structure,
  test-core, test-memfn-manifest, test-memfn-deleg, test-memfn-arch,
  test-memfn-forms, test-alloc. All were U3's own, and none is an answer
  or emitted-byte regression. Fixed at c0f80fa41:
  (1) eight population pins in tests/lib/populations.tsv go +1 for the new
  src/facts/groups.c (src_c, src_ch, srccli_c, srccli_ch, srccli_all,
  layers_c, srccli_files, src_chdef_nosites), each counted independently
  with `git ls-files`; this caused the stmt_writer, flag_access,
  scratch_builder walk, memfn manifest/deleg/arch/forms and arch-blind reds;
  (2) run_cpset_structure.sh [2b]: `go_class_width` reads the class
  intervals' END code points for the byte width (above the lowering, where
  a byte bitmap is wrong). It gets a FUNCTION-scoped `ALLOW_FN` entry with
  its reason; it renders no set;
  (3) scratch_builder L4: the walk's scope allocations now go into plain
  locals before the walk record is built;
  (4) alloc W6 (test-alloc and resource F6(b)): the exact pin on absorbed
  allocation failures, which K155's compound fallback answers by design,
  moves 1100 -> 1160 (of 1260). The fact's scoped walk allocates inside
  every part compile. Sustained failures are still 0 of 1260, and
  W1-W5/W7 are green.
  RE-RUN of exactly those nine sections at c0f80fa41 (`make -k`, under
  boxlock): 0 `*** [test-X] Error` lines; every section `checks failed:
  0`; alloc "every forced allocation failure was diagnosed, not aborted".
  The full make test at the final commit is the cloud `test` run below.

## Cloud runs

Dispatched as the last act, at the delivered code commit (the report-only commit after it changes nothing a run reads): `test`, `mechrows` (S4546-S4551, S174) and `axes`. At 92dbb9f46 (the code is c0f80fa41's; the two commits after it touch the report only). `git ls-remote origin 'refs/heads/cloud/tdfau3/*'`:

    92dbb9f468ec64aaee4390cd3707af17e2fcbf9d	refs/heads/cloud/tdfau3/axes/92dbb9f468ec64aaee4390cd3707af17e2fcbf9d-92dbb9f
    92dbb9f468ec64aaee4390cd3707af17e2fcbf9d	refs/heads/cloud/tdfau3/mechrows/92dbb9f468ec64aaee4390cd3707af17e2fcbf9d-92dbb9f.rows.S4546_S4547_S4548_S4549_S4550_S4551_S174
    92dbb9f468ec64aaee4390cd3707af17e2fcbf9d	refs/heads/cloud/tdfau3/test/92dbb9f468ec64aaee4390cd3707af17e2fcbf9d-92dbb9f


## Owed runs

None. The full `make test` at the delivered code commit runs in the cloud (above); the local run's red sections were re-run green.

## STATE AT HANDOFF

U3 is built and dark at the delivered tip. It has 0 emitted-byte movers in
all three identity sweeps. The kind bit is derived and equal on every
corpus and census pattern. The manifest agrees except for 8 rows, each
named (3 of them are wrong manifest rows, shown wrong by libpcre2). Six new
sabotage rows are DETECTED and S174 is re-anchored and DETECTED. The
growth check passes. The red make test sections are fixed and green on
re-run. Deviations, both ruled: the lever row (R-1) and the composition
LISTING asserts plus rows (9)/(10) (R-2), both carried on plan.md's
[ENG-TDFA] U4 line. Also for U4: correct the manifest's three
`\10`/`\12` rows at its re-pin. Move the gate arm's four byte-refused
non-ASCII-name rows into its REFUSED accounting (r230 F7). Axes on a
subjectless fixture is not runnable, so answer-level {0}-call subjects ride
U4's route witnesses. The register row text for the four width derivations
is in Changes. Last ruling applied: R-2.

OWED: none
