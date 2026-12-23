#!/usr/bin/env bash
# tests/codegen/run_encoding_checks.sh — [M5.0] STAGE 2's STRUCTURAL AND
# DIFFERENTIAL ACCEPTANCE, the checks the .rxt corpus and the identity gate
# structurally cannot make.
#
# Design: docs/design/utf8_design.md §8.5 (the ASCII-corpus encoding
# differential), §8.1.1 check 3 (the stamp census), §9.2 stage 2 (which lists
# DD-12(7)(a)'s two M5-time structural checks), §2.4.1/§5.6.1 (the clamp
# stride).
#
# FOUR SECTIONS, and each is here for the reason this directory exists — a
# fact no answer comparison can reach:
#
#   §8.5  THE ASCII-CORPUS ENCODING DIFFERENTIAL. Every ASCII-only corpus
#         pattern has a `byte` artifact and a `utf8` artifact, and on an
#         ASCII subject they must give the SAME answer — two independently
#         derived machines (the identity map, and the byte-sequence
#         decomposition's one-byte-"sequence" per character), one expected
#         answer. Together with §8.1's identity gate (the `byte` artifact did
#         not move) this is TRANSITIVE to the pre-M5 compiler over the whole
#         ASCII corpus with no new expectation authored. Its positive control
#         is the exclusion COUNT: the non-ASCII blocks must be excluded by the
#         harness's own DECODE, not by a text scan (§8.5's method note — a
#         text scan reads a `\xNN` subject escape as ASCII and undercounts).
#
#   CHK3  THE STAMP CENSUS (§8.1.1 check 3). Over the corpus compiled under
#         BOTH encodings: no `byte`-encoding artifact's stamps move (that is
#         the identity gate's job and this only re-confirms it cheaply), and
#         every `utf8` artifact whose stamps DIFFER from its `byte` twin is
#         listed with its reason. It is a MANIFEST reviewed as a diff (r49),
#         never a threshold — the only instrument that would see §2.4.1's
#         premultiplied decline, §6.2.1's `[SEL-1]` engine change or §6.4's
#         island claim, none of which changes an answer.
#
#   DD12a THE TWO DD-12(7)(a) STRUCTURAL CHECKS (§9.2). (i) HOT-LOOP SHAPE
#         IDENTITY: an ASCII pattern's `utf8` engine body is byte-identical to
#         its `byte` one, because the lowering is the identity below 0x7F — the
#         structural face of §8.5's answer identity, and the thing that proves
#         no encoding conditional reached the hot path. The comparison, and the
#         rules that make a legitimate difference, are enc_hot_loop.py's. (ii) THE SECOND-BACKEND
#         VALIDATION of D58's revisit-when names: the seam's ENTRIES TABLE
#         interface is unchanged by the second backend — the four residual
#         entries appear in a `utf8` artifact under the SAME signatures the
#         `byte` backend emits, which is the property [M6.6.2] wave D
#         demonstrated for `back_step` (prediction P-1) now demonstrated for a
#         whole second backend.
#
#   S-U8  THE CLAMP-STRIDE PROBE. `(a)(?:\x{3b1}){0,3}x` under `utf8` emits
#         `RX_PRUNE_CLAMP_SPAN(scan_position, 1, 2)` — the stride 2 IS the
#         encoded length of α, so it is the one readable witness that the MRL
#         prune counts ENCODED bytes (§5.6.1: minw stays bytes and is EXACT
#         per class on the LOWERED tree). Sabotage row S-U8's detector.
#
# THE CONTROL DOES NOT SHARE A SOURCE WITH WHAT IT CONTROLS (learnings §3):
# §8.5 and CHK3 derive answers/stamps from the EMITTED ARTIFACTS of two
# encodings; the differential's oracle is the OTHER encoding, not pcrec
# reading its own analysis.
#
# LOCAL vs SLOT: the full §8.5 sweep compiles and runs two artifacts per ASCII
# block (~6,600 compiles). ENC_MAX_BLOCKS bounds it for a light local run
# (Frank's rule); ENC_MAX_BLOCKS=0 is the whole corpus, which the battery's
# `test` stage runs. CHK3/DD12a/S-U8 are compile-only and always run in full.
set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
. "$ROOT_DIR/tests/lib/cc_resolve.sh"
. "$ROOT_DIR/tests/lib/gen_timeout.sh"

ENC_MAX_BLOCKS="${ENC_MAX_BLOCKS:-250}"   # 0 = whole corpus (slot)
KEEP="${KEEP:-0}"
WORKDIR="$(mktemp -d)"
cleanup() { if [ "$KEEP" = 1 ]; then echo "encoding-checks: KEEP=1 $WORKDIR" >&2
            else rm -rf "$WORKDIR"; fi; }
trap cleanup EXIT

pass=0; fail=0
ok()  { echo "PASS: $1"; pass=$((pass + 1)); }
bad() { echo "FAIL: $1" >&2; fail=$((fail + 1)); }
finish() { echo; echo "checks passed: $pass"; echo "checks failed: $fail";
           [ "$fail" -eq 0 ] || exit 1; exit 0; }

if [ ! -x "$PCREC" ]; then bad "pcrec not built: $PCREC"; finish; fi

# ---------------------------------------------------------------------------
# §8.5  THE ASCII-CORPUS ENCODING DIFFERENTIAL
#
# A python helper reuses the harness's OWN parser and subject decoder
# (tests/harness/verify_rxt.py), so "ASCII" is decided by the same decode the
# suite trusts rather than by a text scan (§8.5's method note). It emits, per
# block: the pattern, a features guess, and each subject, tab-separated and
# byte-clean via base64 so a subject's own bytes cannot break the framing.
# ---------------------------------------------------------------------------
python3 - "$ROOT_DIR" "$ENC_MAX_BLOCKS" "$WORKDIR/patterns.b64" > "$WORKDIR/blocks.tsv" 2>"$WORKDIR/py.err" <<'PY'
import sys, os, glob, base64
root, maxb = sys.argv[1], int(sys.argv[2])
allpats = open(sys.argv[3], "w")   # every ASCII block's pattern, whatever maxb: DD12a(i)
sys.path.insert(0, os.path.join(root, "tests", "harness"))
import verify_rxt as V

