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
#         no encoding conditional reached the hot path. (ii) THE SECOND-BACKEND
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
# (Frank's rule); ENC_MAX_BLOCKS=0 is the whole corpus, which rides the Linux
# slot. CHK3/DD12a/S-U8 are compile-only and always run in full.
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
python3 - "$ROOT_DIR" "$ENC_MAX_BLOCKS" > "$WORKDIR/blocks.tsv" 2>"$WORKDIR/py.err" <<'PY'
import sys, os, glob, base64
root, maxb = sys.argv[1], int(sys.argv[2])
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
        if maxb and emitted >= maxb:
            return
        emitted += 1
        b = base64.b64encode(cur_pat.encode("latin-1", "surrogateescape")).decode()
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
# DD12a(i)  THE HOT-LOOP SHAPE IDENTITY -- REBUILT (K52's repair)
#
# The old instrument compiled both artifacts to `.o` and compared whole-object
# `.text`/`.rodata` bytes: VACUOUS on darwin (`objdump -j .text` matches
# nothing on Mach-O -- every historical green was empty-vs-empty) and WRONG
# EVERYWHERE ELSE (the whole-object scope cannot admit the seam's own
# per-encoding residual bodies or K49's retry advance, which are legitimate
# per-encoding text -- see docs/dev/known_issues.md K52 for the full account).
#
# THE REPAIR OPERATES ON EMITTED SOURCE TEXT, NEVER ON OBJECT BYTES, and that
# choice is what makes a real darwin arm possible at all rather than a second
# attempt at reading a Mach-O section: there is no compiler, no object format
# and no objdump anywhere in this section. Both artifacts are re-emitted with
# the SAME PREFIX ("rx") into per-encoding subdirectories sharing the SAME
# BASENAME ("rx.c") -- run_trie_identity.sh's and run_vm_identity.sh's own
# documented trap (a differing `#include "<name>.h"` line dominating an
# otherwise-identical diff) is avoided BY CONSTRUCTION rather than by a
# post-hoc filter, because there is only one prefix and one basename to write.
#
# THE NAMED ENCODING-OWNED REGIONS -- excised from BOTH texts before the
# compare, never trusted to cancel by accident:
#   (1) each of the four residual entries (next_pos, back_step, span_match,
#       span_match_caseless) -- and, since [M5.0] stage 4, the private helpers
#       and fold table the caseless compare's UTF-8 body needs beside it,
#       counted under that entry because they ARE its implementation and a
#       counter of their own would be a vacuity row the `byte` backend can
#       never satisfy -- whose SIGNATURE is identical across backends
#       (D58 P-1, DD12a(ii) below) but whose BODY is the backend's own text by
#       design. Found by the signature line (a closed, four-name list) and
#       swallowed together with its own immediately-preceding descriptive
#       comment (which is prose that legitimately differs -- "byte encoding:
#       one byte is one character..." vs "utf8 encoding: skip forward...").
#   (2) the [K49] unanchored retry advance, the one splice DD-12 (7) admits
#       into shared emitter code outside the entries table (its own comment,
#       in `src/gen/emit_vm.c`, says so: "there is no encoding test here").
#       Anchored on the SAME guard line the K49 advance-agreement check above
#       already uses (`if (attempt_position >= subject_length) return 0;`)
#       through the enclosing block's own closing `    }` -- both anchor lines
#       are confirmed identical text on both backends and are KEPT, not
#       excised; only the span between them is.
#   (3) the `.encoding = N,` scalar in the `rx_info` initializer -- a single
#       field whose VALUE legitimately differs and whose LINE always exists,
#       so it is normalized (value replaced by a placeholder) rather than
#       deleted.
#   (4) [K50]'s entry guard, attempt-loop `continue` and stamp (marker- or
#       code-anchored; see K50_* below).
#   (5) [enctriage, 2026-09-25] the ENCODING-KEYED SELECTIONS: a choice made
#       per encoding AT COMPILE TIME and declared in the artifact's own stamp
#       -- [OPT-ENDWIN]'s clamp, [OPT-FREQPICK]'s scanned member,
#       [OPT-PRECHECK-ADMIT]'s dominance verdict -- plus `var_valid`'s call
#       site. None is a run-time encoding test; each is excised or normalized,
#       COUNTED, floored, and held to its stamp per pair (SELECT_BAD), with
#       any byte/utf8 asymmetry admitted in the documented direction only.
#
# WHY NAIVE PER-SYMBOL OBJECT EXCLUSION WAS TRIED AND REJECTED (K52's own
# finding): under `always_inline` the K49 advance's inlined body SMEARS across
# the VM entry chain at the object level, so a symbol-table exclusion list can
# no longer name "the one function this text lives in" -- the exclusion moves
# with the inliner's mood. Source-text excision, applied BEFORE any compiler
# sees the file, has no inliner to smear across: the K49 splice is one
# physical span in one physical function in the .c text regardless of what
# `-O2` later does to it.
#
# (a) NON-EMPTY BY CONSTRUCTION. `next_pos` is UNCONDITIONAL on every VM and
#     DFA artifact alike (DD-12's own promise), so its excision is required
#     to fire EXACTLY ONCE per side on every compiled pair -- zero is a hard
#     FAIL, never a silent pass. The other three residuals and the retry
#     advance are conditional on the pattern's shape, so three explicit
#     witnesses are added to the swept population (the corpus alone is not
#     trusted to reach all four by luck): `a*` (VM, unanchored -- forces the
#     retry advance, reusing the K49 check's own witness for consistency),
#     `(?i)(?<=a)(b)\1x` (DD12a(ii)'s own witness -- back_step +
#     span_match_caseless) and its case-sensitive twin `(?<=a)(b)\1x`
#     (back_step + span_match). Aggregate floors below assert each of the six
#     counters (four residuals, the advance, the encoding field) is reached
#     at least once across the whole run -- a check that never exercised
#     `span_match` would be dead code passing silently on that population.
# (b) THE NORMALIZATION COUNT IS PINNED AND PRINTED, per pattern: a pattern
#     whose byte and utf8 sides disagree on HOW MANY of a given region they
#     each contain is itself a finding (an asymmetric residual population is
#     not a text mismatch a diff would show -- the two sides could still
#     agree on everything else) and is reported by name rather than folded
#     into the aggregate.
# (c) DARWIN: this whole section reads and writes only `.c` text, so it needs
#     no working section reader on any platform. It is not a SKIP naming a
#     limitation; it is the same instrument on both boxes.
# (d) VALIDATION: a scratch plant of one line of encoding-conditional text
#     into the shared engine body (`src/gen/emit_vm.c`, immediately before the
#     `_accept:` label -- outside every named region above) was built in a
#     throwaway `git archive` tree and confirmed to turn this section red on
#     every VM-selected witness while leaving CHK3, DD12a(ii) and the K49
#     check untouched; see docs/dev/lanes/encchk_report.md for the transcript.
# ---------------------------------------------------------------------------
# [VLOOKBEHIND] (vlookbehind.md §5.6) REGION (1) COMES FROM THE SEAM: the
# reader tests/codegen/enc_entry_list.c, linked against the compiler's own
# libpcrec.a, prints every backend's entry rows and the symbols each row's
# emission defines. DD12a(i)'s head matcher, its twin list, its counter keys,
# rule (b)'s one-sided keys and rule (a)'s floor are derived from that table
# below; the hand lists whose drift this file records three times are gone.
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
python3 - "$PCREC" "$ROOT_DIR" "$WORKDIR/blocks.tsv" "$ENC_MAX_BLOCKS" "$WORKDIR/entries.tsv" > "$WORKDIR/dd12ai.out" 2>"$WORKDIR/dd12ai.err" <<'PY'
import sys, os, re, subprocess, base64, tempfile, shutil, difflib

pcrec, root, blocks_tsv, max_blocks = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])

# [VLOOKBEHIND] THE SEAM'S ENTRY TABLE (enc_entry_list.c): one row per
# (backend, entry), `backend id inline|outline stands-for boundary syms...`.
ROWS = []
for ln in open(sys.argv[5]):
    f = ln.rstrip('\n').split('\t')
    ROWS.append({'backend': f[0], 'id': f[1], 'inline': f[2] == 'inline',
                 'stands': f[3], 'syms': f[5].split()})
if not ROWS:
    print("EXTRACT-FAIL the seam reader's table is empty")
    sys.exit(2)
# The counter KEY is the entry a row STANDS FOR ([r3-1106 FIXIND-1]: byte's
# UCP caseless compare is a substitute for SPAN_CASELESS, so the two count as
# one key), NAMED by the symbol every row of the key defines.
_bykey = {}
for r in ROWS:
    _bykey.setdefault(r['stands'], []).append(set(r['syms']))
KEYNAME = {}
for k, sets in _bykey.items():
    common = set.intersection(*sets)
    # A key none of whose rows names a symbol is a seam reader that lost
    # one: it keeps a key of its own (its hex id), and rule (a)'s floor below
    # reports the row as never reached, by name.
    KEYNAME[k] = sorted(common or set.union(*sets) or {k})[0]
ENTRY_KEYS = sorted(set(KEYNAME.values()))
# KEYED BY (backend, symbol) (review r4 F16): a symbol is excised from a
# backend's artifact only when THAT backend's rows define it. One map across
# both backends let a byte artifact's region pass under a symbol only the
# utf8 rows still listed: deleting byte's side-table symbol from the seam
# (enc.c's `enc_row_side_table` arm) stayed green, the check reading the
# table it polices through the other backend's half.
SYM2KEY = {}
for r in ROWS:
    for sym in r['syms']:
        if SYM2KEY.setdefault((r['backend'], sym), KEYNAME[r['stands']]) != KEYNAME[r['stands']]:
            print("EXTRACT-FAIL symbol %s is defined under two keys in backend %s"
                  % (sym, r['backend']))
            sys.exit(2)
# Rule (b)'s one-sided presence: a key only ONE backend's rows carry.
_backends_of = {}
for r in ROWS:
    _backends_of.setdefault(KEYNAME[r['stands']], set()).add(r['backend'])
ONE_SIDED = {k for k, b in _backends_of.items() if len(b) == 1}
for k in ('next_pos', 'valid_upto'):
    if k not in ENTRY_KEYS:
        print("EXTRACT-FAIL the seam reader lists no %s entry" % k)
        sys.exit(2)

# [M5.0 stage 4] `span_match_caseless`'s UTF-8 body needs two private
# helpers and a table beside it (decode a character, fold it through the
# generated pair map). They are the SAME encoding-owned region as the
# entry they implement -- they exist only in that backend's own text --
# so they are excised under its counter rather than getting one of their
# own, which would give the vacuity guard below a row the `byte` backend
# can never satisfy. The table is matched by its own line because its
# initializer's brace is deliberately on the following line (see
# `src/enc/enc_utf8.c`), which is what lets one brace-matching walk
# serve a function body and an array initializer alike.
# [VAR lane, 2026-09-23] `int` JOINS THE RETURN-TYPE ALTERNATION and
# `var_valid` the name one: module `vars`' value-validity entry is an
# encoding-owned residual exactly as the four above are — it exists in
# `entries_utf8[]` and NOT in `entries_byte[]`, which is the sharpest possible
# form of "encoding-owned" — so it must be excised on the utf8 side or every
# var-bearing pair would differ by a whole function. It returns `int`, which
# no entry before it did, and a return type absent from this alternation is a
# region this walk silently does not see.
# [CLS-TREE] S4 `static inline size_t` and `decode` JOIN: the caseless
# compare's private decoder became the utf8 backend's own `$_decode` entry
# (`static inline`, emitted ahead of the program, required by the caseless
# compare), and `entries_byte[]` carries no row for it -- encoding-owned in
# the same sharpest sense as `var_valid`. (`span_ci_decode`, the pre-S4
# alias, went with the derivation below: every pair is re-emitted by the
# current compiler, so no pre-S4 artifact reaches this walk.)
# [LOSS-REVIEW] candidate 1 (abi 76): the span compares and the back-step are
# `static inline` definitions ahead of the VM body now, hence the
# `static inline ptrdiff_t` head; their regions are excised as before.
# THE THREE NOTES ABOVE ARE THE HAND LIST'S HISTORY, and the reason it is
# gone. [VLOOKBEHIND] DERIVED (§5.6 item 3): a column-0 line whose declarator is
# `rx_<sym>` or `rx__<sym>` followed by `(` or `[`, after ANY return-type
# tokens (`unsigned char` included: the old alternation's excision hole).
SIG_RE = {b: re.compile(r'^(?:[A-Za-z_]\w*[ \t*]+)+rx_(_?)(%s)\s*[\(\[]'
                         % '|'.join(sorted((re.escape(sym) for bb, sym in SYM2KEY if bb == b),
                                           key=len, reverse=True)))
          for b in sorted({r['backend'] for r in ROWS})}
for _b in ('byte', 'utf8'):
    if _b not in SIG_RE:
        print("EXTRACT-FAIL the seam reader lists no %s rows" % _b)
        sys.exit(2)
# [FINDALL-NEXT] I1's residual TWINS: an out-of-line entry's body is the
# static `rx__<name>` (counted under the entry's key, with the guarded
# attribute and `static` lines above it), and the exported `rx_<name>` is a
# one-line forwarder, encoding-free text present where the entry is, counted
# under `forwarder`.
TWINNED = {b: frozenset(sym for r in ROWS if r['backend'] == b and not r['inline']
                        for sym in r['syms']) for b in SIG_RE}
TWIN_PREAMBLE = ('static', '#endif', '__attribute__((noclone))',
                 '#if __has_attribute(noclone)', '# define __has_attribute(x) 0',
                 '#ifndef __has_attribute')
# [FINDALL-NEXT] the iterator's bind check `rx__bind_checks` IS the K50
# caller-position prologue run once per iterator, so it exists exactly where
# that prologue has text (the backend's start guard): its definition and its
# one call block in `rx__enter` are excised and counted together.
BIND_DEF_RE = re.compile(r'^static int rx__bind_checks\(')
BIND_CALL_RE = re.compile(r'^\s*int r = rx__bind_checks\(')
ENC_RE = re.compile(r'^(\s*\.encoding = )\d+(,\s*)$')
# [iterpin, 2026-10-23] iterfix2's EMIT-1 ("no split without a prologue"): the
# search body lives in `rx_search` / `rx_search_run` on a byte artifact (no
# prologue, no split) and in `rx__find` on a utf8 one, whose `rx_search` /
# `rx_search_run` is then a thin WRAPPER (K50 start guard + `return
# rx__find(...)`). The wrapper is the encoding-owned prologue (the same K50
# guard text the regions above excise, here with its function shell), so it is
# excised and COUNTED under `search_split`; the body's own definition head is
# renamed to one canonical name on both sides so the hot loop beneath it is
# compared TEXT FOR TEXT. Nothing inside a body is excused: only the function
# shell, the bounds line the split moves into the wrapper, and the call name.
SEARCH_HEAD_RE = re.compile(r'^(?:static\s+)?(?:inline\s+)?(?:__attribute__\(\(\w+\)\)\s+)*int\s+(?:rx_search|rx_search_run|rx__search|rx__search_run|rx__find)\(')
SEARCH_CALL_RE = re.compile(r'^(\s*r = )(?:rx_search|rx_search_run|rx__search|rx__search_run|rx__find)\(')
SEARCH_BOUNDS_RE = re.compile(r'^    if \(search_from > subject_length\) return 0;$')
# [enctriage, 2026-09-25] TWO emitted forms of the loop's own end guard, not
# one. [OPT-ANCHOR-VM] (2026-09-22) bounds an anchored VM's retry loop by
# `attempt_max` instead of `subject_length` (emit_vm.c's `attempt_position >=
# %s`), and the one-literal anchor stopped matching on every such artifact:
# the K49 advance was left IN the compared text, where its utf8 skip loop read
# as an encoding conditional in the hot path (`\A(cat|dog)`, `\Gcat\Kdog`).
GUARD_RE = re.compile(r'^\s*if \(attempt_position >= (?:subject_length|attempt_max)\) return 0;$')
# [K50] the caller-startpos guard's two emitted texts, both MARKER-DELIMITED,
# which is what lets them be excised the way the residual entries are rather
# than excused as a diff. K52's repair direction names exactly this mechanism
# ("marker-delimited source regions ... normalized on both sides with the
# normalization COUNTED"). The guard is the CALLER half of K50 and is
# encoding-owned by the same argument that owns `advance`: its text comes from
# `PcrecEnc.start_guard` and the byte backend supplies none.
K50_GUARD_OPEN = "[K50] A caller's start position must be a CHARACTER BOUNDARY"
K50_GUARD_END = 'return PCREC_ERR_STARTPOS;'
# [K50] site 2: ENG_ATTEMPT's own boundary `continue`, the ENGINE half's second
# mechanism. Also marker-delimited, also encoding-owned (its text is the same
# `PcrecEnc.start_guard` the entry guard splices), so it is excised and counted
# beside the entry guard rather than left for the diff classifier to argue about.
K50_CONT_OPEN = '[K50] A match may begin only at a character'
K50_CONT_END = ')) continue;'
# [enctriage, 2026-09-25] THE CODE LINE ALONE IS THE ANCHOR TOO. [EMIT-VERB]
# (2026-09-19) classed the marker comment above NONESSENTIAL, so a default
# (`-fno-comments`) artifact carries the guard's `continue` WITHOUT it: the
# region was never excised (`startpos_attempt=0` across the whole run) and the
# `continue` itself was compared as a hot-path encoding conditional (`\A`).
# A marker that lives in a comment is a marker the verbosity axis can delete;
# the statement's own shape (emit_dfa.c's ENG_ATTEMPT guard) cannot be.
K50_CONT_RE = re.compile(r'^\s*if \(start > search_from && !\(.*\)\) continue;$')
K50_STAMP_RE = re.compile(r'^(#define RX_STARTPOS_GUARD ")(?:guarded|permissive)(")$')
# [UTF-VALID] the subject check's contract stamp: "inert" under byte (no
# ill-formed strings exist), "off"/"whole" under utf8 -- chosen per encoding
# from the backend's table, declared in the artifact, normalized and counted
# like the startpos-guard stamp above. `rx_valid_upto` itself joins SIG_RE:
# its body is the backend's own text (byte `return n;`), and like `next_pos`
# it is UNCONDITIONAL, so (a) holds it to exactly one per side.
UTFCHK_STAMP_RE = re.compile(r'^(#define RX_UTF_CHECK ")(?:inert|off|whole)(")$')
# [K73] THE OFFSET-0 START RULE (`pcrec_emit_start_zero`, emit_dfa.c): one
# line per caller-facing body of a NULLABLE pattern, its predicate the same
# `PcrecEnc.start_guard` text the two regions above splice, so encoding-owned
# by their argument. Anchored on the STATEMENT's own shape — three spellings,
# one per action — for the enctriage reason above: its marker comment is
# NONESSENTIAL and absent from a default artifact. Under `-fcomments` the
# marker opens a region that ends at that same statement.
# [FINDALL-NEXT] `ctx.pos`: the VM iterator's retry `rx__retry` writes the
# rule over its own local `rx_ctx`.
K73_ZERO_RE = re.compile(r'^\s*if \((search_from|start|attempt_position|ctx->pos|ctx\.pos) == 0 && '
                         r'!\(.*\)\) (do \1\+\+; while \(!\(.*\)\);|return -1;|continue;)$')
