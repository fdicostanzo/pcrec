#!/usr/bin/env bash
# tests/findings/run_findings_tests.sh — [FINDINGS] B1: the findings seam's
# DATA, STORE, STAMP and STRUCTURE, checked against sources the compiler does
# not share (docs/design/findings/design.md §8.1, §11.4, §11.6, §11.7, §13 B1).
#
#   §1 VALUES    the shipped library's normalization of the embedded default
#                equals tests/findings/default_ppm.tsv (RUNEST's own dump of
#                the table B1 replaced), sums to 1,000,000 with no byte under
#                the floor; and the §2.5 test vectors agree with an
#                INDEPENDENT python implementation (findings_ref.py) written
#                from the spec, never from the C. Replaces
#                run_offset_skip.sh's old §1.
#   §2 EMBED     every src/findings/<name>.rxt is in the store, and the text
#                the library returns is the committed file byte for byte; no
#                store name lacks a file (§8.1 [r2 A-3]).
#   §3 AGREEMENT the PRE-PARSED table a compile reads equals a fresh parse of
#                the embedded text by the library's own reader, block for
#                block (§13 B1 (3): generated from the same text, checked).
#   §4 STAMP     `<PREFIX>_FINDINGS` on real artifacts of both engines: the
#                digest equals findings_ref.py's over default_ppm.tsv; `-e
#                utf8` stamps `byte-rate=none`; a compile that asks nothing
#                stamps ""; and `rx_info.findings` mirrors the macro (§11.6).
#   §5 STRUCTURE structural_check.py (§6.3, §11.7): no reader tests a rate,
#                no rate table outside src/core/findings.c, no table pointer
#                in a *Sel struct.
#   §6-§11       [B2] resolution, reach, witnesses, give-up identity, the
#                sampled slice, the table contract (each section's header).
#   §12 SHIPPED  [B5] the generated bundles against their generators, their
#                byte-rates against the reference, and `cpfreq`'s two
#                derivations against Python's own UTF-8 codec.
#   §13 CENSUS   [KNOW-SRC] K0: emit_sweep.py's data mode reproduces a
#                hand-made movers list on data_census/'s fixture change.
#   §14 OBJECT   [WINDOW-E1]: the kit's analysis object, per attempt, against
#                a hand-written table, independent digests and the stamp.
#   §15 C-PERT   [WINDOW-E1]: no artifact moves with data its stamp omits
#                (a perturbed default under the same name and stop).
#
# Verdict: this script's own `checks failed: 0` line, and under make, the
# absence of `*** [test-findings] Error` (BOILERPLATE, r2 S-F13).
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
export LC_ALL=C   # [K35] every sort below compares structured names
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
ANALYZE="${ANALYZE:-$ROOT_DIR/build/pcrec-analyze}"  # [FINDINGS] B6: analyze/, not scripts/pcrec_analyze.py
. "$ROOT_DIR/tests/lib/cc_resolve.sh"
. "$ROOT_DIR/tests/lib/gen_timeout.sh"   # [K37] pcrec_run / gen_cc
WORKDIR="$(mktemp -d "$TMPDIR/tmp.XXXXXXXXXX")"
trap 'rm -rf "$WORKDIR"' EXIT
pass=0; fail=0
ok()  { echo "PASS: $1"; pass=$((pass + 1)); }
bad() { echo "FAIL: $1" >&2; fail=$((fail + 1)); }
REF="python3 $SCRIPT_DIR/findings_ref.py"

PROBE="$WORKDIR/probe"
if ! gen_cc "findings probe" "$CC" -O0 -Wall -Wextra -Werror ${SANFLAGS:-} \
        -I"$ROOT_DIR/lib" -I"$ROOT_DIR/src" -o "$PROBE" \
        "$SCRIPT_DIR/findings_probe.c" "${LIBPCREC:-$ROOT_DIR/build/libpcrec.a}" \
        2>"$WORKDIR/probe.log"; then
    bad "could not build the findings probe against build/libpcrec.a: $(head -3 "$WORKDIR/probe.log")"
    echo "checks passed: $pass"; echo "checks failed: $fail"; exit 1
fi

# =========================================================================
# §1 VALUES
# =========================================================================
"$PROBE" table > "$WORKDIR/table.txt"
dline="$(grep '^default ' "$WORKDIR/table.txt" | head -1)"
if [ -z "$dline" ]; then
    bad "§1 the pre-parsed store has no 'default' block"
else
    echo "$dline" | awk '{print $6}' | tr ',' ' ' > "$WORKDIR/dcounts"
    "$PROBE" normalize < "$WORKDIR/dcounts" > "$WORKDIR/dppm"
    awk -F'\t' '!/^#/ && NF==2 {print $2}' "$SCRIPT_DIR/default_ppm.tsv" | tr '\n' ' ' \
        | sed 's/ $//' > "$WORKDIR/want"
    if [ "$(cat "$WORKDIR/dppm")" = "$(cat "$WORKDIR/want")" ]; then
        ok "§1 the embedded default normalizes to default_ppm.tsv entry for entry (256 bytes)"
    else
        bad "§1 the embedded default does NOT normalize to default_ppm.tsv — the default is no longer the table B1 replaced (design §0.7)"
    fi
    read -r tot mn < <(tr ' ' '\n' < "$WORKDIR/dppm" | awk '{t+=$1; if(NR==1||$1<m)m=$1} END{print t, m}')
    if [ "$tot" = "1000000" ] && [ "$mn" -ge 2 ]; then
        ok "§1 the default's byte-rate sums to exactly 1,000,000 ppm and no byte is under the 2 ppm floor"
    else
        bad "§1 the default's byte-rate sums to $tot with minimum $mn — the cost model reads it as a probability (offset_k_skip.md §4.1)"
    fi
fi
$REF vectors > "$WORKDIR/vec"
nvec="$(wc -l < "$WORKDIR/vec" | tr -d ' ')"
"$PROBE" normalize < "$WORKDIR/vec" > "$WORKDIR/vec.c"
$REF normalize < "$WORKDIR/vec" > "$WORKDIR/vec.py"
if [ "$nvec" -ge 3 ] && cmp -s "$WORKDIR/vec.c" "$WORKDIR/vec.py"; then
    ok "§1 the §2.5 test vectors ($nvec: all-equal, one-nonzero, negative residue) agree with the independent python normalization"
else
    bad "§1 the §2.5 test vectors disagree with findings_ref.py (or none ran: $nvec):"
    diff "$WORKDIR/vec.c" "$WORKDIR/vec.py" | head -4 >&2
fi
printf '%s\n' "$(printf '0 %.0s' $(seq 256) | sed 's/ $//')" | "$PROBE" normalize > "$WORKDIR/zero"
if grep -q '^error -1$' "$WORKDIR/zero"; then
    ok "§1 an all-zero block is refused (-1), never normalized to a table"
else
    bad "§1 an all-zero block normalized to '$(head -c 60 "$WORKDIR/zero")' — design §2.5 step 1 makes it a hard error"
fi

# =========================================================================
# §2 EMBED
# =========================================================================
"$PROBE" names | sort > "$WORKDIR/names"
( cd "$ROOT_DIR/src/findings" && ls *.rxt | sed 's/\.rxt$//' | sort ) > "$WORKDIR/files"
if [ -s "$WORKDIR/files" ] && cmp -s "$WORKDIR/names" "$WORKDIR/files"; then
    ok "§2 the store's names are exactly src/findings/*.rxt ($(wc -l < "$WORKDIR/files" | tr -d ' '))"
else
    bad "§2 the store's names differ from src/findings/*.rxt:"; diff "$WORKDIR/names" "$WORKDIR/files" >&2