def is_ascii(s): return all(ord(c) < 0x80 for c in s)

ascii_blocks = 0
excl_pat = 0
excl_subj = 0
emitted = 0
files = sorted(glob.glob(os.path.join(root, "tests", "**", "*.rxt"), recursive=True))
for path in files:
    if "/known_fail/" in path:
        continue
    try:
        entries = V.parse_rxt(path)
    except Exception:
        continue
    # group into blocks by pattern
    cur_pat = None
    cur_subj = []   # (want, subject)  want in {m,n,ms,ns}
    cur_ascii = True
    cur_perr = False
    def flush():
        global ascii_blocks, excl_pat, excl_subj, emitted
        if cur_pat is None:
            return
        if cur_perr:
            return
        if not is_ascii(cur_pat):
            excl_pat += 1
            return
        bad_subj = any(not is_ascii(s) for (_w, s) in cur_subj)
        if bad_subj:
            excl_subj += 1
            return
        ascii_blocks += 1
        b = base64.b64encode(cur_pat.encode("latin-1", "surrogateescape")).decode()
        print(b, file=allpats)
        if maxb and emitted >= maxb:
            return
        emitted += 1
        subs = ";".join(w + ":" + base64.b64encode(
            s.encode("latin-1", "surrogateescape")).decode() for (w, s) in cur_subj)
        print("\t".join([b, subs if subs else "-"]))
    for (lineno, kind, data) in entries:
        if kind == "pattern":
            flush()
            # pattern data is (pattern, caseless_bool)
            cur_pat = data[0] if isinstance(data, (tuple, list)) else data
            cur_subj = []
            cur_perr = False
        elif kind == "perr":
            cur_perr = True
        elif kind in ("m", "n", "ms", "ns"):
            # subject column by kind: m (subj,s,e); n bare subj;
            # ms (startpos,subj,s,e); ns (startpos,subj)
            if kind == "m":
                subj = data[0]
            elif kind == "n":
                subj = data if isinstance(data, str) else data[0]
            else:  # ms, ns
                subj = data[1]
            cur_subj.append((kind, subj))
    flush()

sys.stderr.write("ASCII_BLOCKS=%d EXCL_PAT=%d EXCL_SUBJ=%d EMITTED=%d\n"
                 % (ascii_blocks, excl_pat, excl_subj, emitted))
PY
py_rc=$?
if [ "$py_rc" != 0 ]; then
    bad "§8.5 block extraction failed: $(head -3 "$WORKDIR/py.err")"
    finish
fi
census_line="$(grep -o 'ASCII_BLOCKS=[0-9]* EXCL_PAT=[0-9]* EXCL_SUBJ=[0-9]* EMITTED=[0-9]*' "$WORKDIR/py.err")"
eval "$census_line"

# THE POSITIVE CONTROL: the exclusion count, by DECODE not text scan (§8.5).
# The design measured 3,319 ASCII blocks / 1 non-ASCII pattern / 30 non-ASCII
# subjects at its tree. The corpus grows, so this asserts the SHAPE (a small
# nonzero subject-exclusion count that a text scan would read as 0) and floors
# the ASCII population, rather than pinning 3,319 which would go stale.
echo "  §8.5 corpus census: ASCII=$ASCII_BLOCKS excl(pattern)=$EXCL_PAT excl(subject)=$EXCL_SUBJ"
if [ "$ASCII_BLOCKS" -ge 2000 ]; then
    ok "§8.5 ASCII population floor met ($ASCII_BLOCKS >= 2000)"
else
    bad "§8.5 ASCII population $ASCII_BLOCKS below floor 2000 — corpus shrank or the decode broke"
fi
if [ "$EXCL_SUBJ" -ge 1 ]; then
    ok "§8.5 the subject-exclusion count is nonzero ($EXCL_SUBJ) — the decode sees a high byte a text scan reads as \\xNN ASCII (the method note's own trap)"
else
    bad "§8.5 subject exclusions read 0 — the census is counting the instrument (a \\xNN escape as ASCII text) rather than the decoded subject"
fi

# The differential driver: read a byte artifact and a utf8 artifact linked
# under two prefixes, run every subject through both, compare span.
cat > "$WORKDIR/drv.c" <<'DRV'
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include "b.h"
#include "u.h"
/* one subject on argv[1] (already the raw bytes), compare b vs u span */
int main(int argc, char **argv)
{
    const unsigned char *s = (const unsigned char *)argv[1];
    size_t n = (size_t)strtoul(argv[2], NULL, 10);
    ptrdiff_t bc[B_NCAPS][2], uc[U_NCAPS][2];
    int rb = b_search(s, n, 0, bc);
    int ru = u_search(s, n, 0, uc);
    (void)argc;
    if (rb != ru) { printf("R %d %d\n", rb, ru); return 2; }
    if (rb == 1 && (bc[0][0] != uc[0][0] || bc[0][1] != uc[0][1])) {
        printf("S %td,%td %td,%td\n", bc[0][0], bc[0][1], uc[0][0], uc[0][1]);
        return 3;
    }
    printf("ok\n");
    return 0;
}
DRV

# [K51] the give-up divergence manifest (see the manifest's own header):
# byte-answers-vs-utf8-typed-give-up on a NAMED pattern is excused, counted
# and printed; everything else on those patterns still fails.
K51_MANIFEST="$ROOT_DIR/tests/codegen/manifests/k51_giveup_divergers.txt"
grep -v '^#' "$K51_MANIFEST" | grep -v '^$' > "$WORKDIR/k51_rows.txt" || true
: > "$WORKDIR/k51_excused_pats.txt"
k51cells=0

