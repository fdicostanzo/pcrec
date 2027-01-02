#!/usr/bin/env bash
# tests/bool_ops/run_bool_ops_tests.sh — module `bool-ops`, `A & B` and `A & ~B` ([CHECKERS] U7b; design
# docs/design/checkers/span_row.md): what the package may not touch while it is off, the plain spellings while it is on,
# every refusal's whole text and the programs next to them that run, the anchor resolver, every size limit (limits.tsv),
# (U7c) the machines built in process, (U7d) the emitted C and (U7e) the public pages' examples (pages_check.py).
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

WORKDIR="$(mktemp -d "$TMPDIR/tmp.XXXXXXXXXX")"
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
if [ "$got_n" = "$want_n" ] && [ "$want_n" -eq 98 ] && [ "$rows" = "1 10 11 12 13 2 3 4 5 6 7 8 9 empty tilde " ]; then
    ok "refusals: $got_n texts, whole, over all 13 rows and the two of the grammar"
else
    grep '^BAD' "$RES" >&2
    bad "refusals: $got_n of $want_n texts (pinned 98); rows with a passing case: $rows"
fi
# No refusal of an `&` program may offer the VM; row 12 names the option the caller gave.
if grep -v '^#' "$SCRIPT_DIR/refusals.tsv" | awk -F'\t' '$1 != 12 && $5 ~ /--engine=vm/ { f = 1 } END { exit !f }'; then
    bad "refusals: a text outside row 12 names --engine=vm"
else ok "refusals: no text outside row 12 names --engine=vm"; fi

# ---- 3b. the programs beside the refusals: they compile and answer ----
run_one() {   # one runs.tsv line, $2 its number
    local opt pat sub want got rc d="$WORKDIR/run.$2"
    IFS=$'\t' read -r opt pat sub want <<<"$1"
    [ "$opt" = "-" ] && opt=""
    # shellcheck disable=SC2086
    if [ "$sub" = "-" ]; then got="$("$TIMEOUT_BIN" 60 "$PCREC" --features all,bool-ops $opt --pattern "$pat" 2>&1)"
    else
        got="$("$TIMEOUT_BIN" 60 "$PCREC" --features all,bool-ops $opt -p rx --emit-main -o "$d.c" --pattern "$pat" 2>&1 &&
            "$TIMEOUT_BIN" 60 "$CC" -O1 ${GENCFLAGS:-} ${SANFLAGS:-} -o "$d" "$d.c" 2>&1 && printf -v sub %b "$sub" && "$TIMEOUT_BIN" 60 "$d" "$sub")"
    fi
    if [ "$got" = "$want" ]; then echo OK; else echo "BAD [$opt $pat] on $sub: $got, want $want"; fi
}
export -f run_one
export WORKDIR CC GENCFLAGS SANFLAGS
RES="$WORKDIR/runs.out"
grep -v '^#' "$SCRIPT_DIR/runs.tsv" | awk '{ printf "%s%c%d%c", $0, 0, NR, 0 }' | xargs -0 -P "$JOBS" -n 2 bash -c 'run_one "$@"' _ >"$RES"
got_n="$(grep -c '^OK' "$RES")"
if [ "$got_n" -eq 31 ] && [ "$(grep -vc '^#' "$SCRIPT_DIR/runs.tsv")" -eq 31 ]; then ok "runs: 31 programs beside the refusals compile and answer"
else grep -v '^OK' "$RES" >&2; bad "runs: $got_n of 31"; fi

