#!/usr/bin/env bash
# tests/ci/cloud_recid_check.sh KIND | --selftest -- the population check of the identity-gate kind ([CLOUD-WALL]):
# its shards' units are the runner's units, each exactly once, and every dispatch arm of the runner is a unit.
# The runner is asked through its own shard selection (--list-units), so nothing here repeats the unit list.
# KINDS_TSV (cloud_kinds.sh) and RECID_RUNNER override the inputs; --selftest plants copies.
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"
here=$(cd "$(dirname "$0")" && pwd)
runner=${RECID_RUNNER:-$here/../codegen/run_recursion_identity.sh}
die() { echo "cloud_recid_check: $*" >&2; exit 1; }

if [ "${1:-}" = --selftest ]; then
    T=$(mktemp -d "${TMPDIR:-/var/tmp}/cloud_recid.XXXXXX"); trap 'rm -rf "$T"' EXIT
    tsv=$here/cloud_kinds.tsv kind=$(awk -F'\t' '$2 ~ /RECURSION_IDENTITY_SHARD=/ {print $1; exit}' "$here/cloud_kinds.tsv")
    [ -n "$kind" ] || die "selftest: no kind passes RECURSION_IDENTITY_SHARD"
    pass=0 fail=0
    plant() { # LABEL WANT-TEXT TSV RUNNER
        local out
        if out=$(KINDS_TSV=$3 RECID_RUNNER=$4 bash "$0" "$kind" 2>&1); then echo "FAIL: plant '$1' stayed green"; fail=$((fail+1))
        elif grep -qF -- "$2" <<<"$out"; then echo "PASS: plant '$1' is red"; pass=$((pass+1))
        else echo "FAIL: plant '$1' red for another reason: $out"; fail=$((fail+1)); fi
    }
    out=$(bash "$0" "$kind") && { echo "PASS: clean tree: $out"; pass=$((pass+1)); } || { echo "FAIL: clean tree: $out"; fail=$((fail+1)); }
    awk -F'\t' -v OFS='\t' -v k="$kind" '$1 == k {$4 = $4 - 1} {print}' "$tsv" > "$T/fewer.tsv"
    plant "one shard fewer than units" "but this gate has" "$T/fewer.tsv" "$runner"
    sed 's/RECURSION_IDENTITY_SHARD={shard} //' "$tsv" > "$T/noshard.tsv"
    plant "command drops the shard" "does not pass the shard" "$T/noshard.tsv" "$runner"
    sed 's/^UNITS="default vm /UNITS="default /' "$runner" > "$T/arm.sh"
    awk -F'\t' -v OFS='\t' -v k="$kind" '$1 == k {$4 = $4 - 1} {print}' "$tsv" > "$T/both.tsv"
    plant "a unit dropped from the list and the shard count" "arm 'vm' is not a unit" "$T/both.tsv" "$T/arm.sh"
    sed 's/shift \$((k - 1)); UNITS=\$1/UNITS=$1/' "$runner" > "$T/first.sh"
    plant "every shard runs the first unit" "are not the units" "$tsv" "$T/first.sh"
    for v in "" 0/5 6/5 1/4 vm; do
        if out=$(RECURSION_IDENTITY_SHARD=$v bash "$runner" --list-units 2>&1); then echo "FAIL: shard '$v' was accepted: $out"; fail=$((fail+1))
        else echo "PASS: shard '$v' is refused"; pass=$((pass+1)); fi
    done
    sed 's/^UNITS="default .*/UNITS=""/' "$runner" > "$T/none.sh"
    plant "a runner with no unit" "the gate has no unit" "$tsv" "$T/none.sh"
    echo "cloud_recid_check selftest: $pass passed, $fail failed"; [ "$fail" = 0 ]; exit
fi

kind=${1:?usage: cloud_recid_check.sh KIND | --selftest}
K=$here/cloud_kinds.sh
case $(bash "$K" get "$kind" command) in *'RECURSION_IDENTITY_SHARD={shard}'*) ;; *) die "kind '$kind': the command does not pass the shard to the runner" ;; esac
all=$(bash "$runner" --list-units) || die "the runner does not list its units"
[ -n "$all" ] || die "the runner lists no unit"
[ -z "$(LC_ALL=C sort <<<"$all" | LC_ALL=C uniq -d)" ] || die "a unit is listed twice: $(LC_ALL=C sort <<<"$all" | LC_ALL=C uniq -d)"
for a in $(sed -n '/^for unit in \$UNITS; do$/,/^done$/s/^ *\([a-z]*\)) .*/\1/p' "$runner"); do
    grep -qxF -- "$a" <<<"$all" || die "dispatch arm '$a' is not a unit: nothing runs it"
done
got=""
for s in $(bash "$K" shards "$kind"); do
    u=$(RECURSION_IDENTITY_SHARD=$s bash "$runner" --list-units 2>&1) || die "shard $s: $u"
    got="$got$u"$'\n'
done
[ "$(printf '%s' "$got" | LC_ALL=C sort)" = "$(LC_ALL=C sort <<<"$all")" ] || die "the shards' units ($(echo $got)) are not the units ($(echo $all)), each once"
echo "cloud_recid_check: $(wc -l <<<"$all") units, one shard each ($(echo $all))"