# [K70] `(?r)` REFUSES under utf8 (spec pattern_language.md §9¶2) while byte
# accepts it as a no-op: that one diagnostic is a documented refusal, not a
# divergence. It is counted, and the full sweep requires at least one, so the
# excuse expires loudly when utf8 learns `(?r)`.
K70_REFUSAL="inline option 'r' (caseless-restrict) is not implemented under encoding 'utf8'"

# One ASCII block, in a worker: compile both encodings, run every subject.
# Nothing here touches the parent's counters; the block's text goes to
# $d/r.out and $d/r.err and its counts to $d/r.n, replayed in corpus order.
enc_block() {   # <dir> <patb> <subs>
    local d="$1" patb="$2" subs="$3" pat cell sb subj slen out arr
    local n_diff=0 n_div=0 n_cc=0 n_k51=0 n_r=0 fail=0
    pat="$(printf '%s' "$patb" | base64 -d)"
    # emit both encodings with features all (ASCII patterns may use modules);
    # a byte refusal is not this check's subject (perr already filtered; a
    # gated construct under some feature set)
    if pcrec_run "$PCREC" --features all -e byte -p b -o "$d/b.c" --pattern "$pat" >/dev/null 2>&1; then
        n_diff=1
        if ! pcrec_run "$PCREC" --features all -e utf8 -p u -o "$d/u.c" --pattern "$pat" >/dev/null 2>"$d/u.err"; then
            if grep -qF "$K70_REFUSAL" "$d/u.err"; then
                echo "  §8.5 documented utf8 refusal (K70, (?r)): $pat"
                n_r=1
            elif grep -qxF "$pat" "$WORKDIR/k51_rows.txt"; then
                # [K51] the manifest's SECOND face: a rung loss can inflate the
                # utf8 artifact past the code-bytes cap, so byte COMPILES and
                # utf8 REFUSES -- excused only for a named manifest pattern.
                echo "  §8.5 K51-excused utf8 cap-refusal (byte compiles): $pat"
                n_k51=$((n_k51 + 1))
                printf '%s\n' "$pat" >> "$d/r.k51"
            else
                bad "§8.5 pattern compiled under byte but NOT utf8: $pat"
                n_div=$((n_div + 1))
            fi
        else
            cp "$WORKDIR/drv.c" "$d/drv.c"
            if ! gen_cc "encchk ${d##*_}" "$CC" -O1 -w -I "$d" -o "$d/t" "$d/drv.c" "$d/b.c" "$d/u.c" >/dev/null 2>&1; then
                n_cc=1
            elif [ "$subs" != "-" ]; then
                IFS=';' read -ra arr <<< "$subs"
                for cell in "${arr[@]}"; do
                    sb="${cell#*:}"
                    subj="$(printf '%s' "$sb" | base64 -d)"
                    slen="$(printf '%s' "$subj" | wc -c | tr -d ' ')"
                    out="$(gen_cell "$d/t" "$subj" "$slen" 2>/dev/null)"
                    [ "$out" = "ok" ] && continue
                    # [K51] excuse ONLY byte-answers / utf8-typed-give-up on a
                    # manifest pattern; the regex pins that exact shape.
                    if grep -qxF "$pat" "$WORKDIR/k51_rows.txt" \
                       && printf '%s' "$out" | grep -qE '^R [0-9]+ -[0-9]+$'; then
                        echo "  §8.5 K51-excused give-up divergence: pat=[$pat] subj=[$subj] -> $out"
                        n_k51=$((n_k51 + 1))
                        printf '%s\n' "$pat" >> "$d/r.k51"
                    else
                        bad "§8.5 byte/utf8 DIVERGE on ASCII: pat=[$pat] subj=[$subj] -> $out"
                        n_div=$((n_div + 1))
                    fi
                done
            fi
        fi
    fi
    echo "$n_diff $n_div $n_cc $n_k51 $n_r $fail" > "$d/r.n"
}

# ENC_PROCS workers (the box rule allows 3 busy processes); 1 is the serial
# control, and the output does not depend on the value.
ENC_PROCS="${ENC_PROCS:-3}"
nblocks=0
while IFS=$'\t' read -r patb subs; do
    [ -z "$patb" ] && continue
    d="$WORKDIR/b_$nblocks"; mkdir -p "$d"
    while [ "$(jobs -rp | wc -l)" -ge "$ENC_PROCS" ]; do wait -n; done
    enc_block "$d" "$patb" "$subs" </dev/null >"$d/r.out" 2>"$d/r.err" &
    nblocks=$((nblocks + 1))
done < "$WORKDIR/blocks.tsv"
wait

diffn=0; diverge=0; ccfail=0; k70n=0
for ((i = 0; i < nblocks; i++)); do
    d="$WORKDIR/b_$i"
    cat "$d/r.out"; cat "$d/r.err" >&2
    [ -f "$d/r.k51" ] && cat "$d/r.k51" >> "$WORKDIR/k51_excused_pats.txt"
    if ! read -r n_diff n_div n_cc n_k51 n_r n_fail 2>/dev/null < "$d/r.n"; then
        bad "§8.5 the worker for block $i left no result"
        continue
    fi
    diffn=$((diffn + n_diff)); diverge=$((diverge + n_div)); ccfail=$((ccfail + n_cc))
    k51cells=$((k51cells + n_k51)); k70n=$((k70n + n_r)); fail=$((fail + n_fail))
done
echo "  §8.5 documented utf8 (?r) refusals: $k70n"
if [ "$ENC_MAX_BLOCKS" = 0 ] && [ "$k70n" -eq 0 ]; then
    bad "§8.5 the full sweep met no utf8 (?r) refusal -- if K70's refusal is gone, delete the K70 excuse"