# ---- 3c. every size limit: the last program that fits builds on the DFA, the next is refused by a text that helps ----
limit_one() {   # one limits.tsv line, $2 its number
    local what opt pre unit count suf want got rc pat i
    IFS=$'\t' read -r what opt pre unit count suf want <<<"$1"
    [ "$opt" = "-" ] && opt=""; [ "$pre" = "-" ] && pre=""; [ "$suf" = "-" ] && suf=""
    pat="$pre"
    [ "$count" = 0 ] || for ((i = 0; i < count; i++)); do pat+="$unit"; done
    case "$want" in builds|*'(pattern offset '*) ;; *) want+=" (pattern offset 0)" ;; esac
    # shellcheck disable=SC2086
    got="$("$TIMEOUT_BIN" 120 "$PCREC" --features all,bool-ops $opt --warn-emit-bytes=0 -p rx -o "$WORKDIR/limit.$2.c" --pattern "$pat$suf" 2>&1)"; rc=$?
    got="$(sed -E 's/large: [0-9]+ bytes/large: N bytes/; s/~[0-9]+ KB/~N KB/' <<<"$got")"
    if [ "$want" = builds ]; then
        if [ "$rc" = 0 ] && grep -q '^#define RX_ENGINE "dfa"' "$WORKDIR/limit.$2.c"; then echo "OK $what"; else echo "BAD $what: rc $rc, want a DFA artifact: ${got:0:300}"; fi
    elif [ "$rc" = 1 ] && [ "$got" = "pcrec: $want" ]; then echo "OK $what"
    else echo "BAD $what: rc $rc: ${got:0:400}"; fi
}
export -f limit_one
RES="$WORKDIR/limits.out"
grep -v '^#' "$SCRIPT_DIR/limits.tsv" | awk '{ printf "%s%c%d%c", $0, 0, NR, 0 }' | xargs -0 -P "$JOBS" -n 2 bash -c 'limit_one "$@"' _ >"$RES"
got_n="$(grep -c '^OK' "$RES")"
if [ "$got_n" -eq 24 ] && [ "$(grep -vc '^#' "$SCRIPT_DIR/limits.tsv")" -eq 24 ]; then ok "limits: 24 programs at their limits"
else grep -v '^OK' "$RES" >&2; bad "limits: $got_n of 24"; fi
if grep -v '^#' "$SCRIPT_DIR/limits.tsv" | grep -E -- '--engine=vm|--unroll|-fno-long-lookaround-dfa'; then bad "limits: a text offers what cannot help an '&'"
else ok "limits: no text offers the VM, --unroll or -fno-long-lookaround-dfa"; fi

# ---- 3d. what a build costs, and what it does not remember ----
traced() {   # $1 a pattern: its build trace in $WORKDIR/trace
    PCREC_DFA_BUILD_TRACE=1 "$TIMEOUT_BIN" 120 "$PCREC" --features all,bool-ops --warn-emit-bytes=0 -p rx -o "$WORKDIR/traced.c" --pattern "$1" 2>"$WORKDIR/trace"
}
# A program over the source limit is built more than once, and no build may be answered from the memo ([G9]).
# It must match the empty text too: only a machine built over an NFA whose filters stand already (the retry machine) looks
# the memo up at the work count it was stored at, so only that one could hit.
traced '(?:[a-z0-9 ]*&.*alpha.*&.*bravo.*&.*charlie.*&.*delta.*&.*echo.*&.*foxtrot.*&.*golf.*)?'; rc=$?
b="$(grep -c 'site=retry' "$WORKDIR/trace")"; h="$(grep -c 'memo=hit' "$WORKDIR/trace")"
if [ "$rc" = 0 ] && [ "$b" -ge 2 ] && [ "$h" = 0 ]; then ok "memo: a program built $b times, none from the memo"
else bad "memo: rc $rc, $b builds of the retry machine, $h answered from the memo"; fi
# A filter that turns the empty stretch away leaves no find-all retry machine to build.
n=0; r_bad=""
while IFS=$'\t' read -r pat want; do
    n=$((n + 1)); traced "$pat"; rc=$?; got="$(grep -c 'site=retry' "$WORKDIR/trace")"
    [ "$rc" = 0 ] && [ "$got" = "$want" ] || r_bad="$r_bad [$pat: rc $rc, $got retry machines, want $want]"
done <<'EOF'
.*&..	0
.*&.*a.*	0
a*&~(?:)	0
a*&b*&~a*	0
(?:a*&~aa)b	0
a*&~aa	1
a*&b*&~aa	1
(?:a*&..)?	1
EOF
if [ -z "$r_bad" ] && [ "$n" -eq 8 ]; then ok "retry: 8 programs, a retry machine only where an empty match can be reported"
else bad "retry: $n of 8:$r_bad"; fi
# What building a filter takes is given back: these 320 held 616 MB, and hold about 60.
case "${SANFLAGS:-}" in
*address*) echo "NOTE: memory: not asked under AddressSanitizer, which maps more than the bound itself" ;;
*)  many="a(?:b"; for ((i = 0; i < 320; i++)); do many+='&~.*a.{12}'; done
    if (ulimit -v 200000; "$TIMEOUT_BIN" 120 "$PCREC" --features all,bool-ops -p rx -o "$WORKDIR/many.c" --pattern "$many)") 2>"$WORKDIR/many.err"; then
        ok "memory: 320 filters of 8,192 states each in under 200 MB"
    else bad "memory: 320 filters in under 200 MB: $(head -c 300 "$WORKDIR/many.err")"; fi ;;