K73_ZERO_OPEN = '[K73] Offset 0 is a match start only if it is a character'

# [enctriage, 2026-09-25] TWO ENCODING-KEYED SELECTIONS [OPTLOOP.1.impl]
# landed on 2026-09-22 while this instrument still compared ZERO pairs, and
# both are named regions here for the reason `startpos_guard` is: their text
# is chosen per encoding BY DESIGN, at compile time, and the artifact DECLARES
# the choice in its own stamp. Neither is a run-time encoding test — there is
# no `if (encoding ...)` in either artifact — which is what DD-12 (7) forbids.
#
# (i) [OPT-ENDWIN]'s start-window clamp. `pcrec_end_window` DECLINES under any
# encoding with non-boundary positions (`PcrecEnc.start_cls != NULL`): the
# clamp computes a byte offset, and a mid-character start is a wrong answer
# (K49/K50). So a `b\z` byte artifact carries two lines its utf8 twin does not,
# and `<PREFIX>_END_WINDOW` reads a number on one side and "none" on the other.
# Excised and COUNTED, the stamp normalized — and held to the stamp in BOTH
# directions per side (a clamp with a "none" stamp, or a window with no clamp,
# is a finding), and the asymmetry admitted in ONE direction only: byte
# clamps, utf8 declines. A utf8 window its byte twin lacks is not the decline
# this region names, and fails.
ENDWIN_IF_RE = re.compile(r'^\s*if \(subject_length > \d+ULL && search_from < subject_length - \d+ULL\)$')
ENDWIN_SET_RE = re.compile(r'^\s*search_from = subject_length - \d+ULL;$')
ENDWIN_STAMP_RE = re.compile(r'^(#define RX_END_WINDOW ")(?:none|\d+)(")$')
#
# (ii) [OPT-FREQPICK]'s scan-member pick. `pcrec_req_byte` reads its
# byte-frequency prior only under `byte` (the shipped table is keyed to that
# encoding — then src/opt/reqbyte.c's header, src/core/findings.c's since [FINDINGS] B1) and takes the leftmost run position
# elsewhere, so `abc\z` scans for `b` at offset 1 under byte and `a` at offset
# 0 under utf8. WHICH MEMBER is scanned is therefore normalized, and NOTHING
# ELSE about the pre-check: the scanned byte (`memchr(..., B, ...)` in the run
# block, the `<PREFIX>_REQ_BYTE` stamp) and the member's offset (`K` in the
# block's scan start and in the candidate it implies, the `@K` of
# `<PREFIX>_REQ_RUN`) — while the RUN itself (its hex bytes, its length, the
# loop around it) is still compared token for token. Since [OPT-LITSCAN] S1
# step 6 the run check is a file-scope `rx_reqrun`/`rx_reqrun_whole` block
# (the offset-skip block's own emitter), and only lines INSIDE those blocks
# are normalized, never an `rx_ofsskip` block's identically-shaped scan. The
# block's offset-0 SPECIALIZATION, which omits a `+ 0`/`- 0`, is rewritten to
# the general form's text first (an identity), counted separately, and only
# where the side's own stamp says the offset is 0. Every normalization is
# COUNTED, and each side is held to its stamp: the scanned byte must be the
# run's member at the stamped offset and equal the stamped REQ_BYTE.
#
# WHY NOT LEAVE THE INTEGERS TO THE DATA BAR: that bar is [K50]'s
# gate-refinement class, and every pair it admits must carry a manifest row
# and be NULLABLE (the manifest's own membership rule). The FREQPICK pairs
# (`abc$`, `\Aabc`, `\Kab`, `(?:\Gab)+` ...) are none of those — they were
# 22 un-manifested "gate" pairs on the first run after the re-anchoring, a
# population with no gate in it.
# [enctriage, 2026-09-25] `var_valid`'s CALL SITES belong to it too. The
# entry exists only in `entries_utf8[]`, and `emit_vm.c` writes its per-call
# well-formedness refusal only where the backend HAS the entry
# (`pcrec_enc_has_entry(..., PCREC_ENCE_VAR_VALID)` — a backend question, not
# an encoding test). The definition was excised from the start; the two-line
# call was not, so this file's own `^${v}$` witness has diverged in the strict
# bucket since the day it was added.
VARVALID_CALL_RE = re.compile(r'^\s*if \(!rx__?var_valid\(run->var_value\[\d+\], run->var_length\[\d+\]\)\)$')
VARVALID_RET_RE = re.compile(r'^\s*return PCREC_ERR_UNSET_VAR;$')
# [R4e'.0b] the run pre-check FUNCTION is two definitions since the routing
# (D155 item 6): the loop under `rx_reqrun__body`, then the one-call selector
# `rx_reqrun`; both are the block (excised together, read together).
REQRUN_FN_RE = re.compile(r'^static inline size_t rx_reqrun(?:_whole)?(?:__body)?\(')
REQRUN0_MEMCHR_RE = re.compile(r'^(\s*const void \*q = memchr\(subject \+ pos), (\d+), n - pos\);$')
REQRUNK_MEMCHR_RE = re.compile(r'^(\s*const void \*q = memchr\(subject \+ pos) \+ \d+, (\d+), n - pos - \d+\);$')
REQRUN0_CAND_RE = re.compile(r'^(\s*cand = \(size_t\)\(\(const unsigned char \*\)q - subject\));$')
REQRUNK_CAND_RE = re.compile(r'^(\s*cand = \(size_t\)\(\(const unsigned char \*\)q - subject\)) - \d+;$')
# the pair arm's two streams (kit ofsskip.c ofs_pair_text): a frontier's raise to `pos + K`, and
# each stream's byte in its hit test and its bounded memchr
PAIR_GUARD_RE = re.compile(r'^(\s*if \(h[ab] < pos)(?: \+ \d+)?\) (h[ab] = pos)(?: \+ \d+)?;$')
PAIR_TEST_RE = re.compile(r'^(\s*if \((?:e == h[ab] \|\| )?subject\[h[ab]\] == )\d+(\) break;)$')
PAIR_MEMCHR_RE = re.compile(r'^(\s*const void \*q = memchr\(subject \+ h[ab]), \d+, (e - h[ab]\);)$')
PAIR_BACKOFF_RE = re.compile(r'^\s*cand -= \d+;$')
REQBYTE_STAMP_RE = re.compile(r'^(#define RX_REQ_BYTE ")\d+(")$')
# R-38 K38-2 (lane k382m): the `@K` is OPTIONAL. `<PREFIX>_REQ_RUN` carries an `@` only where a search
# reads a run position (match_api.md §6.3.7¶7's table), and the pre-check's row follows REQ_WHY, which (iii)
# below already lets differ by encoding and holds to its stamp: `fra(n|m)k|frost` is byte "emitted" (`@0`)
# and utf8 "dominated" (no `@`). The hex and the mask are still compared.
# [RUN-POS-SET] stage 3: a position may be a bracketed hex class (`[30-39]`,
# tuning.md §2.28¶7); the run body is still compared, only the `@K` is normalized.
REQRUN_STAMP_RE = re.compile(r'^(#define RX_REQ_RUN "(?:[0-9a-f]{2}|\[[0-9a-f-]+\])+)(?:@\d+)?((?:/[0-9a-f]+)?")$')
REQBYTE_STAMP_VAL_RE = re.compile(r'^#define RX_REQ_BYTE "([^"]*)"$', re.M)
REQRUN_MEMCHR_VAL_RE = re.compile(r'memchr\(subject \+ (?:pos(?: \+ \d+)?|h[ab]), (\d+),')
REQRUN_FN_BODY_RE = re.compile(r'^static inline size_t rx_reqrun(?:_whole)?(?:__body)?\(.*?^}$', re.M | re.S)
REQCHK_MEMCHR_VAL_RE = re.compile(r'!memchr\(subject \+ search_from, (\d+),')
#
# (iii) [OPT-PRECHECK-ADMIT]'s G1 DOMINANCE rule (`req_byte_dominated_by`,
# emit_dfa.c): a single-byte pre-check is declined as "dominated" when the
# candidate-start scan already runs on a byte at least as rare — and that
# comparison reads the same `byte`-keyed prior, so under utf8 only IDENTITY
# dominates. `(?m)^a` under byte scans for `\n` and declines the `a` pre-check;
# under utf8 it keeps it. The three-line pre-check is excised and COUNTED, the
# `<PREFIX>_REQ_WHY` stamp normalized, and each side held to its stamp (a
# pre-check — single-byte or run — is present iff the stamp reads "emitted");
# the verdicts may differ in TWO directions since [FINDINGS] B1 ([silentred],
# 2026-09-30): byte "dominated"/utf8 "emitted" (the byte prior finds a pick no
# commoner than the prefilter's byte) and byte "emitted"/utf8 "dominated" (under
# utf8's NONE prior the pick is the rightmost run member and only IDENTITY
# elides — `frank|fred` picks `r`, which is the prefilter's own byte). The
# second is held to that identity; when the verdicts differ the run block's
# `rx_reqrun` definition and call are excised from both sides (`req_run_asym`).
REQCHK_IF_RE = re.compile(r'^\s*if \(subject_length <= search_from \|\|$')
REQCHK_MEMCHR_RE = re.compile(r'^\s*!memchr\(subject \+ search_from, \d+, subject_length - search_from\)\)$')
REQCHK_RET_RE = re.compile(r'^\s*return 0;$')
REQWHY_STAMP_RE = re.compile(r'^(#define RX_REQ_WHY ")(?:emitted|none|one-attempt|dominated|untestable)(")$')
MEMFN_LIBC_RE = re.compile(r'^#define RX_MEMFN_LIBC "[^"]*"$')
REQWHY_STAMP_VAL_RE = re.compile(r'^#define RX_REQ_WHY "([^"]*)"$', re.M)
# [silentred] `<PREFIX>_FINDINGS` ([FINDINGS] B1, abi 40) and its `rx_info.findings`
# mirror: the byte-rate prior is BYTE-KEYED by design (findings design §6), so
# the stamp reads `byte-rate=default:<digest>` under -e byte and
# `byte-rate=none` under -e utf8 — an encoding-keyed STAMP VALUE, not a hot-path
# conditional. It is the same shape as REQ_WHY/END_WINDOW: excised to `N` on
# both lines, counted, floored, and held to its own coherence below.
FINDINGS_STAMP_RE = re.compile(r'^(#define RX_FINDINGS ")[^"]*(")$')
FINDINGS_INIT_RE = re.compile(r'^(\s*\.findings = ")[^"]*(",)$')
FINDINGS_STAMP_VAL_RE = re.compile(r'^#define RX_FINDINGS "([^"]*)"$', re.M)
#
# (iv) [silentred] THE PRIOR-KEYED PREFILTER FORM. The same byte-keyed prior
# also drives WHICH candidate-start prefilter form a DFA artifact takes: under
# byte the run-pinned row pair ([OPT-LITSCAN] S1) or a rarest-byte `memchr`
# wins; under utf8 the prior is NONE, so `foo` falls through to the offset-set
# form (`run-pinned` "0*,1,2" vs `offset-set` "0,1*"). That is a SELECTION the
# artifact declares in its own `<PREFIX>_DFA_PREFILTER` /
# `_DFA_PREFILTER_OFFSETS` stamps, exactly the tier-two standard the K50 FORM
# sub-class holds (a moved form is admitted only when announced). It is NOT a
# K50 gate pair (those are nullable and manifested); it is its own counted,
# floored bucket, and a pair belongs to it only when (1) its pattern is not a
# manifest row, (2) the ONLY moved form stamps are those two, (3) the byte side
# reads a prior-driven form (`run-pinned*` / `memchr*`), the utf8 side an
# `offset-set*` form, and (4) the two sides' FINDINGS stamps say the prior is
# what differs (a real table under byte, `none` under utf8).
# [OPT-LITSCAN] S4 C3 (abi 59) adds the REVERSE direction: a caseless or
# one-bit hull position joins a run (`(frank)|fred`'s run is `fr[ae]`), the
# model's offset set no longer tests the whole run, and the run rows' identity
# clause (scan = the pin's picked member) then holds under utf8's NONE
# (rightmost, `r` at 1 = the model's scan) and fails under byte's argmin (`f`
# at 0): byte `offset-set*`, utf8 `run-pinned*`. Same selection, same prior,
# same stamps; (3) admits either orientation. Checked BEFORE the data-only bar,
# since such a pair can differ only in data once the run block is excised.
PF_BYTE_RE = re.compile(r'^(?:run-pinned|memchr)(?:-bounded)?$')
PF_UTF8_RE = re.compile(r'^offset-set(?:-bounded)?$')
PRIOR_FORM_STAMPS = ('DFA_PREFILTER', 'DFA_PREFILTER_OFFSETS')
RUNPIN_RE = re.compile(r'^run-pinned(?:-bounded)?$')
START_BYTE_RE = re.compile(r'^(?:memchr|byte-class|first-memchr|first-class)(?:-bounded)?$|^none$')

def prior_form(tb, tu, moved):
    if not moved or any(k not in PRIOR_FORM_STAMPS for k in moved):
        return False
    a, b = form_stamps(tb), form_stamps(tu)
    fb, fu = FINDINGS_STAMP_VAL_RE.search(tb), FINDINGS_STAMP_VAL_RE.search(tu)
    if not fb or not fu or fb.group(1) == 'byte-rate=none' or fu.group(1) != 'byte-rate=none':
        return False
    pb = (a.get('DFA_PREFILTER') or '').strip('"')
    pu = (b.get('DFA_PREFILTER') or '').strip('"')
    # [REQ-HANDOFF-L1] (abi 75) THE RE-ENTRY'S K ADMISSION reads the same
    # prior (the landmark's hit rate against the displaced start-byte row's
    # mass), so `handoff` on one side and a start-byte form on the other is
    # the same declared, prior-keyed selection, in either orientation.
    if (pb == 'handoff') != (pu == 'handoff') and START_BYTE_RE.match(pu if pb == 'handoff' else pb):
        return True
    # [RUN-POS-SET] stage 3 (abi 106): a set position extends the run past
    # the offset set (`(?:foo|fob|fox)` -> `666f[626f78]`), so BOTH sides
    # take the run-pinned row pair and the same prior moves only the PINNED
    # member, which `_DFA_PREFILTER_OFFSETS`' `*` (and REQ_RUN's `@`)
    # declares: byte argmin `0*,1` (`f`), utf8 NONE rightmost exact `0,1*`
    # (`o`). Admitted only when the form itself is the same run-pinned row
    # and nothing but the offsets' pin moved.
    if (RUNPIN_RE.match(pb) and pb == pu and moved == ['DFA_PREFILTER_OFFSETS']
            and (a.get('DFA_PREFILTER_OFFSETS') or '').replace('*', '')
                == (b.get('DFA_PREFILTER_OFFSETS') or '').replace('*', '')):
        return True
    return bool((PF_BYTE_RE.match(pb) and PF_UTF8_RE.match(pu)) or
                (PF_UTF8_RE.match(pb) and RUNPIN_RE.match(pu)))
