#!/usr/bin/env bash
# tests/axes/giveup1_key_check.sh -- GIVEUP1_ALLOWANCE's text identity
# (fsfix 4). run_axes.sh admits a one-sided give-up by its manifest key; the
# sr_depth.rxt entries are keyed `<file>@<pattern line> :: <case line>` so a
# comment edit above them cannot unname them (trailgc's 8-line header moved
# eleven line keys and turned test-axes red). This check loads the real table
# and lookup out of run_axes.sh and holds:
#   1. every sr_depth text key resolves at its CURRENT line (the table is
#      reachable, not merely present);
#   2. the same file with comment lines inserted above still resolves
#      (the property the key exists for);
#   3. a case whose subject text changed does NOT resolve (admission is by
#      the case, not by the file or the line number alone);
#   4. (lane vlbfix2) GROUP J, the one internal-arm harness-lever row, whose
#      65,535-character subject run_axes.sh spells by construction: it
#      resolves at its case in the real file, not at the block's match case
#      beside it, not for another flag, and not once its subject is one
#      character shorter.
#   5. (lane vlbfix4) GROUP I's FILE-FREE keys (`@pattern ... :: case`):
#      one key names its case in inlookaround_self.rxt AND its D27 duplicate
#      in vlb2_match.rxt, not for another flag, not with a changed subject.
#   6. (lane k262late) GROUP K's list, giveup1_k262.tsv: every row names a case
#      that stands in k262_needed_proof.rxt, and the table holds every row.
# Sabotage S1853 plants a line-number lookup and loses (2).
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
RUN="${RUN_AXES:-$ROOT_DIR/tests/axes/run_axes.sh}"   # RUN_AXES: sabotage hook
TMP="$(mktemp -d "${TMPDIR:-/var/tmp}/giveup1_key.XXXXXX")" || exit 1
trap 'rm -rf "$TMP"' EXIT
pass=0 fail=0
ok()  { pass=$((pass + 1)); echo "PASS: $1"; }
bad() { fail=$((fail + 1)); echo "FAIL: $1"; }

# the table and the two lookup functions, verbatim, under a scratch ROOT_DIR
eval "$(sed -n '/^declare -A GIVEUP1_ALLOWANCE=(/,/^giveup1_named() {/p' "$RUN" | sed '$d')"
eval "$(sed -n '/^giveup1_named() {/,/^}/p' "$RUN")"
REL=tests/recursion/d27/sr_depth.rxt
FLAG=-fno-req-byte
mapfile -t KEYS < <(printf '%s\n' "${!GIVEUP1_ALLOWANCE[@]}" | grep -F -- "$FLAG|$REL@" | LC_ALL=C sort)
[ "${#KEYS[@]}" -eq 11 ] && ok "the table holds 11 text-keyed sr_depth entries" \
    || bad "the table holds ${#KEYS[@]} text-keyed sr_depth entries, want 11"

# 1. the real file: the cases at the lines the full suite reported
n=0
for l in 91 165 166 167 168 169 187 188 189 190 191; do
    giveup1_named "$FLAG" "$ROOT_DIR/$REL:$l" && n=$((n + 1))
done
[ "$n" = 11 ] && ok "all 11 sr_depth cases resolve in the real file" \
    || bad "only $n of 11 sr_depth cases resolve in the real file (is the table stale?)"

# 2. a comment edit above them
mkdir -p "$TMP/tests/recursion/d27"
{ for i in 1 2 3 4 5 6 7 8 9; do echo "# inserted comment $i"; done; cat "$ROOT_DIR/$REL"; } > "$TMP/$REL"
ROOT_DIR="$TMP"; n=0
for l in 100 174 175 176 177 178 196 197 198 199 200; do
    giveup1_named "$FLAG" "$TMP/$REL:$l" && n=$((n + 1))
done
[ "$n" = 11 ] && ok "all 11 still resolve after 9 comment lines are inserted above them" \
    || bad "only $n of 11 resolve after a comment edit above them"

# 3. a changed case is not named
sed 's/^n "bbb"$/n "bbbb"/' "$ROOT_DIR/$REL" > "$TMP/$REL.x" && mv "$TMP/$REL.x" "$TMP/$REL"
if giveup1_named "$FLAG" "$TMP/$REL:100"; then
    bad "a case whose subject changed (n \"bbbb\") is still named"
else
    ok "a case whose subject changed is not named"
fi
# 4. GROUP J (lane vlbfix2)
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
JREL=tests/lookaround/d27/vlb2_match.rxt
# the lever's spelling is read from run_axes.sh (the fence's allowlist), not repeated here
JFLAG=$(grep -o 'GIVEUP1_ALLOWANCE\["-[^|]*-min-[^|]*' "$ROOT_DIR/tests/axes/run_axes.sh" | head -1 | cut -d'"' -f2)
jl=$(grep -n '^pattern (a{65535})(?<=\\1)x$' "$ROOT_DIR/$JREL" | head -1 | cut -d: -f1)
jl=$(( ${jl:-0} + 4 ))     # pattern, features, oracle, m, then the n case
if giveup1_named "$JFLAG" "$ROOT_DIR/$JREL:$jl" \
   && ! giveup1_named "$JFLAG" "$ROOT_DIR/$JREL:$((jl - 1))" \
   && ! giveup1_named "-fno-start-set" "$ROOT_DIR/$JREL:$jl"; then
    ok "the no-min-width row names its case ($JREL:$jl) and nothing beside it"
