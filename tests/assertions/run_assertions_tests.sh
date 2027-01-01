#!/usr/bin/env bash
# tests/assertions/run_assertions_tests.sh — module `assertions`, [M6.2] wave
# A: the checks a `.rxt` file structurally CANNOT make.
#
# Three of them, and each is here because the corpus is blind to it:
#
#  1. THE ORACLE. tests/assertions/verify_pcre2.py re-verifies every cell in
#     this directory against libpcre2, because python3 `re` — the project's
#     base-tier oracle — is measurably WRONG about `\Z` (its `\Z` is PCRE2's
#     `\z`, and it disagrees in the silent direction: no match where PCRE2
#     matches, and a shorter span where PCRE2 reports a longer one). A
#     python-derived `\Z` expectation would encode `\z` and the corpus would
#     go green on a miscompile. SKIPS LOUDLY without libpcre2, PC-3's pattern.
#
#  2. THE CONTROL UNDER tests/reject's TWO-ANSWER PINS. `\b` refuses one way
#     with the module OFF ("requires module 'assertions'") and a DIFFERENT way
#     with it ON ("module 'assertions' is enabled but \b is not implemented
#     yet"), because the first sentence becomes a lie the moment the module is
#     enabled. Those two sentences are pinned in tests/reject/ — its `==
#     assertions ==` section, both gate states adjacent — because that is the
#     house home for a refusal's text. What CANNOT live there is the control
#     that stops the second row being vacuous: the three constructs this wave
#     actually builds must COMPILE with the gate open, or "not implemented
#     yet" is merely the module being empty.
#
#  3. THE D47.5 EXEMPTION ACTUALLY FIRING. A possessified quantifier and a
#     backtracking one match identically BY CONSTRUCTION — that is the claim —
#     so tests/assertions/gate.rxt stays green whichever way the analysis
#     went. The artifact's own `<PREFIX>_VM_STRATS` stamp is what can see it,
#     and it is checked here in BOTH directions: `\z`/`\Z`/`$` in the follow
#     must possessify, `\A`/`^` in the follow must NOT. Without the second
#     half this would be a check with no failing direction.
#
# Usage: bash tests/assertions/run_assertions_tests.sh
# Env: PCREC (default <root>/build/pcrec), KEEP=1

set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
. "$ROOT_DIR/tests/lib/resolve_pcre2.sh"   # [ORACLE-LINK] D98: exports PCREC_PCRE2_PATH for the python ctypes oracle this script invokes
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
. "${ROOT_DIR}/tests/lib/gen_timeout.sh"  # [K37] pcrec_run
KEEP="${KEEP:-0}"

WORKDIR="$(mktemp -d "$TMPDIR/tmp.XXXXXXXXXX")"
cleanup() {
    if [ "$KEEP" = "1" ]; then echo "assertions: KEEP=1, temp dir: $WORKDIR" >&2
    else rm -rf "$WORKDIR"; fi
}
trap cleanup EXIT

pass=0; fail=0
ok()  { echo "PASS: $1"; pass=$((pass + 1)); }
bad() { echo "FAIL: $1" >&2; fail=$((fail + 1)); }

# ---------------------------------------------------------------------------
# 1. THE LIBPCRE2 ORACLE OVER THIS DIRECTORY'S CORPUS
# ---------------------------------------------------------------------------
echo "== [M6.2] libpcre2 re-verification of tests/assertions/ =="
if python3 "$SCRIPT_DIR/verify_pcre2.py" > "$WORKDIR/oracle.log" 2>&1; then
    if grep -q "SKIP" "$WORKDIR/oracle.log"; then
        echo "SKIP: $(grep SKIP "$WORKDIR/oracle.log")"
        ok "libpcre2 oracle: skipped loudly (libpcre2-8 absent), not silently"
    else
        tail -3 "$WORKDIR/oracle.log"
        ok "libpcre2 oracle: every cell in tests/assertions/ agrees with libpcre2 (the \\Z expectations python cannot verify)"
    fi
else
    cat "$WORKDIR/oracle.log" >&2
    bad "libpcre2 oracle: tests/assertions/ cells disagree with libpcre2"
fi

# ---------------------------------------------------------------------------
# 1a. THE ENDS OF THE `^` WALKER (walker_ends.rxt) IN ITS OTHER TEXTS: one kit
#     matcher serves equal intervals only at --tune=-2, where the tables go; the
#     groups of its last block are found by the walk of their own only where the
#     DFA is asked for. The plain run is the corpus run's.
# ---------------------------------------------------------------------------
echo
echo "== the ends of the \`^\` walker under --tune=-2 and --engine=dfa =="
for we_flag in --tune=-2 --engine=dfa; do
    PCREC="$PCREC" RXTFLAGS="$we_flag" SKIP_ORACLE=1 bash "$ROOT_DIR/tests/harness/run.sh" "$SCRIPT_DIR/walker_ends.rxt" > "$WORKDIR/ends.log" 2>&1
    we_rc=$?
    we_n="$(grep -m1 '^cases passed:' "$WORKDIR/ends.log" | grep -oE '[0-9]+')"
    if [ "$we_rc" = 0 ] && [ "${we_n:-0}" -ge 3000 ]; then ok "walker_ends.rxt under $we_flag: $we_n cases"
    else tail -15 "$WORKDIR/ends.log" >&2; bad "walker_ends.rxt under $we_flag: exit $we_rc, ${we_n:-no} cases passed (floor 3000)"; fi
