#!/bin/bash
# hand.sh HUNT_RULE HUNT_EMIT WORKDIR : every hand-written pattern of hand.tsv through both instruments
here=$(dirname "$(readlink -f "$0")")
while IFS=$'\x01' read -r id fl al pat; do
    al=$(printf '%b' "$al")
    [ "$fl" = iU ] && al=$(printf '%s' "$al" | iconv -f utf-8 -t latin1)
    out=$("$1" -p "$pat" "$fl" "$al" 2>&1 | iconv -f latin1 -t utf-8)
    m=$(grep -aoE '^marks [0-9]+' <<<"$out" | cut -d' ' -f2)
    printf '%s\t%s\t%s\tmarks=%s\t%s\n' "$id" "$fl" "$pat" "$m" "$(tail -1 <<<"$out" | cut -c1-200)"
done < <(tr '\t' '\001' < "$here/hand.tsv")
