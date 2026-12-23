#!/usr/bin/env bash
# tests/bool_ops/run_bool_ops_tests.sh — module `bool-ops`, `A & B` and `A & ~B` ([CHECKERS] U7b; design
# docs/design/checkers/span_row.md). No program with an `&` compiles yet, so this holds: what the package may not
# touch while it is off, the plain spellings while it is on, every refusal's whole text, the anchor resolver, and
# (U7c) the machines built in process.
#
# Usage: bash tests/bool_ops/run_bool_ops_tests.sh
# Env: PCREC, CC, LIBPCREC, SANFLAGS, GENCFLAGS (as every suite), JOBS (parallel refusal cases, default nproc), KEEP=1
set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
. "$ROOT_DIR/tests/lib/timeout_bin.sh"
. "$ROOT_DIR/tests/lib/unit_cc.sh"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
KEEP="${KEEP:-0}"
JOBS="${JOBS:-$(nproc 2>/dev/null || echo 4)}"
export PCREC TIMEOUT_BIN

WORKDIR="$(mktemp -d)"
cleanup() {
    if [ "$KEEP" = "1" ]; then echo "bool-ops: KEEP=1, temp dir: $WORKDIR" >&2
    else rm -rf "$WORKDIR"; fi
}
trap cleanup EXIT

pass=0; fail=0
ok()  { echo "PASS: $1"; pass=$((pass + 1)); }
bad() { echo "FAIL: $1" >&2; fail=$((fail + 1)); }

# ---- 1. OFF: `&` and `~` are the characters, under every set that leaves the package out ----
# The artifact must match the pattern's own text. (That off moves no byte is the landing's identity run.)
# FIVE patterns; `[a&&b]` matches one `&`.
run_own() {   # $1 features, $2 pattern, $3 subject
    local d="$WORKDIR/own"
    mkdir -p "$d"
    "$TIMEOUT_BIN" 60 "$PCREC" --features "$1" -p rx --emit-main -o "$d/m.c" --pattern "$2" 2>"$d/err" || { cat "$d/err"; return 1; }
    # shellcheck disable=SC2086
    "$CC" -O1 ${GENCFLAGS:-} ${SANFLAGS:-} -o "$d/m" "$d/m.c" 2>"$d/err" || { cat "$d/err"; return 1; }
    [ "$("$TIMEOUT_BIN" 60 "$d/m" "$3")" = "match 0 ${#3}" ]
}
n=0; off_bad=""
for set in none std1 all; do
    while read -r pat sub; do
        n=$((n + 1))
        run_own "$set" "$pat" "$sub" || off_bad="$off_bad [$set $pat]"
    done <<'EOF'
a&b a&b
a~b a~b
~a ~a
& &
[a&&b] &
EOF
done
if [ -z "$off_bad" ] && [ "$n" -eq 15 ]; then ok "off: & and ~ are plain characters under none, std1 and all (15 cells)"
else bad "off: $n of 15 cells, wrong:$off_bad"; fi

# ---- 2. ON: the escaped, quoted and classed forms stay plain: the artifact is `all`'s but for the set's own two lines ----
n=0; on_bad=""
while IFS= read -r pat; do
    n=$((n + 1))
    for f in all all,bool-ops; do
        "$TIMEOUT_BIN" 60 "$PCREC" --features "$f" -p rx -o - --pattern "$pat" >"$WORKDIR/on.$f" 2>&1 || on_bad="$on_bad [$pat: $f refused]"
        grep -v '^#define PCREC_FEATURE_' "$WORKDIR/on.$f" >"$WORKDIR/cut.$f"
    done
    [ -s "$WORKDIR/cut.all" ] && cmp -s "$WORKDIR/cut.all" "$WORKDIR/cut.all,bool-ops" || on_bad="$on_bad [$pat]"
done <<'EOF'
\&\~
[&~]+
[a&&b]
\Q&~\E
\Qa&b\E|c
a\x26b
(?x)a\&b
(a|b)c
EOF
if [ -z "$on_bad" ] && [ "$n" -eq 8 ]; then ok "on: \\&, \\~, [&~] and \\Q&~\\E are plain characters (8 artifacts equal all's)"
else bad "on: $n of 8 patterns, wrong:$on_bad"; fi

