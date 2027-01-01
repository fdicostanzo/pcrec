# tests/captures — capture-group expectation corpus

[M4.5a]. `.rxt` files here use the base format (`pattern`/`m`/`n`/`ms`/`ns`)
plus the two new line kinds it introduced: `g <slot> <start> <end>` (LIVE —
must be checkable against the current artifact) and `gp <slot> <start>
<end>` (PENDING-VM — may be beyond what today's DFA-only artifacts deliver).
Both attach to the most recently preceding `m`/`ms` case in the same block.
Full format spec, the population-accounting rule (`g` on an out-of-range
slot is a hard FAILURE, never a silent skip; `gp` on one is counted
separately and self-activates once the artifact's `RX_NCAPS` grows to cover
it), and the python-oracle tier: `../../docs/testing.md`, "Capture-group
expectations" section.

## Files

- `basic.rxt` — 14 `m`/`ms` cases (13 `m`, 1 `ms`) carrying 3 `g` (slot 0,
  live — every artifact delivers the whole match today) and 28 `gp` (slots
  1+, pending-VM until [M4.5]'s VM emitter lands) group expectations. Every
  value oracle-verified against python `re`'s `match.span()`; every
  whole-match span additionally checked against the real `build/pcrec`
  output before landing. Covers: sequential groups, an optional group both
  matching and not (RX_UNSET), a repeated capturing group's last-iteration
  span (PCRE2 leftmost-first priority), nested groups, alternation with
  exactly one branch's group participating, a zero-iteration group, an
  optional middle group, a three-way alternation/repetition mix, and one
  `ms` case pairing startpos with group attachment.

- `empty_iteration.rxt` — K128 (lane corefix, 2026-10-22): the empty-iteration
  rule at an unbounded repeat's LAST MANDATORY iteration. 22 patterns x 2
  routes (default, `engine vm`), every expectation libpcre2 10.46's (span and
  every group, every start position); the 12 patterns python `re` answers
  differently carry `# pcre2-only` (U21). WRITTEN by `gen_empty_iteration.py`
  — edit the case list there and re-run it, never the `.rxt` by hand.
- `gen_empty_iteration.py` — the generator above (libpcre2 through
  `docs/design/eng_brep_measurements/probes/pcre2_ctypes.py`, python `re` only
  to decide the `# pcre2-only` mark); `--check-pcrec BUILD/pcrec` runs the
  written file through the harness.

- `run_fixed_captures.sh` — groups a DFA artifact reports ([ENG-TDFA] U4c) against libpcre2 on every entry, and
  against the definition of `&`; run by `make test-anchored-match`. Its parts: `fixed_check.py` (the check: populations,
  floors), `fixed_cases.tsv` (hand-written patterns and refusals), `fixed_drv.c` (asks the artifact), `fixed_oracle.c`
  (asks libpcre2).
- `run_split.sh` — the VM-free search ([ENG-TDFA] U4d, `docs/spec/tuning.md` §2.63): its text beside the
  `-fno-vm-free-search` artifact's over the corpus, which patterns take it against a model that reads nothing of pcrec, the
  answers of both artifacts against libpcre2, its witnesses in a check build; run by `make test-anchored-match`. Its parts: `split_check.py` (the check: what is compared, floors),
  `split_cases.tsv` (hand-written patterns: form, stamps, records); `split_model.tsv` (by hand: the patterns the model
  cannot read); `split_unasked.tsv` (patterns the model calls fixed that are kept from its question, with the stamp that did it:
  a new corpus pattern of that kind adds its row, read first); `place_model.py` (how many byte values each place of a match
  admits, by libpcre2 alone: which patterns keep the forward scan, D257, temporary); `split_entries.c` (an artifact that exports the search
  alone); it asks through `fixed_drv.c` and `fixed_oracle.c`.
- `run_finish.sh` — the finish of moving groups ([ENG-TDFA] T1, T2, `docs/design/dfa_engine/tag_design.md`), read twice against
  libpcre2: its listing (`pcrec-harness --harness=finish-listing`) walked, and the `--engine=dfa` artifacts that hold it compiled
  and asked; run by `make test-anchored-match`, its whole populations by `FULL=1`. Its parts: `finish_check.py` (the listing,
  reach, and that the lever leaves its compile alone), `finish_replay.c` (its three walks), `moving_check.py` (the artifacts, their records held by `--harness=state-records`, through `fixed_drv.c` and `fixed_oracle.c`; the
  forced VM; the refusals), `moving_guard.c` (every entry at a start inside a character), `finish_pops.py` (the patterns, NAMED and DECLINED first), `finish_big.py` (28 large patterns).
- `moving.rxt` — groups that move: 21 patterns, the worked ones of that design; `run_finish.sh` runs it under `--engine=dfa`
  too. WRITTEN by `gen_moving.py` — edit the list there and re-run it.
- `run_span_store.sh` — the end of a span is stored as unsigned, so gcc does not join it with the start
  (`docs/design/dfa_engine/capture_repairs.md` §1): text, `-Wconversion`, gcc's machine code; run by
  `make test-anchored-match`. Its part: `span_store_check.py` (the witnesses and their controls).

## Conventions

Same `.rxt` conventions as the rest of `tests/` (see `../CLAUDE.md` and
`../harness/CLAUDE.md`), plus the `g`/`gp` extension. `RX_NCAPS` is read from
each block's generated `gen.h` by `tests/harness/run.sh`, not assumed — a
`g`/`gp` line's slot is checked against the ARTIFACT's actual delivered
count, not against the pattern's lexical group count (which the python
oracle in `verify_rxt.py` checks separately, unconditionally of the
live/pending distinction).