# [u3k191b R-1] THE FOURTH prior_form SHAPE, the RUN-PICK POSITION. The same
# byte-only default prior also breaks the tie in the run decision
# (findings.md section 2 para 7, section 4 PICK): byte takes the least-mass
# member (`(?:cat|bat)s`: `[bc]` at 0), utf8 has no rates and takes the
# rightmost exact position (3). The run's bytes and mask are the same on both
# sides; ONLY REQ_RUN's `@` moves, every form stamp is equal (a `cover` scan),
# and the byte side carries the kit's ofsskip body for the picked pair. The
# admission READS THE STAMPS (byte `byte-rate=default:...`, utf8
# `byte-rate=none`, same form stamps, the run differing only at `@`), never a
# pattern list; it is COUNTED (PRIORRUNPOS) and FLOORED (PRIORRUNPOS_FLOOR).
# Witnesses: `(?:cat|bat)s` and `(?:cat|bat)(?<=[cb]at|a{1,3}t)s`.
def prior_runpos(tb, tu):
    fb, fu = FINDINGS_STAMP_VAL_RE.search(tb), FINDINGS_STAMP_VAL_RE.search(tu)
    if not fb or not fu or not fb.group(1).startswith('byte-rate=default:') or fu.group(1) != 'byte-rate=none':
        return False
    a, b = form_stamps(tb), form_stamps(tu)
    if a != b or (a.get('DFA_SCAN') or '').strip('"') != 'cover':
        return False
    rb, ru = REQRUN_STAMP_VAL_RE.search(tb), REQRUN_STAMP_VAL_RE.search(tu)
    if not rb or not ru or '@' not in rb.group(1) or '@' not in ru.group(1):
        return False
    hb, _, mb = rb.group(1).partition('/')
    hu, _, mu = ru.group(1).partition('/')
    (xb, kb), (xu, ku) = hb.split('@'), hu.split('@')
    return xb == xu and mb == mu and kb != ku and '_ofsskip__body(' in tb
REQRUN_BLOCK_RE = re.compile(r'^\s*if \(rx_reqrun(?:_whole)?\(subject, subject_length, search_from\) >= subject_length\) return 0;$', re.M)
#
# (v) [K82] (B) THE HANDOFF (abi 61, docs/design/literal_scan/litscan_k82h.md §4.2b): the run
# pre-check's candidate is KEPT and the body's scan begins `K` bytes before
# it, K the window's maximum BYTE offset from the attempt start. K differs by
# encoding by design (`(?i)stra\u00dfe` is 2 under utf8, where `(?i)s` matches
# U+017F) and the round-up to a character start exists only under utf8, so
# the handoff is an ENCODING-OWNED REGION: its block (`if (handoff_position -
# search_from > K) { ... } else handoff_position = search_from;`) is excised
# from BOTH sides as `/* [K82-handoff] handoff block excised for comparison
# */`, anchored on its opening and closing lines and at most
# HANDOFF_MAX_LINES long (an over-broad excision cannot hide the rest of the
# function: S477); the kept-candidate gate is rewritten to the discard gate's
# own text and the one start site's `handoff_position` to `search_from`, so
# the rest of the function compares token for token; `<PREFIX>_REQ_HANDOFF`
# is normalized to `N`. Each side is held to its own stamp (a handoff gate
# iff the stamp is not "none"), and the two sides' PRESENCE must match unless
# `REQ_WHY` or `REQ_RUN` differs by encoding. The both-sides population is
# counted and FLOORED (K35).
HANDOFF_DECL_RE = re.compile(r'^(\s*)size_t handoff_position = rx_reqrun\(subject, subject_length, (?:search_from|\(search_from >= \d+ \? search_from - \d+ : 0\))\);$')
# span_arms L3 (abi 110) THE SIGNED MOVE, K < 0 (B = -K; emit_dfa.c
# `emit_req_move_open`): the gate searches from `max(0, search_from - B)` (the
# alternative in HANDOFF_DECL_RE above), then the END CLAMP `if (subject_length
# - handoff_position < B) return 0;` and the move block `if (handoff_position >=
# search_from || search_from - handoff_position < B) { ... } else
# handoff_position = search_from;`. B is a byte count (the lookbehind's declared
# length times the encoding's widest character) and the block carries the utf8
# round-up, so both are the same ENCODING-OWNED REGION as K82's block: the
# clamp is excised with the gate, the block like HANDOFF_OPEN_RE's.
HANDOFF_NEG_CLAMP_RE = re.compile(r'^\s*if \(subject_length - handoff_position < \d+\) return 0;$')
HANDOFF_NEG_OPEN_RE = re.compile(r'^\s*if \(handoff_position >= search_from \|\| search_from - handoff_position < \d+\) \{$')
# [REQ-HANDOFF-L1] (abi 75) THE LANDMARK MAY BE ONE BYTE: its gate keeps its
# position through the kit's ASSIGN text (one statement-expression line, then
# the miss test, `return 0;` and its close). The same on both sides, it is
# kept as written; it counts as the side's handoff gate and pre-check. The
# re-entry's two encoding-owned pieces are excised like the entry's block:
# the kept hit (`size_t landmark_position = handoff_position;`) and the
# restart block's MOVE (`if (landmark_position - scan_position > K) { ... }`,
# K and the utf8 round-up), at most HANDOFF_MAX_LINES long.
HANDOFF_BYTE_DECL_RE = re.compile(r'^\s*(size_t handoff_position|landmark_position) = \(\{ .*\}\);$')
HANDOFF_BYTE_MISS_RE = re.compile(r'^\s*if \((handoff|landmark)_position == \(subject_length\)\) \{$')
REENTRY_KEEP_RE = re.compile(r'^\s*size_t landmark_position = handoff_position;$')
REENTRY_OPEN_RE = re.compile(r'^(\s*)if \(landmark_position - scan_position > \d+\) \{$')
HANDOFF_RET_RE = re.compile(r'^\s*if \(handoff_position >= subject_length\) return 0;$')
HANDOFF_OPEN_RE = re.compile(r'^\s*if \(handoff_position - search_from > \d+\) \{$')
HANDOFF_CLOSE_RE = re.compile(r'^\s*handoff_position = search_from;$')
HANDOFF_STAMP_RE = re.compile(r'^(#define RX_REQ_HANDOFF ")[^"]*(")$')
HANDOFF_STAMP_VAL_RE = re.compile(r'^#define RX_REQ_HANDOFF "([^"]*)"$', re.M)
HANDOFF_GATE_RE = re.compile(r'^\s*size_t handoff_position = (?:rx_reqrun\(subject, subject_length, (?:search_from|\(search_from >= \d+ \? search_from - \d+ : 0\))\)|\(\{ .*\}\));$', re.M)
HANDOFF_MAX_LINES = 8


def excise_handoff(text, counts):
    """(v)'s pre-pass: the handoff's gate rewritten to the discard gate, its
    block excised, its start site renamed and its stamp normalized."""
    lines = text.splitlines(keepends=True)
    out = []
    i, n = 0, len(lines)
    while i < n:
        ln = lines[i].rstrip('\n')
        md = HANDOFF_DECL_RE.match(ln)
        if md and i + 1 < n and HANDOFF_RET_RE.match(lines[i + 1].rstrip('\n')):
            out.append(md.group(1) + "if (rx_reqrun(subject, subject_length, search_from) >= subject_length) return 0;\n")
            counts['handoff_gate'] += 1
            i += 2
            if i < n and HANDOFF_NEG_CLAMP_RE.match(lines[i].rstrip('\n')):
                i += 1      # L3's end clamp (K < 0), part of the gate
            continue
        mb = HANDOFF_BYTE_DECL_RE.match(ln)
        if mb:
            # The one-byte gate searches for the PICKED byte, a byte-keyed
            # prior's choice, so its text is excised as the discard form's is
            # ([OPT-REQBYTE] below): the line and its miss test (`if (... ==
            # (subject_length)) {`, `return 0;`, `}`).
            j = i + 1
            if j < n and HANDOFF_BYTE_MISS_RE.match(lines[j].rstrip('\n')):
                j += 3
            elif j < n and HANDOFF_RET_RE.match(lines[j].rstrip('\n')):
                # R-15's ASSIGN rendering: the miss test is the one-line
                # `if (handoff_position >= subject_length) return 0;`.
                j += 1
            out.append("/* [REQ-HANDOFF-L1] one-byte gate excised for comparison */\n")
            if mb.group(1).startswith('size_t'):
                counts['handoff_gate'] += 1
                counts['req_check'] += 1
            i = j
            continue
        if REENTRY_KEEP_RE.match(ln):
            out.append("/* [REQ-HANDOFF-L1] kept hit excised for comparison */\n")
            i += 1
            continue
        mo = REENTRY_OPEN_RE.match(ln)
        if mo:
            j = i + 1
            while j < n and lines[j].rstrip('\n') != mo.group(1) + "}":
                j += 1
            if j - i + 1 > HANDOFF_MAX_LINES:
                counts['handoff_overlong'] += 1
            out.append("/* [REQ-HANDOFF-L1] re-entry move excised for comparison */\n")
            counts['reentry_block'] += 1
            i = j + 1
            continue
        if HANDOFF_NEG_CLAMP_RE.match(ln):
            # L3's end clamp after a one-byte gate (K < 0)
            out.append("/* [L3-handoff] end clamp excised for comparison */\n")
            i += 1
            continue
        if HANDOFF_OPEN_RE.match(ln) or HANDOFF_NEG_OPEN_RE.match(ln):
            j = i
            while j < n and not HANDOFF_CLOSE_RE.match(lines[j].rstrip('\n')):
                j += 1
            if j - i + 1 > HANDOFF_MAX_LINES:
                counts['handoff_overlong'] += 1
            out.append("/* [K82-handoff] handoff block excised for comparison */\n")
            counts['handoff_block'] += 1
            i = j + 1
            continue
        ms = HANDOFF_STAMP_RE.match(ln)
        if ms:
            out.append(ms.group(1) + "N" + ms.group(2) + "\n")
            counts['handoff_stamp'] += 1
            i += 1
            continue
        out.append(lines[i].replace('handoff_position', 'search_from'))
        i += 1
    return ''.join(out)
ENDWIN_STAMP_VAL_RE = re.compile(r'^#define RX_END_WINDOW "([^"]*)"$', re.M)
REQRUN_STAMP_VAL_RE = re.compile(r'^#define RX_REQ_RUN "([^"]*)"$', re.M)

# WIDENS_UNDER_UTF8: a pattern using an unescaped dot or a negated class is
# NOT covered by "the lowering is the identity below 0x7F" -- both mean "any
# code point [not in the set]", which lowers to a class spanning the WHOLE
# encoded space, not the ASCII-restricted one, so the compiled AUTOMATON
# genuinely differs in STATE COUNT and TABLE SHAPE from its byte twin even
# though the two answer identically on every ASCII subject (which is exactly
# what section 8.5 above already confirms for this same population). This
# was MEASURED, not assumed: the check's own first run against the real
# corpus found exactly ten diverging pairs, and every one of them was a
# dot- or negation-bearing pattern (`.*\z`, `[^c]{1,3}\z` and its siblings,
# `\G.` among them) whose class table grew from 2 classes to 14 and whose
# whole state machine grew with it (7 states -> 28 on one witness) -- not a
# stray conditional, a different (and correctly compiled) machine. Scoped
# from the PATTERN TEXT, independent of anything pcrec computes
# (`lookaround_classify.py`'s own rule): a pattern in this bucket is EXCLUDED
# from the strict text-identity claim below (§8.5's answer differential is
# the right instrument for it and already covers it) but COUNTED and
# FLOORED, never silently dropped.
# [K50] IS THE REMAINING DIFFERENCE *DATA*, OR IS IT CONTROL FLOW?
#
# After the three K50 excisions above, a strict-bucket pair can still differ,
# and on today's tree every such pair does. The cause is NOT the gate node — on
# a non-nullable ASCII pattern the DFA has the same number of states — it is
# the ALPHABET: `eqclasses` refines the byte-equivalence partition by the
# encoding's character-start set, so a utf8 machine has one more class (the
# continuation bytes) and every table's width, length and stride moves with it,
# as do the [ENG-FORM] LAYER-2 accessors that carry those numbers as constants.
#
# THAT IS A DATA CHANGE, AND DD12a(i)'s CLAIM IS ABOUT CONTROL FLOW — "no
# encoding CONDITIONAL reached the hot path" (DD-12 (7)). So the strict bar is
# not dropped for these pairs; it is REPLACED by a bar of the same kind:
#
#     with comments removed and every integer literal replaced by `N`, the two
#     sides must be EXACTLY EQUAL.
#
# That is a strong statement and a simple one. It admits precisely the class of
# difference an alphabet refinement can produce — table dimensions, strides,
# state numbers, class counts, and the legend prose that narrates them — and
# admits NOTHING else. An encoding conditional differs in TOKENS: an added
# `if`, a second loop shape, a call present on one side. None of those survives
# integer normalization, so none of them can be waved through here.
#
# THE RULE IS DELIBERATELY NOT "every differing LINE looks like data". That was
# this check's first form and it was too weak in one direction and too narrow
# in the other: it accepted any comment-shaped line while rejecting the LAYER-2
# accessors, whose bodies are generated arithmetic over the table geometry and
# are exactly as much "data" as the tables themselves. Normalizing the whole
# text and demanding EQUALITY needs no taxonomy of line shapes at all.
#
# COMMENTS ARE DROPPED RATHER THAN COMPARED, and that is a stated narrowing:
# the claim being defended is about emitted CODE, and the emitted prose
# narrates the numbers ("2 rows of 3", a legend row per class) so it moves with
# them by construction. A comment-only leak is not something this check
# promises to catch.
_INT_RE = re.compile(r'\d+')

def _strip_comments(text):
    out, i, n, incom = [], 0, len(text), False
    while i < n:
        if incom:
            j = text.find('*/', i)
            if j < 0:
                break
            incom = False
            i = j + 2
            continue
        j = text.find('/*', i)
        k = text.find('//', i)
        if j < 0 and k < 0:
            out.append(text[i:]); break
        if j >= 0 and (k < 0 or j < k):
            out.append(text[i:j]); incom = True; i = j + 2
        else:
            e = text.find('\n', k)
            if e < 0:
                out.append(text[i:k]); break
            out.append(text[i:k]); i = e
    joined = ''.join(out)
    return [ln for ln in (l.rstrip() for l in joined.splitlines()) if ln.strip()]

_DATA_RE = re.compile(r'^[\sN,]+$')

def _normalize(text):
    """Comments dropped, integers normalized, and CONSECUTIVE RUNS OF TABLE
    DATA collapsed to one marker.

    The collapse is the third narrowing and it is forced by the same mechanism
    as the other two: an extra byte-equivalence class widens every table, so a
    row that held four cells holds six and a table that spanned two lines spans
    three. Normalizing the integers alone leaves those lines differing in
    LENGTH and COUNT, which is the table's DIMENSIONS — the most data-like
    thing in the file. A run of lines containing nothing but normalized
    integers, commas and whitespace is table content by construction; no
    statement, declaration or control-flow line can take that shape."""
    out = []
    for ln in (_INT_RE.sub('N', l) for l in _strip_comments(text)):
        if _DATA_RE.match(ln):
            if out and out[-1] == '<TABLE-DATA>':
                continue
            out.append('<TABLE-DATA>')
        else:
            out.append(ln)
    return out

_STAMP_RE = re.compile(r'^#define RX_(DFA_[A-Z_]+|VM_[A-Z_]+)\s+(.*)$')

def form_stamps(text):
    """The artifact's own emitted-FORM stamps, as a dict."""
    d = {}
    for ln in text.splitlines():
        m = _STAMP_RE.match(ln.strip())
        if m:
            d[m.group(1)] = m.group(2)
    return d

def form_moved(tb, tu):
    """Did the two sides select DIFFERENT emitted forms, by their own stamps?

    Returns the sorted list of stamps that differ (empty when none do)."""
    a, b = form_stamps(tb), form_stamps(tu)
    return sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))

def comments_only(nb, nu):
    """True when the two sides are equal once COMMENTS are dropped — nothing
    else normalized, so table dimensions and cells still count as differences.

    [K50-NULLGATE] THIS IS THE MEMBERSHIP TEST, AND IT IS A CORRECTION.
    Membership used to be the raw `nb != nu`, which is true for very nearly
    every pair in the corpus for a reason that has NOTHING to do with the
    gate: the `next_pos` residual's own explanatory PROSE legitimately differs
    per encoding ("byte encoding: one byte is one character..." vs "utf8
    encoding: skip forward over continuation bytes..."), and comments were
    only dropped later, inside the CLASSIFICATION step. So a pair whose whole
    difference was that prose was admitted to a class named for the boundary
    gate and counted toward its floor.

    MEASURED at the [K50-NULLGATE] narrowing: of the 207 manifest rows, 97
    have no DFA table at all and 100 more have BYTE-IDENTICAL tables, so 197
    of 207 were in a "gate-refinement class" carrying no gate. The floor of
    200 was therefore asserting over a population that was 95% prose — K35's
    shape (a population nobody counted) inside an instrument written to
    escape it, which is why this is corrected rather than re-pinned.

    Excluding them WEAKENS NOTHING: the strict bar below is unchanged, and a
    pair that reaches equality by dropping comments has no token difference
    left for an encoding conditional to hide in."""
    return _strip_comments(nb) == _strip_comments(nu)

def diff_is_data_only(nb, nu):
    """True when the two sides are equal once comments are dropped and every
    integer literal is normalized — i.e. the whole difference is NUMERIC.

    Returns (ok, first_line_that_differs_beyond_numbers_or_None)."""
    a, b = _normalize(nb), _normalize(nu)
    if a == b:
        return True, None
    for d in difflib.unified_diff(a, b, lineterm=""):
        if d.startswith('---') or d.startswith('+++') or d.startswith('@@'):
            continue
        if d.startswith('+') or d.startswith('-'):
            return False, d[1:]
    return False, "(line counts differ)"