fi

# [K51] manifest accounting: every row is a claim with two expiry guards.
k51n=$(grep -c '' "$WORKDIR/k51_rows.txt")    # prints 0 (and exits 1) when empty
k51pats=$(LC_ALL=C sort -u "$WORKDIR/k51_excused_pats.txt" | grep -c '' || true)
while IFS= read -r row; do
    [ -z "$row" ] && continue
    rowb64="$(printf '%s' "$row" | base64 | tr -d '\n')"
    if ! grep -q "^$rowb64	" "$WORKDIR/blocks.tsv"; then
        if grep -rqxF "pattern $row" "$ROOT_DIR/tests" --include='*.rxt' 2>/dev/null; then
            echo "  §8.5 K51 manifest row not reached in this slice (ENC_MAX_BLOCKS=$ENC_MAX_BLOCKS; the full sweep covers it)"
        else
            bad "§8.5 K51 manifest row names a pattern no longer in the corpus (STALE — retire or re-point it): $row"
        fi
    elif ! grep -qxF "$row" "$WORKDIR/k51_excused_pats.txt"; then
        bad "§8.5 K51 manifest row was SWEPT and produced no excused give-up cell — K51 may be (partly) fixed: re-measure, then retire the row deliberately: $row"
    fi
done < "$WORKDIR/k51_rows.txt"
echo "  §8.5 K51-excused: $k51cells cell(s) across $k51pats pattern(s) (manifest rows: $k51n)"
echo "  §8.5 ran $diffn ASCII blocks ($ccfail cc-skipped), $diverge divergences"
if [ "$diverge" -eq 0 ]; then
    ok "§8.5 byte and utf8 artifacts agree on every ASCII subject ($diffn blocks)"
else
    bad "§8.5 $diverge byte/utf8 divergences on ASCII input — likeliest cause: the length-split boundary at 0x7F (§8.5 P-11)"
fi

# ---------------------------------------------------------------------------
# CHK3  THE STAMP CENSUS
#
# For each ASCII pattern already emitted above: record the byte and utf8
# stamps and confirm the byte stamps are unchanged from the identity gate's
# expectation implicitly (they are the same compiler); the interesting half
# is that on an ASCII pattern the utf8 stamps EQUAL the byte ones, since the
# lowering is the identity below 0x7F. A utf8 artifact of an ASCII pattern
# that stamps differently would mean an encoding conditional reached a path
# it must not.
# ---------------------------------------------------------------------------
stamp_of() { grep -oE "#define (RX_ENGINE|RX_ENGINE_SEL|RX_DFA_TABLE|RX_VM_STRATS|RX_VM_RUNGS) [^ ]*.*" "$1" 2>/dev/null | LC_ALL=C sort; }
stamp_diff=0
for d in "$WORKDIR"/b_*; do
    [ -f "$d/b.c" ] && [ -f "$d/u.c" ] || continue
    if ! diff -q <(stamp_of "$d/b.c") <(stamp_of "$d/u.c") >/dev/null 2>&1; then
        stamp_diff=$((stamp_diff + 1))
        echo "  CHK3 stamp differs (ASCII pattern, byte vs utf8): $d" >> "$WORKDIR/stampdiff.txt"
    fi
done
echo "  CHK3 ASCII stamp differences: $stamp_diff (expected 0 — lowering is identity below 0x7F)"
if [ "$stamp_diff" -eq 0 ]; then
    ok "CHK3 every ASCII pattern's utf8 stamps equal its byte stamps"
else
    bad "CHK3 $stamp_diff ASCII patterns stamp differently under utf8 (see stampdiff.txt) — an encoding conditional reached the stamp"
fi

# ---------------------------------------------------------------------------
# DD12a(i)  THE HOT-LOOP SHAPE IDENTITY
#
# tests/codegen/enc_hot_loop.py compares each shipped artifact's C text with
# the other encoding's compile of the same pattern under the SAME byte rates;
# its header carries the three rules that make a legitimate difference. No rule
# is a list of patterns, so there is no manifest. It always reads the WHOLE
# corpus, whatever ENC_MAX_BLOCKS: it only compiles to C (about 35 s at 3
# workers), and a slice is how 700 movers went unread. Source text, never
# object bytes (K52), so darwin and linux read alike. How the check got here:
# docs/dev/lanes/k50harvest_report.md.
#
# The seam reader (enc_entry_list.c, linked against the compiler's own
# libpcrec.a) prints every backend's entry rows; the excision, its counter keys
# and the entry floor are derived from that table.
LIBA="${LIBA:-${PCREC%/*}/libpcrec.a}"
eel="$WORKDIR/enc_entry_list"
if [ ! -f "$LIBA" ]; then
    bad "DD12a(i) $LIBA not found — the seam reader cannot link (run make first)"
elif ! gen_cc "encchk:entrylist" "$CC" -std=gnu11 -O1 -Wall -Wextra -Werror \
        ${GENCFLAGS:-} -I"$ROOT_DIR/src" -I"$ROOT_DIR/lib" -o "$eel" \
        "$ROOT_DIR/tests/codegen/enc_entry_list.c" "$LIBA" > "$WORKDIR/eel.log" 2>&1; then
    bad "DD12a(i) the seam reader did not compile: $(tail -3 "$WORKDIR/eel.log" | tr '\n' ' ')"
elif ! "$TIMEOUT_BIN" "$(gen_run_secs)" "$eel" > "$WORKDIR/entries.tsv"; then
    bad "DD12a(i) the seam reader listed no entry rows"
