#!/usr/bin/env bash
# tests/memfn/run_rows.sh — [MEMFN-ROWCON] N4 (`make test-memfn-rows`):
# the kit's ROW MANIFEST (tests/memfn/rows.tsv) against the kit's actual
# rows, each row's reach reason from the closed set, each row's text
# signature against its witness AND its control, and the floor file's shape
# (tests/memfn/row_floors.tsv). The checks and their controls are in
# rows_check.py's header; the floors themselves are held by the full census
# (docs/design/memfn/probes/rowcon/n2_report.py --floors), not here.
#
# The K35 floors below are LITERALS, sharing no source with the TSVs or the
# kit: a change that adds a kit row raises ROWS_FLOOR in the same commit; a
# change that adds a kit source file or a fixture may raise the others.
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
export LC_ALL=C
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
export ROWS_FLOOR=39       # rows of every table, 38 -> 39 on 2026-12-22 (lane keepbyte: `fd` row PL, 13 fd); COUNTED 38 on 2026-12-20 (lane lc1bfix, review r257 CONTRACT-3: R-55 LC-1b added the `pc` table's PC1, PC2, 36 -> 38; 12 arms + 4 runcmp + 8 fn + 12 fd + 2 pc), 36 on 2026-11-15 (lane mfindfix2, review r2 F14: lane mfind added fn-mfind, mfind-w16, mfind-w32 to fn, 33 -> 36; 12 arms + 4 runcmp + 5 fn + 12 fd before it; R-38 Part D: fd PD and fn fn-every-pos, 31 -> 33; M4 prep: pf_memchr_back; M7 prep: mismatch_inplace; R4e'.0: fn-pair, fn-memchr; R-13: vrun-w16, vrun-w32; R-15: precheck_assign_byte; R17-b' B1: the finder table's 19; R-26.6: RPT; B4': R0, R5 and R7 withdrawn, 20 -> 17; D172 S2 commit 6: D2 retired, 17 -> 16; D172 S3: RPT retired, 16 -> 15; code review r1 C1: PAIR, 15 -> 16; span_pick 1a: R3a, R3b, R4 deleted, 16 -> 13; span_pick 1f: R8, R1, R2 deleted, 13 -> 10; span_pick 1e: D-hors joined from window.c's Table D, 10 -> 11)
export KIT_SRC_FLOOR=15    # memfn/src/*.c (R17-b' B1: finder.c, formhash.c, terms.c; span_pick 1a: terms.c deleted, 17 files)
export FIXTURE_FLOOR=42    # tests/memfn/arm_fixtures.c fixtures (+2 ADVANCE, R4h prep; +5 pre-landmark-*, R-15; +2 pre-wide-*, R-38 Part D; +4 ofs-mfind*, lane mfind; +2 pctx-member*, R-55 LC-1b)
export ROW_MAP_PIN="wfD:D-hors wfD:D-one"  # row_map.tsv's lines (from_table:from_row): a literal, so a deleted or invented line is red (span_pick 1e, F3)
export CLASS_CASE_FLOOR=15 # rows_check.py CLASS_EXPECT's cases (R4h prep, check E)
CC="${CC:-cc}"
PCREC="$ROOT_DIR/build/pcrec"
if [ ! -x "$PCREC" ] || [ ! -f "$ROOT_DIR/build/libpcrec.a" ]; then
    echo "FAIL: build/pcrec or build/libpcrec.a is absent: run make first"; echo "checks passed: 0"; echo "checks failed: 1"; exit 1
fi
T="$(mktemp -d "${TMPDIR:-/var/tmp}/memfnrows.XXXXXX")"
trap 'rm -rf "$T"' EXIT
python3 "$ROOT_DIR/tests/memfn/rows_check.py" --root "$ROOT_DIR" --cc "$CC" --tmp "$T"
