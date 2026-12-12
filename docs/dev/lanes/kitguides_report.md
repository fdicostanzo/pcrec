# kitguides report: memfn/ guides to the D209 shape

## Summary

All 10 memfn/ directory guides are converted to the D209 shape (purpose, one line per file, a NOTES.md pointer, "Editing here: read NOTES.md first"). Every old guide's text moved verbatim into a NOTES.md under a heading naming its old place. Only the 10 guides, 6 new or extended NOTES.md files and `scripts/check_claudemd_size.sh` (the 10 paths added to `is_converted`) changed. No code, no header comment and no emitted byte moved, so the identity sweep was not needed.

## Guides converted

Before to after, bytes, and where the old text went:

- `memfn/CLAUDE.md` 11500 to 2436; `memfn/NOTES.md`, heading "memfn/: CLAUDE.md before the D209 reshape". Keeps seven one-line binding rules (layers, option namespace, same-commit abi event, boundary, symbols, licence, stack bar), each pointing to NOTES.md.
- `memfn/src/CLAUDE.md` 12214 to 4728; `memfn/NOTES.md`, heading "memfn/src: CLAUDE.md before the D209 reshape". It goes to `../NOTES.md`, not a NOTES.md beside it, because C16 holds every file in `src/` to a PROVENANCE row (the old guide said so). All 19 window files, `targets*` and every other file are named, one line each.
- `memfn/include/CLAUDE.md` 11539 to 689; `memfn/NOTES.md`, heading "memfn/include: CLAUDE.md before the D209 reshape" (same C16 reason).
- `memfn/tests/CLAUDE.md` 11450 to 2248; `memfn/tests/NOTES.md` (appended), heading "CLAUDE.md before the D209 reshape". The six `G2*_REPORT.md` files are now named.
- `memfn/data/`, `data/cards/`, `data/sets/`, `docs/`, `tests/g2n/`, `tests/span_forms/`: each gets a new `NOTES.md` holding the old guide verbatim; the guide is purpose, one line per file, pointer.

PREMISE TEST: `scripts/check_claudemd_size.sh --all -v` before the lane listed these memfn/ guides as unconverted: memfn/CLAUDE.md, include, src (12214 B, over the 6144 target; 18 files unnamed: targets.c, targets.def, targets_c.def and 15 window_*.c) and tests (11450 B; six G2*_REPORT.md unnamed). The other six were within limits. Full list: scratch `premise.txt`.

## Verbatim check

Script `$PCREC_TMPDIR/scratch/kitguides/verify.py` compares every non-blank line of each old guide (from `git show HEAD:`) with the new guide plus its NOTES.md. Result: 309 verbatim lines present, 0 missing; the only lines not matched byte for byte are 12 headings and title lines, which I replaced (demoted one level, or the title quoted in the NOTES heading).

## Validation

- `scripts/check_claudemd_size.sh --all -v`: rc=0, 502 guides within limits, no memfn/ finding (all 10 now in `is_converted`).
- `make CC=gcc-16`: rc=0. `make CC=gcc-16 strict`: rc=0, clean.
- Identity sweep: not run, no header comment or code moved (nothing in `memfn/src` was edited).
- `python3 -I scripts/m6read_check_sab_anchors.py`: rc=0, "all anchors resolve" (1715 sabotages, 1795 anchor sites).

## Charter vs committed

- Chartered: rules about ONE file move into that file's header comment. Not done: every such rule stayed in NOTES.md, verbatim, under the old guide's heading. Reason: the charter allowed it where an anchor could move, and a comment edit in kit text buys nothing for the shape check; the rules remain findable from the guide's one-line "Editing here" pointer. A follow-up lane can move them.
- Not touched, now stale-ish: `tests/memfn/run_link_checks.sh` (an error string citing "memfn/CLAUDE.md, Compile-time stack"), `tests/memfn/proof_meta.h` (a comment citing "memfn/CLAUDE.md"). The cited text now sits in memfn/NOTES.md; both are code and out of scope.
- Rulings file `docs/dev/lanes/kitguides_rulings.md` was empty (0 bytes) at every re-read, including before this commit. Last entry applied: none.

## STATE AT HANDOFF

Committed on lane/kitguides. Rulings file last entry applied: none (file empty).

OWED: none.