# [ntriage, 2026-09-08] `\D \S \W \H \V` (the negated shorthand escapes)
# and `\N` (any-char-except-newline) are NEGATED CLASSES BY MEANING, exactly
# the same shape as a literal `[^...]` or `.`; `\h`/`\v` (lowercase,
# POSITIVE horizontal/vertical whitespace) are NOT negated but MEASURED to
# widen anyway — pcrec's utf8 backend admits non-ASCII members for them
# where `\d`/`\s`/`\w` stay on this project's standing ASCII-only fold (no
# diff at all for those three; `\h+`/`\v+` byte 2 classes -> utf8 6/6). And
# `\p{...}`/`\P{...}` (module unicode-props, [M5.0] stage 3, unborn when
# this classifier was first written) are wide by CONTENT even when not
# negated, since a real property class's members are overwhelmingly
# non-ASCII code points that need a byte-equivalence class per UTF-8
# lead-byte range a byte-only machine never allocates (`\p{Pc}+` byte 2 ->
# utf8 13). ALL of these widen from INSIDE a class too (`[\D]+` byte 2 ->
# utf8 14; `[\h\d]+` byte 2 -> utf8 6), as does a POSIX negated class
# (`[[:^alpha:]]+` byte 2 -> utf8 15) — every number MEASURED directly
# (this file's own method), not assumed. Without this, every one of these
# constructs falls into the STRICT bucket and has to be excused one at a
# time through the [K50] gate-refinement machinery below, which is a claim
# about an unrelated mechanism (the caller-startpos boundary gate) being
# asked to carry a population that was never its own.
_WIDENING_ESCAPES = set('DSWHVNhv')

def widens_under_utf8(pat):
    i, n = 0, len(pat)
    in_class = False
    while i < n:
        c = pat[i]
        if c == '\\':
            nc = pat[i + 1] if i + 1 < n else ''
            if nc in ('p', 'P') and i + 2 < n and pat[i + 2] == '{':
                return True
            if nc in _WIDENING_ESCAPES:
                return True
            i += 2
            continue
        if not in_class:
            if c == '[':
                in_class = True
                if i + 1 < n and pat[i + 1] == '^':
                    return True
                i += 1
                continue
            if c == '.':
                return True
        else:
            if c == ':' and i + 1 < n and pat[i + 1] == '^':
                return True
            if c == ']':
                in_class = False
        i += 1
    return False

def pick_form(text):
    """'pair' when the stamped run pick sits on a cube position (C3's pair
    arm), 'exact' on a byte position, None with no run."""
    m = REQRUN_STAMP_VAL_RE.search(text)
    if not m or '@' not in m.group(1):
        return None
    st, _, mask = m.group(1).partition('/')
    k = int(st.split('@')[1])
    if mask and 2 * k + 2 <= len(mask) and int(mask[2 * k:2 * k + 2], 16) != 0xff:
        return 'pair'
    return 'exact'


# D172 S3 (job 600): THE COVER WINDOW SEARCH'S PICK. A `cover` artifact's
# search is the window family's find-then-verify statement
# (`scan_position = ({ ... })`), and the position it SEARCHES for is the run
# pick (`<PREFIX>_REQ_RUN`'s offset K and member, else `<PREFIX>_REQ_BYTE`),
# which reads the byte-keyed prior exactly as the run pre-check's pick does
# (`req_pick` above): byte takes the rarest member, utf8 (prior NONE) the
# rightmost. So when both sides are cover and their picks differ, the search
# clause alone is normalized on both sides -- the memchr form (`memchr(s + c
# [+ K], B, ...)` and its `- K` back-off) or the class form (`while (c [+ K]
# < n && !(s[c + K] == B || ...)) c++;`) -- counted (`cover_pick`), and each
# side is held to its own stamp below (`cover_pick_bad`): the bytes it
# searches are the stamped pick's, at the stamped offset. The verify that
# follows in the same statement is still compared token for token.
COVER_SCAN_RE = re.compile(r'^#define RX_DFA_SCAN "cover"$', re.M)
COVER_MEMCHR_RE = re.compile(
    r'\{ const void \*(rx_mf\d+)_q = \1_c(?: \+ (\d+))? < \1_n \? memchr\(\1_s \+ \1_c(?: \+ (\d+))?, (\d+), '
    r'\1_n - (?:\1_c|\(\1_c \+ (\d+)\))\) : 0; if \(!\1_q\) break; '
    r'\1_c = \(size_t\)\(\(const unsigned char \*\)\1_q - \1_s\)(?: - (\d+))?; \}')
# The PAIR leapfrog (kit ofsskip.c's ofs_pair_text through window.c's wf_b_pair), one line:
# the search position's bound check (`if (c [+ K] >= n) break;`), the two frontiers' raise to
# `c [+ K]`, the streams' bounded look-aheads (each byte in its hit test `s[h] == B` and its
# `memchr(s + h, B, e - h)`), the nearer hit, its bound check and the `c -= K` back-off. The
# segment is matched from its bound check to its back-off; the pick's K (every `c + K`, and
# the back-off) and the two bytes (the hit tests', which must equal the memchrs') are read
# from it, as the memchr form's.
COVER_PAIR_RE = re.compile(
    r'if \((rx_mf\d+)_c(?: \+ (\d+))? >= \1_n\) break; if \(\1_ha < .*?'
    r'\1_c = \1_ha < \1_hb \? \1_ha : \1_hb; if \(\1_c >= \1_n\) break; (?:\1_c -= (\d+); )?')
# B-fn: the find is the offset-skip function's call, `<pfx>_ofsskip(...)`, and its pick lives in
# the file-scope helper `<pfx>_ofsskip__body` (fn-pair's body, the same leapfrog in lines over
# `subject`/`pos`): the frontiers' raise `if (h < pos [+ K]) h = pos [+ K];`, the hit tests
# and memchrs carrying the two bytes, and `cand -= K;` (absent at K = 0).
COVER_FN_CALL_RE = re.compile(r'(rx_mf\d+)_c = \1_ofsskip\(')
COVER_FN_RAISE_RE = re.compile(r'^(\s*if \(h[ab] < pos)(?: \+ (\d+))?\) (h[ab] = pos)(?: \+ \d+)?;$')
COVER_CLASS_RE = re.compile(
    r'while \((rx_mf\d+)_c(?: \+ (\d+))? < \1_n && !\(\(((?:\1_s\[\1_c(?: \+ \d+)?\] == \d+(?: \|\| )?)+)\)\)\) \1_c\+\+;')


def cover_pick(text):
    """(normalized text, [(K, {bytes})] per search clause) for a cover artifact's find."""
    picks = []

    def m_memchr(m):
        ks = {int(x) for x in (m.group(2), m.group(3), m.group(5), m.group(6)) if x}
        picks.append((ks.pop() if len(ks) == 1 else (-1 if ks else 0), {int(m.group(4))}))
        return '{ /* cover pick K,B normalized */ }'

    def m_pair(m):
        seg, px = m.group(0), re.escape(m.group(1))
        ks = {int(x) for x in re.findall(px + r'_c \+ (\d+)', seg)}
        if m.group(3):
            ks.add(int(m.group(3)))
        tests = {int(x) for x in re.findall(px + r'_s\[' + px + r'_h[ab]\] == (\d+)', seg)}
        scans = {int(x) for x in re.findall(r'memchr\(' + px + r'_s \+ ' + px + r'_h[ab], (\d+),', seg)}
        k = ks.pop() if len(ks) == 1 else (-1 if ks else 0)
        picks.append((k if tests == scans else -1, tests | scans))
        return '{ /* cover pick K,B normalized */ }'

    def m_class(m):
        k = int(m.group(2) or 0)
        picks.append((k, {int(b) for b in re.findall(r'== (\d+)', m.group(3))}))
        return 'while (/* cover pick K,B normalized */) c++;'

    out = []
    fns = set()
    for line in text.splitlines(keepends=True):
        if line.startswith('    scan_position = ({ const unsigned char *rx_mf'):
            line = COVER_CLASS_RE.sub(m_class, COVER_MEMCHR_RE.sub(m_memchr, COVER_PAIR_RE.sub(m_pair, line)))
            fns |= {m.group(1) for m in COVER_FN_CALL_RE.finditer(line)}
        out.append(line)
    # B-fn: each called function's helper body, its pick read and normalized line by line
    lines, out, body, k, tests, scans = out, [], None, set(), set(), set()
    for line in lines:
        ln = line.rstrip('\n')
        if body is None:
            m = re.match(r'^static inline size_t (rx_mf\d+)_ofsskip__body\(', ln)
            if m and m.group(1) in fns:
                body, k, tests, scans = m.group(1), set(), set(), set()
            out.append(line)
            continue
        if ln == '}':
            picks.append((k.pop() if len(k) == 1 else -1, tests | scans) if tests == scans and tests
                         else (-1, tests | scans))
            body = None
            out.append(line)
            continue
        mr = COVER_FN_RAISE_RE.match(ln)
        mt = PAIR_TEST_RE.match(ln)
        mm = PAIR_MEMCHR_RE.match(ln)
        mb = PAIR_BACKOFF_RE.match(ln)
        if mr:
            k.add(int(mr.group(2) or 0))
            line = "%s + K) %s + K; /* cover pick K normalized */\n" % (mr.group(1), mr.group(3))
        elif mt:
            tests.add(int(re.search(r'== (\d+)\)', ln).group(1)))
            line = "%sB%s\n" % (mt.group(1), mt.group(2))
        elif mm:
            scans.add(int(re.search(r', (\d+), e - ', ln).group(1)))
            line = "%s, B, %s\n" % (mm.group(1), mm.group(2))
        elif mb:
            k.add(int(re.search(r'(\d+)', ln).group(1)))
            continue    # absent at K = 0, so dropped, not normalized
        out.append(line)
    return ''.join(out), picks


def run_positions(hx):
    """Each position of a `<PREFIX>_REQ_RUN` value as its byte set. A position
    is two hex digits, or a bracketed class `[cecf]` / `[30-39]` (match_api.md
    §6.3.7¶7a), so position k is NOT at characters 2k..2k+2."""
    poss = []
    for tok in re.findall(r'\[[^\]]*\]|[0-9a-f]{2}', hx):
        mem = set()
        for lo, hi in re.findall(r'([0-9a-f]{2})(?:-([0-9a-f]{2}))?', tok):
            mem |= set(range(int(lo, 16), int(hi or lo, 16) + 1))
        poss.append(mem)
    return poss


def cover_pick_stamped(text):
    """(K, {bytes}) the stamps declare: REQ_RUN's member (its cube if masked) at K, else REQ_BYTE."""
    m = REQRUN_STAMP_VAL_RE.search(text)
    if m and '@' in m.group(1):
        st, _, mask = m.group(1).partition('/')
        hx, k = st.split('@')
        k = int(k)
        members = run_positions(hx)[k]
        if not mask:    # a bracketed run never carries a mask
            return k, members
        member, km = min(members), int(mask[2 * k:2 * k + 2], 16)
        return k, {member & km, (member & km) | (~km & 0xff)}
    mb = REQBYTE_STAMP_VAL_RE.search(text)
    return None, ({int(mb.group(1))} if mb and mb.group(1).isdigit() else set())


C_TEXT_RE = re.compile(r'''"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|/\*.*?\*/''')


def brace_delta(line):
    """Block depth change of one C line. A brace inside a string, a char
    literal or a comment is pattern text (`a{` emits `memcmp(.., "a{", 2)`)."""
    code = C_TEXT_RE.sub('', line)
    return code.count('{') - code.count('}')


