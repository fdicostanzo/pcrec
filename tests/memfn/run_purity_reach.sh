#!/usr/bin/env bash
# tests/memfn/run_purity_reach.sh — THE PURITY HARNESS's per-row REACH table
# (span_pick unit 1d fix, review 2026-11-05-r1 F1; run by run_finder.sh).
#
# For every row of tests/memfn/purity_rows.tsv: a COPY of memfn/src has that
# row DROPPED unconditionally (the family file holding its text, one text
# replaced, exactly once across the family list), is
# built with the fixture driver, and its `--purity-control` print is compared
# with the unplanted build's. REACH rows must MOVE some reply (the harness
# sites reach the row); UNREACHED rows must stay equal (a row that cannot
# move a reply by construction, with its reason). Either deviation is red.
# The table's ids are also held EXACTLY to the family's row ids (the
# population, read from the family list `window*.c kit_pick.c kit_pos.c`,
# window_split.md §7.4): a new row without a line here reads red.
#
# usage: run_purity_reach.sh ROOT WORK CC FX     (FX: the unplanted driver)
# Prints `ok`/`FAIL` lines and `checks passed:`/`checks failed:` counts.
set -u
export LC_ALL=C
ROOT=$1 WORK=$2 CC=$3 FX=$4
. "$ROOT/tests/lib/list_files.sh"    # pop_pin: EXACT population pins (D209 item 4; tests/lib/populations.tsv)
TSV="$ROOT/tests/memfn/purity_rows.tsv"
W="$WORK/preach"
mkdir -p "$W/obj"
tp=0 tf=0
ok()   { echo "ok   purity reach: $1"; tp=$((tp + 1)); }
fail() { echo "FAIL: purity reach: $1"; tf=$((tf + 1)); }

# THE POPULATION: the family's row ids, found in its tables (window_split.md
# §7.4: the family list, so a split file's rows stay counted).
fams=$(cd "$ROOT/memfn/src" && ls window*.c kit_pick.c kit_pos.c 2>/dev/null)
winf=(); for f in $fams; do winf+=("$ROOT/memfn/src/$f"); done
{ grep -hoE 'WF_CT_A\([a-z_]+, *"[^"]+"' "${winf[@]}" | sed 's/.*"\(.*\)"/\1/'
  grep -hoE 'WF_CT_M\([a-z_]+, *"[^"]+"' "${winf[@]}" | sed 's/.*"\(.*\)"/\1/'
  grep -hoE '^    \{ [0-9], "C-[^"]+"' "${winf[@]}" | sed 's/.*"\(.*\)"/\1/'
  # plan_frame.md 3.0b: Table E's rows (wf_erows), the renderer tables' rows
  # (skeleton RK_, search RB_, stream RS_, check RC_, fused RF_), the search
  # support rows (wf_support, `support:PICK`) and Table S's rows (wf_srows)
  grep -hoE '^    \[E_[A-Z]+\] += \{ [a-z_]+_holds' "${winf[@]}" | grep -oE 'E_[A-Z]+'
  grep -hoE '^    \[R[KBSCF]_[A-Z_]+\] += \{' "${winf[@]}" | grep -oE 'R[KBSCF]_[A-Z_]+'
  grep -hoE '^    \{ "[A-Z_]+", +FF_[A-Z_]+, +WF_ST_' "${winf[@]}" | sed 's/^    { "\([A-Z_]*\)".*/support:\1/'
  grep -hoE '^    \[ST_[A-Z]+\] += \{ "' "${winf[@]}" | grep -oE 'ST_[A-Z]+'
} | sort > "$W/ids.src"
grep -v '^#' "$TSV" | cut -f1 | grep -v '^+' | sort > "$W/ids.tsv"
if [ -s "$W/ids.src" ] && cmp -s "$W/ids.src" "$W/ids.tsv"; then
    ok "the table covers exactly the family's $(wc -l < "$W/ids.src") rows"
else
    fail "purity_rows.tsv and the family's rows differ: $(diff "$W/ids.src" "$W/ids.tsv" | grep '^[<>]' | tr '\n' ' ')"
fi

"$FX" --purity-control > "$W/base.ctl" 2>&1
[ -s "$W/base.ctl" ] || fail "the unplanted control printed nothing"

