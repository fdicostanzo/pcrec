#!/usr/bin/env bash
# tests/compound/run_compound_unit.sh -- `make test-compound`: the
# [COMPOUND] build steps' unit checks (docs/design/compound.md §F).
#
#   B0  check_entries.py: an [EMIT-ENTRIES] request leaves exactly its
#       closure, every corpus pattern under three arms (see its header).
#   E0  check_entry_ranks.py: the rank column of `entry_rows[]`
#       (docs/design/compound_entries.md §3.2, §3.6) against the hand
#       fixture entry_ranks.tsv, each witness held to its call site in the
#       emitted C, and the hybrid re-seed population's R3 against the text.
#   B1  check_parts.py: part mode and the parts' options -- the split
#       client's F and Q of six witnesses plus a hand controller in one
#       TU -Werror, run against the plain artifact; the 60-byte prefix; K79;
#       the table-build self-check.
#   B2  check_derive.py: the split derivation (src/opt/derive.c) against the
#       twin's (docs/design/compound/twin/twin2.py) by LANGUAGE over the
#       twin's case list; the registry's attempt-scope column (selfcheck).
#   B4  the driver (compound.md §E.3): the row table's self-check
#       (selfcheck); the decline controls and the decline list, each
#       candidate's first failing conjunct (check_declines.py, against
#       declines.tsv); G1's corpus re-asked of libpcre2 (verify_split.py; the
#       corpus itself, split.rxt, rides test-corpus); G2+G4, the compound
#       against the lever and libpcre2 under every option arm, and its .h and
#       exported symbols against the plain artifact's (check_split_diff.py);
#       G3, counted work (check_linear.py); the admitted population by ID
#       (check_admitted.py, against admitted.tsv); G7, the lever's fence
#       (run_lever_fence.sh); the lever's two-directional property
#       (check_lever.py, also test-axes' internal arm); the call-site rows,
#       the namespace table and drop-compound (run_shell_checks.sh); the
#       parts' inherited measurement set and the shell's MEASURES union, in a
#       -DPCREC_CAND_TRACE build (run_part_measures.sh). G2 and
#       G1's re-check need libpcre2-8 and SKIP loudly without it.
#
# The internal driver (compound_drive.c) links build/libpcrec.a through
# tests/lib/unit_cc.sh. Env: PCREC, CC, JOBS (default PROCS, else
# tests/lib/procs_default.sh),
# EVERY (keep every N-th distinct corpus pattern, default 1), CUT_EVERY (the
# same for K263's generated patterns, default 53; 1 is ~7 min at 3 jobs), KEEP=1.
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
. "$ROOT_DIR/tests/lib/unit_cc.sh"
. "$ROOT_DIR/tests/lib/gen_timeout.sh"
. "$SCRIPT_DIR/verdict_lines.sh"
JOBS="${JOBS:-${PROCS:-$(bash "$ROOT_DIR/tests/lib/procs_default.sh")}}"
EVERY="${EVERY:-1}"
WORKDIR="$(mktemp -d "${TMPDIR:-/tmp}/pcrec-compound.XXXXXX")"
[ "${KEEP:-0}" = 1 ] || trap 'rm -rf "$WORKDIR"' EXIT

rc=0
# COMPOUND_ONLY="B1 G2" runs those groups alone (the mech rows' selector,
# SAB_GROUPS); unset or empty runs every group. A name that is no group,
# or a selection under which no group ran, is a FAILURE.
ONLY="${COMPOUND_ONLY:-}"
GROUPS_ALL="B0 E0 B1 B2 declines k175 k235 admitted G3 G7 lever shell measures analysis k184 G2 K263 G1"
for g in $ONLY; do
    case " $GROUPS_ALL " in
        *" $g "*) ;;
        *) echo "FAIL: test-compound: COMPOUND_ONLY names no group '$g' (groups: $GROUPS_ALL)"
           echo "test-compound: FAIL"; exit 1 ;;
    esac
done
ran=0
group() { # NAME HEADER: is the group selected? prints its header and counts it
    # a block whose name is not declared would run under no selection, `make test` included (r446 F4)
    case " $GROUPS_ALL " in *" $1 "*) ;; *) echo "FAIL: test-compound: group '$1' is not in GROUPS_ALL"; rc=1; return 1 ;; esac
    case " ${ONLY:-$GROUPS_ALL} " in *" $1 "*) ;; *) return 1 ;; esac
    ran=$((ran + 1))
    echo "== [$1] $2 =="
}
red() { rc=1; echo "FAIL: test-compound: group $1 failed"; }
DRIVE="$WORKDIR/compound_drive"
if ! unit_build "$DRIVE" "$SCRIPT_DIR/compound_drive.c"; then
    echo "FAIL: test-compound: compound_drive.c did not build"
    exit 1
fi
if group B0 "B0: entry requests leave exactly their closure"; then
CC="$CC" python3 "$SCRIPT_DIR/check_entries.py" "$DRIVE" "$PCREC" "$ROOT_DIR" \
    "$WORKDIR/b0" --every "$EVERY" --jobs "$JOBS" || red B0
fi
if group E0 "E0: entry_rows[]' rank column against its hand fixture and the text"; then
CC="$CC" python3 "$SCRIPT_DIR/check_entry_ranks.py" "$DRIVE" "$PCREC" "$ROOT_DIR" \
    "$WORKDIR/e0" --every "$EVERY" || red E0