done

# 1a'. One start is no loop (emit_attempt): with one, gcc unrolls it and this
#     compile takes over a minute instead of half a second (sabotage S6100).
if ! pcrec_run "$PCREC" -p rx --features all --engine=dfa -o "$WORKDIR/one.c" --pattern '^(?:[a-f]\d){500}$' 2> "$WORKDIR/one.log"; then
    bad "one start: pcrec refused the pattern: $(head -2 "$WORKDIR/one.log")"
elif "$TIMEOUT_BIN" 30 ${CC:-gcc} -O2 -std=gnu11 -c -o "$WORKDIR/one.o" "$WORKDIR/one.c" 2> "$WORKDIR/one.log"; then
    ok "the walker of one start compiles in time at -O2: 500 rounds"
else
    bad "one start: exit $? (124: over 30 s; half a second is usual) from ${CC:-gcc} -O2: $(head -2 "$WORKDIR/one.log")"
fi

# ---------------------------------------------------------------------------
# 1b. [DD-11.5] CK-8: THE A_CTX TRUTH TABLE AGAINST LIBPCRE2
#     (ctxfn_table_check.py; docs/design/kit_notes/ctx_span.md §6). Every row of
#     src/core/ctxfn.def, its nine cells derived from libpcre2 through the
#     row's canonical lookaround spelling (and its native ones where it has
#     them: \b, \B, (?m)^, (?m)$, \A, ^, \z) over the {a,-,\n} family; every row must
#     reach all nine cells. [DD-11.5] P2e: each row's written CLASS (the
#     column the analyses switch on) must be the class libpcre2's observed
#     cells imply, and each class must have a row. FAILING DIRECTION: one
#     flipped cell (SP-8, sabotage S1158) is reported by row and cell; a pin
#     written CONTEXT (S1186, by-hand on a planted copy) by row and class.
# ---------------------------------------------------------------------------
echo
echo "== [DD-11.5] CK-8 the context truth table against libpcre2 =="
if ck8_out="$(python3 "$SCRIPT_DIR/ctxfn_table_check.py" 2>&1)"; then
    case "$ck8_out" in
        SKIP*) echo "$ck8_out"; ok "CK-8: skipped loudly (libpcre2-8 absent), not silently" ;;
        *)     ok "CK-8: ${ck8_out##*$'\n'}" ;;
    esac
else
    echo "$ck8_out" >&2
    bad "CK-8: src/core/ctxfn.def disagrees with libpcre2"
fi

# ---------------------------------------------------------------------------
# 1c. [DD-11.5] R1: THE ABSENT INDEX IS GATED ON THE ROW (ctx_span.md §4.2.3,
#     CK-5's witness). A four-cell row (`\b`) must read the next byte's bit
#     under EVERY atom of the `pos == n` view, never "absent": then the end
#     view's closure equals the eol view's and no `_forward_end_view` table is
#     emitted. Witness `(?:\w*?)*\b` under -e utf8 (the K50 gate makes the
#     view live); an ungated absent read interns an end view there (sabotage
#     S341, re-aimed). CONTROL: `(?:\w*?)*(?m)$`, whose MLINE_EOL row DOES
#     read absent next, must emit one, or the witness proves nothing. Then
#     A8: a `(?m)` anchor raises no lookbehind length (VALID_LB).
# ---------------------------------------------------------------------------
echo
echo "== [DD-11.5] R1 the absent index is gated on the row =="
r1_views() {   # r1_views PATTERN -> count of forward end-view tables
    if pcrec_run "$PCREC" --features all -e utf8 -p rx -o "$WORKDIR/r1.c" --pattern "$1" \
            >/dev/null 2>"$WORKDIR/r1.err"; then
        grep -c '_forward_end_view\[' "$WORKDIR/r1.c"
    else echo "ERR"; fi
}
r1w="$(r1_views '(?:\w*?)*\b')"
r1c="$(r1_views '(?:\w*?)*(?m)$')"
if [ "$r1w" = "0" ] && [ "$r1c" != "0" ] && [ "$r1c" != "ERR" ]; then
    ok "R1: a four-cell row interns no end view under utf8 ($r1w); the absent-reading control does ($r1c)"
else
    bad "R1: witness (?:\\w*?)*\\b emits $r1w forward end view(s), control (?:\\w*?)*(?m)\$ emits $r1c -- want 0 and >0 (a copied row read an absent side, or the control stopped reaching the view)"
