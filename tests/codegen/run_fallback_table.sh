#!/usr/bin/env bash
# tests/codegen/run_fallback_table.sh — the FALLBACK TABLES' ARTIFACT-SIDE
# CHECK (docs/design/dec_fallback.md rev 2, §4.2 B0 item 11; §4.3a; §4.4;
# §4.5). Written at B0 (decfbB0b), BEFORE any table exists.
#
# =========================================================================
# INDEPENDENCE (learnings §3: a control must not share a source with what it
# controls). Every expectation below is HAND-WRITTEN from what today's
# compiler (42ab7c25 + B0) was observed to stamp, one witness at a time. The
# script never reads T1-T4, never reads the registry dump (`--list-axes`),
# and never reads a src/ function to learn a value. The ONE other source it
# reads is docs/spec/match_api.md §6.3's hand-written value sets, through the
# registry check's own extractors (tests/lib/spec_extract.sh — one
# implementation, moved there, not copied). Stamps are read from the
# ARTIFACT (the generated C), never from a flag or from the compiler's
# stderr.
#
# =========================================================================
# WHAT THIS DEFENDS. B replaces the fallback ladder's scattered derivations
# (`esel_of`, the PFLW ternary, `cx.size_term_why =`, `VM_PREFILTER_WHY`)
# with tables whose cells spell the stamps. The registry check's two SOURCE
# legs (axes_registry_check.sh: pcrec_engine_sel_name's returns, and the
# `cx.size_term_why =` chain) retire at B5 because from then on the token
# comes from a table cell and the leg's two sides would share the spelling
# function. They may retire ONLY behind the leg in section (b): the stamps
# every witness ACTUALLY EMITS, held to match_api.md's hand-written sets with
# K35 floors. It is green from B0, before anything moves, so a red at B5 is
# B's.
#
# THREE HALVES (§4.2 B0 item 11), plus B3's (e) (B2's (d) retired at B5):
#   (a) SEQUENCES — each witness's expected fallback-row sequence, read from
#       the trace build's `fallback` records (`-DPCREC_CAND_TRACE`, B1): one
#       `row@labels` per arrival, in arrival order, plus the post-row state
#       field a sabotage row targets on three witnesses; and the final
#       `admit`/`attrib`/`gate` record of one witness per row the corpus
#       reaches. Landed at B1 (decfbB1), hand-written from what B1's base
#       was observed to print.
#   (b) THE OBSERVED-STAMP LEG — each of the 9 `RX_ENGINE_SEL` and 7
#       `RX_UNROLL_K_WHY` values is stamped by at least one witness (the K35
#       floor, per value), and the OBSERVED set EQUALS the spec's set (both
#       directions: a value stamped that the spec does not list, and a value
#       the spec lists that no witness stamps).
#   (d) RETIRED at B5 (dec_fallback.md §4.2 B5, A's C5 precedent): B2's
#       both-derivations oracle ran every witness through the trace build in
#       both orders and failed on a `CANDORACLE` line. B3 retired its T1
#       arrival and notes sites, B4 its T2 admit and admit-listing sites, and
#       B5, which deleted the last old derivations (`esel_of`'s ternary, the
#       PFLW ternary, `cx.size_term_why =`, `VM_PREFILTER_WHY`'s SDR test),
#       the rest (`gate`, `stwhy`, `attrib`, `pfwhy`) with the oracle. What
#       holds each token to its old value from B5 on: (a)'s `gate`/`attrib`
#       records (hand-written) and the trace compare against the parent,
#       (b)'s ENGINE_SEL/UNROLL_K_WHY witnesses, (c)'s PFLW/PFWHY texts, and
#       scripts/emit_sweep.py's byte streams against the parent.
#   (e) THE DROP NOTES (B3): each size-cap rung that fires prints its
#       stderr note, in rung order, and a compile that drops nothing prints
#       none. The expected lines are HAND-WRITTEN in full (Frank's
#       2026-09-17 ruling's text), read off stderr, never off the table's
#       `note` cells. Landed at B3 (decfbB3), when the notes became a loop
#       over the fired record.
#   (c) `RX_VM_PREFILTER_LANG_WHY`'s six forms and `RX_VM_PREFILTER_WHY`,
#       each with a witness and its hand-written text. The two forms that
#       carry a BYTE figure (`size cap retry, exact N > M`, `... hybrid N >
#       M`) are compared by SHAPE with the cap literal and `N > M` checked
#       numerically: the byte figure moves on every emitted-text abi event,
#       and a full-text pin would go red on unrelated work. The NFA-state
#       form (`dfa overflow retry, exact nfa N`) is compared in FULL: N is
#       an NFA state count, stable under emitted-text changes.
#
# REFERENCE COMPILERS (built ONCE, here, the way run_size_term.sh builds its
# lowered compilers — source list from tests/lib/lib_srcs.sh, never a glob;
# hard-fail on an empty list). Three, because three witnesses have a natural
# population of ZERO at the shipped limits:
#   lowdfa   -DPCREC_MAX_AUTO_DFA_ELEMS=3000      overflowed-prefilter
#   lowsize  -DPCREC_MAX_VM_EMIT_CODE_BYTES=31920 -DPCREC_MAX_EMIT_BYTES=60000
#            -DPCREC_SIZE_TERM_THRESHOLD=10000    cap-rescue,
#                                                 size-model-declined
#   lowthr   -DPCREC_SIZE_TERM_THRESHOLD=1000     capacity-declined
#
# Usage: bash tests/codegen/run_fallback_table.sh
# Env:   PCREC (default <root>/build/pcrec), CC (tests/lib/cc_resolve.sh),
#        KEEP=1 keeps the workdir.
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
export LC_ALL=C

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
MATCHAPI="${MATCHAPI:-$ROOT_DIR/docs/spec/match_api.md}"
. "$ROOT_DIR/tests/lib/gen_timeout.sh"     # [K37] pcrec_run: every compile bounded
. "$ROOT_DIR/tests/lib/cc_resolve.sh"      # [MACPORT] a real GNU gcc (Apple's bare gcc is clang)
. "$ROOT_DIR/tests/lib/lib_srcs.sh"        # the library's source list
. "$ROOT_DIR/tests/lib/spec_extract.sh"    # the registry check's extractors, ONE implementation
export WATCHDOG_SECTION="fallbacktable"

WORK="$(mktemp -d "${TMPDIR:-/tmp}/fallbacktable.XXXXXX")"
cleanup() { [ -n "${KEEP:-}" ] || rm -rf "$WORK"; }
trap cleanup EXIT

pass=0; fail=0
ok()  { echo "PASS: $1"; pass=$((pass + 1)); }
bad() { echo "FAIL: $1" >&2; fail=$((fail + 1)); }

# stamp NAME FILE — the artifact's `#define RX_NAME "value"`, quotes stripped;
# empty when the artifact carries no such line. Anchored on the trailing
# space, so `VM_PREFILTER_WHY` never reads `VM_PREFILTER_LANG_WHY`.
stamp() { sed -n "s/^#define RX_$1 \"\(.*\)\"\$/\1/p" "$2" | head -1; }

# --- the reference compilers, built once ------------------------------------
lsrcs=$(pcrec_lib_srcs "$ROOT_DIR" | tr '\n' ' ')
if [ -z "$lsrcs" ]; then
    bad "the library source list is EMPTY: no reference compiler can be built (a glob that found nothing must not read as a pass)"
fi
build_ref() {   # build_ref NAME CFLAGS...  -> $WORK/pcrec_NAME
    local n="$1"; shift
    # shellcheck disable=SC2086
    $CC -O1 -std=gnu11 -I"$ROOT_DIR/lib" -I"$ROOT_DIR/src" "$@" \
        -o "$WORK/pcrec_$n" "$ROOT_DIR/cli/main.c" $lsrcs 2>"$WORK/ref_$n.err" \
        || echo "BUILDFAIL" > "$WORK/ref_$n.fail"
}
if [ -n "$lsrcs" ]; then
    build_ref lowdfa  -DPCREC_MAX_AUTO_DFA_ELEMS=3000 &
    build_ref lowsize -DPCREC_MAX_VM_EMIT_CODE_BYTES=31920 -DPCREC_MAX_EMIT_BYTES=60000 \
                      -DPCREC_SIZE_TERM_THRESHOLD=10000 &
    build_ref lowthr  -DPCREC_SIZE_TERM_THRESHOLD=1000 &
    wait
    for n in lowdfa lowsize lowthr; do
        if [ -e "$WORK/ref_$n.fail" ] || [ ! -x "$WORK/pcrec_$n" ]; then
            bad "the $n reference compiler failed to build: $(head -1 "$WORK/ref_$n.err")"
        else
            ok "the $n reference compiler built"
        fi
    done
fi
REF_lowdfa="$WORK/pcrec_lowdfa"; REF_lowsize="$WORK/pcrec_lowsize"; REF_lowthr="$WORK/pcrec_lowthr"

# --- (a)'s TRACE compilers, built once (B1) ----------------------------------
# The same source list and flags as above plus `-DPCREC_CAND_TRACE`, one per
# limit set (a) reads. Kept SEPARATE from the three reference compilers
# above: (b)/(c) read artifacts from untraced builds, so a trace build that
# moved a byte (scripts/emit_sweep.py --trace's own check) could not reach
# their verdicts.
if [ -n "$lsrcs" ]; then
    # -DPCREC_HARNESS on every trace build a `--harness=` lever is passed to
    # (seq-islnone's no-alt-island; since [FLAG-DEMOTE] C4 the
    # --harness=no-start-landing rows on trplain and trlowboth): a reference
    # build is not named `pcrec`, so the lever rule (tests/lib/lever_bin.sh)
    # cannot reroute it and a build without the define REFUSES the lever.
    build_ref trplain   -DPCREC_CAND_TRACE -DPCREC_HARNESS &
    build_ref trlowdfa  -DPCREC_CAND_TRACE -DPCREC_MAX_AUTO_DFA_ELEMS=3000 &
    build_ref trlowsize -DPCREC_CAND_TRACE -DPCREC_HARNESS -DPCREC_MAX_VM_EMIT_CODE_BYTES=31920 \
                        -DPCREC_MAX_EMIT_BYTES=60000 -DPCREC_SIZE_TERM_THRESHOLD=10000 &
    build_ref trlowboth -DPCREC_CAND_TRACE -DPCREC_HARNESS -DPCREC_MAX_VM_EMIT_CODE_BYTES=31920 \
                        -DPCREC_MAX_EMIT_BYTES=60000 -DPCREC_SIZE_TERM_THRESHOLD=10000 \
                        -DPCREC_MAX_AUTO_DFA_ELEMS=3000 &
    # (h)'s compiler, built here with the others: both emitted-byte limits down
    # to 1000, so that section (h)'s options (raise-only) can put one anywhere.
    build_ref forms     -DPCREC_CAND_TRACE -DPCREC_MAX_VM_EMIT_CODE_BYTES=1000 \
                        -DPCREC_MAX_EMIT_BYTES=1000 -DPCREC_SIZE_TERM_THRESHOLD=100000000 &
    wait
    for n in trplain trlowdfa trlowsize trlowboth; do
        if [ -e "$WORK/ref_$n.fail" ] || [ ! -x "$WORK/pcrec_$n" ]; then
            bad "the $n trace compiler failed to build: $(head -1 "$WORK/ref_$n.err")"
        else
            ok "the $n trace compiler built"
        fi
    done
fi
REF_trplain="$WORK/pcrec_trplain"; REF_trlowdfa="$WORK/pcrec_trlowdfa"
REF_trlowsize="$WORK/pcrec_trlowsize"; REF_trlowboth="$WORK/pcrec_trlowboth"

# compile WITNESS_ID COMPILER-KEY PATTERN [args...] — writes $WORK/ID.c; the
# pattern is passed via --pattern (never a positional file operand).
compile() {
    local id="$1" key="$2" pat="$3"; shift 3
    if [ "$key" = default ]; then
        pcrec_run "$PCREC" -p rx --features all "$@" -o "$WORK/$id.c" --pattern "$pat" \
            >/dev/null 2>"$WORK/$id.err"
    else
        local bin="REF_$key"; bin="${!bin}"
        pcrec_run "$bin" -p rx --features all "$@" -o "$WORK/$id.c" --pattern "$pat" \
            >/dev/null 2>"$WORK/$id.err"
    fi
}

# The overflowed-prefilter witness: an unrolled `(?:a|b)` ladder under a
# trailing `*` with 12 explicit copies. Under the shipped limits it is
# `selected`; under lowdfa the auto DFA attempt overflows AND the prefilter
# pair overflows after it. (Spelled out, not `{11}`: a counted repeat takes
# the SEL1 collapse route instead and stamps `collapsed-prefilter`.)
AB12=''; for _i in 1 2 3 4 5 6 7 8 9 10 11 12; do AB12="$AB12(?:a|b)"; done
OVFPF="(x)(?:a|b)*a${AB12#(?:a|b)}"

# =========================================================================
# (a) SEQUENCES — every witness's fallback rows, from the trace build
# =========================================================================
echo "== (a) sequences: each witness's fallback rows, in arrival order (the B1 trace) =="

