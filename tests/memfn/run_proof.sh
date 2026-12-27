#!/usr/bin/env bash
# tests/memfn/run_proof.sh — [MEMFN] R-26 (lane r26z1, MF_SITE_ABI 18): the
# kit's per-offset proof, span 0's and a context stop's class, the REPORT
# kind and the window site's renderer-interface refusal (D172 S2 commit 6,
# MF_SITE_ABI 20; tests/memfn/proof_check.c's header). Part `proof`
# of `make test-memfn-finder` (run_finder.sh); runnable alone.
#
#   1. proof_check against the kit (LIB, default build/libpcrec.a): families
#      A (refusals and their controls), B (the class) and C (C-PROOF and the
#      generated family, written to the work directory);
#   2. the same against the kit compiled -DMF_TRACE (every memfn/src/*.c), so
#      every define re-asks its class and checks, at every offset, that a
#      class searching nothing proves nothing and that proven0/proven_prev are
#      proven[0]/proven[-1] (Q-R17P-25, extended by R-26.4);
#   3. proof_run, the byte-loop oracle (proof_run.c), over the family the plain
#      kit rendered.
#
#   --plant NAME   the same run over a COPY of memfn/src with one planted
#                  defect (R-26's kit-side rows S1221, S1224, S1225 (S1222,
#                  S1223 and S1226 retired with `absent`, D172 S2 commit 6),
#                  S1419 (a window site's renderer-interface field accepted;
#                  R-26.6's S1251-S1256 and the unnumbered ZK6/ZK7 retired at
#                  D172 S3 with RPT and mf_preview, window_site.md §4); S1408,
#                  D172 S2's witness that proof_run's read-limit layouts
#                  catch an over-read; S3242, R-45's witness row (a): R-short refuses by its
#                  message, plant_want; the table below): the run must go red. Writes only the work
#                  directory. --plants runs them all and reports each.
#                  THE PASS FORM (lane s3012fix): a DETECTED plant prints `PLANT <id>
#                  RED   (proof_check / proof_run passed failed: ...): <a FAIL line>`
#                  (one carrying its plant_want text where it names one); the run
#                  exits 0 only when every plant named is detected. `PLANT <id> GREEN
#                  (NOT DETECTED; ...)` means NOT DETECTED and makes the run exit 1:
#                  GREEN is the FAILING answer here, never a pass. A setup failure
#                  prints `FAIL: ...` and exits 1.
#
# Env: CC (tests/lib/cc_resolve.sh's), LIB, TMPDIR.
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
export LC_ALL=C
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
. "$ROOT/tests/lib/list_files.sh"    # pop_pin: EXACT population pins (D209 item 4; tests/lib/populations.tsv)
. "$ROOT/tests/lib/cc_resolve.sh"
LIB="${LIB:-$ROOT/build/libpcrec.a}"