def excise(text, backend, label, drop_run=False):
    counts = dict.fromkeys(ENTRY_KEYS, 0)
    syms_seen = set()
    counts['_syms'] = syms_seen
    counts.update({'utf_check_stamp': 0, 'advance': 0,
              'encoding': 0, 'startpos_guard': 0, 'startpos_stamp': 0,
              'startpos_attempt': 0, 'end_window': 0, 'end_window_stamp': 0,
              'req_run_offset0': 0, 'req_check': 0, 'req_why_stamp': 0,
              'var_valid_call': 0, 'req_pick': 0,
              'start_zero': 0, 'findings_stamp': 0, 'req_run_asym': 0,
              'handoff_gate': 0, 'handoff_block': 0, 'handoff_stamp': 0,
              'handoff_overlong': 0, 'reentry_block': 0, 'forwarder': 0,
              'bind_checks': 0, 'search_split': 0, 'cover_pick': 0})
    text = excise_handoff(text, counts)
    lines = text.splitlines(keepends=True)
    out = []
    i, n = 0, len(lines)
    in_reqrun = False
    while i < n:
        line = lines[i]
        # [silentred] WHEN THE TWO SIDES' `REQ_WHY` DIFFER the run pre-check is
        # legitimately PRESENT on one side and ABSENT on the other (byte
        # "emitted" / utf8 "dominated" since [FINDINGS] B1's COMPARE-NONE:
        # only identity elides, and under NONE the pick is the rightmost run
        # member, which can BE the prefilter's own byte). The whole block — the
        # `rx_reqrun` definition and its one call — is then excised from BOTH
        # sides, counted, and each side is held to its own stamp elsewhere
        # (`pre > 0` iff "emitted"). Only when the stamps differ: where they
        # agree the run block is still compared token for token.
        if drop_run:
            # [R4a'] `<PREFIX>_MEMFN_LIBC` is the sorted inventory of the libc
            # calls in the artifact's TEXT, so it follows the excised
            # `rx_reqrun` block (its `memchr`/`memcmp`) the way `REQ_WHY`
            # follows the pick: byte "memchr,memcmp" vs utf8 "memchr" is the
            # same asymmetry as the block's own presence, not a second one.
            # Normalized only on this branch (`drop_run`: the two sides'
            # REQ_WHY OR their pick forms differ, so the block is excised on
            # both); everywhere else the line is still compared token for
            # token (failing direction: lanes/enctri_report.md's plant).
            if MEMFN_LIBC_RE.match(line.rstrip('\n')):
                out.append('#define RX_MEMFN_LIBC "N"\n')
                counts['req_run_asym'] += 1
                i += 1
                continue
            if REQRUN_FN_RE.match(line):
                j = i
                while j < n and lines[j].rstrip('\n') != '}':
                    j += 1
                out.append("/* [silentred] rx_reqrun definition excised for comparison (REQ_WHY differs) */\n")
                counts['req_run_asym'] += 1
                i = j + 1
                continue
            if REQRUN_BLOCK_RE.match(line.rstrip('\n')):
                out.append("/* [silentred] rx_reqrun call excised for comparison (REQ_WHY differs) */\n")
                counts['req_run_asym'] += 1
                i += 1
                continue
        if REQRUN_FN_RE.match(line):
            in_reqrun = True
        elif in_reqrun and line.rstrip('\n') == '}':
            in_reqrun = False
        if BIND_DEF_RE.match(line):
            j = i
            while j < n and lines[j].rstrip('\n') != '}':
                j += 1
            if j + 1 < n and not lines[j + 1].strip():
                j += 1
            out.append("/* [FINDALL-NEXT] bind check excised for comparison */\n")
            counts['bind_checks'] += 1
            i = j + 1
            continue
        if (line.rstrip('\n') == '    {' and i + 3 < n
                and BIND_CALL_RE.match(lines[i + 1])
                and lines[i + 3].rstrip('\n') == '    }'):
            out.append("/* [FINDALL-NEXT] bind check call excised for comparison */\n")
            counts['bind_checks'] += 1
            i += 4
            continue
        if SEARCH_BOUNDS_RE.match(line.rstrip('\n')):
            out.append("/* [iterpin] search bounds line excised for comparison */\n")
            counts['search_split'] += 1
            i += 1
            continue
        ms_ = SEARCH_CALL_RE.match(line)
        if ms_:
            out.append(ms_.group(1) + "rx__BODY(" + line[ms_.end():])
            i += 1
            continue
        if SEARCH_HEAD_RE.match(line):
            hj = i
            while hj < n and ';' not in lines[hj] and lines[hj].strip() != '{':
                hj += 1
            if hj < n and lines[hj].strip() == '{':
                depth, fe = 1, hj + 1
                while fe < n and depth > 0:
                    depth += brace_delta(lines[fe])
                    fe += 1
                if depth != 0:
                    print("EXTRACT-FAIL %s: unbalanced braces in the search entry" % label)
                    sys.exit(2)
                if 'return rx__find(' in ''.join(lines[hj:fe]):
                    while out and out[-1].strip() in TWIN_PREAMBLE:
                        out.pop()
                    out.append("/* [iterpin] search prologue wrapper excised for comparison */\n")
                    counts['search_split'] += 1
                    i = fe
                    if i < n and not lines[i].strip():
                        i += 1
                    continue
                # abi 115 (U3 3d-C): a private body's head is `static` on a line of its
                # own above `int rx__search(`; the other encoding's `rx__find` head
                # carries its storage on its own line, so the lone `static` goes.
                if out and out[-1].strip() == 'static':
                    out.pop()
                out.append("int rx__BODY(" + line[SEARCH_HEAD_RE.match(line).end():])
                i += 1
                continue
        m = SIG_RE[backend].match(line)
        if m:
            name = m.group(2)
            if name in TWINNED[backend] and not m.group(1):
                name = 'forwarder'
            elif name in TWINNED[backend]:
                while out and out[-1].strip() in TWIN_PREAMBLE:
                    out.pop()
            # [VLOOKBEHIND] every symbol counts under the entry whose text
            # defines it (the reader's table), so a helper or a side table is
            # its entry's region; the `span_ci_helper` mapping went with it.
            if name != 'forwarder':
                syms_seen.add(name)
                name = SYM2KEY[(backend, name)]
            if out and out[-1].rstrip().endswith('*/'):
                k = len(out) - 1
                while k >= 0 and not out[k].lstrip().startswith('/*'):
                    k -= 1
                if k >= 0:
                    del out[k:]
            fi = i
            while fi < n and lines[fi].strip() != '{':
                fi += 1
            if fi >= n:
                print("EXTRACT-FAIL %s: no opening brace for rx_%s" % (label, name))
                sys.exit(2)
            depth, fe = 1, fi + 1
            while fe < n and depth > 0:
                depth += brace_delta(lines[fe])
                fe += 1
            if depth != 0:
                print("EXTRACT-FAIL %s: unbalanced braces for rx_%s" % (label, name))
                sys.exit(2)
            out.append("/* [ENCCHK-DD12A] residual entry %s excised for comparison */\n" % name)
            counts[name] += 1
            i = fe
            continue
        if GUARD_RE.match(line.rstrip('\n')):
            out.append(line)
            i += 1
            gi = i
            while gi < n and lines[gi].rstrip('\n') != '    }':
                gi += 1
            if gi >= n:
                print("EXTRACT-FAIL %s: no closing brace for the retry advance" % label)
                sys.exit(2)
            out.append("/* [ENCCHK-DD12A] retry advance excised for comparison */\n")
            counts['advance'] += 1
            i = gi
            continue
        me = ENC_RE.match(line.rstrip('\n'))
        if me:
            out.append(me.group(1) + "N" + me.group(2) + "\n")
            counts['encoding'] += 1
            i += 1
            continue
        # [K50] the caller-startpos guard block: its own comment marker down to
        # and including the refusal. Excised on both sides and COUNTED, so a
        # backend that stopped emitting it is a count of 0 rather than a silent
        # agreement.
        if K50_GUARD_OPEN in line:
            gi = i
            while gi < n and K50_GUARD_END not in lines[gi]:
                gi += 1
            if gi >= n:
                print("EXTRACT-FAIL %s: no refusal line closing the [K50] guard" % label)
                sys.exit(2)
            out.append("/* [K50] caller-startpos guard excised for comparison */\n")
            counts['startpos_guard'] += 1
            i = gi + 1
            continue
        if K73_ZERO_RE.match(line.rstrip('\n')):
            out.append("/* [K73] offset-0 start rule excised for comparison */\n")
            counts['start_zero'] += 1
            i += 1
            continue
        if K73_ZERO_OPEN in line:
            gi = i
            while gi < n and not K73_ZERO_RE.match(lines[gi].rstrip('\n')):
                gi += 1
            if gi >= n:
                print("EXTRACT-FAIL %s: no statement closing the [K73] offset-0 rule" % label)
                sys.exit(2)
            out.append("/* [K73] offset-0 start rule excised for comparison */\n")
            counts['start_zero'] += 1
            i = gi + 1
            continue
        if K50_CONT_RE.match(line.rstrip('\n')):
            out.append("/* [K50] attempt-loop boundary guard excised for comparison */\n")
            counts['startpos_attempt'] += 1
            i += 1
            continue
        if K50_CONT_OPEN in line:
            gi = i
            while gi < n and K50_CONT_END not in lines[gi]:
                gi += 1
            if gi >= n:
                print("EXTRACT-FAIL %s: no continue closing the [K50] attempt guard" % label)
                sys.exit(2)
            out.append("/* [K50] attempt-loop boundary guard excised for comparison */\n")
            counts['startpos_attempt'] += 1
            i = gi + 1
            continue
        if (ENDWIN_IF_RE.match(line.rstrip('\n')) and i + 1 < n
                and ENDWIN_SET_RE.match(lines[i + 1].rstrip('\n'))):
            out.append("/* [OPT-ENDWIN] start-window clamp excised for comparison */\n")
            counts['end_window'] += 1
            i += 2
            continue
        mw = ENDWIN_STAMP_RE.match(line.rstrip('\n'))
        if mw:
            out.append(mw.group(1) + "N" + mw.group(2) + "\n")
            counts['end_window_stamp'] += 1
            i += 1
            continue
        if (REQCHK_IF_RE.match(line.rstrip('\n')) and i + 2 < n
                and REQCHK_MEMCHR_RE.match(lines[i + 1].rstrip('\n'))
                and REQCHK_RET_RE.match(lines[i + 2].rstrip('\n'))):
            out.append("/* [OPT-REQBYTE] single-byte pre-check excised for comparison */\n")
            counts['req_check'] += 1
            i += 3
            continue
        mf = FINDINGS_STAMP_RE.match(line.rstrip('\n')) or FINDINGS_INIT_RE.match(line.rstrip('\n'))
        if mf:
            out.append(mf.group(1) + "N" + mf.group(2) + "\n")
            counts['findings_stamp'] += 1
            i += 1
            continue
        mq = REQWHY_STAMP_RE.match(line.rstrip('\n'))
        if mq:
            out.append(mq.group(1) + "N" + mq.group(2) + "\n")
            counts['req_why_stamp'] += 1
            i += 1
            continue
        if (VARVALID_CALL_RE.match(line.rstrip('\n')) and i + 1 < n
                and VARVALID_RET_RE.match(lines[i + 1].rstrip('\n'))):
            out.append("/* [ENCCHK-DD12A] var_valid call excised for comparison */\n")
            counts['var_valid_call'] += 1
            i += 2
            continue
        if in_reqrun:
            ln = line.rstrip('\n')
            m0 = REQRUN0_MEMCHR_RE.match(ln)
            mk = m0 or REQRUNK_MEMCHR_RE.match(ln)
            if mk:
                out.append("%s + K, B, n - pos - K);\n" % mk.group(1))
                if m0:
                    counts['req_run_offset0'] += 1
                counts['req_pick'] += 1
                i += 1
                continue
            # C3's pair arm: the re-search guards and the candidate's back-off
            # carry the same offset K as the two memchr lines above
            mf = PAIR_GUARD_RE.match(ln)
            if mf:
                out.append("%s + K) %s + K;\n" % (mf.group(1), mf.group(2)))
                i += 1
                continue
            mf = PAIR_TEST_RE.match(ln) or PAIR_MEMCHR_RE.match(ln)
            if mf:
                out.append("%sB%s\n" % (mf.group(1), mf.group(2)) if mf.re is PAIR_TEST_RE
                           else "%s, B, %s\n" % (mf.group(1), mf.group(2)))
                counts['req_pick'] += 1
                i += 1
                continue
            if PAIR_BACKOFF_RE.match(ln):     # absent at K = 0, so dropped, not normalized
                i += 1
                continue
            mc = REQRUN0_CAND_RE.match(ln) or REQRUNK_CAND_RE.match(ln)
            if mc:
                out.append("%s - K;\n" % mc.group(1))
                i += 1
                continue
        for rx_, repl in ((REQBYTE_STAMP_RE, r'\1B\2'), (REQRUN_STAMP_RE, r'\1@K\2')):
            if rx_.match(line.rstrip('\n')):
                out.append(rx_.sub(repl, line.rstrip('\n')) + "\n")
                counts['req_pick'] += 1
                break
        else:
            rx_ = None
        if rx_ is not None:
            i += 1
            continue
        ms = K50_STAMP_RE.match(line.rstrip('\n'))
        if ms:
            out.append(ms.group(1) + "N" + ms.group(2) + "\n")
            counts['startpos_stamp'] += 1
            i += 1
            continue
        mu = UTFCHK_STAMP_RE.match(line.rstrip('\n'))
        if mu:
            out.append(mu.group(1) + "N" + mu.group(2) + "\n")
            counts['utf_check_stamp'] += 1
            i += 1
            continue
        out.append(line)
        i += 1
    return ''.join(out), counts

# span_arms L3 (lane l3tri, 2026-11-20) THE PRESENCE ORDER. Beside a stated
# run, an entry may also test the necessary set's bytes for PRESENCE (the
# kit's PRES rows, memfn/src/precheck.c: the FIRST predicate's one byte is the
# `if (subject_length <= search_from || !memchr(...)) return 0;` gate, every
# later byte one `rq_set` table loop). The predicate ORDER reads the byte-keyed
# prior (byte puts the rarer member first, utf8's NONE does not), so the same
# members can take either form and either side of the run's gate: `ab(c)\1x`
# (VM, K 1) shows it on main, and L3 moved the DD12a(ii) witness
# `(?<=a)(b)\1x` (K -1) into the same shape (review r65 A's pick rule took it
# out of it: under utf8 BACK no longer displaces, so only byte states a run,
# `6162` at -1, and the pair is the one-sided-run arm's below (review r66
# CHECK-2); `ab(c)\1x` is the explicit witness now). Where both sides state a run and
# their presence statements differ in order or form, the presence MEMBERS are
# compared as a multiset (equal, or a finding), and only then are the
# statements removed from both sides (counted, `presence_order`), so the rest
# of the entry still compares token for token and the REQ_BYTE rule reads the
# run finder's own scan.
RQSET_OPEN_RE = re.compile(r'^\s*\{$')
RQSET_DECL_RE = re.compile(r'^\s*static const unsigned char rq_set\[\] = \{ ([\d, ]+) \};$')
RQSET_FOR_RE = re.compile(r'^\s*for \(size_t rq_i = 0; rq_i < sizeof rq_set; rq_i\+\+\)$')
RQSET_IF_RE = re.compile(r'^\s*if \(!memchr\(subject \+ search_from, rq_set\[rq_i\], subject_length - search_from\)\)$')
RQSET_CLOSE_RE = re.compile(r'^\s*\}$')
REQCHK_MEMCHR_BYTE_RE = re.compile(r'^\s*!memchr\(subject \+ search_from, (\d+), subject_length - search_from\)\)$')


def presence_stmts(text):
    """The entry's presence statements: (form, members, first line, line
    count) in text order, and the text with them removed."""
    lines = text.splitlines(keepends=True)
    found, keep = [], []
    i, n = 0, len(lines)
    def ln(j):
        return lines[j].rstrip('\n') if j < n else ''
    while i < n:
        mm = REQCHK_MEMCHR_BYTE_RE.match(ln(i + 1))
        if REQCHK_IF_RE.match(ln(i)) and mm and REQCHK_RET_RE.match(ln(i + 2)):
            found.append(('gate', (int(mm.group(1)),), i, 3))
            i += 3
            continue
        md = RQSET_DECL_RE.match(ln(i + 1))
        if (RQSET_OPEN_RE.match(ln(i)) and md and RQSET_FOR_RE.match(ln(i + 2))
                and RQSET_IF_RE.match(ln(i + 3)) and REQCHK_RET_RE.match(ln(i + 4))
                and RQSET_CLOSE_RE.match(ln(i + 5))):
            found.append(('set', tuple(int(b) for b in md.group(1).split(',')), i, 6))
            i += 6
            continue
        keep.append(lines[i])
        i += 1
    return found, ''.join(keep)


DENY_TAG = "\x01deny:"   # a pattern carrying it compiles under -fno-long-lookaround-dfa
LONE_TAG = "\x01lone:"   # ... under --memfn=no-lone-byte
LONE_DENY = "--memfn=no-lone-byte"


def lone_side(tb, tu):
    """[KEEP] (tuning.md §2.59) `byte` or `utf8` where the stamps read as a lone
    test on that side alone: both pre-checks emitted, one handing its start
    over and the other not. Whether the start scan proves what the other
    necessary items name depends on the byte rates, which utf8 has none of."""
    w = [m and m.group(1) for m in (REQWHY_STAMP_VAL_RE.search(tb), REQWHY_STAMP_VAL_RE.search(tu))]
    h = [m and m.group(1) for m in (HANDOFF_STAMP_VAL_RE.search(tb), HANDOFF_STAMP_VAL_RE.search(tu))]
    if w != ['emitted', 'emitted'] or None in h or (h[0] == 'none') == (h[1] == 'none'):
        return None
    return 'byte' if h[0] == 'none' else 'utf8'


def compile_pair(pat, workdir, idx, extra=()):
    extra = list(extra)
    if pat.startswith(LONE_TAG):
        pat = pat[len(LONE_TAG):]
        extra.append(LONE_DENY)
    if pat.startswith(DENY_TAG):
        pat = pat[len(DENY_TAG):]
        extra.append("-fno-long-lookaround-dfa")
    db = os.path.join(workdir, "p%d" % idx, "byte")
    du = os.path.join(workdir, "p%d" % idx, "utf8")
    os.makedirs(db, exist_ok=True)
    os.makedirs(du, exist_ok=True)
    # [VAR lane, 2026-09-23] `--pattern`, NOT a bare operand after `--`.
    # D118 retired `--source` by making a BARE OPERAND mean a FILE, so this
    # call has been answering "not an existing file; a literal pattern is
    # given with --pattern" and returning 1 on EVERY pattern since — which
    # this function turns into `return None`, so DD12a(i) has been comparing
    # ZERO pairs. Its own non-vacuity floor (200) is what says so, and the
    # floor is the only reason this is visible at all: every bucket, every
    # EXCISED counter and every divergence count reads 0, which is exactly
    # what a clean run would look like if the floor were a `>= 0`.
    #
    # IT WENT STALE BECAUSE `test-encoding-checks` IS OPT-IN and rides no
    # TEST_SECTIONS entry, so nothing was running it when the CLI moved
    # underneath it. REPRODUCED at this lane's branch point with that tree's
    # OWN script and OWN binary before being attributed here.
    rb = subprocess.run([pcrec, "--features", "all"] + extra + ["-e", "byte", "-p", "rx",
                         "-o", os.path.join(db, "rx.c"), "--pattern", pat],
                        capture_output=True, text=True, timeout=30)
    if rb.returncode != 0:
        return None
    ru = subprocess.run([pcrec, "--features", "all"] + extra + ["-e", "utf8", "-p", "rx",
                         "-o", os.path.join(du, "rx.c"), "--pattern", pat],
                        capture_output=True, text=True, timeout=30)
    if ru.returncode != 0:
        return "byte-only"
    with open(os.path.join(db, "rx.c")) as f:
        tb = f.read()
    with open(os.path.join(du, "rx.c")) as f:
        tu = f.read()
    return (tb, tu)