fi

# A8 (ctx_span.md §4.2.5): a `(?m)` anchor raises NO lookbehind length --
# libpcre2 reports 0 for `(?m)^a` -- where `\b` raises 1 (it reads the
# previous character). Read off `<PREFIX>_VALID_LB` under -e utf8 (sabotage
# S1155: the builder copies `\b`'s raise).
a8_lb() {
    if pcrec_run "$PCREC" --features all -e utf8 -p rx -o "$WORKDIR/a8.c" --pattern "$1" \
            >/dev/null 2>"$WORKDIR/a8.err"; then
        sed -n 's/^#define rx_VALID_LB \([0-9]*\)$/\1/p' "$WORKDIR/a8.c"
    else echo "ERR"; fi
}
a8m="$(a8_lb '(?m)^a')"; a8b="$(a8_lb '\ba')"
if [ "$a8m" = "0" ] && [ "$a8b" = "1" ]; then
    ok "A8: (?m)^a stamps VALID_LB 0 (libpcre2's maximum lookbehind); the \\b control stamps 1"
else
    bad "A8: (?m)^a stamps VALID_LB '$a8m', \\ba stamps '$a8b' -- want 0 and 1 (the (?m) builder raised a lookbehind length, or the stamp moved)"
fi

# ---------------------------------------------------------------------------
# 1d. [DD-11.5] P2d: A ROW THAT READS NO SET ADDS NO SET. `\z` lowers to the
#     context row SUBJECT_END, which reads only an absent side; the class
#     axis must not collect its (empty) set (src/ir/dfa.c's `cr_ctx_reads`),
#     or the machine counts as carrying a word context, the D11 views flag
#     turns on and the candidate scan changes form. Witnesses `a(?:\z|)` and
#     `(?:\z)?a` (no other context set; DFA-routed) must stamp the same
#     RX_DFA_PREFILTER as their `\z`-free twin `a`, at byte and -e utf8.
#     All compile with `--memfn=no-window-search`: since D172 S3 these
#     fixed-width patterns are `cover` (prefilter "none") by default, and the
#     equality passed vacuously (S1171 read UNDETECTED, full suite cb32eda28).
#     The twin's stamp must also not be "none" (the vacuity guard).
#     FAILING DIRECTION: sabotage S1171 (the membership clause dropped) makes
#     both witnesses `memchr-bounded`. No corpus pattern reaches this: the
#     2026-10-20 probe moved 0 of 4,636 under the same plant.
# ---------------------------------------------------------------------------
echo
echo "== [DD-11.5] P2d a context row that reads no set adds none =="
p2d_pf() {   # p2d_pf ENC PATTERN -> its RX_DFA_PREFILTER stamp value
    if pcrec_run "$PCREC" --features all -e "$1" --memfn=no-window-search -p rx -o "$WORKDIR/p2d.c" --pattern "$2" \
            >/dev/null 2>"$WORKDIR/p2d.err"; then
        sed -n 's/^#define RX_DFA_PREFILTER "\(.*\)"$/\1/p' "$WORKDIR/p2d.c"
    else echo "ERR"; fi
}
for enc in byte utf8; do
    twin="$(p2d_pf "$enc" 'a')"
    for w in 'a(?:\z|)' '(?:\z)?a'; do
        got="$(p2d_pf "$enc" "$w")"
        if [ -n "$twin" ] && [ "$twin" != "ERR" ] && [ "$twin" != none ] && [ "$got" = "$twin" ]; then
            ok "P2d [$enc]: $w stamps RX_DFA_PREFILTER '$got', as its \\z-free twin a does"
        else
            bad "P2d [$enc]: $w stamps RX_DFA_PREFILTER '$got', its twin a '$twin' -- want equal, non-empty and not 'none' (a 'none' twin is the cover route: the check has lost its reach; an absent-only row put a set on the class axis, or the end view now changes the scan form: read the two artifacts)"
        fi
    done
done

# ---------------------------------------------------------------------------
# 2. THE CONTROL UNDER tests/reject's TWO-ANSWER PINS
# ---------------------------------------------------------------------------
echo
echo "== [M6.2] §9.2 the module's built constructs COMPILE, unbuilt ones refuse =="

# refuses <features-or-'bare'> <pattern> <expected substring>
refuses() {
    local feats="$1" pat="$2" want="$3" out rc
    rm -f "$WORKDIR/out.c" "$WORKDIR/out.h"
    if [ "$feats" = bare ]; then
        out="$(pcrec_run "$PCREC" -p rx -o "$WORKDIR/out.c" --pattern "$pat" 2>&1 >/dev/null)"; rc=$?
    else
        out="$(pcrec_run "$PCREC" --features "$feats" -p rx -o "$WORKDIR/out.c" --pattern "$pat" 2>&1 >/dev/null)"; rc=$?
    fi
    if [ "$rc" -ne 1 ]; then
        bad "[$feats] '$pat': exit $rc, not a clean exit-1 rejection (got: $out)"
        return
    fi
    case "$out" in
        *"$want"*) ;;
        *) bad "[$feats] '$pat': wrong diagnostic. want substring: $want ; got: $out"
           return ;;
    esac
    if [ -f "$WORKDIR/out.c" ] || [ -f "$WORKDIR/out.h" ]; then
        bad "[$feats] '$pat': rejected but still wrote an output file"
        return
    fi
    ok "[$feats] '$pat' -> $want"
}