# trace_sane LABEL RC TRACE-FILE — a trace-build compile must neither print a
# `CANDORACLE` line (one of §1.9's invariants failed: pcrec_fit_invariant_fail)
# nor die by a signal. B2-B4's (d) ran this leg on its own witness set; since
# B5 it rides every (a) compile, the suite's in-tree check of the invariants.
trace_sane() {
    if grep -q '^CANDORACLE' "$3"; then
        bad "$1: $(grep -m1 '^CANDORACLE' "$3" | tr '\t' ' ')"; return 1
    fi
    if [ "$2" -ge 128 ]; then bad "$1: died with rc $2"; return 1; fi
}

# --- the decline's trace build (r197 F9; the lever's until U3 step 4c) ------
# The one runner of the trace invariant `fit-decline-product` ("once
# decline-product fired, no later attempt is product-bearing", compile.c):
# the trace build WITH -DPCREC_HARNESS (the driver's trace line); the row is
# the default since U3 step 4. One witness, both arms that decline: `(?<=a{65535})x` (site A).
# REACH: the decline's own trace line (PCREC_DFA_BUILD_TRACE) must be there.
# What keeps the AUTO retry off the product is TWO mechanisms: the deny bit
# the row ORs in (`flags_or`), and the retry's `look-declined` analyses row
# (src/opt/select_engine.c), which excludes the DFA once a decline WHY is
# carried, so the product node's latched DFA choice is false. So S4429's
# plant (flags_or zeroed) is caught on the `--engine=dfa` arm only, where
# the engine is forced and the product is built again.
if [ -n "$lsrcs" ]; then
    build_ref trharn -DPCREC_CAND_TRACE -DPCREC_HARNESS
    if [ -e "$WORK/ref_trharn.fail" ] || [ ! -x "$WORK/pcrec_trharn" ]; then
        bad "the trharn (trace + harness) compiler failed to build: $(head -1 "$WORK/ref_trharn.err")"
    else
        for arm in auto dfa; do
            eng=(); [ "$arm" = dfa ] && eng=(--engine=dfa)
            PCREC_DFA_BUILD_TRACE=1 pcrec_run "$WORK/pcrec_trharn" -p rx --features all \
                "${eng[@]}" -o "$WORK/trharn_$arm.c" --pattern '(?<=a{65535})x' >/dev/null 2>"$WORK/trharn_$arm.trace"
            rc=$?
            if ! grep -q $'^DFABUILD\tdecline=product\tsite=lb$' "$WORK/trharn_$arm.trace"; then
                bad "lever trace [$arm]: the decline line is absent: the witness no longer reaches decline-product"
            elif trace_sane "lever trace [$arm] '(?<=a{65535})x'" "$rc" "$WORK/trharn_$arm.trace"; then
                ok "lever trace [$arm]: decline-product fired (site lb) and no later attempt was product-bearing (fit-decline-product held, rc $rc)"
            fi
        done
    fi
fi

# fseq ID TRACE-KEY RC EXPECTED PATTERN [args...]
# EXPECTED is the hand-written `row@labels > row@labels ...` sequence of the
# compile's `CANDTRACE fallback` records ("(none)": no arrival at all), RC
# `ok` or `refused`. A trace compiler that prints NO fallback record on a
# witness expected to arrive is a FAIL like any other mismatch: a record
# site that stopped printing reads as "(none)" and never as a pass.
# A pattern refused for its emitted bytes is run again at `min-size`, then at
# `max-speed` (docs/spec/tuning.md §5.5¶2): the three runs' rows are listed,
# each run ending in its `refuse@size`. One that no byte limit refused
# (seq-nodes, past the VM's node limit) has one run. After a DFA overflow the
# positions are gone through a second time, the one asked for first, with
# `drop-prefilter` in its place (limits.md §8.4¶5a, seq-ovfpfd).
fseq() {
    local id="$1" key="$2" erc="$3" want="$4" pat="$5"; shift 5
    local bin="REF_$key" rc got
    bin="${!bin}"
    pcrec_run "$bin" -p rx --features all "$@" -o "$WORK/$id.c" --pattern "$pat" \
        >/dev/null 2>"$WORK/$id.trace"
    rc=$?
    trace_sane "sequence $id [$key $* '$pat']" "$rc" "$WORK/$id.trace" || return
    got="$(awk -F'\t' '$1 == "CANDTRACE" && $2 == "fallback" { split($4, w, " ");
            s = s (s == "" ? "" : " > ") w[1] "@" $3 } END { print (s == "" ? "(none)" : s) }' \
            "$WORK/$id.trace")"
    if [ "$erc" = ok ] && [ "$rc" -ne 0 ]; then
        bad "sequence $id [$key $* '$pat']: refused (rc $rc), expected to compile; rows: $got"; return
    elif [ "$erc" = refused ] && [ "$rc" -eq 0 ]; then
        bad "sequence $id [$key $* '$pat']: compiled, expected a refusal; rows: $got"; return
    fi
    [ "$got" = "$want" ] && ok "sequence $id [$key $*]: $want" \
                         || bad "sequence $id [$key $* '$pat']: rows '$got', expected '$want'"
}
# fstate ID N FIELD=VALUE — the N-th fallback record (1-based) of witness ID's
# last fseq run carries the post-row state field FIELD=VALUE.
fstate() {
    local id="$1" n="$2" want="$3" got
    got="$(awk -F'\t' -v n="$n" '$1 == "CANDTRACE" && $2 == "fallback" && ++k == n { print $4 }' \
            "$WORK/$id.trace")"
    case " $got " in
        *" $want "*) ok "sequence $id record $n carries $want" ;;
        *) bad "sequence $id record $n: '$got' does not carry $want" ;;
    esac
}

# same_text ID1 ID2, same_said ID1 ID2 -- two witnesses' artifacts (the header's name aside), or their diagnostics, are the same.
same_text() {
    if [ -s "$WORK/$1.c" ] && cmp -s <(sed "s/$1/ID/g" "$WORK/$1.c") <(sed "s/$2/ID/g" "$WORK/$2.c"); then
        ok "sequence $1 ships $2's artifact, text for text"
    else
        bad "sequence $1 and $2: the artifacts differ, or there is none"
    fi
}
same_said() {
    local a b
    a="$(grep '^pcrec: ' "$WORK/$1.trace")"; b="$(grep '^pcrec: ' "$WORK/$2.trace")"
    if [ -n "$a" ] && [ "$a" = "$b" ]; then ok "sequence $1 says what $2 says"
    else bad "sequence $1 says '$a', $2 says '$b'"; fi
}

W_OVF='^(?:(?:a|b)*a(?:a|b){20})?$'          # the DFA overflows, then the prefilter
W_SEL1='(1{0,30}?[^]abc][^abc]){28,30}0+|a'   # the collapsed prefilter survives
W_LOOK='x(?!a)(?!b)(?!c)(?!d)(?!e)(?!f)(?!g)(?!h)(?!i)(?!j)(?!k)(?!l)(?!m)(?!n)(?!o)(?!p)(?!q)'
W_TOWER='(?:(?:(?:(?:(?:(?:a|b){41}){41}){41}){41}){41}){41}'
W_NEST8='((?:(?:(?:[^a]{1,2}|[^a]??|.{0,2}?)+){0,8}(){2,3}){1,2}){2,3}'
# [DEC-COLLAPSE-WASTE] (abi 69): a collapse rung is offered only where it can
# help, so W_OVF (nullable, not empty_admits: class (ii)), W_LOOK and OVFPF
# (no counted repeat: class (i)) now go straight to `sel1-drop`. The two
# witnesses below keep the rows a REAL collapse attempt fires: W_LOOKR's
# counted `y{2,3}` makes the collapse a different machine, which still
# overflows on the lookaheads (collapse, then drop); W_OVFNN is W_OVF made
# non-nullable, so its rung is taken under -fno-prefilter too (T2's
# overflow-drop at SEL1 scope, the force_off disjunct).
W_LOOKR="${W_LOOK}y{2,3}"
W_OVFNN='^(?:a|b)*a(?:a|b){20}$'
# T1 rows 3-4 ([SEL-1]), arrival label `overflow`
fseq seq-sel1c    trplain ok 'sel1-collapse@overflow'                          "$W_SEL1"
fstate seq-sel1c 1 'cr=1'
fseq seq-sel1cd   trplain ok 'sel1-collapse@overflow > sel1-drop@overflow'     "$W_LOOKR"
fstate seq-sel1cd 1 'latch=1/0'
fstate seq-sel1cd 2 'cr=0'
fstate seq-sel1cd 2 'latch=1/0'
fseq seq-ovfii    trplain ok 'sel1-drop@overflow'                              "$W_OVF"
fstate seq-ovfii 1 'cr=0'
fstate seq-ovfii 1 'latch=1/0'
fseq seq-look     trplain ok 'sel1-drop@overflow'                              "$W_LOOK"
fseq seq-sel1d    trplain ok 'sel1-drop@overflow'                              "$W_OVF" -fno-prefilter-collapse
fseq seq-fofsel1  trplain ok 'sel1-collapse@overflow'                          "$W_SEL1" --size-cap=refuse
fseq seq-nopfsel1 trplain ok 'sel1-collapse@overflow'                          "$W_OVFNN" -fno-prefilter
# [ENG-TDFA] U4d-iv: a VM-free search that does not fit is first declined (`decline-split`), then today's rungs run. The
# rows that watch one of those rungs alone deny the form.
fseq seq-split    trlowdfa ok 'decline-split@overflow > sel1-drop@overflow'    "$OVFPF"
fseq seq-ovfpf    trlowdfa ok 'sel1-drop@overflow'                             "$OVFPF" -fno-vm-free-search
# K278: the prefilter `sel1-collapse` kept is over the source limit at all three positions, and only then dropped
W_OVFPFD='\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}'
O_R='sel1-collapse@overflow > refuse@size'
fseq seq-ovfpfd   trplain ok "$O_R > $O_R > $O_R > sel1-collapse@overflow > drop-prefilter@size" "$W_OVFPFD" -e utf8
fstate seq-ovfpfd 8 'dd=1'
fstate seq-ovfpfd 8 'sdr=3'
fstate seq-ovfpfd 8 'restart=1'
fseq seq-ovfpfref trplain refused "$O_R"                                        "$W_OVFPFD" -e utf8 --size-cap=refuse
# U4d-iv and K278 in one compile: the VM-free search is dropped in EVERY run (each starts from the caller's own request), so
# the second round comes too, and the artifact is the denied build's, text for text.
W_SPLITWAIT='([A-Z])\p{L}{1,80}, \p{Lu}\p{L}{1,80}'
S_O="decline-split@overflow > $O_R"
fseq seq-splitwait trplain ok "$S_O > $S_O > $S_O > decline-split@overflow > sel1-collapse@overflow > drop-prefilter@size" "$W_SPLITWAIT" -e utf8
fstate seq-splitwait 12 'sdr=3'
fseq seq-splitdeny trplain ok "$O_R > $O_R > $O_R > sel1-collapse@overflow > drop-prefilter@size" "$W_SPLITWAIT" -e utf8 -fno-vm-free-search
same_text seq-splitwait seq-splitdeny
# ... and refused, it tells the denied build's refusal
fseq seq-splitref trplain refused "$S_O"                                        "$W_SPLITWAIT" -e utf8 --size-cap=refuse
fseq seq-splitrfd trplain refused "$O_R"                                       "$W_SPLITWAIT" -e utf8 --size-cap=refuse -fno-vm-free-search
same_said seq-splitref seq-splitrfd
# ... and where another position fits with its prefilter, that ships: the drop is never reached
fseq seq-ovfpfpos trplain ok 'sel1-collapse@overflow > unroll-rescue@size > refuse@size > sel1-collapse@overflow' '(\p{L}{1,160}) \p{Lu}' -e utf8
# r421 F1: there the islands are dropped while `drop-prefilter` waits, and the program without them (1,029 copies of 20
# words) has too many VM nodes, which no waiting row answers. The wait is noted where it began, so the second round runs
# and ships with the islands. Shipped limits: only the caller's own three options.
W_ISLWAIT='(?:(?:(?:(?:(?:eszycidpyop|eszyciumzgd|eszycipamnt|eszyciyyawo|eszyciixzhs|eszycidkaaa|eszyciuramv|eszycignxaq|eszycihyopr|eszycihlhvh|eszyciyojan|eszycirudfu|eszycixjdxk|eszycixwqnq|eszycivgjjs|eszycipqmsb|eszyciphxzm|eszycinvflr|eszyciwyvxl|eszycicovqd)\d){7}){7}){7}){3}\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}'
O_I='sel1-collapse@overflow > drop-islands@size > unroll-rescue@size'
fseq seq-islwait  trplain ok "$O_I > $O_I > $O_I > sel1-collapse@overflow > drop-prefilter@size" "$W_ISLWAIT" -e utf8 \
     --unroll=8 --max-emit-code-bytes=11000000 --max-emit-bytes=11000000
grep -q '^#define RX_VM_ALT_ISLANDS 1029$' "$WORK/seq-islwait.c" && ok "seq-islwait ships with its 1,029 islands" \
    || bad "seq-islwait: the artifact does not have its 1,029 islands"