fi
while read -r n; do
    "$PROBE" text "$n" > "$WORKDIR/t.$n"
    if cmp -s "$WORKDIR/t.$n" "$ROOT_DIR/src/findings/$n.rxt"; then
        ok "§2 the embedded '$n' is src/findings/$n.rxt byte for byte ($(wc -c < "$WORKDIR/t.$n" | tr -d ' ') bytes)"
    else
        bad "§2 the embedded '$n' differs from src/findings/$n.rxt — the embed dropped, truncated or mis-escaped a byte (design §8.1)"
    fi
done < "$WORKDIR/files"

# =========================================================================
# §3 AGREEMENT
# =========================================================================
"$PROBE" reparse > "$WORKDIR/reparse.txt"
nb="$(wc -l < "$WORKDIR/table.txt" | tr -d ' ')"
if [ "$nb" -ge 1 ] && cmp -s "$WORKDIR/table.txt" "$WORKDIR/reparse.txt"; then
    ok "§3 the pre-parsed table equals the library reader's parse of the embedded text ($nb block(s): bundle, kind, line, serves, 256 counts, provenance source|bytes|fidelity)"
else
    bad "§3 the pre-parsed table ($nb block(s)) and a fresh parse of the embedded text DISAGREE:"
    diff <(cut -c1-120 "$WORKDIR/table.txt") <(cut -c1-120 "$WORKDIR/reparse.txt") | head -6 >&2
fi

# =========================================================================
# §4 STAMP
# =========================================================================
want_digest="$($REF digest "$SCRIPT_DIR/default_ppm.tsv")"
lib_digest="$("$PROBE" default-digest)"
if [ "$lib_digest" = "$want_digest" ]; then
    ok "§4 the library's default digest $lib_digest equals the independent FNV-1a-64 over default_ppm.tsv"
else
    bad "§4 the library's default digest '$lib_digest' is not the reference '$want_digest' (design §7's byte layout)"
fi
# stamp_of FILE -> the macro's value; info_of FILE -> the initializer's
stamp_of() { sed -n 's/^#define RX_FINDINGS "\(.*\)"$/\1/p' "$1"; }
info_of()  { sed -n 's/^    \.findings = "\(.*\)",$/\1/p' "$1"; }
check_stamp() { # check_stamp LABEL EXPECT pcrec-args...
    local lbl="$1" want="$2"; shift 2
    local f="$WORKDIR/s.c"
    if ! pcrec_run "$PCREC" -p rx -o "$f" "$@" >/dev/null 2>&1; then
        bad "§4 [$lbl] did not compile: $*"; return
    fi
    local s i n
    s="$(stamp_of "$f")"; i="$(info_of "$f")"
    n="$(grep -c '^#define RX_FINDINGS ' "$f")"
    if [ "$n" = 1 ] && [ "$s" = "$want" ] && [ "$i" = "$s" ]; then
        ok "§4 [$lbl] RX_FINDINGS \"$s\" and rx_info.findings agree"
    else
        bad "§4 [$lbl] RX_FINDINGS x$n \"$s\" / rx_info.findings \"$i\", expected \"$want\" on both"
    fi
}
check_stamp "byte, DFA"       "byte-rate=default:$want_digest" --pattern 'GET /index\.html'
check_stamp "byte, VM"        "byte-rate=default:$want_digest" --features all --pattern '(a)x\1y'
check_stamp "utf8, DFA"       "byte-rate=none"                 -e utf8 --pattern 'GET /index\.html'
check_stamp "utf8, VM"        "byte-rate=none"                 -e utf8 --features all --pattern '(a)x\1y'
# Nothing asked: the necessary-byte facts denied (so no pick asks) on a
# pattern with no DFA prefilter (so the offset-k selection never runs).
check_stamp "nothing asked"   ""                               -fno-req-byte --pattern '^abc'
# Asked by the offset-k selection alone (the pick denied): the stamp is
# rendered after the LAST reader, so this ask is not lost (design §6.4 rule 2).
check_stamp "offset-k only"   "byte-rate=default:$want_digest" -fno-req-byte --pattern 'abc'

# =========================================================================
# §5 STRUCTURE
# =========================================================================
while IFS= read -r line; do
    case "$line" in
        PASS:*) ok "§5 ${line#PASS: }" ;;
        FAIL:*) bad "§5 ${line#FAIL: }" ;;
    esac
done < <(python3 "$SCRIPT_DIR/structural_check.py" "$ROOT_DIR" 2>&1)


# =========================================================================
# §6 RESOLUTION ([B2]; design §4, §5, §9, §11.5) — the stops, the chain,
# the CLI surface and the listings, against fixtures res_fixtures.py writes
# fresh. Every expected digest is findings_ref.py's (a regex over the
# fixture's `row` lines, normalized and digested in python), never the
# compiler's own.
# =========================================================================
R="$WORKDIR/res"
python3 "$SCRIPT_DIR/res_fixtures.py" "$R"
bdig() { $REF bundle-digest "$@"; }            # bdig FILE [NAME]
anystamp() { sed -n 's/^#define [A-Z0-9_]*_FINDINGS "\(.*\)"$/\1/p' "$1"; }
DDEF="$want_digest"                            # the store default's (§4)
# res_stamp LABEL EXPECT pcrec-args... : compiles to one artifact and holds
# its <PREFIX>_FINDINGS to EXPECT. stderr is kept in $WORKDIR/res.err.
res_stamp() {
    local lbl="$1" want="$2"; shift 2
    local f="$WORKDIR/r.c" got
    rm -f "$f"
    if ! pcrec_run "$PCREC" -p rx -o "$f" "$@" >/dev/null 2>"$WORKDIR/res.err"; then
        bad "§6 [$lbl] did not compile: $(head -c 200 "$WORKDIR/res.err")"; return 1
    fi
    got="$(anystamp "$f")"
    if [ "$got" = "$want" ]; then ok "§6 [$lbl] stamps \"$got\""
    else bad "§6 [$lbl] stamped \"$got\", expected \"$want\""; return 1; fi
}
# res_refuse LABEL NEEDLE pcrec-args... : must refuse, naming NEEDLE.
res_refuse() {
    local lbl="$1" needle="$2"; shift 2
    if pcrec_run "$PCREC" -p rx -o "$WORKDIR/r.c" "$@" >/dev/null 2>"$WORKDIR/res.err"; then
        bad "§6 [$lbl] compiled; it must refuse naming '$needle'"
    elif grep -qF -- "$needle" "$WORKDIR/res.err"; then
        ok "§6 [$lbl] refuses: $(head -c 160 "$WORKDIR/res.err" | tr '\n' ' ')"
    else
        bad "§6 [$lbl] refused without naming '$needle': $(head -c 200 "$WORKDIR/res.err")"
    fi
}
PAT='(x?)([a-z]+)+Z.@\1'
FEAT="--features all"
# #1 S1 over S2 over S3
res_stamp "#1 S1: the compiling file's bundle over -I's" \
    "byte-rate=shadow:$(bdig "$R/s1_shadow.rxt" shadow)" $FEAT -I "$R/A" "$R/s1_shadow.rxt"
res_stamp "#1 S2: -I's bundle for a --pattern compile (R12, #16)" \
    "byte-rate=shadow:$(bdig "$R/A/shadow.rxt")" $FEAT -I "$R/A" --analysis shadow --pattern "$PAT"
res_stamp "#1 S2 over S3: an -I default.rxt answers an explicit 'default'" \
    "byte-rate=default:$(bdig "$R/A/default.rxt")" $FEAT -e utf8 -I "$R/A" --analysis default --pattern "$PAT"
# #2 -I order is the search order
res_stamp "#2 -I A -I B finds A's" "byte-rate=ord:$(bdig "$R/A/ord.rxt")" \
    $FEAT -I "$R/A" -I "$R/B" --analysis ord --pattern "$PAT"
res_stamp "#2 -I B -I A finds B's" "byte-rate=ord:$(bdig "$R/B/ord.rxt")" \
    $FEAT -I "$R/B" -I "$R/A" --analysis ord --pattern "$PAT"
