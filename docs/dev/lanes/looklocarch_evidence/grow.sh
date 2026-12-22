#!/bin/bash
# grow.sh PCREC PCREC_WIDE SCRATCH: instructions:u at 256 KiB, 512 KiB and 1 MiB for the growth and speed witnesses of
# docs/design/memfn/look_locate_arch.md (byte mode, gcc -O2, process start and subject fill included; signs, not verdicts).
# PCREC_WIDE = PCREC's tree with rb_top_back_displaces() (src/facts/req.c) returning true. Needs `perf`.
T=$1; X=$2; S=$3; H=$(dirname "$0"); mkdir -p "$S"
E1='the cat sat on the mat and then she ate the bread with some tea later '; E2='select ab abab the '
g() { # label pcrec flags pattern unit tail searches
    d=$S/$1; mkdir -p "$d"
    "$2" --features all $3 -e byte -p rx -o "$d/m.c" --pattern "$4" && gcc -O2 -I"$d" -o "$d/m" "$d/m.c" "$H/grow.c" || return
    o="$1 |"
    for n in 262144 524288 1048576; do o="$o $(perf stat -e instructions:u -x, timeout 100 "$d/m" $n "$5" "$6" "$7" 2>&1 >/dev/null | cut -d, -f1)"; done
    echo "$o"
}
g ab "$T" "" '(?<=ab)ab[a-z]*q' "$E2" ' qxz' 1
g ab_nohandoff "$T" -fno-req-handoff '(?<=ab)ab[a-z]*q' "$E2" ' qxz' 1
g te "$T" "" '(?<=te)\d*(?:z.|.z)' "$E1" ' xqz' 1
g te_nohandoff "$T" -fno-req-handoff '(?<=te)\d*(?:z.|.z)' "$E1" ' xqz' 1
g tez_today "$T" "" '(?<=te)(?:z.|.z)' "$E1" ' xqz' 1
g tez_wide "$X" "" '(?<=te)(?:z.|.z)' "$E1" ' xqz' 1
g xqz_today "$T" "" '(?<=the )e[0-9]{1,3}xqz' "$E1" ' xqz' 20
g xqz_wide "$X" "" '(?<=the )e[0-9]{1,3}xqz' "$E1" ' xqz' 20
g qzaa_english_today "$T" "" '(?<=qz)(?:a.|.a)' "$E1" ' xqz' 5
g qzaa_english_wide "$X" "" '(?<=qz)(?:a.|.a)' "$E1" ' xqz' 5
g qzaa_qzdense_today "$T" "" '(?<=qz)(?:a.|.a)' qz ' xqz' 5
g qzaa_qzdense_wide "$X" "" '(?<=qz)(?:a.|.a)' qz ' xqz' 5