# K281: a pattern that can never match is a DFA artifact even after an overflow, with no table to drop. 25,000 letters in
# a class put its text over the code limit: a size refusal, where `drop-premul` used to end in an internal error.
W_NEVER="$W_OVFPFD(?!a)a"
X25K="$(printf '%25000s' '' | tr ' ' x)"
fseq seq-never    trlowsize ok 'sel1-collapse@overflow'                         "$W_NEVER" -e utf8
fseq seq-neverbig trlowsize refused "$O_R > $O_R > $O_R"                        "$W_NEVER[$X25K]" -e utf8
# T1 rows 6-9 (the size-cap ladder), arrival label `size`
# RE-AIMED 2026-11-06 (lane altfix, the 303 triage): [RUN-POS-SET] stage 1
# shrank `(\p{Xwd})`'s tables under the cap (933,498 B), so the hybrid-drop
# witnesses `(\p{Xwd})`/`(\p{Xwd})x` fit with no rung. Their re-aims add two
# property branches: `(\p{Xwd}|\p{Nd}x|\p{Sc}y)` (hybrid 1,058,204 B, the
# prefilter drop) and its `x`-suffixed form (handoff first, then the
# prefilter at 1,060,847 B), each ~6% over the 1,000,000 B cap. note-premul's
# `[^\p{C}\p{M}\p{P}]` now fits after the anchored drop; `\p{L}` appended
# restores the second rung.
# [START-LANDING] SL2 (abi 74, lane sltri 2026-10-10): every utf8 size-rung
# witness in this file (`(\p{Xwd})`, `(\p{Xwd}{1,3})`, `\p{L}`, `(*UCP)(?i)[\dk]`,
# `[^\p{C}\p{M}\p{P}]`) is a FIT mover: by default it takes RECOVER's `landing`
# row, drops the reverse machine and fits with no rung. Each passes
# `--harness=no-start-landing` (masked, answer-neutral), which puts it back on the
# reverse pass, where it reaches its rung exactly as before.
fseq seq-pfcdrop  trplain ok 'drop-prefilter@size'                             '(\p{Xwd}|\p{Nd}x|\p{Sc}y)' -e utf8 --harness=no-start-landing -fno-vm-free-search
fstate seq-pfcdrop 1 'restart=1'
# seq-pfdrop holds row 6's deny bit (S648). Since [DEC-COLLAPSE-WASTE]
# `(\p{Xwd})` has no collapsible repeat, so row 6 is not offered with or
# without the bit and the old witness read the same either way (dectri,
# 2026-10-09). `(\p{Xwd}{1,3})` takes prefilter-collapse at shipped limits
# (gate-sizecap below); the bit must keep it to drop-prefilter alone.
fseq seq-pfdrop   trplain ok 'drop-prefilter@size'                             '(\p{Xwd}{1,3})' -e utf8 -fno-prefilter-collapse --harness=no-start-landing -fno-vm-free-search
fseq seq-pfc      trplain ok 'prefilter-collapse@size'                         '^(\p{Xwd}{1,12})?$' -e utf8 -fprefilter
# [SPAN-ARMS] merge of R1 onto E1+E2 (lane mrgmt, 2026-11-10): was '(?:a\K){2,}b'. R1's repeat
# rows and E2's zero-width rows compose to the necessary run `aab` (neither parent finds one), whose
# window pre-check adds ~670 B and puts the collapsed artifact 57 B over the trlowsize cap. The `\d`
# tail keeps the \K-in-repeat shape (run `aa`, ~700 B under after collapse on main and merged alike).
# [RUN-POS-SET] S2 landing (s2tri h3, abi 106): `\d` became a run position (`6161[30-39]`, a
# handoff and a wide verify: +743 B unrescued, 33,912 against the 31,920 cap), so collapse no
# longer fits and drop-prefilter followed. `.` carries no information and stays outside the run
# (the s2land precedent): run `aa` again, collapse alone fits (31,689 code, 231 under).
fseq seq-pfclow   trlowsize ok 'prefilter-collapse@size'                       '(?:a\K){2,}.'
fseq seq-pfcbcat  trlowsize ok 'drop-prefilter@size'                          '(\bcat\b)+' -e utf8 -fno-vm-free-search
# [OPT-REVEND] L2 (lane revbuild): was '(\bcat\b){2,}', whose hybrid body is `empty` and lost its
# whole-window pre-check to the walk deference (REQ_WHY "dominated", -705 B), landing under
# the lowsize cap; `\w\w` restores the overshoot that collapse cannot fix and the drop can.
# [MEASURE-SET] M0 (lane m0tri, 2026-10-21, abi 82): `\w\w` read 30,024 emitted
# code bytes after the drop against the 30,000 cap (was 29,945, 55 under): the
# RX_MEASURES and `.measures` lines moved every artifact's code count by 79.
# The witness's window is inherently narrow (the drop saves 146 bytes, so it fits
# only when the pre-drop size lies in 30,000..30,146); `[a-z]\d` (drop record
# 30,089, so about 29,943 after it: 57 under, the old witness's margin) is
# measured with the `trlowsize` reference compiler below on this tree. The next
# stamp that adds bytes to every artifact will move it again.
# [REQRUN-VM] (lane reqvm1, abi 91): the dropped (VM-only) artifact now carries the attempt
# loop's handoff code (30,089 before the drop, 30,710 after it, cap 30,000). Lane
# reqvm1rung's `drop-handoff` rung gives those rows up and the artifact fits again (the
# caller's own -fno-req-handoff artifact, byte for byte): the third row is that rung
# reached AFTER the prefilter drop, on the VM-only attempt loop that carries the rows.
# [SPAN-ARMS] merge (lane mrgmt, 2026-11-10): `(\bcat\b){2,}` now carries the composed run
# `catcat` (R1 repeat x E2 \b rows), +6 B of stamp on every attempt, past this window's margin;
# `(\bcats\b){2,}[a-z]\d\d` was the one hit of a 224-pattern sweep (word x repeat x tail) on the
# merged trlowsize, and reads the same three rows on main 3f46eba9b.
# [NEVERMATCH] (lane nmfix, 2026-11-12): the former witness `(\bcats\b){2,}[a-z]\d\d` can never
# match (no \b between `s` and `c`), so it now compiles to the DFA empty artifact and reads no
# rows. `\W` between the words can match and keeps the shape (VM-only attempt loop over the
# cap); `{2,4}` is the measured form (`{2,}` with a separator lands on `refuse@size`).
# [RUN-POS-SET] S2 landing (s2tri h3, abi 106): `\W` became a run position
# (`63617473[00-2f3a-405b-5e607b-7fc2-f4]`), and after all three rows the artifact read 31,941
# code bytes against 31,920 (refused). `.` keeps the run `cats` and the three rows (31,462 after
# the third, 458 under).
fseq seq-pfcd2    trlowsize ok 'prefilter-collapse@size > drop-prefilter@size > drop-handoff@size' '(\bcats\b.){2,4}[a-z]\d\d' -e utf8
fstate seq-pfcd2 2 'restart=1'
fstate seq-pfcd2 3 'restart=1'
# [REQRUN-VM] the `drop-handoff` rung BEFORE the prefilter drop, at the shipped caps: the
# hybrid carries the prefilter's re-entry, so the rung fires first; dropping it does not
# fit (here it grows the hybrid: the re-entry displaced a start-byte row), and the
# prefilter drop follows. Since abi 91 the mover census's one `dropped-hybrid-size` cell.
fseq seq-hodrop   trplain ok 'drop-handoff@size > drop-prefilter@size'          '(\p{Xwd}|\p{Nd}x|\p{Sc}y)x' -e utf8 -fno-vm-free-search
fstate seq-hodrop 1 'restart=1'
# ... and `--size-cap=refuse` denies it with the other degrading rows (S1714)
fseq seq-horef    trplain refused 'refuse@size'                                 '(\p{Xwd}|\p{Nd}x|\p{Sc}y)x' -e utf8 --size-cap=refuse -fno-vm-free-search
fseq seq-anch     trplain ok 'drop-anchored@size'                              '\p{L}' -e utf8 --harness=no-start-landing
fstate seq-anch 1 'sdr=1'
# [S636] DEFAULT-PATH witness for the drop-anchored row's `sets` cell (lane
# s636tri). Since [OPT-REVEND] L2 the machine drop is driven by the row's
# FIRED bit (`Ctx.anchored_dropped`), not by `size_drop_rung`, so that cell
# survives only as the ladder's ordinal and as the trace tuple's `sdr=`
# field: a plant keeping it moves no artifact byte and no answer (checked
# on this chain, byte-identical modulo the output basename), and the tuple
# is the one place it shows. `\p{L}` alone fits on `landing` (581,697 B), so
# the row is reached by a chain of three property classes at the default
# flags: 1,301,271 B with the machine (30% over the 1,000,000 B cap), 761,331
# B after the drop (24% under).
fseq seq-anchland trplain ok 'drop-anchored@size'                              '\p{N}\p{L}\p{Lu}' -e utf8
fstate seq-anchland 1 'sdr=1'
fseq seq-premul   trlowboth ok 'drop-anchored@size > drop-premul@size'         '(*UCP)(?i)[\dk]' -e utf8 --harness=no-start-landing
# [LANDWALK] `drop-landmark-walk` (p1build, 2026-10-29): the walk's artifact (ML and the
# inline verify's tables) is 63,691 B against trlowsize's 60,000 B cap; without the walk
# 41,155 B, so the one rung fits it and `drop-anchored` is never asked.
W_LWSIZE='(?:ab|cd|ef|gh|ij|kl|mn|op|qr|st|uv|wx|yz)+(?:AB|CD|EF|GH)+@x'
fseq seq-lwdrop   trlowsize ok 'drop-landmark-walk@size'                        "$W_LWSIZE"
fseq seq-lwref    trlowsize refused 'refuse@size'                               "$W_LWSIZE" --size-cap=refuse
# `walker-tables` (lanes walkfix and walkfin, 2027-01-02): a walk with no more `switch`es than
# PCREC_WALK_MAX_SWITCHES in an artifact over a limit. Nine words in capitals behind `.*` have 45, and with runs of up to 60 bytes beside them they are 35 KB of
# code there against trlowsize's 31,920, and as tables of labels less than that. The row gives no
# part up: `--size-cap=refuse` ships it, no stamp names it, and under the lever, which writes the
# tables at once, no row fires. With a group the walk is the VM's prefilter, and the row keeps
# that: at the shipped limits the same nine words beside 820 groups, which the abi-124 text had
# as a hybrid too. Two hundred words have more `switch`es, and no row is asked (review r458 F3).
W_NINE='HOTFIX|ALARM|BREACH|CRASH|DENIED|ERROR|FATAL|GLITCH|PANICKED'
W_WALK="^(?:.*(?:$W_NINE)|\n(?:.{1,60}\n)*)"
W_CAPS="$(python3 -I -c 'import random
r = random.Random(11); U = "ABCDEFGHIKLMNOPRSTUVWXYZ"; w = {}
while len(w) < 200: w["".join(r.choice(U) for _ in range(r.randint(4, 9)))] = 1
print("^.*(?:%s)" % "|".join(w))')"
W_GROUPS="$(python3 -I -c 'print("|".join(["(a)"] * 820))')"
fseq seq-wktab    trlowsize ok 'walker-tables@size'                            "$W_WALK"
fseq seq-wktabref trlowsize ok 'walker-tables@size'                            "$W_WALK" --size-cap=refuse
fseq seq-wktablev trlowsize ok '(none)'                                        "$W_WALK" --harness=no-walker-switch
fseq seq-wktabdfa trlowsize ok 'walker-tables@size'                            "$W_WALK" --engine=dfa
fseq seq-wktabvm  trplain ok 'walker-tables@size'                              "^.*(?:$W_NINE|$W_GROUPS)"
fseq seq-wkmany   trplain ok '(none)'                                          "$W_CAPS" --size-cap=refuse
# Review r458 F1: a `switch` of three or four ways is more code than the state had up to abi 124, so these two
# (1,000 and more `switch`es) were over the limit and went to the VM. By tables they are 295 and 277 KB of code.
fseq seq-wkthree  trplain ok '(none)'  '^(?:(?:a|b)*a(?:a|b){10}c|d(?:a|b)*a(?:a|b){8}c|e(?:a|b)*a(?:a|b){7}c|f(?:a|b)*a(?:a|b){5}c)' --engine=dfa
fseq seq-wkfour   trplain ok '(none)'  '^(?:[a-c]*(?:a[a-c]{6}w|b[a-c]{6}x)|h(?:a|b)*a(?:a|b){8}c)' --engine=dfa
fseq seq-premuls  trlowsize ok 'drop-anchored@size > drop-premul@size'         '(*UCP)(?i)[\dk]' -e utf8 --harness=no-start-landing
# [FLAG-DEMOTE] R-6 (lane flagtri): a LADDER-WRITTEN internal key reaches a
# compound part only through the part compile's `xdeny` (compound.c
# part_compile; the lever and the dial reach it by other routes, the harness
# record and `o = *parent`). On trlowsize's caps this split compound meets the
# shell ladder's `drop-premul` (writes x0) with a part compile AFTER it: the
# part must read x0 and not fire its own `drop-premul` again (a plant that
# drops the carrier adds one `drop-premul@size` record here; the shipped
# artifact does not move, so the trace is the one output). Sabotage S4570.
# `-fno-one-pass-caret` (tuning.md §2.64): searched in one pass it is no compound.
fseq seq-cmppart  trlowsize ok 'drop-premul@size > refuse@size > drop-premul@size > refuse@size > decline-dfa-size@size' '^[ab]*a[ab]{8}|z$' -fno-one-pass-caret
# [K177] `decline-dfa-size` (lane k177fix, 2026-12-06): at the SHIPPED caps an
# auto DFA artifact still over the 1,000,000 B total cap after its own rungs
# (1,071,146 B with the premultiplied table dropped) is declined to the VM
# (~24 KB); the retry disables the DFA (dd=1). `--engine=dfa` and
# `--size-cap=refuse` keep the refusal (the caller's demand; the degrading
# rows' switch). Before the row the plain compile refused after drop-premul.
W_DECL='[ab]*a[ab]{13}c?d?e?f?'
fseq seq-decl     trplain ok 'drop-premul@size > decline-dfa-size@size'         "$W_DECL"
fstate seq-decl 2 'dd=1'
fseq seq-decldfa  trplain refused 'drop-premul@size > refuse@size > refuse@size > drop-premul@size > refuse@size'              "$W_DECL" --engine=dfa
fseq seq-declref  trplain refused 'refuse@size'                                 "$W_DECL" --size-cap=refuse
# [K177, r183 CHK-1] the declined artifact's ENGINE_WHY, read: the refused
# figure (total bytes, over the 1,000,000 B cap), the cap, and the offset suffix.
# A row that lost FIT_CARRY_SIZEWHY, or a broken snprintf, reads another text here.
fwhy() {
    local id="$1" want="$2" got
    got="$(stamp ENGINE_WHY "$WORK/$id.c")"
    if printf '%s
' "$got" | grep -Eq -- "$want"; then ok "stamp $id: ENGINE_WHY '$got'"
    else bad "stamp $id: ENGINE_WHY '$got' does not match /$want/"; fi
}
fwhy seq-decl '^dfa over the emitted-size cap: [0-9]+ bytes \(limit 1000000\) at pattern offset 0$'
# PCREC_MAX_ATTEMPT_DFA_CELLS (ruling R-11, lane walkfix, 2027-01-02): the DFA that tries one start at a
# time is declined by its states times (classes + 24, 36 at the least), before it is written. 465 words of ordinary
# letters behind `.*` are under 111,000, 466 have 111,350; 3,101 states of three classes are 36 each. What leaves
# the machine as it is is not asked: no drop-premul (seq-cellout), no unroll ladder (seq-cellunr).
W_LOW() { python3 -I -c 'import random, sys
r = random.Random(11); L = "abcdefghiklmnoprstuvwxyz"; w = {}
while len(w) < int(sys.argv[1]): w["".join(r.choice(L) for _ in range(r.randint(4, 9)))] = 1
print("|".join(w))' "$1"; }
fseq seq-cellin   trplain ok '(none)'                                          "^.*(?:$(W_LOW 465))"
fseq seq-cellout  trplain ok 'decline-dfa-size@size'                           "^.*(?:$(W_LOW 466))"
fwhy seq-cellout '^dfa over the emitted-size cap: 111350 cells \(limit 111000\) at pattern offset 0$'
fseq seq-cellfew  trplain ok 'decline-dfa-size@size'                           '^(?:.{1,3100}\n)*'
fwhy seq-cellfew '^dfa over the emitted-size cap: 111636 cells \(limit 111000\) at pattern offset 0$'
# the same unit in the stamp of a declined lookaround DFA (review r458 F9)
fseq seq-celllook trplain ok 'decline-product@size'                            '^(?:a(?!bb)|b)*a[ab]{10}' --max-lookaround-dfa-cells=90000000
fwhy seq-celllook '^lookaround DFA: emitted size 147420 > 111000 cells at pattern offset 0$'
fseq seq-cellup   trplain ok '(none)'                                          "^.*(?:$(W_LOW 466))" --max-attempt-dfa-cells=111350
fseq seq-celldfa  trplain refused 'refuse@size'                                "^.*(?:$(W_LOW 466))" --engine=dfa
fseq seq-cellunr  trplain refused 'refuse@size'                                '^(?:.{1,3100}\n)(?>aa){8,}?c' --size-cap=refuse
fseq seq-cellref  trplain refused 'refuse@size'                                "^.*(?:$(W_LOW 466))" --size-cap=refuse
fseq seq-cellvm   trplain ok 'drop-prefilter@size'                             "^.*($(W_LOW 466))" -fno-vm-free-search
fseq seq-cellucp  trplain ok 'decline-dfa-size@size'                           '(*UCP)^\p{L}{2,5}$' -e utf8
# [K177, r183 CHK-2 and CON-1] 59 random eight-letter words under trlowsize
# (VM code cap 31,920 B, total 60,000 B): the DFA is over the total cap after
# its own rungs, so it is declined; the VM is then over the CODE cap, and
# drop-handoff then drop-islands cannot fit it either. One witness for the
# ladder's order decline > handoff > islands, and for the refusal text after a
# decline: the figure and cap are the VM artifact's own (code bytes against the
# code cap, limits.md section 8.4 paragraph 4), never the declined DFA's.
W_DECLBOTH='kemubcrd|lsbqgbcn|nchcrnbs|dhuusbss|mbhbrejn|erdsjrvf|dssugldr|wcsbtgpv|rnykosol|jhzfwyhc|sjqpkxoj|tcdqnfyk|epnbvcyr|szkkwltp|szoccipw|vcbxwjus|vojwmvla|olftdpbg|yjexhmmp|cfomrien|riwnlvmh|ecfehvha|psfijaen|rltskewq|tuvxboyv|zrmmmmdp|umbgcgof|dktbdase|rdltacgt|meuiltlp|ddpoppjc|edxkxipw|fqagqlew|rayqjucw|iqlflyhr|ryqkuhtz|zygzhmxz|hgqplxaa|zipigwtl|ozxllchd|hpgkgptt|apulzucv|dmzwygpf|nzukczxm|omxcxffe|aesozuet|tpvlerre|aazxudqx|enggaigj|qhyskirn|ebxlovsq|nqereqqa|oyftayze|feptxdrb|kvqqrpzy|drbhgiby|dqorayco|ktqtqgwi|oqrzpqhw'
fseq seq-declboth trlowsize refused 'drop-anchored@size > drop-premul@size > decline-dfa-size@size > drop-handoff@size > drop-islands@size > refuse@size > drop-anchored@size > decline-dfa-size@size > drop-handoff@size > drop-islands@size > refuse@size > drop-anchored@size > drop-premul@size > decline-dfa-size@size > drop-handoff@size > drop-islands@size > refuse@size' "$W_DECLBOTH"
frefmsg() {
    local id="$1" want="$2"
    if grep -Eq -- "$want" "$WORK/$id.trace"; then ok "refusal $id: text matches /$want/"
    else bad "refusal $id: text does not match /$want/: $(grep -m1 'pattern too large' "$WORK/$id.trace" | cut -c1-200)"; fi
}
frefmsg seq-declboth 'pattern too large: [0-9]+ bytes of emitted code \(limit 31920\)'
# [K179] the NFA state cap is an OVERFLOW arrival (nfa.c writes [SEL-1]'s
# record), so the existing overflow rows decline it under auto: `a{0,65535}b`
# builds more than PCREC_MAX_NFA_STATES (131,072) states. `--engine=dfa` and
# `-fprefilter` keep the refusal (the rows' eligibility, `fit_sel1_eligible`).
W_NFAOVF='a{0,65535}b'
# r186 F1: the collapse rung builds the count-collapsed NFA DIRECTLY (the exact
# one just crossed the cap), so the collapse rung succeeds on its first try and
# the artifact ships the collapsed prefilter; `-fno-prefilter-collapse` denies
# the rung and the prefilter is dropped (sel1-drop alone).
fseq seq-nfaovf   trplain ok 'sel1-collapse@overflow'                           "$W_NFAOVF"
fstate seq-nfaovf 1 'cr=1'
fseq seq-nfaovfd  trplain ok 'sel1-drop@overflow'                               "$W_NFAOVF" -fno-prefilter-collapse
fseq seq-nfadfa   trplain refused 'refuse@overflow'                             "$W_NFAOVF" --engine=dfa
fseq seq-nfapf    trplain refused 'refuse@overflow'                             "$W_NFAOVF" --engine=vm -fprefilter
fwhy seq-nfaovf '^dfa overflowed: >131072 NFA states at pattern offset 0$'
nfa_pf() {   # id want-ENGINE_SEL want-VM_PREFILTER [flag]
    local id="$1" wsel="$2" wpf="$3"; shift 3
    if ! compile "$id" trplain "$W_NFAOVF" "$@"; then bad "$id: the compile refused: $(head -1 "$WORK/$id.err")"; return; fi
    local gs gp; gs="$(stamp ENGINE_SEL "$WORK/$id.c")"; gp="$(stamp VM_PREFILTER "$WORK/$id.c")"
    [ "$gs/$gp" = "$wsel/$wpf" ] && ok "$id: ENGINE_SEL/VM_PREFILTER is $gs/$gp" \
                                 || bad "$id: ENGINE_SEL/VM_PREFILTER is $gs/$gp, expected $wsel/$wpf"
}
nfa_pf nfapf-def  collapsed-prefilter hybrid
nfa_pf nfapf-deny overflowed-dfa      none   -fno-prefilter-collapse
# [K179] the refusal text after a decline is the VM's own when the VM is over a
# cap too (a 40,000-word alternation: more than 131,072 NFA states AND VM
# nodes), never the NFA's: the pattern is an .rxt (over one argv string's size).
# Its 599,999 bytes are over the shipped code limit by themselves (K154), and an
# entry refusal reaches neither cap: both size limits are raised out of the way.
python3 -I -c '
import random
random.seed(1)
ws = ["".join(random.choice("abcdefghijklmnop") for _ in range(14)) for _ in range(40000)]
print("target rx = t\npattern " + "|".join(ws) + "\nname t")' > "$WORK/nfaboth.rxt"
pcrec_run "$REF_trplain" --features all --max-emit-code-bytes=1000000000 --max-emit-bytes=1000000000 -o "$WORK/nfaboth.c" "$WORK/nfaboth.rxt" >/dev/null 2>"$WORK/nfaboth.trace"
nb_rc=$?
if [ "$nb_rc" -ne 0 ] && grep -q 'VM exceeds 131072 emitted nodes' "$WORK/nfaboth.trace" \
   && ! grep -q 'NFA exceeds' "$WORK/nfaboth.trace"; then
    ok "refusal nfaboth: the VM's own text after the NFA-cap decline"
else
    bad "refusal nfaboth: rc $nb_rc, text: $(grep -m1 'pattern too large' "$WORK/nfaboth.trace" | cut -c1-200)"
fi
# [RUN-POS-SET] K139 `drop-islands` (altbuild2, 2026-11-06): 24 random eight-letter words
# under --engine=vm take one alternation island and are over trlowsize's 31,815 B code
# cap with it; without it the chain is 29,750 B code (31,218 B total), so the one rung
# fits it. The retry IS the caller's own --harness=no-alt-island artifact (run_island_tests.sh
# section 11 asserts that byte identity at the shipped caps).
# [RUN-POS-SET] S2 landing (s2tri h3, abi 106): the union is now a run of eight SET positions
# then `Z`, so the VM carries handoff rows and a wide verify: the 24-word chain read 33,473 code
# bytes (30,087 before) and refused even under --harness=no-alt-island. Re-scaled to the first 19 words:
# with islands 33,469 (32,911 without the handoff), the chain 31,694 (31,136 without it). The
# ladder takes drop-handoff (4a) first and, still over, drop-islands; once 4a fired the rows stay
# dropped (limits.md 8.4p2b), so the shipped artifact is --harness=no-alt-island -fno-req-handoff's.
W_ISLSIZE='(?:bckwnzmr|bgkkxcjd|daqfpxov|euekpgvt|hvtzepji|jpcvyitf|jxyaooxu|ljekxczs|mcplkiyf|nmumjiom|owkoozyc|pozcfzhe|psqnmhjj|qusgoefb|rxigcspz|rzhcueik|uruhmgzj|uzairawu|vkjcrulv)Z'
fseq seq-isldrop  trlowsize ok 'drop-handoff@size > drop-islands@size'          "$W_ISLSIZE" --engine=vm
fseq seq-islref   trlowsize refused 'refuse@size'                               "$W_ISLSIZE" --engine=vm --size-cap=refuse
fseq seq-islnone  trlowsize ok '(none)'                                         "$W_ISLSIZE" --engine=vm --harness=no-alt-island
# r294 F2: where EVERY factor is stopped at the VM-node limit, `drop-handoff`
# changes nothing the limit counts, so it is not asked: it cost a whole ladder,
# six more VM attempts (one per factor), up to 43 s on a 400 KB pattern. The
# islands row does change the count, and restarts the ladder once.
W_NODES="$(python3 -I -c 'b="(?:a|bc)defghijklmnopqrstuvwxyzabcdefghijkl"
for _ in range(12): b="(?:%s|y)+" % b
print("(?:a|ab){9}needle" + b)')"
T5='size-term-trial@size > size-term-trial@size > size-term-trial@size > size-term-trial@size > size-term-trial@size'
fseq seq-nodes    trplain refused "$T5 > drop-islands@size > $T5 > refuse@size" "$W_NODES" --engine=vm \
    --max-emit-code-bytes=4000000000 --max-emit-bytes=4000000000
# The same with an end mark and its forced prefilter: `drop-end-mark` saves no VM
# node, so past the node limit it is not asked (a wasted ladder run).
fseq seq-nodesmark trplain refused "$T5 > drop-islands@size > $T5 > refuse@size" "$W_NODES"'(\s+){2}$' --engine=vm -fprefilter \
    --max-nfa-states=100000000 --max-emit-code-bytes=4000000000 --max-emit-bytes=4000000000
# [RUN-POS-SET] K139 at the SHIPPED caps, the rung's place (review r5 altcode
# EMIT-2, lane altfix): `drop-islands` is the LAST VM rung before `refuse`,
# since an island is worth ~140x on a wide alternation against the prefilter's
# ~4x. N random eight-letter words (seed 11, so the list is the fixture)
# captured and followed by `\d+` make a hybrid over the 1,000,000 B cap. At
# 400 words the prefilter drop alone fits it, so the island is kept (it was
# dropped first, at ~140x the work, before EMIT-2); at 1,000 the prefilter
# drop is not enough (code 524,805 B against 500,000) and the islands go next.
W_KWORDS() { python3 -I -c 'import random,string,sys
random.seed(11)
w=["".join(random.choice(string.ascii_lowercase) for _ in range(8)) for _ in range(1000)]
sys.stdout.write("("+"|".join(w[:int(sys.argv[1])])+")\\d+")' "$1"; }
fseq seq-isl400   trplain ok 'drop-prefilter@size'                             "$(W_KWORDS 400)" -fno-vm-free-search
# [RUN-POS-SET] S2 landing (s2tri h3, abi 106): the union then `\d` is a set-form run, so the
# VM-only attempt loop carries handoff rows and 4a fires after the prefilter drop (sizes +58 B).
fseq seq-isl1000  trplain ok 'drop-prefilter@size > drop-handoff@size > drop-islands@size' "$(W_KWORDS 1000)" -fno-vm-free-search
# T1 row 2 (the size term's trial catch), label `size`: a trial stopped by a size
# limit. The VM-node limit is one (K196), so with the code cap raised until no
# attempt passes 3x of it the same three trials are caught under the same label.
# The label `other` (S647): a refusal no size limit explains, met by a smaller K that got past the stop the default
# attempt met. Here it is the mixed `${...}` default, checked after the program. The row is asked and the ladder goes
# on, so the refusal reported is the first run's size refusal; without the label the compile ends at the first such
# trial and reports the `${...}` text instead.
fseq seq-trial    trplain ok 'size-term-trial@size > size-term-trial@size > size-term-trial@size' \
                  "$W_TOWER" --engine=vm --max-emit-code-bytes=400000000
fseq seq-early    trplain ok 'size-term-trial@size > size-term-trial@size > size-term-trial@size' \
                  "$W_TOWER" --engine=vm
fseq seq-trialother trplain refused 'size-term-trial@size > size-term-trial@size > size-term-trial@size > size-term-trial@other > size-term-trial@other > drop-handoff@size > size-term-trial@size > size-term-trial@size > size-term-trial@size > size-term-trial@other > size-term-trial@other > drop-islands@size > size-term-trial@size > size-term-trial@size > size-term-trial@size > size-term-trial@other > size-term-trial@other > refuse@size > size-term-trial@size > size-term-trial@size > size-term-trial@size > size-term-trial@other > size-term-trial@other > drop-handoff@size > size-term-trial@size > size-term-trial@size > size-term-trial@size > size-term-trial@other > size-term-trial@other > drop-islands@size > size-term-trial@size > size-term-trial@size > size-term-trial@size > size-term-trial@other > size-term-trial@other > refuse@size > size-term-trial@size > size-term-trial@size > size-term-trial@size > size-term-trial@other > size-term-trial@other > drop-handoff@size > size-term-trial@size > size-term-trial@size > size-term-trial@size > size-term-trial@other > size-term-trial@other > drop-islands@size > size-term-trial@size > size-term-trial@size > size-term-trial@size > size-term-trial@other > size-term-trial@other > refuse@size' "$W_TOWER"'${v:-a${w}}' --engine=vm
frefmsg seq-trialother 'pattern too large: at least [0-9]+ bytes of emitted code'
# K=8 is 358,311 code bytes, under 3 x 130,000, but it and K=6 pass 3 x 60,000 of source, so both stop; K=4 to 1
# finish and are over the total cap. The backreferences keep the prefilter and the handoff out of the program; the
# stopped final attempt has drop-islands asked as seq-earlyref's does.
W_NEST8R="$W_NEST8$(printf '(?:.\\1)%.0s' 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20)"
fseq seq-trialref trlowsize refused 'size-term-trial@size > drop-islands@size > size-term-trial@size > refuse@size > size-term-trial@size > drop-islands@size > size-term-trial@size > refuse@size > size-term-trial@size > drop-islands@size > size-term-trial@size > refuse@size' \
                  "$W_NEST8R" --max-emit-code-bytes=130000
# the same stop on a compile that ends refused: `drop-islands` is asked as if the stopped program had islands (it is IN
# the program, and the attempt never stamped it), which costs one more run of the ladder and no answer
fseq seq-earlyref trlowsize refused 'size-term-trial@size > size-term-trial@size > size-term-trial@size > drop-islands@size > size-term-trial@size > size-term-trial@size > size-term-trial@size > refuse@size > size-term-trial@size > size-term-trial@size > size-term-trial@size > drop-islands@size > size-term-trial@size > size-term-trial@size > size-term-trial@size > refuse@size > size-term-trial@size > size-term-trial@size > size-term-trial@size > drop-islands@size > size-term-trial@size > size-term-trial@size > size-term-trial@size > refuse@size' "$W_NEST8"
# T1 row 10 (refuse) under every label it is asked on
fseq seq-refovf   trplain refused 'refuse@overflow'                            '(?:ab){0,16000}' --engine=dfa
fseq seq-refsize  trplain refused 'refuse@size'                                '(\p{Xwd}|\p{Nd}x|\p{Sc}y)' -e utf8 --size-cap=refuse --harness=no-start-landing -fno-vm-free-search
fseq seq-refother trplain refused 'refuse@other'                               '\A*'
fseq seq-refpf    trplain refused 'refuse@other'                               "$W_OVF" -fprefilter
# no arrival at all
fseq seq-none     trplain ok '(none)'                                          '(a)b'
fseq seq-nonevm   trplain ok '(none)'                                          "$W_OVF" --engine=vm

# frec ID TRACE-KEY SLOT WANT PATTERN [args...] — the LAST `SLOT` record of
# the compile (the final attempt's) reads `route|row-field` == WANT. The
# other three slots B4/B5 hold to their parent (`admit` = T2's row and
# verdict, `attrib` = the ENGINE_SEL token and the row whose cell gave it,
# `gate` = T3's row and PFLW), one witness per row the corpus reaches. Since
# B4 (`admit`) and B5 (`attrib`, `gate`) each record prints the WALK's row,
# so these hand-written rows check the walks directly.
frec() {
    local id="$1" key="$2" slot="$3" want="$4" pat="$5"; shift 5
    local bin="REF_$key" got
    bin="${!bin}"
    pcrec_run "$bin" -p rx --features all "$@" -o "$WORK/$id.c" --pattern "$pat" \
        >/dev/null 2>"$WORK/$id.trace"
    trace_sane "record $id [$key $slot $* '$pat']" "$?" "$WORK/$id.trace" || return
    got="$(awk -F'\t' -v s="$slot" '$1 == "CANDTRACE" && $2 == s { x = $3 "|" $4 } END { print x }' \
            "$WORK/$id.trace")"
    [ "$got" = "$want" ] && ok "record $id [$key $slot $*]: $want" \
                         || bad "record $id [$key $slot $* '$pat']: last $slot record '$got', expected '$want'"
}
frec adm-default  trplain admit 'none|default pf=1'            '(a)b'
frec adm-nulex    trplain admit 'none|nullable-exact pf=0'     '(a)*'
# [DEC-VAR-ATTRIB]: `var` is a construct row ahead of the nullability and
# flag rows, so a nullable variable pattern and a -fno-prefilter one take it
# too (until abi 69: `var-nullable`, and `forced-off` under the flag).
frec adm-varnul   trplain admit 'none|var pf=0'                '^${v}$'
frec adm-var      trplain admit 'none|var pf=0'                'a${v}b'
frec adm-varoff   trplain admit 'none|var pf=0'                'a${v}b' -fno-prefilter
frec adm-bref     trplain admit 'none|backref pf=0'            '(a)\1'
frec adm-call     trplain admit 'none|linked-call pf=0'        '(a|b(?1)c)+'
frec adm-nulcol   trplain admit 'sel1|nullable-collapsed pf=0' '(?:ab){0,16000}'
frec adm-ovf      trplain admit 'none|overflow-drop pf=0'      "$W_OVF"
frec adm-ovfsel1  trplain admit 'sel1|overflow-drop pf=0'      "$W_OVFNN" -fno-prefilter
frec adm-fon      trplain admit 'none|forced-on pf=1'          '(a)b' --engine=vm -fprefilter
frec adm-sizedrop trplain admit 'none|size-dropped pf=0'       '(\p{Xwd}|\p{Nd}x|\p{Sc}y)' -e utf8 --harness=no-start-landing
frec adm-sizedcol trlowsize admit 'sizecap|size-dropped pf=0'  '(\bcats\b.){2,4}[a-z]\d\d' -e utf8
frec adm-fonsc    trplain admit 'sizecap|forced-on pf=1'       '^(\p{Xwd}{1,12})?$' -e utf8 -fprefilter
frec att-forced   trplain attrib '-|forced from=forced'                       '(a)b' --engine=vm
frec att-sel      trplain attrib '-|selected from=none'                       '(a)b'
frec att-dnd      trplain attrib '-|declined-nullable-default from=admit'     '(a)*'
frec att-varnul   trplain attrib '-|selected from=none'                       '^${v}$'
frec att-dn       trplain attrib '-|declined-nullable from=admit'             '(?:ab){0,16000}'
frec att-cpf      trplain attrib '-|collapsed-prefilter from=sel1-collapse'   "$W_SEL1"
frec att-ovfdfa   trplain attrib '-|overflowed-dfa from=sel1-drop'            "$W_OVF"
frec att-ovfpf    trlowdfa attrib '-|overflowed-prefilter from=sel1-drop'     "$OVFPF"
# att-ovfcd/att-scpfd: the giving row is the SECOND fired row (S626). Since
# [DEC-COLLAPSE-WASTE] att-ovfdfa/att-ovfpf fire sel1-drop alone, so the first
# fired row and the giving row coincide there (dectri, 2026-10-09).
frec att-ovfcd    trplain attrib '-|overflowed-dfa from=sel1-drop'            "$W_LOOKR"
# [REQRUN-VM] att-scpfd's last attempt is now the one after `drop-handoff` (prefilter-
# collapse > drop-prefilter > drop-handoff, still over the cap): the giving row is the THIRD.
frec att-scpfd    trlowsize attrib '-|size-cap-retry from=drop-handoff'       '(\bcats\b.){2,4}[a-z]\d\d' -e utf8
frec att-scpfc    trlowsize attrib '-|size-cap-retry from=prefilter-collapse' '(?:a\K){2,}.'
frec att-scanch   trplain attrib '-|size-cap-retry from=drop-anchored'        '\p{L}' -e utf8 --harness=no-start-landing
frec att-sclw     trlowsize attrib '-|size-cap-retry from=drop-landmark-walk' "$W_LWSIZE"
frec att-nfaovf   trplain attrib '-|collapsed-prefilter from=sel1-collapse'     "$W_NFAOVF"
frec att-scdecl   trplain attrib '-|size-cap-retry from=decline-dfa-size'   "$W_DECL"
frec att-scpf     trplain attrib '-|size-cap-retry from=drop-prefilter'       '(\p{Xwd}|\p{Nd}x|\p{Sc}y)' -e utf8 --harness=no-start-landing
frec gate-sel1    trplain gate 'sel1|rung pflw=sel1'         "$W_SEL1"
frec gate-sizecap trplain gate 'sizecap|rung pflw=sizecap'   '(\p{Xwd}{1,3})' -e utf8 --harness=no-start-landing
frec gate-forced  trplain gate 'none|forced pflw=forced'     '(x)?a{0,4}\Gb' -fprefilter-collapse
frec gate-nul     trplain gate 'none|nullable pflw=nullable' '^(a{2,9})*$' -fprefilter-collapse
# (gate-nulsel1, T3 `nullable` at SEL1 scope on W_OVF, went with
# [DEC-COLLAPSE-WASTE]: it WAS class (ii), the rung that rebuilt the exact
# machine. T3 `nullable` is reached only under -fprefilter-collapse now.)
frec gate-exact   trplain gate 'none|exact pflw=exact'       '(a){2,3}b'
frec gate-norep   trplain gate 'none|no-rep pflw=no-rep'     '(a)b'

# =========================================================================
# (b) THE OBSERVED-STAMP LEG
# =========================================================================
echo "== (b) observed-stamp leg: every ENGINE_SEL and UNROLL_K_WHY value, stamped by a witness =="

# One line per witness: the stamp it ACTUALLY carried (empty = no such line).
: > "$WORK/obs_sel"; : > "$WORK/obs_why"

# wit ID COMPILER EXPECT_SEL EXPECT_WHY PATTERN [args...]
# EXPECT_* are HAND-WRITTEN per witness ("-" = this witness does not
# constrain that macro, e.g. a witness chosen for the other one). A
# witness's stamps count toward the observed sets whether or not it is
# constrained, but a witness that does not compile, or whose stamp differs
# from its hand-written expectation, is a FAIL (the witness stopped reaching
# its site — [MECH-REACH]).
wit() {
    local id="$1" key="$2" esel="$3" ewhy="$4" pat="$5"; shift 5
    if ! compile "$id" "$key" "$pat" "$@"; then
        bad "witness $id [$key $* '$pat']: the compile refused, so the path was never reached: $(head -1 "$WORK/$id.err")"
        return
    fi
    local gs gw; gs="$(stamp ENGINE_SEL "$WORK/$id.c")"; gw="$(stamp UNROLL_K_WHY "$WORK/$id.c")"
    printf '%s\n' "$gs" >> "$WORK/obs_sel"; printf '%s\n' "$gw" >> "$WORK/obs_why"
    if [ "$esel" != "-" ]; then
        [ "$gs" = "$esel" ] && ok "witness $id [$key $* '$pat']: ENGINE_SEL is '$esel'" \
                            || bad "witness $id [$key $* '$pat']: ENGINE_SEL is '$gs', expected '$esel'"
    fi
    if [ "$ewhy" != "-" ]; then
        [ "$gw" = "$ewhy" ] && ok "witness $id [$key $* '$pat']: UNROLL_K_WHY is '$ewhy'" \
                            || bad "witness $id [$key $* '$pat']: UNROLL_K_WHY is '$gw', expected '$ewhy'"
    fi
}

# NEST8: run_size_term.sh's nested-repeat family, the size term's own witness.
NEST8='((?:(?:(?:[^a]{1,2}|[^a]??|.{0,2}?)+){0,8}(){2,3}){1,2}){2,3}'

# ENGINE_SEL, nine values (docs: the same decision as a TOKEN). The ninth,
# `declined-lookaround-dfa` ([CHECKERS] U3 step 3), is reached only where the
# DFA hosts a lookaround (tuning.md §2.32 row 2, the default since U3 step 4;
# its lever-keyed compile key retired at 4c): the site-A lower bound of one
# body (65,536 > 16,384 cells).
wit sel-selected      default 'selected'                  default '(a)b'
wit sel-forced        default 'forced'                    default '(a)b' --engine=vm
wit sel-declnulldef   default 'declined-nullable-default' default '(a)*'
wit sel-ovfdfa        default 'overflowed-dfa'            default '^(?:(?:a|b)*a(?:a|b){20})?$'
wit sel-collapsedpf   default 'collapsed-prefilter'       default '(1{0,30}?[^]abc][^abc]){28,30}0+|a'
wit sel-declnull      default 'declined-nullable'         default '(?:ab){0,16000}'
wit sel-sizecap       default 'size-cap-retry'            default '(\p{Xwd}|\p{Nd}x|\p{Sc}y)' -e utf8 --harness=no-start-landing
wit sel-ovfpf         lowdfa  'overflowed-prefilter'      default "$OVFPF"
wit sel-decllook      default 'declined-lookaround-dfa'   default '(?<=a{65535})x'
# UNROLL_K_WHY, seven values (docs: `<PREFIX>_UNROLL_K_WHY`)
wit why-default       default '-' 'default'               'a(b|c)+d'
wit why-option        default '-' 'option'                'a(b|c)+d' --unroll=4
wit why-denied        default '-' 'denied'                'a(b|c)+d' -fno-size-term
wit why-sizemodel     default '-' 'size-model'            "$NEST8"
wit why-caprescue     lowsize '-' 'cap-rescue'            '(?:a\K){0,10}ab'
wit why-sizemodeldecl lowsize '-' 'size-model-declined'   '(?:a\K){0,10}b'
wit why-capacitydecl  lowthr  '-' 'capacity-declined'     '(((?:a{0,2}b)+c){0,20}d){0,20}e' --engine=vm

# --- the spec's hand-written sets, through the registry's extractors -------
spec_sel="$(extract_md_table_values "$MATCHAPI" "<!-- value-set: RX_ENGINE_SEL -->")"
spec_why="$(extract_md_table_values "$MATCHAPI" "<!-- value-set: RX_UNROLL_K_WHY -->")"

# K35 fail-closed: an extraction that found nothing (or the wrong number)
# must not read as "equal to the empty observation".
nsel=$(printf '%s\n' "$spec_sel" | grep -c .); nwhy=$(printf '%s\n' "$spec_why" | grep -c .)
[ "$nsel" -eq 9 ] && ok "K35: match_api.md's ENGINE_SEL set extracted, $nsel values (expected 9)" \
                  || bad "K35: match_api.md's ENGINE_SEL set has $nsel values, expected 9 (anchor stopped matching, or the spec grew a value: re-derive the witness list)"
[ "$nwhy" -eq 7 ] && ok "K35: match_api.md's UNROLL_K_WHY set extracted, $nwhy values (expected 7)" \
                  || bad "K35: match_api.md's UNROLL_K_WHY set has $nwhy values, expected 7 (anchor stopped matching, or the spec grew a value: re-derive the witness list)"

# floor + equality for one macro. $1 macro, $2 spec set, $3 obs file
check_observed() {
    local macro="$1" spec="$2" obsf="$3" v n
    # floor: every spec value has >= 1 witness that stamped it
    for v in $spec; do
        n=$(grep -cxF -- "$v" "$obsf")
        [ "$n" -ge 1 ] && ok "[$macro] floor: '$v' stamped by $n witness(es)" \
                       || bad "[$macro] floor: NO witness stamps '$v' (the spec lists it; a value nothing reaches is unchecked)"
    done
    # the other direction: every observed non-empty value is in the spec
    for v in $(grep . "$obsf" | sort -u); do
        grep -qxF -- "$v" <<< "$spec" \
            && ok "[$macro] observed '$v' is in match_api.md's set" \
            || bad "[$macro] observed value '$v' is NOT in match_api.md's hand-written set"
    done
}
check_observed RX_ENGINE_SEL    "$spec_sel" "$WORK/obs_sel"
check_observed RX_UNROLL_K_WHY  "$spec_why" "$WORK/obs_why"

# =========================================================================
# (c) RX_VM_PREFILTER_LANG_WHY's six forms and RX_VM_PREFILTER_WHY
# =========================================================================
echo "== (c) RX_VM_PREFILTER_LANG_WHY (six forms) and RX_VM_PREFILTER_WHY =="

# pflw ID FORM-LABEL EXPECTED-FULL-TEXT PATTERN [args]
pflw() {
    local id="$1" label="$2" want="$3" pat="$4"; shift 4
    if ! compile "$id" default "$pat" "$@"; then
        bad "PFLW '$label': the compile of '$pat' refused: $(head -1 "$WORK/$id.err")"; return
    fi
    local got; got="$(stamp VM_PREFILTER_LANG_WHY "$WORK/$id.c")"
    [ "$got" = "$want" ] && ok "PFLW '$label': '$pat' $* stamps \"$want\"" \
                         || bad "PFLW '$label': '$pat' $* stamps \"$got\", expected \"$want\""
}
pflw pflw-exact    'exact'                      'exact'                       '(a){2,3}b'
pflw pflw-norep    'no counted repeat'          'no counted repeat'           '(a)b'
pflw pflw-nullable 'nullable collapsed language' 'nullable collapsed language' '^(a{2,9})*$' -fprefilter-collapse
pflw pflw-forced   'forced'                     'forced'                      '(x)?a{0,4}\Gb' -fprefilter-collapse
# the NFA-state form: FULL text (N is an NFA state count, stable)
pflw pflw-sel1     'dfa overflow retry, exact nfa N' 'dfa overflow retry, exact nfa 1899' \
                   '(1{0,30}?[^]abc][^abc]){28,30}0+|a'

# the byte-figure forms: SHAPE, cap literal, and N > cap checked numerically
# (a full-text pin of N would go red on every emitted-text abi event).
shape() {   # shape ID MACRO LABEL KIND(exact|hybrid) PATTERN [args]
    local id="$1" macro="$2" label="$3" kind="$4" pat="$5"; shift 5
    if ! compile "$id" default "$pat" "$@"; then
        bad "$macro '$label': the compile of '$pat' refused: $(head -1 "$WORK/$id.err")"; return
    fi
    local got n m; got="$(stamp "$macro" "$WORK/$id.c")"
    if printf '%s\n' "$got" | grep -Eq "^size cap retry, $kind [0-9]+ > 1000000\$"; then
        n="$(printf '%s\n' "$got" | sed -n "s/^size cap retry, $kind \([0-9]*\) > \([0-9]*\)\$/\1/p")"
        m="$(printf '%s\n' "$got" | sed -n "s/^size cap retry, $kind \([0-9]*\) > \([0-9]*\)\$/\2/p")"
        if [ "$n" -gt "$m" ]; then
            ok "$macro '$label': \"$got\" has the shape, the cap literal 1000000, and N > cap"
        else
            bad "$macro '$label': \"$got\": the first figure $n is not greater than the cap $m"
        fi
    else
        bad "$macro '$label': \"$got\" does not match ^size cap retry, $kind [0-9]+ > 1000000\$"
    fi
}
shape pflw-sizecap VM_PREFILTER_LANG_WHY 'size cap retry, exact N > M' exact '(\p{Xwd}{1,3})' -e utf8 --harness=no-start-landing
# RX_VM_PREFILTER_WHY: the hybrid DROP form (the size cap refused the hybrid
# and the retry dropped the prefilter), same shape rule.
shape pwhy-sizecap VM_PREFILTER_WHY 'size cap retry, hybrid N > M' hybrid '(\p{Xwd}|\p{Nd}x|\p{Sc}y)' -e utf8 --harness=no-start-landing
# [decfbB3] the same drop with the collapse denied, so drop-prefilter is the
# FIRST size rung to fire: its own `sets` carry is then the only source of the
# figures (on the default witness prefilter-collapse carried them first, and a
# drop row that stopped carrying still printed that earlier attempt's N > M).
shape pwhy-sizecap-first VM_PREFILTER_WHY 'size cap retry, hybrid N > M (first rung)' hybrid \
      '(\p{Xwd}|\p{Nd}x|\p{Sc}y)' -e utf8 -fno-prefilter-collapse --harness=no-start-landing
# r422 F3: the same figures where a DFA overflow came first (K278's pattern): no
# other row sees a size quoted after an overflow.
shape pwhy-sizecap-ovf VM_PREFILTER_WHY 'size cap retry, hybrid N > M (after an overflow)' hybrid "$W_OVFPFD" -e utf8

# r422 F1: a refusal is that of the last run at the position asked for. Here only
# the second round (limits.md 8.4 para 5a) measures that a smaller unroll factor
# fits, so the first run's text would name no option. The one named must compile.
W_REFADV='\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}(?:(?:([a-z]{2,}(?i:k)+(?!ab)){7}){7}){4}'
if compile refadv default "$W_REFADV" -e utf8; then
    bad "refusal advice: the witness compiles by default, so it is no witness (re-aim it)"
else
    opt="$(sed -n 's/.*try \(--unroll=[0-9]*\),.*/\1/p' "$WORK/refadv.err")"
    if [ -z "$opt" ]; then
        bad "refusal advice: the refusal names no factor: $(head -1 "$WORK/refadv.err")"
    elif compile refadv-opt default "$W_REFADV" -e utf8 "$opt"; then
        ok "refusal advice: the refusal names $opt, and that compiles"
    else
        bad "refusal advice: the refusal names $opt, which is refused: $(head -1 "$WORK/refadv-opt.err")"
    fi
fi

# RX_VM_PREFILTER_WHY is the DROP form's alone: absent where a prefilter
# survives (it explains a "none", never a hybrid).
if compile pwhy-absent default '(a)b' && [ -z "$(stamp VM_PREFILTER_WHY "$WORK/pwhy-absent.c")" ]; then
    ok "RX_VM_PREFILTER_WHY is absent on a surviving hybrid ('(a)b')"
else
    bad "RX_VM_PREFILTER_WHY appears on a surviving hybrid ('(a)b'), or the witness refused"
fi

# =========================================================================
# (e) THE DROP NOTES (B3)
# =========================================================================
echo "== (e) the drop notes: each fired size-cap rung's stderr note, in rung order =="

NOTE_HEAD='pcrec: note: the emitted-size cap forced a smaller artifact: dropped'
NOTE_TAIL='. Raise --max-emit-bytes/--max-emit-code-bytes to keep the faster form, or accept the fit.'
N_ANCH="$NOTE_HEAD the optional anchored match-here machine -- loses the [OPT-2] fast path -- <prefix>_match falls back to search-and-filter, which the anchored machine exists specifically to avoid (docs/design/dfa_engine/anchored_match_unwrapped.md)$NOTE_TAIL"
N_PREM="$NOTE_HEAD the premultiplied DFA transition table -- slower per-byte scan dispatch, measured ~1.27x on scan-bound subjects (docs/dev/opt3_dfa_scan_measurement.md)$NOTE_TAIL"
N_HO="$NOTE_HEAD the VM's required-run handoff -- the VM no longer jumps its attempts to the necessary run's next occurrence, measured up to ~2.5x more instructions where it is rare (docs/dev/lanes/reqvm1_report.md)$NOTE_TAIL"
N_PF="$NOTE_HEAD the VM hybrid's prefilter -- the VM tries every start position itself, measured up to ~4x slower where matches are sparse (docs/dev/lanes/pfdrop_report.md)$NOTE_TAIL"

# fnotes ID WANT PATTERN [args...] — the compile (default build) succeeds and
# its stderr's drop-note lines, in order, are exactly WANT (newline-joined
# full lines; empty: no drop note at all).
fnotes() {
    local id="$1" want="$2" pat="$3"; shift 3
    if ! compile "$id" default "$pat" "$@"; then
        bad "notes $id ['$pat' $*]: refused: $(head -1 "$WORK/$id.err")"; return
    fi
    local got; got="$(grep -F -- "$NOTE_HEAD" "$WORK/$id.err")"
    [ "$got" = "$want" ] && ok "notes $id ['$pat' $*]: $(printf '%s\n' "$want" | grep -c . ) drop note(s), as hand-written" \
                         || bad "notes $id ['$pat' $*]: drop notes differ from the hand-written lines: '$got'"
}
fnotes note-anch  "$N_ANCH"            '\p{L}' -e utf8 --harness=no-start-landing
fnotes note-premul "$N_ANCH
$N_PREM"                                '[^\p{C}\p{M}\p{P}]\p{L}' -e utf8 --harness=no-start-landing
fnotes note-pf    "$N_PF"              '(\p{Xwd}|\p{Nd}x|\p{Sc}y)' -e utf8 --harness=no-start-landing
fnotes note-ho    "$N_HO
$N_PF"                                  '(\p{Xwd}|\p{Nd}x|\p{Sc}y)x' -e utf8
fnotes note-pfc   ""                   '^(\p{Xwd}{1,12})?$' -e utf8 -fprefilter
fnotes note-sel1  ""                   "$W_SEL1"
fnotes note-none  ""                   '(a)b'
# [K177] the DFA's own drop, then the decline: both notes, in rung order.
N_DECL="$NOTE_HEAD the DFA engine -- the pattern runs on the VM (backtracking) engine instead, with no prefilter; --engine=dfa refuses rather than fall back (docs/spec/limits.md section 8.4)$NOTE_TAIL"
fnotes note-decl  "$N_PREM
$N_DECL"                                "$W_DECL"
# [FLAG-DEMOTE] R-7 (lane flagtri): under a premul-table denial -- the
# internal key by its lever, or written by the dial at --tune=-2 -- the
# selector must read the deny set and NOT fire `drop-premul` (a no-op retry
# whose note would claim a drop that never happened). note-decl above is the
# control: undenied, the same pattern's premul note is there. Reaches
# fit_premul_applies' xdeny read (sabotage S4569).
fnotes note-decl-nopremul "$N_DECL"     "$W_DECL" --harness=no-premul-table
fnotes note-decl-tune2    "$N_DECL"     "$W_DECL" --tune=-2
# the limit on the cells of a DFA (R-11): the note names the option that raises it
fnotes note-cells "${N_DECL/--max-emit-bytes\/--max-emit-code-bytes/--max-attempt-dfa-cells}" '(*UCP)^\p{L}{2,5}$' -e utf8
# [RUN-POS-SET] K139: `drop-islands`' note, read off the low-cap build (the shipped
# caps need a 1,000-word set; run_island_tests.sh section 11 reads the same note there).
N_ISL="$NOTE_HEAD the VM's alternation islands -- each alternation tries its branches through the serial chain again instead of one trie dispatch (docs/spec/tuning.md section 2.20)$NOTE_TAIL"
if compile note-isl trlowsize "$W_ISLSIZE" --engine=vm; then
    got="$(grep -F -- "$NOTE_HEAD" "$WORK/note-isl.err")"
    [ "$got" = "$N_HO
$N_ISL" ] && ok "notes note-isl [trlowsize --engine=vm]: 2 drop note(s) (handoff, islands), as hand-written" \
                          || bad "notes note-isl [trlowsize --engine=vm]: drop notes differ from the hand-written line: '$got'"
else
    bad "notes note-isl [trlowsize --engine=vm]: refused: $(head -1 "$WORK/note-isl.err")"
fi

echo
# =========================================================================
# (f) THE SECOND RUN of a one-pass compile (docs/design/caret_scan_design.md,
#     "When the machines do not fit: the compile runs again")
# =========================================================================
# `--harness=first-run-over` counts every compile's FIRST run as a one-pass
# run and prints what became of it, one `FIRSTRUN` line per event. Expected
# texts are hand-written from the design's list of the rows that end such a
# run, never from the table's cells. Whatever became of it, the caller must
# see the compile he sees without the lever: exit code, artifact and stderr.
echo "== (f) the second run: a first run that ended or was held leaves the default's compile =="
# second ID TRACE-KEY WANT PATTERN [args...] — WANT is the FIRSTRUN lines
# joined by ` > `, each `PART how what` (`-`: the compile itself), "(none)"
# where the first run is the answer. With `--emit-facts` among the args the
# artifact is the listing on stdout. `says=ERE second ...` also requires
# exactly ONE `pcrec: ` line matching ERE under the lever: a case whose
# witness stopped saying it would compare silence with silence (r382 1).
second() {
    local id="$1" key="$2" want="$3" pat="$4" bin rc0 rc1 got; shift 4
    bin="REF_$key"; bin="${!bin}"
    mkdir -p "$WORK/plain" "$WORK/lever"
    local plain=(-o "$WORK/plain/$id.c") lever=(-o "$WORK/lever/$id.c") out0=/dev/null out1=/dev/null
    if [[ " $* " == *" --emit-facts "* ]]; then
        plain=() lever=() out0="$WORK/plain/$id.c" out1="$WORK/lever/$id.c"
    fi
    pcrec_run "$bin" -p rx --features all "$@" "${plain[@]}" --pattern "$pat" >"$out0" 2>"$WORK/plain/$id.err"; rc0=$?
    pcrec_run "$bin" --harness=first-run-over -p rx --features all "$@" "${lever[@]}" --pattern "$pat" >"$out1" 2>"$WORK/lever/$id.err"; rc1=$?
    trace_sane "second run $id" "$rc1" "$WORK/lever/$id.err" || return
    got="$(awk -F'\t' '$1 == "FIRSTRUN" { s = s (s == "" ? "" : " > ") $2 " " $3 " " $4 } END { print (s == "" ? "(none)" : s) }' "$WORK/lever/$id.err")"
    if [ "$got" != "$want" ]; then
        bad "second run $id [$key $* '$pat']: '$got', expected '$want'"; return
    fi
    if [ "$rc0" -ne "$rc1" ]; then
        bad "second run $id [$key $* '$pat']: rc $rc1, the default's is $rc0: $(grep -m1 '^pcrec: ' "$WORK/lever/$id.err")"; return
    fi
    if [ "$rc0" -eq 0 ] && ! cmp -s "$WORK/plain/$id.c" "$WORK/lever/$id.c"; then
        bad "second run $id [$key $* '$pat']: the artifact is not the default's"; return
    fi
    # what the compiler SAYS (`pcrec: ..`); the trace's lines are one set per run
    if [ "$(grep '^pcrec: ' "$WORK/plain/$id.err")" != "$(grep '^pcrec: ' "$WORK/lever/$id.err")" ]; then
        bad "second run $id [$key $* '$pat']: the messages are not the default's: $(diff <(grep '^pcrec: ' "$WORK/plain/$id.err") <(grep '^pcrec: ' "$WORK/lever/$id.err") | sed -n 2p | cut -c1-120)"; return
    fi
    if [ -n "${says:-}" ]; then
        local n; n="$(grep '^pcrec: ' "$WORK/lever/$id.err" | grep -c -E -- "$says")"
        if [ "$n" -ne 1 ]; then
            bad "second run $id [$key $* '$pat']: $n message(s) match '$says', expected exactly 1"; return
        fi
    fi
    ok "second run $id [$key $*]: $want; the compile is the default's"
}
# the rows that end it
second 2-product   trplain   '- ended decline-product'      '(?<=a{65535})x'
second 2-sel1c     trplain   '- ended sel1-collapse'        "$W_SEL1"
second 2-sel1d     trplain   '- ended sel1-drop'            "$W_OVF"
second 2-rescue    trlowsize '- ended unroll-rescue'        '(?:a\K){0,10}ab'
second 2-pfc       trlowsize '- ended prefilter-collapse'   '(?:a\K){2,}.'
second 2-decline   trplain   '- ended decline-dfa-size'     "$W_DECL"
second 2-handoff   trplain   '- ended drop-handoff'         '(\p{Xwd}|\p{Nd}x|\p{Sc}y)x' -e utf8
second 2-prefilter trplain   '- ended drop-prefilter'       '(\p{Xwd}|\p{Nd}x|\p{Sc}y)' -e utf8 --harness=no-start-landing
second 2-islands   trlowsize '- ended drop-islands'         "$W_ISLSIZE" --engine=vm -fno-req-handoff
second 2-refuse    trplain   '- ended refuse'               '\p{L}' -e utf8 --harness=no-start-landing --size-cap=refuse
second 2-syntax    trplain   '- ended refuse'               '(a'
# the rows that do not
second 2-none      trplain   '(none)'                       '(a)b'
second 2-trial     trplain   '(none)'                       "$W_NEST8"
second 2-lmwalk    trlowsize '(none)'                       "$W_LWSIZE"
second 2-wktab     trlowsize '(none)'                       "$W_WALK"
says='dropped the compound' \
second 2-compound  trlowsize '(none)'                       '^\p{Greek}+|\p{Greek}+$' -e utf8 -fno-one-pass-caret
says='dropped the match-end mark' \
second 2-endmark   trlowsize '(none)'                       '\p{Sc}+\s*$' -e utf8
# its match-here machine lost: by the row, with a second row after it, and by
# the machine's own state limit, which passes no row
second 2-heldrow   trplain   '- lost-match-here drop-anchored > - held ships'    '\p{N}\p{L}\p{Lu}' -e utf8
second 2-heldtwo   trlowboth '- lost-match-here drop-anchored > - held ships'    '(*UCP)(?i)[\dk]' -e utf8 --harness=no-start-landing
second 2-heldstate trplain   '- lost-match-here match-here-limit > - held ships' '[ab]*a[ab]{12}c'
# a listing is held with its artifact, and given out once
second 2-listing   trplain   '- lost-match-here match-here-limit > - held ships' '[ab]*a[ab]{12}c' --emit-facts
# a compound's part is not held: its run ends, and the shell's second run
# takes the bit to its parts, which say nothing more. `--warn-emit-bytes=0`
# hides that parts large enough to warn warn twice ([COMPOUND]; r382 5)
# The cells of its DFA are allowed, so that its text is what is too large, at two rows of the shell.
second 2-part      trplain   'q ended match-here-limit > f ended refuse > q ended match-here-limit > f ended refuse > - ended decline-dfa-size' \
                             '(?:^|x)[ab]*a[ab]{12}c' --warn-emit-bytes=0 --max-attempt-dfa-cells=300000 -fno-one-pass-caret
# the note of the request is said once, by the first run (utf8: the set
# `default` declares a byte query, so under byte there is no note to double)
says="^pcrec: note: analysis 'default'" \
second 2-note      trplain   '- ended sel1-drop'            "$W_OVF" --analysis default -e utf8
# before the `--tune` return: the size's own second run keeps its place
second 2-tune      trplain   '- ended sel1-collapse'        '(?:\p{L}{1,50} ){3}' -e utf8

# =========================================================================
# (g) THE ONE-PASS SEARCH OF A PATTERN WITH A START ANCHOR (the same design,
#     units U-A3 and U-A4), against the build of `-fno-one-pass-caret`: the
#     patterns that take it and those that keep the attempt scan, what is said,
#     libpcre2's recorded answers, and the work on texts without the needed
#     byte. The cases and their reasons: one_pass_caret_check.py.
# =========================================================================
echo "== (g) the one-pass search of a pattern with a start anchor =="
if [ -x "$ROOT_DIR/build/pcrec-harness" ]; then
    python3 "$ROOT_DIR/tests/codegen/one_pass_caret_check.py" "$ROOT_DIR/build/pcrec-harness" >"$WORK/onepass.log" 2>&1; oprc=$?
    cat "$WORK/onepass.log"
    n="$(grep -c '^PASS: ' "$WORK/onepass.log")"; pass=$((pass + n))
    n="$(grep -c '^FAIL: ' "$WORK/onepass.log")"; fail=$((fail + n))
    { [ "$oprc" -eq 0 ] || [ "$n" -gt 0 ]; } || bad "one_pass_caret_check.py stopped (exit $oprc)"
else
    bad "build/pcrec-harness is missing (make builds it)"
fi

# =========================================================================
# (h) NO DEFAULT IS REFUSED WHERE ANOTHER FORM FITS (review r420; the class
#     guard of K278): the default against -fno-prefilter, --engine=vm,
#     --unroll=1 and -fno-vm-free-search, the byte limit just above the smallest
#     of them. The rule, its one exception and what it cannot see:
#     fallback_forms.py. The patterns, the bugs' own by name: fallback_forms.tsv. No expected stamp or row.
# =========================================================================
echo "== (h) no default is refused where another form fits =="
if [ -n "$lsrcs" ]; then
    if [ -e "$WORK/ref_forms.fail" ] || [ ! -x "$WORK/pcrec_forms" ]; then
        bad "the forms compiler failed to build: $(head -1 "$WORK/ref_forms.err")"
    else
        python3 -B "$SCRIPT_DIR/fallback_forms.py" "$WORK/pcrec_forms" "$SCRIPT_DIR/fallback_forms.tsv" >"$WORK/forms.log" 2>&1; frc=$?
        cat "$WORK/forms.log"
        n="$(grep -c '^PASS: ' "$WORK/forms.log")"; pass=$((pass + n))
        n="$(grep -c '^FAIL: ' "$WORK/forms.log")"; fail=$((fail + n))
        { [ "$frc" -eq 0 ] && grep -q 'limits asked' "$WORK/forms.log"; } || bad "fallback_forms.py stopped (exit $frc)"
    fi
fi

# =========================================================================
# (i) [K285] A ROW TAKEN ON THE SIZE TERM'S FINAL ATTEMPT
# 550 units put the program past the shipped code limit at every unroll
# factor, and the tail builds the lowered match-end machines, so the FINAL
# attempt is refused and takes `drop-end-mark`. That retry is another artifact
# than the one the ladder measured: it was answered "internal error: ...
# state leaked across attempts". The answer is the ordinary size refusal, after
# one more ladder run (K286, below: every row starts the size term over).
# The trace build says whether the witness still reaches that attempt.
# =========================================================================
echo "== (i) a row taken after the unroll ladder refuses for size, not as a broken compiler =="
K285=''; for _i in $(seq 550); do K285="$K285(?:a(b)c){3}"; done
K285="$K285"'(\s+){2}$'
compile k285 default "$K285"; rc=$?
if [ "$rc" -eq 1 ] && grep -q 'pattern too large' "$WORK/k285.err" &&
   ! grep -q 'internal error' "$WORK/k285.err"; then
    ok "K285 witness is refused for its size"
else
    bad "K285 witness: rc $rc, $(tail -1 "$WORK/k285.err" | cut -c1-200)"
fi
compile k285tr trplain "$K285"
rows="$(awk -F'\t' '$1 == "CANDTRACE" && $2 == "fallback" { split($4, f, " "); printf "%s ", f[1] }' "$WORK/k285tr.err")"
case "$rows" in
    # side by side: apart, the ladder of the first run and the first row of
    # the next run match, with no row after any ladder
    *"unroll-rescue drop-end-mark "*) ok "K285 witness reaches drop-end-mark after the ladder" ;;
    *) bad "K285 witness no longer reaches drop-end-mark after the ladder: rows $rows" ;;
esac

# WHAT ONE ATTEMPT LEAVES BEHIND (review r432 F1). In the three patterns below
# the late ladder goes back to an attempt that had its prefilter, past a DFA
# that overflowed in between. While `dfa_disabled` stayed set, the ladder's
# figures were another artifact's: two were answered "internal error", and the
# third shipped with no prefilter under the stamp "selected".
rep() { local s='' _i; for _i in $(seq "$2"); do s="$s$1"; done; printf '%s%s' "$s" "$3"; }
K285A="$(rep '((a)|ab){4}[^a]{4,20}' 150 'c$')"                     # --unroll=1 fits, but bounds the subject
K285B="$(rep '(\w+\s){3}((a)|ab){4}(?:ab){3}(\s+){2}' 72 '(x)$')"    # no factor fits
# K = 1 fits. At 72 units the smallest default-factor form is 544,469 bytes of
# emitted code (-fno-size-term -fno-prefilter), 44,469 past the 500,000 limit.
K285C="$(rep '(a){5,}((a)|ab){4}[ab][ab][^a]{4,20}' 72 'c$')"
for w in a b; do
    pat="$K285A"; [ "$w" = b ] && pat="$K285B"
    compile "k285$w" default "$pat"; rc=$?
    adv=no; grep -q 'try --unroll=1' "$WORK/k285$w.err" && adv=yes
    compile "k285${w}1" default "$pat" --unroll=1; rc1=$?
    if [ "$rc" -ne 1 ] || ! grep -q 'pattern too large' "$WORK/k285$w.err" || grep -q 'internal error' "$WORK/k285$w.err"; then
        bad "late ladder witness $w: rc $rc, $(tail -1 "$WORK/k285$w.err" | cut -c1-200)"
    elif [ "$w$adv$rc1" != ayes0 ] && [ "$w$adv$rc1" != bno1 ]; then
        bad "late ladder witness $w: advice to unroll less: $adv, --unroll=1 exits $rc1"
    else
        ok "late ladder witness $w is refused for its size; advice to unroll less: $adv, and --unroll=1 exits $rc1"
    fi
done
if compile k285c default "$K285C"; then
    got="$(stamp ENGINE_SEL "$WORK/k285c.c") $(stamp VM_PREFILTER "$WORK/k285c.c") $(stamp UNROLL_K_WHY "$WORK/k285c.c")"
    [ "$got" = "selected hybrid size-model" ] && ok "late ladder witness c ships its prefilter: $got" \
        || bad "late ladder witness c stamps '$got', expected 'selected hybrid size-model'"
else
    bad "late ladder witness c is refused: $(tail -1 "$WORK/k285c.err" | cut -c1-200)"
fi

# [K286] THE FACTOR IS CHOSEN AGAIN AFTER A ROW. No factor fits with the lowered
# match-end machines; without them 2 and 1 do. While `drop-end-mark` kept the
# factor of the refused artifact, the default shipped with no prefilter and the
# two forced forms were refused, though --unroll=2 compiled. Sabotage S6019.
K286="$(rep '(a){5,}((a)|ab){4}[ab][ab][^a]{4,20}' 72 '$')"
for o in "" "-fprefilter" "-fprefilter -fno-prefilter-collapse"; do
    # shellcheck disable=SC2086
    if compile k286 default "$K286" $o; then
        got="$(stamp ENGINE_SEL "$WORK/k286.c") $(stamp VM_PREFILTER "$WORK/k286.c") $(stamp UNROLL_K_WHY "$WORK/k286.c") $(sed -n 's/^#define RX_UNROLL_K //p' "$WORK/k286.c")"
        [ "$got" = "size-cap-retry hybrid cap-rescue 2" ] && ok "[K286] ${o:-default}: a smaller factor is chosen after drop-end-mark: $got" \
            || bad "[K286] ${o:-default}: stamps '$got', expected 'size-cap-retry hybrid cap-rescue 2'"
    else
        bad "[K286] ${o:-default} is refused, and --unroll=2 compiles: $(tail -1 "$WORK/k286.err" | cut -c1-200)"
    fi
done
compile k286tr trplain "$K286"
rows="$(awk -F'\t' '$1 == "CANDTRACE" && $2 == "fallback" { split($4, f, " "); printf "%s ", f[1] }' "$WORK/k286tr.err")"
case "$rows" in
    *"unroll-rescue drop-end-mark "*) ok "[K286] the witness takes drop-end-mark after the ladder" ;;
    *) bad "[K286] the witness no longer takes drop-end-mark after the ladder: rows $rows" ;;