def main():
    patterns, emitted = [], 0
    with open(blocks_tsv) as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                continue
            patb = line.split("\t", 1)[0]
            patterns.append(base64.b64decode(patb).decode("latin-1"))
            emitted += 1
            if max_blocks and emitted >= max_blocks:
                break
    # explicit witnesses: guarantee non-vacuity for each named region (a) --
    # the corpus is not trusted to reach all five residuals plus the advance
    # by luck alone.
    #
    # [VAR lane, 2026-09-23] `${v}` IS THE FIFTH WITNESS, and it is here for
    # the reason this comment already gives about the other four: with the
    # corpus alone the `var_valid` counter read 0, which is a counter that
    # exists and is never reached -- "a check that never exercised
    # `span_match` would be dead code passing silently on that population",
    # one entry over. It is also the ONLY witness that reaches an entry
    # present in `entries_utf8[]` and ABSENT from `entries_byte[]`, which is
    # the sharpest test of the excision's own claim: the two sides must agree
    # after normalisation even when one of them carries a whole function the
    # other does not have.
    # [silentred] `(?<=ab)` beside the one-character `(?<=a)` witnesses: since
    # [UCP] U2 a ONE-CHARACTER lookbehind is a context node and emits no
    # `back_step` at all, so those two no longer reach the residual entry the
    # region floor and DD12a(ii) exist to see; a two-character body still does.
    # [VLOOKBEHIND] `(?<=a{1,2})x` reaches `fwd_step` (and `back_step`) under
    # both encodings, and `(*UCP)(?i)(a)\1x` the byte-only UCP caseless row
    # ([r3-1106 FIXIND-2]): rule (a)'s floor is DERIVED from the seam's rows,
    # so a new entry cannot pass without a witness that reaches it.
    # [VLOOKBEHIND] (review r4 F17) `(?<=a{1,2}|b)x` and `(?<!a{1,2}|b)x`: the
    # one-branch positive witness never emits a NON-LAST branch's exhaustion
    # block (`L_n_i`, its cursor restore) nor the negative polarity's, and
    # the default slice holds no lookbehind block at all, so an
    # encoding-keyed splice there was green (S1988 is the plant).
    patterns += ['a*', '(?i)(?<=a)(b)\\1x', '(?<=a)(b)\\1x',
                 # [KEEP] with the lone test on, both encodings test `x` first and the order is one
                 LONE_TAG + 'ab(c)\\1x', '^${v}$', '(?i)(?<=ab)(b)\\1x',
                 '(?<=a{1,2})x', '(*UCP)(?i)(a)\\1x', '(?<=a{1,2}|b)x', '(?<!a{1,2}|b)x',
                 '(*UCP)\\b\\w+\\b',
                 # [u3mech3] the lookaround default flip moved the two varying
                 # lookbehind witnesses above to the DFA; the SAME patterns
                 # under the deny keep reaching the VM's exhaustion block
                 # (S1988's site). The default arms stay.
                 DENY_TAG + '(?<=a{1,2}|b)x', DENY_TAG + '(?<!a{1,2}|b)x',
                 # [u3k191b R-1] the run-pick-position admission's two witnesses
                 # (prior_runpos): guaranteed in every slice, so its floor is
                 # reachable by construction, not by corpus luck.
                 '(?:cat|bat)s', '(?:cat|bat)(?<=[cb]at|a{1,3}t)s',
                 # [KEEP] a lone test under byte alone (lone_side)
                 '(?m)^a']

    workdir = tempfile.mkdtemp(prefix="dd12ai_")
    agg = dict.fromkeys(ENTRY_KEYS, 0)
    seen_by = {'byte': set(), 'utf8': set()}
    nasym = 0
    agg.update({'utf_check_stamp': 0, 'advance': 0, 'encoding': 0,
           'startpos_guard': 0, 'startpos_stamp': 0,
           'startpos_attempt': 0, 'end_window': 0, 'end_window_stamp': 0,
           'req_run_offset0': 0, 'req_check': 0, 'req_why_stamp': 0,
           'var_valid_call': 0, 'req_pick': 0,
           'start_zero': 0, 'findings_stamp': 0, 'req_run_asym': 0,
           'handoff_gate': 0, 'handoff_block': 0, 'handoff_stamp': 0,
           'handoff_overlong': 0, 'reentry_block': 0, 'forwarder': 0,
           'bind_checks': 0, 'search_split': 0, 'cover_pick': 0})
    nselect_bad = 0
    nhandoff_both = 0
    npresence_order = 0
    nlone = 0
    lone_pats = []
    nrun_oneside = 0
    npairs = nstrict = nwidens = 0
    ndiverge_strict = ndiverge_widens = nbyteonly = nnextpos_bad = 0
    ncompound = 0
    sys.path.insert(0, os.path.join(root, 'tests', 'lib'))
    from compound_art import is_compound
    findings = []
    ngate = 0
    gate_pats = []
    ngateform = 0
    gateform_pats = []
    nprior = 0
    nrunpos = 0
    runpos_pats = []
    runpos_cell = None
    prior_pats = []
    k50rows = set()
    try:
        for ln in open(os.path.join(root, 'tests/codegen/manifests/k50_gate_refinement.txt'),
                       encoding='utf-8', errors='surrogateescape'):
            ln = ln.rstrip('\n')
            if ln and not ln.startswith('#') and ln.strip():
                k50rows.add(ln)
    except OSError:
        pass
    strict_pats = []
    try:
        for idx, pat in enumerate(patterns):
            r = compile_pair(pat, workdir, idx)
            if r is None:
                continue
            if r == "byte-only":
                nbyteonly += 1
                continue
            tb, tu = r
            # [KEEP] a lone test on one side alone: the pair is compared as it is
            # without the lone tests, where every rule below applies. Admitted
            # only if the deny really takes that side's test away, so a handoff
            # lost for any other reason stays a finding.
            ls = lone_side(tb, tu)
            if ls:
                r2 = compile_pair(pat, workdir, idx, [LONE_DENY])
                m2 = REQWHY_STAMP_VAL_RE.search(r2[0 if ls == 'byte' else 1]) if isinstance(r2, tuple) else None
                if m2 and m2.group(1) == 'dominated':
                    tb, tu = r2
                    nlone += 1
                    lone_pats.append(pat)
            # [COMPOUND] a compound's parts carry their own encoding-owned
            # regions under `<prefix>__<role>` and its machine stamps read
            # "compound": skipped and counted (tests/lib/compound_art.py);
            # its answers per encoding are tests/compound/'s G2.
            if is_compound(tb) or is_compound(tu):
                ncompound += 1
                continue
            wbm, wum = REQWHY_STAMP_VAL_RE.search(tb), REQWHY_STAMP_VAL_RE.search(tu)
            drop_run = bool(wbm and wum and wbm.group(1) != wum.group(1))
            # [OPT-LITSCAN] S4 C3 (abi 59): the run pick's position may be a
            # two-member CUBE (`hex@k/mask`, mask byte at k != ff), searched by
            # the PAIR ARM (two leapfrogged memchr streams, tuning.md §2.39)
            # rather than one memchr. Which position the pick takes reads the
            # byte-keyed prior (utf8's NONE takes the rightmost, which may be a
            # cube where byte's argmin is an exact byte — `(frank)|fred`), so
            # when the two sides' scan FORMS differ the run block is excised
            # from both exactly as for a REQ_WHY split, counted the same way,
            # and each side is held to its own stamp below.
            if not drop_run and pick_form(tb) != pick_form(tu):
                drop_run = True
            ncov_pick = 0
            cov_bad = []
            rsb, rsu = REQRUN_STAMP_VAL_RE.search(tb), REQRUN_STAMP_VAL_RE.search(tu)
            if rsb and rsu and '@' in rsb.group(1) and '@' in rsu.group(1):
                pb, sb_ = presence_stmts(tb)
                pu, su_ = presence_stmts(tu)
                seqb = [(f, m) for f, m, _a, _b in pb]
                sequ = [(f, m) for f, m, _a, _b in pu]
                if seqb != sequ:
                    mb_ = sorted(b for _f, m in seqb for b in m)
                    mu_ = sorted(b for _f, m in sequ for b in m)
                    if mb_ != mu_:
                        cov_bad.append("presence members differ by encoding: byte %s, utf8 %s"
                                       % (mb_, mu_))
                    else:
                        tb, tu = sb_, su_
                        npresence_order += 1
            # [l3chk] A RUN STATED ON ONE ENCODING ONLY. The block above reads
            # a run stated on BOTH sides. An encoding-only fact (the byte-rate
            # prior is byte-only, D123-4) can break the run pick's tie so that
            # one side states a run and the other states none (`(?<=a)(b)\1x`,
            # `(?i)(?<=ab)(b)\1x`: byte a required run, utf8 none). The
            # run-bearing side's presence gates sit BESIDE its run, so what
            # the run-less side demands as presence must be covered by the
            # run-bearing side's presence gates plus the bytes its run scans:
            # every byte the other side asks for is asked for or scanned here.
            # The run-bearing side's own gates are then not the "pre-check
            # scans" its REQ_BYTE names (`gate_ok`), the run-less side keeps
            # its ordinary check. A run on neither side, or on both, is the
            # existing paths.
            runs_ = ['@' in (r_.group(1) if r_ else '') for r_ in (rsb, rsu)]
            gate_ok = {'byte': False, 'utf8': False}
            if runs_[0] != runs_[1]:
                rside = 'byte' if runs_[0] else 'utf8'
                oside = 'utf8' if runs_[0] else 'byte'
                tr_, to_ = (tb, tu) if runs_[0] else (tu, tb)
                pr_, _x = presence_stmts(tr_)
                po_, _y = presence_stmts(to_)
                have = {b for _f, m, _a, _c in pr_ for b in m}
                want = {b for _f, m, _a, _c in po_ for b in m}
                got = {int(b) for body in REQRUN_FN_BODY_RE.findall(tr_)
                       for b in REQRUN_MEMCHR_VAL_RE.findall(body)}
                if not (have <= want and want - have <= got):
                    cov_bad.append("one-sided run (%s states one, %s none): %s presence %s is not covered by %s's presence %s plus its run scan %s"
                                   % (rside, oside, oside, sorted(want), rside, sorted(have), sorted(got)))
                else:
                    gate_ok[rside] = True
                    nrun_oneside += 1
            if COVER_SCAN_RE.search(tb) and COVER_SCAN_RE.search(tu) and \
                    cover_pick_stamped(tb) != cover_pick_stamped(tu):
                for side in ('byte', 'utf8'):
                    t = tb if side == 'byte' else tu
                    nt, picks = cover_pick(t)
                    k, want = cover_pick_stamped(t)
                    if len(picks) != 1:
                        cov_bad.append("%s cover find carries %d search clause(s), not 1" % (side, len(picks)))
                    elif picks[0][1] != want or (k is not None and picks[0][0] != k):
                        cov_bad.append("%s cover find searches %s at +%s, the stamps declare %s at +%s"
                                       % (side, sorted(picks[0][1]), picks[0][0], sorted(want), k))
                    if side == 'byte':
                        tb = nt
                    else:
                        tu = nt
                    ncov_pick += len(picks)
            nb, cb = excise(tb, 'byte', "byte#%d" % idx, drop_run)
            nu, cu = excise(tu, 'utf8', "utf8#%d" % idx, drop_run)
            cb['cover_pick'] = ncov_pick
            npairs += 1
            for k in agg:
                agg[k] += cb[k] + cu[k]
            seen_by['byte'] |= cb['_syms']
            seen_by['utf8'] |= cu['_syms']
            if cb['next_pos'] != 1 or cu['next_pos'] != 1 or \
               cb['valid_upto'] != 1 or cu['valid_upto'] != 1:
                nnextpos_bad += 1
                if len(findings) < 20:
                    findings.append("pat=[%s]: next_pos/valid_upto not exactly 1 per side (byte=%d/%d utf8=%d/%d)"
                                     % (pat, cb['next_pos'], cb['valid_upto'], cu['next_pos'], cu['valid_upto']))
            # (b) [VLOOKBEHIND] per entry KEY, PRESENCE on each side (a key's
            # helper count legitimately differs: byte's plain caseless compare
            # is one function, utf8's three); one-sided presence is admitted
            # only for a key the reader lists in one backend alone. The retry
            # advance keeps its count comparison.
            for k in ENTRY_KEYS:
                if (cb[k] > 0) != (cu[k] > 0) and k not in ONE_SIDED:
                    nasym += 1
                    if len(findings) < 20:
                        findings.append("pat=[%s]: asymmetric entry %s (byte=%d utf8=%d) -- (b) presence, keyed by what a row stands for"
                                         % (pat, k, cb[k], cu[k]))
            if cb['advance'] != cu['advance'] and len(findings) < 20:
                findings.append("pat=[%s]: asymmetric advance (byte=%d utf8=%d) -- (b) the normalization count"
                                 % (pat, cb['advance'], cu['advance']))
            # [enctriage] the two encoding-keyed SELECTIONS, held to their
            # own stamps (see ENDWIN_IF_RE / REQRUN0_MEMCHR_RE above).
            bad_sel = []
            ew = {}
            for side, text, cnt in (('byte', tb, cb), ('utf8', tu, cu)):
                m = ENDWIN_STAMP_VAL_RE.search(text)
                ew[side] = m.group(1) if m else None
                if ew[side] is None or cnt['end_window_stamp'] != 1:
                    bad_sel.append("%s END_WINDOW stamp not exactly 1" % side)
                elif (cnt['end_window'] > 0) != (ew[side] != 'none'):
                    bad_sel.append("%s END_WINDOW stamp \"%s\" but %d clamp(s) excised"
                                   % (side, ew[side], cnt['end_window']))
                m = REQRUN_STAMP_VAL_RE.search(text)
                # since C3 (abi 59) a masked run reads `hex@k/mask`; the
                # offset and the member read the part before the `/`
                rstamp = m.group(1).split('/')[0] if m else ''
                rmask = m.group(1).split('/')[1] if m and '/' in m.group(1) else ''
                off0 = bool(m) and rstamp.endswith('@0')
                if cnt['var_valid_call'] > 0 and cnt['var_valid'] == 0:
                    bad_sel.append("%s calls var_valid %d time(s) but defines none"
                                   % (side, cnt['var_valid_call']))
                if cnt['req_run_offset0'] > 0 and not off0:
                    bad_sel.append("%s REQ_RUN offset-0 form rewritten under stamp \"%s\""
                                   % (side, m.group(1) if m else '(absent)'))
                # the scanned byte IS the stamped member, on both pre-check forms
                mb = REQBYTE_STAMP_VAL_RE.search(text)
                rbyte = mb.group(1) if mb else None
                scanned = [b for body in REQRUN_FN_BODY_RE.findall(text)
                           for b in REQRUN_MEMCHR_VAL_RE.findall(body)]
                if not gate_ok[side]:
                    scanned += REQCHK_MEMCHR_VAL_RE.findall(text)
                pair = None
                setwide = False
                if m and '@' in rstamp and '[' in rstamp:
                    # [RUN-POS-SET] stage 3 set form (tuning.md §2.28¶7): the
                    # scanned position is a member SET; a one-byte position is
                    # REQ_BYTE's member as before, a two-member cube takes the
                    # pair arm, a wider set holds every scanned byte to it
                    hx, k = rstamp.split('@')
                    k = int(k)
                    poss = run_positions(hx)
                    pset = poss[k] if k < len(poss) else set()
                    if len(pset) == 2 and bin(min(pset) ^ max(pset)).count('1') == 1:
                        pair = {str(b) for b in pset}
                    elif len(pset) == 1:
                        if rbyte != str(min(pset)):
                            bad_sel.append("%s REQ_BYTE \"%s\" is not REQ_RUN \"%s\"'s member"
                                           % (side, rbyte, m.group(1)))
                    else:
                        setwide = True
                    if setwide and (not pset or any(int(b) not in pset for b in scanned)):
                        bad_sel.append("%s pre-check scans %s outside REQ_RUN \"%s\"'s position %d"
                                       % (side, ",".join(scanned), m.group(1), k))
                elif m and '@' in rstamp:
                    hx, k = rstamp.split('@')
                    k = int(k)
                    member = int(hx[2 * k:2 * k + 2], 16) if 2 * k + 2 <= len(hx) else -1
                    kmask = int(rmask[2 * k:2 * k + 2], 16) if 2 * k + 2 <= len(rmask) else 0xff
                    if kmask != 0xff:
                        # C3's pair arm (tuning.md §2.39): the scan position is
                        # a two-member cube and both members are searched
                        pair = {str(member & kmask), str((member & kmask) | (~kmask & 0xff))}
                    elif rbyte != str(member):
                        bad_sel.append("%s REQ_BYTE \"%s\" is not REQ_RUN \"%s\"'s member"
                                       % (side, rbyte, m.group(1)))
                if pair is not None:
                    bodies = REQRUN_FN_BODY_RE.findall(text)
                    if bodies and not any('size_t ha = 0, hb = 0, wa = ' in b for b in bodies):
                        bad_sel.append("%s REQ_RUN \"%s\" stamps a cube scan position but no rx_reqrun body carries the pair arm"
                                       % (side, m.group(1)))
                    if any(b not in pair for b in scanned):
                        bad_sel.append("%s pair arm scans %s, not REQ_RUN \"%s\"'s cube {%s}"
                                       % (side, ",".join(scanned), m.group(1),
                                          ",".join(sorted(pair))))
                elif not setwide and any(b != rbyte for b in scanned):
                    bad_sel.append("%s pre-check scans %s but REQ_BYTE is \"%s\""
                                   % (side, ",".join(scanned), rbyte))
            why = {}
            for side, text, cnt in (('byte', tb, cb), ('utf8', tu, cu)):
                m = REQWHY_STAMP_VAL_RE.search(text)
                why[side] = m.group(1) if m else None
                pre = cnt['req_check'] + len(REQRUN_BLOCK_RE.findall(text)) + \
                    len(HANDOFF_GATE_RE.findall(text))
                if why[side] is None or cnt['req_why_stamp'] != 1:
                    bad_sel.append("%s REQ_WHY stamp not exactly 1" % side)
                elif (pre > 0) != (why[side] == 'emitted'):
                    bad_sel.append("%s REQ_WHY stamp \"%s\" but %d pre-check(s) present"
                                   % (side, why[side], pre))
            # [silentred] BOTH DIRECTIONS ARE THE BYTE-KEYED RATE'S, since
            # [FINDINGS] B1 (abi 40): under byte the prior picks a rarer member
            # and G1's COMPARE elides the pre-check when the pick is no
            # commoner than the DFA prefilter's byte (byte "dominated", utf8
            # "emitted": no density claim, so the pick differs and is kept);
            # under utf8 the prior is NONE, the PICK answer is the rightmost
            # member and COMPARE-NONE is `false` so ONLY IDENTITY elides — a
            # pick that IS the prefilter's own byte (byte "emitted", utf8
            # "dominated", e.g. `frank|fred`: utf8 picks 'r', the prefilter
            # scans 'r'). The second direction is held to that identity: the
            # utf8 artifact's stamped REQ_BYTE must be a byte its own
            # remaining memchr scans (it carries no pre-check when dominated,
            # so every memchr left IS the DFA's).
            wb, wu = why.get('byte'), why.get('utf8')
            if wb != wu and (wb, wu) == ('emitted', 'dominated'):
                mb2 = REQBYTE_STAMP_VAL_RE.search(tu)
                left = set(re.findall(r'memchr\([^,]*,\s*(\d+),', tu))
                if not mb2 or mb2.group(1) not in left:
                    bad_sel.append("REQ_WHY byte \"emitted\" vs utf8 \"dominated\" but the utf8 REQ_BYTE \"%s\" is not the byte its own DFA prefilter scans (%s) -- not the identity elision"
                                   % (mb2.group(1) if mb2 else '(absent)', ",".join(sorted(left)) or 'no memchr'))
            elif wb != wu and runs_[0] != runs_[1] and \
                    ((wb, wu) if runs_[0] else (wu, wb)) == ('emitted', 'none'):
                pass    # [l3chk] the run-bearing side's run IS its pre-check; the other states none
            elif wb != wu and (wb, wu) != ('dominated', 'emitted'):
                bad_sel.append("REQ_WHY byte \"%s\" vs utf8 \"%s\" -- not the byte-keyed dominance rule"
                               % (wb, wu))
            # [K82] (v): each side's REQ_HANDOFF held to its own gate, the
            # block within its ceiling, and the presence symmetric unless the
            # run or the admission differs by encoding.
            hv = {}
            for side, text, cnt in (('byte', tb, cb), ('utf8', tu, cu)):
                m = HANDOFF_STAMP_VAL_RE.search(text)
                hv[side] = m.group(1) if m else None
                if hv[side] is None or cnt['handoff_stamp'] != 1:
                    bad_sel.append("%s REQ_HANDOFF stamp not exactly 1" % side)
                elif (cnt['handoff_gate'] > 0) != (hv[side] != 'none'):
                    bad_sel.append("%s REQ_HANDOFF \"%s\" but %d handoff gate(s)"
                                   % (side, hv[side], cnt['handoff_gate']))
                if cnt['handoff_overlong']:
                    bad_sel.append("%s a handoff block excision spans more than %d lines (S477)"
                                   % (side, HANDOFF_MAX_LINES))
            if hv.get('byte') and hv.get('utf8'):
                rb2, ru2 = REQRUN_STAMP_VAL_RE.search(tb), REQRUN_STAMP_VAL_RE.search(tu)
                same_run = bool(rb2 and ru2 and rb2.group(1).split('@')[0] == ru2.group(1).split('@')[0])
                if (hv['byte'] != 'none') != (hv['utf8'] != 'none') and wb == wu and same_run:
                    bad_sel.append("REQ_HANDOFF byte \"%s\" vs utf8 \"%s\" with the same REQ_WHY and run -- an unexplained presence asymmetry"
                                   % (hv['byte'], hv['utf8']))
                if hv['byte'] != 'none' and hv['utf8'] != 'none' and cb['handoff_gate'] and cu['handoff_gate']:
                    nhandoff_both += 1
            fb, fu = FINDINGS_STAMP_VAL_RE.search(tb), FINDINGS_STAMP_VAL_RE.search(tu)
            if not fb or not fu or tb.count('.findings = "') != 1 or tu.count('.findings = "') != 1:
                bad_sel.append("FINDINGS stamp/rx_info.findings not exactly 1 per side")
            elif fb.group(1) == 'byte-rate=none' or fu.group(1) != 'byte-rate=none':
                bad_sel.append("FINDINGS byte \"%s\" vs utf8 \"%s\" -- the byte-rate prior is byte-keyed: a real table under byte, none under utf8"
                               % (fb.group(1), fu.group(1)))
            if (ew.get('byte') is not None and ew.get('utf8') is not None
                    and ew['byte'] != ew['utf8'] and ew['utf8'] != 'none'):
                bad_sel.append("END_WINDOW byte \"%s\" vs utf8 \"%s\" -- not the utf8 decline"
                               % (ew['byte'], ew['utf8']))
            bad_sel += cov_bad
            if bad_sel:
                nselect_bad += 1
                if len(findings) < 20:
                    findings.append("pat=[%s]: encoding-keyed selection incoherent with its stamp: %s"
                                    % (pat, "; ".join(bad_sel)))
            if cb['encoding'] != 1 or cu['encoding'] != 1:
                if len(findings) < 20:
                    findings.append("pat=[%s]: .encoding field not exactly 1 per side (byte=%d utf8=%d)"
                                     % (pat, cb['encoding'], cu['encoding']))

            widens = widens_under_utf8(pat)
            if widens:
                nwidens += 1
            else:
                nstrict += 1
            if nb != nu and not comments_only(nb, nu):
                if widens:
                    ndiverge_widens += 1
                else:
                    # [K50] THE GATE-REFINEMENT CLASS. A strict pair that still
                    # differs after the two K50 excisions is checked against the
                    # DATA-ONLY bar rather than simply excused -- see
                    # `diff_is_data_only` and manifests/k50_gate_refinement.txt.
                    ok_data, offender = diff_is_data_only(nb, nu)
                    moved = form_moved(tb, tu)
                    if moved and pat not in k50rows and prior_form(tb, tu, moved):
                        nprior += 1
                        prior_pats.append(pat)
                    elif not moved and pat not in k50rows and prior_runpos(tb, tu):
                        nrunpos += 1
                        runpos_pats.append(pat)
                        if runpos_cell is None:
                            runpos_cell = (tb, tu)
                    elif ok_data:
                        ngate += 1
                        gate_pats.append(pat)
                    elif moved:
                        # [K50] SECOND TIER: the wider alphabet moved a FORM
                        # SELECTION (axis B's prefilter, axis E's accept
                        # placement, a LAYER-2 accessor that exists only under
                        # one form), not merely a table's dimensions. Admitted
                        # ONLY when the artifact DECLARES it in its own stamps
                        # — which is this tree's standing stamp-matches-loop
                        # discipline pointed at an exemption: a shape change
                        # the artifact does not announce is exactly the leak
                        # this check exists to find, and still fails below.
                        ngateform += 1
                        gateform_pats.append(pat)
                    else:
                        ndiverge_strict += 1
                        strict_pats.append(pat)
                        if len(findings) < 20:
                            d = list(difflib.unified_diff(nb.splitlines(), nu.splitlines(), lineterm=""))
                            findings.append("pat=[%s] (STRICT bucket -- an encoding conditional reached the hot path; first non-data differing line: %s): TEXT DIFFERS:\n    "
                                             % (pat, offender.strip()) + "\n    ".join(d[:12]))
    finally:
        shutil.rmtree(workdir, ignore_errors=True)

    print("PAIRS=%d STRICT=%d WIDENS=%d DIVERGE_STRICT=%d DIVERGE_WIDENS=%d BYTEONLY=%d NEXTPOS_BAD=%d GATE=%d GATEFORM=%d" %
          (npairs, nstrict, nwidens, ndiverge_strict, ndiverge_widens, nbyteonly, nnextpos_bad, ngate, ngateform))
    print("SELECT_BAD=%d" % nselect_bad)
    print("COMPOUND=%d" % ncompound)
    print("PRIORFORM=%d" % nprior)
    print("PRIORRUNPOS=%d" % nrunpos)
    for p in runpos_pats:
        print("PRIORRUNPOSPAT %s" % p)
    # [u3k191b R-1] THE NEGATIVE CONTROL CELL (S4535): the first admitted pair
    # with its utf8 FINDINGS stamp replaced by the byte side's (the SAME shape
    # of divergence, but with NO byte-only prior declared: both sides say
    # `byte-rate=default:...`). The admission reads the stamp, so it must refuse
    # this cell; an admission that stopped reading the stamp admits it and the
    # count below is non-zero. NEGCTL_RAN says the cell existed at all.
    if runpos_cell is not None:
        _tb, _tu = runpos_cell
        _fb = FINDINGS_STAMP_VAL_RE.search(_tb).group(1)
        _neg = FINDINGS_STAMP_VAL_RE.sub(lambda m: '#define RX_FINDINGS "%s"' % _fb, _tu)
        print("PRIORRUNPOS_NEG_RAN=1")
        print("PRIORRUNPOS_NEG_ADMITTED=%d" % (1 if prior_runpos(_tb, _neg) else 0))
    else:
        print("PRIORRUNPOS_NEG_RAN=0")
        print("PRIORRUNPOS_NEG_ADMITTED=0")
    for p in prior_pats:
        print("PRIORPAT %s" % p)
    print("ASYM_BAD=%d" % nasym)
    # (a) [VLOOKBEHIND] the DERIVED floor: every (backend, row) the reader
    # lists is reached at least once on its own side. A row is recognised by
    # a symbol no other row of its backend defines (byte's UCP row by its
    # fold table); a row with none of its own by any of its symbols.
    nrows_reached = 0
    for r in ROWS:
        others = set()
        for o in ROWS:
            if o is not r and o['backend'] == r['backend']:
                others |= set(o['syms'])
        own = set(r['syms']) - others or set(r['syms'])
        if own & seen_by.get(r['backend'], set()):
            nrows_reached += 1
        else:
            print("ROWMISS %s %s %s" % (r['backend'], r['id'], ' '.join(r['syms'])))
    print("ENTRYROWS=%d REACHED=%d" % (len(ROWS), nrows_reached))
    for k in tuple(ENTRY_KEYS) + ('utf_check_stamp', 'advance', 'encoding',
              'startpos_guard', 'startpos_stamp', 'startpos_attempt',
              'end_window', 'end_window_stamp', 'req_run_offset0',
              'req_check', 'req_why_stamp', 'var_valid_call',
              'req_pick', 'start_zero', 'findings_stamp', 'req_run_asym',
              'handoff_gate', 'handoff_block', 'handoff_stamp', 'handoff_overlong',
              'forwarder', 'bind_checks', 'search_split', 'cover_pick'):
        print("EXCISED %s=%d" % (k, agg[k]))
    print("HANDOFF_BOTH=%d" % nhandoff_both)
    print("PRESENCE_ORDER=%d" % npresence_order)
    print("RUN_ONE_SIDED=%d" % nrun_oneside)
    print("LONE_ONE_SIDED=%d" % nlone)
    for p in lone_pats:
        print("LONEPAT %s" % p)
    for p in gate_pats:
        print("GATEPAT %s" % p)
    for p in gateform_pats:
        print("GATEPAT %s" % p)
        print("GATEFORMPAT %s" % p)
    for p in strict_pats:
        print("STRICTPAT %s" % p)
    for f in findings:
        print("FINDING " + f)
    return 0

