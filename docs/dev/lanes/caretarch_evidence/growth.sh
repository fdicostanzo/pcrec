#!/usr/bin/env bash
# growth.sh OLD NEW DIR -- K199, K202, K238: instructions of one find-all (or one match-here) against text size, today and with the row. DIR must be new.
set -u
H=$(dirname "$(readlink -f "$0")"); mkdir "$3" || exit 1
n=0
t() { # pattern, unit hex, suffix hex
  n=$((n+1)); d=$3/$n; mkdir -p "$d/o"
  "$OLD" -p rx --features all -fno-comments -o "$d/o/rx.c" --pattern "$P"; "$NEW" -p rx --features all -fno-comments -o "$d/rx.c" --pattern "$P"
  gcc -O2 -w -I"$d/o" -c "$d/o/rx.c" -o "$d/o.o"; gcc -O2 -w -I"$d" -c "$d/rx.c" -o "$d/m.o"
  nm -g --defined-only "$d/o.o" | awk '{print $3 " o_" $3}' > "$d/sym"; objcopy --redefine-syms="$d/sym" "$d/o.o"
  gcc -O2 -w -I"$d" "$H/two_drv.c" "$d/o.o" "$d/m.o" -o "$d/cmp"
  echo "== $P   unit $1 suffix $2"
  for k in 4096 16384 65536; do "$d/cmp" find - "$1" "$2" $k; done
  for k in 16384 65536; do "$d/cmp" match 78 $k; done
}
OLD=$1; NEW=$2
P='(?<=key=)[a-z]+[^#]*d(?:$|^)' t 6b65793d616220 -  "$3"
P='(?<=key=)[a-z]+[^#]*d(?:$|^)' t 6b65793d616220 6423 "$3"
P='(?m)^a[^q]*q$' t 610a 7178 "$3"
P='(?:^|b)[a-c]+\d' t 62 - "$3"
P='(?:^|x)[a-z]+\d' t 78 - "$3"