fi
HL="$WORKDIR/dd12ai.out"
hl() { sed -n "s/^$1=//p" "$HL"; }      # one counter of the comparison's output
if ! PYTHONDONTWRITEBYTECODE=1 python3 "$ROOT_DIR/tests/codegen/enc_hot_loop.py" "$PCREC" "$ROOT_DIR" \
        "$WORKDIR/patterns.b64" "$WORKDIR/entries.tsv" "$WORKDIR/hl" "$ENC_PROCS" \
        > "$HL" 2>"$WORKDIR/dd12ai.err"; then
    # EXTRACT-FAIL prints to stdout, a traceback to stderr: show both.
    bad "DD12a(i) the comparison itself failed to run: $(grep -h '^EXTRACT-FAIL' "$HL" | head -3) $(tail -3 "$WORKDIR/dd12ai.err")"
else
    [ -n "${ENC_HOT_LOOP_OUT:-}" ] && cp "$HL" "$ENC_HOT_LOOP_OUT"
    echo "  DD12a(i) patterns: $(hl PATTERNS) compared $(hl STRICT); exempt: wider alphabet $(hl WIDENS) ($(hl WIDENS_DIFFER) pairs differ), byte-only $(hl BYTEONLY), compound $(hl COMPOUND)"
    echo "  DD12a(i) pairs: $(hl RATED) at the shipped rates, $(hl UNRATED) at uniform rates ($(hl NOHANDOFF) of them settled with no handoff on either side)"
    echo "  DD12a(i) start-gate pairs: $(hl GATE_DATA) differ in table data only, $(hl GATE_FORM) also in table form ($(hl NO_ORACLE) unjudged by libpcre2; byte vocabulary $(hl VOCAB) lines)"
    sed -n 's/^EXCISED /    EXCISED /p' "$HL"
    hl_bad=0
    # floors: a population that collapsed certifies nothing (K35). Measured
    # 2026-12-23: 4964 4361 603 4964 789 115 264 69 7831 16.
    while read -r k floor; do
        v="$(hl "$k")"
        [ "${v:-0}" -ge "$floor" ] && continue
        bad "DD12a(i) $k is ${v:-missing}, floor $floor — the population it counts collapsed"; hl_bad=1
    done <<'FLOORS'
PATTERNS 4500
STRICT 4000
WIDENS 400
RATED 4500
UNRATED 500
NOHANDOFF 50
GATE_DATA 150
GATE_FORM 30
VOCAB 5000
ENTRYROWS 15
FLOORS
    if [ "$(hl ENTRYROWS)" != "$(hl REACHED)" ]; then
        bad "DD12a(i) $(hl REACHED) of $(hl ENTRYROWS) seam rows reached — unreached: $(grep '^ROWMISS' "$HL" | head -3 | tr '\n' ';')"; hl_bad=1
    fi
    vacant="$(sed -n 's/^EXCISED \(.*\)=0$/\1/p' "$HL" | tr '\n' ' ')"
    if [ -n "$vacant" ] || ! grep -q '^EXCISED ' "$HL"; then
        bad "DD12a(i) region(s) never excised across the whole run — dead code, certifying nothing: ${vacant:-all}"; hl_bad=1
    fi
    while IFS='|' read -r k tag what; do
        v="$(hl "$k")"
        [ "${v:-missing}" = 0 ] && continue
        bad "DD12a(i) ${v:-an unknown number of} $what: $(grep "^FINDING $tag " "$HL" | head -1 | cut -c1-900)"
        grep "^FINDING $tag " "$HL" | sed -n '2,10p' | cut -c1-300 | sed 's/^/    /' >&2
        hl_bad=1
    done <<'BARS'
STRICT_BAD|strict|pair(s) differ outside the encoding-owned regions at equal byte rates — an encoding decision reached the hot path
GATE_BAD|gate|start-gate pair(s) differ by more than the gated machine's tables and their forms
FAULT|fault|pattern(s) whose encoding-owned text disagrees with its stamp or its seam row
BARS
    [ "$hl_bad" -eq 0 ] && ok "DD12a(i) no encoding decision in the hot loop: every shipped artifact agrees with the other encoding's compile at equal byte rates, over $(hl STRICT) patterns, but for the start gate's machine on $(( $(hl GATE_DATA) + $(hl GATE_FORM) )) pairs"
fi

# ---------------------------------------------------------------------------
# DD12a(ii)  THE SECOND-BACKEND VALIDATION OF D58's REVISIT-WHEN NAMES
#
# The seam's ENTRIES TABLE interface is unchanged by the second backend: a
# utf8 artifact carries the four residual entries under the SAME SIGNATURES
# the byte backend emits. Read the four declared signatures out of a byte
# artifact and a utf8 one that USE all four (a lookbehind-and-backref pattern
# forces next_pos + back_step + a bref compare) and require them equal.
# ---------------------------------------------------------------------------
# The witness forces three of the four residual entries: next_pos (always),
# back_step (the lookbehind) and span_match_caseless (the caseless backref).
# The name-bearing FIRST LINE of each signature is a stable comparable line
# (the bref signatures wrap onto a second line, which a `)`-terminated grep
# would miss). Prefix-normalised, the two backends' lines must be identical —
# the entries-table interface is backend-neutral (D58 P-1).
# [silentred] `(?<=ab)`, not `(?<=a)`: [UCP] U2 made the one-character lookbehind a
# context node, which emits no `back_step` (the witness read 2 entries, not 3).
# [VLOOKBEHIND] (vlookbehind.md §5.6) THE NAMES COME FROM THE SEAM READER:
# every symbol a row of the SAME entry defines in EVERY backend (an entry
# one backend alone carries has no second signature to compare), and a
# second witness, `(?<=a{1,2})x`, carries `fwd_step` beside `back_step`.
sig_names="$(python3 -c '
import sys
rows = [l.rstrip("\n").split("\t") for l in open(sys.argv[1])]
backends = {r[0] for r in rows}
by = {}
for r in rows:
    for sym in r[5].split():
        by.setdefault((r[1], sym), set()).add(r[0])
