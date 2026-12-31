#!/usr/bin/env bash
# tests/axes/engine_vm_named.sh -- what `--engine=vm` may do differently from the default engine, read out of
# run_axes.sh's own two tables so that they have one home. Its caller is tests/harness/run.sh's VM re-run
# (RXTVM=1, K289).
#   engine_vm_named.sh refusals          print the documented refusal texts, one per line
#   engine_vm_named.sh giveup FILE:LINE  exit 0 when the table names this case as a give-up of the forced VM, else 1
# Exit 2: a table could not be read (never "nothing is documented").
set -u
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
RUN="${RUN_AXES:-$SCRIPT_DIR/run_axes.sh}"
case "${1:-}" in
refusals)
    eval "$(sed -n '/^REFUSAL_DELIM=/p; /^declare -A REFUSAL_PATTERN=(/,/^)/p' "$RUN")"
    list="${REFUSAL_PATTERN[--engine=vm]:-}"
    [ -n "$list" ] || { echo "engine_vm_named.sh: no --engine=vm refusal text in $RUN" >&2; exit 2; }
    printf '%s\n' "${list//$REFUSAL_DELIM/$'\n'}"
    ;;
giveup)
    # the table and its lookup, taken the way giveup1_key_check.sh takes them
    eval "$(sed -n '/^declare -A GIVEUP1_ALLOWANCE=(/,/^giveup1_named() {/p' "$RUN" | sed '$d')"
    eval "$(sed -n '/^giveup1_named() {/,/^}/p' "$RUN")"
    n=0
    for k in "${!GIVEUP1_ALLOWANCE[@]}"; do case "$k" in ("--engine=vm|"*) n=$((n + 1)) ;; esac; done
    [ "$n" -gt 0 ] || { echo "engine_vm_named.sh: no --engine=vm give-up in $RUN" >&2; exit 2; }
    giveup1_named "--engine=vm" "$2" && exit 0
    exit 1
    ;;
*)  echo "usage: engine_vm_named.sh refusals | giveup FILE:LINE" >&2; exit 2 ;;
esac