# THE DIAGNOSTIC TEXT ITSELF IS PINNED IN tests/reject/, not here — that is
# the house home for "which module does a refusal name", it already carries
# both gate states for these constructs side by side, and a second copy of the
# same strings is the two-homes shape the construct registry exists to
# prevent.
#
# WHAT LIVES HERE IS THE CONTROL THOSE ROWS CANNOT BE WITHOUT: the three
# constructs wave A DOES build must COMPILE with the gate open. Without this,
# every "not implemented yet" row over there would still pass on a build where
# the module produces nothing at all — the row would be measuring the module's
# absence and reporting it as the module's partial presence.
#
# [M6.2 wave B] `\b` and `\B` JOIN THIS LIST as they LEAVE tests/reject's
# enabled-but-unbuilt list, and the two edits are one move: the day a
# construct is built, the row asserting it is NOT built has to become the row
# asserting it IS. A wave that only deleted the first half would shrink the
# reject table with nothing taking over what that row was saying. Both a
# LEADING and a TRAILING spelling of each, because the two reach different
# machinery (the forward seed and the reverse one, assertions_design.md §3.8)
# and a control that only ever compiled the leading form would not notice the
# reverse half failing to build at all.
#
# [M6.2 wave C] `(?m)` JOINS on the same move, and it needs `modifiers` as
# well as `assertions` — the letter is produced by module `modifiers`' option
# run and ATTRIBUTED to `assertions`, so a control naming only one of them
# would not compile for a reason that has nothing to do with the wave. Four
# spellings, because they take four different paths: the bare run `(?m)`, the
# scoping form `(?m:...)`, the unset `(?-m)` (which was accepted before this
# wave and must stay accepted), and a `(?m)^` — the one that ROUTES to
# ENG_ATTEMPT, where a build failure would otherwise show up only as a slow
# pattern.
#
# [M6.2 wave D] `\G` JOINS on the same move, and its two spellings are chosen
# for a reason its siblings' were not. `\Gx` is the FULLY-ANCHORED shape,
# where `start_max` becomes the third string `startpos`; `\Gx|y` is the
# PARTIAL one, where `start_max` stays `n` and the start dispatch goes
# three-way. Those are DIFFERENT emitted shapes out of the same wave, and a
# control that only ever compiled the anchored form would not notice the
# three-way dispatch failing to build. (A mid-pattern `a\Gb` is deliberately
# NOT here: it is a K28 spelling — see tests/assertions/gpos.rxt's own header
# — and this loop's `-o` write is not the thing K28 breaks, but a control that
# quietly depended on an open known issue would go red the day K28 is fixed
# for reasons unrelated to `\G`.)
#
# [M6.2 wave E] `\K` JOINS AND CLOSES THE LIST — every one of the module's
# eight constructs is now on it, and tests/reject's whole `reject_gated
# assertions` paragraph retired in the same change. Three spellings, chosen
# for what each reaches rather than for coverage: `a\Kb` is the ordinary
# shape; `a\Kb|c` is the one where the `\K` sits on ONE BRANCH, so the
# trailed write has to survive an alternation whose other branch never
# performs it; and `(?:a\K)*b` puts it inside a quantifier, which is the only
# spelling where the write is performed MORE THAN ONCE per attempt and the
# capacity analysis has to have counted a trail entry per iteration
# (src/gen/emit_vm.c's vm_cost A_KRESET arm). A control that only compiled
# `a\Kb` would not notice the third failing to BUILD — it would fail at
# runtime as PCREC_ERR_FRAMES, which no compile-only control can see.
for p in '\Aa' 'a\z' 'a\Z' '\ba' 'a\b' '\Ba' 'x\Bx' '\Gx' '\Gx|y' \
         'a\Kb' 'a\Kb|c' '(?:a\K)*b'; do
    rm -f "$WORKDIR/out.c" "$WORKDIR/out.h"
    if pcrec_run "$PCREC" --features assertions,match-start-reset -p rx -o "$WORKDIR/out.c" --pattern "$p" 2>"$WORKDIR/e.txt"; then
        ok "[assertions] '$p' COMPILES — the module's built constructs are BUILT, so tests/reject's 'is not implemented yet' rows are about the unbuilt ones rather than about an empty module"
    else
        bad "[assertions] '$p' should compile with the module enabled: $(cat "$WORKDIR/e.txt")"
    fi
