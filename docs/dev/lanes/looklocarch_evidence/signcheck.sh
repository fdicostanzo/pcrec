#!/bin/bash
# instructions:u for 200 no-match searches of 1 MiB, each subject kind (the note's sign checks; not a verdict).
# usage: signcheck.sh WORKDIR DRIVER.c KINDS PATTERN PCREC [FLAGS...]   e.g. "0 1" '(?<=é)x' build/pcrec -e utf8
O=$1; D=$2; K=$3; PAT=$4; shift 4
"$@" --features all -p rx -o "$O/m.c" --pattern "$PAT" && gcc -O2 -I"$O" -o "$O/m" "$O/m.c" "$D" || exit 1
for k in $K; do echo "kind $k: $(perf stat -e instructions:u -x, "$O/m" "$k" 2>&1 >/dev/null | cut -d, -f1)"; done
