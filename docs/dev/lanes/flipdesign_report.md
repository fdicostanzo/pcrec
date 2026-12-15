# flipdesign report: [FLIP-LOSSES] design of (b) the landmark-context filter and pcrec's side of (E)

Lane flipdesign (opus), 2026-12-15. Design only: no `src/`, `cli/`, `lib/` or `memfn/src/` edits. Deliverable:
docs/design/dfa_engine/flipcand_design.md rev 0 (PROPOSED). Tree T = 921f1eac6, code-identical to the arch note's
1f5c74b23. Compiles: 12 single compiles plus reads of the arch lane's 555 existing artifacts.

## Design summary

- (b) is ONE new pattern fact, the LANDMARK CONTEXT (LC). It is a list of per-offset byte sets at offsets -1..-w
  relative to the hit the PRE site ASSIGNs (the landmark's pattern position P), and every match satisfies it. It is
  defined relative to the LANDMARK, never the restart, so it is independent of K, priming and re-entry. That removes
  the spike's k = 1 defect class. For `(?<=ab)c?d`, LC = (-1 {b,c}, -2 {a,b}).
- Producer: the run walk (req.c), D168 add. 4's one producer. LC is the landmark occurrence's left extension: the
  left tail with its lookbehind guard plus the head positions before P. It adds ONE new row, the GAP UNION (a
  bounded gap joins as the per-offset union over its widths, and a position is kept only if every width constrains
  it). That row is the SUPERSET form add. 4 deferred "until a reader needs them". Only positive members are taken,
  so there is no absent cell. Negatives stay [CTX-FACTS-NEG]'s. That keeps the owner's "Negative lookarounds only
  veto at FINISH" uncrossed, and it is also what keeps the restart argument sound.
- Seam: branch B. LC is stated as a D172-shaped CONTEXT span (signed start, sets, all positions in the CORE, VERIFY
  NO) on the landmark presence entry, and the hit stays the ASSIGNed candidate. That is a kit SEAM event (KR-1). At
  most 8 positions are stated (`MF_MAX_BACK`), and any cut is a visible omission in an APPENDED MFPRES field. K, the
  landmark move and every re-entry are AS-IS, so RM-4 does not fire. RM-7 does not fire either: gen reads LC, a new
  walk output, not the item. If review disagrees, RM-7 is separable and rides first.
- H2: a written argument that every rejected hit holds neither a true nor an empty-past match's P-occurrence. The
  restart then lands at or before both first starts, which is the theory's premise. T-RESTART checks it with the
  restart bounded check (rscheck/rsoracle). The argument fails for absent-admitting (negative) members, which is
  one reason they are excluded.
- D186: LC is a FACT (no kind). The kit's "check the stated context at each hit" is a CHOICE row (KR-1). The M2.1
  delegation is a refactor (identity or a declared mover list). E's admission of seed states below 192 stay bytes
  is R-54 (2)'s CHOICE row. The verdict rule is frozen in the note: x1.044 cycles, x1.010 instructions, over five
  regimes (rare, dense, lit, random-like, 512-byte chunks), with scalar as the bar. A losing regime goes to the owner
  before any narrowing, and none is pre-designed.
- (E): the FIXED pcrec facts are the stay set from RM-5's primitive (owner MAIN), the SEED fact (RM-1's membership
  accessor), the D11 bound and the three soundness exclusions (stated, traced, never a pick). What pcrec emits per
  chosen state is unchanged. Per rulings R-1, DIS-1..DIS-5 (review r238) are left OPEN. The note gives a table of
  what pcrec's side needs under every listed reading (DIS-2: A not buildable as stated, then B, C, D; DIS-3: three
  readings, coupled to DIS-2). The image form is NOT designed: it is moot unless census C-E2 finds a mover, and then
  the owner's 2026-11-20 lean comes first.
- Fail-fast census for the go: C-b1 (LC population per consumer by a machine-reading instrument, plus the window
  hand-edit on the K3 representatives and the K > 0 handoffs, five regimes), C-E1 (run-length histograms at seed
  states, handed to R-54), C-E2 (walk-stuck members the per-state form leaves stuck). The stop rules are frozen in
  the note.
- Refactors the go lists: RM-5 (main's), RM-1, and R-b0 (NEW: one constructor for the landmark presence entry in
  `req_pres_spans`). Not fired: RM-2, RM-4, RM-7, P-2.
- Answer-risk tests: T-WIN (the K > 0 handoffs, a generated `(?<=L)G P` family, subject edges below 0 and below
  `lo`, UTF-8), T-RESTART, T-POP. Sabotage rows by name: `lc-relative-to-restart`, `lc-gap-one-width`,
  `lc-offset-shift`, `lc-keep-free-position`, `lc-core-off` (REACH-only), `lc-union-into-set`, `lc-trace-insert`,
  `stay-primitive-neighbour`, `seed-kind-all`.
- No public flag (`flip-flag-budget` open). (b) gets a `--harness=` test lever. No new stamp. Program bytes re-pin
  under D207 (B). The new PF_FACT `--emit-facts` row and, if `lkb-pos` moves, tuning.md §2.57's table are D80 spec
  hunks.

## Kit requests drafted