fi
if group B1 "B1: part mode, the parts' options, one TU"; then
CC="$CC" python3 "$SCRIPT_DIR/check_parts.py" "$DRIVE" "$WORKDIR/b1" || red B1
fi
if group B2 "B2: the split derivation against the twin's, by language"; then
CC="$CC" python3 "$SCRIPT_DIR/check_derive.py" "$DRIVE" "$ROOT_DIR" "$WORKDIR/b2" || red B2
fi
HARNESS="${PCREC_HARNESS:-$(dirname "${PCREC:-$ROOT_DIR/build/pcrec}")/pcrec-harness}"
if group declines "B4: the decline controls, by first failing conjunct"; then
python3 "$SCRIPT_DIR/check_declines.py" "$DRIVE" "$SCRIPT_DIR/split_cases.tsv" \
    "$SCRIPT_DIR/declines.tsv" || red declines
fi
if group k175 "B4 K175: a part compile gets the parent's composer and definition set; a declined part is named"; then
k175_hook() { # MODE WANT
    local got; got="$("$DRIVE" walk-hook "$1" '^ab|c$' 2>&1)"
    if [ "$got" = "$2" ]; then echo "ok: walk-hook $1: $got"
    else echo "FAIL: test-compound: walk-hook $1: verdict '$got', want '$2'"; rc=1; fi
}
k175_hook plain admit   # control: the stand-in composer changes nothing, the row admits
k175_hook defs admit    # the part carries the parent's definition set record itself
k175_hook decline A1b   # a part compile that declines is named A1b, never read as A2
k175_hook fail refused  # a part refused where its whole pattern was not is the compile's failure (K235)
fi
if group k235 "K235: only a part that declines falls back to the plain form"; then
"$DRIVE" walk-faults '^abc|x+$' '^abc|(?:a|b)*a(?:a|b){11}$' \
    '^#|(?!https?:)[\w:/.]{1,200}$' 2>/dev/null || red k235
fi
if group admitted "B4: the admitted population, by ID"; then
python3 "$SCRIPT_DIR/check_admitted.py" "$PCREC" "$ROOT_DIR" "$SCRIPT_DIR/admitted.tsv" \
    --jobs "$JOBS" || red admitted
fi
if group G3 "B4 G3: counted work"; then
CC="$CC" python3 "$SCRIPT_DIR/check_linear.py" "$PCREC" "$HARNESS" "$WORKDIR/g3" || red G3
fi
if group G7 "B4 G7: the harness lever's fence"; then
CC="$CC" bash "$SCRIPT_DIR/run_lever_fence.sh" || red G7
fi
if group lever "B4: the lever moves nothing else (both directions)"; then
python3 "$SCRIPT_DIR/check_lever.py" "$PCREC" "$HARNESS" "$ROOT_DIR" --jobs "$JOBS" || red lever
fi
if group shell "B4: the shell's structure (call-site rows, namespace table, drop-compound)"; then
CC="$CC" PCREC="$PCREC" PCREC_HARNESS="$HARNESS" bash "$SCRIPT_DIR/run_shell_checks.sh" || red shell
fi
if group measures "the parts' measurement set (inherited) and the shell's MEASURES union"; then
CC="$CC" bash "$SCRIPT_DIR/run_part_measures.sh" || red measures
fi
if group analysis "the parts' analysis chain and object (inherited, K113)"; then
CC="$CC" bash "$SCRIPT_DIR/run_part_analysis.sh" || red analysis
fi
. "$ROOT_DIR/tests/lib/resolve_pcre2.sh"
if [ "${PCRE2_AVAILABLE:-0}" = 1 ]; then
    if group k184 "B0 K184: a kept or exported iterator links and answers libpcre2"; then
    CC="$CC" PCRE2_CFLAGS="$PCRE2_CFLAGS" PCRE2_LIBS="$PCRE2_LIBS" \
        python3 "$SCRIPT_DIR/check_entry_answers.py" "$DRIVE" \
        "$ROOT_DIR/tests/findall/cells.tsv" "$WORKDIR/ea" --jobs "$JOBS" || red k184
    fi
    if group G2 "B4 G2+G4: the split compound against the lever and libpcre2"; then
    CC="$CC" python3 "$SCRIPT_DIR/check_split_diff.py" "$PCREC" "$HARNESS" \
        "$SCRIPT_DIR/split_cases.tsv" "$WORKDIR/g2" --jobs "$JOBS" || red G2
    fi
    if group K263 "K263: a possessive or atomic item that can never match, against libpcre2 (CUT_EVERY=1: the whole population)"; then
    CC="$CC" PCRE2_CFLAGS="$PCRE2_CFLAGS" PCRE2_LIBS="$PCRE2_LIBS" \
        python3 "$SCRIPT_DIR/check_cut_parts.py" "$PCREC" "$WORKDIR/cut" \
        --every "${CUT_EVERY:-53}" --jobs "$JOBS" || red K263
    fi
    if group G1 "B4 G1: split.rxt re-asked of libpcre2"; then
    if "$CC" -O2 $PCRE2_CFLAGS -o "$WORKDIR/pcre2_oracle" "$ROOT_DIR/tests/fuzz/pcre2_oracle.c" \
            $PCRE2_LIBS 2>"$WORKDIR/oracle.err"; then
        python3 -I "$SCRIPT_DIR/verify_split.py" "$WORKDIR/pcre2_oracle" "$WORKDIR/vs" || red G1
    else
        echo "FAIL: test-compound: tests/fuzz/pcre2_oracle.c did not build: $(head -3 "$WORKDIR/oracle.err")"
        rc=1
    fi
    fi
else
    echo "SKIP: test-compound B0 K184's answers, K263's cuts, B4 G2 and G1's re-check: libpcre2-8 is not available (tests/lib/resolve_pcre2.sh)"
fi
if [ -n "$ONLY" ] && [ "$ran" -eq 0 ]; then
    echo "FAIL: test-compound: COMPOUND_ONLY='$ONLY' ran no group"; rc=1
fi
compound_verdict_lines "$ONLY" "$ran" "$rc"
exit $rc