# #3 self-shadow: `default` including <default> resolves from the NEXT stop
res_stamp "#3 self-include resolves past its own stop (byte: the store's default)" \
    "byte-rate=default:$DDEF" $FEAT -e byte -I "$R/A" --analysis default --pattern "$PAT"
# #4 a non-self cycle; #5 the depth limit
res_refuse "#4 a non-self include cycle" "include cycle: cyca -> cycb -> cyca" \
    $FEAT -I "$R/A" --analysis cyca --pattern "$PAT"
res_refuse "#5 a nine-link chain" "PCREC_MAX_FIND_CHAIN" \
    $FEAT -I "$R/A" --analysis d1 --pattern "$PAT"
res_stamp "#5 an eight-link chain is within the limit" \
    "byte-rate=d2:$(bdig "$R/A/d2.rxt")" $FEAT -I "$R/A" --analysis d2 --pattern "$PAT"
# #6 unknown name, the stops listed
res_refuse "#6 an unknown name lists the stops" "searched: -I $R/A, the built-in store" \
    $FEAT -I "$R/A" --analysis nosuch --pattern "$PAT"
# #7 fall-through, one bundle per file, exact-case names
if res_stamp "#7 an -I file with no such bundle falls through to the next" \
    "byte-rate=lib:$(bdig "$R/B/lib.rxt")" $FEAT -I "$R/A" -I "$R/B" --analysis lib --pattern "$PAT"; then
    if grep -qF "$R/A/lib.rxt defines no analysis 'lib'" "$WORKDIR/res.err"; then
        ok "§6 [#7] the fall-through prints its note naming the file"
    else
        bad "§6 [#7] the fall-through printed no note: $(head -c 200 "$WORKDIR/res.err")"
    fi
fi
res_refuse "#7 an -I file with two bundles" "defines 2 analyses" \
    $FEAT -I "$R/A" --analysis two --pattern "$PAT"
res_refuse "#7 'Mixed.rxt' never answers 'mixed' (exact directory entry)" "unknown analysis 'mixed'" \
    $FEAT -I "$R/A" --analysis mixed --pattern "$PAT"
# #8 a name defined twice in the compiling file
res_refuse "#8 a bundle name defined twice in one file" "dup" $FEAT "$R/dup.rxt"
# #9 a planted default.rxt moves nothing that did not name it (F-11)
mkdir -p "$WORKDIR/p9a" "$WORKDIR/p9b"
if pcrec_run "$PCREC" -p rx -o "$WORKDIR/p9a/x.c" $FEAT --pattern "$PAT" >/dev/null 2>&1 &&
   pcrec_run "$PCREC" -p rx -o "$WORKDIR/p9b/x.c" $FEAT -I "$R/A" --pattern "$PAT" >/dev/null 2>&1 &&
   cmp -s "$WORKDIR/p9a/x.c" "$WORKDIR/p9b/x.c"; then
    ok "§6 [#9] an -I dir holding default.rxt leaves an unnamed compile byte-identical (the terminal is by identity)"
else
    bad "§6 [#9] an -I dir holding default.rxt MOVED an artifact that named no analysis (design §0.6)"
fi
# #10 an explicit include <default> reaches the store and is not repeated
pcrec_run "$PCREC" --list-analysis withdef -I "$R/B" > "$WORKDIR/l10" 2>&1
n10="$(awk '/^#section chain/{s=1;next} /^#section/{s=0} s&&!/^#/' "$WORKDIR/l10" | wc -l | tr -d ' ')"
if [ "$n10" = 2 ] && awk -F'\t' '$1=="1"&&$2=="default"&&$3=="store"{f=1} END{exit !f}' "$WORKDIR/l10"; then
    ok "§6 [#10] include <default> reaches the store's default, and the terminal is not added twice (2 links)"
else
    bad "§6 [#10] the chain of 'withdef' has $n10 link(s), expected withdef + the store's default"
fi
# #11 per-(query, encoding) fall-through: one query, one block (F-5's detector)
res_stamp "#11 byte falls through to the next link's block" \
    "byte-rate=default:$DDEF" $FEAT -e byte -I "$R/B" --analysis withdef --pattern "$PAT"
res_stamp "#11 utf8 answers from the bundle's own block" \
    "byte-rate=withdef:$(bdig "$R/B/withdef.rxt")" $FEAT -e utf8 -I "$R/B" --analysis withdef --pattern "$PAT"
# the no-query note (design §9): the SELECTED chain declares nothing under -e
if pcrec_run "$PCREC" -p rx -o "$WORKDIR/r.c" $FEAT -e utf8 -I "$R/A" --analysis byteonly --pattern "$PAT" >/dev/null 2>"$WORKDIR/res.err" &&
   grep -qF "analysis 'byteonly' declares no query under -e utf8" "$WORKDIR/res.err" &&
   [ "$(anystamp "$WORKDIR/r.c")" = "byte-rate=none" ]; then
    ok "§6 [note] a selected chain declaring nothing under -e utf8 notes it and stamps byte-rate=none"
else
    bad "§6 [note] no 'declares no query' note, or a wrong stamp: $(head -c 200 "$WORKDIR/res.err")"
fi
# #12 the fill-only CLI (F-8) and the config-variant spelling (design §3.2)
mkdir -p "$WORKDIR/o12"
if pcrec_run "$PCREC" $FEAT -I "$R/A" --analysis shadow -o "$WORKDIR/o12" "$R/fill.rxt" >/dev/null 2>"$WORKDIR/res.err"; then
    s_cfg="$(anystamp "$WORKDIR/o12/t_cfg.c")"; s_none="$(anystamp "$WORKDIR/o12/t_none.c")"
    s_plain="$(anystamp "$WORKDIR/o12/t_plain.c")"
    d_ord="$(bdig "$R/A/ord.rxt")"; d_sh="$(bdig "$R/A/shadow.rxt")"
    if [ "$s_cfg" = "byte-rate=ord:$d_ord" ] && [ "$s_none" = "byte-rate=shadow:$d_sh" ] &&
       [ "$s_plain" = "byte-rate=shadow:$d_sh" ]; then
        ok "§6 [#12] --analysis FILLS the two targets whose configs name none, and the config variant's 'ord' wins its target"
    else
        bad "§6 [#12] fill-only broken: t_cfg=\"$s_cfg\" (want ord) t_none=\"$s_none\" t_plain=\"$s_plain\" (want shadow)"
    fi
    if grep -qF "target 't_cfg': CLI --analysis shadow and this file's analysis ord disagree" "$WORKDIR/res.err"; then
        ok "§6 [#12] the disagreeing target gets the file-wins note"
    else
        bad "§6 [#12] no fill-only disagreement note: $(head -c 200 "$WORKDIR/res.err")"
    fi
else
    bad "§6 [#12] fill.rxt did not compile: $(head -c 200 "$WORKDIR/res.err")"
fi
res_refuse "#12 --analysis in a config's pcrec line" "may not carry '--analysis'" $FEAT "$R/pcrecline.rxt"
# #13 R13: the same invocation from two cwds, explicit paths
mkdir -p "$WORKDIR/c13a" "$WORKDIR/c13b"
( cd "$WORKDIR/c13a" && pcrec_run "$PCREC" -p rx -o x.c $FEAT -I "$R/A" --analysis ord --pattern "$PAT" ) >/dev/null 2>&1
( cd "$R" && pcrec_run "$PCREC" -p rx -o "$WORKDIR/c13b/x.c" $FEAT -I "$R/A" --analysis ord --pattern "$PAT" ) >/dev/null 2>&1
if [ -s "$WORKDIR/c13a/x.c" ] && cmp -s "$WORKDIR/c13a/x.c" "$WORKDIR/c13b/x.c"; then
    ok "§6 [#13] the same invocation from two working directories is byte-identical (no ambient state, R13)"
