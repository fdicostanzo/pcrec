#!/usr/bin/env bash
# tests/codegen/run_prechecks.sh — [OPTLOOP.1] batch 1 (D119): THE
# WHOLE-WINDOW PRE-CHECKS, each held to the artifact's own EMITTED TEXT
# rather than to the predicate that wrote it.
#
# =========================================================================
# WHAT IS BEING DEFENDED
# =========================================================================
# Three compile-time facts about the WHOLE pattern, derived above either
# engine, that let a search narrow or abandon its work before any attempt
# runs (docs/dev/optloop/cycle1_analysis.md §2.4's table):
#
#   [OPT-ANCHOR-VM]  <PREFIX>_VM_START      where an attempt may BEGIN
#   [OPT-ENDWIN]     <PREFIX>_END_WINDOW    how far from the subject END a
#                                           match may begin
#   [OPT-REQBYTE]    <PREFIX>_REQ_BYTE      a byte every match must contain
#   [OPT-REQPOS] 2b  <PREFIX>_REQ_RUN       a literal RUN every match contains
#
# Each is an axis (`docs/spec/tuning.md` §2.25-§2.28) and each carries a
# stamp; the sections below are independent and a section is deleted with its
# own mechanism.
#
# AND ONE FACT ABOUT THE OTHERS. [OPT-PRECHECK-ADMIT] (§5) is not a fifth
# analysis — it is the ADMISSION of the two `REQ_*` pre-checks, stamped
# `<PREFIX>_REQ_WHY`, which says whether the artifact acted on what the
# analysis found and, when it did not, which of the two measured declines
# applies. The split matters to every assertion in §3 and §4: those stamps name
# what the ANALYSIS found and this one names what was EMITTED, so an arm that
# wants the emitted text must read `REQ_WHY` and an arm that wants the
# derivation must not.
#
# =========================================================================
# THE CONTROL DOES NOT SHARE A SOURCE WITH WHAT IT CONTROLS
# =========================================================================
# docs/dev/learnings.md §3, and it shapes every assertion here. Each stamp's
# value is a field the compiler computed; this file never reads that field.
# It reads the EMITTED C — the loop bound's own name, the clamp statement,
# the `memchr` call — and asserts the BICONDITIONAL against the stamp. A
# stamp that drifted from the text it names is a RED in both directions.
#
# TWO OF THE THREE MECHANISMS HAVE NO ANSWER-LEVEL DETECTOR AT ALL, which is
# why they need a structural gate rather than a corpus cell:
# [OPT-ANCHOR-VM]'s bound removes only attempts the artifact would have run
# and FAILED, and [OPT-REQBYTE]'s `memchr` (emitted in the sound sense) only
# returns NOMATCH where the attempt loop would have. [OPT-ENDWIN] IS
# answer-detectable (a window one byte too narrow drops a legal match) and
# its `.rxt` cases carry that half; the section here is its structural half.
#
# EVERY SECTION CARRIES A POPULATION FLOOR (K35). An assertion of the form
# "every artifact that stamps X also contains Y" is vacuously green when
# nothing stamps X, and three checks in this tree have already shipped in
# exactly that state. Each section therefore counts its own non-default
# population and FAILS on a count below its floor.
#
# Usage: bash tests/codegen/run_prechecks.sh
# Env: PCREC (default build/pcrec), CC, KEEP=1 to keep the temp dir.

set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
KEEP="${KEEP:-0}"
. "$ROOT_DIR/tests/lib/gen_timeout.sh"   # [K37] pcrec_run
. "$ROOT_DIR/tests/lib/cc_resolve.sh"    # [MACPORT] resolves a real GNU gcc into CC

WORKDIR="$(mktemp -d)"
cleanup() {
    if [ "$KEEP" = "1" ]; then echo "prechecks: KEEP=1, temp dir: $WORKDIR" >&2
    else rm -rf "$WORKDIR"; fi
}
trap cleanup EXIT

pass=0; fail=0
ok()  { echo "PASS: $1"; pass=$((pass + 1)); }
bad() { echo "FAIL: $1" >&2; fail=$((fail + 1)); }

[ -x "$PCREC" ] || { echo "FAIL: prechecks: no compiler at $PCREC — run \`make\` first" >&2; exit 1; }