done
for p in '(?m)a$' '(?m:a$)' '(?-m)a$' '(?m)^a'; do
    rm -f "$WORKDIR/out.c" "$WORKDIR/out.h"
    if pcrec_run "$PCREC" --features assertions,modifiers -p rx -o "$WORKDIR/out.c" --pattern "$p" 2>"$WORKDIR/e.txt"; then
        ok "[assertions] '$p' COMPILES — wave C's letter is BUILT, which is what takes over from the two 'inline option m is not implemented yet' rows tests/reject just retired"
    else
        bad "[assertions] '$p' should compile with assertions+modifiers enabled: $(cat "$WORKDIR/e.txt")"
    fi
done
# ...and the same ones must still REFUSE with the gate closed, which is what
# makes the line above a statement about the gate rather than about the build.
for p in '\Aa' 'a\z' 'a\Z' '\ba' 'a\b' '\Ba' 'x\Bx' '\Gx' '\Gx|y'; do
    refuses bare "$p" "requires module 'assertions'"
done
# [FEAT-FAMILIES] `\K` is module `match-start-reset` since 2026-11-10: it is
# refused by THAT name bare, and `assertions` alone does not grant it.
for p in 'a\Kb' 'a\Kb|c' '(?:a\K)*b'; do
    refuses bare "$p" "requires module 'match-start-reset'"
    refuses assertions "$p" "requires module 'match-start-reset'"
done
# `(?m)`'s gate-closed twin is `modifiers` WITHOUT `assertions`: bare would
# refuse for the wrong module (`modifiers` is in std1, `assertions` is not),
# so the refusal that proves the ATTRIBUTION is the one taken with the option
# run's own module already on. `(?-m)` is deliberately not here — it is
# accepted with no module at all, which is the claim beside it.
for p in '(?m)a$' '(?m:a$)' '(?m)^a'; do
    refuses modifiers "$p" "inline option 'm' (multiline) requires module 'assertions'"
done

# ---------------------------------------------------------------------------
# 2b. [M6.2 wave D] THE BARE-ANCHOR RULE'S `--no-captures` HALF
# ---------------------------------------------------------------------------
# PCRE2 refuses a quantified BARE zero-width assertion (`\b*` is error 109)
# and accepts a quantified GROUP around one (`(\b)*` compiles to (0,0)).
# pcrec drove that from FOUR hand copies of one node-kind set and wave B added
# `\b`/`\B` to two of them; wave D made it ONE predicate
# (`pcrec_is_bare_anchor`, src/parse/parse.c) with four readers.
#
# **THIS BLOCK EXISTS FOR THE HALF NO `.rxt` FILE CAN REACH.**
# tests/assertions/gpos.rxt section 8 carries the `(?i:...)` spellings, which
# are over-rejected on the DEFAULT path and are that fix's failing direction.
# mod_named_groups.c's stale copy is reachable only under `--no-captures`, and
# the reason is worth knowing rather than working around: a named group wraps
# its body in `A_CAP`, an `A_CAP` is not a bare anchor, so at default captures
# the quantifier lands on the wrapper and the stale copy never decides
# anything. MEASURED on a pre-fix build: `(?<n>\b)*` COMPILES at default
# captures and REFUSES under `--no-captures`. The `.rxt` format has no way to
# pass that flag (`flags` maps `i` and nothing else), so the assertion lives
# here.
#
# The `\A` row is the CONTROL: it was accepted before this wave under BOTH
# capture modes, so a "fix" that widened the wrong way moves it.
for p in '(?<n>\b)*' '(?<n>\B)*' '(?<n>\G)*' '(?<n>\K)*' '(?<n>\A)*'; do
    rm -f "$WORKDIR/out.c" "$WORKDIR/out.h"
    if pcrec_run "$PCREC" --features assertions,match-start-reset,named-groups --no-captures -p rx \
                -o "$WORKDIR/out.c" --pattern "$p" 2>"$WORKDIR/e.txt"; then
        ok "[assertions] '$p' COMPILES under --no-captures — the bare-anchor rule has ONE home, and this is the only path that reaches mod_named_groups.c's former copy of it"
    else
        bad "[assertions] '$p' should compile under --no-captures (libpcre2 gives (0,0)): $(cat "$WORKDIR/e.txt")"
    fi
done

# ---------------------------------------------------------------------------
# 3. THE D47.5 EXEMPTION, THROUGH THE ARTIFACT'S OWN STAMP
# ---------------------------------------------------------------------------
echo
echo "== [M6.2] §8 the \$-follow exemption, in both directions =="

# PCREC_VM_STRAT_POSSESSIVE is 0x1 and PCREC_VM_STRAT_BACKTRACKING is 0x2
# (src/gen/NOTES.md, the shared PCREC_RX_ABI_H block since [ABI-NS]). The
# patterns are capture-bearing so they route to the VM, which is the only
# engine that stamps this.
strats() { pcrec_run "$PCREC" --features assertions -p rx -o - --pattern "$1" 2>/dev/null \
             | sed -n 's/^#define RX_VM_STRATS \(0x[0-9a-f]*\)u$/\1/p' | head -1; }

