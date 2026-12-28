#!/bin/bash
# differ.sh PCREC_HARNESS FILE WORKDIR [flags]: of the marked patterns in FILE, how many get different C when possessify is off
same=0; diff=0; ref=0
while IFS= read -r p; do
    "$1" --features all "${@:4}" -o - --pattern "$p" > "$3/on.c" 2>/dev/null || { ref=$((ref+1)); continue; }
    "$1" --features all "${@:4}" --harness=no-possessify -o - --pattern "$p" > "$3/off.c" 2>/dev/null || { ref=$((ref+1)); continue; }
    if diff -q <(grep -v 'no-possessify\|flags' "$3/on.c") <(grep -v 'no-possessify\|flags' "$3/off.c") > /dev/null; then same=$((same+1)); else diff=$((diff+1)); fi
done < "$2"
echo "flags=${*:4} differ=$diff same=$same refused=$ref"