if __name__ == "__main__":
    sys.exit(main())
PY
py12_rc=$?
if [ "$py12_rc" != 0 ]; then
    # EXTRACT-FAIL prints to stdout, a traceback to stderr: show both.
    bad "DD12a(i) the rebuilt instrument itself failed to run: $(grep -h '^EXTRACT-FAIL' "$WORKDIR/dd12ai.out" | head -3) $(tail -3 "$WORKDIR/dd12ai.err")"
else
    d12_line="$(grep -o 'PAIRS=[0-9]* STRICT=[0-9]* WIDENS=[0-9]* DIVERGE_STRICT=[0-9]* DIVERGE_WIDENS=[0-9]* BYTEONLY=[0-9]* NEXTPOS_BAD=[0-9]* GATE=[0-9]* GATEFORM=[0-9]*' "$WORKDIR/dd12ai.out")"
    eval "$d12_line"
    echo "  DD12a(i) pairs compared: $PAIRS (byte-only: $BYTEONLY) — strict-identity bucket: $STRICT, widens-under-utf8 bucket: $WIDENS"
    grep '^EXCISED ' "$WORKDIR/dd12ai.out" | sed 's/^/    /'
    [ -n "${K50_HARVEST:-}" ] && cp "$WORKDIR/dd12ai.out" "$K50_HARVEST"
    # [enctriage] the encoding-keyed selections ([OPT-ENDWIN]'s clamp,
    # [OPT-FREQPICK]'s offset-0 form) must agree with their own stamps on
    # every pair — independent of the chain below, so it can never be masked.
    PRIORFORM="$(grep -oE '^PRIORFORM=[0-9]+' "$WORKDIR/dd12ai.out" | cut -d= -f2)"
    echo "  DD12a(i) prior-keyed prefilter-form pairs (byte prior -> run-pinned/memchr and utf8 NONE -> offset-set, or (C3) byte offset-set and utf8 run-pinned; declared by stamp): ${PRIORFORM:-?}"
    SELECT_BAD="$(grep -oE '^SELECT_BAD=[0-9]+' "$WORKDIR/dd12ai.out" | cut -d= -f2)"
    if [ "${SELECT_BAD:-missing}" != 0 ]; then
        bad "DD12a(i) ${SELECT_BAD:-an unknown number of} pair(s) carry an encoding-keyed selection ([OPT-ENDWIN] clamp / [OPT-FREQPICK] member pick / [OPT-PRECHECK-ADMIT] dominance) that disagrees with its own stamp, or an END_WINDOW asymmetry that is not the utf8 decline: $(grep '^FINDING .*encoding-keyed selection' "$WORKDIR/dd12ai.out" | head -1)"
    fi
    if grep -q '^EXTRACT-FAIL' "$WORKDIR/dd12ai.out" "$WORKDIR/dd12ai.err" 2>/dev/null; then
        bad "DD12a(i) extraction FAILED on at least one artifact (an anchor did not match -- see dd12ai.out/.err): $(grep '^EXTRACT-FAIL' "$WORKDIR/dd12ai.out" "$WORKDIR/dd12ai.err" 2>/dev/null | head -1)"
    elif [ "$PAIRS" -lt 200 ]; then
        bad "DD12a(i) only $PAIRS pairs compared — the population collapsed (floor 200)"
    elif [ "$NEXTPOS_BAD" -gt 0 ]; then
        bad "DD12a(i) $NEXTPOS_BAD pattern(s) did not carry exactly one next_pos residual per side — (a)'s non-empty-by-construction floor failed"
    elif [ "$WIDENS" -eq 0 ]; then
        bad "DD12a(i) the widens-under-utf8 bucket (dot/negated-class patterns) is EMPTY — the exemption is dead code, certifying nothing about the population it exists for"
    elif [ "$STRICT" -lt 150 ]; then
        bad "DD12a(i) only $STRICT pairs took the strict identity path (floor 150) — the widens exemption may be over-classifying"
    else
        # [silentred] the prior-form bucket is FLOORED at 1: `foo` is the
        # named witness (byte `run-pinned` vs utf8 `offset-set`), so a bucket
        # that reads 0 means the tier stopped classifying anything and the
        # pairs are being filed somewhere else (or the prior stopped keying).
        if [ "${PRIORFORM:-0}" -lt 1 ]; then
            bad "DD12a(i) the prior-keyed prefilter-form bucket is EMPTY — [FINDINGS] B1's byte-keyed prior no longer moves any DFA prefilter form under utf8, or the bucket's stamps read stopped matching; every pair it existed for is now classified elsewhere"
        fi
        # (a) non-vacuity, the ENTRY half [VLOOKBEHIND]: every row the seam
        # reader lists reached on its own side (derived, not a hand list),
        # and (b) presence symmetry per entry key.
        erows="$(sed -n 's/^ENTRYROWS=\([0-9]*\) .*/\1/p' "$WORKDIR/dd12ai.out")"
        ereached="$(sed -n 's/^ENTRYROWS=[0-9]* REACHED=\([0-9]*\)$/\1/p' "$WORKDIR/dd12ai.out")"
        if [ -z "$erows" ] || [ "${erows:-0}" -lt 15 ] || [ "$erows" != "$ereached" ]; then
            bad "DD12a(i) the derived entry floor: ${ereached:-?} of ${erows:-?} seam rows reached (floor 15 rows: 7 byte + 8 utf8 at stage 1) — unreached: $(grep '^ROWMISS' "$WORKDIR/dd12ai.out" | head -3 | tr '\n' ';')"
        else
            echo "  DD12a(i) derived entry floor: all $erows seam rows (every backend's) excised at least once on their own side"
        fi
        asym="$(sed -n 's/^ASYM_BAD=//p' "$WORKDIR/dd12ai.out")"
        if [ "${asym:-x}" != 0 ]; then
            bad "DD12a(i) (b) ${asym:-an unknown number of} pair(s) carry an entry on one side only, for an entry both backends have: $(grep '^FINDING .*asymmetric entry' "$WORKDIR/dd12ai.out" | head -1)"
        fi
        # (a) non-vacuity: every named region reached at least once.
        vac=0
        for k in utf_check_stamp advance encoding startpos_guard startpos_stamp startpos_attempt end_window end_window_stamp req_run_offset0 req_check req_why_stamp var_valid_call req_pick start_zero findings_stamp req_run_asym handoff_gate handoff_block handoff_stamp search_split cover_pick; do
            v="$(grep "^EXCISED $k=" "$WORKDIR/dd12ai.out" | grep -oE '[0-9]+$')"
            if [ "${v:-0}" -eq 0 ]; then
                bad "DD12a(i) region '$k' was never excised across the whole run — dead code, certifying nothing about it"
                vac=1
            fi
        done
        # [K82] (v) THE HANDOFF'S BOTH-SIDES POPULATION (K35): pairs whose byte
        # AND utf8 artifacts both hand off, so both gates were rewritten (and
        # each side's block, where it has one, excised).
        # Floored at 80% of the landing count (lane k82hbuild, 2026-10-05,
        # default ENC_MAX_BLOCKS: HANDOFF_BOTH_LANDING below).
        HANDOFF_BOTH_LANDING=13
        hboth="$(grep -oE '^HANDOFF_BOTH=[0-9]+' "$WORKDIR/dd12ai.out" | cut -d= -f2)"
        echo "  DD12a(i) handoff pairs excised on both sides: ${hboth:-?} (landing $HANDOFF_BOTH_LANDING)"
        # THE PRESENCE ORDER (presence_stmts): counted, and floored at the one
        # explicit witness that always reaches it, `ab(c)\1x` (K35; after review
        # r65 A `(?<=a)(b)\1x` states a run under byte only, `6162` at -1, and
        # utf8 none: the one-sided-run arm's pair, review r66 CHECK-2).
        pord="$(grep -oE '^PRESENCE_ORDER=[0-9]+' "$WORKDIR/dd12ai.out" | cut -d= -f2)"
        echo "  DD12a(i) presence-order pairs (members equal, statements removed from both sides): ${pord:-?} (floor 1)"
        if [ "${pord:-0}" -lt 1 ]; then
            bad "DD12a(i) no pair reached the presence-order normalization — the witness ab(c)\\1x (under --memfn=no-lone-byte) no longer has a run beside a presence test; re-aim the floor"
        fi
        # [KEEP] THE LONE TEST ON ONE SIDE ALONE (tuning.md §2.59): pairs compared
        # under --memfn=no-lone-byte on both sides. Floored at the explicit
        # witness `(?m)^a` (byte: a lone `a` in front of the attempt scan).
        lone="$(grep -oE '^LONE_ONE_SIDED=[0-9]+' "$WORKDIR/dd12ai.out" | cut -d= -f2)"
        echo "  DD12a(i) pairs with a lone test on one side alone, compared without it: ${lone:-?} (floor 1)"
        if [ "${lone:-0}" -lt 1 ]; then
            bad "DD12a(i) no pair has a lone test on one side alone — the witness (?m)^a no longer does; re-aim the floor"
        fi
        # [l3chk] THE ONE-SIDED RUN (review r66 CHECK-1, K35): pairs where one
        # encoding states a run and the other none, whose run-less presence
        # is covered by the run side's presence plus its run scan. Floored at
        # the two pairs that reach it at landing, `(?<=a)(b)\1x` and
        # `(?i)(?<=ab)(b)\1x` (byte a run, utf8 none); S3485 plants the
        # coverage test's red branch.
        RUN_ONE_SIDED_LANDING=2
        roside="$(grep -oE '^RUN_ONE_SIDED=[0-9]+' "$WORKDIR/dd12ai.out" | cut -d= -f2)"
        echo "  DD12a(i) one-sided-run pairs (a run on one encoding only, presence covered): ${roside:-?} (floor $RUN_ONE_SIDED_LANDING)"
        if [ "${roside:-0}" -lt "$RUN_ONE_SIDED_LANDING" ]; then
            bad "DD12a(i) only ${roside:-0} pair(s) reached the one-sided-run arm, floor $RUN_ONE_SIDED_LANDING — (?<=a)(b)\\1x / (?i)(?<=ab)(b)\\1x no longer state a run on one encoding only; re-aim the floor"
        fi
        # [u3k191b R-1] the fourth prior_form shape (the run-pick position),
        # counted and FLOORED so the admission can neither silently grow nor
        # vanish: witnesses `(?:cat|bat)s` and its lookbehind-hosting twin.
        PRIORRUNPOS_FLOOR=2
        prunpos="$(grep -oE '^PRIORRUNPOS=[0-9]+' "$WORKDIR/dd12ai.out" | cut -d= -f2)"
        echo "  DD12a(i) prior-keyed run-pick-position pairs (same cover form, only REQ_RUN's @ moves, byte side carries the ofsskip body; declared by the byte-rate stamps): ${prunpos:-?} (floor $PRIORRUNPOS_FLOOR)"
        pnegran="$(grep -oE '^PRIORRUNPOS_NEG_RAN=[0-9]+' "$WORKDIR/dd12ai.out" | cut -d= -f2)"
        pneg="$(grep -oE '^PRIORRUNPOS_NEG_ADMITTED=[0-9]+' "$WORKDIR/dd12ai.out" | cut -d= -f2)"
        if [ "${pnegran:-0}" -ne 1 ] || [ "${pneg:-1}" -ne 0 ]; then
            bad "DD12a(i) the run-pick-position admission's negative control failed (ran=${pnegran:-?}, admitted=${pneg:-?}): the same-shape divergence WITHOUT a byte-only prior stamp must be refused — the admission stopped reading the byte-rate stamp, or has no pair to build the control from"
        fi
        if [ "${prunpos:-0}" -lt "$PRIORRUNPOS_FLOOR" ]; then
            bad "DD12a(i) only ${prunpos:-0} pair(s) reached the prior-keyed run-pick-position admission, floor $PRIORRUNPOS_FLOOR — (?:cat|bat)s / (?:cat|bat)(?<=[cb]at|a{1,3}t)s no longer move only REQ_RUN's @ under the byte-only prior; re-aim the floor"
        fi
        if [ "${hboth:-0}" -lt $(( HANDOFF_BOTH_LANDING * 8 / 10 )) ] || [ "${hboth:-0}" -eq 0 ]; then
            bad "DD12a(i) only ${hboth:-0} pair(s) hand off under both encodings, floor $(( HANDOFF_BOTH_LANDING * 8 / 10 )) — the handoff region's comparison may be vacuous"
        fi
        # ---- [K50] THE GATE-REFINEMENT CLASS, and its guards ----------------
        # The named, dated exclusion class: an unanchored utf8 machine carries
        # K50's boundary gate, so `eqclasses` refines the byte-equivalence
        # partition by the encoding's character-start set and every table's
        # width, length and legend moves with it. Those pairs are NOT excused
        # into silence: `diff_is_data_only` requires their whole difference to
        # be COMMENT or TABLE text, which is a bar of the same kind as the one
        # they left (DD12a(i)'s claim is about CONTROL FLOW reaching the hot
        # path) and arguably sharper.
        #
        # Guards in BOTH directions, and the manifest carries the prose:
        #   - the manifest's rows must all still be swept and still be in the
        #     class (a row that stopped diverging, or stopped appearing in the
        #     corpus, is a STALE CLAIM and fails);
        #   - a pair in the class that is NOT in the manifest fails, so the
        #     class cannot silently grow;
        #   - the class is FLOORED, so it cannot silently shrink to nothing and
        #     leave the guards asserting over an empty set.
        #