else
    bad "§6 [#13] the artifact depends on the working directory"
fi
# #14 R20: a provenance edit moves nothing; a one-row edit moves the stamp (F-3)
for k in 1 2 3; do mkdir -p "$WORKDIR/p14_$k"
    pcrec_run "$PCREC" -p rx -o "$WORKDIR/p14_$k/x.c" $FEAT -I "$R/P$k" --analysis prov --pattern "$PAT" >/dev/null 2>&1
done
if [ -s "$WORKDIR/p14_1/x.c" ] && cmp -s "$WORKDIR/p14_1/x.c" "$WORKDIR/p14_2/x.c"; then
    ok "§6 [#14] a provenance-only edit (retrieved) moves no artifact byte (R20)"
else
    bad "§6 [#14] a provenance-only edit MOVED the artifact — the digest covers provenance (design §7)"
fi
if [ "$(anystamp "$WORKDIR/p14_1/x.c")" != "$(anystamp "$WORKDIR/p14_3/x.c")" ] &&
   [ "$(anystamp "$WORKDIR/p14_3/x.c")" = "byte-rate=prov:$(bdig "$R/P3/prov.rxt")" ]; then
    ok "§6 [#14] a one-row edit moves the stamp to the edited bundle's digest (R22)"
else
    bad "§6 [#14] a one-row edit did not move the stamp as its digest predicts"
fi
# #15 R7: a shipped bundle copied into -I gives an identical artifact
mkdir -p "$R/C" "$WORKDIR/p15"
cp "$ROOT_DIR/src/findings/default.rxt" "$R/C/default.rxt"
if pcrec_run "$PCREC" -p rx -o "$WORKDIR/p15/x.c" $FEAT -I "$R/C" --analysis default --pattern "$PAT" >/dev/null 2>&1 &&
   cmp -s "$WORKDIR/p9a/x.c" "$WORKDIR/p15/x.c"; then
    ok "§6 [#15] the shipped default copied into -I compiles byte-identically to no analysis at all (R7)"
else
    bad "§6 [#15] a byte-identical copy of the shipped default moved the artifact"
fi
# #17 R18: the listing's resolution digest IS the stamp's, and the reference's
pcrec_run "$PCREC" --list-analysis ord -I "$R/A" > "$WORKDIR/l17" 2>/dev/null
l17="$(awk -F'\t' '/^#section resolution/{s=1;next} /^#section/{s=0} s&&$1=="byte-rate"&&$2=="byte"{print $7}' "$WORKDIR/l17")"
res_stamp "#17 the compile under the same resolution" "byte-rate=ord:$l17" $FEAT -I "$R/A" --analysis ord --pattern "$PAT"
if [ "$l17" = "$(bdig "$R/A/ord.rxt")" ]; then
    ok "§6 [#17] --list-analysis's resolution digest $l17 equals the independent reference's (R18)"
else
    bad "§6 [#17] --list-analysis's resolution digest '$l17' is not findings_ref.py's"
fi
# #18 every embedded bundle lists (parses in the no-filesystem mode, normalizes)
while IFS=$'\t' read -r n _; do
    case "$n" in '#'*|'') continue ;; esac
    if pcrec_run "$PCREC" --list-analysis "$n" >/dev/null 2>"$WORKDIR/res.err"; then
        ok "§6 [#18] the embedded '$n' lists (parses, normalizes)"
    else
        bad "§6 [#18] the embedded '$n' does not list: $(head -c 200 "$WORKDIR/res.err")"
    fi
done < <(pcrec_run "$PCREC" --list-analyses)
# #19 is §2 above: every embedded text is its committed file, byte for byte.
# #20 the per-target view: named_by, and each resolution digest = the stamp
mkdir -p "$WORKDIR/o20"
pcrec_run "$PCREC" --list-analysis "$R/view.rxt" -I "$R/A" --analysis ord > "$WORKDIR/l20" 2>/dev/null
nb20="$(awk -F'\t' '/^#section targets/{s=1;next} /^#section/{s=0} s&&!/^#/{print $1":"$4}' "$WORKDIR/l20" | tr '\n' ' ')"
if [ "$nb20" = "t_cfg:config t_fill:cli-fill " ]; then
    ok "§6 [#20] the per-target view names each target's analysis source ($nb20)"
else
    bad "§6 [#20] the per-target view reads '$nb20', expected 't_cfg:config t_fill:cli-fill'"
fi
if pcrec_run "$PCREC" $FEAT -I "$R/A" --analysis ord -o "$WORKDIR/o20" "$R/view.rxt" >/dev/null 2>&1; then
    v20=0
    for t in t_cfg t_fill; do
        d="$(awk -F'\t' -v t="$t" '/^#section resolution/{s=1;next} /^#section/{s=0} s&&$1==t&&$2=="byte-rate"&&$3=="byte"{print $5":"$8}' "$WORKDIR/l20")"
        [ "byte-rate=$d" = "$(anystamp "$WORKDIR/o20/$t.c")" ] || v20=1
    done
    if [ "$v20" = 0 ]; then ok "§6 [#20] each target's resolution row is its artifact's stamp"
    else bad "§6 [#20] a target's resolution row disagrees with its compiled stamp"; fi
else
    bad "§6 [#20] view.rxt did not compile"
fi
# #21 R27a: the analyzer's output lists through --list-analysis, and its
# digest is the reference's (the freq/cpfreq equal-digest half is §12 (b),
# on the shipped ASCII bundles, since B5)
mkdir -p "$R/AN"
if "$ANALYZE" --name ana --retrieved 2026-09-27 --scan freq \
        "$SCRIPT_DIR/fixtures/basic.txt" > "$R/AN/ana.rxt" 2>"$WORKDIR/res.err" &&
   pcrec_run "$PCREC" --list-analysis ana -I "$R/AN" > "$WORKDIR/l21" 2>>"$WORKDIR/res.err" &&
   [ "$(awk -F'\t' '/^#section resolution/{s=1;next} /^#section/{s=0} s&&$1=="byte-rate"&&$2=="byte"{print $7}' "$WORKDIR/l21")" = "$(bdig "$R/AN/ana.rxt")" ]; then
    ok "§6 [#21] the analyzer's output resolves through --list-analysis -I with the reference digest (R27a)"
else
    bad "§6 [#21] the analyzer's output does not round-trip: $(head -c 200 "$WORKDIR/res.err")"
fi
# #22 (F-9) the consumption record belongs to ONE compile: in one invocation,
# a target that asks nothing after one that asked stamps "", not the first's
mkdir -p "$WORKDIR/o22"
if pcrec_run "$PCREC" $FEAT -o "$WORKDIR/o22" "$R/multi.rxt" >/dev/null 2>"$WORKDIR/res.err" &&
   [ "$(anystamp "$WORKDIR/o22/t_asks.c")" = "byte-rate=default:$DDEF" ] &&
   [ -z "$(anystamp "$WORKDIR/o22/t_quiet.c")" ] &&
   grep -q '_FINDINGS ""' "$WORKDIR/o22/t_quiet.c"; then
    ok "§6 [#22] a target asking nothing after one that asked stamps \"\" (the record is per compile)"
else
    bad "§6 [#22] the second target's stamp is \"$(anystamp "$WORKDIR/o22/t_quiet.c" 2>/dev/null)\" — a consumption record leaked across compiles (design §6.4)"
fi
# the -I lift's other half: still refused where nothing resolves (r2 M-S7)
if pcrec_run "$PCREC" -I "$R/A" --list-syntax >/dev/null 2>&1; then
    bad "§6 [-I] -I with --list-syntax was accepted; it resolves no bundle"
else
    ok "§6 [-I] -I is refused where nothing resolves a bundle (--list-syntax)"
fi