# D172 S3 (job 600): every compile below carries the `cover` row's deny
# (registry.md §6¶8a), run_scan_edge_census.sh's COVER_DENY. A fixed-width
# window is a `cover` artifact by default, whose search runs no pre-check and
# no scan (REQ_WHY reads "dominated" there); the deny renders the build before
# S3, and every artifact that is not cover is byte-identical under it (job
# 600's census: the default arm's movers are exactly the cover artifacts), so
# the deny re-aims the witnesses that became cover and moves nothing else.
# No caller passes a --memfn= of its own (the CLI's last --memfn= wins).
COVER_DENY=--memfn=no-window-search
# [LANDWALK] stage 1 (lane p1tri, 2026-10-30), the same shape: a pattern the
# `landmark-walk` LOCATE row takes runs its pre-check inside the walk, or none
# (tuning.md §2.54), and its walk loop
# keeps a `landmark_position` local of its own, so every compile below also
# carries the walk's deny (tuning.md §2.54). A pattern the walk declines is
# byte-identical under it (the deny is masked out of rx_info.flags; tests/
# codegen/run_landmark_walk.sh holds that), so the deny re-aims the witnesses
# the walk took and moves nothing else. The walk's own pre-check is
# run_landmark_walk.sh's.
WALK_DENY=-fno-landmark-walk
# emit <outfile> <pattern> [extra args...]   (0 = compiled, non-0 = refused)
emit() {
    local out="$1" pat="$2"; shift 2
    pcrec_run "$PCREC" -p rx --features all $COVER_DENY $WALK_DENY "$@" -o "$out" --pattern "$pat" >/dev/null 2>&1
}
# the value of a string stamp, or the empty string when the macro is absent
stamp() { sed -n "s/^#define RX_$2 \"\\(.*\\)\"\$/\\1/p" "$1" | head -1; }
# [OPT-LITSCAN] S1 step 6: the RUN pre-check is a call of a file-scope search
# block written by the offset-skip block's own emitter (`ofs_test_emit_fn`):
# `rx_reqrun` for the window and, [K66], `rx_reqrun_whole`. `reqrun_fn FILE
# [whole]` prints that block; PRECHK_RE matches either pre-check form's text
# (the one-byte check's memchr, or a call of the run block) and NOT the
# candidate-start prefilter's own memchr, which scans `pos`/`scan_position`.
# the run pre-check's LOOP: since R4e'.0b the helper rx_reqrun[_X]__body (rx_reqrun[_X] is its one-call selector)
reqrun_fn() { sed -n "/^static inline size_t rx_reqrun${2:+_$2}__body(/,/^}\$/p" "$1"; }
PRECHK_RE='memchr(subject + search_from,\|rx_reqrun(subject, subject_length, search_from)'
# reqrun_scans FILE BYTE: the window block's memchr is for BYTE
reqrun_scans() { reqrun_fn "$1" | grep -q "memchr(subject + pos[ +0-9]*, $2, n - pos"; }
# [OPT-LITSCAN] S4 C3: a REQ_RUN stamp `hex@idx[/mask]`'s scan position as
# its member bytes -- `T[idx]` alone for an exact position, `T[idx]` and
# `T[idx] | ~K[idx]` for a pair (the block's two streams). [RUN-POS-SET]
# (S2, PCREC_MAX_REQ_RUN_POS_SET 2 -> 128): a set-form stamp (tuning.md
# §2.28¶7, `[6163][6264]65@0`) names position idx's members itself, each
# bracketed `hh` or `hh-hh` range expanded in ascending order -- a
# two-member set is scanned as the same two streams as a pair.
run_scan_members() {
    local hex="${1%%@*}" rest="${1#*@}" idx t k=255 i=0 tok m lo hi out=""
    idx="${rest%%/*}"
    if [ "$hex" != "${hex#*[}" ]; then
        while [ -n "$hex" ]; do
            if [ "${hex:0:1}" = "[" ]; then tok="${hex%%]*}"; tok="${tok#[}"; hex="${hex#*]}"
            else tok="${hex:0:2}"; hex="${hex:2}"; fi
            [ "$i" -eq "$idx" ] && break
            i=$((i + 1))
        done
        while [ -n "$tok" ]; do
            if [ "${tok:2:1}" = "-" ]; then lo=$((16#${tok:0:2})); hi=$((16#${tok:3:2})); tok="${tok:5}"
            else lo=$((16#${tok:0:2})); hi=$lo; tok="${tok:2}"; fi
            while [ "$lo" -le "$hi" ]; do out="$out $lo"; lo=$((lo + 1)); done
        done
        echo $out; return
    fi
    t=$((16#${hex:$((idx * 2)):2}))
    [ "$rest" != "${rest#*/}" ] && { m="${rest#*/}"; k=$((16#${m:$((idx * 2)):2})); }
    if [ "$k" -eq 255 ]; then echo "$t"; else echo "$t $(( t | (~k & 255) ))"; fi
}
# reqrun_scans_run FILE RUNSTAMP: the window block scans every member of the
# run's scan position, and a pair's two streams are both there.
# D172 S3 final review EMIT-1 (lane s3fix; re-aimed by lane s3m, job 621's
# red): a pair's two streams are searched in bounded look-aheads, each from
# its own kept hit (`ha`/`hb`) to its window end `e`, so a pair member's
# memchr reads `memchr(subject + ha, T, e - ha)` / `(subject + hb, M, e - hb)`
# rather than the exact position's `(subject + pos.., B, n - pos..)`.
reqrun_scans_run() {
    set -- "$1" $(run_scan_members "$2")
    [ $# -eq 2 ] && { reqrun_scans "$1" "$2"; return; }
    [ $# -eq 3 ] || return 1   # a wider set position: not a two-stream scan
    reqrun_fn "$1" | grep -q "memchr(subject + ha, $2, e - ha)" &&
        reqrun_fn "$1" | grep -q "memchr(subject + hb, $3, e - hb)"
}

# =========================================================================
# SECTION 1 — [OPT-ANCHOR-VM]: <PREFIX>_VM_START and the bound it names
# =========================================================================
#
# THE ENGINE DISCRIMINATOR IS THE EMITTED SEARCH LOOP, never `RX_ENGINE`:
# reading a macro to decide which artifacts to check the macros on is the
# circularity `run_dfa_stamps.sh` refuses by name. A VM artifact is one whose
# text contains the attempt loop's own continue test.
is_vm() { grep -q 'if (attempt_position >= ' "$1"; }

# §1.1 — the three values, on witnesses whose anchor is unambiguous.
#
# `(?m)^abc` IS THE LOAD-BEARING ROW. A multiline `^` holds after every
# newline, so it anchors nothing and the walk must answer `unanchored` — the
# D62 control-3 hazard `src/opt/possessify.c` recorded as a measured
# miscompile, restated as a test rather than as a comment.
while IFS='%' read -r pat _sep want; do
    [ -n "$pat" ] || continue
    a="$WORKDIR/s1_$(echo "$want" | tr -dc a-z)_$RANDOM.c"
    if ! emit "$a" "$pat" --engine=vm; then
        bad "[1.1] $pat: --engine=vm refused; expected a VM artifact stamping $want"
        continue
    fi
    got="$(stamp "$a" VM_START)"
    [ "$got" = "$want" ] \
        && ok "[1.1] $pat -> RX_VM_START \"$got\"" \
        || bad "[1.1] $pat: RX_VM_START is \"${got:-<absent>}\", expected \"$want\""
    # The BICONDITIONAL against the emitted text, at the same witness.
    if [ "$got" = "unanchored" ]; then
        grep -q 'if (attempt_position >= subject_length) return 0;' "$a" \
            && ok "[1.1b] $pat: unanchored artifact keeps the unbounded loop text" \
            || bad "[1.1b] $pat: stamps \"unanchored\" but its loop test is not the unbounded one"
        # RE-AIMED 2026-11-12 (lane minw, [FIND-MINW] abi 103): an unanchored VM artifact now
        # declares attempt_max as the minimum-width stop (subject_length - W); what it must
        # never declare is the ANCHORED bound (= search_from).
        grep -q 'const size_t attempt_max = search_from;' "$a" \
            && bad "[1.1b] $pat: stamps \"unanchored\" and still declares the anchored attempt_max (= search_from)" \
            || ok "[1.1b] $pat: unanchored artifact declares no anchored attempt_max"
    else
        grep -q 'const size_t attempt_max = search_from;' "$a" \
            && grep -q 'if (attempt_position >= attempt_max) return 0;' "$a" \
            && ok "[1.1b] $pat: bounded artifact declares attempt_max and reads it in the loop" \
            || bad "[1.1b] $pat: stamps \"$got\" but the emitted loop is not bounded by attempt_max"
    fi
done <<'ROWS'
^abc%%anchored
\Aabc%%anchored
^(a|b)+$%%anchored
\Gabc%%gstart
(?m)^abc%%unanchored
abc%%unanchored
^a|b%%unanchored
ROWS

# §1.2 — THE DENIAL LEAVES NO TRACE. `--harness=no-vm-anchor-bound` must produce the
# artifact an unanchored pattern would have produced, not a third shape:
# that is what makes `make test-axes`' own sweep of this bit a control.
if emit "$WORKDIR/s1_deny.c" '^abc' --engine=vm --harness=no-vm-anchor-bound; then
    got="$(stamp "$WORKDIR/s1_deny.c" VM_START)"
    if [ "$got" = "unanchored" ] \
       && grep -q 'if (attempt_position >= subject_length) return 0;' "$WORKDIR/s1_deny.c" \
       && ! grep -q 'const size_t attempt_max = search_from;' "$WORKDIR/s1_deny.c"; then   # re-aimed, lane minw: the width stop may declare attempt_max
        ok "[1.2] --harness=no-vm-anchor-bound: ^abc stamps \"unanchored\" and emits the unbounded loop"
    else
        bad "[1.2] --harness=no-vm-anchor-bound: ^abc stamps \"${got:-<absent>}\" / bound text still present"
    fi
else
    bad "[1.2] --harness=no-vm-anchor-bound: ^abc refused"
fi

# §1.3 — THE AGREEMENT WITH THE OTHER ENGINE, read off both artifacts'
# emitted text. `src/gen/emit_dfa.c` asserts the same implication inside the
# compiler, where it can see both derivations at once; this is the
# independent third term — if the AST proves `anchored`, the DFA route's own
# `start_max` must be the fully-`^`-anchored one. The converse is NOT
# asserted: the subset construction knows strictly more.
for pat in '^abc' '\Aab+c' '^(?:ab|cd)$'; do
    emit "$WORKDIR/s1_v.c" "$pat" --engine=vm || { bad "[1.3] $pat: --engine=vm refused"; continue; }
    [ "$(stamp "$WORKDIR/s1_v.c" VM_START)" = "anchored" ] || { bad "[1.3] $pat: VM side does not stamp anchored"; continue; }
    if emit "$WORKDIR/s1_d.c" "$pat" --engine=dfa; then
        grep -q 'const size_t start_max = 0 ' "$WORKDIR/s1_d.c" \
            && ok "[1.3] $pat: AST says anchored and the DFA route writes start_max = 0" \
            || bad "[1.3] $pat: AST says anchored but the DFA route's start_max is not 0"
    else
        ok "[1.3] $pat: no DFA route to cross-check (--engine=dfa refuses); VM side asserted above"
    fi
done

# §1.3b — THE MINIMUM-WIDTH STOP's EMITTED TEXT ([FIND-MINW], tuning.md §2.55;
# lane s1fix, review r1-s1 CHECKS-2). The positive replacement for what §1.1b
# and §1.2 gave up when the unanchored VM artifact began declaring
# `attempt_max`: each site's text is PRESENT by default and ABSENT under the
# test-only lever `--harness=no-min-width` (the built pcrec-harness), so a
# deleted emitter line and a lever that stopped reaching it both go red.
# Sites: the VM entry check and the VM attempt loop's bound (`a(b|c)+d`, W=3),
# and the DFA front check and `pf_close`'s block check (`cat|dog|...`, W=3).
HBIN="${PCREC_HARNESS:-$(dirname "${PCREC:-$ROOT_DIR/build/pcrec}")/pcrec-harness}"   # the built harness beside the compiler under test
if [ ! -x "$HBIN" ]; then
    bad "[1.3b] no pcrec-harness at $HBIN -- run \`make\` first"
else
    mw_row() {   # mw_row <label> <pattern> <ERE of the site> [engine arg]
        local label="$1" pat="$2" re="$3" eng="${4:-}" on="$WORKDIR/mw_on.c" off="$WORKDIR/mw_off.c"
        emit "$on" "$pat" $eng || { bad "[1.3b] $label: $pat refused"; return; }
        pcrec_run "$HBIN" -p rx --features all $COVER_DENY $WALK_DENY $eng --harness=no-min-width -o "$off" --pattern "$pat" >/dev/null 2>&1 || { bad "[1.3b] $label: $pat refused under the lever"; return; }
        if grep -Eq "$re" "$on" && ! grep -Eq "$re" "$off"; then
            ok "[1.3b] $label: $pat emits the stop by default and not under --harness=no-min-width"
        else
            bad "[1.3b] $label: $pat -- the stop's text must be present by default and absent under the lever"
        fi
    }
    mw_row "VM entry check"      'a(b|c)+d' '^    if \(subject_length - search_from < 3ULL\) return 0;$' --engine=vm
    mw_row "VM attempt bound"    'a(b|c)+d' '^    const size_t attempt_max = subject_length - 3ULL;$' --engine=vm
    mw_row "DFA front check"     'cat|dog|cow|calf|camel' '^    if \(subject_length - search_from < 3ULL\) return 0;$'
    mw_row "DFA pf_close check"  'cat|dog|cow|calf|camel' '^ {8,}if \(subject_length - [a-z_]+ < 3ULL\) return 0;$'
fi

# §1.4 — THE POPULATION FLOOR over the shipped corpus, so §1.1's
# biconditional is not a statement about seven hand-written patterns. Every
# `pattern` line of one corpus file that leads with `^`, forced onto the VM.
S1_FLOOR=3
s1_anch=0; s1_vm=0
while IFS= read -r pat; do
    [ -n "$pat" ] || continue
    emit "$WORKDIR/s1_c.c" "$pat" --engine=vm || continue
    is_vm "$WORKDIR/s1_c.c" || continue
    s1_vm=$((s1_vm + 1))
    case "$(stamp "$WORKDIR/s1_c.c" VM_START)" in
        anchored|gstart) s1_anch=$((s1_anch + 1)) ;;
    esac
done <<'PATS'
^abc$
^(?:foo|bar)baz
\A[0-9]{3}-[0-9]{4}\z
^\s*#
(?m)^x
[a-z]+@[a-z]+
PATS
[ "$s1_vm" -ge 5 ] \
    && ok "[1.4] the floor's own population is live: $s1_vm VM artifacts built" \
    || bad "[1.4] only $s1_vm VM artifacts built — the floor below measures nothing"
[ "$s1_anch" -ge "$S1_FLOOR" ] \
    && ok "[1.4] $s1_anch of $s1_vm VM artifacts carry a start bound (floor $S1_FLOOR)" \
    || bad "[1.4] only $s1_anch VM artifacts carry a start bound, floor is $S1_FLOOR — §1.1's biconditional may be vacuous"

# =========================================================================
# SECTION 2 — [OPT-ENDWIN]: <PREFIX>_END_WINDOW and the clamp it names
# =========================================================================
#
# THE STAMP IS A STRING BECAUSE 0 IS A LEGAL WINDOW (a `\z` pattern of
# maximum width 0 may begin only at the subject's end), so this section reads
# `"none"` as the decline and any other value as a decimal bound — and then
# requires the EMITTED CLAMP to carry that same number as a C literal.
#
# THE ANSWER-LEVEL HALF OF THIS MECHANISM LIVES ELSEWHERE:
# tests/assertions/end_window.rxt, 66 oracle-verified cases. This section is
# the structural half — that the bound was DERIVED, that a declining pattern
# emitted no clamp at all, and that the two agree.

# [OPT-REVEND] L2: on a DFA artifact an end-pinned pattern's search is the
# `rev-end` walk, which asks no WINDOW (the walk starts at the end), so the
# window is the walk's DENIED form: §2.1 and §2.5 compile with `-fno-rev-end`,
# and §2.6 holds the default's absence to the walk.
#
# §2.1 — the derived bound on witnesses whose arithmetic is checkable by hand,
# and the four structural declines.
while IFS='%' read -r pat _sep want; do
    [ -n "$pat" ] || continue
    a="$WORKDIR/s2_$RANDOM$RANDOM.c"
    if ! emit "$a" "$pat" -fno-rev-end; then
        bad "[2.1] $pat: refused; expected RX_END_WINDOW \"$want\""
        continue
    fi
    got="$(stamp "$a" END_WINDOW)"
    [ "$got" = "$want" ] \
        && ok "[2.1] $pat -> RX_END_WINDOW \"$got\"" \
        || bad "[2.1] $pat: RX_END_WINDOW is \"${got:-<absent>}\", expected \"$want\""
    # The BICONDITIONAL against the emitted clamp, at the same witness: the
    # stamp's number and the clamp's literal are the same fact, so they are
    # compared rather than each checked for plausibility.
    nclamp="$(grep -c "search_from = subject_length - ${got}ULL;" "$a" 2>/dev/null || true)"
    if [ "$got" = "none" ]; then
        grep -q 'search_from = subject_length - ' "$a" \
            && bad "[2.1b] $pat: stamps \"none\" and still emits an end-window clamp" \
            || ok "[2.1b] $pat: declining artifact emits no clamp"
    else
        [ "${nclamp:-0}" -ge 1 ] \
            && ok "[2.1b] $pat: the clamp carries the stamped bound $got" \
            || bad "[2.1b] $pat: stamps \"$got\" but no clamp to subject_length - ${got}ULL is emitted"
    fi
done <<'ROWS'
abc$%%4
abc\z%%3
abc\Z%%4
(?:foo|barbaz)$%%7
a{0,4}$%%5
\z%%0
$%%1
^abc$%%4
(ab)(c)$%%4
abc%%none
(?m)abc$%%none
a+$%%none
\Gabc$%%none
abc(?=\n)$%%4
abc(?=\z)%%none
(\1)?abc$%%none
ROWS
# [K178] the lookahead row was `abc(?=x)$`: the never-match proof now reads only
# reachable states and sees `x` then end-of-subject contradict, so that
# pattern is the empty engine (stamp "none"); `abc(?=\n)$` is the same
# zero-width-lookahead witness that CAN match ("abc\n"), window 4 unchanged.

# §2.2 — THE DENIAL LEAVES NO TRACE, `--harness=no-end-window` on a witness that
# otherwise carries a bound.
if emit "$WORKDIR/s2_deny.c" 'abc$' --harness=no-end-window; then
    got="$(stamp "$WORKDIR/s2_deny.c" END_WINDOW)"
    if [ "$got" = "none" ] && ! grep -q 'search_from = subject_length - ' "$WORKDIR/s2_deny.c"; then
        ok "[2.2] --harness=no-end-window: abc\$ stamps \"none\" and emits no clamp"
    else
        bad "[2.2] --harness=no-end-window: abc\$ stamps \"${got:-<absent>}\" / clamp text still present"
    fi
else
    bad "[2.2] --harness=no-end-window: abc\$ refused"
fi

# §2.3 — BOTH ENGINES CARRY IT, which is the half a DFA-only sweep would
# miss: the stamp is family (a) and the clamp is one emitter read from two
# search entries. Both engines run `(ab)(c)$` (its groups are at fixed places).
for e in dfa vm; do
    if emit "$WORKDIR/s2_$e.c" '(ab)(c)$' --engine=$e -fno-rev-end; then
        [ "$(stamp "$WORKDIR/s2_$e.c" END_WINDOW)" = "4" ] \
            && grep -q 'search_from = subject_length - 4ULL;' "$WORKDIR/s2_$e.c" \
            && ok "[2.3] --engine=$e: (ab)(c)\$ stamps 4 and clamps to it" \
            || bad "[2.3] --engine=$e: (ab)(c)\$ does not carry the window in both the stamp and the clamp"
    else
        bad "[2.3] --engine=$e: (ab)(c)\$ refused"
    fi
done

# §2.4 — THE ENCODING DECLINE, measured rather than asserted. Under a
# multi-byte encoding the clamp could land inside a character, which is a
# WRONG ANSWER and not a wasted attempt (K49/K50) — so the analysis must
# decline there even though the pattern's shape is identical.
if emit "$WORKDIR/s2_utf8.c" 'abc$' -e utf8; then
    got="$(stamp "$WORKDIR/s2_utf8.c" END_WINDOW)"
    [ "$got" = "none" ] \
        && ok "[2.4] -e utf8: abc\$ declines (stamps \"none\"), the mid-character hazard" \
        || bad "[2.4] -e utf8: abc\$ stamps \"$got\" — the encoding decline is not in force"
else
    bad "[2.4] -e utf8: abc\$ refused"
fi

# §2.5 — THE POPULATION FLOOR (K35). §2.1's biconditional is a statement
# about fifteen hand-written patterns unless something says the derived half
# is reachable at all; this counts the corpus file written for the mechanism.
S2_FLOOR=8
s2_win=0; s2_tot=0
while IFS= read -r pat; do
    [ -n "$pat" ] || continue
    s2_tot=$((s2_tot + 1))
    emit "$WORKDIR/s2_c.c" "$pat" -fno-rev-end || continue
    [ "$(stamp "$WORKDIR/s2_c.c" END_WINDOW)" = "none" ] || s2_win=$((s2_win + 1))
done < <(sed -n 's/^pattern //p' "$ROOT_DIR/tests/assertions/end_window.rxt")
[ "$s2_tot" -ge 12 ] \
    && ok "[2.5] the floor's own population is live: $s2_tot patterns read from tests/assertions/end_window.rxt" \
    || bad "[2.5] only $s2_tot patterns extracted from tests/assertions/end_window.rxt — the floor below measures nothing"
[ "$s2_win" -ge "$S2_FLOOR" ] \
    && ok "[2.5] $s2_win of $s2_tot corpus patterns carry an end window (floor $S2_FLOOR)" \
    || bad "[2.5] only $s2_win corpus patterns carry an end window, floor is $S2_FLOOR — §2.1 may be vacuous"

# §2.6 — [OPT-REVEND] L2: the default build's walk supersedes the window. A
# witness §2.1 bounds reads `RX_DFA_SCAN "rev-end"`, `RX_END_WINDOW "none"`
# (the slot is not on the walk's path) and emits no clamp; the same pattern
# under `--engine=vm` (no walk) keeps the window.
for pat in 'abc$' '\z' 'a{0,4}$'; do
    if emit "$WORKDIR/s2_rev.c" "$pat"; then
        [ "$(stamp "$WORKDIR/s2_rev.c" DFA_SCAN)" = "rev-end" ] \
            && [ "$(stamp "$WORKDIR/s2_rev.c" END_WINDOW)" = "none" ] \
            && ! grep -q 'search_from = subject_length - ' "$WORKDIR/s2_rev.c" \
            && ok "[2.6] $pat: the walk (rev-end) asks no window, stamps \"none\" and emits no clamp" \
            || bad "[2.6] $pat: expected RX_DFA_SCAN \"rev-end\" with RX_END_WINDOW \"none\" and no clamp, got scan \"$(stamp "$WORKDIR/s2_rev.c" DFA_SCAN)\" window \"$(stamp "$WORKDIR/s2_rev.c" END_WINDOW)\""
    else
        bad "[2.6] $pat: refused"
    fi
done
if emit "$WORKDIR/s2_revvm.c" 'abc$' --engine=vm; then
    [ "$(stamp "$WORKDIR/s2_revvm.c" END_WINDOW)" = "4" ] \
        && ok "[2.6] --engine=vm: abc\$ keeps the window (4): no walk on that route" \
        || bad "[2.6] --engine=vm: abc\$ stamps \"$(stamp "$WORKDIR/s2_revvm.c" END_WINDOW)\", expected 4"
else
    bad "[2.6] --engine=vm: abc\$ refused"
fi

# =========================================================================
# SECTION 3 — [OPT-REQBYTE]: <PREFIX>_REQ_BYTE and the memchr it names
# =========================================================================
#
# The stamp is a decimal string or `"none"`, and the emitted pre-check
# carries the same number as a `memchr` argument. As in §1 and §2 the
# assertion is the BICONDITIONAL between them, read off the artifact's text.

# §3.1 — the derived byte AND the derived run, on witnesses covering every arm
# of the walk that can contribute one and every arm that must decline.
#
# EVERY ROW CARRIES BOTH STAMPS, because since [OPTLOOP.2] batch 2 the two
# facts are chosen together: a pattern with a run of two or more bytes emits
# the RUN check and `RX_REQ_BYTE` is then the run's own scan member, while a
# pattern with a byte and no run emits the one-byte check with the whole
# necessary SET's own pick. A row asserting only one of the two could not tell
# those apart, which is the population split the whole section turns on.
#
# THE `@` IS THE SEARCHING SITE'S (R-38 K38-2, span_runs_sheet.md §4.1's
# first-match table): the pre-check's run reply where its run part renders,
# else the `cover`/run-pinned window site's member, else no `@` -- so a
# `dominated` VM artifact whose prefilter is not run-pinned (`(a)(b)`,
# `(?<=xyz)ab`, utf8's `é` here) stamps the run with no `@`. (`(?<=xyz)ab`
# stated `xyzab` at K -3 at span_arms L3 until review r65 A's pick rule kept
# the consumed `ab` where a forward scan may re-enter.)
#
# THE EXPECTED VALUES ARE LITERALS, hand-derived from the shipped prior and
# from the walk's stated arms, NEVER recomputed here from
# the byte-rate (`pcrec_byte_freq_ppm` until [FINDINGS] B1; the shipped
# default's normalized table since) — a check that recomputed the rule from the table
# would share a source with what it controls (docs/dev/learnings.md §3) and
# would pass under any table at all.
#
# `(?i)abc` is the arm worth naming: D23 folds a caseless literal to a
# two-member class at PARSE time, so there is no singleton left to find — an
# analysis that read the pattern text instead of the lowered tree would answer
# 99 here and emit a `memchr` for `c` that `(?i)abC` legitimately does not
# contain. `a{2,4}b` is the second: a repeat counts as the copies every match
# takes (span_arms R1, D191), so its run is `aab`, the two copies joined to
# the `b` after them, and never a third `a` (a match may take only two).
# `(ab|cd)e` and `e(?i:t)(\d+)y` are the price of a pair (tuning.md §2.60): two
# bytes are two searches, so the single `e` is taken from a rarer pair, by the
# kit in both and by pcrec's own estimate (REQ_BYTE) in the second. Their
# --memfn=no-pair-price rows are the summed rates alone, on both sides.
# A fifth field is the row's compile flags (u3fix, r232: `(?<=xyz)ab` is a VM
# witness, and since [CHECKERS] U3 step 4 the default hosts its lookbehind on the
# DFA, so the row asks for the VM lowering by the row's deny, as [5.12a] does).
while IFS='%' read -r pat _sep want wantrun rowflags; do
    [ -n "$pat" ] || continue
    a="$WORKDIR/s3_$RANDOM$RANDOM.c"
    # shellcheck disable=SC2086
    if ! emit "$a" "$pat" $rowflags; then
        bad "[3.1] $pat: refused; expected RX_REQ_BYTE \"$want\""
        continue
    fi
    got="$(stamp "$a" REQ_BYTE)"
    gotrun="$(stamp "$a" REQ_RUN)"
    [ "$got" = "$want" ] \
        && ok "[3.1] $pat -> RX_REQ_BYTE \"$got\"" \
        || bad "[3.1] $pat: RX_REQ_BYTE is \"${got:-<absent>}\", expected \"$want\""
    [ "$gotrun" = "$wantrun" ] \
        && ok "[3.1r] $pat -> RX_REQ_RUN \"$gotrun\"" \
        || bad "[3.1r] $pat: RX_REQ_RUN is \"${gotrun:-<absent>}\", expected \"$wantrun\""
    # [OPT-PRECHECK-ADMIT] THE EMISSION IS `RX_REQ_WHY`'s QUESTION, NOT THIS
    # STAMP'S. `RX_REQ_BYTE` names what the ANALYSIS found, a fact about the
    # pattern; whether the artifact ACTED on it is the fourth stamp's, and an
    # artifact admitted out by G1/G2 carries a derived byte and no `memchr`.
    # The cross-check is asserted on EVERY row rather than only on the
    # declining ones — otherwise a compiler that stamped `"none"` in both
    # places together would pass it.
    # [OPT-LITSCAN] S4 C3 (abi 59): "nothing necessary" is no byte AND no
    # run, so `RX_REQ_WHY "none"` iff both stamps read "none" — a masked run
    # over an empty set (`(?i)abc`) has no byte and a pre-check.
    gotwhy="$(stamp "$a" REQ_WHY)"
    if { [ "$got" = "none" ] && [ "$gotrun" = "none" ] && [ "$gotwhy" = "none" ]; } \
       || { { [ "$got" != "none" ] || [ "$gotrun" != "none" ]; } && [ "$gotwhy" != "none" ]; }; then
        ok "[3.1w] $pat: RX_REQ_BYTE \"$got\", RX_REQ_RUN \"$gotrun\" and RX_REQ_WHY \"$gotwhy\" agree about whether anything necessary was derived"
    else
        bad "[3.1w] $pat: RX_REQ_BYTE \"$got\", RX_REQ_RUN \"$gotrun\" and RX_REQ_WHY \"$gotwhy\" disagree about whether anything necessary was derived"
    fi
    if [ "$gotwhy" != "emitted" ]; then
        grep -q "$PRECHK_RE" "$a" \
            && bad "[3.1b] $pat: RX_REQ_WHY \"$gotwhy\" and still emits a required-byte memchr" \
            || ok "[3.1b] $pat: RX_REQ_WHY \"$gotwhy\" — no pre-check emitted"
    elif [ "$gotrun" != "none" ]; then
        # The RUN form scans a moving position, so its memchr's second
        # argument is where the stamped byte appears; §4 asserts the loop's
        # own shape and the compare.
        # [OPT-LITSCAN] S4 C3: an exact scan position is the stamped byte
        # (REQ_BYTE == bytes[idx]); a pair is scanned as both members and
        # REQ_BYTE names the set's pick instead (tuning.md §2.27).
        # span_arms L3 (D-6, review r51 READYL3-9 (5)): `@idx` is the KIT's
        # scan position over the WHOLE run, lookbehind bytes included, while
        # REQ_BYTE is pcrec's pick over the CONSUMED positions; at a negative
        # REQ_HANDOFF the two may differ (`(?<=xyz)ab`: `@2` is `z`, the byte
        # `b`), so the scan is checked on `@idx`'s own member there, and on
        # the stamped byte (their equality) everywhere else.
        if [ "$(run_scan_members "$gotrun" | wc -w)" -eq 1 ]; then
            mem="$got"
            case "$(stamp "$a" REQ_HANDOFF)" in -*) mem="$(run_scan_members "$gotrun")" ;; esac
            reqrun_scans "$a" "$mem" \
                && ok "[3.1b] $pat: the run scan's memchr carries the scan position's byte $mem (stamped byte $got)" \
                || bad "[3.1b] $pat: stamps \"$got\" with run \"$gotrun\" but no run-scan memchr for byte $mem is emitted"
        else
            reqrun_scans_run "$a" "$gotrun" \
                && ok "[3.1b] $pat: the run's pair position is scanned on both members ($(run_scan_members "$gotrun"))" \
                || bad "[3.1b] $pat: run \"$gotrun\" has a pair scan position but the block does not scan both members"
        fi
    elif [ "$(stamp "$a" REQ_HANDOFF)" != "none" ]; then
        # [REQ-HANDOFF-L1] THE ONE-BYTE GATE KEEPS ITS POSITION (the handoff's
        # ASSIGN form, written by the kit): the byte is what it searches for,
        # and a miss -- the position read as the subject's length -- answers
        # NOMATCH. tuning.md §2.41.
        grep -qE "^ *size_t handoff_position = .*(== ${got}\)|memchr\(subject \+ search_from, ${got},)" "$a" \
            && ok "[3.1b] $pat: the handoff's one-byte gate searches for the stamped byte $got" \
            || bad "[3.1b] $pat: stamps \"$got\" with a handoff but the gate does not search for that byte"
        awk '/^ *size_t handoff_position = / { on = 1; next }
             on { if ($0 ~ /handoff_position (==|>=) \(?subject_length\)?/) cond = 1
                  if (cond && $0 ~ /return 0;/) { good = 1; exit }
                  if (++n > 3) exit }
             END { exit !good }' "$a" \
            && ok "[3.1c] $pat: the handoff's gate returns NOMATCH when the byte is ABSENT" \
            || bad "[3.1c] $pat: the handoff's gate does not answer NOMATCH on a miss"
    else
        grep -q "memchr(subject + search_from, ${got}, subject_length - search_from)" "$a" \
            && ok "[3.1b] $pat: the memchr carries the stamped byte $got" \
            || bad "[3.1b] $pat: stamps \"$got\" but no memchr for that byte is emitted"
        # THE SENSE OF THE TEST, asserted separately from its argument,
        # because the sabotage row inverts exactly this and leaves the byte
        # alone. `!memchr(...)` returns 0 when the byte is ABSENT.
        grep -q '!memchr(subject + search_from,' "$a" \
            && ok "[3.1c] $pat: the pre-check returns NOMATCH when the byte is ABSENT" \
            || bad "[3.1c] $pat: the pre-check's sense is not '!memchr(...)' — it may be inverted"
    fi
done <<'ROWS'
<[a-z]+>%%62%none
a=b%%61%613d62@1
abc%%98%616263@1
\w+@\w+%%64%none
x(?:yz)+%%122%78797a@2
(ab|cd)e%%101%[6163][6264]65@2
(ab|cd)e%%101%[6163][6264]65@0%--memfn=no-pair-price
e(?i:t)(\d+)y%%101%65[5474][30-39]@0
e(?i:t)(\d+)y%%121%65[5474][30-39]@1%--memfn=no-pair-price
(a)(b)%%98%6162
[^x]c%%99%none
a{2,4}b%%98%616162@2
(a)\1?b%%98%none
foo|bar%%none%[6266][616f][6f72]@0
(?i)abc%%none%414243@1/dfdfdf
a*%%none%none
(?:ab)*c%%99%none
(?<=xyz)ab%%98%6162%-fno-long-lookaround-dfa
q%%113%none
ROWS

# §3.2 — THE DENIAL LEAVES NO TRACE, and `-fno-req-byte` denies the RUN with
# it: there is no run check without a byte to scan for, so a denied build must
# be indistinguishable from a pattern with neither fact.
if emit "$WORKDIR/s3_deny.c" 'a=b' -fno-req-byte; then
    got="$(stamp "$WORKDIR/s3_deny.c" REQ_BYTE)"
    gotrun="$(stamp "$WORKDIR/s3_deny.c" REQ_RUN)"
    if [ "$got" = "none" ] && [ "$gotrun" = "none" ] \
       && ! grep -q "$PRECHK_RE" "$WORKDIR/s3_deny.c"; then
        ok "[3.2] -fno-req-byte: a=b stamps \"none\" for BOTH facts and emits no pre-check"
    else
        bad "[3.2] -fno-req-byte: a=b stamps byte \"${got:-<absent>}\" / run \"${gotrun:-<absent>}\" / pre-check text still present"
    fi
else
    bad "[3.2] -fno-req-byte: a=b refused"
fi

# §3.3 — BOTH ENGINES, and the VM route is the one the mechanism exists for:
# a backreference declines the hybrid prefilter outright, so the pre-check is
# the only whole-window fact such an artifact can act on.
for e in dfa vm; do
    if emit "$WORKDIR/s3_$e.c" '(a)b\1=z' --engine=$e; then
        # `=z` is a two-byte necessary RUN — the backreference breaks
        # contiguity to its left — and of its two members `z` (498 ppm) is
        # rarer than `=` (3,323), so the scan member is `z` (122) at index 1,
        # which is ALSO what the one-byte rule picked before the run existed.
        # That coincidence is why this row still reads 122, and why the run
        # stamp is asserted beside it rather than instead of it.
        [ "$(stamp "$WORKDIR/s3_$e.c" REQ_BYTE)" = "122" ] \
            && [ "$(stamp "$WORKDIR/s3_$e.c" REQ_RUN)" = "3d7a@1" ] \
            && reqrun_scans "$WORKDIR/s3_$e.c" 122 \
            && ok "[3.3] --engine=$e: a backreference pattern stamps 122 / 3d7a@1 and emits its run scan" \
            || bad "[3.3] --engine=$e: the backreference witness does not carry the byte and run in both the stamps and the emitted scan"
    else
        ok "[3.3] --engine=$e: the backreference witness is refused by this engine (do-or-die), nothing to check"
    fi
done
if emit "$WORKDIR/s3_pf.c" '(a)b\1=z' --engine=vm; then
    [ "$(stamp "$WORKDIR/s3_pf.c" VM_PREFILTER)" = "none" ] \
        && ok "[3.3b] the VM witness really has NO prefilter — the pre-check is its only whole-window fact" \
        || bad "[3.3b] the VM witness carries a prefilter; §3.3's population is not the declined one it claims"
fi

# §3.4 — THE NULL-SUBJECT OBLIGATION, asserted on the emitted text rather
# than left to UBSan to find in some later run: `memchr(NULL, c, 0)` is
# undefined and match_api.md §3.1 permits a legal empty subject, so the
# window-empty arm must come FIRST and must short-circuit.
# Asserted on BOTH emitted shapes, because the obligation is the same and the
# text is not: the one-byte check folds the empty-window arm into its own `||`,
# and the run check's `rx_reqrun` block opens with its loop guard
# `pos + L-1 < n`, false on an empty window, so its memchr is never reached
# there and the block returns `n` (S1 step 6; before it, a standalone
# `return 0;` above the scan loop).
if emit "$WORKDIR/s3_null1.c" '\w+@\w+'; then
    grep -q 'if (subject_length <= search_from ||' "$WORKDIR/s3_null1.c" \
        && ok "[3.4] the one-byte pre-check tests the window for emptiness before dereferencing the subject" \
        || bad "[3.4] the one-byte pre-check's empty-window arm is missing or not first — memchr(NULL, c, 0) is UB"
fi
# [OPT-LITSCAN] S1: on the default build `a=b`'s offset-set prefilter now
# verifies the whole run, so G1 elides the pre-check (tuning.md §2.29);
# `-fno-offset-skip` restores the pre-S1 artifact whose run check this reads.
if emit "$WORKDIR/s3_null2.c" 'a=b' -fno-offset-skip; then
    reqrun_fn "$WORKDIR/s3_null2.c" | sed -n '3p' | grep -qxF '    while (pos + 2 < n) {' \
        && ok "[3.4b] the run pre-check's block tests the window for emptiness before dereferencing the subject" \
        || bad "[3.4b] the run pre-check block's first statement is not its loop guard — memchr(NULL, c, 0) is UB"
fi

# §3.5 — THE POPULATION FLOOR (K35), over patterns the shipped corpus really
# contains rather than over §3.1's own sixteen.
S3_FLOOR=6
S3_RUN_FLOOR=2
s3_have=0; s3_tot=0; s3_run=0
while IFS= read -r pat; do
    [ -n "$pat" ] || continue
    s3_tot=$((s3_tot + 1))
    emit "$WORKDIR/s3_c.c" "$pat" || continue
    [ "$(stamp "$WORKDIR/s3_c.c" REQ_BYTE)" = "none" ] || s3_have=$((s3_have + 1))
    [ "$(stamp "$WORKDIR/s3_c.c" REQ_RUN)" = "none" ] || s3_run=$((s3_run + 1))
done < <(sed -n 's/^pattern //p' "$ROOT_DIR/tests/base/alternation.rxt" \
                                 "$ROOT_DIR/tests/base/classes.rxt" \
                                 "$ROOT_DIR/tests/base/bounded_repeats.rxt")
[ "$s3_tot" -ge 30 ] \
    && ok "[3.5] the floor's own population is live: $s3_tot corpus patterns read" \
    || bad "[3.5] only $s3_tot corpus patterns extracted — the floor below measures nothing"
[ "$s3_have" -ge "$S3_FLOOR" ] \
    && ok "[3.5] $s3_have of $s3_tot corpus patterns carry a required byte (floor $S3_FLOOR)" \
    || bad "[3.5] only $s3_have corpus patterns carry a required byte, floor is $S3_FLOOR — §3.1 may be vacuous"
[ "$s3_run" -ge "$S3_RUN_FLOOR" ] \
    && ok "[3.5r] $s3_run of $s3_tot corpus patterns carry a required RUN (floor $S3_RUN_FLOOR)" \
    || bad "[3.5r] only $s3_run corpus patterns carry a required run, floor is $S3_RUN_FLOOR — §4 may be vacuous"

# §3.6 — THE MULTI-BYTE SHAPE, UNDER ITS OWN ENCODING. Every §3.1 witness
# compiles under the BYTE encoding, so the derived byte's LEAD-vs-TRAILING
# choice and the caseless fold's INTERSECTION rule are exercised only by the
# identity sweep — never by this file — until now. `(?i)é` folds to {é, É} —
# 0xC3 0xA9 / 0xC3 0x89 — whose two-byte encodings share only their LEAD
# byte, so the derived byte (no run in sight, `rb_pick`'s own path) is the
# INTERSECTION 0xC3 (195), not either trailing byte: an analysis that read
# pattern text instead of the lowered per-byte contribution set would answer
# "none" here, §3.1's own `(?i)abc` lesson one encoding over.
# THE VALUES MOVED AT [OPTLOOP.2] BATCH 2 AND THE REASON IS THE WHOLE POINT OF
# THE ENCODING RULE. The frequency prior is a fact about a corpus under ONE
# encoding and the shipped table is keyed to `byte` — its entire 0x80-0xFF half
# sits at the 2 ppm floor — so under `-e utf8` the pick DECLINES and falls back
# to `rb_pick`'s own `!bytekey` fallback (rightmost), which is byte for byte
# the pre-[OPT-FREQPICK] answer. That is why `(?i)é` still reads 195 here and
# `-fno-req-run` reproduces the old value on every row: see §3.7b, which
# asserts it directly.
# [OPT-REQRUN-ENC] THE RUN'S OWN `!bytekey` FALLBACK MOVED, 2026-09-26 (the
# census, docs/dev/optloop/reqrunenc_census.md; the same defect O-60 named):
# a run's LEFTMOST member is a UTF-8 LEAD BYTE whenever the run opens
# mid-character, and a lead byte is shared by every character in its script
# block, so a `memchr` scanning for it stops on nearly every byte of a
# non-Latin subject instead of the rare one the literal needs. `rn_scan_index`
# now returns `r->n - 1` (the RIGHTMOST member) under `!bytekey`, matching
# `rb_pick`'s own fallback exactly — one mechanism, two call sites. A run's
# LAST byte can only be a lead byte if the run itself is truncated
# mid-character (an alternation's common suffix stopping between a lead byte
# and its continuation), which the census measured in ZERO of 912 real
# `-e utf8` runs; `x(é|è)y` below is exactly that synthetic edge case, kept
# on the record as the census's own named (never observed) exception rather
# than silently fixed. `é` and `a\x{1F600}b` show the ordinary case: the
# rightmost member is a continuation byte (`0x80-0xBF`), never a lead one,
# so the scan no longer stops on a byte every character in the block shares.
while IFS='%' read -r pat _sep want wantrun; do
    [ -n "$pat" ] || continue
    a="$WORKDIR/s3u_$RANDOM$RANDOM.c"
    if ! emit "$a" "$pat" -e utf8; then
        bad "[3.6] -e utf8: $pat: refused; expected RX_REQ_BYTE \"$want\""
        continue
    fi
    got="$(stamp "$a" REQ_BYTE)"
    gotrun="$(stamp "$a" REQ_RUN)"
    [ "$got" = "$want" ] \
        && ok "[3.6] -e utf8: $pat -> RX_REQ_BYTE \"$got\"" \
        || bad "[3.6] -e utf8: $pat: RX_REQ_BYTE is \"${got:-<absent>}\", expected \"$want\""
    [ "$gotrun" = "$wantrun" ] \
        && ok "[3.6r] -e utf8: $pat -> RX_REQ_RUN \"$gotrun\"" \
        || bad "[3.6r] -e utf8: $pat: RX_REQ_RUN is \"${gotrun:-<absent>}\", expected \"$wantrun\""
    # [OPT-PRECHECK-ADMIT] the same split §3.1 carries: `RX_REQ_BYTE` names
    # what the analysis found, `RX_REQ_WHY` whether the artifact acted on it,
    # and an admitted-out artifact carries a derived byte and no `memchr`.
    gotwhy="$(stamp "$a" REQ_WHY)"
    if [ "$gotwhy" != "emitted" ]; then
        grep -q "$PRECHK_RE" "$a" \
            && bad "[3.6b] -e utf8: $pat: RX_REQ_WHY \"$gotwhy\" and still emits a required-byte memchr" \
            || ok "[3.6b] -e utf8: $pat: RX_REQ_WHY \"$gotwhy\" — no pre-check emitted"
    elif [ "$gotrun" != "none" ]; then
        if [ "$(run_scan_members "$gotrun" | wc -w)" -eq 1 ]; then
            reqrun_scans "$a" "$got" \
                && ok "[3.6b] -e utf8: $pat: the run scan's memchr carries the stamped byte $got" \
                || bad "[3.6b] -e utf8: $pat: stamps \"$got\" but no run-scan memchr for that byte is emitted"
        else
            reqrun_scans_run "$a" "$gotrun" \
                && ok "[3.6b] -e utf8: $pat: the run's pair position is scanned on both members" \
                || bad "[3.6b] -e utf8: $pat: run \"$gotrun\" has a pair scan position the block does not scan on both members"
        fi
    else
        grep -q "memchr(subject + search_from, ${got}, subject_length - search_from)" "$a" \
            && ok "[3.6b] -e utf8: $pat: the memchr carries the stamped byte $got" \
            || bad "[3.6b] -e utf8: $pat: stamps \"$got\" but no memchr for that byte is emitted"
    fi
done <<'ROWS'
é%%169%c3a9
(?i)é%%195%none
x(é|è)y%%121%78c3a879@3/fffffeff
a\x{1F600}b%%98%61f09f988062@5
(?i)k%%none%none
é@%%64%c3a940@2
ROWS

# §3.7 — [OPT-FREQPICK]: WHICH member of the necessary set the check tests.
#
# The rule is "the member with the lowest byte-rate (the shipped default's
# table, `pcrec_byte_freq_ppm` before [FINDINGS] B1), ties broken by
# the rightmost member when it is among the minima and by the largest such byte
# otherwise" (docs/spec/tuning.md §2.27). EVERY EXPECTED BYTE BELOW IS A
# LITERAL DERIVED BY HAND from the shipped table and quoted with its ppm, never
# computed here: a check that recomputed the rule from the same table it is
# checking would pass under any table and would be the shared-source defect
# docs/dev/learnings.md §3 catalogues.
#
# THE POPULATION IS BOTH-DIRECTIONS, which is what makes the arm discriminate.
# Rows 1-4 are patterns whose minimum is NOT the rightmost member, so a
# compiler that kept PCRE2's rule fails them; rows 5-7 are patterns whose
# minimum IS the rightmost, so a compiler that always returned the largest or
# the last byte passes them and must be caught by rows 1-4; row 8 is a TIE at
# the minimum where the rightmost member is among the minima, so a rule that
# broke ties by "largest byte" rather than by the threaded pick fails it.
#
# EVERY ROW IS RUN-FREE (each necessary byte sits between non-literals), so the
# arm reads the one-byte pick and never the run's own scan index — §4 owns that.
# [RUN-POS-SET] S2 (PCREC_MAX_REQ_RUN_POS_SET 2 -> 128) re-aimed the fillers
# from `[0-9]+`/`[a-z]+` to `.+`: a 10- or 26-member class is now a run
# POSITION, so `[0-9]+<[0-9]+>` carried the run `[30-39]3c[30-39]` and the
# arm read the run's pick; `.` (255 members) stays outside every run.
s37_run=0
while IFS='%' read -r pat _sep want why; do
    [ -n "$pat" ] || continue
    a="$WORKDIR/s37_$RANDOM$RANDOM.c"
    if ! emit "$a" "$pat"; then bad "[3.7] $pat: refused"; continue; fi
    [ "$(stamp "$a" REQ_RUN)" = "none" ] || s37_run=$((s37_run + 1))
    got="$(stamp "$a" REQ_BYTE)"
    [ "$got" = "$want" ] \
        && ok "[3.7] $pat -> RX_REQ_BYTE \"$got\" ($why)" \
        || bad "[3.7] $pat: RX_REQ_BYTE is \"${got:-<absent>}\", expected \"$want\" ($why)"
done <<'ROWS'
.+x.+e.+%%120%x 997 ppm beats e 84235 — the rightmost rule would pick e
.+a.+z.+%%122%z 498 beats a 54163 — rightmost agrees here by luck, kept as the pair to the row below
.+z.+a.+%%122%z 498 beats a 54163 and z is NOT rightmost — the discriminating direction
.+Q.+t.+%%81%Q 66 beats t 60061 — an upper-case letter is a tenth of its lower-case twin
.+a.+J.+%%74%J 108 beats a 54163 and J IS rightmost — a rule that ignored the table would also pass
.+\$.+%%36%a singleton set: nothing to choose, any rule agrees
.+Z.+%%90%Z 50 is the table's rarest printable letter and the only member
.+<.+>.+%%62%< and > BOTH read 332 ppm — the tie goes to the threaded rightmost pick, so >
ROWS
[ "$s37_run" -eq 0 ] \
    && ok "[3.7b] all §3.7 witnesses are run-free, so the arm reads the one-byte pick" \
    || bad "[3.7b] $s37_run of the §3.7 witnesses carry a RUN — the arm is reading the run's scan index, not the set's pick"

# §3.7c — THE ENCODING DECLINE, asserted rather than trusted. Under `-e utf8`
# the prior does not apply, so the pick must be today's RIGHTMOST member on a
# pattern where the two rules DISAGREE — `[0-9]+x[0-9]+e[0-9]+` reads 120 under
# `byte` (§3.7 row 1) and must read 101 (`e`) here. Without this row the
# decline could be implemented as a comment and nothing would fail.
if emit "$WORKDIR/s37u.c" '[0-9]+x[0-9]+e[0-9]+' -e utf8; then
    got="$(stamp "$WORKDIR/s37u.c" REQ_BYTE)"
    [ "$got" = "101" ] \
        && ok "[3.7c] -e utf8: the pick DECLINES and the rightmost member (101) is emitted, not the prior's 120" \
        || bad "[3.7c] -e utf8: RX_REQ_BYTE is \"${got:-<absent>}\", expected the rightmost member 101 — the prior is being read under an encoding it is not keyed to"
else
    bad "[3.7c] -e utf8: the witness was refused"
fi

# =========================================================================
# SECTION 4 — [OPT-REQPOS] tier 2b: <PREFIX>_REQ_RUN and the scan loop it names
# =========================================================================
#
# §3's one-byte check is this mechanism's `L = 1` case, so this section's first
# obligation is the SPLIT: an artifact emits one shape or the other, never both
# and never neither, and the stamp says which. Everything below is read off the
# artifact's own emitted text, §1-§3's discipline unchanged.

# §4.1 — THE EMITTED SCAN LOOP, in full, on witnesses whose run is derived by a
# different arm of the walk each. The expected run is a LITERAL here (§3.1r
# already pins the stamp; this arm pins the TEXT the stamp claims), with the
# scanned member and the compare's own offset spelled out — because the offset
# is where a sign error would live and no answer check in this tree would see
# it on a subject that happens to start the run at its own scan hit.
while IFS='%' read -r pat _sep run len idx off; do
    [ -n "$pat" ] || continue
    a="$WORKDIR/s4_$RANDOM$RANDOM.c"
    # [OPT-LITSCAN] S1: a pinned run is now verified inside the DFA prefilter
    # and its pre-check elided (tuning.md §2.29/§2.30); `-fno-offset-skip`
    # removes both S1 row families and restores the run check this section
    # reads the text of. The VM route (§4.6) needs no flag.
    # [OPT-LITSCAN] S4 C1: `--harness=no-run-overlap` keeps the run compare on its
    # `memcmp` row, so this arm reads the pre-check's LOOP text it was written
    # for; the `overlap` row's spelling of these same four runs is pinned by
    # run_codegen_tests.sh's [OPT-LITSCAN S4] block.
    if ! emit "$a" "$pat" -fno-offset-skip --harness=no-run-overlap; then bad "[4.1] $pat: refused"; continue; fi
    # `run` is the run as the emitted STRING LITERAL reads it (escapes and all),
    # so its length in bytes is not its length in characters: `len` is the
    # compare's own third argument and is spelled per row rather than counted.
    # `grep -qF`, not a BRE: a run is arbitrary pattern bytes, and a run
    # beginning with `*` makes the preceding quote a QUANTIFIER — measured on
    # the `*/x` row, which read NOMATCH against text that was verbatim present.
    # [OPT-LITSCAN] S1 step 6: the loop is the `rx_reqrun` block's, so the
    # compare is always at `cand` and the offset lives in the scan and in the
    # candidate it implies (`cand = hit - off`) — both asserted below.
    reqrun_fn "$a" | grep -qF "if (!memcmp(subject + cand, \"$run\", $len)) return cand;" \
        && ok "[4.1] $pat: compares the $len-byte run \"$run\" at cand" \
        || bad "[4.1] $pat: no constant-length memcmp of \"$run\" at cand in rx_reqrun — the run's own compare is missing or moved"
    # THE SENSE, asserted separately from the run and from the offset, because
    # one sabotage row inverts exactly this and leaves both alone.
    reqrun_fn "$a" | grep -qF 'if (!memcmp(subject + cand' \
        && ok "[4.1b] $pat: the compare's sense is '!memcmp(...)' — a MATCHING run breaks the scan" \
        || bad "[4.1b] $pat: the compare's sense is not '!memcmp(...)' — it may be inverted"
    reqrun_fn "$a" | grep -qF "memchr(subject + pos${off:+ + $off}, $idx, n - pos${off:+ - $off});" \
        && reqrun_fn "$a" | grep -qF "cand = (size_t)((const unsigned char *)q - subject)${off:+ - $off};" \
        && ok "[4.1c] $pat: the scan is on byte $idx at offset ${off:-0} of the run" \
        || bad "[4.1c] $pat: the scan is not on byte $idx at offset ${off:-0} of the run"
    # AND THE WHOLE ARTIFACT COMPILES UNDER THE HARNESS'S OWN -Werror FLAGS,
    # which is the only arm that can see the two emitted-text hazards this
    # mechanism introduces: a `-Wtype-limits` always-true guard at idx 0 and a
    # `-Wcomment` pair inside the run's own comment text.
    if "$CC" -O1 -Wall -Wextra -Werror -I"$(dirname "$a")" -c -o "$a.o" "$a" 2>"$a.cc"; then
        ok "[4.1d] $pat: the run artifact compiles clean under -Wall -Wextra -Werror"
    else
        bad "[4.1d] $pat: the run artifact FAILS the harness's own -Werror flags: $(sed -n '1,2p' "$a.cc" | tr '\n' ' ')"
    fi
done <<'ROWS'
\.tar%%.tar%4%46%
a=b%%a=b%3%61%1
x(?:yz)+%%xyz%3%122%2
(a)b\1=z%%=z%2%122%1
(?:/user|/users)%%/user%5%47%
a"b%%a\"b%3%34%1
\*/x%%*/x%3%42%
ROWS

# §4.2 — WHICH SHAPE, AND NEVER BOTH. A run-bearing artifact must NOT also
# carry the one-byte check's own `!memchr(subject + search_from,` text, and a
# byte-only artifact must NOT carry the scan loop. Two artifacts, asserted in
# both directions, because a refactor that emitted both would be SOUND and
# twice as slow and no answer check could see it.
if emit "$WORKDIR/s42run.c" 'a=b' && emit "$WORKDIR/s42byte.c" '\w+@\w+'; then
    grep -q '!memchr(subject + search_from,' "$WORKDIR/s42run.c" \
        && bad "[4.2] a run-bearing artifact ALSO emits the one-byte pre-check — the two shapes are not exclusive" \
        || ok "[4.2] a run-bearing artifact emits the run scan and not the one-byte pre-check"
    grep -q 'rx_reqrun' "$WORKDIR/s42byte.c" \
        && bad "[4.2b] a byte-only artifact emits the run scan loop" \
        || ok "[4.2b] a byte-only artifact emits the one-byte pre-check and no scan loop"
else
    bad "[4.2] one of the two shape witnesses was refused"
fi

# §4.3 — THE WINDOW GUARD, with the POSITIVE CONTROL an absence assertion
# needs (evtriage_report.md's lesson: an absence reads green when its needle
# dies). The run must lie ENTIRELY inside the window, and since S1 step 6 that
# is the `rx_reqrun` block's own guard pair: `pos + L-1 < n` on the loop and
# `cand + L-1 >= n` on each candidate, with the scan started `idx` bytes into
# the window so no hit before `search_from + idx` is ever a candidate. At
# `idx == 0` the offset must be ABSENT rather than emitted as `+ 0`/`- 0`,
# the spelling that (as a `>= 0` compare) was a `-Wtype-limits` report under
# the harness's own -Werror (edge1_report.md's recorded defect class, which
# §4.1d is the live detector for).
if emit "$WORKDIR/s43a.c" 'a=b' -fno-offset-skip; then   # §4.1's reason
    blk="$(reqrun_fn "$WORKDIR/s43a.c")"
    printf '%s\n' "$blk" | grep -qF 'while (pos + 2 < n) {' \
      && printf '%s\n' "$blk" | grep -qF 'memchr(subject + pos + 1, 61, n - pos - 1);' \
      && printf '%s\n' "$blk" | grep -qF 'if (cand + 2 >= n) return n;' \
        && ok "[4.3] idx > 0: the loop guard, the offset scan start and the candidate bound are emitted" \
        || bad "[4.3] idx > 0: the window guard (loop bound, scan offset, candidate bound) is missing or reshaped"
fi
if emit "$WORKDIR/s43b.c" '\.tar' -fno-offset-skip; then
    blk="$(reqrun_fn "$WORKDIR/s43b.c")"
    if printf '%s\n' "$blk" | grep -qF 'memchr(subject + pos, 46, n - pos);'; then
        printf '%s\n' "$blk" | grep -qE 'pos \+ 0[,)]|- 0;' \
            && bad "[4.3b] idx == 0: a vacuous zero offset is emitted" \
            || ok "[4.3b] idx == 0: the offset-free form is emitted and no zero offset is spelled"
    else
        bad "[4.3b] idx == 0: the offset-free scan is missing — the positive control this absence assertion needs is dead"
    fi
fi

# §4.4 — THE DENIAL LEAVES NO TRACE, AND LEAVES THE ONE-BYTE CHECK STANDING.
# This is the arm that makes "81.4% of the corpus is untouched" a checked fact:
# under `-fno-req-run` a run-bearing pattern must emit EXACTLY the one-byte
# check, and a pattern that never had a run must be BYTE-IDENTICAL to its
# default build. Both artifacts are written to the SAME basename in different
# directories, this house's four-times-recorded `-o` trap.
mkdir -p "$WORKDIR/d1" "$WORKDIR/d2"
# [REQ-HANDOFF-L1] `-fno-req-handoff` on both: the byte left standing would
# otherwise be the handoff's landmark, kept through its ASSIGN gate (§5.12),
# where this arm reads the discard form.
if emit "$WORKDIR/d1/o.c" 'a=b' -fno-offset-skip -fno-req-handoff && emit "$WORKDIR/d2/o.c" 'a=b' -fno-offset-skip -fno-req-run -fno-req-handoff; then   # §4.1's reason
    r1="$(stamp "$WORKDIR/d2/o.c" REQ_RUN)"; b1="$(stamp "$WORKDIR/d2/o.c" REQ_BYTE)"
    if [ "$r1" = "none" ] && [ "$b1" = "61" ] \
       && grep -q '!memchr(subject + search_from, 61, subject_length - search_from)' "$WORKDIR/d2/o.c" \
       && ! grep -q 'rx_reqrun' "$WORKDIR/d2/o.c"; then
        ok "[4.4] -fno-req-run: the run is gone and the one-byte check stands on the set's own pick (61)"
    else
        bad "[4.4] -fno-req-run: run \"$r1\" / byte \"$b1\" — the denial did not fall back to the one-byte check"
    fi
else
    bad "[4.4] -fno-req-run: the witness was refused"
fi
if emit "$WORKDIR/d1/o.c" '\w+@\w+' && emit "$WORKDIR/d2/o.c" '\w+@\w+' -fno-req-run; then
    cmp -s "$WORKDIR/d1/o.c" "$WORKDIR/d2/o.c" \
        && ok "[4.4b] -fno-req-run: an artifact with no run is BYTE-IDENTICAL to its default build" \
        || bad "[4.4b] -fno-req-run moved bytes on an artifact that has no run — the axis reaches outside its own population"
fi

# §4.5 — (R-38 K38-2: pcrec no longer truncates; the run is stated uncut and
# the kit's WINDOW mode picks the stretch on a DFA-scan route. The rows below
# keep the witness: the stamp names the whole run, the scan at the rightmost
# tie, the compare the one 8-position stretch holding it, `hub_pat_`, which
# is the same window the prose below derived.) TRUNCATION, and the expected window is computed FROM THE PRIOR BY HAND
# rather than by this check. `github_pat_` is eleven bytes; the rarest member
# under the shipped table is `_` (2,492 ppm), and it occurs TWICE — index 6
# and index 10 — so which one the pick names is [FIND-TIE]'s own question,
# not a window-mass one. Pre-[FIND-TIE] the leftmost tie (index 6) was
# scanned, and of the four 8-byte windows containing it the four sums were
#   s=0 "github_p" 203,444   s=1 "ithub_pa" 254,232
#   s=2 "thub_pat" 268,188   s=3 "hub_pat_" 200,619
# with s=3 lowest, landing the scan at local index 3. [FIND-TIE]'s rightmost
# tie (index 10) leaves ONLY s=3 as a valid 8-byte window containing it (the
# run is 11 bytes, so `hi_s = n - 8 = 3`) — the SAME window content,
# "hub_pat_", now scanned at its own last byte, local index 7. The window
# mass comparison this row's prose used to discriminate is therefore moot on
# this witness now; K66's own §5.9r witness above is where a tie forces the
# window choice itself to move.
# [RUN-POS-SET] S2 re-aim: the tail was `[A-Za-z0-9]{4}`, which the 2 -> 128
# set domain made four more run positions; `.{4}` keeps the run github_pat_.
if emit "$WORKDIR/s45.c" 'github_pat_.{4}' -fno-offset-skip; then   # §4.1's reason
    got="$(stamp "$WORKDIR/s45.c" REQ_RUN)"
    [ "$got" = "6769746875625f7061745f@10" ] \
        && ok "[4.5] an 11-byte run is stated uncut (R-38 K38-2) and its tied rarest member (two '_'s) is scanned at its rightmost tie (github_pat_ @10)" \
        || bad "[4.5] RX_REQ_RUN is \"${got:-<absent>}\", expected 6769746875625f7061745f@10 — the run was cut, or [FIND-TIE]'s tie rule moved"
    reqrun_fn "$WORKDIR/s45.c" | grep -qF '"hub_pat_", 8)) return cand;' \
        && ok "[4.5b] the emitted compare carries the kit's 8-position stretch around the scan (WINDOW mode on a DFA-scan route) and no more" \
        || bad "[4.5b] the emitted compare does not carry the kit's 8-position stretch hub_pat_"
fi
# …and under an encoding the prior is not keyed to, the window still holds
# the rightmost-scanned member (`rb_pick`'s own `!bytekey` fallback,
# [OPT-REQRUN-ENC]) — and `rn_window_start`'s own `!bytekey` fallback is
# LEFTMOST-of-the-admissible-range, which for a member at the run's own last
# index (`idx == r->n - 1`) is FORCED to the run's LAST eight bytes: the
# admissible window range collapses to one candidate (`lo_s == hi_s ==
# r->n - 8`), so "leftmost of the range" and "rightmost eight bytes of the
# run" are the same window here, not two competing rules.
if emit "$WORKDIR/s45u.c" 'github_pat_.{4}' -e utf8; then
    got="$(stamp "$WORKDIR/s45u.c" REQ_RUN)"
    [ "${got%@*}" = "6769746875625f7061745f" ] && { [ "$got" = "${got%@*}" ] || [ "${got#*@}" = 10 ]; } \
        && ok "[4.5c] -e utf8: the run is stated uncut, any @ at its rightmost byte (github_pat_, $got)" \
        || bad "[4.5c] -e utf8: RX_REQ_RUN is \"${got:-<absent>}\", expected 6769746875625f7061745f[@10] — the run was cut, or the prior is read under an encoding it is not keyed to"
fi

# §4.6 — BOTH ENGINES, from the one emitted text. A backreference declines the
# hybrid prefilter outright, so on the VM route the run check is the only
# whole-window fact such an artifact can act on — §3.3's population at word
# grain.
for e in dfa vm; do
    if emit "$WORKDIR/s46_$e.c" '(a)b\1=z' --engine=$e; then
        [ "$(stamp "$WORKDIR/s46_$e.c" REQ_RUN)" = "3d7a@1" ] \
            && reqrun_fn "$WORKDIR/s46_$e.c" | grep -qF 'if (!memcmp(subject + cand, "=z", 2)) return cand;' \
            && reqrun_fn "$WORKDIR/s46_$e.c" | grep -qF 'memchr(subject + pos + 1, 122, n - pos - 1);' \
            && ok "[4.6] --engine=$e: the run check is emitted from the one shared text" \
            || bad "[4.6] --engine=$e: the run stamp and the emitted compare do not agree"
    else
        ok "[4.6] --engine=$e: the witness is refused by this engine (do-or-die), nothing to check"
    fi
done

# §4.7 — THE DECLINES, each on the witness for its own reason rather than on a
# shared "no run here". Every row below HAS a necessary byte (so §3's check
# still fires) and must have NO run, which is what makes each a decline rather
# than a pattern with nothing to find.
while IFS='%' read -r pat _sep why; do
    [ -n "$pat" ] || continue
    a="$WORKDIR/s47_$RANDOM$RANDOM.c"
    if ! emit "$a" "$pat"; then bad "[4.7] $pat: refused"; continue; fi
    rr="$(stamp "$a" REQ_RUN)"; rb="$(stamp "$a" REQ_BYTE)"
    if [ "$rr" = "none" ] && [ "$rb" != "none" ]; then
        ok "[4.7] $pat: declines the run and keeps the byte ($why)"
    else
        bad "[4.7] $pat: run \"$rr\" / byte \"$rb\" — expected a declined run and a live byte ($why)"
    fi
done <<'ROWS'
a(?:bc)?d%%an optional copy is a gap, so the a and d around it are not joined (since span_arms R1 a repeat's REQUIRED copies join: a{2,4}b is the run aab, §3.1)
(?:x.abcy|wabc.v)q%%an alternation contributes only its branches' position-aligned ends, so abc, common to both but at different offsets, is not claimed ([RUN-POS-SET] S2 re-aim: since the set domain went 2 -> 128 the aligned hull of (?:xabcy|wabcv) is a run, [7778]616263[7679]; the `.`s here break both alignments and [vy]q alone is under the floor)
a(?i)b%%a followed by one caseless letter is 15 bits, under the 16-bit floor (S4 C3); a(?i)bc is no longer a decline: the option run is dropped from the concatenation, so it reads as a(?i:bc), a live run ([FLAG-SPELL])
(?:ab)*c%%a min-0 repeat breaks contiguity in the one direction that would delete a match
a.b.=%%a class wider than the set domain breaks contiguity around it ([RUN-POS-SET] S2 re-aim from a[0-9]b[0-9]=: a 10-member class is now a run position, `.`'s 255 members are not)
ROWS

# §4.8 — THE POPULATION FLOOR (K35), over the corpus rather than over §4.1's
# own seven, and with its own extractor health asserted first.
S4_FLOOR=4
s4_run=0; s4_tot=0
while IFS= read -r pat; do
    [ -n "$pat" ] || continue
    s4_tot=$((s4_tot + 1))
    emit "$WORKDIR/s4_c.c" "$pat" || continue
    [ "$(stamp "$WORKDIR/s4_c.c" REQ_RUN)" = "none" ] || s4_run=$((s4_run + 1))
done < <(sed -n 's/^pattern //p' "$ROOT_DIR/tests/base/literals.rxt" \
                                 "$ROOT_DIR/tests/base/alternation.rxt" \
                                 "$ROOT_DIR/tests/base/bounded_repeats.rxt" 2>/dev/null)
[ "$s4_tot" -ge 30 ] \
    && ok "[4.8] the floor's own population is live: $s4_tot corpus patterns read" \
    || bad "[4.8] only $s4_tot corpus patterns extracted — the floor below measures nothing"
[ "$s4_run" -ge "$S4_FLOOR" ] \
    && ok "[4.8] $s4_run of $s4_tot corpus patterns carry a required run (floor $S4_FLOOR)" \
    || bad "[4.8] only $s4_run corpus patterns carry a required run, floor is $S4_FLOOR — §4.1 may be vacuous"

# §4.9 — [OPT-REQRUN-ENC]: THE `!bytekey` DECLINE IS RIGHTMOST, NOT LEFTMOST
# ([FINDINGS] B1: that decline is now the PICK kind's NONE answer, spelled once
# in `pcrec_find_pick`, src/core/findings.c; the names below are the history)
# (docs/dev/optloop/reqrunenc_census.md, O-60). `rn_scan_index`'s `!bytekey`
# branch went from an unconditional `return 0` (leftmost) to `return r->n - 1`
# (rightmost, `rb_pick`'s own fallback). §3.6/§3.6r already carry `é@` as a
# multi-byte witness; this section restates its headline number directly
# (RX_REQ_BYTE "64", the byte '@', not the shared UTF-8 lead byte 0xC3=195)
# so the mechanism this ruling is about has one un-missable assertion, and
# adds the population half no single witness can: a whole WORD's run must
# never scan its own lead byte, checked as a RANGE rather than a literal, and
# the `byte`-encoding CONTROL — the same two-byte-tie population the utf8
# rule reaches — must still prefer the RARE byte over the common one rather
# than degrading to "always rightmost" by accident.
if emit "$WORKDIR/s49a.c" 'é@' -e utf8; then
    got="$(stamp "$WORKDIR/s49a.c" REQ_BYTE)"
    [ "$got" = "64" ] \
        && ok "[4.9] -e utf8: é@ -> RX_REQ_BYTE \"64\" ('@'), not the shared lead byte 195" \
        || bad "[4.9] -e utf8: é@: RX_REQ_BYTE is \"${got:-<absent>}\", expected \"64\""
else
    bad "[4.9] -e utf8: é@: refused"
fi
# `Москва` (Cyrillic, six two-byte characters, no ASCII at all): the whole
# literal is one 12-byte run and the scanned member must be the LAST byte of
# its last character — a CONTINUATION byte (0x80-0xBF) — never a LEAD byte
# (0xC2-0xF4, the range every character in a Cyrillic run shares). Read as a
# numeric RANGE test, not a literal equality, so the assertion is the general
# claim the census makes rather than one more hardcoded byte.
if emit "$WORKDIR/s49b.c" 'Москва' -e utf8; then
    got="$(stamp "$WORKDIR/s49b.c" REQ_BYTE)"
    if [ -n "$got" ] && [ "$got" -ge 194 ] 2>/dev/null && [ "$got" -le 244 ] 2>/dev/null; then
        bad "[4.9b] -e utf8: Москва: RX_REQ_BYTE \"$got\" IS a UTF-8 lead byte (0xC2-0xF4) — the O-60 defect"
    elif [ -n "$got" ]; then
        ok "[4.9b] -e utf8: Москва -> RX_REQ_BYTE \"$got\", not a lead byte"
    else
        bad "[4.9b] -e utf8: Москва: no RX_REQ_BYTE stamp — refused or absent"
    fi
else
    bad "[4.9b] -e utf8: Москва: refused"
fi
# THE BYTE-ENCODING CONTROL: the identical two-byte-tie population under
# `byte` (where "lead byte" is not even a meaningful concept, and `bytekey`
# is unconditionally true — `rn_scan_index`'s changed line never runs). If
# the byte path degraded to "always rightmost, rate ignored" it would read
# "64" (the rightmost byte, '@') instead of one of the RARE tied members —
# 0xC3/0xA9 both sit at the shipped table's 2 ppm floor, strictly rarer than
# the ordinary ASCII byte '@', so the argmin still correctly narrows to that
# pair; only the TIE between them is at stake, and [FIND-TIE] (below) is
# what decides it now. Expected value updated in the same change: rightmost
# of the tie (0xA9), matching [FIND-TIE]'s rule, not the pre-[FIND-TIE]
# leftmost (0xC3) this control used to pin.
if emit "$WORKDIR/s49c.c" 'é@'; then   # default encoding: byte
    got="$(stamp "$WORKDIR/s49c.c" REQ_BYTE)"
    gotrun="$(stamp "$WORKDIR/s49c.c" REQ_RUN)"
    [ "$got" = "169" ] && [ "$gotrun" = "c3a940@1" ] \
        && ok "[4.9c] byte encoding: é@ -> RX_REQ_BYTE \"169\" (the frequency argmin's tied pair, rightmost per [FIND-TIE]) — the mechanism is untouched, only the tie rule" \
        || bad "[4.9c] byte encoding: é@: RX_REQ_BYTE \"${got:-<absent>}\" / RX_REQ_RUN \"${gotrun:-<absent>}\", expected \"169\" / \"c3a940@1\" — the !bytekey branch may have leaked into the byte path, or [FIND-TIE]'s rightmost tie rule regressed"
else
    bad "[4.9c] byte encoding: é@: refused"
fi

# §4.10 — [FIND-TIE] (2026-09-28): A PICK's DATA TIE FOLLOWS ITS NONE ORDER,
# IN THE RUN READER (docs/dev/plan.md [FIND-TIE], findb5_report.md §6). The
# run reader's DATA tie rule (leftmost, pre-fix) disagreed with its own NONE
# rule (rightmost, [OPT-REQRUN-ENC] above): a tie carries no information, so
# a PICK's data tie should equal its NONE answer, exactly as
# `pcrec_find_set_pick`'s own `[rightmost, ...]` candidate order already
# makes true for the SET reader. Witnesses named `weblog`/`log` (findb5's
# shipped ASCII-only bundles, where every byte >= 0x80 ties at the 2 ppm
# floor) so the run's own scan member is decided ENTIRELY by the tie rule:
# a Cyrillic run must scan its own CONTINUATION byte (0x80-0xBF), never the
# shared UTF-8 LEAD byte (`кириллица+` must no longer scan 0xD0), and a
# two-byte tied literal must scan the SAME member regardless of which
# shipped bundle is named (`[a-z]+@é` must no longer scan 0xC3 under either).
if emit "$WORKDIR/s410a.c" 'кириллица+' -e utf8 --analysis weblog; then
    got="$(stamp "$WORKDIR/s410a.c" REQ_BYTE)"
    if [ -n "$got" ] && [ "$got" -ge 194 ] 2>/dev/null && [ "$got" -le 244 ] 2>/dev/null; then
        bad "[4.10a] -e utf8 weblog: кириллица+: RX_REQ_BYTE \"$got\" IS a UTF-8 lead byte (0xC2-0xF4) — the pre-[FIND-TIE] leftmost-tie defect"
    elif [ "$got" = "208" ]; then
        bad "[4.10a] -e utf8 weblog: кириллица+: RX_REQ_BYTE \"208\" is 0xD0, the exact lead byte the tie rule must no longer pick"
    elif [ -n "$got" ]; then
        ok "[4.10a] -e utf8 weblog: кириллица+ -> RX_REQ_BYTE \"$got\", not the shared lead byte 0xD0"
    else
        bad "[4.10a] -e utf8 weblog: кириллица+: no RX_REQ_BYTE stamp — refused or absent"
    fi
else
    bad "[4.10a] -e utf8 weblog: кириллица+: refused"
fi
if emit "$WORKDIR/s410b.c" '[a-z]+@é' -e utf8 --analysis weblog; then
    got="$(stamp "$WORKDIR/s410b.c" REQ_BYTE)"
    [ "$got" = "169" ] \
        && ok "[4.10b] -e utf8 weblog: [a-z]+@é -> RX_REQ_BYTE \"169\" ('é''s trailing byte), not the shared lead byte 195" \
        || bad "[4.10b] -e utf8 weblog: [a-z]+@é: RX_REQ_BYTE is \"${got:-<absent>}\", expected \"169\" (was \"195\" pre-[FIND-TIE])"
else
    bad "[4.10b] -e utf8 weblog: [a-z]+@é: refused"
fi
if emit "$WORKDIR/s410c.c" '[a-z]+@é' -e utf8 --analysis log; then
    got="$(stamp "$WORKDIR/s410c.c" REQ_BYTE)"
    [ "$got" = "169" ] \
        && ok "[4.10c] -e utf8 log: [a-z]+@é -> RX_REQ_BYTE \"169\", the SAME member as weblog's — the tie rule, not the bundle, decides it" \
        || bad "[4.10c] -e utf8 log: [a-z]+@é: RX_REQ_BYTE is \"${got:-<absent>}\", expected \"169\""
else
    bad "[4.10c] -e utf8 log: [a-z]+@é: refused"
fi

# =========================================================================
# SECTION 5 — [OPT-PRECHECK-ADMIT]: <PREFIX>_REQ_WHY and the text it explains
# =========================================================================
#
# §3 and §4 assert what the pre-check tests. This section asserts WHETHER it is
# there, which since [OPT-PRECHECK-ADMIT] (docs/dev/optloop/
# cycle1_ledger_reading.md §6, ratified G1+G2) is a separate question with four
# answers. The two declines are the bench's own measured regressions:
#
#   G2 ADMISSION  the route answers in ONE attempt, so a whole-window pass in
#                 front of it can only be cost — `<PREFIX>_REQ_WHY
#                 "one-attempt"`. 29 ledger cells.
#   G1 DOMINANCE  the artifact ALREADY scans a byte at least as rare, so the
#                 pre-check dismisses no window that pass would not dismiss
#                 sooner — `"dominated"`. 4 ledger cells.
#
# THE ASSERTION IS THE BICONDITIONAL, in this file's standing shape: the stamp
# on one side and the artifact's own EMITTED TEXT on the other. This section
# never reads the predicate that decided; it reads whether a `memchr` is in the
# file, whether `<string.h>` is included, and what the route's own emitted bound
# says.
#
# THE DECLINES ARE NOT ANSWER-DETECTABLE, which is why they need this section
# at all: the pre-check only ever returned the answer the engine below it then
# returns anyway, so removing it moves no cell of any `.rxt` corpus. The
# movement it DOES produce is emitted text, and that is what is asserted here.

# §5.1 — the four values, on witnesses that name their route, plus the
# biconditional against the emitted text in both directions.
#
# THE WITNESSES ARE THE LEDGER'S OWN SHAPES, so that a reader can put each row
# beside the cell it came from. `^[A-Za-z]:` is `winpath-near-miss`'s anchor
# (DFA route, `start_max` the literal 0, ledger §5: 20 ns -> 23 µs);
# `^([a-z]+)+@` is `email-nested-plus`'s (VM route, `RX_VM_START "anchored"`,
# same table); `\[` IS `wild-codegrammar-json-array-begin` (§4.3: `memchr(91)`
# at the pre-check and `memchr(91)` at the prefilter, every call); and
# `x[0-9]+Q` is the CONTROL that must keep its check — its necessary byte `Q`
# (66 ppm) is strictly rarer than the byte its own prefilter scans, `x`
# (997 ppm), which is the direction G1 must not decline.
s5_emitted=0
while IFS='%' read -r pat _sep want why; do
    [ -n "$pat" ] || continue
    a="$WORKDIR/s5_$RANDOM$RANDOM.c"
    if ! emit "$a" "$pat"; then
        bad "[5.1] $pat: refused; expected RX_REQ_WHY \"$want\""
        continue
    fi
    got="$(stamp "$a" REQ_WHY)"
    [ "$got" = "$want" ] \
        && ok "[5.1] $pat -> RX_REQ_WHY \"$got\" ($why)" \
        || bad "[5.1] $pat: RX_REQ_WHY is \"${got:-<absent>}\", expected \"$want\" ($why)"
    # THE TEXT, not the stamp: `emitted` must put a required-byte `memchr` in
    # the file and every other value must leave none. `head -1` is deliberate —
    # the candidate-start prefilter's own `memchr` is a DIFFERENT call on a
    # different position variable, and counting all of them would make this arm
    # green on a dominated artifact for the wrong reason.
    n="$(grep -c "$PRECHK_RE" "$a")"
    if [ "$got" = "emitted" ]; then
        s5_emitted=$((s5_emitted + 1))
        [ "$n" -ge 1 ] \
            && ok "[5.1b] $pat: \"emitted\" and the pre-check is in the file" \
            || bad "[5.1b] $pat: RX_REQ_WHY \"emitted\" and NO required-byte memchr is emitted"
    else
        [ "$n" -eq 0 ] \
            && ok "[5.1b] $pat: \"$got\" and no pre-check is in the file" \
            || bad "[5.1b] $pat: RX_REQ_WHY \"$got\" but $n required-byte memchr call(s) are still emitted"
    fi
done <<'ROWS'
^[A-Za-z]:x%%one-attempt%winpath-near-miss's anchor: a ^-anchored DFA runs one attempt
^abc$%%one-attempt%the same on the plainest possible witness
\Gfoo%%one-attempt%the \G row of the three-valued start_max: start_max = search_from, also one attempt
^([a-z]+)+@%%one-attempt%email-nested-plus's shape: the VM route, RX_VM_START "anchored", an exact hybrid in front (§5.6)
\[%%dominated%json-array-begin: the prefilter's memchr byte IS the pre-check's, 91 twice per call
q%%dominated%the same by identity on a single literal
x[0-9]+Q%%emitted%THE CONTROL: Q (66 ppm) is strictly rarer than the prefilter's x (997), so the check earns its pass
\w+@\w+%%emitted%a byte-class prefilter scans a table, not one byte — there is no byte to be dominated by
[a-z]+q%%emitted%the necessary byte is not the prefilter's table, so there is nothing to compare it against
a*%%none%no necessary byte at all: the analysis found nothing to admit or decline
ROWS
[ "$s5_emitted" -ge 3 ] \
    && ok "[5.1c] $s5_emitted of §5.1's rows still EMIT — the section is not asserting a mechanism that declines everything" \
    || bad "[5.1c] only $s5_emitted of §5.1's rows emit a pre-check; the controls have stopped controlling"

# §5.2 — G2's INHERITANCE, read off each route's own emitted bound rather than
# off the predicate. The rule `attempt_cand` already applies to the
# candidate-start prefilter is the rule the pre-check now inherits, so the
# artifact must AGREE WITH ITSELF: a `one-attempt` decline must be accompanied
# by the bound that justifies it, on whichever route it is.
#
# WITHOUT THIS ARM §5.1 WOULD PASS ON A COMPILER THAT DECLINED FOR NO REASON.
while IFS='%' read -r pat _sep route; do
    [ -n "$pat" ] || continue
    a="$WORKDIR/s52_$RANDOM$RANDOM.c"
    if ! emit "$a" "$pat"; then bad "[5.2] $pat: refused"; continue; fi
    [ "$(stamp "$a" REQ_WHY)" = "one-attempt" ] || {
        bad "[5.2] $pat: RX_REQ_WHY is not \"one-attempt\" — the witness no longer reaches the rule"
        continue
    }
    case "$route" in
      dfa)
        if grep -q 'const size_t start_max = 0 /\* fully \^-anchored \*/;' "$a" \
           || grep -q 'const size_t start_max = search_from' "$a"; then
            ok "[5.2] $pat: the DFA's own start_max bound is the one-attempt row the decline claims"
        else
            bad "[5.2] $pat: declined \"one-attempt\" but its emitted start_max is neither 0 nor search_from"
        fi
        ;;
      vm)
        if grep -q 'const size_t attempt_max = search_from;' "$a"; then
            ok "[5.2] $pat: the VM's own attempt_max bound is the one-attempt bound the decline claims"
        else
            bad "[5.2] $pat: declined \"one-attempt\" but emits no 'attempt_max = search_from' bound"
        fi
        ;;
    esac
done <<'ROWS'
^[A-Za-z]:x%%dfa
^abc$%%dfa
\Gfoo%%dfa
^([a-z]+)+@%%vm
ROWS

# §5.3 — G1's DIRECTION and its ENCODING RULE, the two places the dominance
# comparison can be got wrong.
#
# THE DIRECTION. `Q[0-9]+x` and `x[0-9]+Q` are the SAME two bytes in the two
# orders, and under `byte` the pick is the argmin either way (`Q`, 66 ppm).
# `Q[0-9]+x` therefore has its own prefilter scanning the byte the pre-check
# would test and must DECLINE; `x[0-9]+Q` has a prefilter on `x` (997 ppm) and
# must EMIT. A compiler that compared the two densities backwards, or that
# declined on the mere PRESENCE of a memchr prefilter, fails one of the pair.
#
# THE ENCODING RULE. The shipped byte-rate (`pcrec_byte_freq_ppm` before
# [FINDINGS] B1, `src/findings/default.rxt` since, which says so in its own
# `serves ... when byte` line) is keyed to `byte` by its own
# contents (docs/design/literal_scan/reqbyte_freq_pick.md §3), so under any other encoding
# the comparison is IDENTITY ONLY. `Q[0-9]+x` is the discriminating witness a
# second time: under `-e utf8` the pick reverts to the RIGHTMOST member (`x`,
# 120), which is not the prefilter's byte, so the same pattern must EMIT there.
# Without this row the encoding decline could be implemented as a comment.
while IFS='%' read -r pat _sep enc want why; do
    [ -n "$pat" ] || continue
    a="$WORKDIR/s53_$RANDOM$RANDOM.c"
    if [ "$enc" = "utf8" ]; then set -- -e utf8; else set -- ; fi
    if ! emit "$a" "$pat" "$@"; then bad "[5.3] $pat ($enc): refused"; continue; fi
    got="$(stamp "$a" REQ_WHY)"
    [ "$got" = "$want" ] \
        && ok "[5.3] $pat ($enc) -> RX_REQ_WHY \"$got\" ($why)" \
        || bad "[5.3] $pat ($enc): RX_REQ_WHY is \"${got:-<absent>}\", expected \"$want\" ($why)"
    # and the prefilter really is the single-byte form on every row here, or
    # the comparison the row is about never happened
    [ "$(stamp "$a" DFA_PREFILTER)" = "memchr" ] \
        && ok "[5.3b] $pat ($enc): the artifact really carries a single-byte candidate-start memchr" \
        || bad "[5.3b] $pat ($enc): RX_DFA_PREFILTER is \"$(stamp "$a" DFA_PREFILTER)\" — this row's dominance comparison has no second byte to make"
done <<'ROWS'
Q[0-9]+x%%byte%dominated%the pick is Q (66 ppm) and the prefilter scans Q: identity
x[0-9]+Q%%byte%emitted%the pick is still Q but the prefilter scans x (997 ppm), so the check is strictly rarer
Q[0-9]+x%%utf8%emitted%under utf8 the pick is the RIGHTMOST member (x), which is not the prefilter's byte — identity only
ROWS

# §5.4 — THE `<string.h>` FOLLOW-THROUGH. The include is declared from the
# admission and not from `Job.req_byte`, so an artifact declined by G2 whose
# body calls no other `memchr` must not carry the header. This is the one
# emitted consequence of the decline that is not a `memchr` line, and it is
# where reading the raw field instead of the admission would show.
if emit "$WORKDIR/s54.c" '^abc$'; then
    grep -q '#include <string.h>' "$WORKDIR/s54.c" \
        && bad "[5.4] a one-attempt-declined artifact with no other memchr customer still includes <string.h>" \
        || ok "[5.4] a one-attempt-declined artifact with no other memchr customer includes no <string.h>"
fi
# ... and the other direction: a DOMINATED artifact still needs it, because the
# prefilter that dominated the pre-check is itself a `memchr` caller.
if emit "$WORKDIR/s54b.c" '\['; then
    grep -q '#include <string.h>' "$WORKDIR/s54b.c" \
        && ok "[5.4b] a dominated artifact keeps <string.h> — its own prefilter is the memchr caller" \
        || bad "[5.4b] a dominated artifact lost <string.h> and its prefilter still calls memchr"
fi

# §5.5 — THE POPULATION FLOORS (K35), over the shipped corpus rather than over
# §5.1's own nine, and with the extractor's own health asserted first. Both
# declines get a floor: an assertion that declining artifacts emit no
# pre-check is vacuous when nothing declines, and this mechanism's whole
# measured value IS the declining population.
S5_ONE_FLOOR=2   # D110: half the measured 4
S5_DOM_FLOOR=6   # D110: half the measured 12
s5_tot=0; s5_one=0; s5_dom=0; s5_emit=0
while IFS= read -r pat; do
    [ -n "$pat" ] || continue
    s5_tot=$((s5_tot + 1))
    emit "$WORKDIR/s5_c.c" "$pat" || continue
    case "$(stamp "$WORKDIR/s5_c.c" REQ_WHY)" in
      one-attempt) s5_one=$((s5_one + 1)) ;;
      dominated)   s5_dom=$((s5_dom + 1)) ;;
      emitted)     s5_emit=$((s5_emit + 1)) ;;
    esac
done < <(sed -n 's/^pattern //p' "$ROOT_DIR/tests/base/literals.rxt" \
                                 "$ROOT_DIR/tests/base/alternation.rxt" \
                                 "$ROOT_DIR/tests/base/anchors.rxt" \
                                 "$ROOT_DIR/tests/base/classes.rxt" 2>/dev/null)
[ "$s5_tot" -ge 40 ] \
    && ok "[5.5] the floors' own population is live: $s5_tot corpus patterns read" \
    || bad "[5.5] only $s5_tot corpus patterns extracted — the floors below measure nothing"
[ "$s5_one" -ge "$S5_ONE_FLOOR" ] \
    && ok "[5.5] $s5_one of $s5_tot corpus patterns decline on G2 ADMISSION (floor $S5_ONE_FLOOR)" \
    || bad "[5.5] only $s5_one corpus patterns decline on G2, floor is $S5_ONE_FLOOR — §5.1's one-attempt rows may be the only population"
[ "$s5_dom" -ge "$S5_DOM_FLOOR" ] \
    && ok "[5.5] $s5_dom of $s5_tot corpus patterns decline on G1 DOMINANCE (floor $S5_DOM_FLOOR)" \
    || bad "[5.5] only $s5_dom corpus patterns decline on G1, floor is $S5_DOM_FLOOR — §5.3's dominance rows may be the only population"
# D110's floor convention, the other two floors' own: half the measured 8 —
# RE-DERIVED at [OPT-LITSCAN] S1 (abi 36): this population is mostly literal
# runs, and S1 verifies a pinned run inside the prefilter, so 7 of the 8
# moved emitted -> dominated by design (measured: 19 dominated, 1 emitted);
# the floor is the one that remains.
[ "$s5_emit" -ge 1 ] \
    && ok "[5.5] $s5_emit of $s5_tot corpus patterns still EMIT the pre-check — the admission has not swallowed the mechanism" \
    || bad "[5.5] only $s5_emit corpus patterns still emit a pre-check — G1/G2 may be declining a population they were never measured on"

# §5.6 — [K64] G2's VM ARM NEEDS A LINEAR ATTEMPT. On the VM route "one
# attempt" is not enough: a backtracking program's one attempt can cost the
# whole step budget, and there the pre-check is the no-match proof that bounds
# the call. G2 may decline only where a hybrid DFA runs in front that itself
# refuses a text without the needed bytes (K262: a scan that finds too much may
# not, and the test then stands behind it) or the program is frameless (it cannot
# backtrack). The `dominated` rows ask the same of every other scan. The rows are the same pattern shape through every arm, so each
# pair differs by exactly the fact the arm reads; the flags are the route.
# The answer-level witness is tests/base/k64_precheck_forced_vm.rxt.
while IFS='%' read -r pat flags want why; do
    [ -n "$pat" ] || continue
    a="$WORKDIR/s56_$RANDOM$RANDOM.c"
    # shellcheck disable=SC2086  # $flags is a word list on purpose
    if ! emit "$a" "$pat" $flags; then bad "[5.6] $pat [$flags]: refused"; continue; fi
    got="$(stamp "$a" REQ_WHY)"
    [ "$got" = "$want" ] \
        && ok "[5.6] $pat [$flags] -> RX_REQ_WHY \"$got\" ($why)" \
        || bad "[5.6] $pat [$flags]: RX_REQ_WHY is \"${got:-<absent>}\", expected \"$want\" ($why)"
done <<'ROWS'
^([a-z]+)+@%--engine=vm%emitted%K64's own witness: framed, no prefilter — a backtracking one attempt keeps the check
^([a-z]+)+@%%one-attempt%the same pattern on the auto route: an exact-language hybrid runs in front
^([a-z]+)+[0-9]{3}@%-fprefilter-collapse%emitted%a COUNT-COLLAPSED hybrid is a superset language, not a no-match proof — keeps the check
^([a-z]+)+[0-9]{3}@%%one-attempt%the same pattern with the exact language in front
^(?=([a-z]+)+@)a(?=(@))%%emitted%K262: both lookaheads are erased from the hybrid in front, so it accepts a text without the run a@
^(?>([a-z]+)+)@%%one-attempt%an erased atomic group: the scan finds too much and still needs the @
^(?=([a-z]+)+#)a@%%one-attempt%an erased lookahead that says nothing of the needed run, which the scan consumes
([a-z]+@{3})$%-fprefilter-collapse%emitted%K262: a frameless program is tried from every start, so it needs the test too (200,000 a and one @ gave up on work)
^.{12}(a+)+k[@#](?>(?:a+)+)+$%-fprefilter-collapse%emitted%a count-collapsed scan at one start keeps its test in front even where it proves the bytes: a cost choice (R-3)
^([a-z]+)+@{3}$%%one-attempt%end-pinned and exact: nothing to prove
([a-z]+)+@{3}$%%dominated%the backward scan of the exact language refuses a text without @@@
([a-z]+)+@{3}$%-fprefilter-collapse%emitted%K262: the backward scan of the collapsed language takes one @ for three
(?>([a-z]+)+)@$%%dominated%the backward scan with an atomic group erased still needs the @
Z(\w+)(?<=(s))%%emitted%K262, r379 A: the scan proves the Z and not the s, whose lookbehind is erased
Z(\w+)\s[A-Z]{3}(?=(\d))%%emitted%K262: the scan's memchr finds the Z, and the digit behind the run is not proven
Z(\w+)\s[A-Z]{3}\d%%dominated%the same run consumed: the scan proves it, and its memchr is the cheaper test
^[a-z]+@%--engine=vm%one-attempt%frameless forced VM: the program never pushes a frame, so the attempt is linear
ROWS
# ... and each row really took the route its reason names, or the pair above
# compares nothing: the framed witness is framed and unguarded, the frameless
# one frameless, the collapsed one collapsed.
if emit "$WORKDIR/s56r.c" '^([a-z]+)+@' --engine=vm; then
    [ "$(sed -n 's/^#define RX_VM_FRAMELESS //p' "$WORKDIR/s56r.c")" = "0" ] \
      && [ "$(stamp "$WORKDIR/s56r.c" VM_PREFILTER)" = "none" ] \
        && ok "[5.6r] ^([a-z]+)+@ --engine=vm is framed with no prefilter" \
        || bad "[5.6r] ^([a-z]+)+@ --engine=vm is no longer framed+unguarded — [5.6]'s K64 row tests nothing"
fi
if emit "$WORKDIR/s56r.c" '^[a-z]+@' --engine=vm; then
    [ "$(sed -n 's/^#define RX_VM_FRAMELESS //p' "$WORKDIR/s56r.c")" = "1" ] \
      && [ "$(stamp "$WORKDIR/s56r.c" VM_PREFILTER)" = "none" ] \
        && ok "[5.6r] ^[a-z]+@ --engine=vm is frameless with no prefilter" \
        || bad "[5.6r] ^[a-z]+@ --engine=vm is no longer frameless+unguarded — [5.6]'s frameless row tests nothing"
fi
if emit "$WORKDIR/s56r.c" '^([a-z]+)+[0-9]{3}@' -fprefilter-collapse; then
    [ "$(stamp "$WORKDIR/s56r.c" VM_PREFILTER_LANG)" = "count-collapsed" ] \
      && [ "$(sed -n 's/^#define RX_VM_FRAMELESS //p' "$WORKDIR/s56r.c")" = "0" ] \
        && ok "[5.6r] the -fprefilter-collapse row is a framed count-collapsed hybrid" \
        || bad "[5.6r] the -fprefilter-collapse row is no longer a framed count-collapsed hybrid — [5.6]'s superset row tests nothing"
fi

for w in '([a-z]+)+@{3}$|-fprefilter-collapse' '(?>([a-z]+)+)@$|'; do
    # shellcheck disable=SC2086  # the flags are a word list
    if emit "$WORKDIR/s56r.c" "${w%|*}" ${w##*|}; then
        [ "$(stamp "$WORKDIR/s56r.c" DFA_SCAN)" = "rev-end" ] \
          && [ "$(stamp "$WORKDIR/s56r.c" VM_PREFILTER)" = "hybrid" ] \
            && ok "[5.6r] $w runs the backward scan in front of the VM" \
            || bad "[5.6r] $w no longer runs the backward scan in front of the VM — [5.6]'s K262 row tests nothing"
    fi
done

# ... and WHERE the test stands (K262): behind the scan where a test in front
# would save nothing and the scan leaves a needed byte or run unproven
# (`after`, the row `behind-scan`), from the first start the scan leaves
# (`after-late` where it reads from the search's own), else in front of it (`before`). A cost only, so no answer case sees it. The body is read up to
# its attempt loop, so a test asked once an attempt reads `absent`.
while IFS='%' read -r pat flags want why; do
    [ -n "$pat" ] || continue
    a="$WORKDIR/s56p_$RANDOM$RANDOM.c"
    # shellcheck disable=SC2086  # $flags is a word list on purpose
    if ! emit "$a" "$pat" $flags; then bad "[5.6p] $pat [$flags]: refused"; continue; fi
    got="$(awk '/^static .*int rx_search_run\(/ { body = 1 }
        body && /for \(;;\)/ { exit }
        body && /rx_reqrun\(subject,/ { t = ++n; late = !/attempt_position/ }
        body && /rx_prefilter\(subject,/ { s = ++n }
        END { print ((!t || !s) ? "absent" : (t < s) ? "before" : late ? "after-late" : "after") }' "$a")"
    [ "$got" = "$want" ] \
        && ok "[5.6p] $pat [$flags]: the test stands $got the scan ($why)" \
        || bad "[5.6p] $pat [$flags]: the test is \"$got\" the scan, expected \"$want\" ($why)"
done <<'ROWS'
^(?=([a-z]+)+@)a(?=(@))%%after%one start, a lookahead erased
\G(?=([a-z]+)+@)a(?=(@))%%after%one start, the caller's
([a-z]+)+@$(?=(\n))%%after%the backward scan
([a-z]+)+@{3}$%-fprefilter-collapse%after%the backward scan of the collapsed language
(?=([a-z]+)+@)a(?=(@))%%before%every start: the test moves the scan's
^([a-z]+)+[0-9]{3}@%-fprefilter-collapse%before%one start, count-collapsed
Z(\w+)\s[A-Z]{3}(?=(\d))%%after%the scan is one memchr for the Z, which refuses the text by itself (r379 B)
"(\w+)[a-z]{3}(?=([.!]))%%after%the same for the quote
q(a|bc|de)[a-z]{8}%-fprefilter-collapse%after%the same under a collapsed count
([a-z]+)+[0-9]{3}(?=(\d))%%after%a run of classes, which would save nothing ahead of the scan
([a-z]+)+qxjzqxj@eeeee(?=(\n))%%before%every start: the test in front pays for itself
ROWS

# ... and the ANSWER of a FRAMELESS program behind a scan that does not prove
# the run (K262, r377 R-4). It never backtracks, so the step budget cannot see
# it; it is tried from every start, so a dropped or partial test spends the
# WORK budget (exit 3 is a give-up). 3,000 `a` and a part of the run is no
# match, and the whole run is one; an .rxt block cannot set a work budget.
s56w_a="$(printf '%03000d' 0 | tr 0 a)"
s56w_n=0
while IFS='%' read -r pat flags part rest; do
    [ -n "$pat" ] || continue
    a="$WORKDIR/s56w_$RANDOM$RANDOM.c"
    # shellcheck disable=SC2086  # $flags is a word list on purpose
    if ! emit "$a" "$pat" $flags --work-budget=100000 --emit-main; then bad "[5.6w] $pat [$flags]: refused"; continue; fi
    [ "$(sed -n 's/^#define RX_VM_FRAMELESS //p' "$a")" = "1" ] \
        || bad "[5.6w] $pat [$flags]: no longer frameless, so the row does not test the work budget"
    if ! gen_cc "[5.6w] link" "$CC" -O1 -std=gnu11 -o "$a.bin" "$a"; then
        bad "[5.6w] $pat [$flags]: the --emit-main artifact did not compile"; continue
    fi
    [ "$rest" = NL ] && rest=$'\n'
    gen_run "prechecks-5.6w-part" "$a.bin" "$s56w_a$part" >/dev/null 2>&1; r1=$?
    gen_run "prechecks-5.6w-whole" "$a.bin" "$s56w_a$part$rest" >/dev/null 2>&1; r2=$?
    s56w_n=$((s56w_n + 1))
    [ "$r1 $r2" = "1 0" ] \
        && ok "[5.6w] $pat [$flags]: no match on a part of the run, a match on the whole" \
        || bad "[5.6w] $pat [$flags]: exits \"$r1 $r2\", expected \"1 0\" (no match, match)"
done <<'ROWS'
([a-z]+@{3})$%-fprefilter-collapse%@%@@
([a-z]+@{3})%-fprefilter-collapse%@%@@
([a-z]+Zxjzqxj@eeeee)$(?=(\n))%%Zxjzqxj@eeeee%NL
([a-z]+Zxjzqxj@eeeee)(?=(\n))%%Zxjzqxj@eeeee%NL
ROWS
[ "$s56w_n" -eq 4 ] || bad "[5.6w] $s56w_n of 4 rows ran"

# =========================================================================
# SECTION 5.7 — [chkgaps] 2026-09-25: G2's ANSWER, ON A FORCED-VM ROUTE
# =========================================================================
#
# §5's own header says the two declines are "not answer-detectable in either
# direction" and that is true of every witness §5.1-§5.5 use, all of which
# are either DFA-route or already correctly declined. It is NOT true in
# general: K64 (docs/dev/known_issues.md) is exactly a G2 decline that DID
# move an answer, on a forced `--engine=vm` route the corpus's own
# `admitimpl_answerdiff.py` differential never drove — that script ran
# AUTO-route arms only, and this pattern's auto route is a different
# (linear, unaffected) machine. This section closes that reach gap with a
# real compile-link-RUN check, independent of K64's own fix (§5.6 above,
# landed while this section was in flight — this section's own witness is
# UNANCHORED and is not K64's population; see the next paragraph).
#
# THE WITNESS IS UNANCHORED ON PURPOSE, so it is NOT K64's own population —
# `req_route_one_attempt`'s VM arm (src/gen/emit_dfa.c) already declines
# ONLY when `Job.start_anchor != PCREC_SANCH_NONE`, so an UNANCHORED VM
# route (this one) is admitted TODAY: REQ_WHY reads "emitted" and the
# necessary-byte pre-check runs, exactly as it should for a route that can
# restart at every position. This section is therefore a POSITIVE CONTROL
# for the admission rule on forced VM, answer-checked end to end — not
# merely stamp-checked — so a FUTURE broadening of the same defect class
# (declining the pre-check for a route that is not genuinely bounded) has a
# real detector rather than only a structural one, independent of §5.6's
# own narrower witness.
S57_PAT='([a-zA-Z0-9._%+-]+)+@'
a="$WORKDIR/s57.c"
if ! emit "$a" "$S57_PAT" --engine=vm --step-budget=5000 --emit-main; then
    bad "[5.7] $S57_PAT: --engine=vm refused it"
else
    got="$(stamp "$a" REQ_WHY)"
    [ "$got" = "emitted" ] \
        && ok "[5.7] $S57_PAT --engine=vm -> RX_REQ_WHY \"emitted\" (unanchored: G2 correctly does NOT decline)" \
        || bad "[5.7] $S57_PAT --engine=vm: RX_REQ_WHY is \"${got:-<absent>}\", expected \"emitted\" — an unanchored route was declined, which is not this rule's population"
    if grep -qF 'memchr(subject + search_from,' "$a"; then
        ok "[5.7] the required-byte pre-check is in the file, as \"emitted\" promises"
    else
        bad "[5.7] RX_REQ_WHY is \"emitted\" but no required-byte memchr is in the file"
    fi
    bin="$WORKDIR/s57_bin"
    if ! gen_cc "[5.7] emit-main link" "$CC" -O1 -std=gnu11 -Wall -Wextra -o "$bin" "$a"; then
        bad "[5.7] $S57_PAT: the --emit-main artifact did not compile: $(printf '%s' "$GEN_CC_LOG" | tail -3 | tr '\n' ' ')"
    else
        # No '@' anywhere: the necessary-byte pre-check proves NOMATCH in one
        # memchr pass, in bounded time, regardless of the step budget — the
        # ANSWER a caller-visible run must keep giving no matter what a
        # future change to this rule does. 20 bytes is comfortably past the
        # nested-quantifier's own catastrophic threshold (K64's own
        # 3*2^(L-2)-2 formula reaches ~262,000 steps at L=20, 52x this
        # witness's own --step-budget=5000), so a wrongly-declined admission
        # would give up here rather than merely run slower.
        gen_run "prechecks-5.7-nomatch" "$bin" "aaaaaaaaaaaaaaaaaaaa" >/dev/null 2>"$WORKDIR/s57.err"
        rc=$?
        [ "$rc" -eq 1 ] \
            && ok "[5.7] subject with no '@' -> exit 1 (nomatch), in bounded time" \
            || bad "[5.7] subject with no '@' -> exit $rc, expected 1 (nomatch) ($(cat "$WORKDIR/s57.err" | tr '\n' ' '))"
        gen_run "prechecks-5.7-match" "$bin" "a@" >/dev/null 2>"$WORKDIR/s57b.err"
        rc=$?
        [ "$rc" -eq 0 ] \
            && ok "[5.7] subject \"a@\" -> exit 0 (match)" \
            || bad "[5.7] subject \"a@\" -> exit $rc, expected 0 (match) ($(cat "$WORKDIR/s57b.err" | tr '\n' ' '))"
    fi
fi

# =========================================================================
# SECTION 5.8 — [K65] ON A VM ROUTE WITH NO DFA SCAN, THE PRE-CHECK TESTS THE
# WHOLE NECESSARY SET.
# =========================================================================
#
# There the pre-check is the call's only linear no-match proof, and with one
# member tested a hostile subject answered NOMATCH or gave up according to
# which member the PICK chose. The second half of the check is an `rq_set[]`
# array of every member the first half did not test; each row's expected list
# is derived BY HAND from the pattern (never from a stamp), so the row fails
# if the analysis, the pick exclusion or the route test drifts. The
# answer-level witness is tests/base/k65_precheck_whole_set.rxt.
#   rq_set lists the members in ascending byte order; "none" = no array.
rqset() { sed -n 's/^ *static const unsigned char rq_set\[\] = { \(.*\) };$/\1/p' "$1" | head -1; }
while IFS='%' read -r pat flags want why; do
    [ -n "$pat" ] || continue
    a="$WORKDIR/s58_$RANDOM$RANDOM.c"
    # shellcheck disable=SC2086  # $flags is a word list on purpose
    if ! emit "$a" "$pat" $flags; then bad "[5.8] $pat [$flags]: refused"; continue; fi
    got="$(rqset "$a")"; got="${got:-none}"
    [ "$got" = "$want" ] \
        && ok "[5.8] $pat [$flags] -> rq_set { $got } ($why)" \
        || bad "[5.8] $pat [$flags]: rq_set is { $got }, expected { $want } ($why)"
done <<'ROWS'
(x?)([a-z]+)+Z.@\1%-e byte%64%K65's witness under byte: the prior picks Z (90), so @ (64) is the rest
(x?)([a-z]+)+Z.@\1%-e utf8%90%the same under utf8: the rightmost fallback picks @ (64), so Z (90) is the rest
(x?)([a-z]+)+Z.@#\1%-e byte%none%the RUN form: the run @# (64 35) is tested whole and Z (90), rarer than its scan byte, LEADS it ([K82] set-leads, §5.11), so no member is left
(x?)([a-z]+)+Z.@#\1%-e byte --memfn=no-pres-set-lead%90%the same with the lead denied: Z (90) alone is the rest
[a-z]+Z.@%--engine=vm -e byte%64%a FRAMELESS unanchored forced-VM program: linear per attempt but retried at every start, so its give-up (work, on ~200 KB) followed the pick too
(Z)\1%-e byte%none%a one-member set: the pick IS the set, nothing is left to emit
(x?)([a-z]+)+Z.@%-e byte%none%no backreference: an exact hybrid DFA scans in front, so the pick alone suffices
Z.@%--no-captures -e byte%none%the DFA engine: its scan is linear whatever the pre-check tests
ROWS
# ... and the rows that expect an array really are the route the rule reads:
# a VM artifact with no DFA scan (`RX_VM_PREFILTER "none"`) that emits the
# pre-check at all — or the rest-array rows test nothing.
if emit "$WORKDIR/s58r.c" '(x?)([a-z]+)+Z.@\1' -e byte; then
    [ "$(stamp "$WORKDIR/s58r.c" VM_PREFILTER)" = "none" ] \
      && [ "$(stamp "$WORKDIR/s58r.c" REQ_WHY)" = "emitted" ] \
      && grep -q 'memchr(subject + search_from, 90, subject_length - search_from)' "$WORKDIR/s58r.c" \
        && ok "[5.8r] the K65 witness is an unguarded VM artifact whose first half memchr's the pick (90)" \
        || bad "[5.8r] the K65 witness is no longer an unguarded VM artifact memchr'ing 90 first — [5.8]'s rows test nothing"
fi
if emit "$WORKDIR/s58r.c" '(x?)([a-z]+)+Z.@' -e byte; then
    [ "$(stamp "$WORKDIR/s58r.c" VM_PREFILTER)" = "hybrid" ] \
        && ok "[5.8r] the backreference-free control is a hybrid (a DFA scans in front)" \
        || bad "[5.8r] the backreference-free control is no longer a hybrid — [5.8]'s DFA-front row tests nothing"
fi

# =========================================================================
# SECTION 5.9 — [K66] ON THE SAME ROUTE, A RUN LONGER THAN ITS 8-BYTE WINDOW
# IS COMPARED WHOLE.
# =========================================================================
#
# With an 8-byte window alone compared, a subject holding it but not another
# slice of the run answered NOMATCH or gave up according to that pick. Since
# R-38 K38-2 pcrec states the run uncut and, on this route (no DFA scan
# fronts the VM: the REQUIRED need), the kit's ONE run part `rx_reqrun`
# compares the whole run, a `memcmp` longer than 8 bytes; each row's expected
# run and rq_set are derived BY HAND from the pattern (never from a stamp).
# The answer-level witness is tests/base/k66_precheck_whole_run.rxt.
#   "none" = no memcmp longer than 8 bytes.
# R-38 K38-2: the ONE run part `rx_reqrun` (no `_whole` block); the kit
# verifies the whole run on this route (the REQUIRED need), so a compare
# longer than 8 bytes in it is the whole run.
wholerun() { reqrun_fn "$1" | sed -n 's/^.*!memcmp(subject + cand, "\(.*\)", \([0-9]*\))) return cand;$/\1 \2/p' | awk '$NF > 8' | head -1; }
while IFS='%' read -r pat flags want wantrq why; do
    [ -n "$pat" ] || continue
    a="$WORKDIR/s59_$RANDOM$RANDOM.c"
    # shellcheck disable=SC2086  # $flags is a word list on purpose
    # [OPT-LITSCAN] S4 C1: `--harness=no-run-overlap`, so a 10-byte whole run reads as
    # the `memcmp` this arm extracts it from (its `overlap` spelling is the
    # run compare's own check, run_codegen_tests.sh [OPT-LITSCAN S4]).
    if ! emit "$a" "$pat" $flags --harness=no-run-overlap; then bad "[5.9] $pat [$flags]: refused"; continue; fi
    got="$(wholerun "$a")"; got="${got:-none}"
    gotrq="$(rqset "$a")"; gotrq="${gotrq:-none}"
    [ "$got" = "$want" ] && [ "$gotrq" = "$wantrq" ] \
        && ok "[5.9] $pat [$flags] -> whole run { $got }, rq_set { $gotrq } ($why)" \
        || bad "[5.9] $pat [$flags]: whole run is { $got } / rq_set { $gotrq }, expected { $want } / { $wantrq } ($why)"
done <<'ROWS'
(x?)([a-z]+)+.eeeeeeee~#~#~#~#\1%-e byte%eeeeeeee~#~#~#~# 16%none%K66's witness under byte: the window is ~#~#~#~#, the run is 16 bytes, and every set byte is in it
(x?)([a-z]+)+.eeeeeeee~#~#~#~#\1%-e utf8%eeeeeeee~#~#~#~# 16%none%the same under utf8: both encodings compare the same run
(x?)([a-z]+)+Q.abcdefghij\1%-e byte%abcdefghij 10%none%a 10-byte run beside a set member outside it: Q (81) is rarer than the run's scan byte, so it LEADS ([K82] set-leads) and nothing is left; never the two run bytes outside the window
(x?)([a-z]+)+Q.abcdefghij\1%-e byte --memfn=no-pres-set-lead%abcdefghij 10%81%the same with the lead denied: the rest is Q (81) alone
(x?)([a-z]+)+abcdefgh\1%-e byte%none%none%a run of exactly 8: the window IS the run, nothing more is emitted
(x?)([a-z]+)+eeeeeeee~#~#~#~#%-e byte%none%none%no backreference: an exact hybrid DFA scans in front, so the window alone suffices
(x?)([a-z]+)+eeeeeeee~#~#~#~#\1%-e byte -fno-req-run%none%35, 101%-fno-req-run: no run at all, so the one-byte pick (126) and the K65 rest (# and e) stand
ROWS
# ... and the witness really is the route the rule reads, with a run longer
# than its window — or the whole-run rows test nothing.
# The K66 witness carries `.` before its run (s2tri, 2026-11-13): since the
# [RUN-POS-SET] flip `[a-z]` is a run position, and without the `.` the run is
# [a-z]eeeeeeee~#~#~#~# (17 positions, a set-tested part plus the memcmp)
# rather than the 16-byte compare these rows pin; `.` carries no information.
if emit "$WORKDIR/s59r.c" '(x?)([a-z]+)+.eeeeeeee~#~#~#~#\1' -e byte; then
    # [FIND-TIE]: the window content is unchanged ("~#~#~#~#", the lowest-
    # mass 8-byte window either tie rule finds — an 'e' costs more than a
    # '~'/'#', so any window that drops the run's leading 'e's beats one
    # that keeps it), but the SCAN INDEX inside it moved. The four '~'
    # occurrences in the window tie (positions 0/2/4/6); the pre-[FIND-TIE]
    # leftmost rule picked index 0, [FIND-TIE]'s rightmost rule picks 6.
    # R-38 K38-2: REQ_RUN names the WHOLE 16-byte run, its @ the kit's run
    # reply's scan (the run part renders), the rightmost '~' tie at 14.
    [ "$(stamp "$WORKDIR/s59r.c" VM_PREFILTER)" = "none" ] \
      && [ "$(stamp "$WORKDIR/s59r.c" REQ_WHY)" = "emitted" ] \
      && [ "$(stamp "$WORKDIR/s59r.c" REQ_RUN)" = "65656565656565657e237e237e237e23@14" ] \
        && ok "[5.9r] the K66 witness is an unguarded VM artifact whose REQ_RUN names a 16-byte run, longer than 8, scanned at 14" \
        || bad "[5.9r] the K66 witness is no longer an unguarded VM artifact with a run longer than 8 — [5.9]'s rows test nothing"
fi

# =========================================================================
# SECTION 5.10 — [OPT-LITSCAN] S1: G1 READS THE SELECTED ROW'S CANDIDATE TEST,
# AND THE RUN-PINNED ROWS.
# =========================================================================
#
# Since S1 (docs/design/literal_scan/litscan_s1.md, abi 36) G1's scanned byte `p` comes off
# every `<p>_ofsskip` row's test, a RUN pre-check is dominated only where that
# test also verifies the run at its pin, and the density comparison stays the
# one-byte check's under a memchr form alone. Each row names the prefilter
# value, its OFFSETS and REQ_WHY it must stamp, all derived by hand from the
# pattern; "-" = the stamp is absent (no DFA scan). Several rows are the
# structural detectors of litscan_s1.md §7.1's sabotage rows, named in the
# last column.
while IFS='%' read -r pat flags wantpf wantofs wantwhy why; do
    [ -n "$pat" ] || continue
    a="$WORKDIR/s510_$RANDOM$RANDOM.c"
    # shellcheck disable=SC2086  # $flags is a word list on purpose
    if ! emit "$a" "$pat" $flags; then bad "[5.10] $pat [$flags]: refused"; continue; fi
    gpf="$(stamp "$a" DFA_PREFILTER)"; gpf="${gpf:--}"
    gofs="$(stamp "$a" DFA_PREFILTER_OFFSETS)"; gofs="${gofs:--}"
    gwhy="$(stamp "$a" REQ_WHY)"
    [ "$gpf" = "$wantpf" ] && [ "$gofs" = "$wantofs" ] && [ "$gwhy" = "$wantwhy" ] \
        && ok "[5.10] $pat [$flags] -> $gpf / $gofs / REQ_WHY \"$gwhy\" ($why)" \
        || bad "[5.10] $pat [$flags]: $gpf / $gofs / REQ_WHY \"$gwhy\", expected $wantpf / $wantofs / \"$wantwhy\" ($why)"
    # the TEXT: a dominated run pre-check leaves no rx_reqrun block behind
    n="$(grep -c '^static inline size_t rx_reqrun' "$a")"
    if [ "$gwhy" = "dominated" ] && [ "$n" -ne 0 ]; then
        bad "[5.10b] $pat [$flags]: \"dominated\" but $n run pre-check block(s) are still emitted"
    fi
done <<'ROWS'
/user|/users%%run-pinned%0*,1,2,3,4%dominated%router, class B: the run is scanned at offset 0 and compared whole in the prefilter, so the pre-check's second scan of / goes
in|instanceof%%offset-set%0,1*%dominated%keyword, class A: the model's own selection already verifies in, so it keeps offset-set (sabotage row h: clause 4) and G1 elides
[ab]/user%%run-pinned%0,1*,2,3,4,5%dominated%class C1: the model scans / at 1, the run's own member there
foo\b%%run-pinned-bounded%0*,1,2%dominated%B-bounded: the trailing word context bounds the same form
/user|/users%-fno-run-prefilter -fno-req-handoff%memchr%none%emitted%the deny: today's artifact, the pre-check back (sabotage row i; [REQ-HANDOFF-L1]: without its deny the pre-check's handoff re-enters)
/user|/users%-fno-offset-skip -fno-req-handoff%memchr%none%emitted%the OTHER deny bit removes the run rows too (sabotage row k)
/user|/users%-fno-run-prefilter%handoff%none%emitted%[REQ-HANDOFF-L1] the run rows denied, the run pre-check is back and its handoff re-enters
[ab]/user%-fno-run-prefilter%offset-set%0,1*%emitted%C1 denied falls back to offset-set, whose test does not verify the run
\Bfoo\B%%offset-set-bounded%0,1*%emitted%class C2: the model scans o at 1, not the pick f, so no run row (sabotage row f: clause 3)
q[a-z]*qu%%memchr%none%emitted%class D: memchr on q IS the pick, but the run floats, so the scan does not verify it (sabotage row c: the verifies conjunct)
[ab]\x80[0-9]*\x81%%offset-set%0,1*%emitted%a one-byte check on 0x81 beside an offset-set scanning 0x80 of equal ppm, no run for the kit's decision to read (a [0-9]{3} here makes a set-position run, whose scan decides first): density is a memchr form's alone (sabotage row e; re-aimed 2026-11-14, lane mechund)
[ab]\x80[0-9]*\x81%--memfn=no-lone-byte%offset-set%0,1*%emitted%[KEEP] the same with row PL denied, where the density rule alone decides (S288: PL would keep the byte anyway)
/abcd[xy]/user%%handoff%none%emitted%class C0: the run is pinned at 6 but the scan member / sits at 0, so no run row (sabotage row g's witness: the pin must match BYTES); [REQ-HANDOFF-L1] the run pre-check's handoff re-enters
/abcd[xy]/user%-fno-req-handoff%memchr%none%emitted%class C0 with the handoff denied: the memchr start scan
(x?)([a-z]+)+Z.@\1%-e byte%-%-%emitted%K65's witness: no DFA scan of any kind, so G1 has no p and the pre-check stays (litscan_s1.md R3-1)
(x?)([a-z]+)+Z.@\1%-e utf8%-%-%emitted%the same under utf8
ROWS

# =========================================================================
# SECTION 5.11 — [K82]: THE ADMISSION TABLE'S `set-leads` ROW, AND PICK'S
# NONE ANSWER (tuning.md §2.29/§2.40, findings.md §4)
# =========================================================================
#
# (A) Where a run pre-check is admitted and the necessary SET's pick is
# strictly rarer than the run's scan member, the set pick's one-byte check is
# emitted BEFORE the run search. The column `lead` is that byte, derived by
# hand from the pattern and `--list-analysis default`'s ppm (or "-": no
# one-byte check precedes the run call). Read off the TEXT: the first
# `!memchr(…, B, …)` line, or [K192] kept gate `gate_B_position`, above the
# first `rx_reqrun(` call, a hybrid's pre-scan function skipped (its gate
# locals start at `search_from`, which asks nothing; r273 F11). (C) Under NONE
# PICK takes the candidate with the fewest members, ties to the rightmost, so
# a NONE run scans an exact position before a pair: the `run` column is
# `<PREFIX>_REQ_RUN` as it must read ("*" = not asserted).
lead_of() {
    awk '/^static int rx_prefilter\(/ { pre = 1 } pre { if (/^}/) pre = 0; next }
         /rx_reqrun\(subject/ { exit }
         match($0, /!memchr\([a-z_]+ \+ [a-z_]+, [0-9]+,/) {
             t = substr($0, RSTART, RLENGTH); sub(/,$/, "", t); sub(/.*, /, "", t); print t; exit }
         match($0, /size_t gate_[0-9]+_position = .*memchr\(/) {
             t = substr($0, RSTART, RLENGTH); sub(/_position.*/, "", t); sub(/.*gate_/, "", t); print t; exit }' "$1"
}
while IFS='%' read -r pat flags wantlead wantrun why; do
    [ -n "$pat" ] || continue
    a="$WORKDIR/s511_$RANDOM$RANDOM.c"
    # shellcheck disable=SC2086  # $flags is a word list on purpose
    if ! emit "$a" "$pat" $flags; then bad "[5.11] $pat [$flags]: refused"; continue; fi
    glead="$(lead_of "$a")"; glead="${glead:--}"
    grun="$(stamp "$a" REQ_RUN)"
    gwhy="$(stamp "$a" REQ_WHY)"
    { [ "$wantrun" = "*" ] || [ "$grun" = "$wantrun" ]; } && [ "$glead" = "$wantlead" ] \
        && [ "$gwhy" = "emitted" ] \
        && ok "[5.11] $pat [$flags] -> lead $glead, REQ_RUN \"$grun\" ($why)" \
        || bad "[5.11] $pat [$flags]: lead $glead, REQ_RUN \"$grun\", REQ_WHY \"$gwhy\"; expected lead $wantlead, REQ_RUN \"$wantrun\", \"emitted\" ($why)"
done <<'ROWS'
(?:user|USER)[ \t]*=%%61%55534552@0/dfdfdfdf%userpass's shape: '=' (3323 ppm) is rarer than the scan pair u/U, so it leads (k82diag twin T1)
(?:user|USER)[ \t]*=%--engine=vm%61%55534552@0/dfdfdfdf%the same on the VM route
(?:user|USER)[ \t]*=%--memfn=no-lone-byte%61%55534552@0/dfdfdfdf%[KEEP] denied, P4 leads with the same byte
(?:user|USER)[ \t]*=%--memfn=no-lone-byte,no-pres-set-lead%-%55534552@0/dfdfdfdf%both denies: the run search alone, the abi-59 program
(a|bc)[a-z]{8}.q%%113%*%[K192] a VM hybrid with a kept gate: the entry asks q ahead of the run; the pre-scan's own locals are not a lead
cat.+sate%%99%73617465@0%an EXACT run under the byte-rate: c (18442) is rarer than the scan byte s (42034), so the row is not caseless-only (cat\s+sat no longer serves: its two 3-byte runs tie, and the run choice takes the rarer cat, review r5; [RUN-POS-SET] S2 re-aim from cat\s+sate, whose \s became a run position, [09-0d20]sate)
(?i:xqz).+e%%101%58515a@2/dfdfdf%[KEEP] nothing implies e (the run does not hold it), so it is tested first, commoner than the run or not (tuning.md §2.59)
(?i:xqz).+e%--memfn=no-lone-byte%-%58515a@2/dfdfdf%the rate decides, not the shape: e (84235) is commoner than the z/Z pair (548), so the run stays alone ([RUN-POS-SET] S2 re-aim from \d+, now a run position)
(?i)union.*?select%%-%*%an empty necessary set: nothing can lead (union-select keeps its win)
(?i:elect).+=%-e utf8%61%454c454354@4/dfdfdfdfdf%NONE: a byte against a two-member pair, so the byte leads (S is not a pair under utf8: it folds with U+017F too; [RUN-POS-SET] S2 re-aim from \d+, now a run position)
é@%-e utf8%-%c3a940@2%NONE: a byte against an exact byte ties, and a tie keeps the run alone
日本|日曜|日付%-e utf8%-%e697a5[e4e6][9b9cbb][989cac]@2%(C) alt-shared: NONE scans the exact continuation byte 0xA5, not the lead-byte pair {E4,E6} at 3 ([RUN-POS-SET] S2: the run now carries the branches' aligned hull to the end; the scan position is unchanged)
x(?i:elect)%-e utf8%-%78454c454354@0/ffdfdfdfdfdf%(C) NONE: the one exact position wins over the five pairs to its right, and the set pick IS that byte
(?i:elect)%-e utf8%-%454c454354@4/dfdfdfdfdf%(C) all pairs tie, so the rightmost, as before
ROWS
# (C) PCREC'S OWN PICK. Since R-38 K38-2 the `@` above is the kit's search
# position (match_api.md §6.3.7¶7a), so the REQ_RUN rows no longer read
# PICK; its one surviving reader is the `req_byte` fact (src/facts/req.c
# `pcrec_req_pick`: the run's picked position where it is EXACT, else the
# set's pick). `want` is derived BY HAND: under NONE the run's one exact
# position is x (120), every other position a two-member pair, so PICK takes
# x; pricing every cube as one member picks the rightmost pair instead, and
# REQ_BYTE falls to the set's pick, the rightmost necessary byte z (122).
# S461's detector (k382mech, 2026-11-12).
while IFS='%' read -r pat flags want why; do
    [ -n "$pat" ] || continue
    a="$WORKDIR/s511c_$RANDOM$RANDOM.c"
    # shellcheck disable=SC2086  # $flags is a word list on purpose
    if ! emit "$a" "$pat" $flags; then bad "[5.11c] $pat [$flags]: refused"; continue; fi
    got="$(stamp "$a" REQ_BYTE)"
    [ "$got" = "$want" ] \
        && ok "[5.11c] $pat [$flags] -> REQ_BYTE \"$got\" ($why)" \
        || bad "[5.11c] $pat [$flags]: REQ_BYTE \"${got:-<absent>}\", expected \"$want\" ($why)"
done <<'ROWS'
x(?i:elect).+z%-e utf8%120%(C) NONE: the run's one exact position x, not the set's rightmost z ([RUN-POS-SET] S2 re-aim from \d+, which joined the run as [30-39] and took the run out of the cube form this row's S461 site reads)
ROWS

# =========================================================================
# SECTION 5.12 — [K82] (B): THE HANDOFF (tuning.md §2.41; the `req-use`
# table; docs/design/literal_scan/litscan_k82h.md §4.2 item 4, §4.2a (a))
# =========================================================================
#
# Where the `req-use` table's `handoff` row applies, the run pre-check's first
# window hit `c` is KEPT and the body's scan begins at `max(search_from,
# c - K)`, K the `req_landmark_maxoff` fact (the run window's, else
# [REQ-HANDOFF-L1] the one byte's); `<PREFIX>_REQ_HANDOFF` carries K or
# "none" on every artifact. Every assertion below reads the EMITTED TEXT and
# holds it to the stamp or to a HAND value, never to the walk that computed K:
# the manifest (docs/dev/optloop/s4/k82hbuild/k82h_movers.py) predicts K from
# `--emit-facts`, which reads the same walk, so a wrong K is invisible to it by
# construction (r1 C-C4). Answers are `tests/litscan/handoff.rxt`'s.
#
#   (a) THE HAND K PIN TABLE: K derived BY HAND from the pattern TEXT (the
#       bytes each construct may consume before the window) against the
#       `req_landmark_maxoff` fact and the stamp (the `req_run_maxoff` row
#       retired into it, review 2026-11-11 r1 k382 F5). Detects S465 (a multibyte class
#       counted as one byte, `(?i)straße`'s U+017F) and S466 (an alternation
#       taking its left branch's width).
#   (b) PRESENCE: `handoff_position` is declared iff the stamp is not "none",
#       and the subtraction and the comparison carry the stamp's K; at K < 0
#       (span_arms L3, a run that begins inside a lookbehind) the end clamp,
#       the comparison and the ADD carry B = -K (§14.3 D-8's K < 0 row).
#   (c) BOUNDED: no artifact whose `req_landmark_maxoff` reads `unbounded` hands
#       off (S467: answer-equivalent, so only this can see it), on the
#       witnesses and on a corpus population with a floor (K35).
#   (d) THE RUN CHOICE: `req_whole_run` is the walk's MOST INFORMATIVE run,
#       never the bounded one (S474).
#   (e) THE CROSS-TABLE CHECK (r1 C-C10): a handoff only where `REQ_WHY`
#       reads "emitted" and there is a landmark: `REQ_RUN` or ([REQ-HANDOFF-L1])
#       `REQ_BYTE` is not "none".
#   (f) ONE START SITE PER BODY: the unanchored scan's position and its seed,
#       the attempt loop's first start, the hybrid's FIRST prefilter call.
#   (g) THE `\G` READERS (r1 S-F3): ENG_ATTEMPT's `start == search_from` and
#       the VM's own `search_from` never read the handoff (S469).
#   (h) THE ROUND-UP (r1 S-F5/S-F6): present iff the encoding restricts a
#       position, inside the moving branch only, bounded by the subject's end
#       and by no step count (S471, S472).
#   (i) THE (d') DECLINE: a hybrid with a `\G` start family whose prefilter
#       window is its ceiling keeps "none" (S476).
#   (j) THE DENY: `-fno-req-handoff` emits "none", no `handoff_position` and
#       the abi-60 gate line (S473 — NOT the registry suite's `--list-axes`
#       walk, which reads the same row: a control sharing its source).
#   (k) Q10: a COUNT-COLLAPSED prefilter declines.
fact() {   # fact NAME PATTERN [args...]: the --emit-facts value of NAME
    local f="$1" pat="$2"; shift 2
    pcrec_run "$PCREC" --features all $COVER_DENY $WALK_DENY "$@" --emit-facts --pattern "$pat" 2>/dev/null \
        | awk -F'\t' -v f="$f" '$2 == f { print $7; exit }'
}
# handoff_block FILE: the gate and the block that moves the start, as emitted
# ([REQ-HANDOFF-L1]: the gate is the run block's call or the one-byte gate's
# kit text; either declares `handoff_position`)
handoff_block() {
    awk '/size_t handoff_position = / { on = 1 }
         on { print }
         on && /^ *handoff_position = search_from;$/ { exit }
         on && /static const|scan_position|for \(start|_prefilter\(/ { exit }' "$1"
}
# s512_presence FILE LABEL: (b)'s biconditional and constants on one artifact
s512_presence() {
    local a="$1" lbl="$2" st nd
    st="$(stamp "$a" REQ_HANDOFF)"
    nd="$(grep -c '^ *size_t handoff_position = ' "$a")"
    if [ -z "$st" ]; then bad "[5.12b] $lbl: no RX_REQ_HANDOFF stamp at all (it is on every artifact)"; return; fi
    if [ "$st" = "none" ]; then
        [ "$nd" -eq 0 ] && ! grep -q 'handoff_position' "$a" \
            || bad "[5.12b] $lbl: REQ_HANDOFF \"none\" but the text declares handoff_position"
        return
    fi
    if [ "$nd" -ne 1 ]; then bad "[5.12b] $lbl: REQ_HANDOFF \"$st\" but $nd handoff declarations"; return; fi
    if [ "$st" = "unbounded" ]; then
        # [REQ-PAST-LAST] no subtraction: the attempts begin at the start
        handoff_block "$a" | grep -qx " *handoff_position = search_from;" \
            && ! handoff_block "$a" | grep -q 'handoff_position -= ' \
            || bad "[5.12b] $lbl: REQ_HANDOFF \"unbounded\" but the block subtracts or does not start at search_from"
    elif [ "$st" -gt 0 ]; then
        handoff_block "$a" | grep -qx " *handoff_position -= $st;" \
            && handoff_block "$a" | grep -qx " *if (handoff_position - search_from > $st) {" \
            || bad "[5.12b] $lbl: REQ_HANDOFF \"$st\" but the block does not subtract and compare $st"
    elif [ "$st" -lt 0 ]; then
        # span_arms L3 (D-8's K < 0 row): B = -K, added after the end clamp,
        # never subtracted; the block always exists at K < 0 (READYL3-1)
        local b=$((-st))
        handoff_block "$a" | grep -qx " *if (subject_length - handoff_position < $b) return 0;" \
            && handoff_block "$a" | grep -qx " *if (handoff_position >= search_from || search_from - handoff_position < $b) {" \
            && handoff_block "$a" | grep -qx " *handoff_position += $b;" \
            && ! handoff_block "$a" | grep -q 'handoff_position -= ' \
            || bad "[5.12b] $lbl: REQ_HANDOFF \"$st\" but the block does not clamp, compare and add $b"
    else
        handoff_block "$a" | grep -q 'handoff_position -= ' \
            && bad "[5.12b] $lbl: REQ_HANDOFF \"0\" but the block subtracts"
    fi
    return 0
}
s512_n=0
while IFS='%' read -r pat flags handk wantst why; do
    [ -n "$pat" ] || continue
    a="$WORKDIR/s512_$RANDOM$RANDOM.c"
    # shellcheck disable=SC2086  # $flags is a word list on purpose
    if ! emit "$a" "$pat" $flags; then bad "[5.12a] $pat [$flags]: refused"; continue; fi
    # shellcheck disable=SC2086
    gk="$(fact req_landmark_maxoff "$pat" $flags)"
    gst="$(stamp "$a" REQ_HANDOFF)"
    [ "$gk" = "$handk" ] && [ "$gst" = "$wantst" ] \
        && ok "[5.12a] $pat [$flags] -> req_landmark_maxoff $gk, REQ_HANDOFF \"$gst\" ($why)" \
        || bad "[5.12a] $pat [$flags]: req_landmark_maxoff $gk, REQ_HANDOFF \"$gst\"; the hand derivation says $handk / \"$wantst\" ($why)"
    s512_presence "$a" "$pat [$flags]"
    s512_n=$((s512_n + 1))
done <<'ROWS'
(?i)cat%-e byte%0%0%the run is the whole match's head
(?i)straße%-e utf8%1%1%(?i)s matches s, S or U+017F (TWO bytes, c5 bf) (r1 C-C11; ci-strasse); [RUN-POS-SET] S2 re-derivation: the run now begins AT (?i)s's last byte, the set {S, s, 0xBF}, so only U+017F's lead 0xC5 precedes it (1; counting U+017F as one byte gives 0)
x{2,5}(?i)cat%-e utf8%3%3%the run is the two x copies every match takes and (?i)cat, after at most three more x bytes (span_arms R1)
.{3}cat%-e utf8%12%12%three characters of up to four bytes
é{2}cat%-e utf8%0%0%the two é copies join the run, which is the whole match's head (span_arms R1)
ab(?:cdef|xyzdef)g%-e utf8%4%4%the wider branch's prefix sets the bound (S466 takes the left branch's width); [RUN-POS-SET] S2 re-derivation: the run is [cz]defg, the branches' aligned c/z joining it, after ab and the wider branch's xy (4; the left branch's width gives 2)
(?:a|bb)?catdog%-e byte%2%2%the WIDER branch bb (S466 takes a's width)
(?:ab|c)(?i)select%-e utf8%3%3%ab (2), then (?i)s (U+017F under utf8, 2 bytes); [RUN-POS-SET] S2 re-derivation: the run begins at (?i)s's last byte {S, s, 0xBF}, so ab and U+017F's lead 0xC5 precede it (3)
(?:\Gab|x)(cat)(?=dog)%-e byte%1%1%\G is zero-width (a \G hybrid with no prefilter-window ceiling); [RUN-POS-SET] S2 re-derivation: the branches' aligned last bytes [bx] join the run, so only ab's a precedes it (1)
(?:\G|x)cat%-e byte%1%1%the attempt route: \G consumes nothing, x one byte
(?:\Gab|x)(cat)dog%-e byte%1%none%the same K, declined: the hybrid's prefilter window is its ceiling ((d'), Q9)
a.*?(?i)select%-e byte%unbounded%none%.*? (S467)
ab.*xyzw%-e byte%unbounded%none%.* (S467)
a.?b%-e byte%2%2%[REQ-HANDOFF-L1] a BYTE landmark b, after a and an optional byte
(?:.{1,3}\.){3}.{1,3}%-e byte%3%3%[REQ-HANDOFF-L1] dotted4's shape: three characters before the first dot (the repeat's FIRST iteration) ([RUN-POS-SET] S2 re-aim from \d{1,3}: a digit class is now a run position, so dotted4 itself hands off on the run [30-39]2e[30-39] at K 2 and no longer reaches the BYTE landmark this row (and S805) is about; `.` keeps the byte)
(?:.{1,4}:){4,7}.{1,4}%-e byte%4%4%[REQ-HANDOFF-L1] ipv6's shape: four characters before the first colon ([RUN-POS-SET] S2 re-aim from [0-9a-f]{1,4}, now a run position: ipv6 itself hands off on the run [30-3961-66]3a[30-3961-66] at K 3)
(?:ab|c):%-e byte%2%2%[REQ-HANDOFF-L1] the colon after the WIDER branch ab (the alternation's maximum width shifts it)
(?:ab:|c:)%-e byte%2%2%[REQ-HANDOFF-L1] a member BOTH branches carry takes the FARTHER bound, ab's colon at 2 not c's at 1 (S806)
(?:ab:y|c:)%-e byte%2%2%[REQ-HANDOFF-L1] S806's witness since the [ALT-NF] folds: `(?:ab:|c:)` factors to `(?:ab|c):` and no longer carries the member through rb_intersect; the unequal tails keep the alternation, both branches carry ':', the FARTHER bound is ab's 2
\w*:%-e byte%unbounded%none%[REQ-HANDOFF-L1] a min-0 UNBOUNDED repeat still shifts the colon (a bounded min-0 repeat is lowered to alternations; S807)
.{1,3}:%-e utf8%12%12%[REQ-HANDOFF-L1] three characters of up to four bytes before the colon
\w+:%-e byte%unbounded%none%[REQ-HANDOFF-L1] the colon after an unbounded run
[a-y]\d{0,150}:%-e byte%151%151%[REQ-HANDOFF-L1] K ADMISSION's witness: the ENTRY hands off at any finite K (the re-entry declines, 5.12m)
(?<=foo)bar(\w)\1%-e byte --engine=vm%-3%-3%span_arms L3 (under --engine=vm, review r65 A): the run foobar[\w] begins in the lookbehind foo, three bytes before every match (the VM attempt loop's row)
(?<=e{10})eeeeeqzx%-e byte --engine=vm%-10%-10%span_arms L3 (under --engine=vm, review r65 A): e{10} is ten bytes before every match, the run e^15 qzx begins there
(?<=éa)bc%-e utf8 --engine=vm%-3%-3%span_arms L3 (D-11; under --engine=vm, review r65 A): the lookbehind's BYTES, é's two (c3 a9) and a's one, not its two characters
(?<=foo)bar(\w)\1%-e byte%0%0%review r65 A's pick rule: a compile that may re-enter a forward scan keeps the consumed run bar[\w] at K 0 (BASE's), not BACK's foobar[\w] at -3
(?<=xyz)a+xyz%-e byte -fno-long-lookaround-dfa%-3%-3%review r65 A's pick rule: the consumed best xyz has no bound (after a+), so BACK's xyza at -3 is kept on the default route; the forward scan declines its re-entry at K < 0 (the start-byte row) and S3405 (the decline removed) refuses this compile at C's internal error
ROWS
[ "$s512_n" -ge 27 ] \
    && ok "[5.12a] the hand pin table's $s512_n rows all compiled" \
    || bad "[5.12a] only $s512_n hand pin rows compiled"

# (d) THE RUN CHOICE: the more informative unbounded run beats the bounded one
wr="$(fact req_whole_run 'ab.*xyzw')"
[ "$wr" = "78797a77" ] \
    && ok "[5.12d] ab.*xyzw: req_whole_run \"$wr\" — the more informative unbounded xyzw, not the bounded ab (the offset is an annotation)" \
    || bad "[5.12d] ab.*xyzw: req_whole_run \"$wr\", expected 78797a77: the run CHOICE moved with its offset (S474)"

# (f) ONE START SITE PER BODY, and (g) THE \G READERS
a="$WORKDIR/s512_f1.c"; emit "$a" 'x{2,5}(?i)cat' -e byte
grep -qx '    size_t scan_position = handoff_position;' "$a" \
    && [ "$(grep -c 'search_from' "$a" | tr -d ' ')" -gt 0 ] \
    && ok "[5.12f] unanchored: the forward scan starts at handoff_position" \
    || bad "[5.12f] unanchored: the forward scan does not start at handoff_position"
a="$WORKDIR/s512_f2.c"; emit "$a" '\bcat\b' -e byte
grep -q 'forward_state = handoff_position ? rx_forward_seed_state\[rx_forward_byte_class\[subject\[handoff_position - 1\]\]\]' "$a" \
    && ! grep -q 'forward_state = search_from ?' "$a" \
    && ok "[5.12f] seeded: the forward seed reads the byte before handoff_position, and nothing seeds from search_from (S468)" \
    || bad "[5.12f] seeded: the forward seed does not read subject[handoff_position - 1], or a second initializer reads search_from (S468)"
a="$WORKDIR/s512_f3.c"; emit "$a" '(?m)^x{2,5}(?i:cat)' -e byte
grep -q '    for (start = handoff_position; start <= start_max; start++) {' "$a" \
    && ok "[5.12f] attempt: the loop's first start is handoff_position" \
    || bad "[5.12f] attempt: the loop does not start at handoff_position"
a="$WORKDIR/s512_f4.c"; emit "$a" 'x{2,5}((?i:cat))' -e byte
[ "$(grep -c 'rx_prefilter(subject, subject_length, handoff_position, window)' "$a")" -eq 1 ] \
    && [ "$(grep -c 'rx_prefilter(subject, subject_length, search_from, window)' "$a")" -eq 0 ] \
    && ok "[5.12f] hybrid: the FIRST prefilter call starts at handoff_position, once; the retries read attempt_position" \
    || bad "[5.12f] hybrid: the first prefilter call does not read handoff_position exactly once"
a="$WORKDIR/s512_g1.c"; emit "$a" '(?:\G|x)cat' -e byte
grep -q '(start == search_from) ?' "$a" && ! grep -q 'start == handoff_position' "$a" \
    && grep -q 'for (start = handoff_position;' "$a" \
    && ok "[5.12g] attempt route with \\G: the dispatch still compares start with search_from" \
    || bad "[5.12g] attempt route with \\G: the \\G dispatch reads the handoff, or the loop does not start there"
a="$WORKDIR/s512_g2.c"; emit "$a" '(?:\Gab|x)(cat)(?=dog)' -e byte
grep -q '_match_anchored(&ctx, run, search_from)' "$a" \
    && [ "$(grep -c 'rx_prefilter(subject, subject_length, handoff_position, window)' "$a")" -eq 1 ] \
    && ok "[5.12g] the \\G hybrid: the VM's \\G reads search_from; only the FIRST prefilter call reads the handoff (S469)" \
    || bad "[5.12g] the \\G hybrid: the VM's \\G anchor moved, or the prefilter's first call does not read the handoff (S469)"

# (h) THE ROUND-UP
# [RUN-POS-SET] S2: the moving branch's K is 1 (was 2), the hand pin of (a)'s
# (?i)straße row: the run now begins at (?i)s's last byte {S, s, 0xBF}.
a="$WORKDIR/s512_h1.c"; emit "$a" '(?i)straße' -e utf8
hb="$(handoff_block "$a")"
printf '%s\n' "$hb" | awk '/> 1\) \{$/ { inb = 1; next } /^ *\} else$/ { inb = 0 }
        /while \(!\(handoff_position >= subject_length \|\| \(subject\[handoff_position\] & 0xC0\) != 0x80\)\) handoff_position\+\+;/ { if (inb) good++; else badw++ }
        /while|for \(/ { loops++ }
        END { exit !(good == 1 && badw == 0 && loops == 1) }' \
    && ! printf '%s\n' "$hb" | grep -qE '[<>]=? *[0-9]+ *&&|steps|_cap' \
    && ok "[5.12h] utf8: one round-up, inside the moving branch, bounded by the subject's end and nothing else (S471, S472)" \
    || bad "[5.12h] utf8: the round-up is missing, outside the moving branch, unbounded by the subject's end, or capped (S471/S472):
$hb"
a="$WORKDIR/s512_h2.c"; emit "$a" '(?i)straße' -e byte
! handoff_block "$a" | grep -q 'while' \
    && ok "[5.12h] byte: no round-up (every position is a character start)" \
    || bad "[5.12h] byte: a round-up under an encoding that restricts no position"

# (i) THE (d') DECLINE, on the witness whose prefilter window IS its ceiling
a="$WORKDIR/s512_i.c"; emit "$a" '(?:\Gab|x)(cat)\w{0,3}dog' -e byte
[ "$(stamp "$a" VM_PRUNE_CEILING)" = "prefilter-window" ] && grep -q '(start == search_from) ?' "$a" \
    && [ "$(stamp "$a" REQ_HANDOFF)" = "none" ] && ! grep -q handoff_position "$a" \
    && ok "[5.12i] (d'): a \\G hybrid with a prefilter-window ceiling keeps the scan at the startpos (S476)" \
    || bad "[5.12i] (d'): the \\G hybrid with a prefilter-window ceiling hands off, or the witness lost its ceiling or its \\G (S476)"

# (j) THE DENY
a="$WORKDIR/s512_j.c"; emit "$a" '(?i)cat' -fno-req-handoff
[ "$(stamp "$a" REQ_HANDOFF)" = "none" ] && ! grep -q handoff_position "$a" \
    && grep -qx '    if (rx_reqrun(subject, subject_length, search_from) >= subject_length) return 0;' "$a" \
    && ok "[5.12j] -fno-req-handoff: \"none\", no handoff_position, the abi-60 gate (S473)" \
    || bad "[5.12j] -fno-req-handoff still hands off (S473)"

# (k) Q10: a count-collapsed prefilter declines
a="$WORKDIR/s512_k.c"; emit "$a" 'x{2,5}((?i:cat))' -fprefilter-collapse
[ "$(stamp "$a" VM_PREFILTER_LANG)" = "count-collapsed" ] && [ "$(stamp "$a" REQ_HANDOFF)" = "none" ] \
    && ok "[5.12k] Q10: a count-collapsed prefilter keeps the scan at the startpos, so the deny never moves a give-up" \
    || bad "[5.12k] Q10: a count-collapsed prefilter hands off (or the witness lost its collapse)"

# (b) (c) (e) THE POPULATION (K35): every pattern of the files the handoff's
# witnesses live in, plus four base files. Floors at 80% of the counts
# measured at the landing (2026-10-05, 154 distinct patterns): 52 movers (26
# with K > 0), 27 unbounded-run artifacts with an emitted run pre-check.
S512_MOV_FLOOR=41; S512_KPOS_FLOOR=20; S512_UNB_FLOOR=21
s512_tot=0; s512_mov=0; s512_kpos=0; s512_unb=0; s512_comp=0
. "$ROOT_DIR/tests/lib/compound_art.sh"
while IFS= read -r pat; do
    [ -n "$pat" ] || continue
    s512_tot=$((s512_tot + 1))
    a="$WORKDIR/s512_p.c"
    emit "$a" "$pat" || continue
    # [COMPOUND] a compound's machine stamps read "compound"; held by
    # run_dfa_stamps.sh's compound bucket, skipped and counted here.
    if is_compound "$a"; then s512_comp=$((s512_comp + 1)); continue; fi
    st="$(stamp "$a" REQ_HANDOFF)"; k="$(fact req_landmark_maxoff "$pat")"
    s512_presence "$a" "$pat"
    if [ "$st" != "none" ]; then
        s512_mov=$((s512_mov + 1)); [ "$st" != "unbounded" ] && [ "$st" -gt 0 ] && s512_kpos=$((s512_kpos + 1))
        { [ "$(stamp "$a" REQ_WHY)" = "emitted" ] && { [ "$(stamp "$a" REQ_RUN)" != "none" ] || [ "$(stamp "$a" REQ_BYTE)" != "none" ]; }; } \
            || bad "[5.12e] $pat: REQ_HANDOFF \"$st\" with REQ_WHY \"$(stamp "$a" REQ_WHY)\" / REQ_RUN \"$(stamp "$a" REQ_RUN)\" / REQ_BYTE \"$(stamp "$a" REQ_BYTE)\" — the two tables disagree"
        # [REQRUN-VM] the VM attempt loop's rows subtract the WHOLE run's K,
        # an unlisted fact never above the landmark's (tuning.md §2.41¶8b).
        if grep -q '^ *attempt_position = handoff_position;$' "$a"; then
            { [ "$st" = "unbounded" ] && [ "$k" = "unbounded" ]; } \
                || { [ "$st" != "unbounded" ] && [ "$k" != "unbounded" ] && [ "$st" -le "$k" ]; } \
                || bad "[5.12b] $pat: attempt-loop REQ_HANDOFF \"$st\" above req_landmark_maxoff $k"
        else
            [ "$k" = "$st" ] || bad "[5.12b] $pat: REQ_HANDOFF \"$st\" but req_landmark_maxoff $k"
        fi
    fi
    if [ "$k" = "unbounded" ] && [ "$(stamp "$a" REQ_WHY)" = "emitted" ]; then
        s512_unb=$((s512_unb + 1))
        # [REQ-PAST-LAST] only the VM attempt loop's unbounded row may hand off
        [ "$st" = "none" ] \
            || { [ "$st" = "unbounded" ] && grep -q '^ *attempt_position = handoff_position;$' "$a"; } \
            || bad "[5.12c] $pat: req_landmark_maxoff unbounded but REQ_HANDOFF \"$st\" (S467)"
    fi
done < <(sed -n 's/^pattern //p' "$ROOT_DIR/tests/litscan/handoff.rxt" \
                                 "$ROOT_DIR/tests/litscan/reqcube.rxt" \
                                 "$ROOT_DIR/tests/litscan/litrun.rxt" \
                                 "$ROOT_DIR/tests/base/literals.rxt" \
                                 "$ROOT_DIR/tests/base/alternation.rxt" \
                                 "$ROOT_DIR/tests/base/anchors.rxt" \
                                 "$ROOT_DIR/tests/base/classes.rxt" 2>/dev/null | LC_ALL=C sort -u)
echo "INFO: [5.12] population $s512_tot patterns: movers $s512_mov (K > 0: $s512_kpos), unbounded with an emitted pre-check $s512_unb; $s512_comp compounds (tests/lib/compound_art.sh: held by run_dfa_stamps.sh)"
[ "$s512_mov" -ge "$S512_MOV_FLOOR" ] && [ "$s512_kpos" -ge "$S512_KPOS_FLOOR" ] \
    && ok "[5.12b] $s512_mov movers ($s512_kpos with K > 0) hold the presence biconditional and the cross-table check (floors $S512_MOV_FLOOR/$S512_KPOS_FLOOR)" \
    || bad "[5.12b] only $s512_mov movers ($s512_kpos with K > 0), floors $S512_MOV_FLOOR/$S512_KPOS_FLOOR — the presence and cross-table checks may be vacuous"
[ "$s512_unb" -ge "$S512_UNB_FLOOR" ] \
    && ok "[5.12c] $s512_unb unbounded-run artifacts with an emitted pre-check, none handed off but the VM attempt loop's unbounded row (floor $S512_UNB_FLOOR)" \
    || bad "[5.12c] only $s512_unb unbounded-run artifacts, floor $S512_UNB_FLOOR — the bounded check may be vacuous (S467)"

# (l)-(q) [REQ-HANDOFF-L1] THE RE-ENTRY (tuning.md §2.41¶8a): the forward
# scan's NEXT row `handoff`, `<PREFIX>_DFA_PREFILTER "handoff"`. Read off the
# EMITTED TEXT against the stamps and hand values, never against the walk.
#   (l) PRESENCE: "handoff" iff the entry keeps `landmark_position`; the
#       restart block re-asks the gate FROM `scan_position` into
#       `landmark_position` (the pre-check site's second use) only where the
#       kept hit is behind, and moves by the stamp's K; over the population
#       with a floor (K35).
#   (m) THE K ADMISSION, around the colon's cut-over under the built-in
#       prior: `[a-y]\d{0,100}:` re-enters, `[a-y]\d{0,150}:` does not (its
#       ENTRY still hands off, 5.12a); Frank's `a.{1,50000}z` keeps its
#       memchr start scan and no handoff at all (a count-collapsed hybrid,
#       Q10). Detects S811 (the admission dropped) and S812 (inverted).
#   (n) THE RESEED: on a seeded machine the reseed sits INSIDE the `> K`
#       branch, the one place the scan moved (S813).
#   (o) THE ROUND-UP: under utf8, inside the `> K` branch, bounded by the
#       subject's end.
#   (p) THE DENY: `-fno-req-handoff` keeps no landmark and the start-byte row.
#   (q) [REQRUN-VM] A VM HYBRID's prefilter body re-enters (tuning.md
#       §2.41¶8a): the prefilter keeps its own landmark from its start.
# reentry_block FILE: the forward scan's restart block, as emitted
reentry_block() {
    awk '/^ *if \(forward_state == [0-9]+ && last_accept_position == \(size_t\)-1\) \{$/ { on = 1; ind = index($0, "if") }
         on { print }
         on && index($0, "}") == ind && $0 ~ /^ *\}$/ { exit }' "$1"
}
# s512_reentry FILE LABEL: (l)'s biconditional and constants on one artifact
s512_reentry() {
    local a="$1" lbl="$2" pf st nd b
    pf="$(stamp "$a" DFA_PREFILTER)"; st="$(stamp "$a" REQ_HANDOFF)"
    # [REQRUN-VM] a VM hybrid's prefilter declares it from its own start
    # (`= search_from`); the VM attempt loop's re-entry keeps it with no
    # DFA_PREFILTER stamp, its retry re-asking from attempt_position.
    nd="$(grep -c -E '^ *size_t landmark_position = (handoff_position|search_from);$' "$a")"
    if [ "$pf" != "handoff" ]; then
        if grep -q '^ *if (landmark_position < attempt_position) {$' "$a"; then
            [ "$(stamp "$a" VM_PREFILTER)" = "none" ] && [ "$nd" -eq 1 ] \
                || bad "[5.12l] $lbl: an attempt-loop re-entry on VM_PREFILTER \"$(stamp "$a" VM_PREFILTER)\" with $nd landmark declarations"
            # [REQ-PAST-LAST] the re-ask's hit must be KEPT (written to
            # landmark_position): a re-ask whose result is dropped answers the
            # same and rescans at every attempt (review r2-reqpast CHK-1, S3074)
            grep -A3 '^ *if (landmark_position < attempt_position) {$' "$a" \
                | grep -qE '^ *landmark_position = ' \
                || bad "[5.12l] $lbl: the attempt-loop re-ask does not keep its hit in landmark_position (quadratic rescans, same answers)"
            return 0
        fi
        [ "$nd" -eq 0 ] && ! grep -q landmark_position "$a" \
            || bad "[5.12l] $lbl: DFA_PREFILTER \"$pf\" but the text keeps landmark_position"
        return 0
    fi
    [ "$nd" -eq 1 ] && [ "$st" != "none" ] \
        || { bad "[5.12l] $lbl: DFA_PREFILTER \"handoff\" with $nd landmark declarations / REQ_HANDOFF \"$st\""; return 0; }
    b="$(reentry_block "$a")"
    # The kit's re-ask forms: the run's own scan, the window's `rx_mf1_lo`, the plain
    # memchr, and ([FLIP-LOSSES] unit 4, kit PC1) the context-checked memchr loop whose
    # cursor `rx_mf1_c` starts at scan_position (re-pinned by lane unit4fix).
    # K >= 0 only: the forward scan's `handoff` row is declined at K < 0
    # (span_arms §14.4 L3's REV 3.3 addendum; review r65 C), so no artifact
    # reaches a K < 0 restart block here; L2 brings its own arm and witness.
    printf '%s\n' "$b" | grep -qx ' *if (landmark_position < scan_position) {' \
        && printf '%s\n' "$b" | grep -qE '(landmark_position = rx_reqrun\(subject, subject_length, scan_position\);|landmark_position = \(\{.*(size_t rx_mf1_lo = scan_position;|size_t rx_mf1_c = scan_position;|rx_mf1_q = subject_length > scan_position \? memchr\(subject \+ scan_position, ))' \
        && printf '%s\n' "$b" | grep -qx " *if (landmark_position - scan_position > $st) {" \
        && { [ "$st" -eq 0 ] || printf '%s\n' "$b" | grep -qx " *scan_position = landmark_position - $st;"; } \
        || bad "[5.12l] $lbl: the restart block does not re-ask the gate from scan_position, or does not move by the stamp's K $st:
$b"
    return 0
}
s512l_n=0; s512l_k=0
while IFS= read -r pat; do
    [ -n "$pat" ] || continue
    a="$WORKDIR/s512_l.c"
    emit "$a" "$pat" || continue
    s512_reentry "$a" "$pat"
    s512l_n=$((s512l_n + 1))
    [ "$(stamp "$a" DFA_PREFILTER)" = "handoff" ] && s512l_k=$((s512l_k + 1))
done < <(sed -n 's/^pattern //p' "$ROOT_DIR/tests/litscan/handoff.rxt" \
                                 "$ROOT_DIR/tests/litscan/reqcube.rxt" \
                                 "$ROOT_DIR/tests/litscan/litrun.rxt" \
                                 "$ROOT_DIR/tests/base/literals.rxt" \
                                 "$ROOT_DIR/tests/base/alternation.rxt" \
                                 "$ROOT_DIR/tests/base/possess_lazy_guard.rxt" \
                                 "$ROOT_DIR/tests/base/review_r2.rxt" \
                                 "$ROOT_DIR/tests/base/classes.rxt" 2>/dev/null | LC_ALL=C sort -u)
# Floor at 80% of the re-entering count measured at the landing (2026-10-11,
# lane rlhbuild: 28 re-entering artifacts).
S512L_FLOOR=22
echo "INFO: [5.12l] population $s512l_n patterns: re-entering $s512l_k"
[ "$s512l_k" -ge "$S512L_FLOOR" ] \
    && ok "[5.12l] $s512l_k re-entering artifacts hold the presence biconditional and re-ask the gate from scan_position (floor $S512L_FLOOR)" \
    || bad "[5.12l] only $s512l_k re-entering artifacts, floor $S512L_FLOOR — the presence check may be vacuous"
for w in 'a.?b' '(?:\d{1,3}\.){3}\d{1,3}' '(?:[0-9a-f]{1,4}:){4,7}[0-9a-f]{1,4}' '\b\d{1,3}\.\d'; do
    a="$WORKDIR/s512_lw.c"; emit "$a" "$w"
    [ "$(stamp "$a" DFA_PREFILTER)" = "handoff" ] \
        && ok "[5.12l] $w re-enters the handoff" \
        || bad "[5.12l] $w: DFA_PREFILTER \"$(stamp "$a" DFA_PREFILTER)\", expected \"handoff\""
    s512_reentry "$a" "$w"
done
# [REQ-PAST-LAST] the unbounded attempt-loop row's re-ask is held by the same
# presence check, and the check must REACH it (review r2-reqpast CHK-1, S3074)
for w in 'a+xyz' '[^@ ]+@x'; do
    a="$WORKDIR/s512_lu.c"; emit "$a" "$w" --engine=vm
    [ "$(stamp "$a" REQ_HANDOFF)" = "unbounded" ] \
        && grep -q '^ *if (landmark_position < attempt_position) {$' "$a" \
        && ok "[5.12l] $w re-asks the unbounded attempt-loop pre-check" \
        || bad "[5.12l] $w: REQ_HANDOFF \"$(stamp "$a" REQ_HANDOFF)\" or no attempt-loop re-ask (S3074)"
    s512_reentry "$a" "$w"
done

# (m) THE K ADMISSION
a="$WORKDIR/s512_m1.c"; emit "$a" '[a-y]\d{0,100}:'
[ "$(stamp "$a" DFA_PREFILTER)" = "handoff" ] && [ "$(stamp "$a" REQ_HANDOFF)" = "101" ] \
    && ok "[5.12m] [a-y]\\d{0,100}: K 101 times the colon's prior rate is below one: re-enters" \
    || bad "[5.12m] [a-y]\\d{0,100}: DFA_PREFILTER \"$(stamp "$a" DFA_PREFILTER)\" / REQ_HANDOFF \"$(stamp "$a" REQ_HANDOFF)\", expected handoff / 101 (S812)"
a="$WORKDIR/s512_m2.c"; emit "$a" '[a-y]\d{0,150}:'
[ "$(stamp "$a" DFA_PREFILTER)" = "byte-class" ] && [ "$(stamp "$a" REQ_HANDOFF)" = "151" ] \
    && ! grep -q landmark_position "$a" \
    && ok "[5.12m] [a-y]\\d{0,150}: K 151 against the colon's expected gap declines the re-entry; the entry still hands off" \
    || bad "[5.12m] [a-y]\\d{0,150}: DFA_PREFILTER \"$(stamp "$a" DFA_PREFILTER)\" / REQ_HANDOFF \"$(stamp "$a" REQ_HANDOFF)\", expected byte-class / 151 and no landmark_position (S811)"
a="$WORKDIR/s512_m3.c"; emit "$a" 'a.{1,50000}z'
[ "$(stamp "$a" DFA_PREFILTER)" = "memchr" ] && [ "$(stamp "$a" REQ_HANDOFF)" = "none" ] \
    && ! grep -q landmark_position "$a" \
    && ok "[5.12m] a.{1,50000}z: no handoff and no re-entry (count-collapsed hybrid); its start scan is the memchr for a" \
    || bad "[5.12m] a.{1,50000}z: DFA_PREFILTER \"$(stamp "$a" DFA_PREFILTER)\" / REQ_HANDOFF \"$(stamp "$a" REQ_HANDOFF)\", expected memchr / none"

# (n) THE RESEED, inside the moving branch only
# [RUN-POS-SET] S2: K is 2 (was 3): the landmark is now the run
# [30-39]2e[30-39], whose first position is the third digit (as (a)'s dotted4).
a="$WORKDIR/s512_n.c"; emit "$a" '\b\d{1,3}\.\d'
reentry_block "$a" | awk '/if \(landmark_position - scan_position > 2\) \{$/ { inb = 1; next }
        inb && /^ *\}$/ { inb = 0 }
        /forward_state = scan_position \? rx_forward_seed_state\[/ { if (inb) good++; else badr++ }
        END { exit !(good == 1 && badr == 0) }' \
    && ok "[5.12n] seeded: the re-entry re-seeds inside the > K branch, the one place the scan moved (S813)" \
    || bad "[5.12n] seeded: the re-entry's reseed is missing or outside the moving branch (S813):
$(reentry_block "$a")"

# (o) THE ROUND-UP
a="$WORKDIR/s512_o.c"; emit "$a" '.{1,3}:' -e utf8
reentry_block "$a" | awk '/if \(landmark_position - scan_position > 12\) \{$/ { inb = 1; next }
        inb && /^ *\}$/ { inb = 0 }
        /while \(!\(scan_position >= subject_length \|\| \(subject\[scan_position\] & 0xC0\) != 0x80\)\) scan_position\+\+;/ { if (inb) good++; else badw++ }
        END { exit !(good == 1 && badw == 0) }' \
    && ok "[5.12o] utf8: the re-entry rounds a moved start up to a character start, inside the > K branch" \
    || bad "[5.12o] utf8: the re-entry's round-up is missing or outside the moving branch:
$(reentry_block "$a")"

# (p) THE DENY
a="$WORKDIR/s512_p.c"; emit "$a" '(?:\d{1,3}\.){3}\d{1,3}' -fno-req-handoff
[ "$(stamp "$a" DFA_PREFILTER)" = "byte-class" ] && ! grep -q landmark_position "$a" \
    && ok "[5.12p] -fno-req-handoff: no re-entry, the start-byte row" \
    || bad "[5.12p] -fno-req-handoff: DFA_PREFILTER \"$(stamp "$a" DFA_PREFILTER)\" or a landmark_position remains"

# (q) [REQRUN-VM] A VM HYBRID re-enters inside its prefilter
a="$WORKDIR/s512_q.c"; emit "$a" '(?>a|ab)c'
[ "$(stamp "$a" ENGINE)" = "vm" ] && [ "$(stamp "$a" REQ_HANDOFF)" = "2" ] \
    && [ "$(stamp "$a" DFA_PREFILTER)" = "handoff" ] \
    && grep -q '^ *size_t landmark_position = search_from;$' "$a" \
    && ok "[5.12q] the VM hybrid hands off at its first prefilter call and re-enters inside the prefilter" \
    || bad "[5.12q] (?>a|ab)c: ENGINE \"$(stamp "$a" ENGINE)\" REQ_HANDOFF \"$(stamp "$a" REQ_HANDOFF)\" DFA_PREFILTER \"$(stamp "$a" DFA_PREFILTER)\": the hybrid does not re-enter, or the witness moved"

# =========================================================================
# SECTION 6 — [K68]: rx_info.flags IS BYTE-IDENTICAL TO BASELINE UNDER EACH
# OF THE THREE BATCH-1 DENY BITS
# =========================================================================
#
# [FLAG-DEMOTE] note: the three denials are now internal keys (test-only
# `--harness=no-<axis>` levers of pcrec-harness, no bit), so the section runs
# the levers; the freed-bit half of the class (a bit with no key is ignored at
# intake) is tests/core/features_opt_check.c's, guarded by sabotage S295.
# K68 (docs/dev/known_issues.md): PCREC_NO_VM_ANCHOR_BOUND/PCREC_NO_END_WINDOW/
# PCREC_NO_REQ_BYTE (bits 28-30) shipped OUTSIDE emit_info_def's
# strategy_denials mask, so each moved five bytes of rx_info.flags on EVERY
# artifact -- including ones the flag cannot act on -- the identical defect
# the -fno-prefilter-collapse comment (src/gen/emit_dfa.c) measured on bit
# 19. No check anywhere in this tree read rx_info.flags as a NUMBER for
# these three bits before this section (confirmed by grep for the pre-fix
# literal values, none found); §§1.2/2.2/3.2 above assert only the STAMP and
# the emitted TEXT, which is why the leak shipped unnoticed by pcrec's own
# suite until pcrec-bench's own reflection-surface re-pin (I-111) found it.
#
# THE WITNESSES ARE CHOSEN SO THE FLAG CANNOT ACT ON MOST OF THEM: K68's own
# repro (router-prefix-order) has neither an anchor nor an end-anchor, so
# PCREC_NO_VM_ANCHOR_BOUND and PCREC_NO_END_WINDOW leaked into its .flags
# even though neither analysis has anything to remove there -- exactly the
# "moves a byte on an artifact it cannot act on" shape the mask exists to
# rule out. The other two witnesses each engage ONE of the three
# mechanisms, so all three bits get at least one witness where the axis
# genuinely fires as well as one where it cannot.
flags_of() { sed -n 's/^ *\.flags = \([0-9]*\)ULL,$/\1/p' "$1"; }
while IFS='%' read -r pat extra why; do
    [ -n "$pat" ] || continue
    base="$WORKDIR/s6_base_$RANDOM$RANDOM.c"
    # shellcheck disable=SC2086  # $extra is a word list on purpose
    if ! emit "$base" "$pat" $extra; then bad "[6] $pat [$extra]: baseline refused"; continue; fi
    fb="$(flags_of "$base")"
    for deny in --harness=no-vm-anchor-bound --harness=no-end-window -fno-req-byte; do
        d="$WORKDIR/s6_deny_$RANDOM$RANDOM.c"
        # shellcheck disable=SC2086
        if ! emit "$d" "$pat" $extra "$deny"; then bad "[6] $pat [$extra $deny]: refused"; continue; fi
        fd="$(flags_of "$d")"
        [ -n "$fb" ] && [ "$fb" = "$fd" ] \
            && ok "[6] $pat [$extra $deny] -> .flags = $fd (== baseline $fb) ($why)" \
            || bad "[6] $pat [$extra $deny]: .flags = ${fd:-<none>}, expected baseline ${fb:-<none>} ($why)"
    done
done <<'ROWS'
/user|/users%%K68's own repro: neither ^ nor $, so vm-anchor-bound and end-window cannot act at all and req-byte fires; all three used to leak
^abc%--engine=vm%engages vm-anchor-bound (a forced-VM ^-anchored program)
abc$%%engages end-window (a finite-width $-anchored pattern)
ROWS

# =========================================================================
# 6b. [FLAGBITS] THE MASK, OVER THE WHOLE AXIS REGISTRY
# =========================================================================
#
# K68 above holds three bits to "rx_info.flags is unmoved by a denial"; bits
# 18 (-fno-size-term) and 21 (-fno-scan-edge) leaked the same way for the
# same reason (a hand-kept OR that forgot them) and no check read them.
# emit_info_def's mask is now DERIVED from src/core/axes.def (masked unless
# named kept), and this arm is its control: EVERY -f spelling the registry
# (`--list-axes`, cli_flag column) carries, compiled on a witness the flag
# cannot act on, must leave .flags at the baseline -- except the spellings
# the contract keeps, which are listed HERE, independently of the emitter's
# own `kept` list, from docs/spec/tuning.md (2.8/2.9/2.44 engine-selecting; 2.23/
# 2.36 contract bits, kept except under `byte`).
#
# The population is counted from the registry, not typed (K35), with a floor,
# and the KEPT set doubles as the positive control: each kept flag must MOVE
# .flags where it is kept, so a comparison that could not see a move reads red
# rather than green.
# [FLAG-DEMOTE] (flag_demote_map.md 6.1) the population is `-f` cells AND the
# demoted axes' `--harness=no-` lever cells (run on pcrec-harness): a
# demotion moves a spelling between the two families, never out of the sweep,
# so the floor counts both (51 = 49 + 2 at C1).
REG_FLAGS="$(pcrec_run "$PCREC" --list-axes 2>/dev/null | grep -v '^#' | awk -F'\t' '$11 != "" {print $11}' \
             | sed 's# / #\n#g; s#|#\n#g' | grep -E '^(-f|--harness=no-)' | LC_ALL=C sort -u)"
n_reg=$(printf '%s\n' "$REG_FLAGS" | grep -c .)
[ "$n_reg" -ge 40 ] \
    && ok "[6b] the registry names $n_reg -f / lever spellings (floor 40)" \
    || bad "[6b] the registry names only $n_reg -f / lever spellings (floor 40) -- the population this arm sweeps has shrunk or its extraction broke"
# kept regardless of encoding / kept only off `byte`
KEPT_ALWAYS=" -fno-splice-calls "   # [FLAG-DEMOTE] R3: the other two engine-selecting denials are internal keys (no bit)
KEPT_NONBYTE=" -fno-startpos-guard -fstartpos-guard=align -futf-check "
# Two witnesses: `abc` (no flag can act on it) and a captured hybrid
# `(a|b)*c(d)` where several can. `-fprefilter` is DO-OR-DIE (it refuses a
# pattern the hybrid cannot serve, tuning.md 2.5), so its refusal on `abc` is
# the documented answer and is skipped there, never read as a pass.
for w in 'abc' '(a|b)*c(d)'; do
for enc in byte utf8; do
    base="$WORKDIR/s6b_base_$enc.c"
    if ! emit "$base" "$w" -e "$enc"; then bad "[6b] $w -e $enc: baseline refused"; continue; fi
    fb="$(flags_of "$base")"
    moved=0; held=0; kept_seen=0
    for f in $REG_FLAGS; do
        d="$WORKDIR/s6b_deny_${enc}_$RANDOM.c"
        # a lever cell runs on pcrec-harness: pcrec_run's lever rule
        emit "$d" "$w" -e "$enc" "$f"
        if [ $? -ne 0 ]; then
            [ "$f" = -fprefilter ] && [ "$w" = abc ] && continue
            bad "[6b] $w -e $enc $f: refused"; continue
        fi
        fd="$(flags_of "$d")"
        want_move=0
        case "$KEPT_ALWAYS" in *" $f "*) want_move=1;; esac
        if [ "$enc" != byte ]; then case "$KEPT_NONBYTE" in *" $f "*) want_move=1;; esac; fi
        if [ "$want_move" = 1 ]; then
            kept_seen=$((kept_seen+1))
            [ -n "$fb" ] && [ "$fd" != "$fb" ] \
                && ok "[6b] $w -e $enc $f: .flags moves ($fb -> $fd), as the kept set says" \
                || bad "[6b] $w -e $enc $f: .flags did NOT move ($fb -> ${fd:-<none>}), but it is a kept bit here -- the positive control reads blind"
        else
            [ -n "$fb" ] && [ "$fd" = "$fb" ] \
                && held=$((held+1)) \
                || { moved=$((moved+1)); bad "[6b] $w -e $enc $f: .flags = ${fd:-<none>}, expected baseline $fb -- an unmasked strategy deny bit ([FLAGBITS]: bits 18/21, K68, bit 19 were this)"; }
        fi
    done
    [ "$moved" -eq 0 ] && ok "[6b] $w -e $enc: $held registry spellings leave .flags at baseline $fb ($kept_seen kept, each moved it)"
done
done

echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" -eq 0 ] || exit 1
exit 0