want_strat() { # want_strat <pattern> <expected> <why>
    local got; got="$(strats "$1")"
    if [ "$got" = "$2" ]; then
        ok "STRATS '$1' = $2 — $3"
    else
        bad "STRATS '$1' = '${got:-<none>}', want $2 — $3"
    fi
}

want_strat '(x)a{0,4}\z' 0x1 "\\z in the follow is exempt: its satisfying set is the singleton {n}, so no retreat can reach it"
want_strat '(x)a{0,4}\Z' 0x1 "\\Z is A_EOL, the same node \$ builds, so it takes the same exemption"
want_strat '(x)a{0,4}$'  0x1 "the shipped non-multiline \$ exemption, unmoved by the parse-time refactor"
# [NEVERMATCH] (lane nmfix): `(x)a{0,4}\A`/`^`/`\G` can never match (x consumed, so offset 0 / startpos
# is behind it) and now compile to the DFA empty artifact, which stamps no STRATS; the `(x)?` form can
# match, stays capture-bearing on the VM and reads the same declining verdict.
want_strat '(x)?a{0,4}\A' 0x2 "the FAILING DIRECTION: \\A is DOWNWARD-closed (a retreat CAN reach offset 0), so the analysis must decline"
want_strat '(x)?a{0,4}^'  0x2 "the same, spelled ^ — \\A and ^ are one node and must answer alike"
# [M6.2 wave B] `\b`/`\B` MUST DECLINE, and this is the wave's own row in this
# check rather than an inherited one. The exemption above rests on UPWARD
# CLOSURE: if `$` fails at a quantifier's maximal exit it fails at every
# smaller retreat position too, so the retreat cannot rescue a match. A word
# boundary is closed in NEITHER direction — its truth is a property of the two
# bytes around the position, not of the position's rank — so it belongs with
# `^`, which widens and declines.
#
# The witness, in one direction: `\w{0,4}\b` on "abcd" is a boundary at the
# maximal exit 4 (end of subject) and NOT one at the retreat position 3, so
# `\b` holding at the top says nothing about the retreat. `\B` inverts it.
# A wave that let `\b` inherit `$`'s arm would possessify a quantifier whose
# retreat is the only route to the match, which is D47.5's own failure mode
# one construct over.
want_strat '(x)a{0,4}\b' 0x2 "\\b is closed in NEITHER direction (\\w{0,4}\\b on \"abcd\" is a boundary at the maximal exit and not at the retreat), so the analysis must decline"
want_strat '(x)a{0,4}\B' 0x2 "\\B is \\b's complement and equally unclosed — a construct must not inherit \$'s exemption merely by being an assertion"
# [M6.2 wave D] `\G` MUST DECLINE TOO, and it takes `\A`'s arm rather than
# `\b`'s — a third reason for the same verdict, which is why it gets its own
# row instead of riding one of the two above. `\b` is closed in NEITHER
# direction; `\G` is closed DOWNWARD, exactly like `\A`: it holds at the one
# position `startpos`, and every retreat moves TOWARD that position rather
# than away from it. The witness is `a{0,4}\G` at startpos 0 on "aaaa" —
# the maximal exit is 4 where `\G` is false, and the retreat to 0 is the only
# route to the correct (0,0). Possessified, that pattern answers NO MATCH at
# every start.
want_strat '(x)?a{0,4}\G' 0x2 "\\G is DOWNWARD-closed like \\A — every retreat moves TOWARD startpos, so a retreat CAN reach a position satisfying it and the analysis must decline"

# ---------------------------------------------------------------------------
# 4. [M6.2 wave B] THE COMPOSED STATE BUDGET REFUSES CLEANLY
# ---------------------------------------------------------------------------
#
# assertions_design.md §3.5.1 forecasts that `\b` MOVES the state budget and
# that some patterns compiling today will refuse with it — a CAPABILITY
# regression, accepted, and §3.5.1's own qualification 2 says so. What is not
# accepted is a MISCOMPILE at the boundary, and the difference between the two
# is entirely in what the compiler does when it runs out of states.
#
# The standing check is therefore not "the boundary is at N" (a number that
# moves with every legitimate change to the construction, and a pin someone
# would edit rather than think about). It is the property that survives:
# **on both engines, a word-context pattern past the cap refuses with the
# states-cap diagnostic and writes no output file.** The located boundary
# itself is a MEASUREMENT and lives in
# docs/design/assertions_measurements/out/wordctx_budget.txt, taken by
# probes/probe_wordctx_budget.py against both caps.
echo
echo "== [M6.2 wave B] the composed state budget refuses, never miscompiles =="