# =========================================================================
# §7 REACH ([B2]; design §11.1 [r2 S-F3]) — each fire-<reader> bundle must
# still MOVE its reader's stamp on its recorded population; a zero is red.
# =========================================================================
while IFS=$'\t' read -r tag b n rest; do
    [ "$tag" = REACH ] || continue
    if [ "$n" -gt 0 ]; then ok "§7 $b moves its reader on $n $rest artifact-configs (REACH)"
    else bad "§7 $b moves its reader on NOTHING ($rest) — it proves nothing about answer identity"; fi
done < <(PCREC="$PCREC" python3 "$SCRIPT_DIR/gen_adversarial.py" reach 2>&1)

# =========================================================================
# §8 WITNESSES ([B2]; design §11.9) — one constructed pattern + bundle per
# reader C1-C4, both values pinned.
# =========================================================================
while IFS=$'\t' read -r v rest; do
    case "$v" in PASS) ok "§8 $rest" ;; FAIL) bad "§8 $rest" ;; esac
done < <(PCREC="$PCREC" python3 "$SCRIPT_DIR/gen_adversarial.py" witness 2>&1)

# =========================================================================
# §9 GIVE-UP IDENTITY ([B2]; design §6.2a, §11.2 F-12/F-13) — a rate may not
# switch a give-up. K65's repro (a framed VM artifact, no DFA in front) must
# answer NOMATCH on subjects lacking either necessary member, under the
# default, under a bundle making `Z` the rarest member (pick Z), under one
# making `@` rarest (pick @), and under fire-c3 — on both encodings. A
# give-up (exit 3) here is a transition a speed choice caused.
# =========================================================================
gu_fail=0; gu_n=0
for enc in byte utf8; do
    for an in "" pickz picka fire-c3; do
        dir="$R/A"; [ "$an" = fire-c3 ] && dir="$SCRIPT_DIR/adversarial"
        args=(); [ -n "$an" ] && args=(-I "$dir" --analysis "$an")
        exe="$WORKDIR/gu_${enc}_${an:-default}"
        if ! pcrec_run "$PCREC" -p rx -e "$enc" $FEAT --step-budget=10000 --emit-main \
                "${args[@]}" -o "$exe.c" --pattern "$PAT" >/dev/null 2>&1 ||
           ! gen_cc "findings giveup witness" "$CC" -O1 -o "$exe" "$exe.c" >/dev/null 2>&1; then
            bad "§9 the K65 witness did not build under ${an:-default}/$enc"; gu_fail=1; continue
        fi
        for s in aaaaaaaaaaaaaaaaZb aaaaaaaaaaaaaaaaaZb aaaaaaaaaaaaaaaa@b aaaaaaaaaaaaaaaaa@b; do
            gu_n=$((gu_n + 1))
            gen_run "findings K65 witness '$s'" "$exe" "$s" >/dev/null 2>&1; rc=$?
            if [ "$rc" != 1 ]; then
                bad "§9 K65 witness under ${an:-default}/$enc on '$s' exits $rc, want 1 (NOMATCH) — a rate switched a give-up"
                gu_fail=1
            fi
        done
    done
done
[ "$gu_fail" = 0 ] && ok "§9 the K65 witness answers NOMATCH on all $gu_n cells (4 analyses x 2 encodings x 4 subjects): 0 give-up transitions"

# =========================================================================
# §10 THE SAMPLED ANSWER-IDENTITY SLICE ([B2]; design §11.1, [r2 S-F1]):
# a fixed slice of the corpus under EVERY adversarial bundle, through
# tests/axes/run_axes.sh's own answer comparison — answers identical to the
# default AND no give-up transition, the second counted as its own
# population (GIVEUP1) and required to be ZERO. The whole corpus under every
# bundle is the FINDINGS axis of `make test-axes` (AXES=--analysis).
# =========================================================================
SLICE=(tests/base/k65_precheck_whole_set.rxt tests/base/k66_precheck_whole_run.rxt
       tests/harness/giveup.rxt tests/offsetskip tests/litscan/litrun.rxt
       tests/base/alternation.rxt)
if [ "${FINDINGS_SKIP_SLICE:-0}" = 1 ]; then
    echo "INFO: §10 skipped (FINDINGS_SKIP_SLICE=1)"
else
    ( cd "$ROOT_DIR" && AXES="--analysis" SKIP_ORACLE=1 PCREC="$PCREC" \
          bash tests/axes/run_axes.sh "${SLICE[@]}" ) > "$WORKDIR/slice.log" 2>&1
    slice_rc=$?
    nax="$(grep -c 'giveup1-unallowed=' "$WORKDIR/slice.log")"
    ngu="$(grep -o 'giveup1-unallowed=[0-9]*' "$WORKDIR/slice.log" | awk -F= '{t+=$2} END{print t+0}')"
    nmm="$(grep -o ' mismatches=[0-9]*' "$WORKDIR/slice.log" | awk -F= '{t+=$2} END{print t+0}')"
    nag="$(grep -o 'agree=[0-9]*' "$WORKDIR/slice.log" | awk -F= '{t+=$2} END{print t+0}')"
    nbundles="$(ls "$SCRIPT_DIR"/adversarial/*.rxt | wc -l | tr -d ' ')"
    if [ "$slice_rc" = 0 ] && [ "$nax" = "$nbundles" ] && [ "$ngu" = 0 ] && [ "$nmm" = 0 ] && [ "$nag" -gt 0 ]; then
        ok "§10 the sampled slice under all $nax adversarial bundles: $nag answers agree, mismatches=0, give-up transitions (GIVEUP1)=0"
    else
        bad "§10 the sampled slice: rc=$slice_rc bundles=$nax/$nbundles agree=$nag mismatches=$nmm GIVEUP1=$ngu — see:"
        grep -E 'AXIS FAIL|giveup1-unallowed' "$WORKDIR/slice.log" | head -20 >&2
    fi
fi

# =========================================================================
# §11 THE TABLE CONTRACT ([B2]; table_contract.md, design §5.2 [r2 M-S10]):
# both listings are producers AT BIRTH — every section's rows carry exactly
# its header's field count, and a TAB in a user bundle's prose is escaped
# rather than splitting its row.
# =========================================================================
. "$ROOT_DIR/tests/lib/table.sh"
pcrec_run "$PCREC" --list-analyses > "$WORKDIR/t11a" 2>/dev/null
pcrec_run "$PCREC" --list-analysis tabq -I "$R/A" > "$WORKDIR/t11b" 2>/dev/null
pcrec_run "$PCREC" --list-analysis "$R/view.rxt" -I "$R/A" --analysis ord > "$WORKDIR/t11c" 2>/dev/null
t11=0
table_check_truthfulness "$WORKDIR/t11a" >/dev/null 2>"$WORKDIR/t11.err" || t11=1
for sec in chain resolution freq declarations provenance; do
    table_check_truthfulness "$WORKDIR/t11b" "$sec" >/dev/null 2>>"$WORKDIR/t11.err" || t11=1
done
for sec in targets chain resolution; do
    table_check_truthfulness "$WORKDIR/t11c" "$sec" >/dev/null 2>>"$WORKDIR/t11.err" || t11=1
done
if [ "$t11" = 0 ]; then
    ok "§11 --list-analyses and both --list-analysis views: every section's rows match their header's field count"
else
    bad "§11 a listing row's field count differs from its header: $(head -c 300 "$WORKDIR/t11.err")"
fi
if grep -qF 'has\x09a tab' "$WORKDIR/t11b"; then
    ok "§11 a TAB in a bundle's question is escaped as \\x09 in the declarations section"
else
    bad "§11 a TAB in a bundle's question was not escaped (table_contract.md §2¶5)"
fi

