#!/bin/bash
# hand.sh FILE : each line PATTERN<TAB>TEXT<TAB>TEXT.. (or FLAGS<TAB>.. with FLAGS like -i -u -O2 first) through ask.py; prints only trouble
export HERE=$(dirname "$(readlink -f "$0")")
one() { "$HERE/waitbox.sh" >/dev/null; IFS=$'\t' read -ra a <<<"$1"; o=$(python3 "$HERE/ask.py" "${a[@]}" 2>&1); if grep -qE 'DIFFERS|FAILS|TIMEOUT|exit|NO_AUTO|refuses|Traceback|error|^[1-9][0-9]* differ' <<<"$o" ; then printf '### %s\n%s\n' "$1" "$o"; else printf 'ok   %s   %s\n' "${a[0]}" "$(tail -1 <<<"$o" | cut -c1-230)"; fi; }
export -f one
tr '\n' '\0' < "$1" | nice -n 19 xargs -0 -P 8 -I{} bash -c 'one "$1"' _ {}
