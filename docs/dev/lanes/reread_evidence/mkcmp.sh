#!/usr/bin/env bash
# mkcmp.sh DIR PCREC PATTERN [PATTERN2] -- emit PATTERN into DIR and build DIR/cmp of it against a copy: the same artifact
# with the scan memory patched in, or (PATTERN2 given) the artifact of PATTERN2. Exit 3: refused or not a form the patch takes.
set -u
D=$1 P=$2 R=$3 H=$(dirname "$(readlink -f "$0")")
emit() { timeout 20 "$P" -p rx --features all -fno-comments -o "$1" --pattern "$2" 2>"$D/err" || { echo "refused"; exit 3; }; }
emit "$D/rx.c" "$R"
if [ $# -gt 3 ]; then emit "$D/rxm.c" "$4"; mkdir "$D/o"; emit "$D/o/rx.c" "$R"; else python3 -I "$H/patch_mem.py" "$D/rx.c" "$D/rxm.c" || exit 3; mkdir "$D/o"; cp "$D/rx.c" "$D/rx.h" "$D/o/"; fi
gcc -O2 -w -c "$D/o/rx.c" -o "$D/o.o" && gcc -O2 -w -I"$D" -I"$H" -c "$D/rxm.c" -o "$D/m.o" || { echo nobuild; exit 4; }
size "$D/o.o" "$D/m.o" | awk 'NR>1 {printf "%s ", $1 + $2} END {print ""}' > "$D/size"
nm -g --defined-only "$D/o.o" | awk '{print $3 " o_" $3}' > "$D/sym"
objcopy --redefine-syms="$D/sym" "$D/o.o"
gcc -O2 -w -DSM_USER -I"$H" "$H/cmp_drv.c" "$D/o.o" "$D/m.o" -o "$D/cmp" || { echo nobuild; exit 4; }