esac

# [K288] A FACTOR ONLY THE FIRST RUN SAW. The pattern searches in one pass, and
# that run's ladder finds that --unroll=2 fits; the compile without that search
# is 1 to 2 KB larger and fits at no factor. Its refusal names the factor, which
# --unroll builds in one pass. The limit is 448 bytes from either edge.
K288='(?:^|x)(?:[a-f]+(z)){20}(alpha|beta|gamma|delta|eps|zeta|eta|theta)(a|bb)(x)$'
set -- --max-emit-code-bytes=40292 --max-emit-bytes=100000 --size-cap=refuse
if compile k288 lowsize "$K288" "$@"; then
    bad "[K288] compiles, so it no longer stands at the limit"
else
    cp "$WORK/k288.err" "$WORK/k288.said"
    compile k288 lowsize "$K288" "$@" --unroll=2; rc=$?
    if [ "$rc" -eq 0 ] && grep -q 'pattern too large: .*try --unroll=2[, ]' "$WORK/k288.said"; then
        ok "[K288] the refusal names --unroll=2, which compiles"
    else
        bad "[K288] --unroll=2 exits $rc; the refusal says: $(tail -1 "$WORK/k288.said" | cut -c1-300)"
    fi
fi

# AN ATTEMPT THAT ONLY ASKS A QUESTION IS NEVER THE ANSWER (review r437
# GENERAL-1). A probe of the one-pass search left the run by an exit that did not
# know it was a probe: 51 units, which ship at another --tune position, were
# refused, and the refusal of 52 had no text.
R437='(foo|bar|bazz|quux){2}(\w+\s){3}'
if compile r437p51 default "(?:^|x\bx)$(rep "$R437" 51 '(x)$')"; then
    ok "[r437] 51 units compile at default options"