# =========================================================================
# §12 THE SHIPPED BUNDLES AND `cpfreq` ([B5]; design §8.1, §11.4, §13 B5).
# Every expected number is findings_ref.py's (a regex over the bundle's rows,
# derived with Python's own UTF-8 codec and normalized in python), never the
# compiler's own.
# =========================================================================
# (a) GENERATOR DRIFT: every shipped bundle whose provenance names a source
# other than `authored` is the output of third_party/<source>/generate.py,
# found BY THAT NAME — no list of bundles here — and `--check` must pass.
ngen=0
for f in "$ROOT_DIR"/src/findings/*.rxt; do
    n="$(basename "$f" .rxt)"
    for src in $(sed -n 's/^ *source \([^ ]*\)$/\1/p' "$f" | sort -u); do
        [ "$src" = authored ] && continue
        g="$ROOT_DIR/third_party/$src/generate.py"
        if [ ! -f "$g" ]; then
            bad "§12 [$n] names source '$src', which has no third_party/$src/generate.py"
        elif python3 "$g" --check > "$WORKDIR/gen.out" 2>&1; then
            ok "§12 [$n] third_party/$src/generate.py --check: the bundle is its analyzer's output"
            ngen=$((ngen + 1))
        else
            bad "§12 [$n] third_party/$src/generate.py --check: $(head -c 200 "$WORKDIR/gen.out")"
        fi
    done
done
if [ "$ngen" -ge 2 ]; then
    ok "§12 generated-bundle population: $ngen (log, weblog at B5 — never an empty loop)"
else
    bad "§12 generated-bundle population is $ngen; B5 ships two (a check over nothing is not a check, K35)"
fi
# (b) VALUES: for every shipped bundle, each (byte-rate, encoding) its
# listing resolves has the reference digest of the answering block derived
# by the listed `via`, and a compile naming it stamps exactly that.
nres=0; nascii=0
while read -r n; do
    pcrec_run "$PCREC" --list-analysis "$n" > "$WORKDIR/l12" 2>/dev/null
    if grep -q '^#section cpfreq' "$WORKDIR/l12" &&
       table_check_truthfulness "$WORKDIR/l12" cpfreq >/dev/null 2>&1 &&
       table_check_truthfulness "$WORKDIR/l12" resolution >/dev/null 2>&1; then
        ok "§12 [$n] --list-analysis carries a cpfreq section, and it and resolution match their headers"
    else
        bad "§12 [$n] --list-analysis has no cpfreq section, or a cpfreq/resolution row's field count differs from its header"
    fi
    fdig=""; cdig=""
    while IFS=$'\t' read -r q e lk bn kind via dig drop; do
        [ "$q" = byte-rate ] && [ -n "$kind" ] || continue
        [ "$lk" = 0 ] || continue          # the bundle's own blocks only
        want="$($REF bundle-digest "$ROOT_DIR/src/findings/$n.rxt" "$n" "$kind" "$via")"
        f="$WORKDIR/s12.c"
        if [ "$dig" = "$want" ] &&
           pcrec_run "$PCREC" -p rx -e "$e" --analysis "$n" -o "$f" --pattern 'GET /index\.html' >/dev/null 2>&1 &&
           [ "$(stamp_of "$f")" = "byte-rate=$n:$want" ]; then
            ok "§12 [$n -e $e] $kind via $via: listing and stamp carry the reference digest $want"
            nres=$((nres + 1))
        else
            bad "§12 [$n -e $e] $kind via $via: listing '$dig', stamp '$(stamp_of "$f" 2>/dev/null)', reference '$want'"
        fi
        [ "$kind" = freq ] && fdig="$dig"
        [ "$kind" = cpfreq ] && cdig="$dig"
    done < <(awk '/^#section resolution/{s=1;next} /^#section/{s=0} s&&!/^#/' "$WORKDIR/l12")
    # §11.4: on an ASCII-only sample, encode-utf8 gives exactly the freq view
    if grep -q '^        encoding ascii$' "$ROOT_DIR/src/findings/$n.rxt" && [ -n "$cdig" ]; then
        if [ "$fdig" = "$cdig" ]; then
            ok "§12 [$n] ASCII sample: cpfreq via encode-utf8 derives exactly the freq byte-rate (digest $cdig, design §11.4)"
            nascii=$((nascii + 1))
        else
            bad "§12 [$n] ASCII sample: freq digest $fdig but cpfreq/encode-utf8 $cdig — decoding then re-encoding ASCII must be the identity (§10.2)"
        fi
    fi
done < <("$PROBE" names | grep -vx default)
if [ "$nres" -ge 4 ] && [ "$nascii" -ge 2 ]; then
    ok "§12 populations: $nres (bundle, encoding) byte-rate answers checked, $nascii ASCII identities"
else
    bad "§12 populations too small: $nres answers (want >= 4), $nascii ASCII identities (want >= 2)"
fi
# (c) THE DERIVATIONS against the reference, over code points of every UTF-8
# length (seeded), both derivations: the library's derived counts and drop
# count equal Python's.
python3 - > "$WORKDIR/cps" <<'PY'
import random
r = random.Random(20260928)
cps = sorted(set([0x41, 0x7F, 0x80, 0xE9, 0xFF, 0x100, 0x7FF, 0x800, 0x20AC, 0xFFFF,
                  0x10000, 0x1F600, 0x10FFFF] +
                 [r.choice([r.randrange(0x80), r.randrange(0x80, 0x800),
                            r.randrange(0xE000, 0x10000), r.randrange(0x10000, 0x110000)])
                  for _ in range(400)]))
for c in cps:
    print("%x %d" % (c, r.randrange(1, 10**6)))
PY
for via in encode-utf8 encode-latin1; do
    "$PROBE" derive "$via" < "$WORKDIR/cps" > "$WORKDIR/d.c"
    $REF derive "$via" < "$WORKDIR/cps" > "$WORKDIR/d.py"
    if [ -s "$WORKDIR/d.py" ] && cmp -s "$WORKDIR/d.c" "$WORKDIR/d.py"; then
        ok "§12 via $via: the library's derived byte counts and drop count equal the reference ($(wc -l < "$WORKDIR/cps" | tr -d ' ') code points, all four UTF-8 lengths)"
    else
        bad "§12 via $via: the library's derivation disagrees with findings_ref.py: $(diff "$WORKDIR/d.c" "$WORKDIR/d.py" | head -c 200)"
    fi
done
# (d) §11.4: a Latin-1-text sample comes out 0xC3-heavy under encode-utf8 —
# the analyzer over French prose, then the listing's digest against the
# reference and the derived 0xC3 count against the accented letters' total.
mkdir -p "$R/L1"
printf 'Le caf\xc3\xa9 \xc3\xa0 c\xc3\xb4t\xc3\xa9 de l\x27h\xc3\xb4tel, d\xc3\xa9j\xc3\xa0 ferm\xc3\xa9.\n%.0s' $(seq 50) > "$R/L1/fr.txt"
if "$ANALYZE" --name fr --retrieved 2026-09-28 --scan cpfreq \
        "$R/L1/fr.txt" > "$R/L1/fr.rxt" 2>"$WORKDIR/res.err" &&
   pcrec_run "$PCREC" --list-analysis fr -I "$R/L1" > "$WORKDIR/l12d" 2>>"$WORKDIR/res.err"; then
    got="$(awk -F'\t' '/^#section resolution/{s=1;next} /^#section/{s=0} s&&$1=="byte-rate"&&$2=="utf8"{print $7}' "$WORKDIR/l12d")"
    want="$($REF bundle-digest "$R/L1/fr.rxt" fr cpfreq encode-utf8)"
    sed -n 's/^ *row U+\([0-9A-F]*\) \([0-9]*\)$/\1 \2/p' "$R/L1/fr.rxt" > "$WORKDIR/frcps"
    c3="$("$PROBE" derive encode-utf8 < "$WORKDIR/frcps" | head -1 | awk '{print $196}')"
    acc="$(python3 -c 'import sys; print(sum(int(n) for c,n in (l.split() for l in open(sys.argv[1])) if 0xC0<=int(c,16)<=0xFF))' "$WORKDIR/frcps")"
    top="$("$PROBE" derive encode-utf8 < "$WORKDIR/frcps" | head -1 | tr ' ' '\n' | awk 'NR>129{if($1>m){m=$1;b=NR-1}} END{printf "%02x", b}')"
    if [ "$got" = "$want" ] && [ "$c3" = "$acc" ] && [ "$acc" -gt 0 ] && [ "$top" = c3 ]; then
        ok "§12 a Latin-1-text sample is 0xC3-heavy under encode-utf8: 0xC3 carries all $acc accented letters, the top non-ASCII byte; digest $got is the reference's (design §11.4)"
    else
        bad "§12 Latin-1 sample: digest '$got' vs reference '$want'; 0xC3 count '$c3' vs accented '$acc'; top non-ASCII byte '$top'"
    fi
else
    bad "§12 the Latin-1 sample did not analyze/list: $(head -c 200 "$WORKDIR/res.err")"
fi
# (e) §11.4: encode-latin1 reports its drop count — a bundle with two code
# points above U+00FF (7 + 5 occurrences) lists `dropped 12`, and its stamp is
# the reference's; a bundle ALL of whose code points drop is refused at
# compile, naming the derivation (§9: a block with all-zero counts).
cat > "$R/L1/l1.rxt" <<'RXT'
analysis l1
    cpfreq
        question q
        reader r
        analyzer authored
        encoding utf8
        serves byte-rate when utf8 via encode-latin1
        row U+0041 30
        row U+00E9 20
        row U+20AC 7
        row U+4E2D 5
        provenance
            source authored
            retrieved 2026-09-28
RXT
cat > "$R/L1/l1none.rxt" <<'RXT'
analysis l1none
    cpfreq
        question q
        reader r
        analyzer authored
        encoding utf8
        serves byte-rate when utf8 via encode-latin1
        row U+20AC 7
        provenance
            source authored
            retrieved 2026-09-28
RXT
drop="$(pcrec_run "$PCREC" --list-analysis l1 -I "$R/L1" 2>/dev/null |
        awk -F'\t' '/^#section resolution/{s=1;next} /^#section/{s=0} s&&$1=="byte-rate"&&$2=="utf8"{print $8}')"
if [ "$drop" = 12 ]; then
    ok "§12 encode-latin1 reports its drop count: 'dropped 12' for U+20AC x7 + U+4E2D x5"
else
    bad "§12 encode-latin1's drop count reads '$drop', want 12 (design §2.4)"
fi
res_stamp "§12 encode-latin1 stamps the reference digest" \
    "byte-rate=l1:$($REF bundle-digest "$R/L1/l1.rxt" l1 cpfreq encode-latin1)" \
    -e utf8 -I "$R/L1" --analysis l1 --pattern 'caf.'
res_refuse "§12 a block every code point of which drops is refused" \
    "counts nothing via encode-latin1" -e utf8 -I "$R/L1" --analysis l1none --pattern 'caf.'
# [WINDOW-E1] ... and refused ONLY when something asks (window_contract.md
# §3.3 rule 9, §3.7.4a): the same bundle under a compile that asks nothing
# compiles and stamps "". Every attempt OFFERS the byte-rate to the kit's
# analysis object, and an offer that raised would refuse this compile
# (sabotage S1027).
res_stamp "§12 the same block under a compile that asks nothing compiles (an offer is not an ask)" \
    "" -e utf8 -I "$R/L1" --analysis l1none --pattern '^abc' -fno-req-byte

# =========================================================================
# §13 THE DATA-MOVER CENSUS ([KNOW-SRC] K0; docs/design/measure_sets.md
# rev 3 §9.3): `scripts/emit_sweep.py --data analysis` over data_census/'s
# fixture change (Z and @ trade rarity) must reproduce the HAND-MADE movers
# list, written before the census ran, with every mover ATTRIBUTED to a
# traced reader and every artifact's stamp agreeing with its final attempt's
# trace. It needs a -DPCREC_KS_TRACE build of THIS tree, made here into the
# scratch dir. The control: the same census against the hand list with one
# row removed must FAIL naming that row (a compare that cannot fail proves
# nothing). Sabotage S963 (the attribution written empty).
# =========================================================================
DC="$SCRIPT_DIR/data_census"
FX="$WORKDIR/fx"
python3 "$DC/fx_bundles.py" "$FX"
KST="$WORKDIR/kst"
if ! make -C "$ROOT_DIR" -s -j4 CC="$CC" BUILD_DIR="$KST" \
        CFLAGS="-O2 -g -DPCREC_KS_TRACE" "$KST/pcrec" > "$WORKDIR/kst.log" 2>&1; then
    bad "§13 could not build the -DPCREC_KS_TRACE binary: $(tail -3 "$WORKDIR/kst.log")"
else
    census() { # census EXPECT-FILE LOG
        python3 "$ROOT_DIR/scripts/emit_sweep.py" --data analysis \
            "$FX/old/fx.rxt" "$FX/new/fx.rxt" --bin "$KST/pcrec" --no-corpus \
            --patterns-file "$DC/patterns.txt" --expect-movers "$1" \
            --out "$WORKDIR/dc" --jobs 4 > "$2" 2>&1
    }
    if census "$DC/analysis_movers.tsv" "$WORKDIR/dc.log"; then
        ok "§13 the analysis census reproduces the hand-made movers list ($(grep -c '^  MOVER' "$WORKDIR/dc.log") movers, every one attributed, stamp = trace on every artifact)"
    else
        bad "§13 the analysis census disagrees with the hand-made list: $(grep -E 'FAIL|Error|error' "$WORKDIR/dc.log" | head -3 | tr '\n' ' ')"
    fi
    grep -v '^c-vm	utf8	Z' "$DC/analysis_movers.tsv" > "$WORKDIR/short.tsv"
    if ! census "$WORKDIR/short.tsv" "$WORKDIR/dc_ctl.log" &&
       grep -q 'UNEXPECTED MOVER: c-vm utf8 Z' "$WORKDIR/dc_ctl.log"; then
        ok "§13 control: a hand list missing one mover FAILS, naming it"
    else
        bad "§13 control: a hand list missing a mover did not fail by name (the compare cannot fail)"
    fi
fi

# =========================================================================
# §14 THE ANALYSIS OBJECT ([WINDOW-E1]; docs/design/memfn/window_contract.md
# rev 3.1 §3.7.7 C-E1-1..C-E1-5): every compile attempt builds the kit's
# `mf_analysis` once, eagerly, after its chain resolves. e1_object_check.py
# reads the -DPCREC_KS_TRACE binary §13 built (its `KSRCTRACE object`
# records) over e1_fixtures.py's tree and holds the object to a hand-written
# table, findings_ref.py's digests, the stamp (agreement only), the
# vocabulary order and a grep of the readers. Sabotage S991-S996,
# S1027-S1031, S1034.
# =========================================================================
if [ -x "$KST/pcrec" ]; then
    E1="$WORKDIR/e1"
    mkdir -p "$E1/fx" "$E1/w"
    python3 "$SCRIPT_DIR/e1_fixtures.py" "$ROOT_DIR" "$E1/fx"
    "$TIMEOUT_BIN" 600 python3 "$SCRIPT_DIR/e1_object_check.py" "$ROOT_DIR" "$KST/pcrec" "$E1/fx" "$R" \
        "$E1/w" > "$E1/out" 2>&1
    while IFS= read -r ln; do
        case "$ln" in
            PASS:*) ok "§14 ${ln#PASS: }" ;;
            FAIL:*) bad "§14 ${ln#FAIL: }" ;;
        esac
    done < "$E1/out"
    if ! grep -q '^PASS:' "$E1/out"; then
        bad "§14 e1_object_check.py reported nothing: $(tail -3 "$E1/out" | tr '\n' ' ')"
    fi
else
    bad "§14 needs §13's -DPCREC_KS_TRACE binary, which did not build"
fi

# §14b data_trace DROPS ONLY `KSRCTRACE\t` ([WINDOW-E1], e1val): the --data
# census's mover test compares the clean stderr, so a drop wider than the
# analysis object's record would hide movers. data_trace_check.py holds it to
# hand-written blobs (a differing KSRCTRACE line is no mover; a differing
# plain or near-miss line is).
if "$TIMEOUT_BIN" 60 python3 "$SCRIPT_DIR/data_trace_check.py" "$ROOT_DIR/scripts/emit_sweep.py" \
    > "$WORKDIR/dtc.out" 2>&1; then
    ok "§14b data_trace drops only KSRCTRACE lines ($(grep -c '^PASS:' "$WORKDIR/dtc.out") checks)"
else
    bad "§14b data_trace drop is not exactly KSRCTRACE: $(grep '^FAIL:' "$WORKDIR/dtc.out" | tr '\n' ' ')"
fi

# =========================================================================
# §15 C-PERT, THE STAMP'S HONESTY FROM OUTSIDE ([WINDOW-E1];
# window_contract.md rev 3.1 §3.7.7): c_pert.py compiles a fixed 1-in-16
# slice of the corpus (plus F-5's two former witnesses) BARE, under a
# verbatim copy of the store's default, and under a PERTURBED copy, in eight
# arms; an artifact whose stamp omits a kind may not move with that kind's
# data. Reads emitted bytes and the stamp text only. Power floors per arm.
# The full population is the E-1/B3b census's run (`--every 1`). Sabotage
# S1034 (the ask marks only when it derives).
# =========================================================================
CP="$WORKDIR/cpert"
mkdir -p "$CP"
"$TIMEOUT_BIN" 900 python3 -I "$SCRIPT_DIR/c_pert.py" "$ROOT_DIR" "$PCREC" "$CP" --every 16 --jobs 4 \
    > "$CP.out" 2>&1
while IFS= read -r ln; do
    case "$ln" in
        PASS:*) ok "§15 ${ln#PASS: }" ;;
        FAIL:*) bad "§15 ${ln#FAIL: }" ;;
    esac
done < "$CP.out"
grep -q '^PASS:' "$CP.out" || bad "§15 c_pert.py reported nothing: $(tail -3 "$CP.out" | tr '\n' ' ')"

# =========================================================================
# §16 THE ANALYZER AND THE COMPILER JOINED AT THEIR DEFAULTS (K230): the
# analyzer with no --scan writes a file, the compiler reads it with
# --analysis, and the byte the matcher searches for moves. The sample is
# heavy in ')', so the built-in table's pick (that byte) is the wrong one for
# it. Also the analyzer's usage text and the article in the compiler's
# refusal of the one block it does not read. Sabotage S5241.
# Then analyzer_forms.py: a table of EVERY form that writes a bundle, each fed
# to the compiler under -e byte and -e utf8 (rows counted and pinned there).
# Sabotages S5247-S5250.
# =========================================================================
J="$WORKDIR/join"
mkdir -p "$J/d"
for _ in $(seq 40); do printf 'f(a); g(b(c)); h(d()); NULL; (((x)))\n'; done > "$J/text"
JPAT='NULL\)'
req_of() { sed -n 's/^#define RX_REQ_BYTE "\(.*\)"$/\1/p' "$1"; }
if pcrec_run "$ANALYZE" --name joined --retrieved 2026-12-23 "$J/text" > "$J/d/joined.rxt" 2>"$J/a.err" \
   && pcrec_run "$PCREC" -p rx -o "$J/bare.c" --pattern "$JPAT" 2>"$J/b.err" \
   && pcrec_run "$PCREC" -p rx -I "$J/d" --analysis joined -o "$J/with.c" --pattern "$JPAT" 2>"$J/w.err"; then
    b="$(req_of "$J/bare.c")"; w="$(req_of "$J/with.c")"
    if [ -n "$b" ] && [ -n "$w" ] && [ "$b" != "$w" ] \
       && grep -q '^#define RX_FINDINGS "byte-rate=joined:' "$J/with.c"; then
        ok "§16 the analyzer's default output loads, and the searched byte moves ($b -> $w)"
    else
        bad "§16 the analyzer's default output loaded but RX_REQ_BYTE did not move or the stamp does not name it (bare '$b', with '$w')"
    fi
else
    bad "§16 the analyzer's default output does not reach a matcher: $(cat "$J"/*.err | head -3 | tr '\n' ' ')"
fi
pcrec_run "$ANALYZE" --name jb --retrieved 2026-12-23 --scan bigram "$J/text" > "$J/d/jb.rxt" 2>/dev/null
pcrec_run "$PCREC" -p rx -I "$J/d" --analysis jb -o "$J/jb.c" --pattern "$JPAT" > "$J/jb.out" 2>&1
rc=$?
if [ "$rc" -ne 0 ] && grep -q "'bigram' is not an analysis-bundle directive" "$J/jb.out"; then
    ok "§16 a named bigram scan is refused by the compiler, as the usage text says"
else
    bad "§16 a bigram bundle: rc=$rc, $(head -2 "$J/jb.out" | tr '\n' ' ')"
fi
pcrec_run "$ANALYZE" --help > "$J/help" 2>/dev/null; hrc=$?
pcrec_run "$ANALYZE" > "$J/noargs" 2>&1; nrc=$?
if [ "$hrc" -eq 0 ] && grep -q '^usage: pcrec-analyze' "$J/help" && grep -q 'Default: freq' "$J/help" \
   && [ "$nrc" -eq 2 ] && grep -q '^usage: pcrec-analyze' "$J/noargs"; then
    ok "§16 --help (rc 0) and a bare call (rc 2) print the usage text"
else
    bad "§16 usage text: --help rc=$hrc, bare rc=$nrc"
fi
mkdir -p "$J/forms"
"$TIMEOUT_BIN" 600 python3 -I "$SCRIPT_DIR/analyzer_forms.py" "$ROOT_DIR" "$PCREC" "$ANALYZE" "$J/forms" "$CC" \
    > "$J/forms.out" 2>&1
frc=$?
while IFS= read -r ln; do
    case "$ln" in
        PASS:*) ok "§16 ${ln#PASS: }" ;;
        FAIL:*) bad "§16 ${ln#FAIL: }" ;;
        SKIP:*) echo "$ln" ;;
    esac
done < "$J/forms.out"
[ "$frc" -eq 0 ] && grep -q '^PASS: rows run ' "$J/forms.out" \
    || bad "§16 analyzer_forms.py did not finish (rc=$frc): $(tail -3 "$J/forms.out" | tr '\n' ' ')"

# =========================================================================
# §17 K250: every allocation of every form of the analyzer failed in turn:
# rc 2, one message, nothing on stdout. analyzer_alloc.py's header.
# =========================================================================
"$TIMEOUT_BIN" 600 python3 -I "$SCRIPT_DIR/analyzer_alloc.py" "$ROOT_DIR" "$WORKDIR/alloc" "$CC" \
    > "$WORKDIR/alloc.out" 2>&1
arc=$?
while IFS= read -r ln; do
    case "$ln" in
        PASS:*) ok "§17 ${ln#PASS: }" ;;
        FAIL:*) bad "§17 ${ln#FAIL: }" ;;
    esac
done < "$WORKDIR/alloc.out"
[ "$arc" -eq 0 ] && grep -q '^PASS: analyzer alloc: ' "$WORKDIR/alloc.out" \
    || bad "§17 analyzer_alloc.py did not pass (rc=$arc): $(tail -3 "$WORKDIR/alloc.out" | tr '\n' ' ')"

echo "== Summary =="
echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" -eq 0 ]
