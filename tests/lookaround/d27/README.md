# tests/lookaround/d27/ — the [M6.6.3] BLINDED corpus (D27)

Authored 2026-08-24 by a D27-blinded author (cell la27) from ONLY the
design extract (docs/design/la_d27_extract.md = lookaround_design.md
§2 + §7 + §10.1), la_oracle.py (libpcre2 10.46) and python3 `re`, per
docs/testing.md — never from src/ or tests/. 7 files, 457 blocks,
2,408 oracle-checked assertions; the author's own from-scratch checker
(checker.py, failing-direction-tested against four planted corruptions)
ran 0 failures. The generators (gen_matrix.py etc.) and checker are kept
for provenance; only the .rxt files are the corpus.

ACCEPTANCE (manager, without the author, per design §10.3 —
cells / failures / triage): first run 1,849 cases / 310 failed /
71 distinct compile failures; ALL failures were COMPILE failures — zero
answer mismatches, zero pcrec-wrong cells. Triage classes, all
corpus-wrong, fixed by the manager in place (the author's original is
preserved in the cell record within the journal):
1. `features` lines were placed BEFORE their `pattern` line; the harness
   attaches directives to the block already open (docs/testing.md:
   "given after its `pattern` line", features "block-scoped like
   `flags`"), so every list landed one block late — visible only at
   feature-transition boundaries. Mechanical move; no expectation edited.
2. Missing module names in feature lists (`classes` for \w,
   `assertions` for \A/\z, `atomic-groups` for possessive spellings) —
   rooted in the manager's brief naming only assertions/backrefs.
3. The `(?<=(a|ba))c` family asserted PCRE2's acceptance, but a grouped
   alternation is ONE top-level branch of width 1..2 — VARIABLE, refused
   by §2.5's ruled subset (G2: libpcre2 accepts). Converted to perr with
   the triage note inline — the exact boundary the design predicted
   readers would get wrong, caught by the acceptance in the predicted
   direction (a refusal, never a miscompile).
FINAL RUN: 1,819 cases / 0 failed / 0 compile failures / 0 pending-vm.
THE BLINDED CORPUS FOUND NO IMPLEMENTATION DIVERGENCE.

These files ride `make test` via the harness's recursive walk of
tests/. run_lookaround_diff.sh and run_expansion_diff.sh do NOT
enumerate this subdirectory (checked at landing); their population
guards are unaffected.

FLIPPED ([VLOOKBEHIND] stage 1, lane vlbbuild, manager ruling R1,
2026-11-06): the bounded variable-width rows pcrec refused and libpcre2
accepts now ANSWER — refusals.rxt's seven (`gen_refusals.py` emits them as
answer blocks over `VARLB_SUBJECTS`) and triage class 3's seven `(a|ba)`
blocks in spellings.rxt (the author's own `gen_spellings.py` answers,
restored). Every expectation is libpcre2 10.46's, spliced into the hand-
fixed files block by block (a whole-file regeneration would undo triage
class 1). The unbounded rows and the backreference rows stay refusals. The
checker's two `no 'features' line` reports on each file's FIRST block
predate the flip (it reads triage class 1's moved `features` lines one
block late).

FLIPPED AGAIN ([VLOOKBEHIND] stage 2, lane vlbbuild, 2026-12-01): the two
backreference rows of refusals.rxt (`(a)(?<=\1)x`, `(a|bc)(?<=\1)x`)
answer, the predicted stage-2 acceptances. `gen_refusals.py` emits them as
answer blocks over `VARLB_SUBJECTS` from libpcre2 10.46, spliced block by
block with `features` after `pattern` (triage class 1); the fixed-width row
is python-verifiable and carries no `# pcre2-only` mark.

STAGE 2 CELLS ([VLOOKBEHIND] stage 2, D27 author vlbd27, 2026-12-01;
wired by lane vlbbuild under R-2): `vlb2_match.rxt` (164 blocks) and
`vlb2_refuse.rxt` (107 `perr` blocks) were written blind from
docs/design/vlb_d27_extract.md (rev 5.4 cut); `vlb2_oracle.tsv` holds each
case's oracle (libpcre2 10.46, python `re` or HAND) and its promised refusal
SHAPE and OFFSET, which a `perr` line cannot carry: `python3 -I
vlb2_gen.py PATH/build/pcrec`, run in a scratch COPY of this directory (it
rewrites all three files), re-checks them. The answers ride test-corpus with
no expectation edited; the author's `description`, `tag` and `oracle`
lines are demoted to `# ` comments (the corpus has no head-bearing answer
files, and verify_rxt.py reads bodies only). Five chain blocks (D(2000), D(2001), D(5000),
S(2000), S(2001)) moved verbatim to
tests/known_fail/vlb2_chain_emit_size.rxt: stage 2 accepts them, but their
emitted C is past the size cap and gcc's budget. A re-run of vlb2_gen.py
regenerates them here; move them back out until that defect is fixed.
Disputed cells and the author's findings: docs/dev/lanes/vlbbuild_report.md.

P10 ZERO-COUNT CELLS (lane vlbfix2, 2026-12-02, the owner's ruling
"zero-count-accept: width": inside a lookbehind `{0}` counts as width 0).
Twelve `perr` blocks of `vlb2_refuse.rxt` (R010, R021-R029, R038, R053) are
withdrawn, and 16 `P10-zero-count` answer blocks are appended to
`vlb2_match.rxt` (now 180 blocks; `vlb2_refuse.rxt` now 95), written by the
lane, NOT by the D27 author: each is `# pcre2-only` (rxt_format.md §3¶3,
libpcre2 10.46 refuses every one with error 125, U28) and names its oracle,
python `re` or HAND (python `re` on the `{0}`-deleted reduction); vlb2_gen.py
holds them as its P10 section.
