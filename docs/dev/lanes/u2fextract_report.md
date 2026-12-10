# u2fextract report

## Summary
Cut `docs/design/checkers_d27_extract.md` (12 promises P1-P12, 8 RUN example groups, refusals, 2 stated
divergences) at main `31fb0ea54`. Premise held: after `make` in the worktree, `build/pcrec-harness
--harness=product` compiles `a(?=bc)` to `RX_ENGINE "dfa"` (default: `vm`); `build/pcrec` refuses the
lever (`unknown option '--harness=product'`). About 150 cells were run three ways (lever, default,
libpcre2 10.46 via ctypes on the system libpcre2-8); every answer agreed, except the one stated
divergence (S1). Added the line to docs/design/CLAUDE.md. No src/cli/lib edit.
Notes for the manager: (1) the lookaround syntax needs `--features all`, without it the compile refuses
`requires module 'lookaround'`; the extract says so. (2) `--emit-main` searches from 0 only, so the
extract carries a 10-line public-API driver for start offsets. (3) the S1 divergence comes from the
owner's 12-02 ruling (owner.md `zero-count-accept: width`), not from a spec sentence; RUN shows pcrec
accepts `(?<=(?:a+){0}x)y` where libpcre2 refuses (error 125). (4) A product lookaround beside a
start-anchored lookahead is NOT excluded (only lookbehind is), matching tuning.md §2.32 row 2.

## Sources cut
checkers.md (Goals, In one page, 3.6-3.8, 6.1); tuning.md §2.32; registry.md §6¶3b; match_api.md
§3.1/§6.3.3/§6.3.4; facts_listing.md §4.1.2¶12; owner.md zero-count-accept entry. No disagreement
between checkers.md and the spec on a caller-visible fact; the cell values come from RUN, not either.
The design's size/cap sentences (3.7: states cap, fallback to VM under auto, refusal under dfa) were
confirmed by RUN at N=32.

## Promises
P1 lever test-only; P2 admission; P3 identical answers; P4 inadmissible keeps engine; P5 other VM reason;
P6 start offsets; P7 UTF (characters, byte offsets); P8 never-match (+ facts row, scan stamp); P9 size cap
and fallback; P10 start anchor beside lookbehind -> VM + message; P11 Unicode word boundary beside hosted
lookaround -> refusal; P12 default unchanged. S1 `{0}` divergence; S2 wording.

## Marks
Every worked example is RUN (observed on 31fb0ea54's build under the lever, the default and libpcre2).
No PROMISED cells. P-sentences without a table row are covered by the nearest RUN row; the
default-vs-before byte identity is RUN only as lever-less harness == build/pcrec output (same bytes but
the include line), not against a pre-change build.

## Leak check
grep of the extract for `src/`, `A_*`, prime, resolve, edge, adist, seed, primed, twin, checker-table,
node: two hits fixed (a "node" and a "twin" reworded). Remaining deliberate mentions: `RX_DFA_SCAN
"empty"` and `RX_ENGINE*` stamps (public, match_api.md); "checker products" as a phrase (the lever's
public name in --list-axes); the registry/tuning spec files cited name src paths, see the allowlist.

## Recommended cell ALLOWLIST (scripts/mk_d27_cell.sh)
- docs/design/checkers_d27_extract.md
- docs/spec/match_api.md, docs/spec/cli.md, docs/spec/pattern_language.md, docs/spec/limits.md,
  docs/spec/facts_listing.md, docs/spec/rxt_format.md, docs/spec/CLAUDE.md
- docs/testing.md only if the author needs the oracle (it cites internals; prefer the extract's section 1)
- NOT tuning.md / registry.md (they carry src/ paths and the internal alphabet; the extract quotes the
  one row it needs), nothing under src/, tests/, docs/dev/, other docs/design/.
- The author must RUN things without src/: the cell needs the PREBUILT `build/pcrec-harness` and
  `build/pcrec` binaries (built from 31fb0ea54 or later) copied in, plus python3 with ctypes and the
  system libpcre2-8.so.0. Scratch tools used here (cell.py, driver) live in the temp root, uncommitted.

## STATE AT HANDOFF
Rulings file empty; last R-n applied: none. Commits on lane/u2fextract: the extract, CLAUDE.md line,
this report. make test not run (doc lane). Nothing owed.