# [SEL-1] (2026-08-28) EXTRA FLAGS, for the same reason
# tests/resource/run_resource_tests.sh's name_check and
# tests/codegen/run_trie_identity.sh's check_control both needed them. Under
# `--engine=auto`, this family's DFA-cap overflow is now a SELECTION OUTCOME
# (fall back to the VM, docs/spec/tuning.md §2.11) rather than a refusal, so
# plain auto no longer reaches the states-cap diagnostic this check exists to
# name. `--engine=dfa` restores it (do-or-die, unaffected by the fallback) and
# `--no-captures` has to ride with it: both witness patterns carry a live
# `((a)|ab)` capturing group, so `--engine=dfa` alone hits the earlier,
# unrelated "requires captures" refusal first (measured; since [ENG-TDFA] T2 it
# builds a second machine for the groups, with limits of its own) — the identical
# combination `run_resource_tests.sh`'s state-cap cell and
# `run_trie_identity.sh`'s controls both needed, for the identical reason.
refuses_at_cap() { # refuses_at_cap <pattern> <why>
    rm -f "$WORKDIR/out.c" "$WORKDIR/out.h"
    local err
    if err="$(pcrec_run "$PCREC" --features assertions -p rx --no-captures --engine=dfa -o "$WORKDIR/out.c" --pattern "$1" 2>&1)"; then
        bad "[budget] '$1' COMPILED — expected the states-cap refusal ($2)"
        return
    fi
    if [ -f "$WORKDIR/out.c" ] || [ -f "$WORKDIR/out.h" ]; then
        bad "[budget] '$1' refused but still wrote an output file"
        return
    fi
    case "$err" in
        *"too complex for the DFA engine"*)
            ok "[budget] '$1' refuses with the states-cap diagnostic and writes nothing — $2" ;;
        *)  bad "[budget] '$1' refused with something OTHER than the states cap, which is the failure this check exists to tell apart: $err" ;;
    esac
}

# [SEL-1] THE AUTO-SIDE TWIN: plain `auto` (no `--engine=dfa`) on the SAME
# witness must COMPILE, name the cap in RX_ENGINE_WHY, and do so within the
# cost bound docs/spec/tuning.md §2.11 states (at most one refused DFA build
# dearer than asking for --engine=vm directly — the failed build here IS the
# same construction refuses_at_cap's --engine=dfa probe just measured, so the
# wall time is the cost bound made concrete rather than a separate claim).
# `--no-captures` for the identical reason as above: it is what makes
# RX_ENGINE_WHY read the cap's own text instead of "capture group ..." (both
# are true reasons the pattern is VM-selected; captures wins first-wins on
# the SAME artifact that also drops no prefilter needed here, since
# --no-captures already routes straight to the DFA build rather than through
# a prefilter attempt).
auto_fallback_at_cap() { # auto_fallback_at_cap <pattern> <why>
    rm -f "$WORKDIR/auto.c"
    local t0 t1 ms out
    t0=$(date +%s%N)
    out="$(pcrec_run "$PCREC" --features assertions -p rx --no-captures -o "$WORKDIR/auto.c" --pattern "$1" 2>&1)"
    local rc=$?
    t1=$(date +%s%N)
    ms=$(( (t1 - t0) / 1000000 ))
    if [ "$rc" -ne 0 ]; then
        bad "[budget] [SEL-1] '$1' under plain auto should COMPILE (the fallback), got rc $rc in ${ms}ms: $out"
        return
    fi
    if ! grep -q '^#define RX_ENGINE "vm"$' "$WORKDIR/auto.c"; then
        bad "[budget] [SEL-1] '$1' compiled under auto but did not stamp RX_ENGINE \"vm\""
        return
    fi
    local why
    why="$(sed -n 's/^#define RX_ENGINE_WHY "\(.*\)"$/\1/p' "$WORKDIR/auto.c")"
    case "$why" in
        "dfa overflowed:"*)
            ok "[budget] [SEL-1] '$1' under auto falls back instead of refusing in ${ms}ms (the cost bound: at most one refused build dearer than --engine=vm) — RX_ENGINE_WHY \"$why\", $2" ;;
        *)
            bad "[budget] [SEL-1] '$1' compiled under auto but RX_ENGINE_WHY (\"$why\") does not name a dfa overflow" ;;
    esac
}

# ENG_UNANCH, cap PCREC_MAX_DFA_STATES_TABLE (32,000). The bare form of this
# family is §3.5.1's own worst-state-count shape.
refuses_at_cap '\b((a)|ab){20000}c\b' \
    "ENG_UNANCH past PCREC_MAX_DFA_STATES_TABLE"
auto_fallback_at_cap '\b((a)|ab){20000}c\b' \
    "ENG_UNANCH past PCREC_MAX_DFA_STATES_TABLE"