# the kit built once; a plant rebuilds the one file holding its row's text
mkdir -p "$W/src"
cp "$ROOT"/memfn/src/*.c "$ROOT"/memfn/src/*.h "$ROOT"/memfn/src/*.def "$W/src/"
built=1
nkitc=0
for s in "$W"/src/*.c; do
    "$CC" -std=gnu11 -O1 -I"$ROOT/memfn/include" -I"$W/src" -c -o "$W/obj/$(basename "${s%.c}").o" "$s" || built=0
    nkitc=$((nkitc + 1))
done
pop_pin kit_src_c "$nkitc" || built=0    # the kit copy holds the whole .c population, EXACT; names the counts, then the build line below reads red
"$CC" -std=gnu11 -O1 -I"$ROOT/memfn/include" -c -o "$W/fixture.o" "$ROOT/tests/memfn/arm_fixtures.c" || built=0
[ "$built" -eq 1 ] || { fail "the base kit and fixture do not build"; echo "checks passed: $tp"; echo "checks failed: $tf"; exit 1; }

NEVER='static int pur_never_x(const wf_x *x) { (void)x; return 0; }
static int pur_never_d(const wf_dec *d) { (void)d; return 0; }
static int pur_never_v(const void *x) { (void)x; return 0; }
static int pur_never_u(unsigned n) { (void)n; return 0; }'
while IFS=$'\t' read -r id old new status; do
    case "$id" in '#'*|'') continue ;; esac
    if [ "$old" = "-" ]; then
        case "$status" in UNREACHED*) ok "$id: ${status#UNREACHED }" ;; *) fail "$id: nothing to drop but status is not UNREACHED" ;; esac
        continue
    fi
    p="$W/p"; rm -rf "$p"; mkdir -p "$p"
    # NEVER is multi-line: macOS awk refuses a newline in -v, so it goes through ENVIRON
    # (which also skips -v's backslash processing; the value has no backslash).
    # the one family file holding the row's text (exactly once across the list)
    tgt= nhit=0
    for f in $fams; do
        h=$(awk -v o="$old" 'index($0, o) { hit++ } END { print hit + 0 }' "$ROOT/memfn/src/$f")
        if [ "$h" -gt 0 ]; then nhit=$((nhit + h)); tgt=$f; fi
    done
    if [ "$nhit" -ne 1 ]; then fail "$id: its text does not occur exactly once across the family list"; continue; fi
    # the NEVER functions need wf_x/wf_dec above them and must precede the row's new text:
    # before Table A in window.c, else right after the peeled file's window.h include
    if [ "$tgt" = window.c ]; then at='static const wf_arow wf_arows[] = {'; else at='#include "window.h"'; fi
    # NEVER is multi-line: macOS awk refuses a newline in -v, so it goes through ENVIRON
    # (which also skips -v's backslash processing; the value has no backslash).
    PUR_NEVER="$NEVER" awk -v o="$old" -v n="$new" -v at="$at" -v before="$([ "$tgt" = window.c ] && echo 1 || echo 0)" '
        before == 1 && index($0, at) == 1 { print ENVIRON["PUR_NEVER"] }
        { i = index($0, o); if (i) { $0 = substr($0, 1, i - 1) n substr($0, i + length(o)); hit++ } print }
        before == 0 && $0 == at && !done { print ENVIRON["PUR_NEVER"]; done = 1 }
        END { exit hit == 1 ? 0 : 3 }' "$ROOT/memfn/src/$tgt" > "$p/$tgt"
    if [ $? -ne 0 ]; then fail "$id: its text does not occur exactly once in $tgt"; continue; fi
    o="${tgt%.c}.o"
    if ! "$CC" -std=gnu11 -O1 -I"$ROOT/memfn/include" -I"$W/src" -c -o "$p/$o" "$p/$tgt" 2>"$p/cc.log"; then
        fail "$id: the plant does not build"; continue
    fi
    objs=$(ls "$W"/obj/*.o | grep -vF "/$o")
    # shellcheck disable=SC2086
    if ! "$CC" -std=gnu11 -O1 "$W/fixture.o" $objs "$p/$o" -o "$p/fx"; then fail "$id: the plant does not link"; continue; fi
    "$p/fx" --purity-control > "$p/ctl" 2>&1
    if cmp -s "$W/base.ctl" "$p/ctl"; then moved=0; else moved=1; fi
    case "$status" in
    REACH)      [ "$moved" -eq 1 ] && ok "$id: dropped, a reply moves" || fail "$id: dropped, NO reply moves (no harness site reaches the row)" ;;
    UNREACHED*) [ "$moved" -eq 0 ] && ok "$id: dropped, no reply moves, as declared (${status#UNREACHED })" || fail "$id: declared UNREACHED but a reply moves (update the table)" ;;
    *)          fail "$id: status '$status' is neither REACH nor UNREACHED" ;;
    esac
done < "$TSV"
echo "checks passed: $tp"
echo "checks failed: $tf"
[ "$tf" -eq 0 ]