# THE PLANTS: id, then FILE@@FROM@@TO (FILE under memfn/src; FROM replaced
# by TO, `\n` a newline, `\&` an ampersand). Each must make this run red.
plant_spec() {
    case "$1" in
    S1221) # a form claiming an untested offset (the class proves one past each run)
        echo 'compose.c@@long d = (long)t->offset + j;@@long d = (long)t->offset + j + (t->kind == MF_T_RUN);' ;;
    S1224) # a proof bit set only by a SIMD layer (C-PROOF): cleared where the art's
        # stated target admits a level (unit U3: the target, not a policy bit, is the layer)
        # (MF_CLASS_V 11: the row is written through the kit's writable pointer to the
        # caller's rows) (RE-AIMED 2026-11-24, lane plantfix, FUW-12: the text of its mech twin
        # tests/mech/sabotages/S1224_proof_bit_simd_only.sh, which ad5a89b26 re-anchored onto
        # 4d00fccfe's one-statement ask; the bit is cleared after the ask's refusal block)
        echo 'compose.c@@    if (kit_class(row, s, out, stp) || fd_pres(art, art->nsites + 1, s, FD_PRES_QUIET, out, \&why)) {\n        memset(out, 0, sizeof *out);\n        return -1;\n    }@@    if (kit_class(row, s, out, stp) || fd_pres(art, art->nsites + 1, s, FD_PRES_QUIET, out, \&why)) {\n        memset(out, 0, sizeof *out);\n        return -1;\n    }\n    if (kit_target_levels(art->target) \&\& out->proof_n > 0 - MF_PROOF_LO) ((uint8_t (*)[32])out->proof)[0 - MF_PROOF_LO][0] \&= 0xFE;' ;;
    S1225) # an over-filter on an OPTIONAL position (an OPTIONAL SET term tests one member fewer)
        echo 'generic.c@@            if (tm->kind == MF_T_SET) {\n                if (member_test(rc, b, tm, id, bx)) {@@            if (tm->kind == MF_T_SET) {\n                mf_term nt = *tm;\n                for (int q = 0; tm->need == MF_OPTIONAL \&\& q < 256; q++)\n                    if (nt.set[q >> 3] >> (q \& 7) \& 1) { nt.set[q >> 3] \&= (uint8_t)~(1u << (q \& 7)); break; }\n                if (member_test(rc, b, \&nt, id, bx)) {' ;;
    S1419) # a window site's renderer-interface field accepted (`plan_hint` stated beside
        # its window facts: D172 S2 commit 6, the kit manager's R1)
        echo 'window_check.c@@    if (p->plan_hint \&\& p->plan_hint != MF_NO_PRED)\n@@    if (0)\n' ;;
    S1408) # an over-read past n (D172 S2 review S2's witness for proof_run's read-limit layouts):
        # a term's read bound one byte loose, so the generic row reads s[n]
        echo 'generic.c@@                wf_at(b, cand, (int32_t)(off + len));\n                kb_printf(b, " <= %s", rc->N);@@                wf_at(b, cand, (int32_t)(off + len));\n                kb_printf(b, " <= %s + 1", rc->N);' ;;
    S3242) # R-45 witness row (a) (r45_reply.md §1, "The short-range internal error"): the
        # proof range's `end` cut to last_s + 1; the kit's self-check R-short must refuse the
        # define BY ITS MESSAGE (plant_want), read through mf_define, never an ask
        echo 'compose.c@@    long end = last_s + 2 > last_t + 1 ? last_s + 2 : last_t + 1;@@    long end = last_s + 1;' ;;
    *) return 1 ;;
    esac
}
PLANTS="S1221 S1224 S1225 S1419 S1408 S3242"
# PLANT_TWINS: the PLANTS ids that are the same plant as the tests/mech/sabotages row of
# that id; any other shared id is a collision. The plant pass holds both (review r94 GF-1).
PLANT_TWINS="S1221 S1224 S1225 S1419"
# plant_edits ID: EDITS=(the plant's FILE@@FROM@@TO edit, one), or 1 if no plant ID.
# THE ONE APPLIER (tests/lib/plants.py, dialect `win`) decodes and applies it for
# --plant/--plants, and checks it for --plant-check (lane plantfix: FUW-12's class).
plant_edits() { local s; s="$(plant_spec "$1")" || return 1; EDITS=("$s"); }
# --plant-check [check|dump]: every plant in PLANTS run through the applier's loop over an
# in-memory copy of today's memfn/src (check), or decoded (dump), never applied or built,
# no work directory (scripts/m6read_check_sab_anchors.py's plant pass runs both)
if [ "${1:-}" = "--plant-check" ]; then
    case "${2:-check}" in check|dump) ;; *) echo "--plant-check [check|dump]" >&2; exit 2 ;; esac
    args=()
    for id in $PLANTS; do
        if plant_edits "$id"; then args+=(--plant "$id" 1 "${EDITS[@]}"); else args+=(--plant "$id" 0); fi
    done
    exec python3 -I "$ROOT/tests/lib/plants.py" "${2:-check}" win "$ROOT/memfn/src" "$ROOT/tests/memfn/run_proof.sh" \
        --labels <(declare -f plant_spec) --twins "$PLANT_TWINS" -- "${args[@]}"
fi
WORK="$(mktemp -d "${TMPDIR:-/tmp}/proof.XXXXXX")"
trap 'rm -rf "$WORK"' EXIT
# The text a plant's red must carry (empty: any FAIL line is red).
plant_want() {
    case "$1" in
    S3242) echo "the proof range ends before the statement's following offset" ;;
    esac
}

fail_setup() { echo "FAIL: $1"; echo "checks passed: 0"; echo "checks failed: 1"; exit 1; }