# EXPIRY — [K50-NULLGATE]. When the gate narrows to patterns that can
        # match EMPTY at a mid-character position (the only ones that can
        # ANSWER there), every non-nullable machine loses the gate, its alphabet
        # stops being refined, and it RETURNS to the strict bucket. The manifest
        # shrinking to the genuinely-nullable set IS that expiry event: it will
        # fail loudly here, and the correct response is to re-derive the rows,
        # never to widen the class.
        #
        # [ntriage, 2026-09-08] "NOT SWEPT INTO IT THIS RUN" HAS TWO CAUSES,
        # AND THIS FILE ALREADY DISTINGUISHES THEM ELSEWHERE. The manifest is
        # derived from the WHOLE corpus (ENC_MAX_BLOCKS=0); a light local run
        # (the ENC_MAX_BLOCKS=250 default) compiles only the corpus's first
        # 250 ASCII blocks, so most manifest rows are legitimately absent
        # from a light run's own $WORKDIR/dd12ai.out for a reason that is
        # not staleness at all. §8.5's own K51 manifest (above in this file)
        # already has this exact problem and its own fix: a row is STALE
        # only when its pattern is no longer anywhere in the corpus; a row
        # whose pattern still exists but was not among the blocks THIS run
        # actually compiled is merely NOT REACHED IN THIS SLICE, printed as
        # information rather than scored a failure. Applied here the same
        # way — checked against `blocks.tsv` (this run's own compiled block
        # list, which IS ENC_MAX_BLOCKS-scoped) OR the three explicit
        # witnesses `main()` always appends regardless of ENC_MAX_BLOCKS.
        K50MAN="$ROOT_DIR/tests/codegen/manifests/k50_gate_refinement.txt"
        gate_bad=0
        if [ ! -f "$K50MAN" ]; then
            bad "DD12a(i) [K50] the gate-refinement manifest is missing at $K50MAN — the exclusion class has no named population"
            gate_bad=1
        else
            grep -v '^#' "$K50MAN" | grep -v '^[[:space:]]*$' | LC_ALL=C sort -u > "$WORKDIR/k50man.txt"
            grep '^GATEPAT ' "$WORKDIR/dd12ai.out" | sed 's/^GATEPAT //' | LC_ALL=C sort -u > "$WORKDIR/k50seen.txt"
            nman="$(wc -l < "$WORKDIR/k50man.txt" | tr -d ' ')"
            : > "$WORKDIR/k50_reachable.txt"
            while IFS= read -r row; do
                [ -z "$row" ] && continue
                case "$row" in
                    'a*'|'(?i)(?<=a)(b)\1x'|'(?<=a)(b)\1x')
                        printf '%s\n' "$row" >> "$WORKDIR/k50_reachable.txt"; continue ;;
                esac
                rowb64="$(printf '%s' "$row" | base64 | tr -d '\n')"
                if grep -q "^$rowb64	" "$WORKDIR/blocks.tsv" 2>/dev/null; then
                    printf '%s\n' "$row" >> "$WORKDIR/k50_reachable.txt"
                fi
            done < "$WORKDIR/k50man.txt"
            LC_ALL=C sort -u "$WORKDIR/k50_reachable.txt" -o "$WORKDIR/k50_reachable.txt"
            stale="$(comm -23 "$WORKDIR/k50_reachable.txt" "$WORKDIR/k50seen.txt" | head -5)"
            nstale="$(comm -23 "$WORKDIR/k50_reachable.txt" "$WORKDIR/k50seen.txt" | grep -c .)"
            nnotreached="$(comm -23 "$WORKDIR/k50man.txt" "$WORKDIR/k50_reachable.txt" | grep -c .)"
            [ "$nnotreached" -gt 0 ] && echo "  DD12a(i) [K50] $nnotreached manifest row(s) not reached in this slice (ENC_MAX_BLOCKS=$ENC_MAX_BLOCKS; the full sweep covers all $nman)"
            grew="$(comm -13 "$WORKDIR/k50man.txt" "$WORKDIR/k50seen.txt" | head -5)"
            if [ -n "$stale" ]; then
                bad "DD12a(i) [K50] $nstale manifest row(s) are STALE — reached this run (their pattern was among the compiled blocks) but not swept into the gate-refinement class. Either the pattern stopped diverging (which is [K50-NULLGATE] landing, or the gate silently ceasing to be built) — this is NEVER a truncation artifact, since only rows this run actually compiled are checked. Re-derive the rows deliberately; do NOT delete them to go green. First: $(printf '%s' "$stale" | head -1)"
                gate_bad=1
            fi
            if [ -n "$grew" ]; then
                bad "DD12a(i) [K50] $(comm -13 "$WORKDIR/k50man.txt" "$WORKDIR/k50seen.txt" | grep -c .) pair(s) entered the gate-refinement class WITHOUT a manifest row — the named exclusion cannot grow silently. First: $(printf '%s' "$grew" | head -1)"
                gate_bad=1
            fi
            if [ "$((GATE + GATEFORM))" -lt 10 ]; then
                bad "DD12a(i) [K50] the gate-refinement class holds only $((GATE + GATEFORM)) pair(s) (floor 10, measured 164 at full population, [ntriage] 2026-09-08) — it has collapsed. NOTE the floor is a tripwire, not the load-bearing guard: the staleness and unlisted-member guards above are together an EXACT set match against the manifest, which is what certifies this class at its post-narrowing size"
                gate_bad=1
            fi
            # The FORM sub-class is CEILINGED, not floored: it is the part of
            # the class where an artifact's emitted SHAPE moved rather than its
            # table dimensions, so it is the part a reader should watch. A
            # ceiling makes it loud if the wider alphabet starts moving more
            # forms than the 11 measured at full population ([ntriage]
            # 2026-09-08); the floor above already stops the whole class
            # vanishing.
            if [ "$GATEFORM" -gt 16 ]; then
                bad "DD12a(i) [K50] $GATEFORM pairs are in the FORM sub-class (ceiling 16, measured 11 at full population, [ntriage] 2026-09-08) — the wider alphabet is moving more emitted-form selections than it did; re-derive the manifest deliberately and read what moved before raising this"
                gate_bad=1
            fi
            nreached="$(wc -l < "$WORKDIR/k50_reachable.txt" | tr -d ' ')"
            [ "$gate_bad" -eq 0 ] && echo "  DD12a(i) [K50] gate-refinement class: $((GATE + GATEFORM)) pair(s) — $GATE differing in DATA only (comments, table dimensions and cells; never control flow) and $GATEFORM whose emitted FORM moved and which SAY SO in their own stamps; all $nreached of $nman manifest rows reached this slice swept and still in the class, no unlisted members"
        fi
        # ---- [K50] THE UNDECLARED-FORM EXCEPTION LIST, exactly matched ------
        # Eleven patterns (`\Z`, `\b`, `\B` shapes and their small
        # combinations; grew from 3-5 at the [ntriage] 2026-09-08 full-
        # population re-derivation — same mechanism, more spellings) whose
        # utf8 artifact selects a
        # DIFFERENT emitted form on an axis that carries NO STAMP — axis E, the
        # accept placement: with the extra class, whether a state's accept
        # varies by class changes, so `<m>_accepts_class` exists on one side
        # only. The tier above admits a moved form only when the artifact
        # DECLARES it, and these cannot declare it because the stamp family has
        # no member for axis E. **That gap is a FINDING, recorded in the
        # manifest and owed to whoever owns the stamp family** — it is not
        # something to paper over by widening the rule, so these are an EXACT
        # exception list instead: the set of still-diverging patterns must
        # EQUAL the manifest's UNDECLARED rows, member for member. One more or
        # one fewer and this fails.
        # [ntriage, 2026-09-08] SAME TRUNCATION FIX AS THE GATE CLASS ABOVE:
        # an exact match against the WHOLE manifest is only meaningful when
        # every manifest row was actually reachable this run. Restrict the
        # manifest side to the rows this run's own `blocks.tsv` (or the
        # three explicit witnesses) actually compiled before comparing.
        # NOTE: this is NOT `k50_reachable.txt` from the GATE class above —
        # that set was built by walking `k50man.txt`, which is `grep -v
        # '^#'`-filtered and therefore structurally EXCLUDES every
        # `#UNDECLARED` line; reusing it here would silently read every
        # UNDECLARED row as unreached regardless of `blocks.tsv` (measured:
        # exactly this bug, on the first draft of this fix — 0 of 11 read
        # reachable while 3 were visibly diverging in `k50strict.txt`,
        # which can only mean they compiled). Recomputed from
        # `k50undecl.txt` instead.
        grep '^#UNDECLARED ' "$K50MAN" 2>/dev/null | sed 's/^#UNDECLARED //' | LC_ALL=C sort -u > "$WORKDIR/k50undecl.txt"
        grep '^STRICTPAT ' "$WORKDIR/dd12ai.out" | sed 's/^STRICTPAT //' | LC_ALL=C sort -u > "$WORKDIR/k50strict.txt"
        : > "$WORKDIR/k50undecl_reachable.txt"
        while IFS= read -r row; do
            [ -z "$row" ] && continue
            case "$row" in
                'a*'|'(?i)(?<=a)(b)\1x'|'(?<=a)(b)\1x'|'(?i)(?<=ab)(b)\1x')
                    printf '%s\n' "$row" >> "$WORKDIR/k50undecl_reachable.txt"; continue ;;
            esac
            rowb64="$(printf '%s' "$row" | base64 | tr -d '\n')"
            if grep -q "^$rowb64	" "$WORKDIR/blocks.tsv" 2>/dev/null; then
                printf '%s\n' "$row" >> "$WORKDIR/k50undecl_reachable.txt"
            fi
        done < "$WORKDIR/k50undecl.txt"
        LC_ALL=C sort -u "$WORKDIR/k50undecl_reachable.txt" -o "$WORKDIR/k50undecl_reachable.txt"
        nundecl_notreached="$(comm -23 "$WORKDIR/k50undecl.txt" "$WORKDIR/k50undecl_reachable.txt" | grep -c .)"
        [ "$nundecl_notreached" -gt 0 ] && echo "  DD12a(i) [K50] $nundecl_notreached undeclared-form manifest row(s) not reached in this slice (ENC_MAX_BLOCKS=$ENC_MAX_BLOCKS; the full sweep covers all $(wc -l < "$WORKDIR/k50undecl.txt" | tr -d ' '))"
        if cmp -s "$WORKDIR/k50undecl_reachable.txt" "$WORKDIR/k50strict.txt"; then
            nundecl="$(wc -l < "$WORKDIR/k50undecl_reachable.txt" | tr -d ' ')"
            [ "$nundecl" -gt 0 ] && echo "  DD12a(i) [K50] undeclared-form exception list: $nundecl pattern(s) reached this slice, matched EXACTLY against the manifest — each selects a different accept placement (axis E) under utf8, on an axis with no stamp to declare it (see the manifest's own FINDING note)"
            DIVERGE_STRICT=0
        else
            bad "DD12a(i) [K50] the undeclared-form exception list does NOT match: of the manifest's $(wc -l < "$WORKDIR/k50undecl.txt" | tr -d ' ') pattern(s), $(wc -l < "$WORKDIR/k50undecl_reachable.txt" | tr -d ' ') were reached this run and this run diverged on $(wc -l < "$WORKDIR/k50strict.txt" | tr -d ' '). This list is EXACT over the REACHED subset, not a floor — a new member is a form change nobody has looked at, and a missing reached one is a claim that has expired. First difference: $(diff "$WORKDIR/k50undecl_reachable.txt" "$WORKDIR/k50strict.txt" | head -2 | tr '\n' ' ')"
            gate_bad=1
        fi
        if [ "$DIVERGE_STRICT" -eq 0 ] && [ "$vac" -eq 0 ] && [ "$gate_bad" -eq 0 ]; then
            ok "DD12a(i) the engine minus its named encoding-owned regions carries NO encoding conditional into the hot path: $STRICT strict-identity pairs, of which $((STRICT - GATE)) are byte-identical and $GATE differ ONLY in comment and table text ([K50]'s gate-refinement class, manifested and floored); $WIDENS widens-under-utf8 pairs correctly exempted; source-text comparison, darwin and linux alike"
        elif [ "$DIVERGE_STRICT" -gt 0 ]; then
            bad "DD12a(i) $DIVERGE_STRICT of $STRICT strict-identity pairs differ OUTSIDE the named encoding-owned regions — an encoding conditional reached the hot path (see dd12ai.out FINDING lines)"
            grep '^FINDING' "$WORKDIR/dd12ai.out" | head -10 | sed 's/^/    /' >&2
        fi
        echo "  DD12a(i) widens-under-utf8 pairs differing (expected — different automaton, not a defect): $DIVERGE_WIDENS of $WIDENS"
    fi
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