else
    bad "the no-min-width row does not name exactly its case at $JREL:$jl"
fi
mkdir -p "$TMP/tests/lookaround/d27"
sed "${jl}s/^n \"a/n \"/" "$ROOT_DIR/$JREL" > "$TMP/$JREL"
ROOT_DIR="$TMP"
if giveup1_named "$JFLAG" "$TMP/$JREL:$jl"; then
    bad "the no-min-width row still names its case with a one-shorter subject"
else
    ok "the no-min-width row does not name a one-shorter subject"
fi
# 5. GROUP I's FILE-FREE keys (lane vlbfix4, ruling R-1 "file-free-key"):
#    `@pattern ... :: case` names the case in ANY file, and only that case.
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
IKEYS=$(printf '%s\n' "${!GIVEUP1_ALLOWANCE[@]}" | grep -c '^-fno-[a-z-]*|@pattern ')
[ "$IKEYS" -eq 6 ] && ok "the table holds 6 file-free GROUP I keys" \
    || bad "the table holds $IKEYS file-free GROUP I keys, want 6"
IREL=tests/recursion/inlookaround_self.rxt
DREL=tests/lookaround/d27/vlb2_match.rxt
IPAT='^pattern ((?<=(?2)))(a(?=(?1)))$'
il=$(grep -n "$IPAT" "$ROOT_DIR/$IREL" | head -1 | cut -d: -f1)
dl=$(grep -n "$IPAT" "$ROOT_DIR/$DREL" | head -1 | cut -d: -f1)
il=$(awk -v s="${il:-0}" 'NR>s && /^n "a"$/{print NR; exit}' "$ROOT_DIR/$IREL")
dl=$(awk -v s="${dl:-0}" 'NR>s && /^n "a"$/{print NR; exit}' "$ROOT_DIR/$DREL")
if [ -n "$il" ] && [ -n "$dl" ] \
   && giveup1_named "-fno-start-set" "$ROOT_DIR/$IREL:$il" \
   && giveup1_named "-fno-start-set" "$ROOT_DIR/$DREL:$dl" \
   && giveup1_named "--engine=vm -fno-start-set" "$ROOT_DIR/$DREL:$dl"; then
    ok "one file-free key names n \"a\" in both $IREL:$il and its D27 duplicate $DREL:$dl"
else
    bad "the file-free key does not name n \"a\" in both files ($IREL:${il:-?}, $DREL:${dl:-?})"
fi
if [ -n "$dl" ] && ! giveup1_named "-fno-req-byte" "$ROOT_DIR/$DREL:$dl"; then
    ok "the file-free key does not name the case for another flag"
else
    bad "the file-free key names the D27 case for -fno-req-byte"
fi
mkdir -p "$TMP/tests/lookaround/d27"
sed "${dl:-1}s/^n \"a\"$/n \"aa\"/" "$ROOT_DIR/$DREL" > "$TMP/$DREL"
ROOT_DIR="$TMP"
if giveup1_named "-fno-start-set" "$TMP/$DREL:${dl:-1}"; then
    bad "the file-free key still names the D27 case with a changed subject (n \"aa\")"
else
    ok "the file-free key does not name a changed subject (n \"aa\")"
fi
# 6. GROUP K (lane k262late)
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
KREL=tests/lookaround/k262_needed_proof.rxt
awk -v R="$KREL" '/^pattern /{p=$0} /^ns? /{print R "@" p " :: " $0}' "$ROOT_DIR/$KREL" | LC_ALL=C sort -u > "$TMP/k_cases"
grep -v '^#' "$ROOT_DIR/tests/axes/giveup1_k262.tsv" > "$TMP/k_rows"
cut -f2- "$TMP/k_rows" | LC_ALL=C sort -u > "$TMP/k_keys"
kn=$(wc -l < "$TMP/k_rows"); kh=0
kstale=$(LC_ALL=C comm -23 "$TMP/k_keys" "$TMP/k_cases" | wc -l)
while IFS=$'\t' read -r kf kc; do [ -n "${GIVEUP1_ALLOWANCE[$kf|$kc]:-}" ] && kh=$((kh + 1)); done < "$TMP/k_rows"
if [ "$kn" -gt 0 ] && [ "$kh" = "$kn" ] && [ "$kstale" = 0 ]; then
    ok "GROUP K: all $kn rows of giveup1_k262.tsv are in the table and name a standing no-match case"
else
    bad "GROUP K: $kh of $kn rows in the table, $kstale key(s) name no case of $KREL"
fi
echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" = 0 ]