else
    bad "[r437] 51 units are refused: $(tail -1 "$WORK/r437p51.err" | cut -c1-200)"
fi
if compile r437p52 default "(?:^|x\bx)$(rep "$R437" 52 '(x)$')"; then
    bad "[r437] 52 units compile, so they no longer stand past the limit"
elif grep -qE 'pattern too large: (at least )?[0-9]+ bytes of emitted .*\(limit [0-9]+' "$WORK/r437p52.err"; then
    ok "[r437] 52 units are refused with the figures"
else
    bad "[r437] 52 units: the refusal names no figures: $(tail -1 "$WORK/r437p52.err" | cut -c1-200)"
fi

# A CELL THE STAMPS QUOTE (review r435 CHECKS-5). Here the late ladder goes back
# past a row that carried a size refusal's figure; the stamp of the artifact
# must quote the figure `--size-cap=refuse` quotes, the unrescued one.
K285S="$(rep '(?:a(b)c){3}(alpha|beta|gamma|delta|eps|zeta|eta|theta){3}' 80 'needle')"
# one -o name for both: the artifact names its file, so the figure moves with it
compile k285s default "$K285S" --size-cap=refuse
want="$(sed -n 's/.*pattern too large: \([0-9]*\) bytes of emitted code.*/\1/p' "$WORK/k285s.err")"
compile k285s default "$K285S"; got="$(stamp VM_PREFILTER_LANG_WHY "$WORK/k285s.c" 2>/dev/null)"
compile k285str trplain "$K285S"
rows="$(awk -F'\t' '$1 == "CANDTRACE" && $2 == "fallback" { split($4, f, " "); printf "%s ", f[1] }' "$WORK/k285str.err")"
if [ -n "$want" ] && [ "$got" = "size cap retry, exact $want > 500000" ] &&
   case "$rows" in *"unroll-rescue "*) true ;; *) false ;; esac; then
    ok "the late ladder keeps the size figure the stamp quotes: $got"