# ENG_ATTEMPT, cap PCREC_MAX_DFA_STATES_GOTO (10,000) — 3.2x TIGHTER, and
# §3.4.1's disclosure is that the design's whole corpus measurement was taken
# on the engine `^` patterns do NOT use. A wave that checked only the roomier
# cap would be repeating that gap.
refuses_at_cap '^\b((a)|ab){20000}c\b' \
    "ENG_ATTEMPT past PCREC_MAX_DFA_STATES_GOTO, the 3.2x tighter cap §3.4.1 says the corpus never measured"
auto_fallback_at_cap '^\b((a)|ab){20000}c\b' \
    "ENG_ATTEMPT past PCREC_MAX_DFA_STATES_GOTO, the 3.2x tighter cap §3.4.1 says the corpus never measured"
# THE CONTROL, and without it the two rows above would pass on a compiler that
# refused everything: the same family one order of magnitude smaller must
# COMPILE, with the word context live.
for p in '\b((a)|ab){40}c\b' '^\b((a)|ab){40}c\b'; do
    rm -f "$WORKDIR/out.c"
    if pcrec_run "$PCREC" --features assertions -p rx -o "$WORKDIR/out.c" --pattern "$p" 2>"$WORKDIR/e.txt"; then
        ok "[budget] CONTROL '$p' compiles — the two refusals above are about the CAP and not about the shape"
    else
        bad "[budget] CONTROL '$p' should compile: $(cat "$WORKDIR/e.txt")"
    fi
done

# ---------------------------------------------------------------------------
# 5. [M6.2 wave E] THE ENGINE STAMP ON A `\K` ARTIFACT
# ---------------------------------------------------------------------------
# `\K` (module `match-start-reset`) is the only VM_ONLY construct, and D46's rule is that
# a selection point must be OBSERVABLE. Three surfaces carry the same fact and
# all three are asserted here, because they are produced at different places
# and a build could get one right while another says nothing:
#
#   RX_ENGINE       the compile-time macro (emit_dfa.c's shared prologue)
#   RX_ENGINE_WHY   the same, with the REASON — and the reason must name the
#                   CONSTRUCT, not "capture group", because a capture-free
#                   `\K` pattern has no other explanation available and a
#                   user reading "capture group" would reach for
#                   --no-captures, which cannot help
#   rx_info.engine  the link/runtime reflection struct (D43), which is the
#                   CANONICAL record; the macros serve compile-time consumers
#
# The CONTROL is a `\K`-free capture pattern, which is also VM-forced but for
# the OTHER reason: without it, a build that stamped "\K" on everything, or
# that had simply hardcoded the VM, would pass every row above.
kstamp() { # kstamp <label> <pattern> <want-why-substring>
    local label="$1" pat="$2" want="$3"
    rm -f "$WORKDIR/out.c"
    if ! pcrec_run "$PCREC" --features assertions,match-start-reset -p rx -o "$WORKDIR/out.c" --pattern "$pat" 2>"$WORKDIR/e.txt"; then
        bad "[engine stamp] '$pat' should compile: $(cat "$WORKDIR/e.txt")"
        return
    fi
    local eng why info
    eng=$(grep -m1 '#define RX_ENGINE ' "$WORKDIR/out.c" | sed 's/.*"\(.*\)".*/\1/')
    why=$(grep -m1 '#define RX_ENGINE_WHY ' "$WORKDIR/out.c" | sed 's/.*"\(.*\)".*/\1/')
    # The emitted line is `.engine = 2, /* PCREC_ENGINE_VM */`, so the value
    # is taken by FIELD rather than by squeezing whitespace out of the whole
    # line — the trailing comment is part of the artifact's readability and a
    # check that depended on its absence would break the day it is reworded.
    info=$(grep -m1 '\.engine = ' "$WORKDIR/out.c" | sed 's/.*\.engine = \([0-9-]*\).*/\1/')
    if [ "$eng" != "vm" ]; then
        bad "[engine stamp] $label: RX_ENGINE is '$eng', want 'vm'"
    elif ! printf '%s' "$why" | grep -qF -- "$want"; then
        bad "[engine stamp] $label: RX_ENGINE_WHY is \"$why\", which does not name $want"
    elif [ "$info" != "2" ]; then
        bad "[engine stamp] $label: rx_info.engine is '$info', want 2 (PCREC_ENGINE_VM). The macro and the struct are produced at different places and D43 makes the STRUCT canonical"
    else
        ok "[engine stamp] $label: RX_ENGINE \"vm\", RX_ENGINE_WHY \"$why\", rx_info.engine PCREC_ENGINE_VM — all three surfaces agree"
    fi
}
kstamp "a \\K pattern names the CONSTRUCT" 'a\Kb' '\K'
kstamp "a \\K pattern with captures names the CAPTURE (first forcing row wins, and it is the reason a user can act on)" '(a)\Kb' 'capture group'
kstamp "CONTROL: a \\K-free capture pattern is VM-forced for the OTHER reason" '(a)b' 'capture group'

echo
echo "== Summary =="
echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" -eq 0 ]