Full text in the note's "Kit requests drafted" section. The manager files them; none was written into memfn/docs/.
- KR-1 (new, or an R-53 amendment): a LANDMARK CONTEXT span on the PRE site's presence entry. A D172 span, start
  -w, all positions CORE, VERIFY NO; reads below `lo` and at or above 0 are legal; compose.c refuses it today. It
  asks for the vocabulary (R-53's statement read as a check?), the CHOICE row with per-regime evidence under
  `flip-recovery-bar`, `kit_pres_picks`' answer, and the trace.
- KR-2 (an R-54 amendment, to be filed only AFTER main rules DIS-1..DIS-5): pcrec's STAY-seam statement for (E) (the
  stay set, the seed fact, the bound, the soundness exclusions traced) and what it reads back, with bracketed slots
  for each DIS ruling. It includes today's numbers and the C-E1 delivery promise.

## Premise test

HOLDS. `build/pcrec -p rx --features all -e utf8 -o F --pattern P` for `(?<!.)x`, `(?<![^a])x`,
`(?<!(?i)[a-z])x` and `(?<![\x{0}-\x{10FFFF}])x`, parsed by `$PCREC_TMPDIR/scratch/flipdesign/stay.py`. The
non-`s0` seed state (state 1, premultiplied 13 or 8) self-loops on 127, 127, 52 and 128 of 256 bytes. No artifact
has a `_stay[256]` table. `pick_skip_states` (src/gen/emit_dfa.c 5505) takes a state only if `stay > bestcnt`, with
`bestcnt = 191` (5511, 5563), so all four are declined by the 192 rule. This matches the arch note's C28 exactly.

## Today numbers

- C-T1: the premise numbers above (command above).
- C-T2: `build/pcrec --features all --emit-facts --pattern P`. `(?<=ab)c?d` gives REQ_BYTE 100, HANDOFF 1.
  `(?<=abc)z` gives REQ_BYTE 122, HANDOFF 0. `(?<=xyz)a+xyz` gives RUN `78797a61@2`, HANDOFF -3. `b?(?<=ab)c` gives
  REQ_BYTE 99, HANDOFF 1. `(?<=item )done` gives RUN `646f6e65@0`, HANDOFF 0.
- C-T3: `build/pcrec -p rx --features all -e utf8 -o F --pattern '(?<=ab)c?d'`. The handoff moves back by one
  (`handoff_position -= 1`). For `(?<=abc)z` it moves back by zero.
- C-T4: `awk -F'\t' '$4=="handoff"' docs/dev/lanes/fliparch_evidence/pop_at_T.tsv | wc -l` gives 202. Of those,
  153 contain `(?<=` (150 without `(?<!`) and 49 contain no positive lookbehind. The K tally
  (`awk -F'\t' '$4=="handoff"{print $5}' ... | sort | uniq -c`) is 0: 177; 1: 6; 2, 3, 4: 1 each; -1: 1; -2: 4;
  -3: 9; -4: 2.
- C-T5: `python3 -I $PCREC_TMPDIR/scratch/flipdesign/seedcensus.py $PCREC_TMPDIR/scratch/fliparch2/ek` reads the 555
  artifacts at 1f5c74b23. It finds 266 primed machines. Best non-`s0` seed-state stay: 0 for 14, 1-31 for 229,
  32-127 for 17, 128-191 for 1, 192+ for 5. Artifacts with any `_stay[256]` table: 3. These are text greps over
  emitted tables, so the counts include forward machines only, with seeds read from the primed start-index column.
- The binary is the main tree's build/pcrec, built 2026-12-15 05:25, after bc8134b68 (the last code commit at or
  before T).

## Self-check

- Brief items: (1) (b) as a FILTER from the one producer, with the k+1 window: done (H1, the gap union).
  (2) (E) pcrec's side, with what it sends and what it needs back: done, and with R-1 every DIS is left OPEN.
  D186 kinds and per-regime plan: done. Census: done. Refactors: done. Answer-risk tests (soundness window,
  restart rule): done. Sabotage rows by name: done. Kit requests drafted: KR-1 and KR-2. No public flag. Nothing
  written to memfn/docs/ and no code edits.
- Known soft spots for the critic round. (a) RM-7 not firing rests on reading LC as a new walk output rather than
  a second reader of the item. (b) The gap-union row's exact accumulation inside req.c (which RbRuns field carries
  the left extension) is described by its semantics and worked examples, not by a field layout. The build lane
  places it. (c) The H2 argument is written but unproved until T-RESTART runs. (d) C-T5's machine census is a text
  parse of emitted tables (premultiplied detection), not a pcrec accessor.
- `python3 -I scripts/summary_lint.py --drift`: 2 summaries drift on [FLIP-LOSSES] (checkers_lookaround.md,
  search_kit.md). That drift is not this lane's: it comes from main's 921f1eac6 plan-row ruling line. This lane
  changed no plan row, no D entry, no spec and no cited file. It is left for main.
- Line cites of docs/spec use § numbers only. Plan rows are cited by tag.
- Unintended event: a heredoc with unquoted backticks briefly ran `more` in my shell. It was killed by
  `scripts/safekill` (pid 2575011). No file was changed by it.

## STATE AT HANDOFF

- STATE: delivered. Branch lane/flipdesign: the design note, this report, the dfa_engine CLAUDE.md line and the
  history index line, committed.
- Rulings file: R-1 applied (DIS-1..DIS-5 left OPEN with each reading's pcrec-side needs; RM-5 owner MAIN). Last
  applied: R-1.
- OWED: none. Scratch: `$PCREC_TMPDIR/scratch/flipdesign/` (stay.py, seedcensus.py, the compiles; safe to delete).