# kit_objs SRCDIR OUTDIR [FLAGS...]: every kit source compiled into OUTDIR.
kit_objs() {
    local src="$1" out="$2"; shift 2
    mkdir -p "$out"
    local n=0
    for s in "$src"/*.c; do
        "$CC" -std=gnu11 -O1 "$@" -I"$ROOT/memfn/include" -c -o "$out/$(basename "${s%.c}").o" "$s" \
            || return 1
        n=$((n + 1))
    done
    pop_pin kit_src_c "$n" || return 1    # the kit's .c population, EXACT (a plant copy holds the same files)
}

# one_run TAG KIT: build proof_check against KIT (an archive or an object
# list), generate, build the oracle, run both. Logs in $WORK/TAG.*.
one_run() {
    local tag="$1"; shift
    "$CC" -std=gnu11 -O1 -Wall -Wextra -Werror -I"$ROOT/memfn/include" -I"$ROOT/tests/memfn" \
        "$ROOT/tests/memfn/proof_check.c" "$@" -o "$WORK/$tag.chk" 2> "$WORK/$tag.build" \
        || { echo "FAIL: $tag: proof_check does not build"; cat "$WORK/$tag.build"; return 1; }
    mkdir -p "$WORK/$tag.gen"
    "$WORK/$tag.chk" --gen "$WORK/$tag.gen" > "$WORK/$tag.chk.log" 2>&1
    local rc1=$?
    "$CC" -std=gnu11 -O1 -I"$ROOT/tests/memfn" "$ROOT/tests/memfn/proof_run.c" \
        "$WORK/$tag.gen/proof_sites.c" -o "$WORK/$tag.run" 2> "$WORK/$tag.runbuild" \
        || { echo "FAIL: $tag: the generated family does not compile"; head -20 "$WORK/$tag.runbuild"; return 1; }
    "${TIMEOUT_BIN:-timeout}" 600 "$WORK/$tag.run" > "$WORK/$tag.run.log" 2>&1
    local rc2=$?
    return $(( rc1 || rc2 ))
}

counts() {   # counts LOG: "P F" from its checks lines
    local p f
    p=$(grep -m1 '^checks passed:' "$1" | grep -oE '[0-9]+')
    f=$(grep -m1 '^checks failed:' "$1" | grep -oE '[0-9]+')
    echo "${p:-x} ${f:-x}"
}

if [ "${1:-}" = "--plant" ] || [ "${1:-}" = "--plants" ]; then
    ids="${2:-}"
    [ "$1" = "--plants" ] && ids="$PLANTS"
    [ -n "$ids" ] || fail_setup "--plant needs an id ($PLANTS)"
    bad=0
    for id in $ids; do
        plant_edits "$id" || fail_setup "no plant $id"
        rm -rf "$WORK/src"; cp -r "$ROOT/memfn/src" "$WORK/src"
        python3 -I "$ROOT/tests/lib/plants.py" apply win "$WORK/src" -- "${EDITS[@]}" \
            || fail_setup "$id: the plant does not apply"
        kit_objs "$WORK/src" "$WORK/pk_$id" || fail_setup "$id: the planted kit does not compile"
        one_run "plant_$id" "$WORK/pk_$id"/*.o
        c="$(counts "$WORK/plant_$id.chk.log") / $(counts "$WORK/plant_$id.run.log")"
        want="$(plant_want "$id")"
        if [ -n "$want" ]; then
            red=$(grep -h '^FAIL' "$WORK/plant_$id.chk.log" "$WORK/plant_$id.run.log" 2>/dev/null \
                  | grep -F "$want" | head -1)
        else
            red=$(grep -h '^FAIL' "$WORK/plant_$id.chk.log" "$WORK/plant_$id.run.log" 2>/dev/null | head -1)
        fi
        if [ -n "$red" ]; then
            echo "PLANT $id RED   (proof_check / proof_run passed failed: $c): $red"
        else
            echo "PLANT $id GREEN (NOT DETECTED; $c)"; bad=$((bad + 1))
        fi
    done
    [ "$bad" -eq 0 ]
    exit $?
fi

[ -f "$LIB" ] || fail_setup "$LIB not built (make all first)"
tp=0 tf=0
add() {   # add LOG LABEL
    read -r p f < <(counts "$1")
    if [ "$p" = x ] || [ "$f" = x ]; then echo "FAIL: $2 printed no counts"; tf=$((tf + 1)); return; fi
    tp=$((tp + p)); tf=$((tf + f))
    grep -h '^FAIL' "$1" | head -20
}
one_run plain "$LIB"
add "$WORK/plain.chk.log" "proof_check"
add "$WORK/plain.run.log" "proof_run"
grep -h '^C family\|^proof_run\|^absent cells' "$WORK/plain.chk.log" "$WORK/plain.run.log"
kit_objs "$ROOT/memfn/src" "$WORK/kt" -DMF_TRACE || fail_setup "the kit does not compile with -DMF_TRACE"
one_run traced "$WORK/kt"/*.o 2>/dev/null
add "$WORK/traced.chk.log" "proof_check (traced)"
add "$WORK/traced.run.log" "proof_run (traced)"
echo "checks passed: $tp"
echo "checks failed: $tf"
[ "$tf" -eq 0 ]