print("|".join(sorted({sym for (i, sym), b in by.items() if b == backends})))
' "$WORKDIR/entries.tsv" 2>/dev/null)"
sigs_of() { grep -oE "(size_t|ptrdiff_t) [A-Za-z]+_($sig_names)\(" "$1" \
            | sed -E 's/ [bu]_/ PFX_/' | LC_ALL=C sort -u; }
if [ -z "$sig_names" ]; then
    bad "DD12a(ii) the seam reader's table gave no entry both backends carry — the signature list is empty"
else
    # Both compiles carry `-fno-long-lookaround-dfa` (RE-AIMED 2026-12, the lookaround default flip): the
    # witness exists to force the VM's residual seam entries (`back_step`, `fwd_step`), which a DFA-hosted
    # lookbehind no longer emits (`(?<=a{1,2})x` read 2 entries, floor 3).
    for sigspec in '3|(?i)(?<=ab)(b)\1x' '3|(?<=a{1,2})x'; do
        sigfloor="${sigspec%%|*}"; sigpat="${sigspec#*|}"
        db="$WORKDIR/sigb$sigfloor$RANDOM"; du="$WORKDIR/sigu$RANDOM"; mkdir -p "$db" "$du"
        if pcrec_run "$PCREC" --features all -fno-long-lookaround-dfa -e byte -p b -o "$db/a.c" --pattern "$sigpat" >/dev/null 2>&1 \
           && pcrec_run "$PCREC" --features all -fno-long-lookaround-dfa -e utf8 -p u -o "$du/a.c" --pattern "$sigpat" >/dev/null 2>&1; then
            nsig="$(sigs_of "$db/a.c" | grep -c .)"
            if diff -q <(sigs_of "$db/a.c") <(sigs_of "$du/a.c") >/dev/null 2>&1 && [ "$nsig" -ge "$sigfloor" ]; then
                ok "DD12a(ii) $sigpat: the seam's residual entries appear under identical signatures across both backends ($nsig entries: $(sigs_of "$db/a.c" | sed -E 's/.*PFX_//; s/\(//' | paste -sd' ' -); D58 P-1)"
            elif [ "$nsig" -lt "$sigfloor" ]; then
                bad "DD12a(ii) only $nsig residual entries found in the witness $sigpat (floor $sigfloor) — it did not force the entries it exists for"
            else
                bad "DD12a(ii) a residual entry's signature DIFFERS between backends on $sigpat — the entries-table interface is not backend-neutral (D58 revisit event)"
                diff <(sigs_of "$db/a.c") <(sigs_of "$du/a.c") | head >&2
            fi
        else
            bad "DD12a(ii) the signature witness $sigpat did not compile under both encodings"
        fi
    done
    if ! grep -q 'fwd_step' <<< "$sig_names"; then
        bad "DD12a(ii) fwd_step is not among the compared names ($sig_names)"
    fi
fi

# ---------------------------------------------------------------------------
# K49   THE ADVANCE-AGREEMENT CHECK — the emitted unanchored RETRY ADVANCE
#       against the same artifact's own `next_pos`.
#
# WHY IT EXISTS. K49 was an unanchored search retrying at the next BYTE rather
# than the next character boundary, so `(?<!.)` over `CE B1 CE B2` reported a
# match at offset 3 — inside a character. The fix routes the advance through
# the encoding backend (src/enc/, enc.h's `advance` field), which means the
# boundary rule is now spelled TWICE per backend: once as the caller-facing
# `next_pos` entry, and once as inline text spliced into the engine body,
# because DD-12 (7) and sabotage row S68 forbid an engine calling the entry.
# [VLOOKBEHIND] stage 1 adds a THIRD spelling, the engine-callable
# `$_fwd_step` entry; it is tied to `next_pos` by K49 (b) below, read from the
# seam rather than from an anchor. This arm ties the retry advance only.
#
# TWO SPELLINGS OF ONE RULE NEED A TIE, and this project already has the shape:
# `tests/backrefs/fold_agreement_check.c` ties `enc_byte.c`'s caseless compare
# to `pcrec_ascii_fold` over all 65,536 ordered byte pairs, with the residual
# side read out of an artifact pcrec actually emitted. This does the same for
# the boundary rule, and it reads BOTH sides out of one emitted artifact: the
# inline advance is EXTRACTED FROM THE EMITTED C and compiled as a function,
# and it is compared against that same artifact's linked `next_pos`. A backend
# that changes one spelling and not the other fails HERE, rather than in a
# corpus cell nobody thought to write.
#
# THE CONTROL DOES NOT SHARE A SOURCE WITH WHAT IT CONTROLS: the two sides come
# from different files of the backend (`advance` vs the `PCREC_ENCE_NEXT_POS`
# entry) and are compared through a compiler, not by reading the emitter.
#
# NON-VACUITY, in both directions, because an alphabet without continuation
# bytes would make this pass on a compiler that never fixed anything: under
# `byte` every answer MUST be `pos + 1` (that is the encoding), and under
# `utf8` at least one answer MUST NOT be, or the sweep never reached a
# multi-byte shape and is certifying nothing.
#
# SCOPE OF THE CLAIM: `pos < n` only. The emitted loop's own guard
# (`if (attempt_position >= subject_length) return 0;`) means the advance is
# never reached at or past the end, so agreement there is not asserted — and
# `next_pos`' documented `pos + 1` answer for `pos >= n` is a promise to the
# find-all caller, not to this loop.
# ---------------------------------------------------------------------------
adv_witness='a*'      # nullable => no prefilter, so no retry-window recompute
                      # follows the advance and the extraction below is exact.
