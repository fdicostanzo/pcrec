# S238 — [K53-SELRETRY] THE DROP RUNG FIRES AND SAYS NOTHING.
#
# S237's sibling in the other direction, and the more dangerous of the two.
# The rung still works — the artifact ships, every answer is right — but
# `<PREFIX>_ENGINE_SEL` falls through to `"selected"`, so an artifact that is
# measurably slower than an unconstrained build (it pays `<prefix>_match`'s
# reverse pass, ~50% of the DFA's time on a matching subject) is
# indistinguishable from a compile where nothing unusual happened.
#
# THAT IS THE EXACT GAP [LIM-1] CLOSED FOR THE OTHER RUNG, one budget over
# (`docs/spec/match_api.md` §6.3's own account of it), and it is why this row
# is separate from S237 rather than a second hunk of it: S237's symptom is a
# REFUSAL and S238's is a silence, so their detectors are different lines. A
# check reading only "did it compile" passes S238 completely.
#
# WHAT SEES IT: `tests/codegen/run_anchored_match.sh` §6a's `wrongsel` arm,
# which asserts the value on each of the three witnesses that took the rung.
# §5's census ALSO fires, and by a different mechanism worth naming — the
# size-drop bucket is keyed on this very stamp, so with it gone the eight
# corpus artifacts fall back into the state-cap OVERFLOW bucket by
# elimination, breaking that bucket's ceiling of 0. The census was written
# that way for this reason: a bucket reached by elimination is one that will
# one day hold something else.
#
# RE-AIMED 2026-10-12 (lane b3build, D164 B3): SAB_COUNT 2 -> 3. The new
# `drop-end-mark` fit rung stamps size-cap-retry with the same cell line as
# the optional-contributor drop; the plant reaches all three retry-stamping
# rows, and the witness (`\p{L}` -e utf8) is unchanged.
# RE-AIMED 2026-10-28 (lane reqvm1rung, [REQRUN-VM]): SAB_COUNT 3 -> 4. The new
# `drop-handoff` fit rung stamps size-cap-retry with the same cell line; the
# plant reaches all four retry-stamping rows, and the witness is unchanged.
# RE-AIMED 2026-12-06 (lane k177fix, K177): SAB_COUNT 6 -> 7. The new
# `decline-dfa-size` row stamps size-cap-retry with the same cell line; the
# plant unstamps it too (its VM artifact then reads `selected`), and the
# witness and detector are unchanged. SAB_SUITES gained `fallbacktable` (k177fix2,
# review r183 CHK-4): on the decline's witness the plant is a silent move (ENGINE_SEL
# `selected`) that only fallbacktable's att-scdecl catches.
SAB_ID="S238-size-drop-unstamped"
SAB_FILE="src/core/compile.c"
SAB_SUITES="anchoredmatch fallbacktable"
SAB_DESC="an artifact rescued by the optional-contributor drop rung stamps ENGINE_SEL \"selected\", so a caller cannot tell it from an unremarkable compile and the census's size-drop bucket empties into the state-cap overflow one"
SAB_DOC_FIGURE="docs/spec/match_api.md 6.3's ENGINE_SEL table (§6.3.3¶3); docs/spec/limits.md 8's 'The optional-contributor drop' RE-POINTED 2026-10-13 (lane mechwit; same cause as S237): solo run DETECTED, reach:ok(2/2), anchoredmatch:10fail/18pass. SAB_COUNT 5 -> 6 (lane altfix, 2026-11-06, review r5 altcode CHK-8): the drop-islands row ([RUN-POS-SET] K139) carries the same cells line, so the plant unstamps every size-drop rung, that row included."
SAB_COUNT=7
# REACH: the row's detector rests on the drop rung producing this value at
# all. Same probe as S237 and for the same reason — if `\p{L}` stops taking
# the rung, both rows are certifying nothing.
SAB_REACH='"$PCREC" --no-captures --features all -e utf8 -p rx -o - --pattern "\p{L}\p{N}\p{Lu}" 2>/dev/null | grep -E "^#define RX_(ENGINE_SEL \"size-cap-retry\"|DFA_MATCH \"search-filter\")$"'
SAB_REACH_EXPECT='#define RX_ENGINE_SEL "size-cap-retry"
#define RX_DFA_MATCH "search-filter"'
# [TOUR-5] (2026-09-20) RE-AIMED, SAME INTENT, SAME ONE LINE REMOVED. The
# ladder moved out of `pcrec_select_engine` into `esel_of` (r61 F2), so `fit.`
# became `fit->` and the arm gained its own `: ` continuation column. The plant
# still deletes exactly the `size_drop_rung` disjunct and nothing else, so a
# drop-rung-rescued artifact falls through to `!cx->dfa_disabled ?
# ESEL_SELECTED` — the same "selected" silence the header describes.
# [DEC-FALLBACK] B5 (lane decfbB5, 2026-10-08) RE-AIMED, INTENT RE-VERIFIED.
# `esel_of`'s ternary is gone: ENGINE_SEL is the attribution walk's read of
# the fired T1 rows' cells, so "the drop rung does not reach the stamp" is
# now the two optional-contributor drop rows ([K53-SELRETRY]'s
# `drop-anchored` and `drop-premul`, SAB_COUNT=2: their cell lines are
# identical) carrying PASS cells. They still fire and still print their
# notes, but attribute nothing, so a drop-rung-rescued artifact falls
# through the walk to `selected`: the same silence. (`drop-prefilter`'s cell
# stays; S422/S423 own the [PF-DROP] rung.)
SAB_BEFORE='      .cells = { { ESEL_SIZE_CAP_RETRY, ESEL_SIZE_CAP_RETRY }, PFLW_PASS, NULL },'
SAB_AFTER='      .cells = { { ESEL_PASS, ESEL_PASS }, PFLW_PASS, NULL },   /* SABOTAGE S238 */'
# RE-AIMED 2026-10-29 (lane p1build, [LANDWALK] stage 1): SAB_COUNT 4 -> 5.
# The new `drop-landmark-walk` fit rung stamps size-cap-retry with the same
# cell line; the plant reaches all five retry-stamping rows (S1826 owns the
# new rung alone), and the witness is unchanged.