else
    bad "the stamp's size figure after the late ladder: '$got', the refusal quotes '$want'; rows $rows"
fi

# THE FIGURES ARE STILL ASKED (r432 F3): the self-check is silent when it is
# skipped, so the trace build records each time it was asked and held. NEST8 is
# an ordinary ladder (no row fired), witness a one that ran after rows fired.
# remeasured ID: `none`, or the fired-row words of the records, sorted.
remeasured() { awk -F'\t' '$1 == "CANDTRACE" && $2 == "remeasure" { split($4, f, "fired="); print f[2] }' "$WORK/$1.err" | sort -u | tr '\n' ' '; }
compile k285ord trplain "$W_NEST8"; got="$(remeasured k285ord)"
[ "$got" = "0 " ] && ok "the ladder's figures are asked on an ordinary ladder compile" \
    || bad "an ordinary ladder compile: the ladder's figures were asked under rows '$got', expected '0 '"
compile k285atr trplain "$K285A"; got="$(remeasured k285atr)"
case "$got" in
    "0 0x"*) ok "the ladder's figures are asked after rows have fired: $got" ;;
    *) bad "witness a: the ladder's figures were asked under rows '$got', expected none and some" ;;
esac

# NO REFUSAL IS WITHOUT ITS TEXT (review r437): over the stderr of every compile
# above that still stands. An empty message prints as `pcrec:  (pattern offset 0)`.
said="$(find "$WORK" -name '*.err' -exec cat {} + | grep -c '^pcrec: .*(pattern offset [0-9]*)$')"
mute="$(find "$WORK" -name '*.err' -exec grep -l '^pcrec:  *(pattern offset' {} +)"
if [ "$said" -ge 10 ] && [ -z "$mute" ]; then
    ok "every refusal has a text ($said read)"
else
    bad "refusals without a text: '$mute'; $said refusals read, expected 10 or more"
fi

echo "== Summary =="
echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" -eq 0 ] || exit 1