for aenc in byte utf8; do
    d="$WORKDIR/adv_$aenc"; mkdir -p "$d"
    if ! pcrec_run "$PCREC" --engine=vm -e "$aenc" -p a -o "$d/a.c" \
            --pattern "$adv_witness" >/dev/null 2>&1; then
        bad "K49 the advance witness '$adv_witness' did not compile under -e $aenc"
        continue
    fi
    # Extract the advance: the lines between the loop's own end guard and the
    # close of the for(;;) body. Anchored on emitted text, so a change to the
    # loop's shape breaks the extraction loudly instead of silently matching
    # nothing (the empty-extraction case is caught below).
    awk '/if \(attempt_position >= subject_length\) return 0;/{f=1;next}
         f&&/^    \}/{exit} f' "$d/a.c" > "$d/adv.inc"
    if ! grep -q 'attempt_position' "$d/adv.inc"; then
        bad "K49 the advance could not be extracted from the -e $aenc artifact — the emitted retry loop's shape moved and this check stopped reading it (an empty extraction would otherwise PASS vacuously)"
        continue
    fi
    cat > "$d/agree.c" <<'AGREE'
#include <stddef.h>
#include <stdio.h>
extern size_t a_next_pos(const unsigned char *s, size_t n, size_t pos);

/* The artifact's OWN emitted advance, verbatim, as a callable function. */
static size_t adv_inline(const unsigned char *subject, size_t subject_length,
                         size_t attempt_position)
{
#include "adv.inc"
    return attempt_position;
}

/* One byte per UTF-8 structural role, plus an invalid one: the sweep is
 * exhaustive over THIS alphabet rather than over 256 bytes, because what the
 * rule reads is a byte's ROLE (continuation or not) and nothing else. */
static const unsigned char ALPHA[] = { 0x41, 0xC2, 0xE0, 0xF0, 0x80, 0xBF, 0xFF };
#define NA ((int)(sizeof ALPHA / sizeof ALPHA[0]))

int main(void)
{
    unsigned char s[4];
    long cells = 0, disagree = 0, nontrivial = 0;
    int len;
    for (len = 0; len <= 4; len++) {
        long total = 1, k;
        int i;
        for (i = 0; i < len; i++) total *= NA;
        for (k = 0; k < total; k++) {
            long q = k;
            size_t pos;
            for (i = 0; i < len; i++) { s[i] = ALPHA[q % NA]; q /= NA; }
            for (pos = 0; pos < (size_t)len; pos++) {
                size_t a = adv_inline(s, (size_t)len, pos);
                size_t b = a_next_pos(s, (size_t)len, pos);
                cells++;
                if (a != b) {
                    if (disagree < 5)
                        printf("DISAGREE len=%d pos=%zu advance=%zu next_pos=%zu\n",
                               len, pos, a, b);
                    disagree++;
                }
                if (a != pos + 1) nontrivial++;
            }
        }
    }
    printf("CELLS=%ld DISAGREE=%ld NONTRIVIAL=%ld\n", cells, disagree, nontrivial);
    return disagree ? 1 : 0;
}
AGREE
    if ! gen_cc "encadv $aenc" "$CC" -O1 -w -I "$d" -o "$d/agree" \
            "$d/agree.c" "$d/a.c" >/dev/null 2>&1; then
        bad "K49 the -e $aenc advance-agreement driver did not compile"
        continue
    fi
    aout="$(gen_run "K49 agree $aenc" "$d/agree" 2>&1)"; arc=$?
    acells="$(printf '%s\n' "$aout" | sed -n 's/.*CELLS=\([0-9]*\).*/\1/p')"
    antriv="$(printf '%s\n' "$aout" | sed -n 's/.*NONTRIVIAL=\([0-9]*\).*/\1/p')"
    if [ "$arc" != 0 ]; then
        bad "K49 the emitted -e $aenc retry advance DISAGREES with the same artifact's next_pos — the boundary rule has two spellings and they have drifted"
        printf '%s\n' "$aout" | head -6 >&2
        continue
    fi
    ok "K49 the emitted -e $aenc retry advance agrees with the artifact's own next_pos on all $acells cells (pos < n)"
    if [ "$aenc" = byte ]; then
        if [ "${antriv:-1}" -eq 0 ]; then
            ok "K49 non-vacuity control: every -e byte advance IS pos + 1 ($acells cells) — the byte artifact's step did not move"
        else
            bad "K49 the -e byte advance answered something other than pos + 1 on $antriv cell(s) — under this encoding every position is a boundary, so the byte artifact has MOVED"
        fi
    else
        if [ "${antriv:-0}" -ge 1 ]; then
            ok "K49 non-vacuity control: the -e utf8 advance differs from pos + 1 on $antriv of $acells cells — the sweep reached the multi-byte shape the rule is about"
        else
            bad "K49 the -e utf8 advance is pos + 1 EVERYWHERE — either the fix is not in this artifact or the alphabet never produced a continuation byte, and the agreement above certifies nothing"
        fi
    fi
done