# ---- 3. every refusal's whole text ----
refuse_one() {   # one refusals.tsv line; prints the row when it holds
    local row opt pat at want got rc out=()
    IFS=$'\t' read -r row opt pat at want <<<"$1"
    [ "$opt" = "-" ] && opt=""
    case "$opt" in *--emit-ir*|*--emit-facts*|*--count-groups*) ;; *) out=(-p rx -o -) ;; esac
    # shellcheck disable=SC2086
    got="$("$TIMEOUT_BIN" 60 "$PCREC" --features all,bool-ops $opt "${out[@]}" --pattern "$pat" 2>&1)"
    rc=$?
    if [ "$rc" = 1 ] && [ "$got" = "pcrec: $want (pattern offset $at)" ]; then echo "OK $row"
    else echo "BAD row $row [$opt $pat] rc $rc: $got"; fi
}
export -f refuse_one
RES="$WORKDIR/refusals.out"
grep -v '^#' "$SCRIPT_DIR/refusals.tsv" | tr '\n' '\0' | xargs -0 -P "$JOBS" -I{} bash -c 'refuse_one "$1"' _ {} >"$RES"
want_n="$(grep -vc '^#' "$SCRIPT_DIR/refusals.tsv")"
got_n="$(grep -c '^OK ' "$RES")"
rows="$(sed -n 's/^OK //p' "$RES" | LC_ALL=C sort -u | tr '\n' ' ')"
if [ "$got_n" = "$want_n" ] && [ "$want_n" -eq 116 ] && [ "$rows" = "1 10 11 12 13 14 2 3 4 5 6 7 8 9 empty tilde " ]; then
    ok "refusals: $got_n texts, whole, over all 14 rows and the two of the grammar"
else
    grep '^BAD' "$RES" >&2
    bad "refusals: $got_n of $want_n texts (pinned 116); rows with a passing case: $rows"
fi
# No refusal of an `&` program may offer the VM; row 12 names the option the caller gave.
if grep -v '^#' "$SCRIPT_DIR/refusals.tsv" | awk -F'\t' '$1 != 12 && $5 ~ /--engine=vm/ { f = 1 } END { exit !f }'; then
    bad "refusals: a text outside row 12 names --engine=vm"
else ok "refusals: no text outside row 12 names --engine=vm"; fi