esac
# The size warning of a DFA artifact names no unroll factor, which does nothing there; `&` filters only where there is
# one; and tables never, since behind a `^` the machine is code.
warned() {   # $1 pattern, $2 the sentence the warning must hold
    "$TIMEOUT_BIN" 60 "$PCREC" --features all,bool-ops --warn-emit-bytes=1000 -p rx -o "$WORKDIR/warn.c" --pattern "$1" 2>"$WORKDIR/warn.err" &&
        grep -qF "over --warn-emit-bytes=1000. $2 See docs/spec/tuning.md" "$WORKDIR/warn.err"
}
if warned 'a+&aa' "The DFA grows with repeat counts, alternatives and '&' filters."; then ok "warning: a program with an & is told what its DFA grows with"
else bad "warning: $(cat "$WORKDIR/warn.err")"; fi
if warned '^a{20}' "The DFA grows with repeat counts and alternatives."; then ok "warning: a program without an & is told of no filters"
else bad "warning: $(cat "$WORKDIR/warn.err")"; fi

# ---- 4. a `.rxt` definition that holds an `&`, used by another pattern ----
def_one() {   # $1 name, $2 caller, $3 definition, $4 the text after "target 'caller': ", $5 more options
    local d="$WORKDIR/def" got rc
    mkdir -p "$d"
    printf 'target = caller\n\npattern %s\nname caller\n\npattern %s\nname two\n' "$2" "$3" >"$d/$1.rxt"
    # shellcheck disable=SC2086
    got="$(cd "$d" && "$TIMEOUT_BIN" 60 "$PCREC" --features all,bool-ops ${5:-} "$1.rxt" -o "$1.c" 2>&1)"; rc=$?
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
def_one own_first  'xxxxxx(?>a|ab)c(?&two)(?:a&a)' '(?>b|bc)c' "this atomic group needs the VM engine, which cannot run '&' (pattern offset 6)"
def_one atomic     'xxxxxx(?&two)(?:a&a)' '(?>b|bc)c' "definition 'two' (atomic.rxt:6): this atomic group needs the VM engine, which cannot run '&' (pattern offset 0)"
def_one vm_only    'x(?&two)(?:a&a)' '(z)\1' "definition 'two' (vm_only.rxt:6): \\1 needs the VM engine, which cannot run '&' (pattern offset 3)"
ISLAND="'&' beside a word boundary over the Unicode word set is not supported yet; restrict the boundary's word set, as (?aW:\\b)"
def_one island     '(?:a&a)(?&two)' 'xx\bz' "definition 'two' (island.rxt:6): $ISLAND (pattern offset 2)" '--ucp -e utf8'
def_one island_own 'aaaa\b(?&two)(?:a&a)' '\bz' "$ISLAND (pattern offset 4)" '--ucp -e utf8'
def_one empty      'x(?&two)' 'a&' "definition 'two' (empty.rxt:6): '&' has an empty operand; write (?:) for the empty text (pattern offset 2)"
def_one tilde      'x(?&two)' 'a~' "definition 'two' (tilde.rxt:6): '~' stands only at the very start of an operand of '&', before any option setting; write \\~ for the character (pattern offset 1)"
def_one complement 'x(?&two)' '~a' "definition 'two' (complement.rxt:6): '&' needs a part that matches text; every part here is a complement; for any text except B, write (?s:.*)&~B (pattern offset 0)"
def_one flag       'x(?&two)' '(?i)a&b' "definition 'two' (flag.rxt:6): an inline flag is in force around '&', which is not supported yet; write it on each part that needs it, operands included, as (?i:...) (pattern offset 5)"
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
if [ "$rc" -eq 0 ] && [ "$np" -eq 49 ]; then ok "resolver: 33 trees, 9 refusals at their anchor, 5 records after the derivation, 2 counted costs"
else bad "resolver: rc $rc, $np of 49 cases"; fi

# ---- 6. the machines, then the emitted C, against libpcre2 and the definition: slices (the full runs are `make test-span-check`) ----
for mode in slice emit-slice; do
    JOBS="$JOBS" bash "$SCRIPT_DIR/run_span_check.sh" "$mode" >"$WORKDIR/span.out" 2>&1; rc=$?
    cat "$WORKDIR/span.out"
    pass=$((pass + $(grep -c '^PASS: ' "$WORKDIR/span.out")))
    fail=$((fail + $(grep -c '^FAIL: ' "$WORKDIR/span.out")))
    if [ "$rc" -ne 0 ] && ! grep -q '^FAIL: ' "$WORKDIR/span.out"; then bad "span_check $mode: rc $rc and no FAIL line"; fi
done

# ---- 7. the public pages against pages.rxt ----
python3 -I "$SCRIPT_DIR/pages_check.py" >"$WORKDIR/pages.out" 2>&1; rc=$?
cat "$WORKDIR/pages.out"
pass=$((pass + $(grep -c '^PASS: ' "$WORKDIR/pages.out")))
fail=$((fail + $(grep -c '^FAIL: ' "$WORKDIR/pages.out")))
if [ "$rc" -ne 0 ]; then bad "pages_check.py: rc $rc"; fi

echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" -eq 0 ]