# ---------------------------------------------------------------------------
# K49 (b) [VLOOKBEHIND] THE BOUNDARY ENTRIES, read FROM THE SEAM
#
# The boundary rule has a THIRD spelling since [VLOOKBEHIND] stage 1: the
# lookbehind candidate step `$_fwd_step`. enc.h's PCREC_ENC_BOUNDARY_ENTRIES
# names every entry that spells it, with the contract each member meets,
# `member(s, n, pos) == next_pos(s, n, pos)` for every `pos < n`; the seam
# reader (enc_entry_list.c) prints the members per backend, so this arm needs
# no hand list. One witness per encoding carries every member
# (`(?<=a{1,2})x`, --engine=vm); the driver #includes the artifact rather
# than linking it, so the `static inline` members are callable. For every
# cell of the alphabet sweep above and every bound `b` in (pos, n] it
# compares each member against next_pos over the prefix [0, b).
# NON-VACUITY per member, as above per encoding (byte: every answer pos + 1;
# utf8: at least one not), and the MEMBER COUNT is floored at 2 per encoding
# (next_pos + fwd_step), so a member that leaves the witness's mask is red.
# The retry advance (above) keeps its own extraction: it is a FIELD, not an
# entry, and the one splice DD-12 (7) admits.
# ---------------------------------------------------------------------------
bnd_witness='(?<=a{1,2})x'
for aenc in byte utf8; do
    d="$WORKDIR/bnd_$aenc"; mkdir -p "$d"
    members="$(awk -F'\t' -v e="$aenc" '$1 == e && $5 == 1 { print $6 }' "$WORKDIR/entries.tsv" 2>/dev/null | tr ' ' '\n' | grep . | LC_ALL=C sort -u)"
    nmem="$(printf '%s\n' "$members" | grep -c .)"
    if [ "$nmem" -lt 2 ] || ! printf '%s\n' "$members" | grep -qx next_pos; then
        bad "K49 (b) the seam lists $nmem boundary member(s) under $aenc (floor 2, next_pos among them): $(printf '%s' "$members" | tr '\n' ' ')"
        continue
    fi
    if ! pcrec_run "$PCREC" --features all --engine=vm -e "$aenc" -p m -o "$d/m.c" \
            --pattern "$bnd_witness" >/dev/null 2>&1; then
        bad "K49 (b) the boundary witness '$bnd_witness' did not compile under -e $aenc"
        continue
    fi
    {
        printf '#include <stdio.h>\n#include "m.c"\n'
        printf 'typedef size_t (*bnd_fn)(const unsigned char *, size_t, size_t);\n'
        printf 'static const struct { const char *name; bnd_fn f; } MEM[] = {\n'
        printf '%s\n' "$members" | grep -vx next_pos | sed 's/.*/    { "&", m_& },/'
        printf '};\n'
        cat <<'BND'
static const unsigned char ALPHA[] = { 0x41, 0xC2, 0xE0, 0xF0, 0x80, 0xBF, 0xFF };
#define NA ((int)(sizeof ALPHA / sizeof ALPHA[0]))
int main(void)
{
    unsigned char s[4];
    int bad = 0;
    for (size_t m = 0; m < sizeof MEM / sizeof MEM[0]; m++) {
        long cells = 0, disagree = 0, nontrivial = 0;
        for (int len = 1; len <= 4; len++) {
            long total = 1;
            for (int i = 0; i < len; i++) total *= NA;
            for (long k = 0; k < total; k++) {
                long q = k;
                for (int i = 0; i < len; i++) { s[i] = ALPHA[q % NA]; q /= NA; }
                for (size_t pos = 0; pos < (size_t)len; pos++)
                    for (size_t b = pos + 1; b <= (size_t)len; b++) {
                        size_t a = MEM[m].f(s, b, pos), w = m_next_pos(s, b, pos);
                        cells++;
                        if (a != w && disagree++ < 3)
                            printf("DISAGREE %s len=%d pos=%zu n=%zu member=%zu next_pos=%zu\n",
                                   MEM[m].name, len, pos, b, a, w);
                        if (a != pos + 1) nontrivial++;
                    }
            }
        }
        printf("MEMBER %s CELLS=%ld DISAGREE=%ld NONTRIVIAL=%ld\n",
               MEM[m].name, cells, disagree, nontrivial);
        bad |= disagree != 0;
    }
    return bad;
}
BND
    } > "$d/bnd.c"
    if ! gen_cc "encbnd $aenc" "$CC" -O1 -w -I "$d" -o "$d/bnd" "$d/bnd.c" >"$d/cc.log" 2>&1; then
        bad "K49 (b) the -e $aenc boundary-member driver did not compile: $(head -3 "$d/cc.log" | tr '\n' ' ')"
        continue
    fi
    bout="$(gen_run "K49 bnd $aenc" "$d/bnd" 2>&1)"; brc=$?
    if [ "$brc" != 0 ]; then
        bad "K49 (b) a -e $aenc boundary entry DISAGREES with next_pos over a prefix — the boundary rule's spellings have drifted"
        printf '%s\n' "$bout" | head -6 >&2
        continue
    fi
    while read -r _ mname mcells _ mntriv; do
        mcells="${mcells#CELLS=}"; mntriv="${mntriv#NONTRIVIAL=}"
        if [ "$aenc" = byte ] && [ "$mntriv" -ne 0 ]; then
            bad "K49 (b) -e byte $mname answered something other than pos + 1 on $mntriv cell(s)"
        elif [ "$aenc" = utf8 ] && [ "$mntriv" -lt 1 ]; then
            bad "K49 (b) -e utf8 $mname is pos + 1 EVERYWHERE — the sweep never reached a continuation byte, and its agreement certifies nothing"
        else
            ok "K49 (b) -e $aenc $mname agrees with next_pos over every prefix bound on all $mcells cells ($nmem boundary members in the seam, floor 2; $mntriv cells not pos + 1)"
        fi
    done < <(printf '%s\n' "$bout" | grep '^MEMBER ')
done

# ---------------------------------------------------------------------------
# S-U8  THE CLAMP-STRIDE PROBE
# ---------------------------------------------------------------------------
if pcrec_run "$PCREC" --features all -e utf8 -p rx -o - --pattern '(a)(?:\x{3b1}){0,3}x' 2>/dev/null \
        | grep -q 'RX_PRUNE_CLAMP_SPAN(scan_position, 1, 2)'; then
    ok "S-U8 the utf8 MRL clamp stride is the encoded length (RX_PRUNE_CLAMP_SPAN ... 1, 2) — the prune counts encoded bytes (§5.6.1)"
else
    bad "S-U8 the expected clamp stride 2 (α's encoded length) is absent — the MRL bound stopped counting encoded bytes"
fi

finish
