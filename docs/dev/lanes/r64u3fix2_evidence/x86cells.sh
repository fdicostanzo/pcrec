#!/usr/bin/env bash
# r64u3fix2: memfntargets's needs-suffice cells for the x86 family, by hand on
# the arm64 Mac. Text rendered natively (gcc-16, the tree's libpcrec.a) at
# top = x86-64-v3, cut by the check's own cut_cell (sourced from SCRIPT), and
# compiled for x86_64 by clang -target x86_64-apple-macos at the check's floor
# + enable(each need). Usage: x86cells.sh TREE SCRIPT OUTDIR
set -u
T="$1" SCRIPT="$2" O="$3"
mkdir -p "$O/v"
g2d="$T/memfn/tests/g2" inc="$T/memfn/include" lib="$T/build/libpcrec.a"
V_SET=000000000000ff037e0000007e00000000000000000000000000000000000000
gcc-16 -O0 -I "$inc" -o "$O/gen" "$g2d/g2_simd_gen.c" "$lib" && "$O/gen" 1 24 "$O" x86-64-v3 >/dev/null || { echo "gen failed"; exit 2; }
gcc-16 -O0 -I "$inc" -I "$g2d" -o "$O/vgen" "$g2d/g2_vspan_gen.c" "$lib" &&
    echo "1 31 none $V_SET" > "$O/v/spec" && "$O/vgen" "$O/v/spec" "$O/v" x86-64-v3 >/dev/null || { echo "vgen failed"; exit 2; }
mismatch() { echo "MISMATCH $*"; }
eval "$(sed -n '/^cut_cell() {/,/^}/p' "$SCRIPT")"
rc=0
for lv in w16:w16:-msse2 w32:w16,w32:-mavx2; do
    IFS=: read -r st allowed need <<<"$lv"
    { cut_cell "$O/g2v_sites.c" "$allowed" "$O/$st.names.s"; cut_cell "$O/v/vsites.c" "$allowed" "$O/$st.names.v"; } > "$O/lv_$st.c"
    fl="-march=x86-64 -mno-sse $need"
    if clang -target x86_64-apple-macos -I "$g2d" -O2 -Wno-unused-function $fl -c -o "$O/lv_$st.o" "$O/lv_$st.c" > "$O/lv_$st.log" 2>&1; then
        echo "GREEN level $st (kept $(cat "$O/$st.names.s" "$O/$st.names.v" | wc -l | tr -d ' ') functions; wv: $(cat "$O/$st.names.v" | grep -c '_wv') ) at $fl"
    else
        rc=1; echo "RED level $st at $fl: $(grep -m1 'error' "$O/lv_$st.log")"
    fi
done
exit $rc