Maintenance: update this file when files are added/removed or their roles
change — in particular, once [M4.5]'s VM emitter lands and `RX_NCAPS` grows
past 1 for group-bearing patterns, the `gp` lines here will start
self-activating into real checks; note here if that changes which counts
are "live" vs "pending" in a way worth a fresh summary line.

## [M4.5d] D27-blinded author files (2026-08-15, R22)

- `priority_and_iteration.rxt`, `participation_and_zerowidth.rxt`,
  `structure_anchors_misc.rxt` — 85 m/ms cases + 145 group lines by the
  D27-blinded capture author (cell: match_api_m4.md + testing.md + binary
  only; python-derived, twice-verified; binary used accept/reject only).
  All gp by design (the author could not read RX_NCAPS without running
  the implementation); they self-activate per artifact. Landed 230/230
  green after whole-line comment normalization (testing.md's comment rule
  is whole-line only). Provenance + findings:
  docs/dev/reviews/2026-08-15-r22-m45d-capture-author.md.

## [M4.5e] close-lane coverage fill (2026-08-15)

- `classes_trie_bounded.rxt` — 11 m cases / 14 `g` (all LIVE — every pattern
  here is captures-default, so RX_NCAPS > 1 on every build this corpus runs
  against post-[M4.5b], unlike the `gp`-heavy files above which predate the
  VM emitter). A targeted assessment against the base-tier construct list
  found the corpus thin or absent in three places and filled ONLY those:
  bracket-expression classes inside a capturing group (`[a-z]`, `[^0-9]`,
  `\w`/`\s` — previously `\d` only), a multi-branch (4-/5-way,
  prefix-sharing) alternation under a capturing group (previously 3-way
  max), and a bounded-repeat capture case whose body is CHOICE-BEARING at
  the K19 replication cap (`PCREC_MAX_VM_REPEAT_COPIES=64`,
  docs/dev/known_issues.md) — every prior bounded-repeat capture case used a
  single-path body, which never replicates at any count. Caseless via `-i`,
  anchors `^`/`$`, and startpos were assessed and found already adequately
  covered (basic.rxt, structure_anchors_misc.rxt) — not repeated. Every
  case oracle-verified against python3 `re` (`tests/harness/verify_rxt.py`)
  and checked against real `build/pcrec` VM output before landing, same as
  basic.rxt's own convention. File's own header has the full assessment.