# ---- 4. a `.rxt` definition that holds an `&`, used by another pattern ----
def_one() {   # $1 name, $2 caller, $3 definition, $4 the text after "target 'caller': "
    local d="$WORKDIR/def" got rc
    mkdir -p "$d"
    printf 'target = caller\n\npattern %s\nname caller\n\npattern %s\nname two\n' "$2" "$3" >"$d/$1.rxt"
    got="$(cd "$d" && "$TIMEOUT_BIN" 60 "$PCREC" --features all,bool-ops "$1.rxt" -o "$1.c" 2>&1)"; rc=$?
    if [ "$rc" != 0 ] && [ "$got" = "pcrec: $1.rxt:3: target 'caller': $4" ]; then ok "definition: $1"
    else bad "definition: $1: rc $rc: $got"; fi
}
# The caller's features come from the command line ($2), the definition's from its own line ($3, "-": it has none).
def_features() {   # $1 name, $2 features, $3 the definition's line, $4 the pattern, $5 text wanted, or "match N" on the subject a&~b
    local d="$WORKDIR/def" got rc line=""
    mkdir -p "$d"
    [ "$3" = "-" ] || line="$3"$'\n'
    printf 'target = caller\n\npattern (?&two)\nname caller\n\npattern %s\nname two\n%s' "$4" "$line" >"$d/$1.rxt"
    got="$(cd "$d" && "$TIMEOUT_BIN" 60 "$PCREC" --features "$2" --emit-main "$1.rxt" -o "$1.c" 2>&1)"; rc=$?
    if [ "$rc" = 0 ]; then
        # shellcheck disable=SC2086
        "$CC" -O1 ${GENCFLAGS:-} ${SANFLAGS:-} -o "$d/$1" "$d/$1.c" && got="$("$TIMEOUT_BIN" 60 "$d/$1" 'a&~b')"
    fi
    if [ "$got" = "$5" ]; then ok "definition: $1"
    else bad "definition: $1: rc $rc: $got"; fi
}
CALL="a subroutine call into or inside '&' is not supported yet"
def_one called      'x(?&two)'     'a&b'            "$CALL; write the group out where it is called (pattern offset 1)"
def_one in_operand  'x&(?&two)'    'ab'             "$CALL; write the group out where it is called (pattern offset 2)"
def_one recursive   'x(?&two)'     '(?:a&b)(?&two)?' "$CALL (pattern offset 1)"
def_one nested      'x(?&two)'     'a&~(?:b&c)'     "definition 'two' (nested.rxt:6): '&' inside a filter of another '&' is not supported yet (pattern offset 7)"
def_one both_nested '(?&two)x&~(?:b&c)' 'a&~(?:b&c)' "'&' inside a filter of another '&' is not supported yet (pattern offset 14)"
clash() { echo "pcrec: $1.rxt:3: target 'caller': definition 'two' disagrees with this artifact on module 'bool-ops': its \`features\` line $2 it and the artifact's list $3 ($1.rxt:6); one artifact, one list (pattern offset 0)"; }
def_features off_in_def   all,bool-ops 'features all'          'a&~b' "$(clash off_in_def 'does not name' 'does')"
def_features only_in_def  all,bool-ops 'features only classes' 'ab'   "$(clash only_in_def 'does not name' 'does')"
def_features on_in_def    all          'features all,bool-ops' 'a&~b' "$(clash on_in_def 'names' 'does not')"
def_features both_on      all,bool-ops 'features bool-ops'     'a&~b' "pcrec: both_on.rxt:3: target 'caller': $CALL; write the group out where it is called (pattern offset 0)"
def_features both_off     all          'features classes'      'a&~b' "match 0 4"
def_features no_line      all          -                       'a&~b' "match 0 4"

# ---- 5. the resolver ----
# span.c again, calling the check's counter at every basic block; it stands in front of the library's own.
# shellcheck disable=SC2086
if ! "$CC" -O1 -g -std=gnu11 -I"$ROOT_DIR/lib" -I"$ROOT_DIR/src" $SANFLAGS -fsanitize-coverage=trace-pc \
        -c -o "$WORKDIR/span_count.o" "$ROOT_DIR/src/opt/span.c" ||
   ! unit_build "$WORKDIR/resolver_check" "$SCRIPT_DIR/resolver_check.c" "$WORKDIR/span_count.o"; then
    echo "bool-ops: FAILED TO BUILD resolver_check.c" >&2; exit 1
fi
"$TIMEOUT_BIN" 300 "$WORKDIR/resolver_check" >"$WORKDIR/resolver.out"; rc=$?
grep -A1 '^FAIL' "$WORKDIR/resolver.out" >&2
np="$(grep -c '^PASS' "$WORKDIR/resolver.out")"
if [ "$rc" -eq 0 ] && [ "$np" -eq 48 ]; then ok "resolver: 32 trees, 9 refusals at their anchor, 5 records after the derivation, 2 counted costs"
else bad "resolver: rc $rc, $np of 48 cases"; fi

# ---- 6. the machines, against libpcre2 and the definition: the slice (the full run is `make test-span-check`) ----
JOBS="$JOBS" bash "$SCRIPT_DIR/run_span_check.sh" slice >"$WORKDIR/span.out" 2>&1; rc=$?
cat "$WORKDIR/span.out"
pass=$((pass + $(grep -c '^PASS: ' "$WORKDIR/span.out")))
fail=$((fail + $(grep -c '^FAIL: ' "$WORKDIR/span.out")))
if [ "$rc" -ne 0 ] && ! grep -q '^FAIL: ' "$WORKDIR/span.out"; then bad "span_check: rc $rc and no FAIL line"; fi

echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" -eq 0 ]
