#!/usr/bin/env bash
# tests/codegen/run_codegen_tests.sh — structural assertions on generated code.
#
# WHY THIS EXISTS (checkpoint review R2, finding R2-PR3): three M2 optimizations
# — self-loop skip states, the anchored fast path, and DFA minimization — could
# be completely disabled with ZERO signal from `make test` or `make bench`.
# They are all behavior-preserving by design, so no correctness test can catch
# their absence, and the benchmark budgets were too loose (or, for
# minimization, exercised patterns that were already minimal). These tests
# assert the OPTIMIZATION IS PRESENT in the emitted C, not that the matcher is
# correct — correctness is the .rxt corpus's job.
#
# Usage: bash tests/codegen/run_codegen_tests.sh
# Env: PCREC (default <root>/build/pcrec), KEEP=1

set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
# D45: one shared generated-code compile budget (docs/dev/decisions.md).
. "$ROOT_DIR/tests/lib/gen_timeout.sh"
# [DD-8] `--emit-ir` is a docs/spec/table_contract.md producer; this
# file reads it by SECTION and COLUMN name through the contract's one
# implementation rather than by a remembered line shape.
. "$ROOT_DIR/tests/lib/table.sh"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
KEEP="${KEEP:-0}"

WORKDIR="$(mktemp -d "$TMPDIR/tmp.XXXXXXXXXX")"
cleanup() {
    if [ "$KEEP" = "1" ]; then echo "codegen: KEEP=1, temp dir: $WORKDIR" >&2
    else rm -rf "$WORKDIR"; fi
}
trap cleanup EXIT

pass=0; fail=0
ok()   { echo "PASS: $1"; pass=$((pass + 1)); }
bad()  { echo "FAIL: $1" >&2; fail=$((fail + 1)); }

# ---- engine-scoped extraction (OS-0b) -----------------------------------
# Every symbol checked below — skip tables, transition tables, the prefilter,
# start_max, the attempt loop — is a function-local static or a statement
# INSIDE the engine function. That is exactly what lets several engines share
# one file (D18/D20), and it is also what makes a whole-file grep the wrong
# tool the moment there is more than one: `rx_forward_stay[0-9]+\[256\]` would then be
# satisfied by ANY engine present, so a check that reads "this pattern emits a
# skip table" quietly weakens to "some engine in here does" WITHOUT failing.
#
# So the checks run against one engine's body, extracted by entry name. The
# extractor is not trusted on inspection: the multi-engine block at the end of
# this file builds a two-engine file and requires a scoped grep to find the
# skip table in the engine that has one and NOT in the engine that does not —
# which neither a whole-file extractor nor an empty one can satisfy.
# [M4.5b] the anchor accepts an optional `static`: a VM artifact emits the DFA
# engine under a private name as its prefilter (engine_m4.md §6.1), which is
# the SAME emitter's output with a different storage class, and it must be
# extractable for the same per-engine scoping reason every other body is.
body() { # body <file> <entry-name> <out-file>
    # The `!~ ";[ \t]*$"` guard matches the DEFINITION, not the DECLARATION.
    # A self-contained artifact declares the entry near the top and defines it
    # far below, and both lines start `int <fn>(` -- so without the guard this
    # captured from the DECLARATION and swept up everything in between.
    # [M6-READ] exposed it: the orientation block sits in that window and
    # quotes the PATTERN, so the OS-1 folding checks (which compare two
    # patterns compiling to the same engine) began reporting a difference that
    # is not in the engine at all. The extractor was always wrong; nothing
    # pattern-dependent had ever landed between the two lines before.
    # [FINDALL-NEXT] a search entry splits into `<prefix>__find` only where
    # its caller-position prologue writes anything (a UTF check, an encoding
    # start guard); this file's witnesses are byte artifacts, so their engine
    # body is `<prefix>_search`'s own. The head admits a body's storage and
    # attribute words before `int` all the same.
    # [CHECKERS] U3 step 3d-C: an entry another entry calls is written as its
    # static twin `rx__<name>` (the exported name a one-line forwarder), so
    # the body is the twin's where the artifact defines one.
    local fn="$2" tw="${2/_/__}"
    grep -qE "^(static )?(inline )?(__attribute__\(\([a-z_]+\)\) )?int $tw\(.*[^;][ \t]*$" "$1" && fn="$tw"
    awk -v fn="$fn" '
        $0 ~ "^(static )?(inline )?(__attribute__\\(\\([a-z_]+\\)\\) )?int " fn "\\(" && $0 !~ ";[ \t]*$" { inside = 1 }
        inside                { print }
        inside && /^\}/       { exit }
    ' "$1" > "$3"
    [ -s "$3" ] && tail -n 1 "$3" | grep -q '^}$'
}

gen() { # gen <name> <pattern> [extra pcrec args...] -> <name>.c plus <name>.body
    local name="$1" pat="$2"
    shift 2
    pcrec_run "$PCREC" -p rx "$@" -o "$WORKDIR/$name.c" --pattern "$pat" >/dev/null 2>&1 \
        || { bad "$name: pcrec failed to compile pattern '$pat'"; return 1; }
    body "$WORKDIR/$name.c" rx_search "$WORKDIR/$name.body" \
        || { bad "$name: could not extract the rx_search engine body from the generated C"; return 1; }
}

# ---- skip states (src/gen/emit_dfa.c pick_skip_states) -------------------
# '.*=.*' has states that self-loop on nearly every byte; the emitter must
# produce a skip table for them. Disabling pick_skip_states removes these.
# [SCANEDGE-SET] a scan edge now takes the set-shaped stay states this fixture
# is about ('.*' is classes 0 and 2), so the fixture denies the edge pass and
# keeps testing pick_skip_states; the edge form has its own census.
if gen skip '.*=.*' -fno-scan-edge; then
    if grep -qE 'rx_(forward|reverse)_stay[0-9]+\[256\]' "$WORKDIR/skip.body"; then
        ok "skip states: '.*=.*' emits a self-loop skip table"
    else
        bad "skip states: '.*=.*' emitted NO skip table (pick_skip_states disabled/broken?)"
    fi
    if grep -qE 'while \(\(scan_position < subject_length\) && \(rx_forward_stay[0-9]+\[subject\[scan_position\]\]\)\) \{' "$WORKDIR/skip.body"; then
        ok "skip states: forward skip loop present"
    else
        bad "skip states: forward skip loop missing"
    fi
fi

# Where the chosen prefilter emits nothing, the start state is as eligible
# for a stay skip as any other ('$[^\n]*' starts in a state no prefilter
# serves).
if gen startskip '$[^\n]*'; then
    s0=$(sed -n 's/^ *rx_forward_state forward_state = \([0-9]*\);.*/\1/p' "$WORKDIR/startskip.body" | head -1)
    if [ -n "$s0" ] && grep -qE "if \(forward_state == $s0\) \{" "$WORKDIR/startskip.body" \
       && grep -qE 'rx_forward_stay[0-9]+\[subject\[scan_position\]\]' "$WORKDIR/startskip.body"; then
        ok "skip states: a start state no prefilter owns gets its stay skip"
    else
        bad "skip states: '\$[^\\n]*' emitted no stay skip at its start state (s0 excluded with no prefilter?)"
    fi
fi

# The unowned start state costs nothing it did not have to (K237, r328).
# F1: every step of '(?s).*' has one target, so its step reads no table, gcc
# deletes the loop and a stay skip would make a constant-time search linear.
# The structural cell runs everywhere; the count runs where perf can count,
# one search at three sizes.
if gen startonedst '(?s).*'; then
    if grep -qE 'rx_forward_stay[0-9]+\[' "$WORKDIR/startonedst.body"; then
        bad "skip states: '(?s).*' emitted a stay skip where the step reads no table"
    else
        ok "skip states: no stay skip where every step has one target"
    fi
    cat > "$WORKDIR/sdrv.c" <<'CEOF'
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "startonedst.c"
int main(int argc, char **argv)
{
    size_t n = strtoul(argv[1], 0, 10);
    int reps = atoi(argv[2]);
    unsigned char *b = malloc(n + 1);
    long total = 0;
    (void)argc;
    memset(b, 'x', n);
    for (int r = 0; r < reps; r++) {
        ptrdiff_t cap[RX_NCAPS + 1][2];
        /* each pass is a search: nothing is carried over from the last */
        __asm__ volatile("" : : "r"(b) : "memory");
        total += rx_search(b, n, 0, cap);
    }
    printf("%ld\n", total);
    return 0;
}
CEOF
    per_search() { # per_search N -> instructions per search, or nothing
        local a b
        a=$(perf stat -x, -e instructions:u "$WORKDIR/sdrv" "$1" 1 2>&1 >/dev/null | awk -F, '$3 ~ /^instructions/ {print $1}')
        b=$(perf stat -x, -e instructions:u "$WORKDIR/sdrv" "$1" 101 2>&1 >/dev/null | awk -F, '$3 ~ /^instructions/ {print $1}')
        case "$a$b" in ''|*[!0-9]*) return 0 ;; esac
        echo $(( (b - a) / 100 ))
    }
    if gen_cc "startonedst driver" "${CC:-gcc}" -O2 -w -I"$WORKDIR" -o "$WORKDIR/sdrv" "$WORKDIR/sdrv.c"; then
        i64=$(per_search 64); i1k=$(per_search 1000); i10k=$(per_search 10000)
        if [ -z "$i64" ] || [ -z "$i1k" ] || [ -z "$i10k" ]; then
            echo "SKIP: skip states: perf cannot count instructions here; the '(?s).*' count at three sizes did not run" >&2
        elif [ "$i1k" -le $((i64 + 100)) ] && [ "$i10k" -le $((i64 + 100)) ]; then
            ok "skip states: '(?s).*' search costs the same at 64, 1000 and 10000 bytes ($i64 $i1k $i10k instructions)"
        else
            bad "skip states: '(?s).*' search cost grows with the text ($i64 $i1k $i10k instructions at 64, 1000, 10000 bytes)"
        fi
    fi
fi
# F2: there are four skip slots. A start state that competes for one by index
# takes it from a later state; here '[^f]*'s state would lose it.
if gen startlast '(?<=a)|b[^c]*c[^d]*d[^e]*e[^f]*f' --features all; then
    # a seeded machine: the start state is state 0, whose stay block reads stay0
    nstay=$(grep -cE 'while .*rx_forward_stay[0-9]+\[subject\[scan_position\]\]' "$WORKDIR/startlast.body")
    if [ "$nstay" -eq 4 ] && grep -qE 'rx_forward_stay8\[subject' "$WORKDIR/startlast.body" \
       && ! grep -qE 'if \(forward_state == 0\) \{' "$WORKDIR/startlast.body"; then
        ok "skip states: the start state takes no slot another state wants"
    else
        bad "skip states: the four-slot pattern has $nstay forward skips, the start state's among them or a later state displaced"
    fi
fi

# a long-literal pattern should NOT waste tables on skip states
#
# [OPT-K] THE memchr MOVED OUT OF THE BODY AND INTO THE ACCESSOR BLOCK, and
# that is this check finding its subject rather than losing it. `needleXYZW`
# now scans for `X` at offset 6 instead of `n` at offset 0 -- MEASURED 17.1x
# faster on 1 MB of log text -- and the emitted `memchr` lives in the
# file-scope `rx_ofsskip` helper, which `body` does not extract. The check's
# claim is "this pattern gets a memchr candidate filter, not a skip table", so
# it reads the WHOLE ARTIFACT for the call and keeps reading the body for the
# absence of skip tables. Both halves are unchanged in what they assert.
if gen noskip 'needleXYZW'; then
    if grep -qE 'memchr' "$WORKDIR/noskip.c"; then
        ok "prefilter: single-escape-byte pattern uses memchr"
    else
        bad "prefilter: 'needleXYZW' did not emit a memchr prefilter"
    fi
fi

# ---- anchored fast path (emit_dfa.c start_max) ---------------------------
# Fully ^-anchored patterns must not loop over start positions.
if gen anch '^abc$'; then
    if grep -q 'start_max = 0' "$WORKDIR/anch.body"; then
        ok "anchored fast path: '^abc\$' emits start_max = 0"
    else
        bad "anchored fast path: '^abc\$' still scans all start positions"
    fi
fi
# A pattern anchored on only ONE branch must NOT get the fast path.
if gen partanch '^a|b' -fno-one-pass-caret; then
    if grep -q 'start_max = 0' "$WORKDIR/partanch.body"; then
        bad "anchored fast path: '^a|b' wrongly anchored (only one branch has ^)"
    else
        ok "anchored fast path: partially-anchored pattern correctly not anchored"
    fi
fi

# ---- DFA minimization (src/opt/minimize.c) ------------------------------
# Minimization is behavior-preserving, so only table SIZE can detect it.
# This alternation is provably non-minimal after subset construction: the
# five branches converge on equivalent tail states that must merge.
#
# [M4.5b] The group is NON-CAPTURING now. It was incidental to what this check
# measures (a DFA table's size) and became load-bearing in the wrong direction
# when D42.1 made captures the default: the capturing spelling routes to a VM
# artifact, where the table lives in `rx_prefilter` and not in the `rx_search`
# body `gen` extracts. Making the pattern say what it means is the fix; the
# prefilter's OWN minimization is then checked separately below, which is
# coverage this check did not have before.
if gen minim '(?:get|post|put|delete|patch)'; then
    entries=$(grep -oE 'rx_forward_next_state\[[0-9]+\]' "$WORKDIR/minim.body" | grep -oE '[0-9]+' | head -1)
    if [ -z "${entries:-}" ]; then
        bad "minimization: could not find rx_forward_next_state[] table in generated code"
    elif [ "$entries" -le 200 ]; then
        ok "minimization: keyword alternation table is $entries entries (<= 200)"
    else
        bad "minimization: keyword alternation table is $entries entries (> 200; minimization disabled/broken?)"
    fi
fi

# [M4.5b] ...and the VM's DFA PREFILTER is minimized too. The hybrid runs the
# same forward+reverse pair through the same passes (engine_m4.md §6.1, §2.8's
# "reused unchanged" table), so a minimization bug scoped to that path would be
# invisible to the check above — which only ever looks at an artifact where the
# DFA IS the engine. Same alternation, capturing, so the routing differs and
# nothing else does.
if pcrec_run "$PCREC" -p rx -o "$WORKDIR/minimvm.c" --pattern '(get|post|put|delete|patch)' >/dev/null 2>&1; then
    if ! body "$WORKDIR/minimvm.c" rx_prefilter "$WORKDIR/minimvm.body"; then
        bad "minimization/prefilter: could not extract rx_prefilter from the VM artifact"
    else
        ventries=$(grep -oE 'rx_forward_next_state\[[0-9]+\]' "$WORKDIR/minimvm.body" | grep -oE '[0-9]+' | head -1)
        if [ -z "${ventries:-}" ]; then
            bad "minimization/prefilter: no rx_forward_next_state[] table inside the VM artifact's prefilter"
        elif [ "$ventries" -le 200 ]; then
            ok "minimization/prefilter: the VM hybrid's prefilter table is $ventries entries (<= 200) — the same passes run on that path"
        else
            bad "minimization/prefilter: prefilter table is $ventries entries (> 200; minimization skipped on the hybrid's path?)"
        fi
    fi
else
    bad "minimization/prefilter: could not compile the capturing alternation"
fi

# ---- M2.7: `$` patterns must use the O(n) engine, not per-start attempts ----
# [OPT-REVEND] these M2.7/M2.12 rows read the COMPOSITE's forward EOL path; an
# end-pinned pattern walks back from the subject's end by default (`rev-end`,
# run_rev_end.sh's), so they compile it with that row denied.
if gen dollar 'a*b$' -fno-rev-end; then
    if grep -q 'rx_forward_eol_view\[' "$WORKDIR/dollar.body"; then
        ok "M2.7: 'a*b\$' uses the unanchored engine with EOL variants"
    else
        bad "M2.7: 'a*b\$' did NOT use the unanchored engine (reverted to O(n^2) attempts?)"
    fi
    if grep -q 'for (start = search_from' "$WORKDIR/dollar.body"; then
        bad "M2.7: 'a*b\$' still emits a per-start-position attempt loop"
    else
        ok "M2.7: no per-start attempt loop for a \$-bearing pattern"
    fi
fi
# ---- M2.10 (NEGATIVE result): narrow-alphabet states stay skip-INELIGIBLE --
# M2.10 tried admitting skip states by fraction-of-LIVE-bytes instead of the
# absolute ">= 192 of 256" rule, so that '[01]*1[01]{8}' (2 live bytes, 100%
# stay) would qualify — R2-A5 had called that case "no skip-eligible states".
# It MEASURED 27% SLOWER on exactly that case (158.6/159.1 -> 118.7 MB/s
# compare, 159.1/157.5 -> 115.9/115.8 bdriver) and was reverted. This check
# exists so the idea cannot be re-landed on plausibility alone: if you change
# eligibility, this fails, and you owe a measurement of the REVERSE machine
# before deciding the new numbers are better.
if gen dense '[01]*1[01]{8}'; then
    if grep -qE 'rx_(forward|reverse)_stay[0-9]+\[256\]' "$WORKDIR/dense.body"; then
        bad "M2.10: '[01]*1[01]{8}' now emits a skip table — eligibility was widened; re-measure case (f) (it was 27% SLOWER when this last changed) before accepting"
    else
        ok "M2.10: narrow-alphabet dense pattern stays skip-ineligible (measured regression)"
    fi
fi

# ---- M2.12 ordering is ASYMMETRIC, and deliberately so ------------------
# EOL machines must evaluate accept AFTER scan avoidance (checked below).
# Non-EOL machines must NOT: hoisting the prefilter above the accept check
# cost 43% on '[01]*1[01]{8}' (158.4 -> 90.8 MB/s). Both orders are correct;
# only one is fast, and which one depends on the path.
if gen ordnoeol '[01]*1[01]{8}'; then
    # [ENG-FORM] the accept probe is `<p>_forward_accepts(<table>, <token>)`
    # now -- the state is an OPAQUE TOKEN and the subscript lives in the
    # accessor block. What this rule pins (the probe's POSITION relative to the
    # prefilter) is unchanged; only its spelling moved, once.
    acc_line=$(grep -nE 'if \(rx_forward_accepts\(rx_forward_is_accepting, forward_state\)\) last_accept_position = scan_position;' "$WORKDIR/ordnoeol.body" | head -1 | cut -d: -f1)
    pre_line=$(grep -nE 'const void \*q = memchr' "$WORKDIR/ordnoeol.body" | head -1 | cut -d: -f1)
    if [ -n "${acc_line:-}" ] && [ -n "${pre_line:-}" ] && [ "$acc_line" -lt "$pre_line" ]; then
        ok "M2.12: non-EOL path keeps accept BEFORE scan avoidance (the fast order)"
    else
        bad "M2.12: non-EOL path moved accept after the prefilter (measured 43% slower on '[01]*1[01]{8}')"
    fi
fi

# ---- M2.12: scan avoidance must be PRESENT on the `$` path too ----------
# M2.7 traded the prefilter and skip loops away for correctness on the EOL
# path and left `$` patterns at ~291 MB/s where the same pattern without `$`
# ran at ~22 GB/s. Nothing in the corpus or the budgets could see that.
if gen eolskip '.*=.*$' -fno-rev-end; then
    if grep -qE 'rx_forward_stay[0-9]+\[256\]' "$WORKDIR/eolskip.body"; then
        ok "M2.12: '.*=.*\$' emits a skip table on the EOL path"
    else
        bad "M2.12: '.*=.*\$' emitted NO skip table (EOL path lost scan avoidance again?)"
    fi
    # bounded at n-1, never n: a state may accept at an EOL position
    if grep -qE 'while \(\(scan_position \+ 1 < subject_length\) && \(rx_forward_stay[0-9]+\[subject\[scan_position\]\]\)\) \{' "$WORKDIR/eolskip.body"; then
        ok "M2.12: EOL forward skip loop is bounded at n-1"
    else
        bad "M2.12: EOL forward skip loop missing or not bounded at n-1"
    fi
    if grep -qE 'reverse_state == [0-9]+ && rewind_position \+ 1 < subject_length' "$WORKDIR/eolskip.body"; then
        ok "M2.12: EOL reverse skip loop carries the pp+1<n entry guard"
    else
        bad "M2.12: EOL reverse skip loop missing its pp+1<n entry guard"
    fi
    # ORDER MATTERS, and getting it wrong is what the first M2.12 attempt did:
    # a skip landing on n-1 must not consume that byte before the EOL view of
    # it has been taken. So the accept evaluation must come AFTER the skips.
    skip_line=$(grep -nE 'while \(\(scan_position \+ 1 < subject_length\) && \(rx_forward_stay[0-9]+' "$WORKDIR/eolskip.body" | tail -1 | cut -d: -f1)
    acc_line=$(grep -nE 'if \(rx_forward_accepts\(rx_forward_is_accepting, forward_view_state\)\) last_accept_position = scan_position;' "$WORKDIR/eolskip.body" | head -1 | cut -d: -f1)
    if [ -n "${skip_line:-}" ] && [ -n "${acc_line:-}" ] && [ "$acc_line" -gt "$skip_line" ]; then
        ok "M2.12: EOL accept/eolvar evaluation happens after the skip loops"
    else
        bad "M2.12: EOL accept evaluated BEFORE the skip loops (skip can land on n-1 and lose the match)"
    fi
fi
# the memchr prefilter must survive on the EOL path as well
if gen eolpre 'a*b$' -fno-rev-end; then
    if grep -q 'memchr' "$WORKDIR/eolpre.body"; then
        ok "M2.12: 'a*b\$' keeps the memchr prefilter on the EOL path"
    else
        bad "M2.12: 'a*b\$' lost its memchr prefilter"
    fi
    # ...but WITHOUT the non-EOL early `return 0`, since the start state's EOL
    # view may still accept at n-1 or n
    if grep -qE 'memchr\(subject \+ scan_position, [0-9]+, subject_length - 1 - scan_position\)' "$WORKDIR/eolpre.body"; then
        ok "M2.12: EOL memchr is bounded at n-1"
    else
        bad "M2.12: EOL memchr not bounded at n-1"
    fi
fi

# a pattern with ^ on some branches is searched in one pass; the switch gives
# it back to the attempt engine (docs/spec/tuning.md §2.64)
if gen caret '^a|b' && gen caretoff '^a|b' -fno-one-pass-caret; then
    if grep -q 'for (start = search_from' "$WORKDIR/caretoff.body" && ! grep -q 'for (start = search_from' "$WORKDIR/caret.body"; then
        ok "engine selection: a partially-^-anchored pattern is searched in one pass, and by the attempt engine under -fno-one-pass-caret"
    else
        bad "engine selection: '^a|b' is on the attempt engine by default, or not on it under -fno-one-pass-caret"
    fi
fi

# such a `^` beside a lookbehind of two characters: the DFA by default, which
# --engine=dfa accepts, and the VM with the switch, which --engine=dfa then
# refuses (tuning.md §2.32 row 2, §2.64; the answers: tests/shown/anchored_starts)
lbcaret=0
for pat in '(?<=ab)c|^d' '(?<=ab)c|\Ad' '(?<!ab)c|^d' '(?=ab)(?<=ab)a|^d'; do
    lbok=1
    for how in 'dfa --engine=auto' 'dfa --engine=dfa' 'vm -fno-one-pass-caret'; do
        # shellcheck disable=SC2086
        gen lbcaret "$pat" --features lookaround,assertions ${how#* } 2>/dev/null || { lbok=0; continue; }
        grep -q "^#define RX_ENGINE \"${how%% *}\"" "$WORKDIR/lbcaret.c" || { bad "lookbehind beside ^: '$pat' ($how) is not on the ${how%% *} engine"; lbok=0; }
    done
    if pcrec_run "$PCREC" -p rx --features lookaround,assertions -fno-one-pass-caret --engine=dfa -o /dev/null --pattern "$pat" >/dev/null 2>&1; then
        bad "lookbehind beside ^: '$pat' compiles under -fno-one-pass-caret --engine=dfa"; lbok=0
    fi
    lbcaret=$((lbcaret + lbok))
done
[ "$lbcaret" -eq 4 ] && ok "engine selection: 4 lookbehinds beside a ^ on some branches are on the DFA by default and under --engine=dfa, on the VM with -fno-one-pass-caret"

# ---- OS-1: case-insensitivity FOLDS, it does not become an engine ---------
# D18 predicted case 1 for this dimension: the option changes what the
# automaton is built FROM, not how it runs. These checks assert that in the
# only place it can be observed — the emitted C — because "zero runtime cost"
# is not something the corpus can see. If someone later implements caselessness
# as a runtime check (a tolower() in the hot loop, a folded-lookup table, a
# flag parameter), every one of these fails.
#
# The comparisons use `-o -` (SELF-CONTAINED output) and strip line 1. Line 1
# is the `/* Generated by pcrec (abi N). Pattern: ... */` comment, which differs by
# construction. `-o -` is not a detail: writing to two paths emits two
# different `#include "<name>.h"` lines and every comparison would then differ
# for a reason that has nothing to do with folding — the same trap
# run_trie_identity.sh documents at its own gen_a/gen_b.
#
# [M4.4] SCOPES the comparison down to the rx_search ENGINE BODY (via
# body()), not the whole file, and this is a deliberate narrowing, not a
# weakening: `rx_info` (D43.1) embeds the source PATTERN TEXT and the
# compiled `flags` word unconditionally, both of which legitimately differ
# between two DIFFERENT pattern spellings (or between -i and no -i, even on
# a pattern -i has no folding effect on — the flag was still set as
# compiled) — the same "the stamp differs by design" shape D37's [STD1]
# case9/case10 already established in tests/cli/. D18's zero-cost claim was
# always about the AUTOMATON specifically, which is exactly what body()
# extracts.
gensc() { # gensc <name> <pattern> [extra pcrec args...] -> <name>.body
    local name="$1" pat="$2"
    shift 2
    pcrec_run "$PCREC" -p rx "$@" -o - --pattern "$pat" 2>/dev/null > "$WORKDIR/$name.sc"
    [ -s "$WORKDIR/$name.sc" ] \
        || { bad "$name: pcrec produced no self-contained output for '$pat'"; return 1; }
    body "$WORKDIR/$name.sc" rx_search "$WORKDIR/$name.body" \
        || { bad "$name: could not extract the rx_search engine body"; return 1; }
    # [MEMFN] R-64 U2': a window search's byte walk is the use of its walk
    # macro, whose define line (`#define RX_MF<h>_WV(..) T`, at file scope)
    # holds the walk's test; it is engine text, so it joins the extracted
    # body (else `[^aA]` and `[^A]` read alike: their only difference is that
    # test). The FIRST such line (walk_vector.md rev 4.1 §0.7 item 7, r414
    # N1: at U3 a vector-level artifact also holds the redefinition).
    awk '/^#define RX_MF[0-9]+_WV\(/ { print; exit }' "$WORKDIR/$name.sc" >> "$WORKDIR/$name.body"
}

if gensc foldi 'aBc' -i && gensc foldx '[aA][bB][cC]'; then
    if diff -q "$WORKDIR/foldi.body" "$WORKDIR/foldx.body" >/dev/null; then
        ok "OS-1: -i 'aBc' emits a byte-identical engine to '[aA][bB][cC]' (folding IS the automaton)"
    else
        bad "OS-1: -i 'aBc' differs from the hand-written '[aA][bB][cC]' — case folding is no longer a pure class-construction change"
    fi
fi

# THE ORDER CHECK. `[^a]` caseless must fold the POSITIVE set and then
# complement, i.e. be exactly '[^aA]'. Fold after negating and you get every
# byte instead. Both results are case-closed, so nothing else in the pipeline
# can tell them apart; the corpus pins the behaviour and this pins the shape.
if gensc negi '[^a]' -i && gensc negx '[^aA]' && gensc negwrong '[^A]'; then
    if diff -q "$WORKDIR/negi.body" "$WORKDIR/negx.body" >/dev/null; then
        ok "OS-1: -i '[^a]' emits a byte-identical engine to '[^aA]' (folded BEFORE negating)"
    else
        bad "OS-1: -i '[^a]' is not '[^aA]' — the fold is being applied on the wrong side of the negation"
    fi
    if diff -q "$WORKDIR/negi.body" "$WORKDIR/negwrong.body" >/dev/null; then
        bad "OS-1: -i '[^a]' collapsed to '[^A]' — one case is being dropped rather than added"
    else
        ok "OS-1: -i '[^a]' is distinct from '[^A]' (the check above is not vacuous)"
    fi
fi

# a pattern with no ASCII letters must have an untouched ENGINE BODY under
# -i (D18's zero-cost claim). [M4.4]: rx_info.flags legitimately differs
# (PCREC_CASELESS is set as COMPILED, whether or not it had any folding
# effect on this particular pattern) — see the gensc comment above.
if gensc nolet '[0-9]+-[0-9]+' && gensc nolet_i '[0-9]+-[0-9]+' -i; then
    if diff -q "$WORKDIR/nolet.body" "$WORKDIR/nolet_i.body" >/dev/null; then
        ok "OS-1: a letter-free pattern's engine body is byte-identical with and without -i"
    else
        bad "OS-1: -i changed the engine body of a pattern containing no ASCII letters"
    fi
fi

# no runtime case machinery anywhere, and no extra parameter on the entry point
if gen casehot 'Hello|World' -i; then
    if grep -nE 'tolower|toupper|0x20|0xdf|& *~ *32|\| *32' "$WORKDIR/casehot.body" >/dev/null; then
        bad "OS-1: the -i hot loop contains run-time case conversion: $(grep -nE 'tolower|toupper|0x20|0xdf' "$WORKDIR/casehot.body" | head -1)"
    else
        ok "OS-1: -i output contains no run-time case conversion at all"
    fi
    # the entry's definition head, read from the artifact
    # [CHECKERS] U3 step 3d-C: the head is the static twin's (`rx__search`)
    if grep -q '^int rx_\{1,2\}search(const unsigned char \*subject, size_t subject_length, size_t search_from, ptrdiff_t (\*capture_spans)\[2\])$' "$WORKDIR/casehot.c"; then
        ok "OS-1: -i leaves the entry-point signature unchanged (a singleton dimension is not in the signature)"
    else
        bad "OS-1: -i changed the entry-point signature — a compiled-away option must not appear at run time (D18)"
    fi
fi

# ---- OS-0b: multi-engine output, and the control for every check above ----
# D18/D20 let one file carry several engines chosen by a generated selector.
# Nothing in pcrec emits two engines yet — the FINDER that would (OS-0) is
# deliberately unbuilt until a dimension earns an axis — so this block builds
# the two-engine file by hand, applying exactly the transformation the finder
# will: keep the ABI-types block once for the file, give each engine its own
# entry name, and leave every other identifier alone (they are function-local
# statics and cannot collide, which is the measured finding OS-0b rests on).
#
# It buys two things at once. It proves the output contract compiles, and it
# is the positive+negative control for `body()`: engine A ('.*=.*') has skip
# tables and engine B ('^a|b' on the attempt engine) has none, so a scoped grep must find them in A
# and NOT in B. A `body()` that returned the whole file would fail the B
# check; one that returned nothing would fail the A check. Neither can pass
# by accident, which is what the 256-branch-control lesson in CLAUDE.md is
# about — a control has to fire inside the range of what it certifies.
# [CC-CLANG] CLANGGEN=1 defaults the COMPILEE axis to clang; an explicit CC
# always wins. Same shape as LINTGEN's -fanalyzer append, one compiler over.
# NOTE: the K24 partial-inlining check below (search "K24 noclone control")
# is GCC-SPECIFIC BY DESIGN -- it asserts gcc's own partial-inlining pass
# clones the stripped-attribute control, which has no clang analogue at all
# (clang performs no such pass), so that one check is expected to read
# differently, not wrongly, under CLANGGEN=1.
CC="${CC:-}"
if [ -z "$CC" ] && [ "${CLANGGEN:-0}" = "1" ]; then CC="clang"; fi
# [MACPORT] RESOLVE A REAL GNU gcc, the shim every other CC-resolving script
# in this tree already sources. This file was a straggler, and the cost was
# not cosmetic: on a box where bare `gcc` is Apple clang, the [K24] block
# below — which is GCC-SPECIFIC BY DESIGN, asserting gcc's own partial-
# inlining pass clones its control — was being asked of a compiler that has
# no such pass, and its de-sugared control failed to build on a clang-only
# `-Wunused-function` for the `static inline` accessors the de-sugaring
# correctly leaves unused. An explicit CC in the environment still wins, so
# `CLANGGEN=1` and `make test CC=...` are unaffected.
. "$ROOT_DIR/tests/lib/cc_resolve.sh"
[ -n "$CC" ] || CC="gcc"
GENCFLAGS="${GENCFLAGS:--O1 -std=gnu11 -Wall -Wextra -Werror}"
# SAN-1 LINTGEN: ride this GENCFLAGS compile with gcc -fanalyzer, opt-in.
if [ "${LINTGEN:-0}" = "1" ]; then GENCFLAGS="$GENCFLAGS -fanalyzer"; fi
if ! command -v "$CC" >/dev/null 2>&1; then
    bad "multi-engine: no C compiler ($CC) — this block cannot be skipped silently"
elif pcrec_run "$PCREC" -p rx -fno-scan-edge -o - --pattern '.*=.*' > "$WORKDIR/multi.c" 2>/dev/null \
  && pcrec_run "$PCREC" -p rx -fno-one-pass-caret -o - --pattern '^a|b'  > "$WORKDIR/engb.c"  2>/dev/null \
  && body "$WORKDIR/engb.c" rx_search "$WORKDIR/engb.body"; then
    # rename engine B's entry point; every other symbol in the body is
    # function-local and deliberately left untouched
    {
        echo
        echo "int rx_search_b(const unsigned char *s, size_t n, size_t startpos, ptrdiff_t (*caps)[2]);"
        # [MACPORT] PORTABLE WORD BOUNDARY, and this is not a style change.
        # `\b` is a GNU sed extension. BSD sed (this box's `sed`) does not
        # implement it and DOES NOT ERROR — it passes the text through
        # unchanged, so engine B's entry was never renamed, the two-engine
        # fixture carried a duplicate `rx_search`, and all three OS-0b checks
        # failed on a compile error whose cause was three steps away.
        # `rx_search` followed by a non-identifier character is the same set
        # here: no emitted identifier ENDS in `rx_search`, and `rx_search_in`
        # / `rx_search_run` are excluded by the `_`. VERIFIED byte-identical
        # to GNU `\b` semantics on this exact body before landing.
        # [CHECKERS] U3 step 3d-C: the body is the twin `rx__search`'s
        sed 's/rx_\{1,2\}search\([^_A-Za-z0-9]\)/rx_search_b\1/g' "$WORKDIR/engb.body"
    } >> "$WORKDIR/multi.c"

    if [ "$(grep -c '^#define PCREC_RX_ABI_H [0-9][0-9]*$' "$WORKDIR/multi.c")" -eq 1 ]; then
        ok "OS-0b [M4.4]: two-engine file carries exactly ONE ABI-types block"
    else
        bad "OS-0b [M4.4]: the fixed ABI-types block is not emitted exactly once per file"
    fi

    if gen_cc "multi-engine fixture" "$CC" -c $GENCFLAGS -o "$WORKDIR/multi.o" "$WORKDIR/multi.c"; then
        ok "OS-0b: two engines compile in one file (shared ABI types, distinct entry names)"
    else
        bad "OS-0b: two-engine file failed to compile: $(head -3 "$WORKDIR/multi.log" | tr '\n' ' ')"
    fi

    # [M4.4] (D44/A-2) INVERTS the old assertion here on purpose, not by
    # oversight: the retired `<prefix>_span` typedef was NOT include-guarded,
    # so a second copy declared a second anonymous struct type and gcc
    # rejected the file ("conflicting types for 'rx_span'") — the panel
    # MEASURED that shape as a hazard for the fixed ABI types too (two
    # differently-prefixed generated headers in one TU each deriving their
    # OWN include guard), and the fix was a guard SPELLED THE SAME regardless
    # of --prefix. That guard's whole job is to make a second, byte-identical
    # copy of this block a harmless no-op, so the property worth asserting
    # flipped: duplicating the block must NOT break the build anymore. See
    # the two-differently-prefixed-headers-in-one-TU check this file's
    # CLAUDE.md documents as the sabotage-equivalent positive control.
    # Duplicate the WHOLE guarded block (guard included)
    # by re-emitting everything between its #ifndef and matching #endif a
    # second time, immediately after the first copy.
    awk '
        /^#ifndef PCREC_RX_ABI_H$/ { inblock = 1; block = $0 "\n"; next }
        inblock && /^#endif \/\* PCREC_RX_ABI_H \*\// {
            block = block $0 "\n"
            inblock = 0
            printf "%s", block
            printf "%s", block
            next
        }
        inblock { block = block $0 "\n"; next }
        { print }
    ' "$WORKDIR/multi.c" > "$WORKDIR/multi_dup.c"
    if [ "$(grep -c '^#define PCREC_RX_ABI_H [0-9][0-9]*$' "$WORKDIR/multi_dup.c")" -eq 2 ] \
        && gen_cc "duplicated ABI block" "$CC" -c $GENCFLAGS -o "$WORKDIR/multi_dup.o" "$WORKDIR/multi_dup.c"; then
        ok "OS-0b [M4.4]: a DUPLICATED (guard-included) ABI-types block still compiles — the prefix-independent #ifndef guard (D44/A-2) makes re-inclusion a no-op"
    else
        bad "OS-0b [M4.4]: duplicating the guarded ABI-types block broke the build: $(head -3 "$WORKDIR/multi_dup.log" 2>/dev/null | tr '\n' ' ')"
    fi

    # the control for every engine-scoped grep above
    if grep -qE 'rx_forward_stay[0-9]+\[256\]' "$WORKDIR/multi.c"; then
        if body "$WORKDIR/multi.c" rx_search "$WORKDIR/multi.a.body" \
        && body "$WORKDIR/multi.c" rx_search_b "$WORKDIR/multi.b.body"; then
            if grep -qE 'rx_forward_stay[0-9]+\[256\]' "$WORKDIR/multi.a.body"; then
                ok "OS-0b: scoped grep finds the skip table in the engine that has one"
            else
                bad "OS-0b: scoped grep MISSED the skip table in '.*=.*' (body() extracting nothing?)"
            fi
            if grep -qE 'rx_forward_stay[0-9]+\[256\]' "$WORKDIR/multi.b.body"; then
                bad "OS-0b: scoped grep attributed engine A's skip table to engine B — body() is not scoping, so every symbol check above has silently weakened to 'some engine here does'"
            else
                ok "OS-0b: scoped grep does NOT attribute engine A's skip table to engine B"
            fi
        else
            bad "OS-0b: could not extract both engine bodies from the two-engine file"
        fi
    else
        bad "OS-0b: two-engine file has no skip table at all — the control cannot discriminate"
    fi
else
    bad "multi-engine: could not build the two-engine fixture"
fi

# ---- D44/A-2: the ABI-types guard is PREFIX-INDEPENDENT -------------------
# The fixed ABI types (rx_ctx, rx_matchfn, rx_callout_ref, rx_group_entry,
# rx_info, rx_renderfn) are shared, byte-for-byte, by every generated
# matcher regardless of its own --prefix — the entire point of the callout
# ABI's composability (a compiled matcher links directly as a callout for
# another, match_api_m4.md §7/§12.7). The R21 panel MEASURED that a guard
# DERIVED FROM --prefix breaks exactly this case: two differently-prefixed
# generated headers, in one TU, each spell a DIFFERENT guard name and so
# both bodies re-define rx_ctx/rx_matchfn/etc. — a hard redefinition error,
# not a harmless no-op. This check builds that TU for real, with two
# genuinely different prefixes, and is this file's positive control for the
# `#ifndef PCREC_RX_ABI_H` fix (D44, ratifying A-2).
if pcrec_run "$PCREC" -p rx -o "$WORKDIR/dprx.c" --pattern 'a(b|c)+d' >/dev/null 2>&1 \
   && pcrec_run "$PCREC" -p qq -o "$WORKDIR/dpqq.c" --pattern 'x(y|z)+w' >/dev/null 2>&1; then
    printf '#include "dprx.h"\n#include "dpqq.h"\nint main(void){return 0;}\n' > "$WORKDIR/dp_main.c"
    if gen_cc "cross-prefix one-TU" "$CC" -c $GENCFLAGS -I"$WORKDIR" -o "$WORKDIR/dp_main.o" "$WORKDIR/dp_main.c"; then
        ok "D44/A-2: two differently-prefixed generated headers compile together in one TU (prefix-independent ABI guard)"
    else
        bad "D44/A-2: two differently-prefixed generated headers FAILED to compile together: $(head -3 "$WORKDIR/dp_main.log" | tr '\n' ' ')"
    fi
else
    bad "D44/A-2: could not generate the two differently-prefixed fixtures"
fi

# ---- K80: two artifacts of DIFFERENT abi in one TU are REFUSED -------------
# The guard above makes a second block of the SAME abi a no-op; until abi 54
# it made a second block of a DIFFERENT abi a no-op too, silently compiling
# the second artifact against the first one's types (K80). The guard now
# carries the abi as its value and the block opens with an #error on any
# other value. A second abi is SIMULATED — no other emitter exists in this
# tree — from a real artifact by rewriting the three digits the rule reads:
#   K80-a  newer-then-older: `dpqq.h` rewritten to abi N-1, included after
#          the real `dprx.h` — must fail, and fail on the #error's text.
#   K80-b  older-then-newer with a PRE-54 guard (defined EMPTY, no prelude):
#          must fail on the #error too — the `+ 0` arm.
#   K80-c  controls: each rewritten header compiles ALONE, so a red above is
#          the mix and not the rewrite; and the same-abi pair (D44/A-2 above)
#          stays the clean case.
if [ -f "$WORKDIR/dprx.h" ] && [ -f "$WORKDIR/dpqq.h" ]; then
    k80_abi="$(sed -n 's/^#define PCREC_RX_ABI_H \([0-9][0-9]*\)$/\1/p' "$WORKDIR/dprx.h")"
    if [ -z "$k80_abi" ]; then
        bad "K80: the shared block's guard carries no abi value (expected '#define PCREC_RX_ABI_H <abi>')"
    else
        k80_old=$((k80_abi - 1))
        mkdir -p "$WORKDIR/k80"
        # the abi N-1 block: every place the rule reads the digit
        sed -e "s/^#if defined(PCREC_RX_ABI_H) \&\& (PCREC_RX_ABI_H + 0) != $k80_abi\$/#if defined(PCREC_RX_ABI_H) \&\& (PCREC_RX_ABI_H + 0) != $k80_old/" \
            -e "s/^#define PCREC_RX_ABI_H $k80_abi\$/#define PCREC_RX_ABI_H $k80_old/" \
            "$WORKDIR/dpqq.h" > "$WORKDIR/k80/older.h"
        # the pre-54 block: an EMPTY guard and no prelude. The block's own C
        # (not its directives) may read the guard's value (RX_FOREACH's abi
        # check did, [FINDALL-NEXT] I2, before it was dropped, D175); the awk
        # keeps such reads on the real abi rather than the empty guard.
        awk -v abi="$k80_abi" '/^#if defined\(PCREC_RX_ABI_H\)/ { skip = 3 } skip > 0 { skip--; next }
             /^#define PCREC_RX_ABI_H [0-9]+$/ { print "#define PCREC_RX_ABI_H"; next }
             !/^#/ { gsub(/PCREC_RX_ABI_H/, abi) } { print }' \
            "$WORKDIR/dpqq.h" > "$WORKDIR/k80/legacy.h"
        k80_rewrote=1
        grep -q "^#define PCREC_RX_ABI_H $k80_old\$" "$WORKDIR/k80/older.h" || k80_rewrote=0
        grep -q '^#define PCREC_RX_ABI_H$' "$WORKDIR/k80/legacy.h" || k80_rewrote=0
        grep -q '^#error' "$WORKDIR/k80/legacy.h" && k80_rewrote=0
        k80_tu() {  # $1 name, $2 first header, $3 second header (may be empty)
            { printf '#include "%s"\n' "$2"; [ -n "$3" ] && printf '#include "%s"\n' "$3"
              printf 'int main(void){return 0;}\n'; } > "$WORKDIR/k80/$1.c"
            "$TIMEOUT_BIN" 60 "$CC" -c $GENCFLAGS -I"$WORKDIR" -I"$WORKDIR/k80" \
                -o "$WORKDIR/k80/$1.o" "$WORKDIR/k80/$1.c" > "$WORKDIR/k80/$1.log" 2>&1
        }
        k80_msg='shares a translation unit with an artifact of a different abi'
        if [ "$k80_rewrote" -ne 1 ]; then
            bad "K80: the abi rewrite did not take (the guard or prelude lines changed shape?) — every K80 cell below would be vacuous"
        elif ! k80_tu alone_older older.h "" || ! k80_tu alone_legacy legacy.h ""; then
            bad "K80-c: a rewritten header does not compile ALONE — the mixed-abi cells could not tell the mix from the rewrite: $(head -3 "$WORKDIR/k80/alone_older.log" "$WORKDIR/k80/alone_legacy.log" | tr '\n' ' ')"
        else
            ok "K80-c: both simulated-abi headers compile alone (abi $k80_old, and a pre-54 empty guard)"
            if k80_tu mix_a dprx.h older.h; then
                bad "K80-a: an abi-$k80_abi artifact followed by an abi-$k80_old one in one TU COMPILED — the second silently used the first one's block"
            elif grep -q "$k80_msg" "$WORKDIR/k80/mix_a.log"; then
                ok "K80-a: abi $k80_abi then abi $k80_old in one TU is refused by the shared block's #error"
            else
                bad "K80-a: the mixed-abi TU failed, but not on the #error: $(head -3 "$WORKDIR/k80/mix_a.log" | tr '\n' ' ')"
            fi
            if k80_tu mix_b legacy.h dprx.h; then
                bad "K80-b: a pre-54 artifact (empty guard) followed by an abi-$k80_abi one COMPILED — the '+ 0' arm is not refusing"
            elif grep -q "$k80_msg" "$WORKDIR/k80/mix_b.log"; then
                ok "K80-b: a pre-54 artifact then an abi-$k80_abi one in one TU is refused by the #error (the '+ 0' arm)"
            else
                bad "K80-b: the legacy-first TU failed, but not on the #error: $(head -3 "$WORKDIR/k80/mix_b.log" | tr '\n' ' ')"
            fi
        fi
    fi
else
    bad "K80: the two D44/A-2 fixture headers are missing — the mixed-abi cells cannot run"
fi

# ---- [ABI-NS]: an artifact's header and lib/pcrec.h compile together, -----
# ---- in BOTH include orders ------------------------------------------------
# D60's addendum named PCREC_ENGINE_DFA/PCREC_ENGINE_VM for rx_info.engine's
# outcome (this check's own file, emit_rx_abi_types) using the SAME spelling
# lib/pcrec.h already used for pcrec_options.engine's REQUEST — found during
# the [ABI-NS] lane, not anticipated by the ruling. The two are declared by
# DIFFERENT mechanisms (an emitted `#define`, a header `enum`), and an enum
# enumerator textually rewritten by an EARLIER `#define` of its own name is a
# hard syntax error, not a warning — measured directly against gcc. The fix
# (lib/pcrec.h §lib/CLAUDE.md's [ABI-NS] entry) converts lib/pcrec.h's two
# enumerators to plain `#define`s BYTE-IDENTICAL to what every artifact
# emits, so two identical `#define`s of one name are a silent no-op
# regardless of which file is included first. This is the model
# D44/A-2's own check above uses (build the real TU, both real headers,
# under -Wall -Wextra -Werror) applied to a NEW cross-file identity
# obligation this lane created: lib/pcrec.h's PCREC_ENGINE_DFA/PCREC_ENGINE_VM
# `#define` text must stay byte-identical to emit_rx_abi_types' emission
# FOREVER, or whichever file is included second breaks the other. An
# unchecked identity constraint between two independently-edited files is
# this project's own named failure class (see the pcrec-check-design-lessons
# memory this lane inherited); this is the check that makes a drift loud.
if pcrec_run "$PCREC" -p rx -o "$WORKDIR/eng.c" --pattern 'a(b|c)+d' >/dev/null 2>&1; then
    printf '#include "eng.h"\n#include "pcrec.h"\nint main(void){ return (int)PCREC_ENGINE_DFA + (int)PCREC_ENGINE_VM; }\n' \
        > "$WORKDIR/eng_order1.c"
    printf '#include "pcrec.h"\n#include "eng.h"\nint main(void){ return (int)PCREC_ENGINE_DFA + (int)PCREC_ENGINE_VM; }\n' \
        > "$WORKDIR/eng_order2.c"
    ok1=1; ok2=1
    gen_cc "[ABI-NS] artifact.h before pcrec.h" "$CC" -c $GENCFLAGS -I"$WORKDIR" -I"$ROOT_DIR/lib" \
        -o "$WORKDIR/eng_order1.o" "$WORKDIR/eng_order1.c" || ok1=0
    gen_cc "[ABI-NS] pcrec.h before artifact.h" "$CC" -c $GENCFLAGS -I"$WORKDIR" -I"$ROOT_DIR/lib" \
        -o "$WORKDIR/eng_order2.o" "$WORKDIR/eng_order2.c" || ok2=0
    if [ "$ok1" -eq 1 ] && [ "$ok2" -eq 1 ]; then
        ok "[ABI-NS]: an artifact's header and lib/pcrec.h compile together in one TU in BOTH include orders (PCREC_ENGINE_DFA/PCREC_ENGINE_VM stay byte-identical across the two declaration mechanisms)"
    else
        bad "[ABI-NS]: artifact-header/pcrec.h one-TU compile FAILED (order1 ok=$ok1, order2 ok=$ok2) — PCREC_ENGINE_DFA/PCREC_ENGINE_VM have drifted apart between emit_rx_abi_types (src/gen/emit_dfa.c) and lib/pcrec.h; they must stay byte-identical #define text"
    fi
else
    bad "[ABI-NS]: could not generate the split-header fixture for the pcrec.h include-order check"
fi

# ---- D37: emitted C is self-describing about its feature set -------------
# docs/dev/decisions.md D37 / [STD1] phase A: every emitted file stamps the
# enabled set's own NAME and its EXPANDED module list, rendered from the mask
# by src/parse/enabled.c so it can never say something the compile didn't
# actually do. Whole-file checks (not `body()` — the stamp is outside any
# engine function, at the very top).
#
# [EMIT-VERB] CONVERTED 2026-09-19 (D112 item 4: read the STAMP where the fact
# has one). D37 shipped the same fact TWICE, as a `/` `* Feature set: … *` `/`
# comment and as two `#define`s, and the comment is NON-ESSENTIAL prose a
# default artifact no longer carries. The macros are the stamp and are
# emitted unconditionally, so the `.c` arms read them; the third arm below —
# "the .h must not carry the MACROS" — is unchanged and still meaningful.
#
# WHAT THIS CONVERSION COSTS, recorded rather than glossed: the `.h` arm can
# no longer assert the feature set at all by default, because the macros are
# `.c`-only by `emit_feature_macros`' own design and the comment was the `.h`'s
# only carrier. It is re-aimed at `-fcomments`, where the comment still ships,
# so the `.h`'s own half of D37 keeps a detector instead of being deleted.
if pcrec_run "$PCREC" -p rx --features std1 -o "$WORKDIR/stamp.c" --pattern 'a' >/dev/null 2>&1 \
   && pcrec_run "$PCREC" -p rx --features std1 -fcomments -o "$WORKDIR/stampc.c" --pattern 'a' >/dev/null 2>&1; then
    if grep -qF '#define PCREC_FEATURE_SET "std1"' "$WORKDIR/stamp.c" \
       && grep -qF '#define PCREC_FEATURE_MODULES "classes,modifiers"' "$WORKDIR/stamp.c"; then
        ok "D37: --features std1 stamps its name and expanded module list in the .c"
    else
        bad "D37: --features std1 did not stamp the expected macros" \
            "$(head -4 "$WORKDIR/stamp.c")"
    fi
    if grep -qF '/* Feature set: std1 (modules: classes,modifiers) */' "$WORKDIR/stampc.h" \
       2>/dev/null; then
        ok "D37: under -fcomments the paired .h carries the same stamp COMMENT"
    else
        bad "D37: under -fcomments the paired .h is missing the stamp comment"
    fi
    if grep -q 'PCREC_FEATURE_SET' "$WORKDIR/stamp.h" 2>/dev/null; then
        bad "D37: the paired .h must not carry the stamp MACROS (only the .c does)"
    else
        ok "D37: the paired .h carries no macros, so a .c that includes it defines PCREC_FEATURE_SET once"
    fi
else
    bad "D37: pcrec failed to compile 'a' under --features std1"
fi
# a bare invocation (no --features) still stamps — the resolved default,
# not silence: an unstamped artifact would be ambiguous the day the bare
# default itself changes (D37's own point, and [STD1b], 2026-08-13, is
# that day: the bare default moved from "none" to the frozen named set
# `std1` = {classes, modifiers}, so a bare invocation now stamps std1's own
# expansion). `--features none` is what now stamps "none" explicitly.
if pcrec_run "$PCREC" -p rx -o - --pattern 'a' 2>/dev/null | grep -qF '#define PCREC_FEATURE_SET "std1"'; then
    ok "D37: a bare invocation stamps the resolved default ('std1'), not nothing"
else
    bad "D37: a bare invocation's stamp is missing or wrong"
fi
if pcrec_run "$PCREC" -p rx --features none -o - --pattern 'a' 2>/dev/null | grep -qF '#define PCREC_FEATURE_SET "none"'; then
    ok "D37: --features none stamps 'none' explicitly (the escape hatch, unaffected by [STD1b])"
else
    bad "D37: --features none's stamp is missing or wrong"
fi

# ---- TS-1: the generated matcher stays usable FROM threads (D19) ---------
# D19's property for GENERATED code reduces to two mechanical facts: every
# emitted `static` is `const` — so it is .rodata with a constant initialiser,
# no lazy init and nothing to race on — and the output references no
# non-reentrant or allocating libc.
#
# Both hold TODAY by construction, and both are invisible to every other test
# in this repo. That is the exact shape this project keeps losing: a
# memoisation cache, a hoisted scratch buffer, a diagnostics counter, an
# errno-setting call, or (under D18) a selector caching its choice in a global
# would each keep the whole corpus green while quietly making the matcher
# thread-hostile. No gcc needed, so this is the cheapest guard on the board.
#
# Line 1 of every emitted file is stripped before scanning: it is the
# `/* Generated by pcrec (abi N). Pattern: ... */` comment, which echoes the user's
# pattern text verbatim, so a pattern like `malloc` or `getenv` would
# otherwise fail its own denylist.
#
# The scan is textual and does NOT strip C comments, so an emitted comment that
# merely MENTIONS one of these symbols ("no malloc here") will trip it. That is
# deliberate and the fix is to reword the comment: a denylist that silently
# tolerates its own words in some contexts is a denylist nobody can reason
# about. Narrow it consciously if you ever need to, never accidentally.
TS1_DENY='malloc|calloc|realloc|free|errno|getenv|setenv|putenv|setlocale|strtok|rand|srand|asctime|ctime|gmtime|localtime|tmpnam|strerror|atexit'

ts1_scan() { # ts1_scan <label> <file>
    local lbl="$1" f="$2" hit
    # [M4.5b] NARROWED, and narrowed CONSCIOUSLY (this file's own instruction
    # two paragraphs up): a static FUNCTION is excluded, a static OBJECT is
    # not. D19's property is "no mutable file/function-scope STATE", and a
    # function has no storage to race on — but until the VM emitter existed,
    # every emitted `static` was a table, so "static and not const" and "mutable
    # state" were the same set and the check could not tell them apart. The VM
    # artifact emits five static functions (rx_match_anchored, rx_work_init,
    # rx_unwind, rx_report_captures, rx_prefilter) and its whole mutable working set is
    # a LOCAL of the search entry, which is exactly what D19 asks for.
    #
    # The discriminator is C's declarator syntax, not a name list: a function
    # declarator has `(` with no `=`, `;` or `[` before it. So
    # `static void rx_unwind(rx_run_state *w)` is excluded and
    # `static unsigned char rx_tbl[256] = {` (S06's sabotage — a table with its
    # const dropped) still has no `(` at all and is still caught, as is anything
    # of the shape `static int rx_counter = f(0);`, where `=` precedes the `(`.
    # Validated by re-running S06 through tests/mech after the narrowing.
    hit="$(tail -n +2 "$f" | grep -nE '^[[:space:]]*static ' \
           | grep -vE ':[[:space:]]*static const ' \
           | grep -vE ':[[:space:]]*static [^=;[]*\(' | head -2)"
    if [ -n "$hit" ]; then
        bad "TS-1 [$lbl]: emitted a NON-CONST static OBJECT — generated code must have no mutable file/function-scope state (D19): $hit"
        return 1
    fi
    hit="$(tail -n +2 "$f" | grep -nE "\\b($TS1_DENY)\\b" | head -2)"
    if [ -n "$hit" ]; then
        bad "TS-1 [$lbl]: emitted code references a non-reentrant/allocating symbol: $hit"
        return 1
    fi
    return 0
}

ts1_files=0
ts1_bad=0
ts1_one() { # ts1_one <label> <pattern> [extra pcrec args...]
    local lbl="$1" pat="$2"
    shift 2
    pcrec_run "$PCREC" -p rx "$@" -o "$WORKDIR/ts1.c" --pattern "$pat" >/dev/null 2>&1 \
        || { bad "TS-1 [$lbl]: pcrec failed to compile '$pat'"; return; }
    local f
    for f in "$WORKDIR/ts1.c" "$WORKDIR/ts1.h"; do
        [ -f "$f" ] || continue
        ts1_files=$((ts1_files + 1))
        ts1_scan "$lbl $(basename "$f")" "$f" || ts1_bad=$((ts1_bad + 1))
    done
}

# every emission shape: both engines, EOL and non-EOL, both prefilter kinds,
# skip states, the degenerate never-matches path, folding, and --emit-main
ts1_one "memchr prefilter"  'needleXYZW'
ts1_one "bitmap prefilter"  '(error|warning|fatal)'
ts1_one "skip states"       '.*=.*'
ts1_one "EOL engine"        '.*=.*$'
ts1_one "attempt engine"    '^a|b' -fno-one-pass-caret
ts1_one "one-pass caret"    '^a|b'
ts1_one "fully anchored"    '^abc$'
ts1_one "never matches"     '[^\x00-\xff]'
ts1_one "case-folded"       'Hello|World' -i
ts1_one "emit-main"         'abc' --emit-main

if [ "$ts1_files" -lt 12 ]; then
    bad "TS-1: only $ts1_files emitted files scanned — the sweep is not covering the emission shapes it claims to"
elif [ "$ts1_bad" -eq 0 ]; then
    ok "TS-1: $ts1_files emitted files across 10 emission shapes — every static is const, no non-reentrant libc"
fi

# ---- [M4.4] structural checks (match_api_m4.md §11 item 9, D42.2/D44.5) ----
# rx_info.ncaps == RX_NCAPS is a BY-CONSTRUCTION invariant in this emitter
# (the initializer writes the macro's OWN NAME, never a second literal), and
# RX_NCAPS > 1 => VM (D42.2) is trivially green until [M4.5] since RX_NCAPS
# is 1 on every artifact this DFA-only emitter produces — asserted now, live
# from this commit, so a future emitter change that breaks either invariant
# fails here rather than being discovered once the VM exists.
if pcrec_run "$PCREC" -p rx -o - --pattern 'a(b|c)+d' > "$WORKDIR/m44info.c" 2>/dev/null; then
    if grep -qF '.ncaps = RX_NCAPS,' "$WORKDIR/m44info.c"; then
        ok "[M4.4]: rx_info.ncaps is written as the RX_NCAPS macro itself (structural ncaps == RX_NCAPS)"
    else
        bad "[M4.4]: rx_info.ncaps is not the RX_NCAPS macro — the ncaps==RX_NCAPS invariant is no longer structural"
    fi

    ncaps_val="$(grep -oE '^#define RX_NCAPS [0-9]+' "$WORKDIR/m44info.c" | awk '{print $3}')"
    engine_val="$(grep -oE '\.engine = [0-9]+' "$WORKDIR/m44info.c" | awk '{print $3}')"
    if [ -z "${ncaps_val:-}" ] || [ -z "${engine_val:-}" ]; then
        bad "[M4.4]: could not extract RX_NCAPS/rx_info.engine from generated output"
    elif [ "$ncaps_val" -gt 1 ] && [ "$engine_val" -ne 2 ]; then
        bad "[M4.4]: RX_NCAPS ($ncaps_val) > 1 but rx_info.engine ($engine_val) is not PCREC_ENGINE_VM (2) — RX_NCAPS>1 must imply the VM engine (D42.2)"
    else
        ok "[M4.4/M4.5b]: RX_NCAPS ($ncaps_val) > 1 => VM structural check holds — NON-VACUOUSLY since [M4.5b] (this cell had no population at all while the DFA was the only emitter; tests/codegen/run_vm_identity.sh runs it over the whole corpus)"
    fi
else
    bad "[M4.4]: pcrec failed to compile 'a(b|c)+d' for the structural NCAPS/engine checks"
fi

# ---- [M4.7c] rx_info.pattern_len — K9's API half (match_api_m4.md §5, D44.5) -
# K9 (docs/dev/known_issues.md): pcrec_compile() takes a NUL-terminated
# pattern and no length, so a pattern containing a NUL is silently truncated
# and the compile reports SUCCESS for a different, shorter pattern than the
# caller passed. `pattern_len` is the field that makes this detectable — a
# caller who independently knows the intended byte length can compare it
# against the artifact's own report. Two structural cells: an ordinary
# pattern (pattern_len is exactly the pattern's byte count) and a pattern
# whose SOURCE SPELLING is longer than what the matcher actually walks
# (`\n` is two source bytes — backslash, n — standing for one matched byte),
# so a pattern_len that quietly reported the matched-byte count instead of
# the source-byte count would pass the first cell and fail this one. The
# embedded-NUL cell itself (the K9 repro proper) cannot be expressed here —
# argv has no way to carry a NUL through to pcrec — so it lives as a direct
# library-API C probe in tests/cli/run_cli_tests.sh case16.
if pcrec_run "$PCREC" -p rx -o - --pattern 'abc' > "$WORKDIR/patlen1.c" 2>/dev/null; then
    if grep -qF '.pattern_len = 3,' "$WORKDIR/patlen1.c"; then
        ok "[M4.7c]: rx_info.pattern_len is 3 for the 3-byte pattern 'abc'"
    else
        bad "[M4.7c]: rx_info.pattern_len is not 3 for 'abc' (got: $(grep -oE '\.pattern_len = [0-9]+' "$WORKDIR/patlen1.c"))"
    fi
else
    bad "[M4.7c]: pcrec failed to compile 'abc' for the pattern_len structural check"
fi

if pcrec_run "$PCREC" -p rx -o - --pattern 'a\nb' > "$WORKDIR/patlen2.c" 2>/dev/null; then
    # source spelling is 4 bytes (a, \, n, b); the matcher itself walks 3
    # matched bytes (a, newline, b) — pattern_len must report the SOURCE
    # count, never the matched-byte count, which is the exact distinction
    # this pattern is chosen to force.
    if grep -qF '.pattern_len = 4,' "$WORKDIR/patlen2.c"; then
        ok "[M4.7c]: rx_info.pattern_len is 4 (source spelling) for 'a\\nb', not 3 (matched bytes)"
    else
        bad "[M4.7c]: rx_info.pattern_len is not 4 for 'a\\nb' (got: $(grep -oE '\.pattern_len = [0-9]+' "$WORKDIR/patlen2.c"))"
    fi
else
    bad "[M4.7c]: pcrec failed to compile 'a\\nb' for the pattern_len structural check"
fi

# ---- [K24] <prefix>_search must not be SPLIT by gcc's partial inliner -----
# This is the file's founding charter, exactly (see the header): a
# behaviour-preserving property whose absence produces ZERO signal from the
# corpus or from `make test`, and which cost a measured 1.33x on
# tests/bench/compare case (c) for three days with only a bench floor
# noticing. `emit_search_head` emits __attribute__((noclone)) to deny gcc
# -O2's partial-inlining pass the `<prefix>_search.part.0` clone; the ONLY
# symptom of that attribute going missing is throughput.
#
# TWO THINGS ABOUT THIS CHECK'S DESIGN, both learned the hard way in this repo:
#
# 1. IT COMPILES AT -O2 EXPLICITLY, not under $GENCFLAGS (which defaults to
#    -O1). Partial inlining is an -O2 pass; run at -O1 this check would pass
#    on every artifact forever, attribute or not — a green cell with no
#    population, which is the failure this directory's CLAUDE.md is about.
# 2. IT CARRIES ITS OWN CONTROL, and the control's source is INDEPENDENT of
#    what it controls. The positive asks `nm` — gcc's own output — whether a
#    clone exists; the control strips the attribute back out of the SAME
#    generated file and asserts gcc DOES clone it. Without the control, a
#    future gcc that stopped splitting (or a build where the pass is off)
#    would make the positive vacuously green and this guard would quietly
#    stop guarding. If the control fails, the check has lost its population
#    and says so, rather than reporting success.
if ! command -v nm >/dev/null 2>&1; then
    bad "[K24]: nm is unavailable — this check cannot be skipped silently (it is the only guard on the noclone lever; see docs/dev/known_issues.md K24)"
elif ! command -v "$CC" >/dev/null 2>&1; then
    bad "[K24]: no C compiler ($CC) — this check cannot be skipped silently"
elif pcrec_run "$PCREC" -p rx --no-captures -o - --pattern '(alpha|beta|gamma|delta|epsilon)' > "$WORKDIR/k24.c" 2>/dev/null; then
    # -O2 is the point, and -Werror stays so the attribute cannot be landing
    # only because nobody compiles this artifact strictly.
    K24FLAGS="-O2 -std=gnu11 -Wall -Wextra -Werror"
    # [ENG-FORM, MEASURED 2026-08-26] THE CONTROL IS THE DE-SUGARED ARTIFACT,
    # NOT THE ARTIFACT WITH ONE LINE DELETED — and that is a repair forced by a
    # measurement, not a preference.
    #
    # Until [ENG-FORM] the control was `sed '/noclone/d'` over the shipped
    # artifact, and gcc -O2 duly produced `rx_search.part.0`. After the
    # relayering it produces NONE: with the DFA scan's state held in an opaque
    # token, gcc's partial-inlining pass declines to split `rx_search` even
    # with the attribute gone. Bisected on the K24 fixture: reverting ONE
    # accessor family (accept / dead / step) back to a subscript does not bring
    # the split back, reverting ALL THREE does (with the accessor block still
    # in the TU), so it is the presence of ANY accessor call in the body that
    # suppresses it — not the block, and not any one accessor.
    #
    # A control that cannot fire is the failure this check's own header is
    # about, so it is REBUILT rather than weakened: the control is the shipped
    # artifact with the accessor calls mechanically de-sugared back to the
    # pre-[ENG-FORM] subscript spelling AND the attribute stripped. That is a
    # function of exactly the shape the K24 regression was measured on, built
    # from this artifact's own tables, and gcc splits it — so the positive arm
    # below still runs against a live pass rather than a dormant one.
    #
    # The de-sugaring is asserted to be COMPLETE (no accessor call may survive
    # in the control) so that a future emitter change which outruns this sed
    # fails HERE, naming the sed, instead of quietly turning the control off.
    # [MACPORT] NO `\|` ALTERNATION, and this is not a style change. `\|`
    # inside `\(...\)` is a GNU sed extension; BSD sed does not implement it
    # and DOES NOT ERROR — it silently matches nothing, so the de-sugaring left
    # exactly the accessor calls the `accepts`/`is_dead` rules were meant to
    # remove and the control below reported "the sed has been outrun by an
    # emitter change" when nothing had changed but the sed dialect. The two
    # `_step` rules carry no alternation and always fired, which is why the
    # residue was 4 and not an extraction failure. Spelled as one rule per
    # machine instead: identical semantics on every POSIX sed, no dialect
    # dependence, and no `-E` (which would need every literal `(` re-escaped).
    sed -e 's/__attribute__((noclone))//' \
        -e 's/rx_forward_accepts(\(rx_[a-z_]*\), \([a-z_]*\))/\1[\2]/g' \
        -e 's/rx_reverse_accepts(\(rx_[a-z_]*\), \([a-z_]*\))/\1[\2]/g' \
        -e 's/rx_forward_is_dead(\([a-z_]*\))/\1 == 65535/g' \
        -e 's/rx_reverse_is_dead(\([a-z_]*\))/\1 == 65535/g' \
        -e 's/rx_forward_step(rx_forward_next_state, \([a-z_]*\), \(.*\));/rx_forward_next_state[\1 + \2];/' \
        -e 's/rx_reverse_step(rx_reverse_next_state, \([a-z_]*\), \(.*\));/rx_reverse_next_state[\1 + \2];/' \
        -e 's/rx_forward_state \([a-z_]*_state\) =/unsigned \1 =/' \
        -e 's/rx_reverse_state \([a-z_]*_state\) =/unsigned \1 =/' \
        "$WORKDIR/k24.c" > "$WORKDIR/k24_stripped.c"
    # [landing, 2026-09-02] `grep -c` exits 1 (not 0) when it counts zero
    # matches — and zero IS the success value this check wants (a fully
    # de-sugared control has no accessor calls left) — so the old
    # one-liner's `|| echo 999` fired on every passing run too, making
    # k24_left the TWO-LINE string "0\n999" and turning the `-ne 0` test
    # below into a silent no-op ("integer expression expected" on stderr,
    # evaluated false either way). Split extraction failure from the count
    # itself: only a failed `body` extraction sets 999, and the grep's own
    # exit status is discarded (`|| true`) so k24_left is always exactly
    # one integer.
    if body "$WORKDIR/k24_stripped.c" rx_search "$WORKDIR/k24_ctl.body" >/dev/null 2>&1; then
        k24_left=$(grep -cE 'rx_(forward|reverse)_(step|is_dead|accepts|accepts_class|row|view_live|view_take)\(' \
                        "$WORKDIR/k24_ctl.body" || true)
    else
        k24_left=999
    fi

    if [ "$(grep -c '__attribute__((noclone))' "$WORKDIR/k24.c")" -lt 1 ]; then
        bad "[K24]: emitted artifact carries no __attribute__((noclone)) at all — the K24 lever has been removed from emit_search_head (docs/dev/known_issues.md K24, docs/design/backtracking_vm/k24bisect_impl/k24_fix_note.md)"
    elif ! gen_cc "K24 noclone subject" "$CC" -c $K24FLAGS -o "$WORKDIR/k24.o" "$WORKDIR/k24.c"; then
        bad "[K24]: the artifact failed to compile at -O2 -Werror: $(printf '%s' "$GEN_CC_LOG" | head -3 | tr '\n' ' ')"
    elif [ "${k24_left:-999}" -ne 0 ]; then
        bad "[K24]: the de-sugaring left ${k24_left} accessor call(s) in the CONTROL's rx_search body (or could not extract it) — the sed above has been outrun by an emitter change, and a control built from a half-de-sugared body proves nothing. Re-derive it from the shipped artifact's current accessor set (docs/design/emitter_form.md §5)"
    elif ! gen_cc "K24 noclone control" "$CC" -c $K24FLAGS -o "$WORKDIR/k24_stripped.o" "$WORKDIR/k24_stripped.c"; then
        bad "[K24]: the de-sugared CONTROL failed to compile at -O2 -Werror: $(printf '%s' "$GEN_CC_LOG" | head -3 | tr '\n' ' ')"
    else
        # [CHECKERS] U3 step 3d-C: the body is the static twin `rx__search`
        k24_clones="$(nm "$WORKDIR/k24.o" | grep -cE 'rx__?search\.(part|constprop|isra)\.[0-9]+' || true)"
        k24_ctl_clones="$(nm "$WORKDIR/k24_stripped.o" | grep -cE 'rx__?search\.(part|constprop|isra)\.[0-9]+' || true)"
        if [ "$k24_ctl_clones" -eq 0 ]; then
            bad "[K24]: the CONTROL did not fire — with the accessor calls de-sugared and __attribute__((noclone)) stripped, $CC at -O2 still emitted no rx_search clone, so this check has NO POPULATION and cannot certify the lever. Do not delete the attribute on the strength of a green run here; find out why the compiler stopped splitting first (docs/design/backtracking_vm/k24bisect_impl/k24_fix_note.md, docs/design/emitter_form.md §10.1)"
        elif [ "$k24_clones" -ne 0 ]; then
            bad "[K24]: rx_search is SPLIT at -O2 despite the noclone attribute ($(nm "$WORKDIR/k24.o" | grep -oE 'rx__?search\.[a-z]+\.[0-9]+' | paste -sd, -)) — the partial-inlining regression is back; case (c)'s D12 floor will follow"
        else
            ok "[K24]: rx_search stays monolithic at -O2 under noclone, and the de-sugared, attribute-stripped control DOES split ($k24_ctl_clones clone(s)) — the partial-inlining pass is live, so this is not a vacuous green. NOTE ([ENG-FORM]): the SHIPPED artifact is no longer splittable even without the attribute, so the attribute is belt-and-braces on today's DFA artifact and the arm that guards its presence is the emitted-attribute grep above, not this one"
        fi
    fi
else
    bad "[K24]: pcrec failed to compile '(alpha|beta|gamma|delta|epsilon)' --no-captures for the partial-inlining split check"
fi

# ---- the ABI-types block is BYTE-IDENTICAL across prefixes ---------------
# §1 of docs/spec/match_api.md states this as measured, and the D44/A-2 check
# above tests the CONSEQUENCE (two differently-prefixed headers compile in one
# TU) rather than the property itself — which a block that merely happened to
# be free of prefix-dependent CONTENT would also satisfy. This asserts the
# property directly, so an edit that leaks the prefix (or, since [M5-SEAM],
# the ENCODING) into the shared block fails here rather than at whatever
# distance the consequence first shows up.
#
# Four prefixes of different lengths and shapes, because a prefix leak that
# happened to produce equal-length text would survive a two-prefix
# comparison. The CONTROL is the whole file: it MUST differ across prefixes,
# or the extractor is returning nothing and this check is comparing two empty
# strings to each other.
abi_block() { awk '/^#ifndef PCREC_RX_ABI_H$/,/^#endif \/\* PCREC_RX_ABI_H \*\//' "$1"; }
abi_md5=""
abi_ok=1
abi_files=""
for pfx in rx foo z_9 verylongprefixname; do
    if ! pcrec_run "$PCREC" -p "$pfx" -o - --pattern 'a(b|c)+d' > "$WORKDIR/abi_$pfx.c" 2>/dev/null; then
        bad "ABI block identity: pcrec failed to compile the fixture under -p $pfx"
        abi_ok=0
        continue
    fi
    abi_files="$abi_files $WORKDIR/abi_$pfx.c"
    m="$(abi_block "$WORKDIR/abi_$pfx.c" | md5sum | cut -d' ' -f1)"
    b="$(abi_block "$WORKDIR/abi_$pfx.c" | wc -l)"
    if [ "$b" -lt 20 ]; then
        bad "ABI block identity: the extracted block under -p $pfx is $b lines — the extractor is not finding the guarded block, so any comparison below is vacuous"
        abi_ok=0
    elif [ -z "$abi_md5" ]; then
        abi_md5="$m"
    elif [ "$m" != "$abi_md5" ]; then
        bad "ABI block identity: the PCREC_RX_ABI_H block under -p $pfx differs from the -p rx one — something prefix-dependent (or encoding-dependent) leaked into the block every artifact in a TU shares, where only the FIRST copy survives the include guard"
        abi_ok=0
    fi
done
if [ "$abi_ok" -eq 1 ]; then
    # the control: whole files across prefixes must NOT be identical
    if [ "$(cat $abi_files | md5sum | cut -d' ' -f1)" \
         = "$(cat "$WORKDIR/abi_rx.c" "$WORKDIR/abi_rx.c" "$WORKDIR/abi_rx.c" "$WORKDIR/abi_rx.c" | md5sum | cut -d' ' -f1)" ]; then
        bad "ABI block identity: the four differently-prefixed WHOLE artifacts are identical too — --prefix is not reaching the emitted text at all, so the block's identity proves nothing"
    else
        ok "[M4.4/D44/A-2]: the PCREC_RX_ABI_H block is byte-identical across four prefixes (md5 $abi_md5) while the surrounding artifacts differ"
    fi
fi

# ---- [ABI-NS] universal constants unified under PCREC_*, no per-prefix alias
# D60 + addendum (docs/dev/decisions.md): the give-up code space
# (PCREC_ERR_STEPS/_FRAMES/_WORK/_FLOOR), PCREC_UNSET, the two new engine
# constants (PCREC_ENGINE_DFA/_VM, naming rx_info.engine's formerly
# number-only contract) and the nine D46 stamp bit VALUES
# (PCREC_VM_RUNG_*/PCREC_VM_STRAT_*/PCREC_VM_PRUNE_*) moved from PER-PREFIX
# spellings (<PREFIX>_ERR_STEPS etc.) into the shared PCREC_RX_ABI_H block,
# emitted ONCE and unprefixed. The deletion of the old spellings is the
# point of the change, not a side effect, so it is pinned directly: a future
# edit that re-introduces an aliased <PREFIX>_ERR_STEPS (say, for
# "backward compatibility") must fail here even though every other check in
# this file would stay green, since the old spelling would once again
# resolve to a valid macro.
if [ -f "$WORKDIR/abi_rx.c" ]; then
    # abi_rx.c is a captures-on 'a(b|c)+d' build (the fixture the ABI-block
    # loop above already produced), which selects the VM — the engine that
    # used to emit the per-prefix D46 bit constants this check also covers.
    new_names="PCREC_ERR_STEPS PCREC_ERR_FRAMES PCREC_ERR_WORK PCREC_ERR_RECURSE PCREC_ERR_FLOOR PCREC_ERR_INTERNAL PCREC_UNSET PCREC_ENGINE_DFA PCREC_ENGINE_VM PCREC_VM_RUNG_CURSOR PCREC_VM_RUNG_FRAMES_BOUNDED PCREC_VM_RUNG_FRAMES_UNBOUNDED PCREC_VM_RUNG_REVDET PCREC_VM_RUNG_COUNTER PCREC_VM_STRAT_POSSESSIVE PCREC_VM_STRAT_BACKTRACKING PCREC_VM_PRUNE_CLAMPED PCREC_VM_PRUNE_UNCLAMPED"
    # [DD-14 wave A, D71 item 1]: PCREC_ERR_RECURSE joins the universal
    # give-up code space (reserved, no producer this wave) and the count
    # below moves 16 -> 17. [DD-14 wave A commit 2]: PCREC_ERR_INTERNAL
    # (below the floor, NOT a give-up, but the SAME shared unprefixed
    # block for the SAME "one contract fact, one spelling" reason) joins
    # too, 17 -> 18.
    new_missing=""
    for n in $new_names; do
        c="$(grep -cE "^#define $n\\b" "$WORKDIR/abi_rx.c")"
        [ "$c" -eq 1 ] || new_missing="$new_missing $n(x$c)"
    done
    if [ -n "$new_missing" ]; then
        bad "[ABI-NS]: universal constant(s) not emitted exactly once in a VM artifact:$new_missing"
    else
        ok "[ABI-NS]: all 18 universal constants (give-up codes incl. PCREC_ERR_RECURSE, the below-floor PCREC_ERR_INTERNAL, UNSET, ENGINE_DFA/VM, nine D46 stamp bits) are emitted exactly once in a VM artifact"
    fi

    old_names="RX_ERR_STEPS RX_ERR_FRAMES RX_ERR_WORK RX_ERR_FLOOR RX_UNSET RX_VM_RUNG_CURSOR RX_VM_RUNG_FRAMES_BOUNDED RX_VM_RUNG_FRAMES_UNBOUNDED RX_VM_RUNG_REVDET RX_VM_RUNG_COUNTER RX_VM_STRAT_POSSESSIVE RX_VM_STRAT_BACKTRACKING RX_VM_PRUNE_CLAMPED RX_VM_PRUNE_UNCLAMPED"
    old_found=""
    for n in $old_names; do
        grep -qE "^#define $n\\b" "$WORKDIR/abi_rx.c" && old_found="$old_found $n"
    done
    if [ -n "$old_found" ]; then
        bad "[ABI-NS]: DELETED per-prefix spelling(s) still emitted (no alias, D60):$old_found"
    else
        ok "[ABI-NS]: the fourteen deleted per-prefix spellings (RX_ERR_*/RX_UNSET/RX_VM_RUNG_*/RX_VM_STRAT_*/RX_VM_PRUNE_*) do not appear anywhere in a VM artifact"
    fi
else
    bad "[ABI-NS]: no VM fixture (\$WORKDIR/abi_rx.c) available from the ABI-block loop above — cannot check the universal-constant migration"
fi

# A DFA-only ('--no-captures') artifact never had the D46 stamp bits at all
# (VM-artifacts-only, src/gen/emit_vm.c) but DOES now carry the give-up
# codes, PCREC_UNSET and the two engine constants unconditionally — the same
# "reserved but unreachable" precedent PCREC_ERR_STEPS already had before
# this lane, extended to the two new constants and the D46 bits (D60's own
# membership rule: names are part of the CONTRACT even where this artifact's
# engine cannot produce the value).
if pcrec_run "$PCREC" -p rx --no-captures -o - --pattern 'a(b|c)+d' > "$WORKDIR/abins_dfa.c" 2>/dev/null; then
    dfa_missing=""
    for n in PCREC_ERR_STEPS PCREC_ERR_FRAMES PCREC_ERR_WORK PCREC_ERR_RECURSE PCREC_ERR_FLOOR PCREC_ERR_INTERNAL PCREC_UNSET PCREC_ENGINE_DFA PCREC_ENGINE_VM PCREC_VM_RUNG_CURSOR PCREC_VM_STRAT_POSSESSIVE PCREC_VM_PRUNE_CLAMPED; do
        c="$(grep -cE "^#define $n\\b" "$WORKDIR/abins_dfa.c")"
        [ "$c" -eq 1 ] || dfa_missing="$dfa_missing $n(x$c)"
    done
    if grep -qE '^#define RX_ERR_STEPS\b|^#define RX_UNSET\b' "$WORKDIR/abins_dfa.c"; then
        bad "[ABI-NS]: a --no-captures (DFA) artifact still carries a deleted per-prefix spelling"
    elif [ -n "$dfa_missing" ]; then
        bad "[ABI-NS]: a --no-captures (DFA) artifact is missing universal constant(s) it should carry unconditionally:$dfa_missing"
    else
        ok "[ABI-NS]: a DFA-only artifact carries every universal constant (give-up codes, UNSET, ENGINE_DFA/VM, sampled D46 bits) unconditionally, and none of the deleted per-prefix spellings"
    fi
else
    bad "[ABI-NS]: pcrec failed to compile 'a(b|c)+d' --no-captures for the DFA-side universal-constant check"
fi

# ---- [M5-SEAM] EVERY RESIDUAL ENTRY IS CALLED EXACTLY AS DECLARED ---------
# docs/dev/plan.md [DD-12] (7), ruled in as a requirement by Frank: "NO
# encoding conditionals anywhere ... per-encoding inline-function headers are
# the WRONG seam for the HOT PATH and the RIGHT seam for the enumerable
# runtime-identity RESIDUE", ENFORCED BY CHECK, NOT CONVENTION — "a
# codegen-structural check that no hot-loop label calls into the encoding
# header (allowlist of named residual sites)". This is that check.
#
# WHY IT CANNOT BE A BEHAVIOUR TEST. Under the byte backend a residual entry
# is the identity or near it (`<prefix>_next_pos` returns `pos + 1`; the
# backreference compare is a memcmp), so an engine that advanced through the
# first, or INLINED the second, would MATCH IDENTICALLY and every oracle in
# this tree would stay green — while the artifact had acquired exactly the
# cross-seam coupling DD-12 (7) forbids, or lost the seam routing D58 scope
# item 3 requires. Same charter as this file's header: a property no
# correctness test can see.
#
# [M6.5.2] THE CHECK CHANGES SHAPE, because the seam gained its SECOND and
# THIRD entries and they are not like the first.
#
# [M6.6.2 wave D] THE FOURTH ENTRY, `<prefix>_back_step`, NEEDED NO CHANGE TO
# THE MECHANISM AT ALL — only fixture rows and a second exact-count guard,
# which is lookaround_design.md §4.4's own prediction and §12 P-1's falsifiable
# form of it. A lookbehind steps back `k` CHARACTERS, which is the one step in
# §3.4's shape whose answer depends on the encoding; inlining it as
# `scan_position - k` changes NO ANSWER under the byte backend and is silently
# wrong under any other, so the fixture-declared per-site count below is the
# only instrument that can see it (sabotage row S133, S109's shape one
# construct over).
#
# `<prefix>_next_pos` has no business anywhere inside the matcher:
# unanchoredness is the automaton's own self-loop, so there is no external
# advance for an engine to route through. A BACKREFERENCE COMPARE has no
# automaton representation whatsoever — forbidding the call forbids the
# construct. So "never called from an engine body" stops being the rule and
# becomes the DECLARED COUNT ZERO case of one:
#
#     the number of CALL SITES of <prefix>_<entry> inside file-scope function
#     bodies other than the entry's own definition and main() must EXACTLY
#     equal the count the FIXTURE TABLE declares.
#
# THE EXPECTATION COMES FROM THE TEST, NOT FROM THE ARTIFACT, and that is
# R32 E7/C2's whole finding about the first draft of this change. A check whose
# population is read out of the artifact's own residual declarations goes GREEN
# exactly when the thing it guards is broken: an emitter that inlines the
# compare AND drops the entry from the artifact's mask leaves nothing to
# assert, and :1013's global empty-population guard does not notice, because
# `next_pos` is unconditional and keeps it satisfied.
#
# AND THE COUNT IS A DECLARED INTEGER, NOT A COUNT OF ANYTHING. Deriving it by
# scanning the fixture's PATTERN for `\<digit>` would be a SECOND
# IMPLEMENTATION of PCRE2's octal disambiguation (backrefs_design.md §5), and
# it would get the same cells wrong that rule exists to get right: `(a)\10` is
# octal and contains ZERO backreferences, `(a)\18` is `\01` then a literal '8'
# and contains zero. Worse, a scanner and the emitter would drift in the SAME
# direction — green on an incorrect compiler. So a human wrote the integer
# beside the pattern, and every octal-ambiguous spelling is kept OUT of the
# fixture set (every fixture below uses a single-digit reference, which rule 2
# makes unconditionally a backreference).
#
# COMMENT STRIPPING IS TOKEN-LEVEL AND HAPPENS FIRST. The emitted call spans
# three physical lines and carries an intent comment on the label above it, so
# a line-level strip leaves text a count rule could satisfy from a comment
# alone. The strip removes /* */ and // regions — carrying in-comment state
# ACROSS records, since a block comment spans lines — and it runs BEFORE
# head-detection and the column-0 brace rules, because a comment can otherwise
# contain something that looks like a definition head or a `}` at column 0 and
# desynchronise the `inbody` tracking. String and character literals are
# skipped so a `/*` inside one cannot open a comment.
#
# THIS CHANGES `next_pos`'s OWN CHECK IN EXACTLY ONE DIRECTION, and saying so
# matters because it is the direction that HIDES things: today a COMMENT naming
# `<prefix>_next_pos` inside an engine body IS reported as a violation, which
# is STRICTER than this check's own stated allowlist ("a residual name may
# appear (a) in a comment"). Demonstrated before this rewrite: the shipped
# `index($0, want)` rule flags a body whose only mention is a comment. Token
# stripping brings the implementation INTO LINE with its documented contract
# rather than loosening it past one. S68 still fires either way: its sabotage
# plants a real CALL in a hot loop, and stripping comments cannot hide a call.
#
# SABOTAGES: tests/mech/sabotages/S68_residual_in_hot_loop.sh (a real call to
# next_pos in the DFA's skip loop) and S109 (the backreference compare
# inlined instead of routed through the seam). Neither changes an answer.

# residual_names <file> — the residual entry names this artifact declares.
#
# [EMIT-VERB] CONVERTED 2026-09-19, and it is a STRENGTHENING rather than a
# substitution. It used to key on the phrase "ENCODING RESIDUAL entry" in the
# entry's own doc-COMMENT, which a default artifact no longer carries (D112) —
# but the deeper point is that it never should have: the fact under test is
# which entries the artifact DECLARES, and a comment about a declaration is
# one remove from it. A check reading prose about a fact goes blind the day
# the prose moves, which is what this one did the moment the prose could be
# turned off.
#
# It now reads the DECLARATION HEADS at column 0 and SUBTRACTS the fixed
# surface — the five per-artifact entry points, their three `_in` siblings and
# `rx_info` (docs/spec/match_api.md §1/§10.4), a set unchanged since [M4.4]
# and stated in the spec rather than derived from this build. Whatever else
# an artifact declares at file scope IS a residual entry. `typedef` lines are
# excluded by name; the seam's entries are ordinary function declarations.
#
# FAILING DIRECTION, verified: the caller below asserts the extracted set
# against a per-fixture literal, and a fixture whose artifact declares nothing
# reads `[]` — which is what this check printed, 34 times, on the first run
# after the default flipped, before this conversion.
#
# [LOSS-REVIEW] candidate 1 (abi 76) SPLIT THE POPULATION IN TWO. The span
# compares and the back-step are `inline_def` entries now (src/enc/enc.h):
# `static inline`, defined in the .c, declared NOWHERE. So this function reads
# the EXPORTED residual entries only, and `inline_entries` below reads the
# inline ones off their definition heads; the caller asserts each against its
# own half of the fixture's declared set. INLINE_RESID names that half by
# entry, stated here from the seam's rule rather than read off an artifact.
INLINE_RESID="rx_span_match rx_span_match_caseless rx_back_step rx_fwd_step"   # [VLOOKBEHIND] fwd_step BY HAND (this check states its expectation from the test)
residual_names() {
    awk '
        # An EXPORTED residual entry is a plain function declaration at file
        # scope (src/enc/enc.h`s recorded reason next_pos is exported: an
        # unused static fails the harness -Werror build). Everything the
        # artifact defines for its own use is `static`, the inline residual
        # entries included; `main` and the attribute line are named.
        # [FINDALL-NEXT] I1: a residual TWIN (`<prefix>__<name>`) is emitted
        # with `static` on a line of its own, so that line marks the next
        # head as static too.
        /^static[ \t]*$/ { skip = 1; next }
        /^typedef/ || /^static/ || /^__attribute__/ || /^int main/ { next }
        /^[A-Za-z_][A-Za-z0-9_ *]*[ *][a-z_][A-Za-z0-9_]*\(/ {
            if (skip) { skip = 0; next }
            line = $0
            sub(/\(.*/, "", line)
            sub(/^.*[^A-Za-z0-9_]/, "", line)
            # THE FIXED SURFACE, BY EXACT NAME. A suffix rule was tried and
            # is WRONG: `rx_span_match` ends in `_match`, so a `_match$`
            # exclusion silently swallows a residual entry and the check
            # reports the mask SHRINKING — a false red that reads exactly
            # like the defect it exists to find. The fixture set is `rx`-
            # prefixed throughout (the `want_set` above builds `rx_<name>`),
            # so the exclusion is spelled the same way.
            if (line == "rx_search" || line == "rx_match" || line == "rx_match_caps" ||
                line == "rx_search_in" || line == "rx_match_in" ||
                line == "rx_match_caps_in" || line == "rx_info" ||
                line == "rx_next" || line == "rx_next_n") next
            # [CHECKERS] U3 step 3d-C: a twin `rx__<name>` is never exported
            # (a forward `_in` prototype of one carries no `static` of its
            # own: it inherits the earlier static declaration, C11 6.2.2p4)
            if (line ~ /^rx__/) next
            print line
        }
    ' "$1" | LC_ALL=C sort -u
}

# inline_entries <file> — the INLINE residual entries (INLINE_RESID) this
# file DEFINES, read off their `static inline` definition heads at column 0.
inline_entries() {
    awk -v names="$INLINE_RESID" '
        BEGIN { n = split(names, a, " "); for (i = 1; i <= n; i++) want[a[i]] = 1 }
        /^static inline [A-Za-z_][A-Za-z0-9_ *]*[ *][a-z_][A-Za-z0-9_]*\(/ {
            line = $0
            sub(/\(.*/, "", line)
            sub(/^.*[^A-Za-z0-9_]/, "", line)
            if (line in want) print line
        }
    ' "$1" | LC_ALL=C sort -u
}

# calls_in_bodies <file> <name> — how many TOKEN occurrences of <name> sit
# inside a file-scope function body other than <name>'s own definition and the
# artifact's `--emit-main` `main()`. Prints the count, then the offending
# lines (which the caller shows only on a mismatch).
#
# `main` is ALLOWLISTED because it is a CALLER, not an engine: DD-12 (7)'s
# rule is about the artifact's matching machinery depending on the encoding,
# and a demo `main()` doing find-all through `<prefix>_next_pos` would be the
# documented caller protocol rather than a violation of it.
#
# TOKEN, not substring: `rx_span_match` is a proper prefix of
# `rx_span_match_caseless`, so a substring rule would count every caseless call
# as a case-sensitive one and both fixtures would pass with the emitter wired
# backwards.
# [M6.6.2 wave D] AN OPTIONAL THIRD ARGUMENT, `$3`, NAMES THE FUNCTION WHOSE
# OWN BODY IS SKIPPED, defaulting to `$2`. The default IS the rule as written —
# an entry is not "called from an engine body" inside its own definition — and
# the argument exists because the fourth entry has a companion TOKEN that is
# not a function name: `<prefix>_BACK_STEP_NONE` is the sentinel, and the one
# body that legitimately mentions it besides the call sites is
# `<prefix>_back_step`'s own `return k > pos ? ... : pos - k;`. Passing the
# defining function keeps ONE exclusion rule rather than adding a second, and
# keeps the declared count equal to the call count instead of `count + 1`.
# [FINDALL-NEXT] I1: an exported residual is a forwarder to its static TWIN
# `<prefix>__<name>` (findall_iter.md §2.4), and the engine bodies call the
# twin. A twin call IS a residual call, so the count is of both tokens, and
# both definitions (the forwarder's and the twin's) are skipped. The
# iterator's STEP (`rx__step`) is allowlisted with `main`, for `main`'s
# reason: its `next_pos` advance is the documented find-all protocol run
# inside the artifact, a caller and not an engine.
calls_in_bodies() {
    awk -v want="$2" -v skipfn="${3:-$2}" '
        BEGIN { twin = want; sub(/_/, "__", twin); tskip = skipfn; sub(/_/, "__", tskip) }
        # the CALLERS (allowlisted below): main, and the iterator`s step,
        # whose advance is the find-all caller protocol main also runs; and
        # the retry`s guarded copy of the matcher, `rx__match_notempty`,
        # which repeats the matcher`s sites by construction
        function caller(f) { return f == "main" || f == "rx__step" || f == "rx__match_notempty" }
        # ---- token-level comment/literal stripping, state carried across
        # records (a /* ... */ region spans lines) ----
        function strip(s,   out, i, n, c2, c1, d) {
            out = ""; i = 1; n = length(s)
            while (i <= n) {
                if (incomment) {
                    d = index(substr(s, i), "*/")
                    if (d == 0) return out
                    i += d + 1; incomment = 0; continue
                }
                c1 = substr(s, i, 1); c2 = substr(s, i, 2)
                if (c2 == "/*") { incomment = 1; i += 2; continue }
                if (c2 == "//") return out
                if (c1 == "\"" || c1 == "'"'"'") {
                    # A STRING OR CHARACTER LITERAL IS ONE TOKEN, and its
                    # contents are not identifiers: a `/*` inside one does not
                    # open a comment, and a residual NAME inside one is not a
                    # call. Both halves matter — the first would desynchronise
                    # the comment state, the second would make a correct
                    # compiler go red on an exact count. Escapes are honoured
                    # so a literal `\"` does not end the token early.
                    i++
                    while (i <= n) {
                        if (substr(s, i, 1) == "\\") { i += 2; continue }
                        if (substr(s, i, 1) == c1) { i++; break }
                        i++
                    }
                    out = out "\"\""
                    continue
                }
                out = out c1; i++
            }
            return out
        }
        # how many TOKEN occurrences of `want` are in `s`
        function ntok(s, want,   k, cnt, before, after, pos) {
            cnt = 0; pos = 1
            while ((k = index(substr(s, pos), want)) > 0) {
                k += pos - 1
                before = (k == 1) ? "" : substr(s, k - 1, 1)
                after  = substr(s, k + length(want), 1)
                if (before !~ /[A-Za-z0-9_]/ && after !~ /[A-Za-z0-9_]/) cnt++
                pos = k + length(want)
            }
            return cnt
        }
        {
            line = strip($0)
            if (line ~ /^[A-Za-z_].*\(/ && line !~ /;[[:space:]]*$/) { head = line; next }
            if (line ~ /^\{/ && head != "") {
                fname = head
                gsub(/__attribute__\(\([^)]*\)\)/, "", fname)   # an attribute head (I1)
                sub(/\(.*/, "", fname)
                sub(/^.*[^A-Za-z0-9_]/, "", fname)
                head = ""
                # [FINDALL-NEXT] I1: a ONE-LINE body (`{ ... }`, the
                # shared block`s rx_iter_init) opens and closes here; read it and
                # stay outside, or every later file-scope line reads as body.
                if (line ~ /\}[[:space:]]*$/) {
                    if (fname != skipfn && fname != tskip && !caller(fname)) {
                        k = ntok(line, want) + ntok(line, twin)
                        if (k > 0) { total += k; hits = hits FILENAME ":" FNR ": " line "\n" }
                    }
                    fname = ""; next
                }
                inbody = 1; next
            }
            if (line ~ /^\}/) { inbody = 0; fname = ""; next }
            if (inbody && fname != skipfn && fname != tskip && !caller(fname)) {
                k = ntok(line, want) + ntok(line, twin)
                if (k > 0) { total += k; hits = hits FILENAME ":" FNR ": " line "\n" }
            }
        }
        END { print total + 0; printf "%s", hits }
    ' "$1"
}

resid_total=0
resid_bad=0
resid_files=0
resid_brefdecl=0
resid_backdecl=0
resid_fwddecl=0
while IFS=$'\t' read -r nm pat extra decl; do
    [ -n "$nm" ] || continue
    [ "$extra" = "-" ] && extra=""
    # BOTH artifact forms: split (.h carries the declaration) and
    # self-contained (the .c carries declaration AND definition).
    # shellcheck disable=SC2086
    if ! pcrec_run "$PCREC" -p rx $extra -o "$WORKDIR/$nm.c" --pattern "$pat" >/dev/null 2>&1 \
       || ! pcrec_run "$PCREC" -p rx $extra -o - --pattern "$pat" > "$WORKDIR/${nm}_sc.c" 2>/dev/null; then
        bad "[M5-SEAM] residual: pcrec failed to compile the fixture '$pat' ($extra)"
        continue
    fi
    # The DECLARED entry set, from the TEST. `decl` is a comma-separated list
    # of `<suffix>:<expected engine-body call count>` pairs.
    want_set=""
    nbref=0
    nback=0
    for pair in $(printf '%s' "$decl" | tr ',' ' '); do
        want_set="$want_set rx_${pair%%:*}"
        case "${pair%%:*}" in span_match|span_match_caseless) nbref=$((nbref + 1)) ;; esac
        case "${pair%%:*}" in back_step) nback=$((nback + 1)) ;; esac
        case "${pair%%:*}" in fwd_step) resid_fwddecl=$((resid_fwddecl + 1)) ;; esac
    done
    want_set="$(printf '%s\n' $want_set | LC_ALL=C sort -u | tr '\n' ' ')"
    # [LOSS-REVIEW] candidate 1: the declared set's EXPORTED and INLINE halves.
    want_exp=""; want_inl=""
    for w in $want_set; do
        case " $INLINE_RESID " in
            *" $w "*) want_inl="$want_inl $w" ;;
            *) want_exp="$want_exp $w" ;;
        esac
    done
    want_exp="$(printf '%s\n' $want_exp | LC_ALL=C sort -u | tr '\n' ' ')"
    want_inl="$(printf '%s\n' $want_inl | LC_ALL=C sort -u | tr '\n' ' ')"
    [ "$nbref" -gt 0 ] && resid_brefdecl=$((resid_brefdecl + 1))
    [ "$nback" -gt 0 ] && resid_backdecl=$((resid_backdecl + 1))

    for f in "$WORKDIR/$nm.h" "$WORKDIR/${nm}_sc.c"; do
        [ -f "$f" ] || continue
        got_set="$(residual_names "$f" | tr '\n' ' ')"
        resid_files=$((resid_files + 1))
        # (1) THE ARTIFACT CARRIES EXACTLY THE DECLARED ENTRIES. This is the
        # half that stops an emitter from inlining the compare AND dropping the
        # entry from the artifact's mask, which would otherwise leave the
        # count rule below with nothing to count.
        if [ "$(printf '%s' "$got_set" | tr -s ' ')" != "$(printf '%s' "$want_exp" | tr -s ' ')" ]; then
            resid_bad=$((resid_bad + 1))
            bad "[M5-SEAM/D58] '$pat' ($extra): $(basename "$f") declares exported residual entries [$got_set] where this fixture declares [$want_exp] — the encoding seam's per-artifact mask moved, or an INLINE entry ($INLINE_RESID) is declared/exported again ([LOSS-REVIEW] candidate 1, abi 76). An entry that vanishes from the mask takes its call-count check with it, which is why this is asserted from the TEST and not read off the artifact"
        fi
    done
    # (1b) [LOSS-REVIEW] candidate 1: the INLINE half is DEFINED `static
    # inline` in both .c forms (and the .h, checked above, declares none).
    for f in "$WORKDIR/$nm.c" "$WORKDIR/${nm}_sc.c"; do
        got_inl="$(inline_entries "$f" | tr '\n' ' ')"
        # shellcheck disable=SC2086
        if [ "$(echo $got_inl)" != "$(echo $want_inl)" ]; then
            resid_bad=$((resid_bad + 1))
            bad "[M5-SEAM/D58] '$pat' ($extra): $(basename "$f") defines static inline residual entries [$got_inl] where this fixture declares [$want_inl] — an inline seam entry lost its \`static inline\` (exported again: a PLT call per use under -fPIC, [LOSS-REVIEW] candidate 1) or the mask moved"
        fi
    done
    # (2) THE PER-SITE COUNT, over both artifact forms' definitions (.c).
    for pair in $(printf '%s' "$decl" | tr ',' ' '); do
        rn="rx_${pair%%:*}"
        wantn="${pair##*:}"
        resid_total=$((resid_total + 1))
        out1="$(calls_in_bodies "$WORKDIR/$nm.c" "$rn")"
        out2="$(calls_in_bodies "$WORKDIR/${nm}_sc.c" "$rn")"
        n1="$(printf '%s' "$out1" | head -1)"
        n2="$(printf '%s' "$out2" | head -1)"
        hits="$(printf '%s\n%s' "$out1" "$out2" | tail -n +2)"
        for got in "$n1" "$n2"; do
            [ "$got" = "$wantn" ] && continue
            resid_bad=$((resid_bad + 1))
            if [ "$wantn" = "0" ]; then
                bad "[M5-SEAM/DD-12(7)] '$rn' is referenced $got time(s) from an engine body in the '$pat' artifact and this fixture declares 0 — a hot path calling into the encoding residual is the derailment DD-12 (7) forbids, and it changes no answer under the byte backend, so nothing else in this tree will tell you: $(printf '%s' "$hits" | head -2 | tr '\n' ' ')"
            else
                bad "[M5-SEAM/D58] '$rn' is called $got time(s) from engine bodies in the '$pat' artifact, where this fixture declares $wantn — either the compare stopped routing through the seam (D58 scope item 3: encoding-sensitive byte arithmetic in shared emitter code is what the seam exists to prevent, and it changes no answer under the byte backend) or a call site appeared that the test did not write"
            fi
        done
    done
    # (3) [M6.6.2 wave D] THE SENTINEL IS CHECKED AT EVERY CALL SITE.
    # lookaround_design.md §4.2(3): under the byte backend the caller's
    # `scan_position < k` guard is EXACT, so `<prefix>_BACK_STEP_NONE` can
    # never come back and the comparison is dead code that changes NO ANSWER.
    # Under UTF-8 `k` characters is at least `k` bytes, so the guard still
    # soundly rejects but stops being exact, and the sentinel is what makes
    # the shape correct — which is why deleting the comparison is a row FOR
    # THE BACKEND THAT DOES NOT EXIST YET (S134) and why nothing behavioural
    # can see it. The count is the SAME declared integer as the call count,
    # because §3.4 emits exactly one sentinel check per back-step call; a
    # separate literal would be a second place to get the same fact wrong.
    #
    # `calls_in_bodies` is reused unchanged and that is the point: the
    # `#define <prefix>_BACK_STEP_NONE` sits at FILE SCOPE, so the body
    # tracking excludes it without a rule of its own, and the token rule keeps
    # `<prefix>_BACK_STEP_NONE` from being confused with `<prefix>_back_step`.
    for pair in $(printf '%s' "$decl" | tr ',' ' '); do
        [ "${pair%%:*}" = "back_step" ] || continue
        wantn="${pair##*:}"
        for af in "$WORKDIR/$nm.c" "$WORKDIR/${nm}_sc.c"; do
            got="$(calls_in_bodies "$af" "rx_BACK_STEP_NONE" "rx_back_step" | head -1)"
            [ "$got" = "$wantn" ] && continue
            resid_bad=$((resid_bad + 1))
            bad "[M5-SEAM/D58] the '$pat' artifact compares against 'rx_BACK_STEP_NONE' $got time(s) from engine bodies, where this fixture declares $wantn back-step call site(s) — every back-step call owes a sentinel check (lookaround_design.md §4.2(3)). Deleting the check changes NO ANSWER under the byte backend, where the caller's own guard is exact, so this is the only instrument that can see it"
        done
    done
    # TAB-separated: name, pattern, extra pcrec args ('-' for none), and the
    # DECLARED residual entries as `<suffix>:<engine-body call count>`. The
    # separator is a TAB precisely because every other candidate ('|', ',')
    # is regex syntax the fixture patterns need — and the count column is a
    # HUMAN-WRITTEN integer, never derived: see this block's header for the
    # `(a)\10` / `(a)\18` cells that a pattern scanner would get wrong.
    #
    # [VAR ruling, 2026-09-23] THE HEREDOC BELOW IS UNQUOTED, so a `${v}` in a
    # fixture pattern is PARAMETER EXPANSION and not pattern text — the three
    # `vars` rows write `\${v}`, which this heredoc delivers as `${v}`. The
    # first draft did not, and the script died at `v: unbound variable` under
    # `set -u`, which is the loud version of this mistake; the quiet version
    # (an unset variable expanding to nothing) is what `set -u` is on for.
    #
    # [UCP] U2: every lookbehind fixture here must STAY a lookbehind — a
    # one-character body (`(?<=b)`, `(?<=a)`) is T3's context node now and
    # calls no back_step at all (src/parse/ctxnode.c). `residlbtwo` and
    # `residlbbref` were `(?<=ab)(?<=b)c` and `(a)(?<=a)\1`; their second /
    # only lookbehind is two characters wide now, which keeps the call-site
    # count each row declares.
    # [CHECKERS] U3 step 4 (the default flip): a multi-character lookbehind
    # whose body row 2 admits is the DFA's checker product by default, which
    # calls no back_step either; the eight VM-seam rows that are such bodies
    # carry the row's deny `-fno-long-lookaround-dfa` (tuning.md §2.57) to
    # stay on the VM lowering they witness (residlbbref and residlbcall stay
    # on the VM by their backreference and call).
    #
    # [UTF-VALID] THE SUBJECT VALIDATOR `<prefix>_valid_upto` IS IN EVERY
    # ARTIFACT (next_pos's status), so every row declares it, at 0 call sites
    # where no check is compiled. The three rows below are its callers:
    # `-futf-check` under utf8 puts ONE precheck at each caller-position site
    # (the DFA's search head and unwrapped match = 2; the VM's three `_run`
    # bodies = 3), and a utf8 var-bearing artifact's `var_valid` is
    # re-spelled on it (1). Hand-written integers, the table's own rule.
    # [FINDALL-NEXT] I1: the iterator's bind (`<prefix>__bind_checks`) is
    # one more caller-position site, so the two `-futf-check` rows read 3
    # and 4.
done <<EOF
residmemchr	a(b|c)+d	--no-captures	next_pos:0,valid_upto:0
residbitmap	[ab]c[de]	--no-captures	next_pos:0,valid_upto:0
residanchor	^ab(c|d)	--no-captures	next_pos:0,valid_upto:0
residvm	a(b|c)+d	-	next_pos:0,valid_upto:0
residvmonly	(x)(a|bc)+d	--engine=vm	next_pos:0,valid_upto:0
residmain	a(b|c)+d	--emit-main	next_pos:0,valid_upto:0
residbref1	(a|b)\1	--features backrefs	next_pos:0,span_match:1,valid_upto:0
residbref3	(a)(b)\2\1\2	--features backrefs	next_pos:0,span_match:3,valid_upto:0
residbrefci	(?i:(a))(?i:\1)	--features backrefs,modifiers	next_pos:0,span_match_caseless:1,valid_upto:0
residbrefboth	(a)\1(?i:\1)	--features backrefs,modifiers	next_pos:0,span_match:1,span_match_caseless:1,valid_upto:0
residlb1	(?<=ab)c	--features lookaround -fno-long-lookaround-dfa	next_pos:0,back_step:1,valid_upto:0
residlb2	(?<=a|bc)x	--features lookaround -fno-long-lookaround-dfa	next_pos:0,back_step:2,valid_upto:0
residlb3	(?<=a|bc|def)x	--features lookaround -fno-long-lookaround-dfa	next_pos:0,back_step:3,valid_upto:0
residlbneg	(?<!ab|cd)x	--features lookaround -fno-long-lookaround-dfa	next_pos:0,back_step:2,valid_upto:0
residlbna	(?<*a|bc)x	--features lookaround -fno-long-lookaround-dfa	next_pos:0,back_step:2,valid_upto:0
residlbtwo	(?<=ab)(?<=xb)c	--features lookaround -fno-long-lookaround-dfa	next_pos:0,back_step:2,valid_upto:0
residlbbref	(a)(?<=aa)\1	--features backrefs,lookaround	next_pos:0,span_match:1,back_step:1,valid_upto:0
residlbrange	(?<=a{1,2}|bc)x	--features lookaround -fno-long-lookaround-dfa	next_pos:0,back_step:3,fwd_step:1,valid_upto:0
residlbrangeu8	(?<=a{1,2}|bc)x	--features lookaround -fno-long-lookaround-dfa -e utf8	next_pos:0,back_step:3,fwd_step:1,valid_upto:0
residlbcall	^(?:(?<h>cd)){0}(?:(?<g>(?&h)e)){0}cde(?<=(?&g))$	--features all	next_pos:0,back_step:1,valid_upto:0
residvar	^\${v}$	--features vars	next_pos:0,span_match:1,valid_upto:0
residvarci	^(?i)\${v}$	--features vars,modifiers	next_pos:0,span_match_caseless:1,valid_upto:0
residvarbref	(a)\1\${v}	--features vars,backrefs	next_pos:0,span_match:2,valid_upto:0
residutfdfa	a(b|c)+d	--no-captures -e utf8 -futf-check	next_pos:0,valid_upto:3
residutfvm	(x)(a|bc)+d	--engine=vm -e utf8 -futf-check	next_pos:0,valid_upto:4
residutfvar	^\${v}$	--features vars -e utf8	next_pos:0,span_match:1,var_valid:1,valid_upto:1
residlmwalk	[a-z]+[A-Z]	--no-captures --memfn=walk-rotated	next_pos:0,valid_upto:0
EOF
# [MEMFN] R-70 / review r444 CODE-2: `residlmwalk` is a LANDMARK-WALK fixture (RX_DFA_SCAN "landmark-walk", the
# DELEG_LMHIT site), whose byte loop the kit writes ROTATED under the lever it states (`--memfn=walk-rotated`: the
# rotated line alone, no #if; R-72's default holds it too, beside the plain #else arm S68 plants;
# `if (__builtin_expect(C, 1)) do lo++; while (C);`, pffind.c): the DD-12 (7)
# class's sibling site, the hot loop S6073's plant advances through `<prefix>_next_pos` instead of `++` (S68 plants the
# plain arm). Its own population guard: the fixture's artifacts hold the rotated walk EXACTLY once each, so a fixture
# that stopped reaching the site goes red here rather than certifying an empty loop ([MECH-REACH]).
for f in "$WORKDIR/residlmwalk.c" "$WORKDIR/residlmwalk_sc.c"; do
    nrot="$(grep -cE '^ *if \(__builtin_expect\(landmark_position < subject_length && !rx_landmark_bytes\[subject\[landmark_position\]\], 1\)\) do ' "$f" 2>/dev/null)"
    if [ "${nrot:-0}" -ne 1 ]; then
        bad "[M5-SEAM/DD-12(7)] $(basename "$f"): the landmark-walk fixture holds the rotated walk $nrot time(s), expected exactly 1 -- the fixture no longer reaches the DELEG_LMHIT site, so its next_pos:0 certifies nothing"
    else
        ok "[M5-SEAM/DD-12(7)] $(basename "$f"): the landmark-walk fixture holds the rotated walk once (the S6073 site)"
    fi
done
# THE SCOPED NON-VACUITY GUARD, EXACT AND NOT A FLOOR (R32 C2(b), and the
# final re-check's wording item 1). The GLOBAL guard below cannot serve here:
# `next_pos` is unconditional, so it stays satisfied even if every
# backref-bearing fixture were deleted, and the check would go green over an
# empty population — the diagnosed shape relocated into the fixture table.
#
# A FLOOR IS THE WRONG SHAPE FOR A CONCRETE REASON: four fixtures declare a
# bref entry, so "at least 3" passes while one of them silently loses its
# declaration — which is the population-shrinking failure the guard exists to
# catch, arriving through the guard itself. EXACT is this file's own
# convention (check_class_ports, check_class_syntax_reach).
# [VAR ruling, 2026-09-23] 5 -> 8, AND WHAT THE COUNT MEANS CHANGED WITH IT.
# The second entry pair is no longer "the backreference compare": it is the
# RUNTIME SPAN COMPARE, one pair serving a backreference AND a `${name}`
# variable, taking the reference side as a pointer and a length so both fit
# (`variables_pattern.md` §1.3's [RATIFIED] correction). The three new
# fixtures are the variable's own three shapes — case-sensitive, caseless,
# and one artifact carrying BOTH constructs, which declares `span_match:2`
# and is the cell that says the sharing is real rather than two entries with
# one name.
#
# [UTF-VALID] 8 -> 9: `residutfvar` is the utf8 variable row whose
# `var_valid` is re-spelled on the subject validator, and it declares the
# span compare its `${v}` needs like the other three variable rows.
#
# THE EXACT-NOT-FLOOR ARGUMENT IS UNCHANGED and now has a second edge: with
# two constructs feeding one entry, a floor would also let the whole VARIABLE
# half of the population vanish while the backreference half kept it
# satisfied.
if [ "$resid_brefdecl" -ne 9 ]; then
    bad "[M5-SEAM/D58]: $resid_brefdecl fixtures declare a runtime span-compare residual entry, expected EXACTLY 9 — the population this check's second entry pair is asserted over moved. Deleting a fixture row must go RED here, which is the whole reason this guard is not the global one below. Since the [VAR] ruling that pair serves BOTH a backreference and a \${name} variable, so this count spans two constructs and a floor would let either half vanish"
fi
# [M6.6.2 wave D] THE SAME GUARD FOR THE FOURTH ENTRY, WITH ITS OWN LITERAL,
# and it is a SECOND guard rather than a wider first one — lookaround_design.md
# §4.4(3) states the number here rather than leaving it to be discovered,
# because R32 C5 found "the built column gains this module's rows for free"
# asserted by nothing and a guard whose literal nobody wrote down is the same
# shape. Two reasons not to fold lookbehind fixtures into the bref count: the
# counts measure DIFFERENT THINGS, and R32's own argument against a floor
# applies WITHIN a family rather than across families.
#
# SEVEN, and every one of them is a hand-written integer beside a pattern.
# R32 C2(a)'s ruling applies here with a sharper edge than it had for
# backrefs: deriving `back_step:<n>` by counting `|` in the body would be A
# SECOND IMPLEMENTATION OF §2.5's BRANCH-SPLITTING RULE, and it would get
# `(?<=(a|bc))x` (REFUSED, one branch) and `(?<=a|bc)x` (two branches) exactly
# backwards — which are the two cells §2.5 exists to distinguish. The fixture
# set is chosen so the number is not always the same fact: `residlbtwo` is TWO
# one-branch lookbehinds and declares 2, so a reader cannot conclude that the
# column counts lookbehinds OR that it counts `|`s. It counts CALL SITES, one
# per back-step SITE: a fixed-width branch emits one, and since [VLOOKBEHIND]
# stage 1 a VARYING branch (vlookbehind.md §5.1) emits two, its nearest step
# and its far step, so `residlbrange`'s `(?<=a{1,2}|bc)x` declares 3. SEVEN
# became NINE with that fixture and its `-e utf8` twin.
# [mechtri, S-U10] `residlbcall` is the TWO-HOP call chain inside a lookbehind
# (tests/recursion/inlookaround.rxt's cell): since variable lookbehind a wrong
# `cwmin` no longer REFUSES it, it opens the pair (cwmin != cwmax) and the branch
# VARIES -- same answers, TWO back-step sites (nearest + far) instead of the
# one it declares. That count was S-U10's detector; S-U10 RETIRED at
# [VLOOKBEHIND] stage 2 with the cwmin fixpoint it planted (vlookbehind.md
# §6.2.1: a call in a lookbehind reads the group table). SEVEN/NINE became TEN.
# [VLOOKBEHIND] the candidate step's own EXACT guard (vlookbehind.md §7, W14
# plant (i)): `residlbrange` and its `-e utf8` twin are the only fixtures
# that declare `fwd_step`, and its per-site count there is the plant's one
# detector (inlining the step as `scan_position += 1` changes no answer).
if [ "$resid_fwddecl" -ne 2 ]; then
    bad "[M5-SEAM/D58]: $resid_fwddecl fixtures declare the lookbehind candidate step fwd_step, expected EXACTLY 2 — the population its per-site count is asserted over moved"
fi
# [VLOOKBEHIND] W-low's codegen detector (vlookbehind.md §7, [r3-1106
# FIXIND-5]): a varying branch's nearest start `LO_i` is a TRAILED slot write,
# `RX_SET` of `RX_SLOT_LB_LO<j>`, and nothing else writes that slot. Held in an
# untrailed write, a non-atomic lookahead that moves the cursor backward
# leaves a stale bound the exhaustion test never meets.
for f in "$WORKDIR/residlbrange.c" "$WORKDIR/residlbrangeu8.c"; do
    nset="$(grep -c 'RX_SET(RX_SLOT_LB_LO0, (ptrdiff_t)scan_position);' "$f" 2>/dev/null)"
    nraw="$(grep -Ec 'slot_values\[RX_SLOT_LB_LO[0-9]+\] *=' "$f" 2>/dev/null)"
    if [ "${nset:-0}" -ne 1 ] || [ "${nraw:-0}" -ne 0 ]; then
        bad "[VLOOKBEHIND W-low] $(basename "$f"): the nearest-start slot is written by $nset RX_SET line(s) and $nraw untrailed assignment(s), expected exactly 1 and 0 — LO_i must be trailed (vlookbehind.md §5.1b)"
    else
        ok "[VLOOKBEHIND W-low] $(basename "$f"): LO_0 is written once, trailed (RX_SET of RX_SLOT_LB_LO0), never by a raw assignment"
    fi
done
if [ "$resid_backdecl" -ne 10 ]; then
    bad "[M5-SEAM/D58]: $resid_backdecl fixtures declare a lookbehind back-step residual entry, expected EXACTLY 10 — the population this check's FOURTH entry is asserted over moved. S133 inlines the back-step as 'scan_position - k' and drops the mask OR, which changes NO ANSWER under the byte backend, so this fixture-declared per-site count is its only possible detector and a shrinking population would take the detector with it"
fi
if [ "$resid_files" -eq 0 ] || [ "$resid_total" -eq 0 ]; then
    bad "[M5-SEAM/DD-12(7)]: NO residual entry was found in any emitted artifact — this check has no population and cannot certify anything. Either the residual embed (src/enc/) stopped emitting, or its 'ENCODING RESIDUAL entry' marker moved and this check's extractor went blind"
elif [ "$resid_bad" -eq 0 ]; then
    ok "[M5-SEAM/DD-12(7)+D58]: $resid_total declared residual entr(y|ies) across $resid_files emitted surfaces, each called EXACTLY as its fixture declares ($resid_brefdecl fixtures declare a runtime span compare — backreference or \${name} variable, one entry pair since the [VAR] ruling — $resid_backdecl a lookbehind back-step, each population guarded by its own EXACT literal; comment stripping is token-level and runs before the body tracking)"
fi

# ---- [LOSS-REVIEW] candidate 1: NO INLINE SEAM ENTRY IS EXPORTED -----------
# The span compares and the back-step are `static inline` (abi 76, Frank's
# ruling 2026-10-11: "those helpers shouldn't be exported"): an exported entry
# is interposable under -fPIC, so every reference or lookbehind attempt paid a
# PLT call (docs/dev/optloop/lossreview/twintime/summary.md: the PLT is 80-87%
# of the measured gain). The text arms above read the heads; this arm asks the
# OBJECT, gcc's own answer: each fixture compiled -O2 -fPIC must define NONE
# of INLINE_RESID as a global symbol. POSITIVE CONTROL in the same object:
# `rx_next_pos` IS global, so an `nm` that lists nothing cannot pass. The
# population (byte/ucp/utf8, exact/caseless/back-step, backreference and
# variable) is EXACT. Sabotage row S825 plants the export back. The three
# lookbehind rows carry the deny `-fno-long-lookaround-dfa` since [CHECKERS] U3
# step 4 (by default their bodies are the DFA's checker product: no back-step).
nm_glob() { nm -g --defined-only "$1" 2>/dev/null | awk '{print $NF}' | sed 's/^_//'; }
exp_bad=0; exp_n=0
while IFS=$'\t' read -r nm pat extra; do
    [ -n "$nm" ] || continue
    # shellcheck disable=SC2086
    if ! pcrec_run "$PCREC" -p rx $extra -o "$WORKDIR/$nm.c" --pattern "$pat" >/dev/null 2>&1; then
        bad "[LOSS-REVIEW c1] '$pat' ($extra): pcrec refused the fixture"; exp_bad=$((exp_bad + 1)); continue
    fi
    if ! gen_cc "inline-seam export fixture $nm" "$CC" -c $GENCFLAGS -O2 -fPIC -I"$WORKDIR" \
            -o "$WORKDIR/$nm.o" "$WORKDIR/$nm.c"; then
        bad "[LOSS-REVIEW c1] '$pat' ($extra): the artifact failed to compile -O2 -fPIC: $(printf '%s' "$GEN_CC_LOG" | head -3 | tr '\n' ' ')"
        exp_bad=$((exp_bad + 1)); continue
    fi
    syms="$(nm_glob "$WORKDIR/$nm.o")"
    if ! printf '%s\n' "$syms" | grep -qx 'rx_next_pos'; then
        bad "[LOSS-REVIEW c1] '$pat' ($extra): the object exports no rx_next_pos — the positive control failed, so nm's answer cannot certify an absence"
        exp_bad=$((exp_bad + 1)); continue
    fi
    # The fixture must DEFINE one of the seam entries, inline or not (reach),
    # else it certifies nothing; whether the definition is inline is what the
    # symbol check below decides, so reach must not depend on it.
    if ! grep -Eq "^[a-z ]*(ptrdiff_t|size_t) ($(printf '%s' "$INLINE_RESID" | tr ' ' '|'))\(" "$WORKDIR/$nm.c"; then
        bad "[LOSS-REVIEW c1] '$pat' ($extra): the artifact defines none of [$INLINE_RESID] — this fixture no longer reaches the property"
        exp_bad=$((exp_bad + 1)); continue
    fi
    leak=""
    for e in $INLINE_RESID; do
        printf '%s\n' "$syms" | grep -qx "$e" && leak="$leak $e"
    done
    if [ -n "$leak" ]; then
        bad "[LOSS-REVIEW c1] '$pat' ($extra): the -fPIC object EXPORTS [$leak ] — an inline seam entry is interposable again, so the VM calls it through the PLT ([LOSS-REVIEW] candidate 1, match_api.md §3¶2)"
        exp_bad=$((exp_bad + 1))
    fi
    exp_n=$((exp_n + 1))
done <<'EOF'
expbref	(a|b)\1	--features backrefs
expbrefci	(?i:(a))(?i:\1)	--features backrefs,modifiers
expucpci	(?i:(.))(?i:\1)	--features all --ucp
exputfci	(?i:(.))(?i:\1)	--features backrefs,modifiers -e utf8
explb	(?<=ab)c	--features lookaround -fno-long-lookaround-dfa
exputflb	(?<=ab)c	--features lookaround -fno-long-lookaround-dfa -e utf8
expvar	^${v}$	--features vars
explbrange	(?<=a{1,2}|bc)x	--features lookaround -fno-long-lookaround-dfa
EOF
if [ "$exp_n" -ne 8 ]; then
    bad "[LOSS-REVIEW c1]: $exp_n of 8 inline-seam export fixtures were checked — the population moved"
elif [ "$exp_bad" -eq 0 ]; then
    ok "[LOSS-REVIEW c1]: 8 artifacts (byte/ucp/utf8; exact, caseless, back-step, candidate step; backreference and variable) compiled -O2 -fPIC export rx_next_pos and none of [$INLINE_RESID]"
fi

# ---- [M6.5-DUPNAMES] THE REFLECTION TABLE'S ORDER, READ OFF THE ARTIFACT ---
# backrefs_design.md §8.2, and R32's re-check is why this is STRUCTURAL rather
# than a behavioural `.rxt` cell.
#
# THE FACT. `rx_info.groups` is documented "sorted, bsearch-able", and with
# `(?J)` the table can now hold ADJACENT ROWS WITH EQUAL NAMES. libpcre2's own
# `PCRE2_INFO_NAMETABLE` is sorted (name ASCENDING, then number ASCENDING) —
# measured over ten patterns — and `docs/spec/match_api.md` §5.4's caller
# algorithm (bsearch, walk BACK to the run's first row, then FORWARD to the
# first participating one) selects the LOWEST-numbered participating member
# ONLY IF the within-name order is ascending. Get it backwards and the table
# encodes the "last set" rule §8.3's `"xyy"` cell rules out.
#
# WHY NOT A BEHAVIOURAL ROW. Without the tiebreak, whether the emitted order
# is wrong depends on TWO unspecified properties agreeing: `qsort`'s stability
# and the direction `Ctx.named_groups` is walked in. `mod_named_groups.c`
# PREPENDS and `emit_dfa.c` walks from the head, so on glibc (a stable merge
# sort) a name-only comparator yields DESCENDING numbers within a run — but a
# check that depends on that coincidence is not a control. Reading the order
# off the ARTIFACT depends on neither.
#
# STRICTLY increasing, not merely non-decreasing, and that is the COMPARATOR
# TOTALITY half: a comparator returning 0 for rows that differ in NUMBER would
# leave them in whatever order the sort happened to produce, and two rows equal
# in BOTH fields would be a duplicate the table must never contain. The order
# half is live exactly when a dup-name pattern is compiled; the totality half
# is exercisable on every fixture with two or more names, which is why the
# fixture set below has both kinds.
#
# SABOTAGE: S120 removes the number tiebreak from `ng_cmp_name`.
dup_bad=0; dup_files=0; dup_rows=0; dup_dupname=0
while IFS=$'\t' read -r nm feats pat; do
    [ -n "$nm" ] || continue
    if ! pcrec_run "$PCREC" -p rx --features "$feats" -o - --pattern "$pat" \
            > "$WORKDIR/$nm.c" 2>"$WORKDIR/$nm.err"; then
        bad "[M6.5-DUPNAMES] pcrec refused the fixture '$pat': $(head -1 "$WORKDIR/$nm.err")"
        dup_bad=$((dup_bad + 1)); continue
    fi
    # The emitted rows, as `<name>\t<number>` in artifact order.
    sed -n 's/^    { "\([^"]*\)", \([0-9-]*\), .*/\1\t\2/p' "$WORKDIR/$nm.c" \
        > "$WORKDIR/$nm.rows"
    n=$(grep -c . "$WORKDIR/$nm.rows" || true)
    if [ "$n" -lt 2 ]; then
        bad "[M6.5-DUPNAMES] the fixture '$pat' emitted $n reflection rows — fewer than two cannot exhibit an ORDER at all"
        dup_bad=$((dup_bad + 1)); continue
    fi
    dup_files=$((dup_files + 1)); dup_rows=$((dup_rows + n))
    if [ "$(cut -f1 "$WORKDIR/$nm.rows" | LC_ALL=C sort | LC_ALL=C uniq -d | wc -l)" -gt 0 ]; then
        dup_dupname=$((dup_dupname + 1))
    fi
    if ! out=$(awk -F'\t' '
        NR > 1 {
            if ($1 < pn || ($1 == pn && $2 <= pv)) {
                printf "row %d (%s,%s) does not strictly follow (%s,%s)\n", NR, $1, $2, pn, pv
                bad = 1
            }
        }
        { pn = $1; pv = $2 }
        END { exit bad }
    ' "$WORKDIR/$nm.rows"); then
        bad "[M6.5-DUPNAMES] '$pat': the emitted rx_group_entry rows are not STRICTLY increasing in (name, number) — $out. A caller doing match_api.md §5.4¶6's bsearch-then-walk would select the wrong member of a duplicated name's run, which is the resolution rule §8.3's \"xyy\" cell rules out"
        dup_bad=$((dup_bad + 1))
    fi
    # TAB-separated: name, features, pattern.
done <<EOF
dupA	backrefs,named-groups,modifiers	(?J)(?<z>1)(?<a>2)(?<z>3)(?<a>4)\k<a>
dupB	backrefs,named-groups,modifiers	(?J)(?<b>x)(?<a>y)(?<b>z)\k<b>
dupC	backrefs,named-groups,modifiers	(?J)(?<n>1)|(?<n>2)|(?<n>3)
dupD	named-groups	(?<zeta>a)(?<alpha>b)(?<mu>c)
dupE	named-groups	(?<a>1)(?<aa>2)(?<b>3)
EOF
if [ "$dup_files" -ne 5 ] || [ "$dup_dupname" -ne 3 ]; then
    bad "[M6.5-DUPNAMES] POPULATION: $dup_files fixtures emitted a table and $dup_dupname of them carry a DUPLICATED name, expected EXACTLY 5 and 3. The ORDER half of this check is vacuous while every name is unique — it goes live exactly when a dup-name pattern is in the set — so losing those three would leave the totality half alone"
elif [ "$dup_bad" -eq 0 ]; then
    ok "[M6.5-DUPNAMES] §8.2: $dup_rows reflection rows across $dup_files artifacts ($dup_dupname with a duplicated name) are STRICTLY increasing in (name, number), read off the ARTIFACT — so neither qsort's stability nor the declaration list's direction is being trusted"
fi

# ---- [K27] the emitted prefilter on the contract's legal NULL subject -----
# docs/spec/match_api.md §3.1: `s` may be NULL when `n == 0`. The emitted
# unanchored search body used to reach `memchr(s + pos, c, n - pos)` with
# s == NULL, pos == 0, n == 0 on exactly that input — technical UB in EMITTED
# code, which a user compiling a generated matcher under their own
# -fsanitize=undefined sees pcrec's name on (docs/dev/known_issues.md K27).
#
# This check COMPILES AND RUNS the artifact on that input. Under `make test`
# it pins the answers; under `make ubsan`/`make asan` (which run this script
# with an instrumented $GENCFLAGS and -fno-sanitize-recover) the RUN is the
# regression — that is why K27 was invisible to the battery before: the
# corpus never passes s == NULL, so the instrumented axis had nothing to see.
# The fixture pattern is chosen to take the single-escape-byte memchr arm,
# which is the arm that held the defect. Since D172 S3 `abc` is a `cover`
# artifact by default (E-find's guarded LIBC find), so the fixture runs TWICE:
# on the default build, where the contract reaches cover, and under
# --memfn=no-window-search, the pre-S3 artifact, so the old pf_memchr prefilter arm
# keeps its K27 witness (s3_report.md F-5).
for k27arm in default no-window-search; do
k27flags=""; k27tag="K27"; k27f="k27null"
if [ "$k27arm" = no-window-search ]; then k27flags="--memfn=no-window-search"; k27tag="K27 no-window-search"; k27f="k27nulld"; fi
if pcrec_run "$PCREC" -p k27 --no-captures $k27flags -o - --pattern 'abc' > "$WORKDIR/$k27f.c" 2>/dev/null; then
    if [ "$k27arm" = no-window-search ] && grep -q '_DFA_SCAN "cover"' "$WORKDIR/$k27f.c"; then
        bad "[$k27tag]: the deny arm still renders cover -- this check has lost the pre-S3 pf_memchr arm it exists to cover"
    elif ! grep -q 'memchr' "$WORKDIR/$k27f.c"; then
        bad "[$k27tag]: the fixture artifact carries no memchr prefilter at all — this check has lost the arm it exists to cover"
    else
        cat > "$WORKDIR/${k27f}_drv.c" <<K27EOF
#include <stdio.h>
#include "$k27f.c"
int main(void)
{
    printf("%d %zu\n", k27_search(NULL, 0, 0, NULL), k27_next_pos(NULL, 0, 0));
    return 0;
}
K27EOF
        if ! gen_cc "$k27tag NULL-subject driver" "$CC" $GENCFLAGS -I"$WORKDIR" \
                    -o "$WORKDIR/${k27f}_drv" "$WORKDIR/${k27f}_drv.c"; then
            bad "[$k27tag]: the NULL-subject driver failed to compile: $(printf '%s' "$GEN_CC_LOG" | head -3 | tr '\n' ' ')"
        else
            k27out="$(gen_run "$k27tag NULL subject" "$WORKDIR/${k27f}_drv" 2>&1)"; k27rc=$?
            if [ "$k27rc" -ne 0 ]; then
                bad "[$k27tag]: <prefix>_search(NULL, 0, 0, NULL) did not run cleanly (status $k27rc): $(printf '%s' "$k27out" | head -3 | tr '\n' ' ')"
            elif [ "$k27out" = "0 1" ]; then
                ok "[$k27tag]: the legal (s == NULL, n == 0) subject runs clean through the memchr prefilter and the residual entry (search 0, next_pos 1)"
            else
                bad "[$k27tag]: NULL-subject probe answered '$k27out', want '0 1' (search must report no-match; next_pos must not read s)"
            fi
        fi
    fi
else
    bad "[K27]: pcrec failed to compile the NULL-subject fixture 'abc'"
fi
done

# ---- [K27] the same contract through the PAIR ARM ([OPT-LITSCAN] S4 C3) -----
# The caseless necessary run's pair block (two leapfrogged memchr streams)
# makes every search inside its `while (pos + maxk < n)` guard, so on
# (s == NULL, n == 0) no memchr is ever reached (litscan_s4.md §2.3.4,
# r2 R2-S1). Two witnesses: `(?i)select`'s window block on a DFA artifact,
# and the K66 site's whole-run block on a VM artifact with no DFA scan.
# Under make ubsan/asan the RUN is the regression (S454 hoists a search).
for k27p in 'k27p:(?i)select' 'k27w:(x?)(?i:abcdefghijkl)\1'; do
    k27pre="${k27p%%:*}"; k27pat="${k27p#*:}"
    k27up="$(printf '%s' "$k27pre" | tr '[:lower:]' '[:upper:]')"
    # D172 S3: `(?i)select` is a fixed-width `cover` by default; its pair arm
    # is the default build's before S3, the cover row's deny (registry.md §6¶8a)
    if ! pcrec_run "$PCREC" --features all --memfn=no-window-search -p "$k27pre" -o - --pattern "$k27pat" > "$WORKDIR/$k27pre.c" 2>/dev/null; then
        bad "[K27 pair arm]: pcrec failed to compile '$k27pat'"
        continue
    fi
    if ! grep -q 'ha < pos' "$WORKDIR/$k27pre.c"; then
        bad "[K27 pair arm]: '$k27pat' carries no pair-arm block -- this check has lost the arm it exists to cover"
        continue
    fi
    cat > "$WORKDIR/${k27pre}_drv.c" <<K27PEOF
#include <stdio.h>
#include "$k27pre.c"
int main(void)
{
    ptrdiff_t caps[${k27up}_NCAPS][2];
    printf("%d\n", ${k27pre}_search(NULL, 0, 0, caps));
    return 0;
}
K27PEOF
    if ! gen_cc "K27 pair-arm driver $k27pre" "$CC" $GENCFLAGS -I"$WORKDIR" \
                -o "$WORKDIR/${k27pre}_drv" "$WORKDIR/${k27pre}_drv.c"; then
        bad "[K27 pair arm]: the NULL-subject driver for '$k27pat' failed to compile: $(printf '%s' "$GEN_CC_LOG" | head -3 | tr '\n' ' ')"
        continue
    fi
    k27pout="$(gen_run "K27 pair arm $k27pre" "$WORKDIR/${k27pre}_drv" 2>&1)"; k27prc=$?
    if [ "$k27prc" -ne 0 ]; then
        bad "[K27 pair arm]: '$k27pat' <prefix>_search(NULL, 0, 0, caps) did not run cleanly (status $k27prc): $(printf '%s' "$k27pout" | head -3 | tr '\n' ' ')"
    elif [ "$k27pout" = "0" ]; then
        ok "[K27 pair arm]: '$k27pat' runs the legal (s == NULL, n == 0) subject clean through its pair-arm block (search 0)"
    else
        bad "[K27 pair arm]: '$k27pat' NULL-subject probe answered '$k27pout', want '0'"
    fi
done

# ---- [M6.2-WORDB] the three structural rules `\b` lands with ---------------
#
# assertions_design.md §3.6.2, §3.8.3.1 and §7.2 each state a rule that NO
# CORRECTNESS TEST IN THIS TREE CAN SEE, which is this file's whole charter.
# Two of the three are memory-safety rules whose violation is UB rather than a
# wrong answer, and one is a two-sources-of-truth rule whose violation changes
# nothing until the day the two sources disagree.
#
# THE FIXTURE is `.*\b.*`, and the choice was CORRECTED by running the
# sabotage rather than by reasoning about it. It has to carry every emitted
# site at once — a class-indexed accept in BOTH machines (`facc2`/`racc2`),
# mechanism 4's seed in BOTH (`fseed`/`rseed`), and live forward AND reverse
# SKIP states, since the skip is what rule 2 is about.
#
# THAT IS NOT ENOUGH, and the first fixture (`\bx.*y\b`) had all of it and
# still made rule 2 VACUOUS. The blind writer rule 2 forbids is emitted under
# `if (!views && rd->st[K].accept)` — a COMPILE-TIME condition with TWO
# conjuncts. Removing the `!views` guard (sabotage S72) emits nothing at all
# unless the reverse skip state ALSO ACCEPTS, and `\bx.*y\b`'s does not. S72
# came back UNDETECTED on the whole suite: 0 codegen failures, 0 corpus
# failures, a check with no measured failing direction — the exact shape this
# directory's charter is about, found the only way it can be found.
#
# `.*\b.*`'s reverse skip state DOES accept, and the check now ASSERTS that
# rather than assuming it: `rx_reverse_is_accepting[K]` is read out of the artifact and
# required to be 1, so a future fixture that quietly loses the property fails
# loudly instead of passing vacuously.
WB_PAT='.*\b.*'
if gen wordb "$WB_PAT" --features all -fno-scan-edge; then
    wbb="$WORKDIR/wordb.body"

    # --- rule 1 (§3.6.2): NEVER index an accept table at `pos == n` ---------
    #
    # Two axes select an accept bit: the VIEW axis by position, the CLASS axis
    # by the next byte. At `pos == n` there IS no next byte, so the accept is
    # the view's SCALAR one. Indexing the wide table there would ask what the
    # accept is when the next byte is "whatever byte sits in that equivalence
    # class", which is meaningless — and reading `s[pos]` to get the class is
    # an out-of-bounds read in EMITTED code, K27's class.
    #
    # CHECKED TWO WAYS, because either alone is weak. (a) every `facc2` read
    # is indexed by the `cl` LOCAL and never by a subject read spelled inline,
    # so there is one named thing to guard rather than an expression to parse;
    # (b) the `pos >= n` guard, with the scalar accept inside it, appears
    # BEFORE the first `facc2` read in the body. (b) alone would pass if the
    # guard were present but the read moved above it in a later edit that also
    # moved the guard; (a) alone would pass if `cl` were computed at `pos ==
    # n`.
    # The table's own DECLARATION line matches the same grep and is not a
    # read, so it is dropped first -- an exclusion worth spelling out, since
    # forgetting it is a check that fails on its own subject rather than on a
    # defect.
    # [ENG-FORM] ONE SPELLING NOW, WHICH IS THE POINT. [OPT-3] left this rule
    # accepting two index spellings — `[st + cl]` premultiplied and
    # `[st * <ncls> + cl]` indexed — because the loop wrote the arithmetic
    # itself. The arithmetic moved into the machine's accessor block, so every
    # read in the BODY is `<p>_forward_accepts_class(<table>, <token>, <cl>)`
    # whatever the table form, and this rule now pins one shape.
    #
    # A THIRD ASSERTION COMES FREE and is made below: no raw SUBSCRIPT of the
    # wide accept table may appear in the body at all. That is the token-leak
    # check (docs/design/emitter_form.md §9.2) — an emitted `tbl[st + cl]`
    # outside the accessor block is the representation escaping, and it is
    # exactly what this grep would otherwise silently tolerate.
    F2OK='rx_forward_accepts_class\(rx_forward_is_accepting_by_class, [a-z_]+, forward_class\)'
    grep 'rx_forward_accepts_class(rx_forward_is_accepting_by_class' "$wbb" > "$WORKDIR/f2reads"
    f2lines=$(grep -c . "$WORKDIR/f2reads" || true)
    f2bad=$(grep -cvE "$F2OK" "$WORKDIR/f2reads" || true)
    guard_ln=$(grep -n '^        if (scan_position >= subject_length) {$' "$wbb" | head -1 | cut -d: -f1)
    first_f2=$(grep -n 'rx_forward_accepts_class(rx_forward_is_accepting_by_class' "$wbb" \
               | head -1 | cut -d: -f1)
    scalar_in_guard=$(sed -n "${guard_ln:-0},$((${guard_ln:-0} + 2))p" "$wbb" \
                      | grep -c 'rx_forward_accepts(rx_forward_is_accepting,' || true)
    # [ENG-FORM] the token-leak arm: the BODY may not subscript either accept
    # table directly. The accessor block is emitted ABOVE the function and is
    # therefore not in `.body`; the tables' own DECLARATION lines are, and are
    # excluded by name -- forgetting that exclusion is a check that fails on
    # its own subject rather than on a defect (rule 1's own note above).
    f2leak=$(grep -E 'rx_(forward|reverse)_is_accepting(_by_class)?\[' "$wbb" \
             | grep -cv '^ *static const' || true)
    if [ "$f2lines" -lt 1 ]; then
        bad "[M6.2-WORDB rule 1]: '$WB_PAT' emitted no class-indexed accept at all — the fixture no longer exercises §3.6, so this rule has no population"
    elif [ "${f2leak:-0}" -ne 0 ]; then
        bad "[M6.2-WORDB rule 1 / ENG-FORM]: the emitted body subscripts an accept table directly ($f2leak line(s)) instead of going through the machine's accessor — the opaque state token is leaking its representation into the loop (docs/design/emitter_form.md §9.2):"
        grep -nE 'rx_(forward|reverse)_is_accepting(_by_class)?\[' "$wbb" | grep -v ': *static const' >&2
    elif [ "$f2bad" -ne 0 ]; then
        bad "[M6.2-WORDB rule 1]: $f2bad of $f2lines class-indexed accept reads are not indexed by the 'cl' local; a read that computes its own class is a read this check cannot prove is guarded:"
        grep -vE "$F2OK" "$WORKDIR/f2reads" >&2
    elif [ -z "$guard_ln" ] || [ -z "$first_f2" ] || [ "$guard_ln" -ge "$first_f2" ]; then
        bad "[M6.2-WORDB rule 1]: the 'if (pos >= n)' guard is at line ${guard_ln:-MISSING} and the first class-indexed accept at line ${first_f2:-MISSING} — the guard must come FIRST, or the emitted loop reads s[pos] at pos == n"
    elif [ "$scalar_in_guard" -lt 1 ]; then
        bad "[M6.2-WORDB rule 1]: the 'pos >= n' arm does not read the SCALAR accept table, so the end-of-subject accept is being dropped rather than taken from the view (§3.6.2)"
    else
        ok "[M6.2-WORDB rule 1] (§3.6.2, [ENG-FORM] §9.2): all $f2lines class-indexed accept reads go through the machine's accessor with the guarded 'cl' local, the 'pos >= n' arm takes the SCALAR accept before any of them, and the body subscripts no accept table directly — no accept table is indexed at pos == n and the token does not leak"
    fi

    # --- rule 2 (§3.8.3.1): every `match_start_position` writer at the reverse boundary ---
    #
    # THE INVARIANT: no `match_start_position` is recorded at `pp == startpos` except through
    # the context-indexed accept. The design states it as an invariant rather
    # than a patch for a specific reason — there is MORE THAN ONE WRITER. The
    # loop-top one is obvious; the reverse SKIP's is not, and it is worse than
    # it looks: `emit_dfa.c`'s `if (!eol && rd->st[K].accept)` is a
    # COMPILE-TIME condition on whether to EMIT the line, so what would land
    # in the artifact is a BARE, UNCONDITIONAL `match_start_position = pp;` inside the skip
    # block with no runtime test to fail.
    #
    # So the check enumerates EVERY `match_start_position` assignment in the body and
    # requires each to be conditioned on an accept read — on its own line or
    # on the one above it, which is where the boundary arm's two-line ternary
    # puts it. A bare assignment fails no matter which writer emitted it,
    # which is what makes this an invariant check rather than a check of the
    # one site somebody remembered.
    #
    # THE FIXTURE HAS A LIVE REVERSE SKIP (`rx_reverse_stay<K>`), asserted below: without
    # one this rule would pass on an artifact that has no second writer to get
    # wrong.
    rskips=$(grep -c 'rx_reverse_stay[0-9]*\[subject\[rewind_position - 1\]\]' "$wbb" || true)
    # THE NON-VACUITY ASSERTION. Read the reverse skip state's index out of
    # its own emitted loop, then that state's SCALAR accept out of the
    # artifact's `rx_reverse_is_accepting[]`. Both come from the artifact; neither is typed
    # here, so a fixture change cannot silently drop the property.
    rskip_k=$(grep -oE 'rx_reverse_stay[0-9]+\[subject\[rewind_position - 1\]\]' "$wbb" | head -1 \
              | grep -oE '[0-9]+' | head -1)
    # [OPT-3] THE ACCEPT INDEX IS READ OFF THE EMITTED GUARD, not computed
    # here. `rx_reverse_stay<K>` is named for the STATE INDEX (it matches the
    # legend), but the loop's own guard compares `reverse_state` against the
    # value that state has IN THIS ARTIFACT'S ENCODING — the index under the
    # indexed table form, the index times the class count under the
    # pre-multiplied one — and that value is exactly the subscript
    # `rx_reverse_is_accepting[]` is indexed by in the same artifact. Taking it
    # from the guard keeps this check's own discipline ("both come from the
    # artifact; neither is typed here") across both table forms, and keeps it
    # from re-deriving a stride it would then have to keep in step.
    rskip_ix=$(awk -v k="${rskip_k:-}" '
        /reverse_state == [0-9]+/ { match($0, /reverse_state == [0-9]+/);
                                    g = substr($0, RSTART + 17, RLENGTH - 17) }
        $0 ~ ("rx_reverse_stay" k "\\[subject\\[rewind_position - 1\\]\\]") && g != "" { print g; exit }
    ' "$wbb")
    rskip_acc=$(sed -n '/static const unsigned char rx_reverse_is_accepting\[/,/};/p' "$wbb" \
                | tr -d ' \n' | sed 's/.*={//; s/};.*//' \
                | cut -d, -f$((${rskip_ix:-0} + 1)))
    # `size_t match_start_position = (size_t)-1;` is the DECLARATION, not a record of a
    # match start, and is excluded by name rather than by pattern-matching
    # around it.
    sf_total=$(grep 'match_start_position = ' "$wbb" | grep -cv 'size_t match_start_position = ' || true)
    sf_bad=$(awk '
        /match_start_position = / && !/size_t match_start_position = / {
            # `racc` was how the accept table was spelled before [M6-READ]; the
            # two tables are now rx_reverse_is_accepting[] and
            # rx_reverse_is_accepting_by_class[], and matching on the shared
            # substring keeps this blind to which of the two a writer reads --
            # which is the property the rule wants.
            if ($0 !~ /reverse_is_accepting/ && prev !~ /reverse_is_accepting/) { print NR": "$0; n++ }
        }
        { if ($0 !~ /^[[:space:]]*$/) prev = $0 }
        END { exit 0 }
    ' "$wbb")
    nsf_bad=$(printf '%s' "$sf_bad" | grep -c . || true)
    if [ "$rskips" -lt 1 ]; then
        bad "[M6.2-WORDB rule 2]: '$WB_PAT' emitted no reverse skip loop, so the second, blind match_start_position writer §3.8.3.1 is about cannot be present — this rule would pass vacuously"
    elif [ "${rskip_acc:-0}" != "1" ]; then
        bad "[M6.2-WORDB rule 2]: '$WB_PAT's reverse skip state $rskip_k does NOT accept (rx_reverse_is_accepting[${rskip_ix:-?}] = ${rskip_acc:-unread}), so the blind writer is gated off by its OTHER compile-time conjunct and no sabotage of the guard can emit it. This rule would pass vacuously — which is exactly how sabotage S72 first came back UNDETECTED. Pick a fixture whose reverse skip state accepts."
    elif [ "$sf_total" -lt 2 ]; then
        bad "[M6.2-WORDB rule 2]: only $sf_total match_start_position writers in the body; the boundary arm and the interior read are both expected"
    elif [ "$nsf_bad" -ne 0 ]; then
        bad "[M6.2-WORDB rule 2]: $nsf_bad match_start_position writer(s) are not conditioned on an accept read. A bare 'match_start_position = pp;' at pp == startpos records a match start whose leading \\b/\\B was never evaluated against s[startpos-1]:"
        printf '%s\n' "$sf_bad" >&2
    else
        ok "[M6.2-WORDB rule 2] (§3.8.3.1): all $sf_total match_start_position writers are conditioned on an accept read, with $rskips reverse skip loop(s) present AND skip state $rskip_k ACCEPTING (rx_reverse_is_accepting[${rskip_ix:-?}] = 1) — so the second, blind writer really would be emitted here if its guard were removed"
    fi

    # --- rule 2b: the boundary accept is ATTACHED TO THE BREAK (R30 N9) -----
    #
    # The reverse loop has TWO exits — the boundary and the dead state — and
    # an accept placed after the loop would run on BOTH: on the dead-state
    # exit it would record `match_start_position` at a position the walk never reached (a
    # WRONG ANSWER, worse than a lost match) and index the accept table with a
    # NEGATIVE state (out-of-bounds, K27's class). So the context-indexed
    # boundary read must sit INSIDE the `pp <= startpos` arm, and there must
    # be no accept read after the loop closes.
    b_arm=$(grep -n 'if (rewind_position <= search_from) {' "$wbb" | head -1 | cut -d: -f1)
    b_read=$(grep -n 'rx_reverse_byte_class\[subject\[search_from - 1\]\]' "$wbb" | head -1 | cut -d: -f1)
    # [ENG-FORM] ONE DEAD-STATE SPELLING. [OPT-3] left two — the indexed form
    # tested the sign bit, the pre-multiplied one compared against the reserved
    # cell 65535 — and the loop had to spell whichever its machine took. Both
    # live in `<p>_reverse_is_dead` now, so the loop asks one question. What
    # rule 2b pins is WHERE the boundary's context read sits relative to the
    # loop's OTHER exit, which is the same exit either way.
    b_dead=$(grep -n 'if (rx_reverse_is_dead(reverse_state)) break;' "$wbb" | head -1 | cut -d: -f1)
    if [ -z "$b_arm" ] || [ -z "$b_read" ] || [ -z "$b_dead" ]; then
        bad "[M6.2-WORDB rule 2b]: could not locate the boundary arm (${b_arm:-MISSING}), its context read (${b_read:-MISSING}) or the dead-state exit (${b_dead:-MISSING}) in the emitted reverse loop"
    elif [ "$b_read" -le "$b_arm" ] || [ "$b_read" -ge "$b_dead" ]; then
        bad "[M6.2-WORDB rule 2b]: the s[startpos-1] context read is at line $b_read, outside the 'pp <= startpos' arm (line $b_arm) and its window before the dead-state exit (line $b_dead). R30 N9: an epilogue below the loop runs on the dead-state exit too"
    else
        ok "[M6.2-WORDB rule 2b] (R30 N9): the reverse boundary's context-indexed accept is ATTACHED to the 'pp <= startpos' break (line $b_read, inside the arm at $b_arm), not peeled below a loop whose other exit is a dead state at $b_dead"
    fi
fi

# --- rule 3 (§7.2 item 3): ONE word-set spelling per artifact --------------
#
# "Whatever `\w` means, `\b` must agree with", and the only way to guarantee
# that is ONE definition with two readers. A second copy of the word bitmap in
# an artifact would change no answer on the day it landed and would drift on
# some later day when one copy is regenerated — this project's recorded
# check-design failure in its purest form.
#
# The DFA path has no word table at all (the set is folded into the byte
# equivalence class map), so the population is the VM artifact, where `\w` and
# `\b` both go through the class pool. `(\b\w+\b)` uses both in one pattern,
# and the pool interns by CONTENT, so agreement means literally one table.
if pcrec_run "$PCREC" -p rx --features all --engine=vm -o "$WORKDIR/wordset.c" \
        --pattern '(\b\w+\b)' >/dev/null 2>&1; then
    # The word set is 63 members: [0-9A-Za-z_]. Its first eight bitmap bytes
    # are unmistakable and are what a duplicate would repeat.
    nwordtab=$(grep -c '  0,   0,   0,   0,   0,   0, 255,   3,' "$WORKDIR/wordset.c" || true)
    # THE DISCRIMINATOR, and its first two drafts were both blind — see the
    # note above the third assertion below. Extract every byte-set MEMBERSHIP
    # TEST in the artifact (the class kit's four byte-test spellings: bitmap read,
    # unsigned range subtract, ascii-fold or-mask compare ([FORM-CHAR]),
    # singleton compare), normalise away the subject-byte expression each is
    # applied to, and count the DISTINCT ones. `(\b\w+\b)` asks the same
    # question — is this byte a word character — in three places, so a correct
    # artifact has exactly ONE distinct test. (The word set can never BE a
    # fold pair, so the fold alternative below is enumeration-completeness,
    # not a live arm on this fixture.)
    ndistinct=$(grep -oE '\(rx_class_bitmap[0-9]+\[\(subject\[[^]]*\]\) >> 3\] >> \(\(subject\[[^]]*\]\) & 7\)\) & 1|\(unsigned\)\(subject\[[^]]*\] - [0-9]+\) <= [0-9]+u|\(subject\[[^]]*\] \| 0x20\) == [0-9]+|subject\[[^]]*\] == [0-9]+' \
                "$WORKDIR/wordset.c" | sed 's/subject\[[^]]*\]/B/g' | LC_ALL=C sort -u | grep -c . || true)
    #
    # TWO ASSERTIONS, and the SECOND one took three tries — each earlier draft
    # was measured blind by running sabotage S75 rather than by reasoning:
    #
    #   draft 1: "exactly one copy of the word bitmap". Catches a literal
    #            duplicate. Does NOT catch `\b` reading a DIFFERENT set, which
    #            leaves exactly one word bitmap (from `\w`) and passes.
    #   draft 2: "exactly one class TABLE in the artifact". Does not catch it
    #            either, because a set that happens to be a contiguous RANGE
    #            (the digit set is [0-9]) compiles to a subtract-and-compare
    #            and emits no table at all — so the count stays 1.
    #   draft 3: exactly one distinct MEMBERSHIP TEST, normalised over the
    #            byte expression it is applied to. That is the property the
    #            rule is actually about — `\b` and `\w` asking ONE question —
    #            and it is blind to which of `vm_cls_test`'s three shapes the
    #            set compiles into.
    if [ "$nwordtab" -lt 1 ]; then
        bad "[M6.2-WORDB rule 3]: '(\\b\\w+\\b)' emitted no word bitmap at all — the fixture no longer exercises §7.2, so this rule has no population"
    elif [ "$nwordtab" -ne 1 ]; then
        bad "[M6.2-WORDB rule 3]: $nwordtab copies of the word bitmap in one artifact ($nk class tables total). \\b and \\w must READ ONE TABLE (§7.2 item 3); two copies agree today and drift the day one is regenerated"
    elif [ "$ndistinct" -lt 1 ]; then
        bad "[M6.2-WORDB rule 3]: no byte-set membership test found in '(\\b\\w+\\b)'s artifact at all — the extractor has stopped matching the emitted shapes, so this assertion is measuring nothing"
    elif [ "$ndistinct" -ne 1 ]; then
        bad "[M6.2-WORDB rule 3]: $ndistinct DISTINCT byte-set membership tests in '(\\b\\w+\\b)'s artifact, want 1. The pattern asks 'is this byte a word character' in three places; more than one distinct test means \\b resolved to a DIFFERENT set than \\w — §7.2 item 3's failure in its other direction: whatever \\w means, \\b must agree with"
    else
        ok "[M6.2-WORDB rule 3] (§7.2 item 3): '(\\b\\w+\\b)' emits exactly ONE word bitmap and exactly ONE distinct membership test — \\b and \\w read the same pcrec_cls_word_esc through the same pool, in both directions (no duplicate, and no divergence)"
    fi
else
    bad "[M6.2-WORDB rule 3]: pcrec failed to compile the one-word-set fixture '(\\b\\w+\\b)'"
fi

# =========================================================================
# [M6.2 WAVE E] `\K` — assertions_design.md §6.3's THREE RULES, structurally
# =========================================================================
#
# WHAT THESE ASSERT THAT NO CORPUS CAN. §6.3 rule 1 is a provenance rule:
# `caps[0][0]` on a `\K` artifact must come FROM THE VM, and the number it
# must NOT come from is the prefilter's span start — which under the hybrid is
# the REVERSE PASS's answer. On most cells the two agree, so a corpus catches
# a violation only where they differ; the emitted text either reads slot 0 or
# it does not, and that is what is checked here.
#
# `\K` IS VM-FORCED, so a `\K` pattern never HAS a DFA artifact and rule 3's
# DFA half cannot be checked on one. It is checked the other way round: a
# `\K`-FREE artifact's entries and caps_out must be the pre-wave text,
# character for character. That is also the whole byte-identity claim of this
# wave, stated where it is cheap — the emitter reads `v.nkreset` at exactly
# ONE site, so "a `\K`-free pattern pays nothing" is a claim about one
# predicate rather than the multi-site construction waves B, C and D each had
# to build a full corpus gate for. (The corpus-wide measurement was taken once
# against the genuine PRE-WAVE COMPILER — a reference sharing no sources with
# the subject, which is strictly stronger than a knob build and is what wave
# D's own knob-placement finding argues for. The numbers are in the wave's
# plan row.)
#
# The sabotage is tests/mech/sabotages/S85_kreset_caps_from_prefilter.sh, and
# it is R30 C3's: make the emitted `\K` artifact take `caps[0][0]` from the
# prefilter's span. Rule 1 below goes red on it.

# --- rule 1: a \K artifact's caps[0][0] comes from the trailed slot --------
if pcrec_run "$PCREC" -p rx --features assertions,match-start-reset -o "$WORKDIR/kres.c" --pattern 'a\Kb' >/dev/null 2>&1; then
    # The whole of the emitted caps_out, so both the presence of the \K form
    # and the ABSENCE of the plain one are read from the same text.
    # [CC-DIFF] STEP 1(a): on a FRAMELESS artifact (this one — 'a\Kb' pushes no
    # resume frame) the function header carries an extra
    # `inline __attribute__((always_inline))` before its return type, so the
    # anchor allows that prefix optionally rather than assuming `static void`
    # is the whole of it — a rigid anchor is exactly the "extractor stops
    # matching the emitted shape" failure this rule's own `bad` message names.
    awk '/^static (inline __attribute__\(\(always_inline\)\) )?void rx_report_captures\(/,/^}/' "$WORKDIR/kres.c" > "$WORKDIR/kres.capsout"
    if [ ! -s "$WORKDIR/kres.capsout" ]; then
        bad "[M6.2-KRESET rule 1]: could not extract rx_report_captures from the 'a\\Kb' artifact — the extractor has stopped matching the emitted shape, so this rule is measuring nothing"
    elif ! grep -q 'run->slot_values\[0\] != PCREC_UNSET' "$WORKDIR/kres.capsout"; then
        bad "[M6.2-KRESET rule 1]: 'a\\Kb's caps_out does not read the trailed \\K slot at all. §6.3 rule 1: caps[0][0] on a \\K pattern comes from the VM, never from the prefilter's span start (which is the REVERSE PASS's answer)"
    elif grep -qE '^ *capture_spans\[0\]\[0\] = \(ptrdiff_t\)match_start;' "$WORKDIR/kres.capsout"; then
        bad "[M6.2-KRESET rule 1]: 'a\\Kb's caps_out still contains the unconditional 'caps[0][0] = (ptrdiff_t)start;'. That is the prefilter's span start — the pre-\\K start — and writing it out reports where matching BEGAN where PCRE2 reports where the last \\K was crossed"
    elif grep -qE '^ *slot_values\[0\] = ' "$WORKDIR/kres.c"; then
        # ORDERED BEFORE the missing-RX_SET branch below, because a DIRECT
        # write satisfies "no RX_SET" too and the specific diagnosis is the
        # useful one. Measured: sabotage S86 lands here.
        bad "[M6.2-KRESET rule 1]: 'a\\Kb' writes slot_values[0] DIRECTLY rather than through RX_SET. The macro is what records the old value on the trail, so a direct write cannot be undone when a backtrack passes back over it — '(?:a\\K|ax)c' on \"axc\" is the cell that then reports (1,3) instead of (0,3)"
    elif ! grep -q 'RX_SET(RX_SLOT_WHOLE_START, (ptrdiff_t)scan_position)' "$WORKDIR/kres.c"; then
        bad "[M6.2-KRESET rule 1]: 'a\\Kb' emits no trailed write to slot 0 — caps_out reads a slot nothing ever fills, so every match reports the fallback and the construct is inert"
    else
        ok "[M6.2-KRESET rule 1] (§6.3): 'a\\Kb's caps[0][0] comes from the TRAILED slot 0 and the unconditional 'caps[0][0] = start' (the prefilter's, i.e. the reverse pass's, span start) is GONE from its caps_out — both directions, in one artifact"
    fi
else
    bad "[M6.2-KRESET rule 1]: pcrec failed to compile the fixture 'a\\Kb'"
fi

# --- rule 1b: a \K-FREE artifact keeps the pre-wave caps_out ---------------
#
# THE SAME TEXT, PINNED AS A LITERAL, and that is deliberate rather than lazy:
# an assertion written as "does not contain the \K form" would pass on an
# emitter that had rewritten the line into some third shape. The two lines
# below are what the emitter produced BEFORE this wave, quoted here so the
# check has a source independent of the emitter it checks.
if pcrec_run "$PCREC" -p rx --engine=vm -o "$WORKDIR/nok.c" --pattern '(a)(b)' >/dev/null 2>&1; then
    # [CC-DIFF] STEP 1(a): same optional-attribute-prefix anchor as rule 1
    # above — a \K-free VM artifact with no RX_PUSH is frameless too.
    awk '/^static (inline __attribute__\(\(always_inline\)\) )?void rx_report_captures\(/,/^}/' "$WORKDIR/nok.c" > "$WORKDIR/nok.capsout"
    if [ ! -s "$WORKDIR/nok.capsout" ]; then
        bad "[M6.2-KRESET rule 1b]: could not extract rx_report_captures from the \\K-free VM artifact"
    elif ! grep -qF '    capture_spans[0][0] = (ptrdiff_t)match_start;' "$WORKDIR/nok.capsout" \
      || ! grep -qF '    capture_spans[0][1] = (ptrdiff_t)match_start + match_length;' "$WORKDIR/nok.capsout"; then
        bad "[M6.2-KRESET rule 1b]: the \\K-free VM artifact '(a)(b)' no longer emits the pre-wave caps_out body verbatim. Wave E's claim is that a \\K-free pattern pays NOTHING for \\K, and the emitter reads v.nkreset at exactly one site — this is that site"
    elif grep -q 'PCREC_UNSET' "$WORKDIR/nok.capsout"; then
        bad "[M6.2-KRESET rule 1b]: the \\K-free VM artifact's caps_out mentions PCREC_UNSET — the \\K arm is being emitted for a pattern with no \\K in it"
    else
        ok "[M6.2-KRESET rule 1b]: a \\K-FREE VM artifact emits the pre-wave caps_out body character for character (the two lines are pinned as literals here, so a rewrite into a third shape fails too) — wave E's byte-identity claim at its one emitter decision point"
    fi
else
    bad "[M6.2-KRESET rule 1b]: pcrec failed to compile the \\K-free VM fixture '(a)(b)'"
fi

# --- rule 3: the match-here entries -----------------------------------------
#
# §6.3 rule 3 says the match-here entry must filter on the PRE-\K start and
# return the CONSUMED length. On the VM — the only engine a \K pattern can
# reach — BOTH are structural rather than computed, and this asserts the
# structure rather than the answers (tests/assertions/run_kreset_diff.sh §2
# asserts the answers, against libpcre2):
#
#   the filter   there is none, and there must be none. The entry calls
#                <prefix>_match_impl at ctx->pos directly, so "anchored at the
#                requested position" is a property of the call. A
#                `caps[0][0] != ctx->pos` test appearing here would be the
#                DFA's shape imported into the VM's, which is exactly the
#                confusion R30 E8 corrected.
#   the return   `return r;` — match_impl's own `pos - ctx->pos`, computed
#                from positions. A `caps[0][1] - caps[0][0]` here would be the
#                post-\K length, and a D38 callout advancing by it would never
#                move on 'ab\K'.
#
# [DD-14.FB] THE ENTRY IS NOW A WRAPPER, AND THIS RULE FOLLOWS THE MECHANISM
# RATHER THAN THE OLD SHAPE. `<prefix>_match` binds its working storage and
# calls a static `<prefix>_match_run`, which is what calls
# `<prefix>_match_anchored`; `<prefix>_match_in` is the same body with the
# caller's storage. So the thing rule 3 is ABOUT — "this entry reaches the
# anchored implementation directly, never through <prefix>_search" — now spans
# two functions, and the extraction spans both. Two assertions are ADDED
# rather than relaxed while doing it: neither function may call
# `<prefix>_search`, and the `_in` sibling must reach the same implementation,
# because an entry that routed only ONE of its two spellings through the
# search loop would reintroduce the filter for exactly the callers who used
# that spelling.
if pcrec_run "$PCREC" -p rx --features assertions,match-start-reset -o "$WORKDIR/kent.c" --pattern 'a\Kb' >/dev/null 2>&1; then
    awk '/^ptrdiff_t rx_match\(const rx_ctx \*ctx\)/,/^}/' "$WORKDIR/kent.c" > "$WORKDIR/kent.match"
    # [CC-DIFF] STEP 1(a): same optional-attribute-prefix anchor — 'a\Kb' is
    # frameless, so rx_match_run carries the always_inline prefix too.
    awk '/^static (inline __attribute__\(\(always_inline\)\) )?ptrdiff_t rx_match_run\(const rx_ctx \*ctx/,/^}/' "$WORKDIR/kent.c" >> "$WORKDIR/kent.match"
    awk '/^ptrdiff_t rx_match_in\(const rx_ctx \*ctx/,/^}/' "$WORKDIR/kent.c" > "$WORKDIR/kent.matchin"
    if [ ! -s "$WORKDIR/kent.match" ] || [ ! -s "$WORKDIR/kent.matchin" ]; then
        bad "[M6.2-KRESET rule 3]: could not extract rx_match from the 'a\\Kb' artifact"
    elif grep -q 'ctx->pos' "$WORKDIR/kent.match" && grep -q 'caps\[0\]\[0\]' "$WORKDIR/kent.match"; then
        bad "[M6.2-KRESET rule 3]: 'a\\Kb's rx_match compares caps[0][0] against ctx->pos. That is the DFA artifact's start filter, and under \\K it compares against the POST-\\K start and REJECTS a genuine anchored match — 'a\\Kb' at ctx->pos 0 returns -1 where PCRE2 matches (1,2)"
    elif grep -q 'caps\[0\]\[1\] - caps\[0\]\[0\]' "$WORKDIR/kent.match"; then
        bad "[M6.2-KRESET rule 3]: 'a\\Kb's rx_match returns caps[0][1] - caps[0][0], the POST-\\K length. A D38 callout uses that return as its ADVANCE, so on 'ab\\K' it would advance by 0 and loop forever"
    elif ! grep -q 'rx_match_anchored(ctx' "$WORKDIR/kent.match"; then
        bad "[M6.2-KRESET rule 3]: 'a\\Kb's rx_match does not reach rx_match_anchored (directly or through its own rx_match_run). The VM's match-here entry is anchored BY CONSTRUCTION (it starts at ctx->pos and never moves it); routing it through rx_search would reintroduce the filter this rule forbids"
    elif grep -qE '\brx_search\b' "$WORKDIR/kent.match"; then
        bad "[M6.2-KRESET rule 3]: 'a\\Kb's rx_match (or its rx_match_run) calls rx_search. That is the DFA artifact's shape imported into the VM's, and it brings the start filter with it"
    elif ! grep -q 'rx_match_run(ctx' "$WORKDIR/kent.matchin" || grep -qE '\brx_search\b' "$WORKDIR/kent.matchin"; then
        bad "[M6.2-KRESET rule 3] ([DD-14.FB]): 'a\\Kb's rx_match_in does not reach the same rx_match_run its un-suffixed sibling does, or it routes through rx_search. The two spellings must reach ONE implementation — an entry that filtered on only one of them would be wrong for exactly the callers who used that one"
    else
        ok "[M6.2-KRESET rule 3] (R30 E8, [DD-14.FB]): 'a\\Kb's rx_match and rx_match_in both reach rx_match_anchored at ctx->pos through the one rx_match_run, and neither touches rx_search — no start filter to compare against a post-\\K start, and no caps-derived return. Both halves of §6.3 rule 3 hold structurally on the only engine a \\K pattern can reach"
    fi
else
    bad "[M6.2-KRESET rule 3]: pcrec failed to compile the fixture 'a\\Kb'"
fi

# --- rule 3b: the DFA artifact's entry, in whichever of its TWO forms -------
#
# The other half of rule 3, and it can only be checked on a \K-FREE pattern
# because a \K pattern is VM-forced and has no DFA entry at all. That
# unreachability is the whole content of this rule: whatever shape the DFA's
# match-here entry has, §6.3's \K hazards cannot arise in it.
#
# **[ENG-ABS], 2026-08-29: THE DFA ENTRY NOW HAS TWO SHAPES, and this rule had
# to grow an arm rather than be deleted.** Wave E's version asserted the
# search-and-filter body VERBATIM — `rx_search` plus a `caps[0][0] != ctx->pos`
# filter plus a caps-derived return — on the argument that wave E must not have
# touched it. [ENG-ABS] touches it deliberately: where the artifact carries its
# own anchored machine (axis G's `unwrapped`), `rx_match` runs that machine from
# ctx->pos and there is no search, no filter and no caps arithmetic to check.
#
# THE ARM IS CHOSEN FROM MATCHER TEXT, never from RX_DFA_MATCH — reading the
# stamp to decide which body to check would let a wrong stamp select the arm
# that agrees with it. `rx_search(` inside the body IS the search-and-filter
# form; its absence is the anchored one, and each arm then asserts the SHAPE
# that form must have, so neither can pass by being the other.
if pcrec_run "$PCREC" -p rx --no-captures -o "$WORKDIR/dent.c" --pattern 'a(b|c)d' >/dev/null 2>&1; then
    # [CHECKERS] U3 step 3d-C: the body is the static twin `rx__match`'s
    awk '/^ptrdiff_t rx__match\(const rx_ctx \*ctx\)/,/^}/' "$WORKDIR/dent.c" > "$WORKDIR/dent.match"
    if [ ! -s "$WORKDIR/dent.match" ]; then
        bad "[M6.2-KRESET rule 3b]: could not extract rx_match from the DFA artifact"
    elif grep -qE 'rx_{1,2}search\(' "$WORKDIR/dent.match"; then
        if ! grep -qF '(size_t)capture_spans[0][0] != ctx->pos' "$WORKDIR/dent.match" \
          || ! grep -qF 'return capture_spans[0][1] - capture_spans[0][0];' "$WORKDIR/dent.match"; then
            bad "[M6.2-KRESET rule 3b]: the DFA artifact's rx_match calls rx_search but no longer carries the start filter and the caps-derived return verbatim — that is neither of the two documented forms (spec §3.2). Under search-and-filter the filter and the return are CORRECT, because no DFA artifact can contain a \\K"
        else
            ok "[M6.2-KRESET rule 3b]: the DFA artifact's rx_match is the SEARCH-AND-FILTER form and carries its start filter and caps-derived return verbatim — correct there precisely because a \\K pattern can never reach that engine"
        fi
    else
        if ! grep -qF 'size_t search_from = ctx->pos;' "$WORKDIR/dent.match" \
          || ! grep -qF 'return (ptrdiff_t)(last_accept_position - search_from);' "$WORKDIR/dent.match"; then
            bad "[M6.2-KRESET rule 3b] ([ENG-ABS]): the DFA artifact's rx_match calls no rx_search but is not the anchored form either — it must bind search_from from ctx->pos and return the scan's own last accept minus it (docs/design/dfa_engine/anchored_match_unwrapped.md §3). A body that is neither documented form is one nothing in this tree describes"
        elif grep -qF 'capture_spans[0][0]' "$WORKDIR/dent.match"; then
            bad "[M6.2-KRESET rule 3b] ([ENG-ABS]): the DFA artifact's anchored rx_match still reads capture_spans[0][0]. The anchored form knows its start — it IS ctx->pos — so a caps-derived start there is the search form's shape imported into a body that has no search to derive it from"
        else
            ok "[M6.2-KRESET rule 3b] ([ENG-ABS]): the DFA artifact's rx_match is the UNWRAPPED anchored form — it binds search_from from ctx->pos, runs its own machine and returns that scan's last accept, with no rx_search and no caps arithmetic. §6.3's \\K hazards are unreachable here for the same reason they are unreachable in the other form: a \\K pattern is VM-forced"
        fi
    fi
else
    bad "[M6.2-KRESET rule 3b]: pcrec failed to compile the DFA fixture 'a(b|c)d'"
fi

# ===========================================================================
# [M6.4-ATOMIC] module `atomic-groups` ([M6.4.2]) — FIVE STRUCTURAL RULES
# ===========================================================================
#
# EVERY RULE BELOW MATCHES **BOTH SPELLINGS OF A CUT**, and that is a
# correction to the design's first form rather than caution. `vm_revdet_rep`
# cuts by assigning `run->resume_depth = <prefix>_rvN_frame_mark` and its own
# comment says it "never goes near the RX_CUT macro"; `vm_cut`'s header records
# what that cost once — a step-charge probe "reported a confident zero for the
# revdet rung because the first version instrumented only the `RX_CUT` macro".
# A rule that matched one spelling would inherit that same zero.
#
# AND EVERY RULE MATCHES **CALL SITES**, never `grep RX_CUT`. R31 C3, and the
# failing direction is demonstrable on a SHIPPED artifact with no sabotage at
# all — `#define RX_CUT(slot_)` is emitted UNCONDITIONALLY on every VM artifact,
# so `grep -c RX_CUT` is at least 1 on every artifact pcrec has ever produced.
# MEASURED on this tree, `--engine=vm --no-captures`:
#
#     a*+b            grep -c RX_CUT = 1   '^ *RX_CUT(' = 0   2nd spelling = 0
#     (?>a*)b         grep -c RX_CUT = 1   '^ *RX_CUT(' = 0   2nd spelling = 0
#     (?:a|bc)*+d     grep -c RX_CUT = 1   '^ *RX_CUT(' = 0   2nd spelling = 1
#
# The first two are the CURSOR rung, which is frameless and correctly emits no
# cut; the third is REVDET, which cuts in the second spelling only. A rule
# spelled "the artifact contains RX_CUT" is green on all three and would be
# green on a compiler that emitted no cut at all.

AG='--features atomic-groups'
agcuts() { grep -c '^ *RX_CUT(' "$1"; }          # spelling 1: the macro call
agrv()   { grep -cE '^ *run->resume_depth = rx_rv[0-9]+_frame_mark;' "$1"; }  # spelling 2

# --- rule 1: THE CEILING, on ITS FOUR READERS, scoped to nclamp > 0 --------
#
# The prefilter is the capture-erased DFA. For a CUT-bearing pattern it
# therefore answers for the UNCUT language (src/ir/nfa.c lowers an atomic body
# transparently), and for a LOOKAROUND-bearing pattern it answers for the
# lookaround-ERASED language (nfa.c's A_LOOK arm is an epsilon). Both times the
# window's span END stops being a bound on the real match's end, and both times
# `v.mrl_win` in src/gen/emit_vm.c switches the MRL ceiling off.
#
# ONE CHECK, TWO MODULES, and that is deliberate: lookaround_design.md §5.6(3)
# says this module "extends the same assertion rather than adding a parallel
# one". The predicate differs by one conjunct; the thing being asserted — that
# every reader of `v.mrl_win` agrees with every other — does not. So the
# assertion is a FUNCTION and each module supplies a fixture.
#
# FOUR READERS, AND THE FOUR-NESS IS R31 E3's FINDING. The design's first form
# asserted on the STAMP alone, and the stamp is read from `v.mrl_win` while the
# lines that BUILD the ceiling were gated on `prefn` and `v.nclamp > 0` and
# never on that flag. MEASURED on this tree by making exactly that half-done
# edit — the stamp reading the predicate, the two emission sites reading the
# raw prefilter flag:
#
#     half-done edit : stamp "subject-end"   window[0][1] assignments left: 2
#     as shipped     : stamp "subject-end"   window[0][1] assignments left: 0
#
# 1(b) is GREEN on the bug. A check that agrees with the bug is worse than no
# check, so the two BUILDERS are asserted too (1(a)) — and so is `--emit-ir`'s
# PRUNING description (1(d)), the FOURTH reader, which lookaround_design.md
# §9.3 S-LA13 names and which no check covered before wave E.
#
# SCOPED TO `nclamp > 0`, which is R31 C5: `RX_VM_PRUNE_CEILING` is
# THREE-valued, and with `nclamp == 0` an artifact stamps "none", declares no
# `window_end` local and has no ceiling to get wrong. Over the design's own 46
# R3a patterns the histogram is {prefilter-window 42, none 4}, so an unscoped
# rule would be RED on four CORRECT artifacts. Each fixture below is chosen
# BECAUSE it clamps, and the check asserts that it does before asserting
# anything else — a fixture that stopped clamping would make this rule vacuous
# rather than failing.

ceil_win_sites() { grep -c 'window_end = (size_t)window\[0\]\[1\]' "$1"; }
ceil_stamp()     { sed -n 's/.*RX_VM_PRUNE_CEILING "\(.*\)"/\1/p' "$1"; }
# [DD-8] THE FOURTH READER, BY EQUALITY. `--emit-ir`'s ceiling is a
# `summary` row (`prune-ceiling`) whose VALUE uses the same three words the
# `<PREFIX>_VM_PRUNE_CEILING` stamp does — `none` / `prefilter-window` /
# `subject-end` — so this reader and the stamp are now comparable directly
# instead of by counting occurrences of a prose phrase. The two remain
# INDEPENDENTLY COMPUTED (R31 E3's defect was exactly the stamp and the
# ceiling-builders disagreeing), which is why comparing them is evidence;
# what changed is only that the comparison no longer depends on a sentence's
# wording. The 1/0 return shape is preserved so both call sites below are
# unchanged.
ceil_ir_win()    {
    local v
    v="$(table_lookup "$1" summary fact prune-ceiling value 2>/dev/null)" || v=""
    [ "$v" = "prefilter-window" ] && echo 1 || echo 0
}

# ceil_drop <tag> <features> <fixture> <hazard sentence>
#   the DROP direction: a clamping artifact whose pattern carries the
#   suppressing construct must have NO ceiling, on all four readers.
ceil_drop() {
    local tag="$1" feats="$2" pat="$3" haz="$4"
    local c="$WORKDIR/ceil_drop_$tag.c" ir="$WORKDIR/ceil_drop_$tag.ir"
    if ! pcrec_run "$PCREC" $feats -p rx -o "$c" --pattern "$pat" >/dev/null 2>&1; then
        bad "[$tag rule 1]: pcrec failed to compile the fixture '$pat'"
        return
    fi
    pcrec_run "$PCREC" $feats -p rx --emit-ir --pattern "$pat" > "$ir" 2>&1
    local stamp win irwin
    stamp="$(ceil_stamp "$c")"; win=$(ceil_win_sites "$c"); irwin=$(ceil_ir_win "$ir")
    if [ "$stamp" = "none" ]; then
        bad "[$tag rule 1]: the fixture '$pat' stamps \"none\" (nclamp == 0), so it has no ceiling to get wrong and this rule is measuring NOTHING. Pick a clamping fixture — C5 measured the R3a family at {prefilter-window 42, none 4} and this rule is only meaningful on the first population"
    elif [ "$win" -ne 0 ]; then
        bad "[$tag rule 1(a)]: '$pat' still assigns window_end from the prefilter's window END ($win sites). $haz"
    elif [ "$stamp" != "subject-end" ]; then
        bad "[$tag rule 1(b)]: '$pat's RX_VM_PRUNE_CEILING reads \"$stamp\", expected \"subject-end\". The stamp must describe the code beside it; E3's defect was exactly the two disagreeing"
    elif [ "$irwin" -ne 0 ]; then
        bad "[$tag rule 1(d)]: '$pat's --emit-ir prune-ceiling value still reads \"prefilter-window\" while the emitted code carries no such ceiling. That description is the FOURTH reader of v.mrl_win (S-LA13), and a listing that disagrees with the artifact is how E3's defect was missed the first time"
    else
        ok "[$tag rule 1]: a CLAMPING artifact carrying the construct drops the prefilter's window END as its MRL ceiling — asserted on ALL FOUR readers of v.mrl_win (0 window[0][1] assignments in the two BUILDERS, the stamp reads \"subject-end\", and --emit-ir's description agrees), because a half-done edit satisfies any one alone"
    fi
}

# ceil_keep <tag> <features> <fixture>
#   the OTHER direction, and without it ceil_drop would be green on an emitter
#   that had switched the ceiling off for EVERY pattern — losing D51 ruling 1's
#   whole optimisation on the entire corpus while changing no answer.
ceil_keep() {
    local tag="$1" feats="$2" pat="$3"
    local c="$WORKDIR/ceil_keep_$tag.c" ir="$WORKDIR/ceil_keep_$tag.ir"
    if ! pcrec_run "$PCREC" $feats -p rx -o "$c" --pattern "$pat" >/dev/null 2>&1; then
        bad "[$tag rule 1c]: pcrec failed to compile the free fixture '$pat'"
        return
    fi
    pcrec_run "$PCREC" $feats -p rx --emit-ir --pattern "$pat" > "$ir" 2>&1
    local stamp win irwin
    stamp="$(ceil_stamp "$c")"; win=$(ceil_win_sites "$c"); irwin=$(ceil_ir_win "$ir")
    if [ "$stamp" = "prefilter-window" ] && [ "$win" -ge 1 ] && [ "$irwin" -ge 1 ]; then
        ok "[$tag rule 1c]: the CONSTRUCT-FREE twin '$pat' KEEPS its prefilter-window ceiling ($win assignment sites, stamp \"prefilter-window\", --emit-ir agrees) — the suppression is scoped to artifacts that carry the construct, not applied to everything"
    else
        bad "[$tag rule 1c]: the construct-free twin '$pat' stamps \"$stamp\" with $win window[0][1] assignments and a --emit-ir prune-ceiling agreement of $irwin, expected \"prefilter-window\", >= 1 and 1. The suppression must not cost the ceiling on patterns that do not carry the construct"
    fi
}

# [M6.4.2] the ATOMIC pair. atomic_groups_design.md §4.4 H3.
ceil_drop 'M6.4-ATOMIC' "$AG" 'x*(?>a|ab)c|abcd' \
    "The prefilter answers for the UNCUT language, so that number is not a bound on this match's end — '(?>a|ab)c|abcd' on \"abcd\" is (0,4) and its uncut twin is (0,3), and a ceiling of 3 prunes the real match away silently"
# The twin CAPTURES, because a capture-free pattern with no cut compiles to a
# pure DFA and has no VM ceiling to keep. `(x)*` is the same quantifier the cut
# fixture carries, with a group around it so `forces_captures` selects the VM
# and the hybrid's prefilter is live.
ceil_keep 'M6.4-ATOMIC' '' '(x)*(?:a|ab)c|abcd'

# [M6.6.2 wave E] the LOOKAROUND pair. lookaround_design.md §5.6.
# THE FIXTURE IS §5.5's MEASURED WITNESS, not an invention: it is one of the 16
# shapes the design's sweep found carrying a LIVE "prefilter-window" ceiling AND
# a window end strictly below the true match's end, and before wave E landed the
# predicate this exact artifact answered NOMATCH on all three of its subjects.
# Its erasure is the twin below, which is the pattern the prefilter actually
# compiles — so the two fixtures are the two halves of one measurement.
# [UCP] U2: `(?!q)` has a one-character body, so T3 makes it a CONTEXT NODE,
# whose NFA lowering is EXACT (no erasure) — the prefilter's window end IS a
# bound there and the ceiling is correctly KEPT (the third call below). The
# erased-prefilter hazard this pair pins is asked where the lookaround stays
# an A_LOOK: under `--harness=no-ctx-node`, T3's denied configuration.
# All three keep the VM's search (`-fno-vm-free-search`): by default the DFA
# finishes these patterns' searches, and no search clamps against the window.
ceil_drop 'M6.6-LOOKAROUND' '--features lookaround --harness=no-ctx-node -fno-vm-free-search' '((?:a(?!q)|aq)(?:xy){0,4}q)' \
    "The prefilter answers for the lookaround-ERASED language (nfa.c's A_LOOK arm is an epsilon), so that number is not a bound on this match's end — '((?:a(?!q)|aq)(?:xy){0,4}q)' on \"aqq\" is (0,3) while the erasure '((?:a|aq)(?:xy){0,4}q)' anchored there ends at 2, and a ceiling of 2 prunes the real match away silently (tests/lookaround/prefilter.rxt is the corpus half of this)"
ceil_keep 'M6.6-LOOKAROUND' '-fno-vm-free-search' '((?:a|aq)(?:xy){0,4}q)'
ceil_keep 'U2-CTXNODE' '--features lookaround -fno-vm-free-search' '((?:a(?!q)|aq)(?:xy){0,4}q)'

# --- rule 2: --harness=no-possessify STILL EMITS A WRITTEN CUT ----------------------
#
# §3.2 RULE 2: the module never writes `Ast.possessive`, so `--harness=no-possessify`
# — which denies possessify's REWRITE — cannot reach a possessive the USER
# wrote. Storing the module's semantics in that field would make an
# optimisation flag a MISCOMPILER, which is sabotage row S92.
#
# SCOPED TO AN UNDISCHARGED POSSESSIVE, and the scoping is load-bearing rather
# than cautious (§5.4's carve-out): on a DISCHARGED possessive there is
# correctly no cut under the flag, because the discharge deleted the node while
# `run_possessify` did not run to re-mark the quantifier. `(?:a|ab){1,3}+c`'s
# §2.2 verdict is NEGATIVE — its body's iteration can end in two places — so
# the discharge declines it and the cut must survive.
if pcrec_run "$PCREC" $AG -p rx --engine=vm --no-captures --harness=no-possessify \
        -o "$WORKDIR/ag_np.c" --pattern '(?:a|ab){1,3}+c' >/dev/null 2>&1; then
    ag_c=$(agcuts "$WORKDIR/ag_np.c"); ag_r=$(agrv "$WORKDIR/ag_np.c")
    if [ $((ag_c + ag_r)) -ge 1 ]; then
        ok "[M6.4-ATOMIC rule 2] (§3.2 RULE 2): '(?:a|ab){1,3}+c' under --harness=no-possessify still emits a cut ($ag_c RX_CUT call sites + $ag_r second-spelling) — the flag denies possessify's REWRITE and cannot reach a possessive the USER wrote"
    else
        bad "[M6.4-ATOMIC rule 2]: '(?:a|ab){1,3}+c' under --harness=no-possessify emits NO cut in either spelling. The module has stored its semantics somewhere --harness=no-possessify can deny, which makes an optimisation flag a miscompiler: the artifact now answers the UNCUT language"
    fi
else
    bad "[M6.4-ATOMIC rule 2]: pcrec failed to compile '(?:a|ab){1,3}+c' under --harness=no-possessify"
fi

# --- rule 3: THE MARK IS SET BEFORE THE BODY PUSHES ANYTHING ---------------
#
# CUT-INV clause 2, and the sharpest structural property in the lowering: every
# frame below the mark was pushed BEFORE the body's first trail entry, which is
# what makes "discard the frames and leave the trail alone" safe. Sabotage row
# S90 moves the `RX_SET` after the body's first `RX_PUSH`.
#
# THE SECOND CLAUSE THE DESIGN FIRST PROPOSED IS DELETED — R31 C15. It asserted
# that every `RX_CUT(k)` is "textually reachable only from labels after it",
# and this VM dispatches by COMPUTED GOTO, where textual position carries no
# reachability at all. An unfalsifiable clause is worse than an absent one.
if pcrec_run "$PCREC" $AG -p rx --engine=vm --no-captures \
        -o "$WORKDIR/ag_mark.c" --pattern '(?>a|ab)c' >/dev/null 2>&1; then
    ag_set=$(grep -n 'RX_SET(RX_SLOT_CUT_MARK' "$WORKDIR/ag_mark.c" | head -1 | cut -d: -f1)
    ag_push=$(grep -n '^ *RX_PUSH' "$WORKDIR/ag_mark.c" | head -1 | cut -d: -f1)
    ag_cut=$(agcuts "$WORKDIR/ag_mark.c")
    if [ -z "$ag_set" ]; then
        bad "[M6.4-ATOMIC rule 3]: '(?>a|ab)c' emits no RX_SET of a cut mark at all — the group records no resume depth, so its cut has nothing to cut back TO"
    elif [ -z "$ag_push" ]; then
        bad "[M6.4-ATOMIC rule 3]: '(?>a|ab)c' emits no RX_PUSH at all, so this rule is measuring nothing — the fixture's alternation must push a choice point for the cut to have something to discard"
    elif [ "$ag_set" -ge "$ag_push" ]; then
        bad "[M6.4-ATOMIC rule 3]: '(?>a|ab)c' sets its cut mark at line $ag_set, AFTER the body's first RX_PUSH at line $ag_push. CUT-INV clause 2 requires the mark to be recorded before ANY frame the body pushes, or the cut truncates to a depth that already includes some of them"
    elif [ "$ag_cut" -lt 1 ]; then
        bad "[M6.4-ATOMIC rule 3]: '(?>a|ab)c' records a cut mark and never CUTS to it ($ag_cut call sites) — a dead slot and the uncut language, which is K29's shape one construct over"
    else
        ok "[M6.4-ATOMIC rule 3] (CUT-INV clause 2): '(?>a|ab)c' sets its cut mark (line $ag_set) BEFORE the body's first RX_PUSH (line $ag_push) and cuts to it ($ag_cut call sites)"
    fi
else
    bad "[M6.4-ATOMIC rule 3]: pcrec failed to compile '(?>a|ab)c'"
fi

# --- rule 4: A DISCHARGED PATTERN EMITS NO CUT AND NO VM -------------------
#
# TWO INDEPENDENT FACTS, and K29 is why they have to be asserted separately: an
# artifact can allocate the mark SLOT and emit no CUT (that was K29 exactly,
# for years), so "no slot" and "no cut" are not each other's proxy.
#
# MEASURED on this tree, --no-captures:
#     a*+b        RX_ENGINE "vm" defines = 0   RX_SLOT_CUT_MARK = 0
#     (?>a|ab)c   RX_ENGINE "vm" defines = 2   RX_SLOT_CUT_MARK = 2
#
# [DD-13], 2026-08-25: THE DISCRIMINATOR IS THE VALUE, NOT THE PRESENCE. This
# read `grep -c '#define RX_ENGINE'` and inferred "a VM" from a nonzero count,
# which was sound only while a DFA artifact stamped NOTHING. `RX_ENGINE` is
# unconditional now (match_api.md §6.3's (a)/(b) split), so a pure DFA artifact
# has exactly one — and the old form scored that as "still carries a VM". The
# fix is not a widening: what rule 4 always meant is "this artifact is not the
# VM", and `RX_ENGINE "vm"` says that directly instead of by proxy.
if pcrec_run "$PCREC" $AG -p rx --no-captures -o "$WORKDIR/ag_dis.c" --pattern 'a*+b' >/dev/null 2>&1; then
    ag_slot=$(grep -c 'RX_SLOT_CUT_MARK' "$WORKDIR/ag_dis.c")
    ag_c=$(agcuts "$WORKDIR/ag_dis.c"); ag_r=$(agrv "$WORKDIR/ag_dis.c")
    ag_eng=$(grep -c '^#define RX_ENGINE "vm"$' "$WORKDIR/ag_dis.c")
    if [ "$ag_slot" -ne 0 ]; then
        bad "[M6.4-ATOMIC rule 4]: the DISCHARGED 'a*+b' still allocates a cut-mark slot ($ag_slot references). Its §2.2 verdict is positive, so src/opt/atomic.c must have deleted the A_ATOMIC before emission"
    elif [ $((ag_c + ag_r)) -ne 0 ]; then
        bad "[M6.4-ATOMIC rule 4]: the DISCHARGED 'a*+b' still emits a cut ($ag_c RX_CUT call sites + $ag_r second-spelling)"
    elif [ "$ag_eng" -ne 0 ]; then
        bad "[M6.4-ATOMIC rule 4]: the DISCHARGED, CAPTURE-FREE 'a*+b' still carries a VM ($ag_eng RX_ENGINE \"vm\" defines). The discharge deletes the node BEFORE SR-8's consultation runs, so nothing forces the VM and the artifact must be a pure DFA — that per-pattern split is the whole payoff, and its absence means the discharge ran too late or not at all"
    else
        ok "[M6.4-ATOMIC rule 4] (§5.3): the DISCHARGED capture-free 'a*+b' emits no cut-mark slot, no cut in EITHER spelling, and no RX_ENGINE \"vm\" — a pure DFA artifact ([DD-13]: it stamps RX_ENGINE \"dfa\", so the discriminator is the VALUE and not the macro's presence). The slot and the cut are asserted separately because K29 shows an artifact can have one without the other"
    fi
else
    bad "[M6.4-ATOMIC rule 4]: pcrec failed to compile 'a*+b'"
fi

# --- rule 5: ONE ASSERTION PER DISPATCH PATH, BOTH PREFERENCES -------------
#
# `vm_rep` has FIVE dispatch paths and the design's first form named THREE; the
# one it missed emitted NO CUT AT ALL, which is K29. Without a per-path check a
# future rung change silently drops a path again, which is exactly how K29
# happened.
#
# THE REQUIREMENT IS NOT "EVERY PATH ENDS IN A CUT". That is wrong for the
# CURSOR rung, whose possessive arm is FRAMELESS — `vm_cursor_rep` sets `low`,
# `retry` and `again` to -1, so there is no slot, no label and no push, and
# nothing a cut would remove. The requirement is CUT-EQUIVALENCE: emit a cut in
# EITHER spelling, or provably push no frame.
#
# BOTH PREFERENCES PER PATH, which is R31's re-check N1: the proof-gated
# population these witnesses are drawn from is NOT the population the LIFT
# creates, and the cursor rung SATISFIES cut-equivalence while answering the
# wrong language on a lazy body. A greedy witness alone would have been green
# on the lift that miscompiles 7 of 8 lazy cells. The LAZY witnesses take the
# general shape (rung stamp plus the group's own cut), which is what "the
# carve-out fired" looks like from outside.
ag_paths=0; ag_pathbad=0
ag_path() {  # ag_path <label> <pattern> <expect-rungs-mask> <min-cut> <min-2nd> <max-push>
    local lbl="$1" pat="$2" want="$3" mincut="$4" min2="$5" maxpush="$6"
    local f="$WORKDIR/ag_path.c" rungs c r p
    if ! pcrec_run "$PCREC" $AG -p rx --engine=vm --no-captures -o "$f" --pattern "$pat" >/dev/null 2>&1; then
        bad "[M6.4-ATOMIC rule 5/$lbl]: pcrec failed to compile '$pat'"
        ag_pathbad=$((ag_pathbad + 1)); return
    fi
    rungs="$(sed -n 's/^#define RX_VM_RUNGS \(.*\)u$/\1/p' "$f")"
    c=$(agcuts "$f"); r=$(agrv "$f"); p=$(grep -c '^ *RX_PUSH' "$f")
    ag_paths=$((ag_paths + 1))
    if [ "$rungs" != "$want" ]; then
        bad "[M6.4-ATOMIC rule 5/$lbl]: '$pat' took rung mask $rungs, expected $want — the dispatch moved, so whatever this row asserts below is about a different path than the one it names"
        ag_pathbad=$((ag_pathbad + 1)); return
    fi
    if [ "$c" -lt "$mincut" ] || [ "$r" -lt "$min2" ]; then
        bad "[M6.4-ATOMIC rule 5/$lbl]: '$pat' emits $c RX_CUT call sites and $r second-spelling cuts, expected at least $mincut and $min2. Cut-equivalence: this path pushes frames, so it owes a cut in one spelling or the other"
        ag_pathbad=$((ag_pathbad + 1)); return
    fi
    if [ "$maxpush" -ge 0 ] && [ "$p" -gt "$maxpush" ]; then
        bad "[M6.4-ATOMIC rule 5/$lbl]: '$pat' emits $p RX_PUSH sites, expected at most $maxpush. This path claims cut-equivalence by pushing NOTHING, and it is pushing"
        ag_pathbad=$((ag_pathbad + 1)); return
    fi
    ok "[M6.4-ATOMIC rule 5/$lbl]: '$pat' -> rungs $rungs, $c RX_CUT call sites, $r second-spelling, $p pushes"
}
# CURSOR: frameless. NO cut and NO push — cut-equivalent by pushing nothing.
ag_path "cursor-greedy"   '(?>a*)b'                 0x1  0 0 0
# CURSOR, LAZY: the carve-out fires, so this is the GENERAL shape — a rung with
# no collapse (the cut is the group's own, not the rung's).
ag_path "cursor-lazy"     '(?>a*?)b'                0x1  1 0 -1
ag_path "frames-bounded-greedy" '(?>(?:ab|b){1,3})c'      0x2  1 0 -1
ag_path "frames-bounded-lazy"   '(?>(?:ab|b){1,3}?)c'     0x2  1 0 -1
ag_path "frames-unbounded-greedy" '(?>(?:ab|b)*)c'        0x4  1 0 -1
ag_path "frames-unbounded-lazy"   '(?>(?:ab|b)*?)c'       0x4  1 0 -1
# REVDET: cuts in the SECOND SPELLING ONLY. A rule matching `RX_CUT` alone
# reports a confident zero here — vm_cut's own header records a probe that did.
ag_path "revdet-greedy"   '(?>(?:a|bc)*)d'          0x8  0 1 -1
ag_path "revdet-lazy"     '(?>(?:a|bc)*?)d'         0x8  1 1 -1
ag_path "counter-bounded-greedy" '(?>(?:ab|b){8,12})c'    0x10 1 0 -1
ag_path "counter-bounded-lazy"   '(?>(?:ab|b){8,12}?)c'   0x10 1 0 -1
# COUNTER, UNBOUNDED: K29's path. It emitted NEITHER spelling before [M6.4.2]
# — stamped POSSESSIVE, allocated and WROTE the mark, and read it nowhere.
ag_path "counter-unbounded-greedy" '(?>(?:ab|b){8,})c'    0x10 1 0 -1
ag_path "counter-unbounded-lazy"   '(?>(?:ab|b){8,}?)c'   0x10 1 0 -1
if [ "$ag_paths" -ge 12 ] && [ "$ag_pathbad" -eq 0 ]; then
    ok "[M6.4-ATOMIC rule 5] (§3.2.1): all $ag_paths dispatch-path witnesses answered — six paths x both preferences, each naming which cut-equivalence answer its path gives"
else
    bad "[M6.4-ATOMIC rule 5]: only $ag_paths path witnesses ran ($ag_pathbad failed); the per-path coverage this rule exists for is incomplete"
fi

# --- rule 5b: THE SUFFIX SPELLING REPRODUCES THE GROUP SPELLING ------------
#
# `X q+` is `(?>X q)` — PCRE2's own definition, and src/parse/parse.c desugars
# to the same tree. So the two must produce the SAME artifact, and that is a
# far stronger statement than "both compile": it says the lift routes a written
# possessive onto exactly the rung the proof-gated one takes, with the same
# slots, the same pushes and the same cuts.
ag_eq=0; ag_eqbad=0
# Written as EXPLICIT PAIRS rather than derived by wrapping, because the two
# spellings do not bracket the same text: `a*+b` is `(?>a*)b`, NOT `(?>a*b)`.
# A derivation that wrapped the whole pattern would compare a different
# construct and call the difference a failure — measured, on the first run of
# this rule.
#
# TAB-SEPARATED, and the separator is not arbitrary: the first version used
# `|`, which is ALTERNATION, so `${agp%%|*}` cut `(?:ab|b){1,3}+c` down to
# `(?:ab` and five of the six pairs silently vanished into the `|| continue`
# below. The floor caught it (1 pair against a floor of 6) — which is what
# floors on a generated population are for.
#
# THE COMPARISON NORMALISES TWO AXES AND NOTHING ELSE. Every artifact embeds
# its own pattern text (the header comment and `rx_info.pattern`) and its own
# header name, and those MUST differ between two spellings of one construct.
# What must not differ is the machinery, so those lines are dropped and
# everything else is compared byte for byte.
ag_strip() { grep -vE '^( \*     |/\* Generated by pcrec |#include "|    \.pattern(_len)? = )' "$1"; }
while IFS=$'\t' read -r ag_poss ag_grp; do
    [ -n "$ag_poss" ] || continue
    pcrec_run "$PCREC" $AG -p rx --engine=vm --no-captures -o "$WORKDIR/ag_s.c" --pattern "$ag_poss" >/dev/null 2>&1 || continue
    pcrec_run "$PCREC" $AG -p rx --engine=vm --no-captures -o "$WORKDIR/ag_g.c" --pattern "$ag_grp"  >/dev/null 2>&1 || continue
    ag_eq=$((ag_eq + 1))
    ag_strip "$WORKDIR/ag_s.c" > "$WORKDIR/ag_s.stripped"
    ag_strip "$WORKDIR/ag_g.c" > "$WORKDIR/ag_g.stripped"
    if ! cmp -s "$WORKDIR/ag_s.stripped" "$WORKDIR/ag_g.stripped"; then
        ag_eqbad=$((ag_eqbad + 1))
        bad "[M6.4-ATOMIC rule 5b]: '$ag_poss' and '$ag_grp' emit DIFFERENT C. PCRE2 defines the suffix AS the group spelling and parse.c desugars to the same tree, so any difference is the lift routing one of them somewhere the other does not go: $(diff "$WORKDIR/ag_s.stripped" "$WORKDIR/ag_g.stripped" | head -4 | tr '\n' ' ')"
    fi
done <<AGPAIRS
a*+b	(?>a*)b
(?:ab|b){1,3}+c	(?>(?:ab|b){1,3})c
(?:ab|b)*+c	(?>(?:ab|b)*)c
(?:a|bc)*+d	(?>(?:a|bc)*)d
(?:ab|b){8,12}+c	(?>(?:ab|b){8,12})c
(?:ab|b){8,}+c	(?>(?:ab|b){8,})c
AGPAIRS
if [ "$ag_eq" -ge 6 ] && [ "$ag_eqbad" -eq 0 ]; then
    ok "[M6.4-ATOMIC rule 5b] (§3.2 RULE 1): all $ag_eq suffix/group spelling pairs emit BYTE-IDENTICAL C across all six dispatch paths — the desugaring is real at the emitter, not only at the parser"
else
    bad "[M6.4-ATOMIC rule 5b]: $ag_eqbad of $ag_eq spelling pairs differ (floor 6 pairs)"
fi

# --- rule 5c: PRE-PASS AND EMITTER AGREE ABOUT SLOTS -----------------------
#
# E4/S98's detector, generalised. `vm_count_slots` allocates the cut-mark slot
# and MUST agree with the emitter exactly; when they disagree the mark lands on
# another family's slot and two live loops share one. FOUND THIS WAY during
# [M6.4.2]: with RULE 3's condition-(d) decline in `vm_rep` alone, `-fno-
# possessify '(?>(?:a|bc){2})d'` emitted `RX_SET(RX_SLOT_REVDET0_ENTRY, ...)`
# and `RX_CUT(2)` onto the revdet loop's OWN entry slot.
#
# The signal is read off the ARTIFACT: every `RX_CUT(n)` must name a slot the
# legend declares as a CUT MARK. A raw `RX_SET(<digit>` is the same defect seen
# from the other side — `vm_slot_name` could not resolve the slot at all.
ag_slots=0; ag_slotbad=0
for agf in '' '--harness=no-possessify' '--harness=no-revdet' '--harness=no-counter'; do
    for agp in '(?>a*)b' '(?>(?:a|bc){2})d' '(?>(?:ab|b){8,})c' '(?>(?:a|bc)*)d' \
               '(?>(?:ab|b){1,3})c' '(?>a|ab)c' '(?>ab)+c' '(?>(?:a*)*)b'; do
        pcrec_run "$PCREC" $AG -p rx --engine=vm --no-captures $agf -o "$WORKDIR/ag_sl.c" \
            --pattern "$agp" >/dev/null 2>&1 || continue
        ag_slots=$((ag_slots + 1))
        if grep -qE '^ *RX_SET\([0-9]' "$WORKDIR/ag_sl.c"; then
            ag_slotbad=$((ag_slotbad + 1))
            bad "[M6.4-ATOMIC rule 5c]: '$agp' [$agf] emits an RX_SET to a RAW SLOT NUMBER — vm_slot_name could not resolve it, so the emitter asked for a slot outside every family vm_count_slots counted"
            continue
        fi
        for ag_n in $(grep -oE '^ *RX_CUT\([0-9]+' "$WORKDIR/ag_sl.c" | grep -oE '[0-9]+' | LC_ALL=C sort -u); do
            grep -qE "^#define RX_SLOT_CUT_MARK[0-9]+ +$ag_n\$" "$WORKDIR/ag_sl.c" || {
                ag_slotbad=$((ag_slotbad + 1))
                bad "[M6.4-ATOMIC rule 5c]: '$agp' [$agf] emits RX_CUT($ag_n) where slot $ag_n is NOT a cut mark in the legend — the pre-pass and the emitter disagree about the slot map, so the cut is truncating to whatever another family stored there"
            }
        done
    done
done
if [ "$ag_slots" -ge 30 ] && [ "$ag_slotbad" -eq 0 ]; then
    ok "[M6.4-ATOMIC rule 5c] (§3.2.5/E4): $ag_slots artifacts across 8 shapes x 4 flag modes — every RX_CUT names a slot the legend declares a CUT MARK, and no RX_SET reaches a slot vm_slot_name cannot resolve"
else
    bad "[M6.4-ATOMIC rule 5c]: $ag_slotbad of $ag_slots artifacts have a pre-pass/emitter slot disagreement (floor 30 artifacts)"
fi

# ===========================================================================
# [DD-14 RECURSION] THE SUBROUTINE CALL: the two claims no .rxt cell can make
# ===========================================================================
#
# RULE 1 (design §5.8, sabotage row S166) -- THE `goto *` RELATION.
#
# `src/gen/emit_vm.c`'s own opening comment states, as a design decision, that
# there is "exactly ONE indirect jump in the whole function -- the `goto *` at
# the fail label, which fires once per backtrack and never per byte". `RX_RETURN`
# is a SECOND, and design §5.8 amends the invariant to a RELATION rather than a
# constant:
#
#     `goto *` count == 1 (the fail label) + one per emitted SHARED CALLEE BODY
#
# **[DD-14 WAVE G] AND A SHARED CALLEE BODY IS EMITTED ONLY FOR A *LINKED*
# TARGET**, which is the same relation with the wave-G half of §6.3 filled in.
# A call whose callee is not in a cycle SPLICES — the body is emitted inline at
# the site, with its own exit reached by a plain `goto`, no frame and no
# indirect jump — so a target every one of whose sites splices emits NO region
# and contributes NOTHING to this count. The paragraph below already predicted
# it ("a wave-G fully-spliced artifact is back to 1"); the fixture expectations
# are what moved, and they moved for five of the nine rows.
#
# **[CC-CLANG], 2026-08-31 -- THE "1" IS NOW CONDITIONAL, and the leading term
# in the relation is `(has_push ? 1 : 0)`, not an unconditional `1`.** The
# fail label's own `goto *` is omitted entirely on a FRAMELESS program — no
# `RX_PUSH` and no `RX_CALL` site anywhere in the tree, `src/gen/emit_vm.c`'s
# own `has_push` — because `run->resume_depth` can then never leave 0 and the
# dispatch is unreachable (see that file's header comment for the clang
# reason). A shared callee body still implies a LINKED call, which always sets
# `has_push` true, so the leading term is 0 only where the SECOND term is also
# 0 — a splice-only or call-free program with no other choice point at all.
# Seven of the eleven rows below are exactly that shape (a straight-line
# capture, or every call site splicing to a body with no internal choice
# point) and moved 1 -> 0; the four rows carrying a genuinely LINKED call
# (every one of them also carries an internal `?` around the recursive call,
# which pushes on its own account regardless of linkage) are unmoved.
#
# THE MIXED ROW IS THE NEW ONE AND IT IS THE SHARP ONE.
# `(?(DEFINE)(?<p>a(?&p)?b)(?<r>z))(?&p)(?&r)` calls TWO DISTINCT groups, one
# recursive and one acyclic, and MEASURES 2 — the old reading ("one per distinct
# called GROUP") would require 3. Without it every remaining row has all its
# calls linked or all of them spliced, and the two readings agree on all of
# them.
#
# A CONSTANT WOULD BE WRONG IN BOTH DIRECTIONS and R34's LENS2-5 measured it:
# a call-free artifact is 1, a pattern calling ONE group is 2, a pattern
# calling THREE DISTINCT groups is 4 however many call SITES there are (the
# sites share the body), and a wave-G fully-spliced artifact is back to 1
# (now 0 post-[CC-CLANG], since a fully-spliced artifact with no other choice
# point is frameless). A hard-coded "two" fires on three of those four.
#
# [DD-14 WAVE F] THE LAST FOUR FIXTURES ARE THE `(?(DEFINE)` SPELLING, and
# they are here because D71 item 4's claim is that the DEFINE lowers to the
# `{0}`-callee shape and adds NO MECHANISM. If that claim were false, the
# relation is where it would break first: a DEFINE that emitted its body
# lexically would change the count, and one that emitted a region per call
# SITE rather than per group would too. `(?(DEFINE)(a))b` -- a definition
# NOBODY CALLS -- is the floor of the set and MEASURED at 0 post-[CC-CLANG]
# (was 1): the definition costs no region at all, which is the same thing
# `X{0}` has always done, and with no call and no other construct the program
# is frameless.
#
# THE RELATION IS ASSERTIBLE ONLY BECAUSE THE `goto *` IS WRITTEN INLINE. The
# design's §5.1 sketches `RX_RETURN` as a MACRO, which would put one `goto *`
# in the definition and none at the uses -- making the artifact's count
# `1 + (has_calls ? 1 : 0)` and this rule unstateable. Emitting it per region
# is a deliberate deviation recorded at `vm_region`, and this check is what it
# buys.
for dd14_row in \
    '0|(a)b' \
    '0|(a)(?1)' \
    '0|(a)(?1)(?1)(?1)' \
    '0|(a)(b)(c)(?1)(?2)(?3)' \
    '2|a(?R)?b' \
    '0|(?(DEFINE)(a))(?1)b' \
    '0|(?(DEFINE)(a)(b)(c))(?1)(?2)(?3)' \
    '0|(?(DEFINE)(a))b' \
    '2|(?(DEFINE)(?<w>a(?&w)?b))(?&w)' \
    '3|(?(DEFINE)(?<p>a(?&p)?b)(?<q>x(?&q)?y))(?&p)(?&q)' \
    '2|(?(DEFINE)(?<p>a(?&p)?b)(?<r>z))(?&p)(?&r)' ; do
    dd14_want="${dd14_row%%|*}"
    dd14_pat="${dd14_row#*|}"
    if pcrec_run "$PCREC" -p rx --features all --engine=vm -o "$WORKDIR/dd14.c" --pattern "$dd14_pat" >/dev/null 2>&1; then
        dd14_got=$(grep -c 'goto \*' "$WORKDIR/dd14.c")
        if [ "$dd14_got" -ne "$dd14_want" ]; then
            bad "[DD-14-RECURSION rule 1] (§5.8): '$dd14_pat' emits $dd14_got 'goto *' and the relation requires $dd14_want ((has_push ? 1 : 0) for the fail label, [CC-CLANG], plus one per DISTINCT *LINKED* called group -- a SPLICED target emits no region and contributes none). A count that is too HIGH means a region was emitted per call SITE instead of per group, a spliceable target was linked, or the frameless omission did not fire; too LOW means a region's return was folded into something shared (which §6.3 forbids -- the body may be shared, the EXIT may never be) or the frameless omission fired on a program that still pushes"
        else
            ok "[DD-14-RECURSION rule 1] (§5.8, [CC-CLANG]): '$dd14_pat' emits exactly $dd14_want 'goto *' -- (has_push ? 1 : 0) plus the number of emitted shared callee bodies, which after wave G is one per distinct LINKED target"
        fi
    else
        bad "[DD-14-RECURSION rule 1]: pcrec failed to compile the fixture '$dd14_pat'"
    fi
done

# RULE 2 (design §9.1, sabotage rows S143..S165 collectively) -- A CALL-FREE
# ARTIFACT CARRIES NONE OF THIS MODULE'S MACHINERY.
#
# The resume frame gains TWO FIELDS, `RX_PUSH` gains a line, the fail label
# gains a line, both reset functions gain a line, and `RX_CALL` appears -- all
# of it gated on ONE flag. That is what makes §9.1's byte-identity claim
# STRUCTURAL rather than something an identity sweep has to discover, and it is
# checked here in the cheap direction: the four names must be ABSENT from a
# call-free VM artifact and PRESENT in a call-bearing one, in the same run, so a
# check that had stopped looking at anything cannot pass.
#
# **[DD-14 WAVE G] THE FLAG SPLIT, AND THE RULE GAINED A THIRD DIRECTION.**
# The gate is `Vm.has_linked_calls` now, not `Vm.has_calls`: all six of those
# emissions are the CALL LINKAGE's machinery, and a pattern all of whose calls
# SPLICE has no linkage in it at all -- no frame carries a return label because
# no site pushes one. So the PRESENT witness had to become a call whose callee
# is IN A CYCLE (`(a(?1)?b)`), and the pattern it replaced, `(a)(?1)`, is now a
# THIRD fixture asserting the opposite: **a call-BEARING but fully-SPLICED
# artifact must carry none of the four either.**
#
# THAT THIRD DIRECTION IS THE ONE WORTH HAVING. The first two say the machinery
# is gated on SOMETHING; only the third says what on. A gate left at `has_calls`
# passes both of the original checks and emits a frame field, a reset and a
# `CALL_TOP_NONE` into every spliced artifact -- bytes no answer depends on, and
# exactly the "the corpus cannot see this" shape this rule exists for.
if pcrec_run "$PCREC" -p rx --features all --engine=vm -o "$WORKDIR/dd14_free.c" --pattern '(a)(b)+c' >/dev/null 2>&1 \
   && pcrec_run "$PCREC" -p rx --features all --engine=vm -o "$WORKDIR/dd14_call.c" --pattern '(a(?1)?b)' >/dev/null 2>&1 \
   && pcrec_run "$PCREC" -p rx --features all --engine=vm -o "$WORKDIR/dd14_spl.c" --pattern '(a)(?1)' >/dev/null 2>&1; then
    dd14_leak=0
    for dd14_tok in 'call_top' 'call_ret' 'RX_CALL' 'CALL_TOP_NONE'; do
        if grep -q "$dd14_tok" "$WORKDIR/dd14_free.c"; then
            dd14_leak=$((dd14_leak + 1))
            bad "[DD-14-RECURSION rule 2] (§9.1): the CALL-FREE artifact '(a)(b)+c' mentions '$dd14_tok'. Every byte this module adds is gated on ONE flag so a call-free pattern's emitted C is what it always was; a leak here is a byte-identity failure the corpus cannot see, because no answer changes"
        fi
        if ! grep -q "$dd14_tok" "$WORKDIR/dd14_call.c"; then
            dd14_leak=$((dd14_leak + 1))
            bad "[DD-14-RECURSION rule 2]: the LINKED-call artifact '(a(?1)?b)' does NOT mention '$dd14_tok' -- the absence checks around it would then be vacuous, which is this directory's own recurring failure shape"
        fi
        if grep -q "$dd14_tok" "$WORKDIR/dd14_spl.c"; then
            dd14_leak=$((dd14_leak + 1))
            bad "[DD-14-RECURSION rule 2] (wave G): the call-bearing but FULLY SPLICED artifact '(a)(?1)' mentions '$dd14_tok'. Every one of these four is the CALL LINKAGE's machinery and a spliced site pushes no frame and carries no return label, so the gate must be has_linked_calls and not has_calls -- a gate left at has_calls passes the other two directions and emits these bytes into every spliced artifact"
        fi
    done
    [ "$dd14_leak" -eq 0 ] && ok "[DD-14-RECURSION rule 2] (§9.1, §6.3): call_top / call_ret / RX_CALL / CALL_TOP_NONE are ABSENT from a call-FREE artifact, PRESENT in a LINKED-call one, and ABSENT AGAIN from a call-bearing but fully-SPLICED one -- three directions in one run, and the third is what pins the gate to the LINKAGE rather than to the mere presence of a call"
else
    bad "[DD-14-RECURSION rule 2]: pcrec failed to compile one of the three fixtures"
fi

# RULE 2b ([DD-14 wave G]) -- THE BOTH-LINKAGE POPULATION IS NOT ALLOWED TO
# GO EMPTY.
#
# THIS RULE EXISTS BECAUSE ITS ABSENCE HID A REAL REFUSAL REGRESSION. Over the
# whole corpus, 113 artifacts carried a SPLICED call and 37 carried a LINKED
# one and **ZERO carried BOTH** -- so every behavioural instrument this module
# has (§9.2's `A == B`, the sabotage matrix, the specimen) was structurally
# blind to the INTERACTION, and a spliced site that REACHED a linked target
# refused to compile at all: two computations of its `|W|` disagreed, and
# `(?:(a{2,5}(?1)?b)((?1)c)){0}(?2)` -- a non-recursive helper calling a
# recursive rule, this module's own advertised use -- answered "the splice save
# block overflowed (7 of 6 slots)" while `-fno-splice-calls` compiled it.
#
# A POPULATION THAT CAN SILENTLY BECOME ZERO IS THE FAILURE, not the bug it
# happened to hide. `tests/recursion/bothlinkage.rxt` is the corpus answer;
# this is the assertion that it still ANSWERS -- the property is a fact about
# the emitted ARTIFACT (`RX_VM_CALL_SPLICED > 0 && RX_VM_CALL_LINKED > 0`), so
# no `.rxt` cell can state it and no count taken from the pattern text would
# survive an eligibility rule that changed its mind.
dd14_both=0
while IFS= read -r dd14_bpat; do
    [ -n "$dd14_bpat" ] || continue
    pcrec_run "$PCREC" -p rx --features all --engine=vm -o "$WORKDIR/dd14_b.c" --pattern "$dd14_bpat" >/dev/null 2>&1 || continue
    dd14_bs=$(grep -m1 '^#define RX_VM_CALL_SPLICED ' "$WORKDIR/dd14_b.c" | awk '{print $3}')
    dd14_bl=$(grep -m1 '^#define RX_VM_CALL_LINKED ' "$WORKDIR/dd14_b.c" | awk '{print $3}')
    if [ "${dd14_bs:-0}" -gt 0 ] && [ "${dd14_bl:-0}" -gt 0 ]; then
        dd14_both=$((dd14_both + 1))
    fi
done < <(grep -h '^pattern ' "$ROOT_DIR"/tests/recursion/*.rxt | sed 's/^pattern //' | LC_ALL=C sort -u)
# THE FLOOR IS 7 AND THE SHAPES ARE NAMED, because a bare count cannot say
# WHICH interaction went missing. `bothlinkage.rxt` covers two axes: the four
# rows the regression was FOUND on vary which per-copy family the linked region
# allocates (counter rung, frames rung, lookahead, atomic group — that family is
# what the overflow was made of), and three more vary the STRUCTURE of the
# interaction itself, which a report's own witnesses cannot: a QUANTIFIED splice
# site over a cyclic callee (one emitted site, many activations), a
# LINK -> SPLICE -> LINK chain (a spliced body sitting BETWEEN two shared
# regions), and a CAPTURE-BEARING linked callee (the half a splice does have to
# restore). If this count drops, read WHICH of the seven stopped producing both
# linkages before re-pinning — the number is a proxy for the coverage, not the
# coverage.
if [ "$dd14_both" -ge 7 ]; then
    ok "[DD-14-RECURSION rule 2b] (§6.3): $dd14_both corpus patterns emit an artifact carrying BOTH linkages (RX_VM_CALL_SPLICED > 0 AND RX_VM_CALL_LINKED > 0) -- the interaction the rest of this module's instruments are blind to, and where a refusal regression lived undetected"
else
    bad "[DD-14-RECURSION rule 2b] (§6.3): only $dd14_both corpus patterns emit an artifact with BOTH linkages (want at least 7 — four per-copy-family rows plus a quantified splice site, a link->splice->link chain and a capture-bearing linked callee). tests/recursion/bothlinkage.rxt exists to keep this population non-empty; if its cells stopped producing both linkages -- an eligibility rule that changed its mind, a callee that stopped being cyclic -- every instrument this module has goes back to being blind to the interaction, which is how '(?:(a{2,5}(?1)?b)((?1)c)){0}(?2)' came to refuse to compile with nothing noticing"
fi

# RULE 3 (wave A2's PASS-ORDERING FINDING, sabotage row S166) -- THE CALLEE
# REGION AND THE LEXICAL OCCURRENCE ARE EMITTED FROM THE SAME NODE.
#
# `Ast.u.call.body` is a CACHE of "which subtree is that group's, IN THE TREE
# THE EMITTER WILL WALK", and `src/opt/altcls.c` REBUILDS nodes rather than
# mutating them -- its `A_CAP` arm does `*r = *a; r->l = body;`, allocating a
# fresh node over the merged class. A `.body` captured at END OF PARSE, where
# design §4.2 and wave A2's `PendingRef` comment both put it, therefore names a
# subtree that is NO LONGER IN THE TREE.
#
# MEASURED ON THIS TREE, by moving `pcrec_callgraph_build` above
# `pcrec_altcls` and diffing the artifacts: on `((?:a|b))(?1)` the LEXICAL
# occurrence emits a merged class test (`(unsigned)(subject[p] - 97) <= 1u`)
# while the CALLEE REGION emits the un-merged two-branch alternation with its
# own `RX_PUSH` and two extra labels -- **two different programs for one
# group** -- and `RX_RESUME_FRAMES` moves 2 -> 3 with it. The ANSWERS are
# unchanged, because `altcls` is answer-preserving in both directions, which is
# exactly why no corpus cell can see this and it needs a structural rule.
#
# THE DISCHARGE WITNESS IS NOT A HAZARD, and measuring that is what stops this
# rule being over-stated: `((?>a)b)(?1)` compiles BYTE-IDENTICALLY under the
# same sabotage, because `pcrec_discharge_atomic` splices by rewriting the
# parent's `->l` IN PLACE, so the `A_CAP` this module binds to keeps its
# identity and sees the discharge. Wave A2 named both passes; only one of them
# rebuilds the node a callee is rooted at.
if pcrec_run "$PCREC" -p rx --features all --engine=vm -o "$WORKDIR/dd14_rb.c" --pattern '((?:a|b))(?1)' >/dev/null 2>&1; then
    dd14_merges=$(grep -m1 '^#define RX_ALTCLS_MERGES' "$WORKDIR/dd14_rb.c" | awk '{print $3}')
    dd14_push=$(grep -c 'RX_PUSH(' "$WORKDIR/dd14_rb.c")
    if [ "${dd14_merges:-0}" -lt 1 ]; then
        bad "[DD-14-RECURSION rule 3]: '((?:a|b))(?1)' stamps RX_ALTCLS_MERGES ${dd14_merges:-?} -- altcls no longer merges this alternation, so the fixture cannot express the hazard and this rule is measuring nothing"
    elif [ "$dd14_push" -ne 1 ]; then
        bad "[DD-14-RECURSION rule 3]: '((?:a|b))(?1)' emits $dd14_push RX_PUSH( sites, expected 1 (the macro definition alone). altcls merged the only alternation, so NEITHER the lexical occurrence NOR the callee region should need a resume frame -- an extra push means the region was emitted from a STALE u.call.body naming the pre-altcls subtree, i.e. two different programs for one group"
    else
        ok "[DD-14-RECURSION rule 3] (wave A2's pass-ordering finding): '((?:a|b))(?1)' merges its alternation AND emits no resume push in either program -- the callee region and the lexical occurrence come from the same node"
    fi
else
    bad "[DD-14-RECURSION rule 3]: pcrec failed to compile the fixture '((?:a|b))(?1)'"
fi

# RULE 4 ([DD-14] wave F, D71 item 4) -- `(?(DEFINE)X)` AND `(?:X){0}` EMIT
# THE SAME PROGRAM, and this is the rule that makes "one row, zero new
# mechanism" checkable rather than merely asserted.
#
# The port produces an `A_REP` with rmin == rmax == 0 over the parsed body --
# the node `p_rep` builds for `(?:X){0}` -- so every pass below the parser
# sees a shape it already had. If that is true, the two spellings' artifacts
# can differ ONLY in the places the PATTERN TEXT itself appears: the header
# echo, the `#include` of the per-output header, and the byte OFFSET in the
# engine-selection reason (the capture group sits at a different column in the
# two spellings). Everything else -- every label, every frame, every slot,
# every stamped constant -- must be identical byte for byte.
#
# THE NORMALISATION IS DELIBERATELY NARROW: the pattern's own text and any
# `offset N` are erased, and NOTHING ELSE. A rule that filtered more would
# start hiding the differences it exists to find.
#
# AND IT CARRIES ITS OWN POSITIVE CONTROL. A comparison that normalised away
# everything would pass on any two patterns, so a THIRD pattern that is
# genuinely a different program is run through the identical pipeline and must
# NOT compare equal. Without it this rule would go green on a normaliser that
# had quietly started deleting the whole file.
dd14_norm() {   # $1 = artifact, $2 = the pattern text to erase
    # FOUR THINGS ARE ERASED AND NOTHING ELSE, each of them a fact about the
    # pattern's TEXT rather than about the program:
    #   * the pattern verbatim (the header echo and the IR listing),
    #   * the `.pattern` / `.pattern_len` stamp -- one whole line, because the
    #     emitter writes it C-string-escaped (`?` becomes `\?` to keep a
    #     trigraph out of the source) and re-deriving that escaping here would
    #     be a second copy of the emitter's rule,
    #   * any byte OFFSET (the capture group sits at a different column in the
    #     two spellings),
    #   * the `#include` of the per-output header.
    # A fifth erasure would start hiding the differences this rule exists to
    # find, which is what the positive control below is watching for.
    dd14_raw=$(printf '%s' "$2" | sed 's/[][\\.*^$/&|]/\\&/g')
    sed -e "s|$dd14_raw||g" \
        -e 's/^\( *\)\.pattern = ".*",$/\1.pattern = "P",/' \
        -e 's/offset [0-9][0-9]*/offset N/g' \
        -e 's/\.pattern_len = [0-9][0-9]*/.pattern_len = N/' \
        -e 's/^#include ".*\.h"$/#include "H"/' "$1"
}
dd14_zero='(?:(a)){0}(?1)b'
dd14_def='(?(DEFINE)(a))(?1)b'
dd14_ctl='(?:(a)){1}(?1)b'
if pcrec_run "$PCREC" -p rx --features all -o "$WORKDIR/dd14_z.c" --pattern "$dd14_zero" >/dev/null 2>&1 &&
   pcrec_run "$PCREC" -p rx --features all -o "$WORKDIR/dd14_d.c" --pattern "$dd14_def"  >/dev/null 2>&1 &&
   pcrec_run "$PCREC" -p rx --features all -o "$WORKDIR/dd14_c.c" --pattern "$dd14_ctl"  >/dev/null 2>&1; then
    dd14_norm "$WORKDIR/dd14_z.c" "$dd14_zero" > "$WORKDIR/dd14_z.n"
    dd14_norm "$WORKDIR/dd14_d.c" "$dd14_def"  > "$WORKDIR/dd14_d.n"
    dd14_norm "$WORKDIR/dd14_c.c" "$dd14_ctl"  > "$WORKDIR/dd14_c.n"
    if ! cmp -s "$WORKDIR/dd14_z.n" "$WORKDIR/dd14_d.n"; then
        bad "[DD-14-RECURSION rule 4] (D71 item 4): '$dd14_def' and '$dd14_zero' emit DIFFERENT programs once the pattern text and offsets are normalised away -- $(diff "$WORKDIR/dd14_z.n" "$WORKDIR/dd14_d.n" | grep -c '^[<>]') differing lines. The DEFINE lowering has grown a mechanism of its own, which is exactly what 'one row, zero new mechanism' rules out"
    elif cmp -s "$WORKDIR/dd14_z.n" "$WORKDIR/dd14_c.n"; then
        bad "[DD-14-RECURSION rule 4]: THE POSITIVE CONTROL FAILED -- '$dd14_ctl' normalises equal to '$dd14_zero' too, so the normaliser is erasing the program and this rule proves nothing about the DEFINE"
    else
        ok "[DD-14-RECURSION rule 4] (D71 item 4): '$dd14_def' and '$dd14_zero' emit the SAME program byte for byte (pattern text and offsets normalised), while the '{1}' control does not -- the DEFINE really is the {0}-callee shape"
    fi
else
    bad "[DD-14-RECURSION rule 4]: pcrec failed to compile one of the three fixtures"
fi

# ---- [DD-14.FB] the caller-provided frame buffer (D71 item 2, spec §10) ----
#
# THE STRUCTURAL HALF of this feature's checks. The BEHAVIOURAL half is
# tests/recursion/framebuffer.rxt (the give-up and the match off one artifact,
# the trail binding first, the NULL descriptor repeating the un-suffixed
# entry's answers) and tests/recursion/run_frame_buffer.sh (the NULL-
# equivalence spread and the mmap worked example, on demand). What lives HERE
# is everything a corpus cell structurally cannot see.
#
# THE FIRST CHECK IS THE COMPATIBILITY PROMISE ITSELF. Spec §10.8 says the
# three existing entries keep their exact signatures, and adds "stated
# explicitly because it is the compatibility promise, and because the
# implementation lane owes a check that asserts each line". A wrapper that
# quietly changed one of those declarations would break every vendored
# consumer and pass the whole .rxt corpus, because the corpus calls the
# entries through a driver it recompiles every time. So the declarations are
# pinned CHARACTER FOR CHARACTER, on both engines.
fb_decl_search='int rx_search(const unsigned char *subject, size_t subject_length, size_t search_from, ptrdiff_t (*capture_spans)[2]);'
fb_decl_match='ptrdiff_t rx_match(const rx_ctx *ctx);'
fb_decl_caps='ptrdiff_t rx_match_caps(const rx_ctx *ctx, ptrdiff_t (*capture_spans_out)[2]);'
fb_decl_search_in='int rx_search_in(const unsigned char *subject, size_t subject_length, size_t search_from, ptrdiff_t (*capture_spans)[2], const rx_buffers *buffers);'
fb_decl_match_in='ptrdiff_t rx_match_in(const rx_ctx *ctx, const rx_buffers *buffers);'
fb_decl_caps_in='ptrdiff_t rx_match_caps_in(const rx_ctx *ctx, ptrdiff_t (*capture_spans_out)[2], const rx_buffers *buffers);'

fb_ok=1
fb_why=""
# One VM artifact and one DFA artifact, both SPLIT-form so the header is a
# separate file — which is where a caller reads all of this from.
if pcrec_run "$PCREC" -p rx --features all --engine=vm -o "$WORKDIR/fb_vm.c" --pattern '^(a(?1)?b)$' >/dev/null 2>&1 &&
   pcrec_run "$PCREC" -p rx --no-captures -o "$WORKDIR/fb_dfa.c" --pattern 'a(b|c)+d' >/dev/null 2>&1; then
    for fb_h in "$WORKDIR/fb_vm.h" "$WORKDIR/fb_dfa.h"; do
        for fb_d in "$fb_decl_search" "$fb_decl_match" "$fb_decl_caps" \
                    "$fb_decl_search_in" "$fb_decl_match_in" "$fb_decl_caps_in"; do
            grep -qxF "$fb_d" "$fb_h" || { fb_ok=0; fb_why="$fb_why
    $(basename "$fb_h"): missing exactly '$fb_d'"; }
        done
    done
    if [ "$fb_ok" -eq 1 ]; then
        ok "[DD-14.FB] (§10.8/§10.2): all SIX entry declarations are byte-exact in the emitted header, on BOTH engines — the three existing ones unchanged character for character (the compatibility promise), the three _in ones present unconditionally (so a consumer's call site does not stop compiling when the pattern selects the other engine)"
    else
        bad "[DD-14.FB]: an entry declaration is not byte-exact:$fb_why"
    fi

    # THE SIZING SURFACE, on both engines, with the DFA side INERT. The four
    # sizing macros read 0 there and the alignment reads 1 — 0 would be the
    # wrong inert value for the alignment, because a caller rounding an arena
    # cursor UP to it would divide by zero.
    fb_missing=""
    for n in RX_RESUME_FRAMES RX_TRAIL_FRAMES RX_RESUME_FRAME_SIZE RX_TRAIL_FRAME_SIZE RX_BUFFER_ALIGN; do
        for fb_h in "$WORKDIR/fb_vm.h" "$WORKDIR/fb_dfa.h"; do
            c="$(grep -cE "^#define $n\b" "$fb_h")"
            [ "$c" -eq 1 ] || fb_missing="$fb_missing $(basename "$fb_h"):$n(x$c)"
        done
    done
    fb_vm_fsz="$(sed -n 's/^#define RX_RESUME_FRAME_SIZE //p' "$WORKDIR/fb_vm.h")"
    fb_vm_tsz="$(sed -n 's/^#define RX_TRAIL_FRAME_SIZE //p' "$WORKDIR/fb_vm.h")"
    fb_vm_align="$(sed -n 's/^#define RX_BUFFER_ALIGN //p' "$WORKDIR/fb_vm.h")"
    fb_dfa_fsz="$(sed -n 's/^#define RX_RESUME_FRAME_SIZE //p' "$WORKDIR/fb_dfa.h")"
    fb_dfa_cap="$(sed -n 's/^#define RX_RESUME_FRAMES //p' "$WORKDIR/fb_dfa.h")"
    fb_dfa_align="$(sed -n 's/^#define RX_BUFFER_ALIGN //p' "$WORKDIR/fb_dfa.h")"
    if [ -n "$fb_missing" ]; then
        bad "[DD-14.FB] (§10.4): sizing macro(s) not emitted exactly once:$fb_missing"
    elif [ "${fb_vm_fsz:-0}" -lt 1 ] || [ "${fb_vm_tsz:-0}" -lt 1 ] || [ "${fb_vm_align:-0}" -lt 1 ]; then
        bad "[DD-14.FB]: a VM artifact stamps a non-positive frame/trail/align size (frame=$fb_vm_fsz trail=$fb_vm_tsz align=$fb_vm_align) — a caller dividing its reservation by that gets a divide-by-zero or a nonsense capacity"
    elif [ "${fb_dfa_fsz:-x}" != "0" ] || [ "${fb_dfa_cap:-x}" != "0" ]; then
        bad "[DD-14.FB] (§10.4): a DFA artifact's sizing macros are not INERT (RESUME_FRAMES=$fb_dfa_cap RESUME_FRAME_SIZE=$fb_dfa_fsz) — that engine has no resume stack to size and must say so with 0"
    elif [ "${fb_dfa_align:-x}" = "0" ]; then
        bad "[DD-14.FB]: a DFA artifact stamps RX_BUFFER_ALIGN 0 — the inert alignment must be 1 (every pointer satisfies it); 0 makes a caller's round-up arithmetic a division by zero"
    else
        ok "[DD-14.FB] (§10.4): the five sizing macros are emitted exactly once on both engines; the VM artifact stamps real sizes (frame=$fb_vm_fsz trail=$fb_vm_tsz align=$fb_vm_align) and the DFA artifact stamps them INERT (0/0/0/0, align 1)"
    fi

    # THE ARTIFACT CHECKS ITS OWN STAMPED SIZES. The macros are literals
    # because the two structs are .c-private, so the only thing standing
    # between "stamped for the wrong struct" (sabotage row S-FB6) and a
    # caller's under-allocation is this assertion existing.
    fb_sa="$(grep -c '_Static_assert(sizeof(rx_frame) == RX_RESUME_FRAME_SIZE' "$WORKDIR/fb_vm.c")"
    fb_sa2="$(grep -c '_Static_assert(sizeof(rx_trail_entry) == RX_TRAIL_FRAME_SIZE' "$WORKDIR/fb_vm.c")"
    fb_sa3="$(grep -c '_Static_assert(_Alignof(rx_frame) <= RX_BUFFER_ALIGN' "$WORKDIR/fb_vm.c")"
    if [ "$fb_sa" -eq 1 ] && [ "$fb_sa2" -eq 1 ] && [ "$fb_sa3" -eq 1 ]; then
        ok "[DD-14.FB]: a VM artifact carries all three _Static_asserts reconciling the stamped sizes/alignment with the real sizeof/_Alignof — a size stamped from the wrong struct (S-FB6) or computed for the wrong target model is a build failure, not a caller-side overrun"
    else
        bad "[DD-14.FB]: the stamped-size _Static_asserts are missing from a VM artifact (frame=$fb_sa trail=$fb_sa2 align=$fb_sa3). Without them RX_RESUME_FRAME_SIZE is an unchecked literal and a caller sizes its reservation from it"
    fi

    # NO CAPACITY SITE STILL READS THE STAMPED CONSTANT. This is sabotage row
    # S-FB4's structural twin and the reason §11 item 3 enumerates all seven:
    # a guard left reading the immediate over-runs a larger caller buffer at
    # exactly the stamped capacity, which every cell using the DEFAULT
    # capacity passes.
    fb_stale="$(grep -cE 'resume_depth >= RX_RESUME_FRAMES|trail_depth >= RX_TRAIL_FRAMES|call_top >= RX_RESUME_FRAMES' "$WORKDIR/fb_vm.c")"
    fb_live="$(grep -cE 'resume_depth >= run->resume_cap|trail_depth >= run->trail_cap|call_top >= run->resume_cap' "$WORKDIR/fb_vm.c")"
    if [ "$fb_stale" -ne 0 ]; then
        bad "[DD-14.FB] (§11 item 3, S-FB4): $fb_stale capacity guard(s) in a call-bearing VM artifact still compare against the stamped RX_RESUME_FRAMES/RX_TRAIL_FRAMES instead of run->resume_cap/run->trail_cap — a caller buffer larger than the default over-runs at exactly the stamped capacity, and every default-capacity cell passes"
    elif [ "$fb_live" -lt 4 ]; then
        bad "[DD-14.FB]: only $fb_live capacity guard(s) read the run state's capacity fields in a call-bearing VM artifact — expected at least 4 (RX_TRAIL, RX_PUSH, RX_CALL and the region-exit guard). Too few means a guard was deleted rather than converted, which this check must not read as success"
    else
        ok "[DD-14.FB] (§11 item 3): every capacity guard in a call-bearing VM artifact reads run->resume_cap/run->trail_cap ($fb_live sites) and none compares against the stamped constant"
    fi

    # [K36] THE REGION EXIT TESTS `call_top` BEFORE IT READS THROUGH IT. Each
    # label opens a new stretch: a read of `resume_stack[run->call_top]`, or the
    # return's copy `call_frame = run->call_top` that it reads through, with no
    # `call_top >= run->resume_cap` test since the last label is a read the
    # tripwire comes too late for. Not reachable by a known subject, so only
    # the text can show it. Two witnesses: one region with restores, and one
    # with none, where the return's read is the only one.
    k36_count() {   # k36_count ARTIFACT: "<reads> <reads before the test>"
        awk '/^rx_L[0-9]+:/ { g = 0 }
             /run->call_top >= run->resume_cap/ { g = 1 }
             /resume_stack\[run->call_top\]|call_frame = run->call_top/ { n++; if (!g) bad++ }
             END { print n + 0, bad + 0 }' "$1"
    }
    k36="$(k36_count "$WORKDIR/fb_vm.c")"
    if [ "${k36#* }" -eq 0 ] && [ "${k36% *}" -ge 4 ]; then
        ok "[K36] all ${k36% *} reads through run->call_top at a region exit follow its bounds test"
    else
        bad "[K36] '^(a(?1)?b)\$': reads through run->call_top / of them before the bounds test: $k36 (want at least 4 / 0)"
    fi
    k36=""
    pcrec_run "$PCREC" -p rx --features all --engine=vm -o "$WORKDIR/k36.c" --pattern 'a(?R)?b' >/dev/null 2>&1 &&
        k36="$(k36_count "$WORKDIR/k36.c")"
    if [ "$k36" = "1 0" ]; then
        ok "[K36] a region with no restores ('a(?R)?b'): the return's one read follows the bounds test"
    else
        bad "[K36] 'a(?R)?b': reads through run->call_top / of them before the bounds test: '$k36' (want '1 0')"
    fi

    # THE DELEGATION DIRECTION (design §5.2, sabotage row S-FB5). `_in` with a
    # NULL descriptor calls the un-suffixed entry; the reverse would make the
    # `_in` entry own the default storage and declare 128 KB of arrays on its
    # own frame unconditionally, which is the whole thing this feature exists
    # to avoid. Checked on the TEXT because the stack cost, not the answers,
    # is what the wrong direction loses — tests/recursion/framebuffer.rxt's
    # NULL cells pass under either direction.
    # [CHECKERS] U3 step 3d-C: the un-suffixed entry is called through its
    # static twin `rx__search` (the one twin rule); the direction is the same.
    if grep -q 'if (!buffers) return rx__search(subject, subject_length, search_from, capture_spans);' "$WORKDIR/fb_vm.c" &&
       ! grep -qE '^\s*return rx__?search_in\(subject, subject_length, search_from, capture_spans, NULL\);' "$WORKDIR/fb_vm.c"; then
        ok "[DD-14.FB] (design §5.2, S-FB5): the delegation runs _in -> un-suffixed on a NULL descriptor, and the un-suffixed entry does NOT route through _in — which is what keeps the default storage off <prefix>_search_in's stack frame"
    else
        bad "[DD-14.FB] (S-FB5): the NULL delegation is missing or runs the wrong way in a VM artifact. If rx_search calls rx_search_in(..., NULL), then rx_search_in owns the default arrays and declares them unconditionally — C cannot declare a local conditionally — so the caller who supplied buffers pays the stack cost anyway"
    fi

    # THE STAMP FOLLOWS THE AXIS THAT MOVES THE STRUCT, and `--trace` is that
    # axis. The tracing member (`int id;`) is on the resume frame, so a traced
    # artifact's frame is a DIFFERENT SIZE from an untraced one's -- MEASURED
    # on this box: 24 -> 32 call-free, 40 -> 48 call-bearing, because the
    # `int` no longer shares a padding hole with the two size_t counters. A
    # stamp that read 40 on a traced call-bearing artifact would hand a caller
    # a capacity 20% larger than its reservation actually holds.
    #
    # IT CANNOT DRIFT THROUGH THE MEMBER LIST, which is the point of there
    # being one: `vm_frame_fields` both EMITS the struct and FEEDS the size
    # arithmetic, so a list that forgot the tracing axis would emit a struct
    # with no `id` member and the artifact would fail to compile on the
    # missing member, not on a wrong number. What this check covers is the
    # remaining route -- a SECOND computation of the size, blind to an axis
    # the struct sees -- and the artifact's own `_Static_assert` is what
    # catches that. VALIDATED IN THE FAILING DIRECTION (2026-08-25, scratch
    # build, never committed): an emitter patched to stamp the size from a
    # second, trace-blind member list stamps 40 on the traced call-bearing
    # artifact and the generated file then fails to compile with
    # "static assertion failed: RX_RESUME_FRAME_SIZE disagrees with
    # sizeof(rx_frame)". So the assertion is a live guard here, not decoration.
    fb_tr_ok=1
    fb_tr_why=""
    for fb_tr in "recursion:^(a(?1)?b)\$:48" "none:(a|aa)+b:32"; do
        fb_tr_feat="${fb_tr%%:*}"; fb_tr_rest="${fb_tr#*:}"
        fb_tr_pat="${fb_tr_rest%:*}"; fb_tr_want="${fb_tr_rest##*:}"
        fb_tr_flags=(--engine=vm --trace)
        [ "$fb_tr_feat" != "none" ] && fb_tr_flags+=(--features "$fb_tr_feat")
        if ! pcrec_run "$PCREC" -p rx "${fb_tr_flags[@]}" -o "$WORKDIR/fb_tr.c" --pattern "$fb_tr_pat" >/dev/null 2>&1; then
            fb_tr_ok=0; fb_tr_why="$fb_tr_why; pcrec failed on --trace '$fb_tr_pat'"; continue
        fi
        fb_tr_got="$(sed -n 's/^#define RX_RESUME_FRAME_SIZE //p' "$WORKDIR/fb_tr.h")"
        [ "$fb_tr_got" = "$fb_tr_want" ] || {
            fb_tr_ok=0
            fb_tr_why="$fb_tr_why; --trace '$fb_tr_pat' stamps $fb_tr_got, expected $fb_tr_want"
        }
        # AND THE ARTIFACT MUST COMPILE, which is where the _Static_assert
        # lives. Without this the stamp check above would pass on a build whose
        # struct and stamp disagree in the other direction.
        gen_cc "[DD-14.FB] traced artifact" "$CC" -c $GENCFLAGS -I"$WORKDIR" \
            -o "$WORKDIR/fb_tr.o" "$WORKDIR/fb_tr.c" \
            || { fb_tr_ok=0; fb_tr_why="$fb_tr_why; the traced '$fb_tr_pat' artifact does not COMPILE (see the _Static_assert)"; }
    done
    if [ "$fb_tr_ok" -eq 1 ]; then
        ok "[DD-14.FB] (--trace axis): a traced artifact stamps RX_RESUME_FRAME_SIZE 48 (call-bearing) and 32 (call-free), NOT the untraced 40/24 — the member list that EMITS the traced struct is the one that stamps it — and both traced artifacts compile, so their _Static_asserts agree with the real sizeof"
    else
        bad "[DD-14.FB] (--trace axis): the stamped frame size does not follow the tracing member$fb_tr_why. A caller sizing a reservation from RX_RESUME_FRAME_SIZE on a traced artifact would over-count its capacity"
    fi

    # [K95] A TRACED artifact whose calls are ALL spliced (no linked call, so
    # no `call_top` frame member) must still compile: the traced RX_PUSH used
    # to write `.call_top` on `has_calls` while the frame member is gated on
    # `has_linked_calls`. `(a+)a(?1)` needs a push in the called loop, which
    # the K93 fix keeps (the loop is no longer possessified against the
    # lexical follow). Present on main, exposed by tests/recursion/k93.rxt.
    k95_ok=1; k95_why=""
    for k95_pat in '(a+)a(?1)' '(a{1,3})b(?1)(?1)a' '(a)b(?1)a'; do
        if ! pcrec_run "$PCREC" -p rx --features recursion --trace -o "$WORKDIR/k95.c" --pattern "$k95_pat" >/dev/null 2>&1; then
            k95_ok=0; k95_why="$k95_why; pcrec refused '$k95_pat'"; continue
        fi
        gen_cc "[K95] traced spliced-call artifact" "$CC" -c $GENCFLAGS -I"$WORKDIR" \
            -o "$WORKDIR/k95.o" "$WORKDIR/k95.c" \
            || { k95_ok=0; k95_why="$k95_why; the traced '$k95_pat' artifact does not COMPILE"; }
    done
    if [ "$k95_ok" -eq 1 ]; then
        ok "[K95] --trace on spliced-only call patterns compiles (RX_PUSH's call_top line follows the frame member's gate, has_linked_calls)"
    else
        bad "[K95] --trace on a spliced-only call pattern: $k95_why"
    fi

    # rx_info's four new fields and the abi bump, on both engines.
    fb_abi_vm="$(grep -m1 '^    \.abi = ' "$WORKDIR/fb_vm.c" | tr -dc '0-9')"
    fb_abi_dfa="$(grep -m1 '^    \.abi = ' "$WORKDIR/fb_dfa.c" | tr -dc '0-9')"
    fb_fields=1
    for n in resume_frames trail_frames resume_frame_size trail_frame_size; do
        grep -qE "^    \.$n = " "$WORKDIR/fb_vm.c" || fb_fields=0
        grep -qE "^    \.$n = 0,$" "$WORKDIR/fb_dfa.c" || fb_fields=0
    done
    # [DD-13], 2026-08-25: abi 3 -> 4. The number this check pins is the
    # EMITTED SCAFFOLDING's version (D76), not this wave's four fields alone —
    # [DD-13] added three `#define`s and no struct field, and bumped it. So the
    # pin moves with every such event, and what stays [DD-14.FB]'s own claim is
    # the four FIELDS below, which are asserted separately and did not move.
    #
    # [DD-13c], 2026-08-25: 5 -> 6 ([OPT-1]'s two-tier entry took 4 -> 5
    # immediately before), for the same D76 reason — r37's two scope findings move
    # emitted `#define` bytes on the proven-empty DFA artifacts and on every VM
    # hybrid, and no struct field. **PROVISIONAL, pending the manager's ruling
    # on merge order**: if srStamp2 merges first this is 5. THE NUMBER IS
    # SPELLED HERE BY HAND ON PURPOSE — reading it out of `emit_dfa.c` would
    # make the check agree with the emitter by construction, which is the
    # control-shares-a-source failure (learnings.md §3). Updating it is part of
    # the bump, and this check firing is how a bump that forgot a doc gets
    # noticed. It DID fire on [DD-13c]'s first `make test-codegen`.
    # THE abi CHANGE LOG IS `docs/dev/history/abi_changelog.md` AND NOTHING
    # ELSE ([REVW.A1], 2026-09-19, which ruled it `docs/spec/match_api.md` §6;
    # moved verbatim to docs/dev/history/ by lane specclean, 2026-10-09). This is a CHECK, not a home: the pin below is
    # the assertion, and the failure message's transition narrative is a COPY
    # kept for the reader who meets the red without the spec open. Every bump
    # updates §6 by its own D76/D94 ritual; this string is updated FROM §6,
    # never authored here. It had drifted by exactly the amount that predicts:
    # `20->21` and `21->22` were missing (each later wave appended its own
    # transition instead of backfilling), and both were backfilled from §6 in
    # this change.
    ABI_EXPECT=125
    if [ "$fb_abi_vm" != "$ABI_EXPECT" ] || [ "$fb_abi_dfa" != "$ABI_EXPECT" ]; then
        bad "[DD-14.FB] (§10.4): rx_info.abi is $fb_abi_vm (VM) / $fb_abi_dfa (DFA), expected $ABI_EXPECT on both — the emitted scaffolding's version (D76), bumped by [DD-14.FB]'s four sizing fields (2->3), by [DD-13]'s DFA selection stamps (3->4), by [OPT-1]'s two-tier entry (4->5), by [DD-13c]'s empty-scan value + hybrid scan stamps + the two rx_info mirrors (5->6), and by [OPT-3]'s pre-multiplied DFA transition table (6->7 — the FIRST bump that moves emitted PROGRAM bytes and not scaffolding only: the tables, the state variables, the dead test and the transition line, plus the new <PREFIX>_DFA_TABLE stamp), and by [ENG-FORM]'s opaque DFA state token (7->8 — the largest emitted-text event so far: a file-scope block of static inline state accessors per machine, and a scan loop rewritten against them, with no struct offset moved and no stamp VALUE changed), and by [OPT-K]'s offset-k candidate-start skip (8->9 — a <PREFIX>_DFA_PREFILTER_OFFSETS stamp line on EVERY DFA artifact, plus, on an artifact that selects the form, a file-scope <prefix>_ofsskip block, up to three candidate tables and a changed prefilter body with a reseed in it), and by [ENG-ABS]'s anchored match-here form (9->10 — a <PREFIX>_DFA_MATCH stamp line and an rx_info.match_form field on EVERY artifact, plus, on a DFA artifact that selects the form, a file-scope <prefix>_anchored_state accessor block, a THIRD machine's tables inside <prefix>_match, and rewritten _match/_match_caps bodies), and by [ART-SIZE]'s emitted-size term and caps (10->11), and by [OPT-4]'s prefilter-language stamp (11->12 — a <PREFIX>_VM_PREFILTER_LANG line AND its <PREFIX>_VM_PREFILTER_LANG_WHY companion on every VM HYBRID and on no other artifact; on the few hybrids above PCREC_PREFILTER_EXACT_NFA_STATES the two lines also come with a smaller inlined prefilter's tables and a dropped prefilter-window MRL ceiling; the SAME bump also adds <PREFIX>_ENGINE_SEL, unconditional on EVERY artifact and both engines, which is why a DFA artifact's scaffolding moves at abi 12 as well), and by [OPT-5]'s DFA SCAN EDGE (12->13 -- a <PREFIX>_DFA_SCAN_EDGE stamp line on EVERY artifact, plus, on any DFA scan whose machine carries a counted class run, one in-loop scan block per edge, a membership table per non-range edge, and the run's interior states DELETED from every per-state table: this is the first bump that moves the MACHINE and not only the emitted text), and by [CC-CLANG]'s clang-compatibility pair (13->14 -- an __has_attribute guard around emit_search_head's noclone line on EVERY DFA and VM-hybrid artifact, plus the fail label's pop-and-resume goto* dispatch omitted entirely on a FRAMELESS VM artifact with no RX_PUSH and no RX_CALL site: no answer moves on either half), and by [DD-13b.W1.2]'s rx_info.name + nentries (14->15 -- two APPENDED struct members and two initializer lines on EVERY artifact of both engines, no struct offset moved, no emitted program byte moved and no stamp VALUE changed: the first scaffolding-only bump since [OPT-1]), and by [OPT-5] STEP 2's START-PINNED SEARCH (15->16 -- the mirror image of the bump before it: EVERY artifact of both engines gains an APPENDED rx_info.search_form member and its initializer line (no struct offset moves; it is appended after \`nentries\`, the [DD-13c] discipline's substance rather than its dated \"after match_form\" wording), every artifact CONTAINING a DFA scan (a VM HYBRID included) gains a <PREFIX>_DFA_START stamp line, and on any artifact whose forward machine's start state accepts unconditionally the whole REVERSE machine leaves the file -- its tables, its accessor block, its scan-edge membership tables and the reverse scan loop -- with <PREFIX>_DFA_TABLE and <PREFIX>_DFA_SCAN_EDGE's folds no longer reading a machine the artifact does not contain; no answer moves either way, which is what --harness=no-start-pinned sweeps; RIDING the same bump by manager ruling, [OPT-VMFL]'s <PREFIX>_VM_FRAMELESS joins it -- one more stamp line on EVERY VM artifact and every hybrid, 1 iff the program emits no RX_PUSH site and no linked call so the fail label has no pop-and-resume dispatch, held to the artifact's own scoped goto* count by tests/codegen/run_vm_frameless.sh), and by [CC-DIFF] STEP 1's two emitted-code spellings (16->17 -- ONE event for both, since both are emitter changes on the same landing: (a) the eight VM entry-chain statics (<prefix>_run_state_bind/_run_state_init/_reset_for_next_attempt/_match_anchored/_report_captures and the three <prefix>_{search,match,match_caps}_run) gain 'static inline __attribute__((always_inline))' IFF <PREFIX>_VM_FRAMELESS is 1, so a FRAMED artifact is byte-identical to abi 16 and a frameless one loses its out-of-line <prefix>_search_run / <prefix>_match_anchored copies, its 152-byte entry frame and its stack-protector canary; and (b) a DFA transition or accept table whose cells are ALL EQUAL is NOT EMITTED and its accessor returns the constant, dropping the table parameter but keeping the state and class parameters so a call site's subject[pos++] is still evaluated, with a new <PREFIX>_DFA_UNIFORM_FOLDS integer stamp on every artifact containing a DFA scan counting how many folded (0..6; <PREFIX>_DFA_TABLE keeps naming the ENCODING that was selected, which still fixes the folded constant, so a 'premultiplied' artifact can read 4 here and carry no table) -- no answer moves on either half), and by [ENG-ISL] STEP 1's VM ALTERNATION ISLAND (17->18 -- a flat alternation whose whole subtree matches a FINITE SET OF LITERAL BYTE STRINGS is lowered as a TRIE over those strings (a byte compare at a node with one child, a switch at a node with several, one try site per node where an alternative ends, and the candidate list at each end node written out in ascending original index) instead of vm_alt's chain of one resume frame per untried branch; EVERY VM artifact gains a <PREFIX>_VM_ALT_ISLANDS line whatever its value, and on any artifact that takes an island the emitted PROGRAM changes shape -- which makes this the FIRST bump in this list whose change reaches the VM program REGION itself rather than the scaffolding, tables, entry chain or prefilter above it, so run_recursion_identity.sh's comparison (A) carries an IFF for it (a moved region is excused only where the artifact's own RX_VM_ALT_ISLANDS reads > 0, and an artifact that stamps one whose region did NOT move fails); no answer moves either way, which is what the --harness=no-alt-island arm sweeps), and by [OPT-EDGE] STEP 1's SHARED-SENTINEL SCAN-EDGE DISPATCH (18->19 -- this event is [OPT-EDGE] alone after K43 (b) was dropped from it on measurement. On any DFA machine carrying a scan edge the edge HEADS are renumbered to the machine's TOP rows, the loop emits one extra accessor <prefix>_<m>_is_stop (folded to the constant 1 where every state is a head) and its ONE per-iteration state test now answers dead-or-head, and the per-edge 'if (state == HEAD && ...)' blocks move off the generic path onto an edge path reached only from that test -- so the emitted state NUMBERS of an edge-bearing machine move, while an artifact with NO scan edge (which includes every -fno-scan-edge build) is byte-identical to abi 17. A new precondition (8) in src/opt/scanedge.c additionally refuses a head that any SEED family names, which measured 11 of 2,539 corpus artifacts losing an edge -- 10 of them all of theirs, every one a \\b/\\B pattern stamping RX_DFA_SCAN_EDGE \"none\" where abi 17 stamped a body form. No answer moves: test-axes is answer-identical on all 21 axes), and by [DD-13b.W1.3]'s COMPOSITION (19->20): on a COMPOSED artifact (pcrec --source) rx_info.groups[] gains rows the target pattern did not declare, each carrying a non-NULL .ref naming the DEFINITION it came from -- the column D61 reserved and every artifact has emitted as a literal NULL until now; the array's sort key gains a LEADING SCOPE term (caller-scope rows, which are the pattern's own names AND any flat imports, before site-scoped \`site.group\` rows), so .nnames counts the caller-scope prefix and match_api section 6's shipped bsearch is correct unchanged while .nentries counts the whole array; .ngroups reads the PRIMARY pattern's own count so a definition's slots sit above it; and a DELIVERING call site retains what its callee matched, which adds trailed copies at that site's return and forces it to CALL_SPLICE. EVERY ONE OF THESE IS INVISIBLE ON A NON-COMPOSED COMPILE by construction -- ncap_primary equals ncap, no injected rows, .ref still NULL -- which is what makes identity gate (A) a real control on this change: MEASURED 176 artifacts / 0 differing against a compiler built from main), and by [OPT-EDGE] STEP 1.1's SCAN-EDGE ENTRY DISPATCH (20->21 -- the entry-seed check is generalised to 'is_stop && !is_dead' and precondition (8) now requires the seed AND a prefilter reseed, so the ENTRY BLOCK's shape moves on every edge-bearing artifact and on nothing else; no answer moves), and by [CC-DIFF] STEP 2's VM ENTRY SHAPE (21->22 -- two stamps on every VM artifact, <PREFIX>_VM_ENTRY_SHAPE and <PREFIX>_VM_PROGRAM_BYTES, plus the entry chain's shape at rungs 'shared'/'forward'; the VM program region is unmoved, and _VM_PROGRAM_BYTES deliberately costs STEP 1's \"framed artifacts are byte-identical\" property), and by [FORM-CHAR] STEP 1's ASCII-FOLD CLASS TEST (22->23 -- a two-member VM pool class that is an ASCII fold pair (differing only in bit 0x20, both letters, what D23's parse-time caseless folding produces) tests as '(byte | 0x20) == lower' with NO 32-byte bitmap table emitted, every VM artifact gains a <PREFIX>_VM_CLS_FOLDS activity-count line whatever its value, and the VM program REGION moves on exactly the fold-bearing population, so run_recursion_identity.sh's comparison (A) carries a SECOND deny-axis IFF (--harness=no-cls-fold must restore the pinned region, the island's shape one axis over); no answer moves either way, which is what --harness=no-cls-fold sweeps) , and by [K50]'s CHARACTER-BOUNDARY CANDIDATE STARTS (23->24 -- EVERY artifact of both engines gains TWO lines -- '#define PCREC_ERR_STARTPOS (-7)' in the shared PCREC_RX_ABI_H block, a below-the-floor CALLER-ARGUMENT REFUSAL rather than a give-up, and a <PREFIX>_STARTPOS_GUARD selection stamp ('guarded'/'permissive') in the shared prologue; no byte artifact moves in any other way (the utf8 backend supplies the character-start set and the byte backend supplies none, so the IR gate is not built, the class axis never produces UPC_NOSTART, ENG_ATTEMPT's loop gains no boundary continue and the entries emit no guard); a utf8 UNANCHORED DFA artifact's MACHINE moves, since the gate is a real NFA state the subset construction sees; a utf8 ENG_ATTEMPT artifact gains the loop's continue; and every utf8 artifact gains the caller-startpos guard at its entries. This is the FIRST bump in this list on a change that moves an ANSWER: \\B over 61 CE B1 from startpos 0 answered (2,2) and answers (3,3), which is libpcre2 10.46's answer under both UTF option words, so -fno-startpos-guard sweeps the CALLER-side half only and test-axes carries that half as a documented floored divergence class rather than an identity claim), and by [PORTFIX]'s CLANG-COMPATIBILITY LABEL FIX (24->25 -- every scan-edge-bearing DFA machine (or VM-hybrid inlined prefilter) of either direction gains a trailing ';' on its scan_views label and its scan_edge label ('<p>_<m>_scan_views:' -> '<p>_<m>_scan_views:;', same for scan_edge), closing a label-immediately-followed-by-a-declaration shape (view_decl's <dir>_view_state assignment) that gcc accepts as a -std=gnu11 extension and clang 21 rejects as -Wc23-extensions under -Werror; an artifact with no scan edge at all gains nothing, exactly as -fno-scan-edge already excuses it from every earlier scan-edge bump; no answer moves on either compiler), and by [OPT-DIAL]'s SPEED-VS-SIZE DIAL (25->26 -- every artifact of both engines gains exactly ONE line, \`#define <PREFIX>_TUNE \"<token>\"\`, a closed five-token selection stamp in the shared prologue, 23-28 bytes by token; nothing else moves at the default position \`balanced\`, which is STRUCTURAL rather than measured because every cell of that row in src/core/tune.c is the em-dash sentinel and its deny mask is empty; a non-default position may move far more, which is the dial's point, but no struct offset moves, no rx_info member is added or changed, and no answer moves at any position, which is the dial's own acceptance criterion), and by [EMIT-VERB]'s EMITTED-COMMENT AXIS (26->27 -- the artifact's NON-ESSENTIAL prose is no longer emitted by default (D112): every comment LINE leaves every artifact of both engines except the generated-by/pattern-echo provenance line and the shared PCREC_RX_ABI_H type block's doc-comments, which are the ESSENTIAL class; -fcomments restores the rest, and BOTH bits (PCREC_NO_COMMENTS, PCREC_FORCE_COMMENTS) are masked out of rx_info.flags. Measured 44.2% of a default artifact's source bytes over the 3,517 compiling corpus patterns (DFA 45.6%, VM 43.1%). This is the FIRST bump in this list that REMOVES emitted text rather than adding it, and the only one whose whole population is bytes the C compiler discards: the OBJECT FILE is byte-identical under both settings on 3,517 of 3,517 corpus artifacts, the comment-EXCLUDED source size is identical, and every emitted #define is identical -- so no cap, no refusal and no answer moves), and by [REL-1.4]'s VERSION STAMP (27->28 -- D115: the ESSENTIAL generated-by line, already the one line D112 keeps under every comment setting, now also names PCREC_VERSION (lib/pcrec.h) beside the abi digit -- '/* Generated by pcrec 0.1.0-beta (abi 28). Pattern: ... */' -- no struct offset moves, no rx_info member is added or changed, and no answer moves at all: the comment TEXT is the only thing that changed, on every artifact of both engines regardless of -fcomments), and by [OPTLOOP.1] batch 1's THREE WHOLE-WINDOW PRE-CHECKS (28->29 -- D119, ONE bump for the three because they are one emitted-scaffolding event on one landing: every artifact of BOTH engines gains TWO shared-prologue stamp lines, <PREFIX>_END_WINDOW and <PREFIX>_REQ_BYTE (each a string carrying a number or the token 'none', because 0 is a legal value of both facts and no number is free to mean 'declined'), and every VM artifact gains a THIRD, <PREFIX>_VM_START ('anchored'/'gstart'/'unanchored'); on the populations the three analyses actually reach the artifact additionally gains emitted PROGRAM text -- [OPT-ANCHOR-VM] a 'const size_t attempt_max = search_from;' declaration and its existing attempt-loop test rewritten to read it, [OPT-ENDWIN] a two-line clamp raising search_from to subject_length - W at both engines' search entries, [OPT-REQBYTE] a three-line memchr pre-check at those same two places plus a #include <string.h> on a VM artifact that had none. No struct offset moves, no rx_info member is added or changed, and no answer moves on any of the three: two of them remove only attempts that would have run and FAILED, which is why their sabotage rows S263/S265 are a STAMP row and an inverted-sense row rather than two of a kind, and the third moves a search's start position only within a window it has proved no match can begin before (tests/assertions/end_window.rxt is its 66-case answer-level net). --harness=no-vm-anchor-bound / --harness=no-end-window / -fno-req-byte each restore the pre-mechanism text on their own population exactly, which is what makes test-axes' sweep of the three new bits a control rather than a comparison of two new shapes), and by [OPTLOOP.2] batch 2's NECESSARY LITERAL RUN AND ITS SCAN PICK (29->30 -- D119, ONE bump for two mechanisms because their populations overlap and two bumps would re-pin the same manifests twice: every artifact of BOTH engines gains ONE shared-prologue stamp line, <PREFIX>_REQ_RUN (the run's bytes as lowercase hex, then '@', then the scanned member's index within them, or the token 'none' at L < 2 -- its two siblings' own 'none'-member shape and for their reason). On the run analysis's own population (18.6% of the corpus) the three-line memchr pre-check abi 29 added is REPLACED by a scan loop of about ten lines -- one memchr for the run's rarest member, one constant-length memcmp of the run at each hit, and a window guard of one or two conjuncts depending on whether the scanned member is the run's first byte. On the DISJOINT population with a necessary byte and no run, the emitted text is that same three-line check with, on 13.60% of the corpus, a DIFFERENT decimal in it: [OPT-FREQPICK] chooses the member of the necessary set a subject is least likely to contain rather than PCRE2's rightmost one, with PCRE2's rule surviving as the tiebreak and as the whole answer under every encoding the prior is not keyed to. No struct offset moves, no rx_info member is added or changed, and NO ANSWER MOVES: every byte of every run is a byte every match must contain, so both the wider check and the different pick can move a speed and nothing else. -fno-req-run restores abi 29's emitted text on the run population exactly and -fno-req-byte restores the pre-batch-1 text on both; the flags enum in lib/pcrec.h is respelled '1ull << N' in the same change, since PCREC_NO_REQ_RUN is bit 31 and '1u << 32' is undefined behaviour, with no value moved), and by [OPT-PRECHECK-ADMIT]'s ADMISSION OF THE WHOLE-WINDOW PRE-CHECK (30->31 -- D119/[OPTLOOP.1] ledger reading section 6, ratified G1+G2: every artifact of BOTH engines gains ONE shared-prologue stamp line, <PREFIX>_REQ_WHY, a closed four-token set ('emitted'/'none'/'one-attempt'/'dominated') saying why the artifact does or does not carry a [OPT-REQBYTE]/[OPT-REQPOS] pre-check -- <PREFIX>_ENGINE / <PREFIX>_ENGINE_WHY's own split, so that <PREFIX>_REQ_BYTE and <PREFIX>_REQ_RUN keep naming ONLY what the emitted check tests and no existing reader's value space moves. On the two declined populations the artifact LOSES emitted text: the three-line memchr pre-check (or tier 2b's scan loop) and, where nothing else in the body calls memchr, the #include <string.h> with it -- G2 where the route runs ONE attempt (the DFA's start_max row that is the literal 0 or search_from, i.e. dfa_interior_dead(d->s1u), which is the same predicate attempt_cand already declines the candidate-start prefilter on; the VM's RX_VM_START 'anchored'/'gstart'), and G1 where the artifact's own candidate-start memchr already scans a byte at least as rare by pcrec_byte_freq_ppm (identity alone under any encoding but byte). No struct offset moves, no rx_info member is added or changed, and NO ANSWER MOVES: a declined pre-check is a check not run, and the check could only ever return the answer the engine below it then returns anyway. -fno-req-byte still removes the whole mechanism, so its sweep is the control -- one bump per change, D76), and by [VAR]'s CALLER-VARIABLE SURFACE (31->32 -- module \`vars\` gives a pattern \${name}, whose bytes the CALLER supplies per call, and the whole surface lands in one event. On EVERY artifact of BOTH engines: a new fixed-literal ABI type rx_var {name,p,len} in the shared PCREC_RX_ABI_H block, TWO fields APPENDED to rx_ctx (const rx_var *vars; size_t nvars;) so no existing member's offset moves and -- the point of putting them there rather than on the entries -- rx_matchfn's signature is UNTOUCHED and a var-bearing artifact's <prefix>_match is still an rx_matchfn byte for byte, a #define PCREC_ERR_UNSET_VAR (-8) as the THIRD below-the-floor code in PCREC_ERR_STARTPOS's class (a caller REFUSAL: nothing attempted, caps untouched), and TWO members APPENDED to rx_info (const char *const *vars; int nvars;) carrying the variable-NAME table on rx_info.groups' model. A VAR-FREE artifact's whole change is the abi digit (a same-length substitution) plus those two rx_info initializer lines -- MEASURED at exactly +34 bytes on four witnesses spanning 13 KB to 762 KB written to the SAME -o basename, six changed lines each and no emitted program byte among them, which is stronger than the design's own \"unchanged except for the abi digit\" wording and is why tests/resource's a{5,25000} rescue pin moves 762367 -> 762401. On a VAR-BEARING artifact only: <PREFIX>_NVARS and one internal <PREFIX>_VAR_<NAME> index macro per name (the ARTIFACT's own index, never something a caller writes -- variables are passed BY NAME, because an index is meaningless across separately compiled artifacts), a <prefix>_var_names[] table rx_info.vars points at, a <prefix>_vars_resolve static that scans the caller's array ONCE PER CALL and evaluates each distinct expansion, the encoding seam's fifth and sixth residual entries \$_var_match/\$_var_match_caseless plus (under a multi-byte encoding) a seventh \$_var_valid, and a trailing const rx_var *vars, size_t nvars pair on <prefix>_search and its _in siblings -- which are not rx_ctx-shaped and so cannot read the ctx, <prefix>_search_in's own trailing-descriptor precedent with the descriptor staying LAST. NO ANSWER MOVES on any artifact that mentions no variable, and a var-bearing pattern could not be compiled at all before this bump, so there is no answer to move on the other side either, and by [K64] fix A's LINEARITY CONJUNCT ON G2 (32->33 -- [OPT-PRECHECK-ADMIT]'s G2 rule declined the necessary-byte pre-check wherever the VM route tries at most one start position, arguing the attempt reads no more than the check would scan -- true of a DFA and false of a backtracking VM program, where the pre-check is also the NO-MATCH PROOF bounding the call: a framed, unguarded, ^-anchored forced-VM one-attempt program gave up on its step budget where PCRE2 answers NOMATCH (K64). req_route_one_attempt now additionally requires the one attempt to be LINEAR -- an EXACT-language hybrid DFA in front, or a frameless VM program, which cannot backtrack at all -- via a new Job.vm_frameless field published beside emit_vm's own has_push derivation. No new stamp, no declaration and no layout change: the bump moves a STAMP VALUE (<PREFIX>_REQ_WHY \"one-attempt\" -> \"emitted\") and the emitted PROGRAM TEXT it names, on 176 of 6,634 measured artifact-configs (256 bench + 6,378 corpus over 3,189 patterns x --features all/+--engine=vm), every one VM_FRAMELESS 0 / VM_PREFILTER \"none\" / VM_START anchored-or-gstart, gaining back either the 5-line byte check or the 16-line run check plus #include <string.h> -- including 41 on the AUTO route (backreference and linked-call VM artifacts, which decline the hybrid outright and so have the K64 hazard too). This is the SECOND bump in this list (after [K50]'s 23->24) whose change moves an ANSWER, and only in the direction of REPAIR: a give-up becoming a NOMATCH within the same step budget, never the reverse. -fno-req-byte still removes the whole mechanism on both routes), and by [K65]'s WHOLE-SET PRE-CHECK (33->34 -- on a VM artifact with no DFA scan in front (RX_VM_PREFILTER \"none\") an emitted necessary-byte pre-check no longer rests on the one member the pick chose: after the byte check or the run check, a 6-line block memchr's every remaining member of the necessary set (a static const rq_set[] array and a loop), any absent one answering NOMATCH, so a hostile subject's NOMATCH-vs-give-up no longer follows a SPEED choice (K65). No new stamp, no stamp value, no declaration and no layout change; MEASURED on 452 of 6,642 census artifact-configs (30 bench + 422 corpus), every one a pure 6-line insertion and none a DFA artifact or a hybrid. The THIRD bump in this list whose change moves an ANSWER, again only in the direction of REPAIR: a give-up becoming a NOMATCH, never the reverse. -fno-req-byte still removes the whole mechanism), and by [K66]'s WHOLE-RUN COMPARE (34->35 -- on the same no-DFA-scan VM route, a necessary run longer than the 8-byte window RX_REQ_RUN names is ALSO compared whole, by a second scan loop of the window's own shape, so the no-match proof no longer rests on the prior's window pick (K66); [K65]'s rq_set block drops the whole run's bytes. No new stamp, no stamp value, no declaration and no layout change; MEASURED on 12 of 6,642 census artifact-configs (2 bench + 10 corpus), each +13/-6 lines. The FOURTH bump in this list whose change moves an ANSWER, again only in the direction of REPAIR), and by [OPT-LITSCAN] S1's RUN-PINNED PREFILTER ROWS AND G1's WIDENING (35->36 -- two new RX_DFA_PREFILTER values, 'run-pinned'/'run-pinned-bounded', whose offset-skip block compares a pinned necessary run as one constant-length memcmp, and a run pre-check the selected prefilter's test dominates is not emitted; new axis bit 32, -fno-run-prefilter; no answer moves), and by [OPT-LITSCAN] S1 step 6's RUN PRE-CHECK AS A CALL OF THE ONE SEARCH BLOCK (36->37 -- the run pre-check's scan loop, and [K66]'s whole-run loop where one is emitted, each become a file-scope static inline <prefix>_reqrun / <prefix>_reqrun_whole written by the offset-skip block's own emitter and one call line at the search entry; the empty-window line goes, its job done by the block's loop guard. No stamp, stamp value, declaration or layout moves, and no answer moves), and by [OPT-REQRUN-ENC]'s RUN-PATH ENCODING DECLINE (37->38 -- \`rn_scan_index\`'s \`!bytekey\` branch, which chose the run's LEFTMOST member under every encoding the byte-frequency prior is not keyed to, now returns the RIGHTMOST member instead, matching \`rb_pick\`'s own \`!bytekey\` fallback (docs/dev/optloop/reqrunenc_census.md, pcrec-bench's O-60 finding): a \`-e utf8\` run's leftmost byte is a UTF-8 lead byte whenever the run opens mid-character, shared by every character in its script block, so a \`memchr\` scanning for it stopped on nearly every byte of a non-Latin subject instead of the rare one the literal needs. No new stamp, no new declaration and no layout change: the bump moves the emitted \`memchr\`/\`memcmp\` target byte and the \`<PREFIX>_REQ_RUN\` stamp's \`@offset\` VALUE on movers, measured at 236 of 1,167 bench and 763 of 10,818 corpus artifact-configs under \`-e utf8\` (every artifact whose run's leftmost member is not already its rightmost). NO ANSWER MOVES: every byte of every run is a byte every match must contain regardless of which member is scanned, so the choice can only move a speed. \`byte\`-encoding artifacts are untouched by construction (\`!bytekey\` gates the whole change), which is what makes the \`-e utf8\` identity gates a free control), and by [K68]'s FLAGS-MASK FIX (38->39 -- \`rx_info.flags\`'s \`strategy_denials\` mask (src/gen/emit_dfa.c) gains the three [OPTLOOP.1] batch-1 whole-window pre-check bits (\`PCREC_NO_VM_ANCHOR_BOUND\`/\`PCREC_NO_END_WINDOW\`/\`PCREC_NO_REQ_BYTE\`), shipped OUTSIDE it since that batch: unmasked, each moved five bytes of \`rx_info.flags\` on EVERY artifact including ones it cannot act on -- the identical defect the \`-fno-prefilter-collapse\` comment measured on bit 19, found by pcrec-bench re-pinning I-111 (known_issues.md K68). No struct offset moves, no rx_info member is added or changed, no emitted PROGRAM byte moves and NO ANSWER MOVES on any artifact: the mask states a REFLECTION-SURFACE property, not a behavioural one, and all three bits are ANSWER-IDENTITY-PRESERVING already. Verified live: router-prefix-order (\`/user|/users\`) reads \`.flags = 2\` under default and under each of the three deny flags, where it read 1073741826 / 536870914 / 268435458 before this fix), and by [FINDINGS] B1's FINDINGS STAMP AND DATA TIER (39->40 -- every artifact of both engines gains ONE stamp line, <PREFIX>_FINDINGS (which findings each query the compile asked was answered from: 'byte-rate=<bundle>:<digest>', 'byte-rate=none', or empty), written beside the rx_info definition, and ONE APPENDED rx_info member, findings, with its initializer; the byte-frequency prior is DATA (src/findings/default.rxt) that normalizes to the old table exactly, so no other -e byte byte moves (measured zero movers under the named-lines gate); and the offset-k selection's formerly ungated rate read takes the gate the data declares, so under -e utf8 it ranks offset sets by cardinality -- the named per-artifact manifest tests/findings/manifests/b1_utf8_movers.txt; no answer and no give-up moves), and by [OPT-LITSCAN] S2a's VM LITERAL RUN AS ONE EXACT COMPARE (40->41 -- on a VM program, a run of two or more consecutive one-byte literals on one concatenation spine (pcrec_lit_run) is ONE P4 compare, 'if (scan_position + L <= subject_length && !memcmp(subject + scan_position, \"...\", L))', one label instead of L, and an alternation island's single-child trie chain is one such compare at its node's depth; every VM artifact gains a <PREFIX>_VM_LIT_RUNS activity-count line whatever its value and the artifact gains #include <string.h> where nothing else in it needed one; the new deny axis -fno-lit-run (bit 33, masked out of rx_info.flags) restores the abi-40 program byte for byte; the island's size estimate is unchanged and <PREFIX>_VM_PROGRAM_BYTES moves with the program, the node and step budgets charge exactly what the per-byte chain did, and the --emit-ir listing gains the 'compare' op; no answer and no give-up moves), and by [K69]'s LEAST CALL-NULLABILITY FIXPOINT (41->42 -- a call's nullability (u.call.nonnullable) is now minw != 0, published by src/opt/callgraph.c before the E1 seal, where the emitter used to iterate its own GREATEST fixpoint; a quantifier over a callee whose cycle escapes only through the call ((a|(?1))*, language of group 1 {a}) loses the empty-iteration guard it never needed -- one slot, its RX_SET and its compare -- so RX_NSLOTS, the slot legend, RX_VM_PROGRAM_BYTES, RX_FAST_TRAIL and rx_info.subject_ceiling move on exactly those artifacts; no stamp, declaration or struct member is added, and no answer and no give-up moves), and by [OPT-LITSCAN] F5's TWO-BYTE-RUN FLOOR (42->43 -- D127: pcrec_lit_run's own floor moves from two consecutive one-byte literals to three, because the [B108] L-sweep measured a two-byte compare as the smallest gain on a matching subject (0.929x) and a real per-call regression on a failing one (F4's asr-lb-fixed, +30%), so a declined two-byte pair now falls through vm_cat's ordinary per-element path -- the pre-S2a per-byte chain -- instead of S2a's one-compare form; the movers are exactly the VM (or VM-hybrid) artifacts whose ONLY lit-run sites were two-byte runs, which lose that compare's bytes and RX_VM_LIT_RUNS' count for that site, RX_VM_PROGRAM_BYTES moving with them on every mover; the island's single-child trie chain is a different mechanism and keeps its own floor; no struct offset moves, no rx_info member is added or changed, -fno-lit-run is unchanged (the floor is not a flag), and no answer and no give-up moves: the byte chain accepts exactly the bytes the compare accepted, and the step/work/node budgets charge what it charged), and by module ucp's MODULE-NAME STAMP (44->45 -- adding module ucp joins its name to --features all's PCREC_FEATURE_MODULES stamp, the SAME emitted-scaffolding shape [VAR]'s own ,vars addition rode at abi 31->32 (d755a9445): +4 bytes on every artifact compiled with --features all (the string ,ucp), 0 on any other flag combination; no struct offset moves, no rx_info member is added or changed, and no answer moves anywhere), and by [UCP] U2's CONTEXT NODE (45->46 -- a lookaround whose body is a set of single byte-expressible characters lowers to the node \\b/\\B build, so such a pattern moves VM -> DFA and a capture-bearing VM program tests it as one byte read; UCP \\b/\\B under -e byte compile where they were refused; the --harness=no-ctx-node bit is masked out of rx_info.flags; no struct offset moves, no rx_info member is added or changed, and no answer moves), and by [K73]'s OFFSET-0 START RULE (46->47 -- under an encoding that restricts where a match may begin (utf8), a NULLABLE pattern's artifact gains one line per caller-facing entry: the unanchored DFA scan body (entry and the VM hybrid's internal prefilter) seeks search_from past leading continuation bytes at offset 0, ENG_ATTEMPT's start loop skips offset 0, the VM seeks its first attempt_position, and the anchored match-here bodies answer -1 there; the unwrapped-form DFA <prefix>_match also gains the K50 caller-startpos guard it had never carried. No byte artifact moves beyond this number; no struct offset moves; answers move only on subjects that begin with a continuation byte, to libpcre2 PCRE2_MATCH_INVALID_UTF's), and by [CLS-TREE] S4's WIDE-CLASS KIT + [OPT-CLSPACK]'s SHARED ATOM TABLE (47->48, ONE event -- a VM program tests a class of more than one member some member of which encodes deeper than one unit as one <prefix>_decode plus a <prefix>_wcls<N> class-matcher function the --tune class table selects, where it was the byte alternation; a new static inline decode entry, which the utf8 caseless span compare now calls instead of its private copy; a <PREFIX>_VM_CLS_KIT stamp line on every VM artifact; K55 and the other code-cap refusals of wide classes under --engine=vm compile; a VM artifact with 11 or more table-read byte classes (at most 64 atoms) reads one shared <prefix>_class_atoms table where it read per-site bitmaps, the table selected AFTER the entry rung so the program length the knee compares is unchanged; a <PREFIX>_VM_CLS_ATOMS stamp line on every VM artifact and <PREFIX>_VM_PROGRAM_BYTES reporting the compared length; the -fno-cls-kit and -fno-cls-pack bits are masked out of rx_info.flags; no struct offset moves, no rx_info member is added or changed, and no answer moves), and by [OPT-HYB-RESEED]'s ADAPTIVE RETRY (48->49 -- a VM hybrid whose prefilter over-approximates (a lookaround or a cut erased, or the count collapse) re-seeds from the prefilter or steps, chosen per call from the measured gaps, and every hybrid stamps <PREFIX>_VM_RESEED naming the row; the -fno-hyb-reseed bit is masked out of rx_info.flags; no struct offset moves, no rx_info member is added or changed, and no answer moves), and by [UTF-VALID]'s SUBJECT CHECK AND START ALIGNMENT (49->50, ONE event -- every artifact gains #define PCREC_ERR_UTF (-9) in the shared ABI block, a <PREFIX>_UTF_CHECK stamp line, the exported <prefix>_valid_upto entry with its declaration and the .c-only <prefix>_VALID_LB macro; a utf8 var-bearing artifact re-spells <prefix>_var_valid on it; -futf-check adds one precheck line per caller-position site and -fstartpos-guard=align replaces the K50 refusal with a skip, both under -e utf8 only; the two new bits are contract bits kept in rx_info.flags except under byte; no struct offset moves, no rx_info member is added, and no default artifact's answer moves), and by [CLS-TREE] S2's BYTE TIER (50->51, at --tune=-2/-1 a scattered VM byte class is tested by its kit matcher <prefix>_class_kit<N> where it read a 32-byte bitmap, and a wide class that is one interval of code points <= U+00FF is one range compare at every position where it read a B1 table; <PREFIX>_VM_CLS_KIT counts the byte matchers too; the default byte-class forms are unchanged; no struct offset moves, no rx_info member is added or changed, and no answer moves), and by [CLS-TREE] S2's SCAN-EDGE KIT BODY (51->52 -- at --tune=-2/-1 a DFA scan edge whose class is on the byte-kit row tests its run with a file-scope <prefix>_<machine>_scankit<N> kit matcher instead of its 256-byte table, and <PREFIX>_DFA_SCAN_EDGE gains the value \"kit\"; -fno-cls-kit denies it; no struct offset moves, no rx_info member is added or changed, and no answer moves), and by [CLS-TREE] S2's review fixes (52->53 -- a DFA scan edge's run test is the class-form table's answer at the scan site, spelled by the VM's own emitters: a range edge not starting at 0 reads (unsigned)(b - lo) <= span u where it read (unsigned char)(b - lo) <= span, a VM range from 0 reads b <= hi, at --tune=-2/-1 a scan edge's fold pair is the fold compare and <PREFIX>_DFA_SCAN_EDGE gains \"fold\", and the byte kit is taken only where smaller; no struct offset moves, no rx_info member is added or changed, and no answer moves), and by lane k7980's K79+K80 (53->54 -- the shared block's guard carries the abi as its value and #errors on a different one, and every artifact is emitted under a two-byte prefix placeholder rendered to the caller's -p on the finished text, so no size-predicated selection reads the prefix and <PREFIX>_VM_PROGRAM_BYTES is the canonical length; no struct offset moves, no rx_info member is added or changed, and no answer moves), and by lane k78's K78 (54->55 -- a DFA artifact that promises dead groups writes their PCREC_UNSET fill on each SUCCESS path beside caps[0] instead of at the search entry, so a no-match leaves caps untouched; only artifacts with <PREFIX>_NCAPS >= 2 on the DFA engine move, no struct offset moves, no rx_info member is added or changed, and no successful answer moves), and by lane rsform's [OPT-HYB-RESEED-FORM] A1 (55->56 -- <PREFIX>_VM_RESEED gains the value \"anchored\": a start-anchored hybrid whose retry was adaptive takes today's fixed retry instead, so its unreachable adaptive tail and its two locals are no longer emitted; only those artifacts move, no struct offset moves, no rx_info member is added or changed, and no answer moves), and by lane vedge's [OPT-VEDGE] (56->57 -- the view-tolerant scan edge: a counted chain whose members carry only a \\z END view, on the forward and anchored machines, and a chain whose head is another state's view target, trimmed one link, now take the scan edge; only artifacts whose RX_DFA_SCAN_EDGE or edge set moves change, no struct offset moves, no rx_info member is added or changed, and no answer moves), and by [OPT-LITSCAN] S4 C1's run compare (57->58 -- an exact literal-run compare of length 3, 5-7 or 9-15 becomes two overlapping word compares through static inline <prefix>_w<W> memcpy loads, --harness=no-run-overlap restores the memcmp, and every artifact gains the <PREFIX>_RUN_WORDS stamp line; no struct offset moves and no answer moves), and by [OPT-LITSCAN] S4 C3's caseless necessary run (58->59 -- a necessary-run position may be a two-member cube, runs are ranked by information, an alternation's common head/tail is the cube hull, the run pre-check compares a masked run through the run compare's words/bytes rows and scans a two-member position as two memchr streams, <PREFIX>_REQ_RUN gains a /mask suffix on a masked run, and -fno-req-run-fold (bit 44) restores the exact-only analysis; only artifacts whose req_run is masked move, no struct offset moves and no answer moves), and by [K82]'s rarer guard and PICK NONE answer (59->60 -- the pre-check admission is a first-match row table whose set-leads row tests a necessary-set byte rarer than the run's scan member before the run, -fno-req-set-lead (bit 45) its deny, and PICK's NONE answer is the argmin of the uniform mass, ties to the rightmost, so a NONE run scans an exact position before a pair; no struct offset moves and no answer moves), and by [K82]'s handoff (60->61 -- the req-use table's handoff row keeps the run pre-check's first window hit c and starts the body's scan at max(startpos, c - K), K the window's maximum byte offset from the attempt start (the req_run_maxoff fact), rounded up to a character start under utf8; every artifact gains <PREFIX>_REQ_HANDOFF (K or \"none\"), -fno-req-handoff (bit 46) its deny; no struct offset moves and no answer moves), and by [START-SET] stage 2 (61->62: THE VM HAT -- a prefilter-less unanchored VM artifact whose start set S is necessary seeks the next byte of S before its first attempt and after each failed one; every artifact gains <PREFIX>_VM_START_SCAN (\"first-class\" or \"none\"), -fno-start-set (bit 47) its deny; no struct offset moves and no answer moves, a give-up may become the answer), and by [MEMFN] R4a′ (62->63: THE KIT'S TWO STAMPS -- every artifact of both engines gains <PREFIX>_MEMFN_FORMS (\"none\" until the first SIMD-on form) and <PREFIX>_MEMFN_LIBC (the source-level inventory of C library calls, or \"none\") directly after <PREFIX>_RUN_WORDS, rendered before the emitted-size measurement; no struct offset moves, no program text moves and no answer moves, and by [START-SET] stage 3 (63->64: THE DFA HAT -- a seeded DFA scan's start-state skip tests the start set S instead of the escape set E where S is a proper subset of E, as first-memchr-bounded/first-class-bounded, re-seeding the state where the skip moved; -fno-start-set its deny; no struct offset moves and no answer moves), and by [FLAGBITS] (64->65: rx_info.flags' strategy mask is DERIVED from src/core/axes.def -- -fno-size-term and -fno-scan-edge, the two strategy deny bits the hand-kept list never had, no longer move the emitted .flags literal; only artifacts built with one of those two denials change, by that literal; K92), and by [ART-POSS-ARMS]'s possessify arms (65->66: a <PREFIX>_VM_POSS_ARMS stamp line on EVERY VM artifact, and on an arm mover the possessified loop's emitted body, VM_STRATS and the frame/trail values; docs/design/poss_arms.md §9), and by [MEMFN] R4h's layout normalization (66->67: the five in-loop ADVANCE sites -- the DFA stay skips, the scan-edge loops, the VM span scan -- rewritten to the kit's ADVANCE text: parenthesized more/member, an always-braced multi-line body, a ULL cap; no stamp, no struct offset, no object byte moves), and by [NULLABLE-ANCH]'s empty_admits fact (67->68: the nullability prefilter decline lifts where every empty path crosses a non-multiline start AND end anchor, so on a mover ENGINE_SEL reads selected and the hybrid prefilter is emitted; no stamp is added, no struct offset moves and no answer moves; tuning.md §2.17), and by [DEC-VAR-ATTRIB]+[DEC-COLLAPSE-WASTE] (68->69: a \${...} pattern's ENGINE_SEL reads selected, never declined-nullable-default; a collapse rung is not offered where the collapse cannot help, so VM_PREFILTER_WHY's size-cap figure is the exact artifact's on those compiles; no stamp is added, no struct offset moves and no answer moves; match_api.md §6, tuning.md §2.17), and by [MEMFN] R4e′.0b's routing (69 -> 70: every offset-skip/pre-check function's loop moves under the helper <fn>__body and the function becomes one call to it; no stamp, no struct offset and no answer moves; integration.md §R4.9.2.6), and by [MEMFN] RQ-3 (70->71: every artifact gains one stamp line, <PREFIX>_SIMD_GUARDED_BYTES, 0 on every artifact since no SIMD form exists; no other byte moves, no struct offset moves and no answer moves; match_api.md §6, §6.3), and by [MEMFN] R-12's VMLAZY normalization (71 -> 72: the VM cursor rung's lazy rmin prefix is spelled as a span scan capped at rmin iterations plus the rung's reach test; VM_PROGRAM_BYTES moves with it; no stamp is added, no struct offset moves and no answer moves; r12scope_report.md §1.5), and by [OPT-REVEND] L2's rev-end walk (72->73: an end-pinned DFA body's search is the reverse-from-end walk, <PREFIX>_DFA_SCAN gains "rev-end", <PREFIX>_DFA_START "attempt-start" and <PREFIX>_DFA_MATCH "nomatch", <PREFIX>_REQ_WHY "dominated", and an exact VM hybrid's inlined prefilter walks too; no struct offset moves and no answer moves; match_api.md §6.3), and by [START-LANDING]'s two RECOVER rows (73->74: <PREFIX>_DFA_START gains "end-minus-width" and "landing", whose artifacts carry no reverse machine; the landing's record in the NEXT block, and its first-character guard where a first byte is above the one-byte repertoire; one success-site emitter; no struct offset moves and no answer moves; match_api.md §6.3), and by [REQ-HANDOFF-L1]'s generalized K82 handoff (74->75: the handoff's landmark is the run window OR the one necessary byte, so a byte-landmark artifact keeps the gate's position and starts its scan at c - K; the forward scan's new NEXT row <PREFIX>_DFA_PREFILTER \"handoff\" re-enters the same gate at each restart from the entry's kept hit, landmark_position; no struct offset moves and no answer moves; match_api.md §6.3), and by [LOSS-REVIEW] candidate 1 (75->76: <prefix>_span_match, <prefix>_span_match_caseless and <prefix>_back_step become static inline helpers emitted ahead of the VM body, declared nowhere and no longer exported; no struct offset moves and no answer moves; match_api.md §3), and by [COMPOUND] B4 (76->77: <PREFIX>_COMPOUND on every artifact, and a split-admitted pattern emits a compound -- P's prologue and rx_info, two static parts and a controller in place of its engine and entries; the .h and exported symbols unchanged; no struct offset moves and no answer moves; match_api.md §6.3), and by D164 B3's match-end mark on rev-end (77->78: the rev-end walk of a $/\Z artifact in its form row -- one-seed, tagged, two-seed -- the tagged machines' u8 distance-set accept cells and the FINISH row prio-const; no struct offset moves and no answer moves; match_api.md §6.3), and by [WINDOW-E1]'s knowledge-stamp union (78->79: <PREFIX>_FINDINGS and rx_info.findings list a query ANY attempt of the compile, or any compound part, consulted, rendered after mf_art_end; only the stamps of compiles whose consulting attempt was discarded move; no struct offset moves and no answer moves; findings.md §5, match_api.md §6.3.10), and by [ENTRY-TABLE] E1's part-layout controls (79->80: the stamp vocabulary gains <PREFIX>_PART_LAYOUT and <PREFIX>_PART_LAYOUT_WHY, written only where a caller sets a part-layout control; no default artifact moves beyond the digits, no struct offset moves and no answer moves; tuning.md §2.51-§2.53, match_api.md §6.3.11; 80->81: [DD-11.5] (?m)^/(?m)$ are A_CTX rows of one truth table, so a DFA machine with a (?m) anchor before another context set lists its sets in NFA order and its atoms renumber, answer-identically; no stamp, no struct offset and no answer moves; ctx_span.md §4.5; 81->82: [MEASURE-SET] M0's <PREFIX>_MEASURES stamp and its rx_info.measures member appended after findings, on EVERY artifact, plus K112's two VM role strings in the --emit-ir listing; the stamp is the empty string until a reader consults a set, and no answer moves; measures.md §4, match_api.md §6.3.12; 82->83: [FINDALL-NEXT] I1's find-all iterator, <prefix>_next over rx_iter, on EVERY artifact: rx_iter, rx_nextfn, its setters and PCREC_ERR_ITER in the shared block, rx_info.next appended, the <PREFIX>_ITER_RETRY stamp, <prefix>_search's body split into <prefix>__find, and the residual entries' static twins; match_api.md §3.8; 83->84: [FINDALL-NEXT] I4's <prefix>_next_n over the one inlined body <p>__one, on EVERY artifact: rx_nextnfn, rx_foreach and RX_FOREACH in the shared block, rx_info.next_n appended; match_api.md §3.8.1-§3.8.2; 84->86 (85 is the kit S3 branch's): [EMIT-BIDI]'s one C-text escaper, echoed user text and the emitters' comment prose are pure ASCII; match_api.md §6¶17; 86->87: [SCANEDGE-SET] a scan edge advances on a byte-class SET, so a run split into several classes collapses too, and a one-class edge's comment text is unchanged; tuning.md §2.18; 87->88: [INLINE-C] stage 0, the shared block's rx_matchfn comment says a call site propagates PCREC_ERR_INTERNAL; 88->89: [INLINE-C] stage 1b, module callouts gains its call site; 89->90: [INLINE-C] stage 2, module code-c, embedded C in a tagged (?C string); 90->91: [REQRUN-VM], the required-run handoff reaches the VM attempt loop and the VM hybrid's prefilter re-entry; tuning.md §2.41¶8a-¶9a; 91->92: [MEMFN] D172 S3, the cover LOCATE row routed by default, its search the memfn kit's window family (E-find, D-hors) and <PREFIX>_DFA_SCAN \"cover\"; every other artifact moves only the number; match_api.md §6.3.4; 92->93: [K134], the VM trail compaction at checkpoints on loops and returns, limits.md §4; 93->94: [MEMFN] R-30, a pre-check's run window implied by its whole run is no longer asked, the whole run's compare led by the window's bytes; every other artifact moves only the number; 94->95: [LANDWALK] stage 1, the landmark-walk LOCATE row and its delegated hit site LMHIT, <PREFIX>_DFA_SCAN \"landmark-walk\"; every other artifact moves only the number; 95->96: [VLOOKBEHIND] stage 1 and K137, bounded variable-width lookbehind (RX_SLOT_LB_LO<j> slots, the <p>_lb_count local, the <p>_fwd_step seam entry) and the utf8 retry advance's [K49] comment through the comment gate; artifacts that compiled before move only the number; 96->97: [RUN-POS-SET] stage 1, the UTF-8 lowering hands its boxes to the alternation owner (sibling merge) and drops the A_CAT(A_EMPTY, alt) seal; utf8 artifacts with a multi-box wide class move, every other artifact moves only the number; 97->98: [XARCH-DEV] U2+U3, the art's CPU target stated across the seam: every artifact gains <PREFIX>_TARGETS, a SIMD target's artifact the kit's family guard and region and loses its CPU #if arms; tuning.md §2.6; 98->99: [FEAT-FAMILIES] module match-start-reset split from assertions, its name joins PCREC_FEATURE_MODULES under --features all and any list naming it; no struct offset moves, no rx_info member is added or changed, and no answer moves; 99->100: [PFFIX] a DFA machine in which no state accepts is the empty engine on both routes, so the VM hybrid's prefilter for a never-matching pattern (ab\\Gcd under -fprefilter) is one return 0 instead of a loop that never writes its window; no answer moves; 100->103: [FIND-MINW] every search entry whose matches need at least two bytes answers NOMATCH where fewer remain, and the DFA scan's start-state skip and the VM attempt loop stop there; no answer moves; 103->104: [MEMFN] R-38 K38-2, the necessary run stated uncut in set form and its pre-check run part derived by the kit: one run part (<p>_reqrun_whole gone), RX_REQ_RUN the whole run with the searching site's @, K and the run pin over the whole run; tuning.md §2.28/§2.29/§2.41; 104->105: [REQ-PAST-LAST] the VM attempt loop with an unbounded whole-run K keeps its pre-check hit, starts at search_from and re-asks past it, a miss answering NOMATCH, RX_REQ_HANDOFF \"unbounded\"; tuning.md §2.41¶8c; 105->106: [RUN-POS-SET] stage 3 + memfn R-38 Part D/R-41, a run position any informative byte set (<=128 members), wide positions verified, a run with no findable position declined (RX_REQ_WHY \"untestable\"), an unbounded K stated as MF_HEAD_MAX_UNBOUNDED; 106->107: [RUN-POS-SET] stage 2a rule (1) on, an equal-width alternation of exact branches contributes its per-position union to the run; 107->108: [COVER-CAP] stage 1, the cover reads its exact stretch off the anchored machine with no cap of its own, up to the kit window's 32 positions; 108->109: [COVER-CAP] stage 2 combined branch, the memfn kit's window statement counted in host storage and its bounds raised to 4095 positions, every artifact otherwise byte-identical; 109->110 (U2 landed first; the kit's 111 re-pinned to 110): R-47 U2, the memfn kit's window search tests a one-class stretch by a call of an always_inline selector at every layer, deny --memfn=no-span-vector; 110->111 (U3 lands next; the kit's 112 re-pinned to 111): R-47 U3, at a target admitting the 32-byte level that selector calls its bracketed w32 level block, MEMFN_FORMS span-vector@w32; 111->112 (L3 lands after U3; its lane's 110 re-pinned to 112): [REQ-LOOKAROUND] span_arms L3, a required run may begin inside a lookbehind: the signed landmark move with its end clamp, the re-ask's per-sign stale test and the K < 0 comments; 112->113: [K175] an .rxt target makes the compound choice --pattern makes, so a target such as ^ab|c$ ships the split compound where it shipped the plain artifact; 116->117: [FLIP-LOSSES] unit 4, the pre-check's presence entries state their landmark context and the kit's run comment takes its context-check (PC1) form; 119->120: K249, the pre-check stays where the search looks for another byte: the landmark walk tests one byte, the character walk keeps the pre-check and starts at its hit; 122->123: K290, a gstart attempt loop answers 0 for a start past the end; 123->124: R-72, the landmark walk's byte loop rotated behind a file-scope macro; 124->125: one writer unit C, the search that tries one start at a time is written as plain code, a list of words as jumps by a table of label addresses)"
    elif [ "$fb_fields" -ne 1 ]; then
        bad "[DD-14.FB]: rx_info's four sizing fields are missing, or a DFA artifact does not read them all as 0"
    else
        ok "[DD-14.FB] (§10.4): rx_info carries the four sizing fields with abi $ABI_EXPECT on both engines, reading 0 on the DFA artifact — the FFI/dlopen consumer's route to the same facts the macros carry"
    fi
else
    bad "[DD-14.FB]: pcrec failed to compile the VM and DFA fixtures for the caller-buffer surface checks"
fi

# ===========================================================================
# [DD-13b.W1.2] rx_info.name — F9: THE FIELD'S VALUE, OVER THE CORPUS
# ===========================================================================
#
# Frank ruled at format_design.md §6.3 that NO ARTIFACT EVER CARRIES A NULL
# NAME, and w1_impl.md's own F9 is the observation that nothing would have
# checked it: the identity gates compare artifacts from a corpus with no
# composed file, so they are equally happy with a field that is always NULL
# and a field that is always right.
#
# THE RULE HAS TWO HALVES AND ONLY ONE OF THEM IS INTERESTING ON THIS
# CORPUS. Every corpus pattern is compiled with no name, so its artifact
# must stamp its own PREFIX — which makes the sweep below a check that the
# FALLBACK is live everywhere rather than a check that a supplied name is
# carried. The other half (a supplied name reaching the artifact) is
# checked where a name can come from at all: `tests/rxtsource/`, on the
# three-config fixture, against the `target` line that named it.
#
# THE PREFIX IS VARIED, and that is the arm that would catch the likeliest
# wrong implementation. With `rx` everywhere, an emitter that stamped the
# literal string "rx" instead of `opt->prefix` would be indistinguishable
# from a correct one on every artifact in the tree — the same blindness
# `run_ir_listing.sh` records for its own non-default-prefix case.
#
# THE POPULATION IS BOUNDED AND SAID SO. It is every distinct `pattern`
# line under `tests/base/`, which is a compile-only sweep (no gcc) and the
# largest one this section can afford beside everything else it does. The
# count is FLOORED, because a sweep that quietly found nothing would pass.
w12_names_checked=0
w12_names_bad=""
while IFS= read -r w12_pat; do
    w12_out="$("$TIMEOUT_BIN" 20 "$PCREC" -p rx -o - --pattern "$w12_pat" 2>/dev/null)" || continue
    w12_name="$(printf '%s' "$w12_out" | grep -m1 '^    \.name = ' || true)"
    if [ "$w12_name" != '    .name = "rx",' ]; then
        w12_names_bad="$w12_names_bad
  '$w12_pat' -> ${w12_name:-<no .name line at all>}"
    fi
    w12_names_checked=$((w12_names_checked + 1))
done < <(grep -h '^pattern ' "$ROOT_DIR"/tests/base/*.rxt | sed 's/^pattern //' | LC_ALL=C sort -u)

if [ -n "$w12_names_bad" ]; then
    bad "[DD-13b.W1.2] F9: rx_info.name is not the artifact's own prefix on $(printf '%s' "$w12_names_bad" | grep -c .) of $w12_names_checked tests/base patterns — Frank's format_design.md §6.3 rule is that NO artifact carries a NULL name, and a build that supplies none stamps its <prefix>:$w12_names_bad"
elif [ "$w12_names_checked" -lt 300 ]; then
    bad "[DD-13b.W1.2] F9: only $w12_names_checked tests/base patterns compiled (floor 300, measured 381) — the sweep lost its population, which is the one way this check passes while asserting nothing"
else
    ok "[DD-13b.W1.2] F9: rx_info.name == the artifact's own prefix on all $w12_names_checked distinct tests/base patterns (the NULL-name rule's fallback half)"
fi

# THE PREFIX ARM. One pattern, four prefixes of different lengths and
# shapes -- `run_codegen_tests.sh`'s own [M4.4/D44/A-2] fixture set, reused
# rather than re-invented -- each of which must stamp ITSELF.
w12_px_bad=""
for w12_px in rx r myprefix a_very_long_prefix_name; do
    w12_got="$("$TIMEOUT_BIN" 20 "$PCREC" -p "$w12_px" -o - --pattern 'a(b|c)+d' 2>/dev/null \
               | grep -m1 '^    \.name = ' || true)"
    [ "$w12_got" = "    .name = \"$w12_px\"," ] || \
        w12_px_bad="$w12_px_bad  -p $w12_px -> ${w12_got:-<none>}"
done
if [ -n "$w12_px_bad" ]; then
    bad "[DD-13b.W1.2] F9: rx_info.name does not follow --prefix:$w12_px_bad — an emitter stamping the literal \"rx\" would be indistinguishable from a correct one on the default-prefix sweep above"
else
    ok "[DD-13b.W1.2] F9: rx_info.name follows -p on four prefixes of different length and shape (rx / r / myprefix / a_very_long_prefix_name)"
fi

# `nentries` == `nnames` on every artifact pcrec emits today, and BOTH must
# be present. The equality is the honest state of an uncomposed artifact
# (docs/spec/match_api.md §6¶3) and the composer is what will separate them;
# what this pins is that the field EXISTS and is not, say, hard-wired to 0
# while `nnames` reports a real count -- which is the shape a caller
# switching to `nentries` would silently lose every row to.
w12_ne_bad=""
for w12_pair in "(?<g>a)(?<h>b):2" "a(b)c:0" "(?<z>x)|(?<a>y):2"; do
    w12_p="${w12_pair%:*}"; w12_want="${w12_pair##*:}"
    w12_art="$("$TIMEOUT_BIN" 20 "$PCREC" -p rx --features named-groups -o - --pattern "$w12_p" 2>/dev/null)" || {
        w12_ne_bad="$w12_ne_bad  '$w12_p' did not compile"; continue; }
    w12_nn="$(printf '%s' "$w12_art" | grep -m1 '^    \.nnames = ' | tr -dc '0-9')"
    w12_ne="$(printf '%s' "$w12_art" | grep -m1 '^    \.nentries = ' | tr -dc '0-9')"
    if [ -z "$w12_ne" ]; then
        w12_ne_bad="$w12_ne_bad  '$w12_p' emits no .nentries line at all"
    elif [ "$w12_nn" != "$w12_want" ] || [ "$w12_ne" != "$w12_want" ]; then
        w12_ne_bad="$w12_ne_bad  '$w12_p' nnames=$w12_nn nentries=$w12_ne want $w12_want each"
    fi
done
if [ -n "$w12_ne_bad" ]; then
    bad "[DD-13b.W1.2]: rx_info.nentries is wrong or absent:$w12_ne_bad"
else
    ok "[DD-13b.W1.2]: rx_info.nentries is emitted and equals nnames on every artifact pcrec emits today (0 and 2 named groups; the composer is what will separate them -- match_api.md section 6, §6¶3)"
fi

# ===========================================================================
# [K35] THE LOCALE GUARD IS STRUCTURAL: no `sort`, `uniq` or `comm` in a shell
#       script under tests/ or scripts/ may run under the ambient locale
# ===========================================================================
#
# WHY A CHECK AND NOT A CONVENTION. Two different wrong answers, both silent:
#   * `sort -u` under a collation that ignores punctuation (measured
#     2026-08-25: 1,784 patterns ambient against 2,758 under LC_ALL=C) drops
#     the structured half of every colliding pair. A newer glibc (2.43, the
#     Linux dev box 2026-12-23) collides none, so this half is per-box.
#   * `comm` and `uniq` read their input's order: a `comm` run under en_US over
#     files that `LC_ALL=C sort` wrote reports differences that are not there
#     (GNU comm, 2026-12-23: 6,227 lines of a 3,161-line difference).
# The hazard was written down once (tests/cli/run_cli_tests.sh) and recurred
# five more times, then again in `comm` sites a `sort`-only sweep did not read.
# So: every `sort`, `uniq` and `comm` used as a COMMAND WORD in a shell script
# under tests/, scripts/ or memfn/tests/ is prefixed `LC_ALL=C` at its own site, or lives in
# a script that exports LC_ALL=C ABOVE it. Anything else is named and fails.
# The sabotage row files (tests/mech/sabotages/) are not read: their strings
# are reach probes over one artifact's text, never a population.
#
# A NOTE ON WHAT THIS CANNOT SEE: it is a TEXTUAL check over shell source. A
# command reached through a variable, a python program that sorts internally,
# or a `join` is invisible to it.
k35_bad=""
k35_scripts=0
k35_sites=0
# A COMMAND WORD: at line start, or after a pipe / `;` / `&&` / `(` / `$(` / a
# backquote (not an escaped one: prose in a message) / `{` / `!` / a case label's `)`, or after `then`, `do`, `else`, `elif`,
# `if`, `while`, `until` or `xargs` (with its options), with any number of leading
# VAR=value env assignments in between. SITES and
# GUARDED sites are counted separately, per line, so a line carrying two
# commands with only one of them guarded is caught. A variable NAMED like a
# command (`uniq = ...` in an embedded python program) is removed first.
# (The words are assembled here so that no line of this check is itself a site.)
k35_w=$(printf '%s|%s|%s' sort uniq comm)
k35_assign='([A-Za-z_][A-Za-z0-9_]*=[^[:space:]]*[[:space:]]+)*'
k35_word='(^|[[:space:];])(then|do|else|elif|if|while|until|xargs([[:space:]]+(-[^[:space:]]*|[0-9]+))*)[[:space:]]'
k35_site_re="(^|[|;&()]|(^|[^\\\\])\`|[{!][[:space:]]|$k35_word)[[:space:]]*$k35_assign($k35_w)\\b"
k35_guard_re="LC_ALL=C[[:space:]]+$k35_assign($k35_w)\\b"
while IFS= read -r k35_f; do
    case "$k35_f" in
        *.sh|*.test) ;;
        *) head -1 "$k35_f" | grep -qE '^#!.*\b(ba)?sh\b' || continue ;;
    esac
    k35_scripts=$((k35_scripts + 1))
    # The script-level export, and its POSITION: an export BELOW the first
    # command guards nothing above it, so the line number is load-bearing.
    k35_exp=$(grep -n '^[[:space:]]*export LC_ALL=C' "$k35_f" | head -1 | cut -d: -f1)
    [ -n "$k35_exp" ] || k35_exp=0
    while IFS= read -r k35_hit; do
        k35_ln="${k35_hit%%:*}"
        k35_txt="${k35_hit#*:}"
        # comment lines are prose, not commands
        case "$(printf '%s' "$k35_txt" | sed 's/^[[:space:]]*//')" in '#'*) continue ;; esac
        k35_txt=$(printf '%s\n' "$k35_txt" | sed -E "s/(^|[^A-Za-z0-9_])($k35_w)[[:space:]]*=/\\1/g")   # no \b: BSD sed has none
        k35_n=$(printf '%s\n' "$k35_txt" | grep -oE "$k35_site_re" | grep -c . || true)
        [ "$k35_n" -gt 0 ] || continue
        k35_sites=$((k35_sites + k35_n))
        if [ "$k35_exp" -gt 0 ] && [ "$k35_exp" -lt "$k35_ln" ]; then continue; fi
        k35_g=$(printf '%s\n' "$k35_txt" | grep -oE "$k35_guard_re" | grep -c . || true)
        [ "$k35_g" -ge "$k35_n" ] && continue
        k35_bad="$k35_bad
    ${k35_f#$ROOT_DIR/}:$k35_ln  ($k35_g of $k35_n guarded)"
    done < <(grep -nE "\\b($k35_w)\\b" "$k35_f")
done < <(find "$ROOT_DIR/tests" "$ROOT_DIR/scripts" "$ROOT_DIR/memfn/tests" -type f -not -path "$ROOT_DIR/tests/mech/sabotages/*" \( -name '*.sh' -o -name '*.test' -o -path "$ROOT_DIR/scripts/*" \) | LC_ALL=C sort)

if [ "$k35_scripts" -lt 300 ] || [ "$k35_sites" -lt 270 ]; then
    bad "[K35] the locale-guard sweep found $k35_scripts shell script(s) and $k35_sites sort/uniq/comm site(s), below its floors of 300 and 270. A population that collapses means the SWEEP broke, not that the tree got clean, and a check that cannot fail must not report a pass"
elif [ -n "$k35_bad" ]; then
    bad "[K35] $(printf '%s' "$k35_bad" | grep -c .) line(s) run sort, uniq or comm under the AMBIENT LOCALE. Prefix each with LC_ALL=C, or export it above them:$k35_bad"
else
    ok "[K35] every sort/uniq/comm command word in the shell scripts of tests/, scripts/ and memfn/tests/ runs under LC_ALL=C ($k35_sites site(s) across $k35_scripts script(s): guarded at the site or by an export above it)"
fi

# ===========================================================================
# [K37] THE BARE-COMPILER-CALL GUARD IS STRUCTURAL: no tests/**/*.sh may
#       invoke the compiler under test without a bound
# ===========================================================================
#
# S159 (docs/dev/known_issues.md K37) is what an unbounded compiler call
# costs: the sabotaged emitter loops forever on `((?1)*a)`, and
# tests/recursion/run_recursion_diff.sh called `build/pcrec` bare, so the
# mech row that should have read one FAILED ARM instead hung the whole
# 180-row matrix for 50 minutes until a human killed it by PID. The fix is
# `tests/lib/gen_timeout.sh`'s `pcrec_run` (every script routes its compiler
# invocations through it, cheap `"$TIMEOUT_BIN"` by default, `scripts/
# watchdog` when the pattern is call-bearing or the caller passes
# `--hostile`), but a convention is only as good as the last script that
# remembered it -- K35's own argument, immediately above, for why this is a
# check and not a comment.
#
# WHAT THIS CANNOT SEE, so nobody reads more into the green than is there:
# a TEXTUAL sweep over shell source, blind to a call reached through an
# unexpected variable, and blind to PYTHON -- registry/compliance_section.py
# and vm/vm_oracle.py both call the compiler via `subprocess.run()` with NO
# `timeout=` at all (recursion/run_lookbehind_call_sweep.py's `pcrec_compile`
# likewise), which is the identical S159-class hazard one level down; see
# docs/dev/known_issues.md K37's own note. It covers the idiom that
# actually recurred: a bash command word.
k37_bad=""
k37_sites=0
k37_scripts=0
k37_guarded=0
k37_allowed=0
declare -A k37_allow_hits
declare -A k37_seen
# The compiler token as a shell WORD -- `build/pcrec`, `$PCREC` or
# `"$PCREC"` -- anywhere it is not clearly punctuation-adjacent. Loose ON
# PURPOSE (the same shape the K37 ruling's own regeneration grep uses,
# docs/dev/known_issues.md K37): it flags more than strict command-position
# would, and everything past that is resolved by the three structural
# exclusions plus the ALLOWLIST below rather than by narrowing the site
# regex until it stops seeing things -- narrowing a check until it is quiet
# is this project's own recorded failure mode (docs/dev/learnings.md §3).
# NOTE ON THE BRACKETED `[$]` SPELLING BELOW, before it looks like noise: a
# literal `\$PCREC` in THIS FILE's own bytes is itself a k37_site_re MATCH --
# the check's regex definitions would otherwise be reported as bare
# invocations of themselves, which is the control-shares-a-source trap from
# the OTHER direction (not "reads its own subject's verdict", but "contains
# its own subject's TEXT"). `[$]PCREC` means the identical thing to a POSIX
# ERE engine (a literal `$` then `PCREC`) without the contiguous byte
# sequence a textual self-scan would catch. Demonstrated: reverting every
# `[$]` below to `\$` makes this check FAIL against ITSELF (9 sites, all in
# this block) -- the validation the K37 CLAUDE.md entry records.
k37_site_re='(^|[^a-zA-Z_/])(build/pc[r]ec|[$]PCREC|"[$]PCREC")'
# Structural, not judgment: a comment is prose, a `PCREC=...` line assigns
# the variable rather than invoking it, and `[ -x/-f "$PCREC" ]` tests for
# the binary's existence.
k37_comment_re='^[^:]*:[0-9]+:[[:space:]]*#'
k37_assign_re='^[^:]*:[0-9]+:[[:space:]]*(local[[:space:]]+|export[[:space:]]+)?PCREC='
k37_existtest_re='\[[[:space:]]*!?[[:space:]]*-[xf][[:space:]]+"?[$]PCREC(_BIN)?"?[[:space:]]*\]'   # an existence test of the binary (PCREC_BIN: tests/memfn/run_targets.sh), never an invocation
k37_guard_re='pcrec_run|TIMEOUT_BIN|gen_run\b|gen_cc\b|scripts/watchdog'

# [K37] TWO MORE SHAPES the 2026-08-25 14:11 battery found the first sweep had
# produced and a per-line guard token waved through: (i) `pcrec_run` used in
# a script that never SOURCES tests/lib/gen_timeout.sh ("command not found" --
# tests/reject); (ii) `pcrec_run` as the command on a CONTINUATION line after
# an exec-style wrapper (`scripts/watchdog ... -- \`, `exec timeout ... \`,
# tests/resource): the wrapper execs a BINARY and pcrec_run is a bash
# FUNCTION, so every compile behind it failed ("failed to execute pcrec_run")
# and test-resource went 0/19. Both are textual facts this check can see.
k37_fn_bad=""
# The USE grep ignores comment text (everything after a `#`): this check's own
# first run flagged tests/reject for a COMMENT that says pcrec_run is not
# sourced there -- the self-matching-text trap, third instance today.
for k37_f in $(grep -rlE '^[^#]*\bpcrec_run\b' "$ROOT_DIR/tests" --include='*.sh' | grep -v '/tests/lib/gen_timeout.sh$'); do
    if ! grep -qE '^[[:space:]]*(\.|source)[[:space:]]+.*gen_timeout\.sh' "$k37_f"; then
        k37_fn_bad="$k37_fn_bad
    ${k37_f#$ROOT_DIR/}: calls pcrec_run but never sources tests/lib/gen_timeout.sh (a bash function is not a command until its file is sourced)"
    fi
    while IFS= read -r k37_ln; do
        [ -n "$k37_ln" ] || continue
        k37_fn_bad="$k37_fn_bad
    ${k37_f#$ROOT_DIR/}:$k37_ln: pcrec_run on a continuation line after an exec-style wrapper -- the wrapper execs a binary; put the compiler there, on ONE line with the wrapper (watchdog / \$TIMEOUT_BIN IS the bound)"
    done < <(awk 'prev ~ /\\$/ && $0 ~ /^[[:space:]]*pcrec_run[[:space:]]/ && prev ~ /(watchdog|timeout|setsid|xargs|exec)/ {print NR} {prev=$0}' "$k37_f")
done
if [ -n "$k37_fn_bad" ]; then
    bad "[K37] pcrec_run misuse a per-line guard token cannot see:$k37_fn_bad"
else
    ok "[K37] every script that calls pcrec_run sources gen_timeout.sh, and none hands the function to an exec-style wrapper on a continuation line"
fi
   # scripts/watchdog IS a bound (wall+RSS+CPU) -- a direct watchdog wrap on the same line counts as guarded ([TT-10]'s K32 pin)
# ALLOWLIST: every remaining line must match one of these or the check
# names it. Each entry is a JUDGMENT CALL (not a mechanical exclusion like
# the three above), so each carries its own reason -- and each must ALSO
# match at least one real line (asserted below), the K35-shape non-vacuity
# rule worn backwards: an allowlist entry nothing matches is exactly as
# blind as a control sharing a source with what it controls.
k37_allow_re=(
    '^[^:]*:[0-9]+:[[:space:]]*(echo|bad|die)[[:space:]]'
    'PCREC="[$]PCREC"'
    '^[^:]*:[0-9]+:[[:space:]]*run_(c|sh)[[:space:]]'
    '^[^:]*:[0-9]+:[[:space:]]*if[[:space:]]+grep[[:space:]]'
    '^[^:]*:[0-9]+:[[:space:]]*python3[[:space:]]+(-I[[:space:]]+)?-[[:space:]]+"[$]PCREC"'
    "^[^:]*:[0-9]+:[[:space:]]*'[[:space:]]*_[[:space:]]+\"[$]PCREC\""
    '^[^:]*:[0-9]+:SAB_REACH='
    '[$]PCREC = clean binary'
    '^[^:]*:[0-9]+:exec "[$]PCREC" "\\[$]@"'
    '^[^:]*:[0-9]+:[[:space:]]*"[$]PCREC" "[$]ROOT_DIR" "[$]OUT_TSV" "[$]CC"'
    '^tests/compound/run_compound_unit[.]sh:[0-9]+:CC="[$]CC" python3 .*check_(entries|entry_ranks)[.]py'
    '^tests/(compound/run_compound_unit|axes/run_axes)[.]sh:[0-9]+:[[:space:]]*(if[[:space:]]+)?(CC="[$]CC"[[:space:]]+)?python3 "[$](SCRIPT_DIR|ROOT_DIR/tests/compound)/check_(admitted|linear|split_diff|lever|cut_parts)[.]py" "[$]PCREC"'
    '^tests/codegen/run_facts_checks[.]sh:[0-9]+:[[:space:]]*b="[$]PCREC"$'
    '^tests/mech/reach_(shape|only)_selftest[.]sh:[0-9]+:(row|faked)[[:space:]]'
)
k37_allow_reason=(
    "a MESSAGE naming the PCREC variable in prose (a missing-binary echo/bad/die diagnostic), never a command word"
    "an env-var PREFIX (PCREC set to itself) on a command -- a self-recursive \`bash \"\${BASH_SOURCE[0]}\"\` re-invocation (harness/run.sh, reject/run_reject_tests.sh: the receiver is the SAME already-guarded script) or a python3 worker (registry/compliance_section.py, vm/vm_oracle.py, lookaround/run_expansion_diff.sh's xargs worker line) -- not a bash command word invoking the compiler, so out of THIS check's textual reach; the python-side gap is recorded in K37's own known_issues.md entry, not silently swept here"
    "spec_mod0's run_c/run_sh pass the PCREC variable as an ARGUMENT to a compiled C check or a sub-script, not as the command word invoking the compiler"
    "run_gen_timeout_tests.sh's grep PATTERN STRING (checks tests/harness/run.sh's source text for the pre-K37 bare-timeout idiom; matches nothing, invokes nothing)"
    "run_lookaround_identity.sh's and tests/endmark/run_b3_checks.sh's python heredocs pass the PCREC variable as sys.argv[1] to an embedded python3 sweep -- that sweep's own subprocess.run() bound (timeout=) is python-side, the same recorded gap as above"
    "a sabotage row's SAB_REACH probe DEFINITION (tests/mech/sabotages/*.sh, [MECH-REACH]): a STRING, executed only by run_sabotage_matrix.sh's single witness-probe executor, which is the one place the bound lives (\"\$TIMEOUT_BIN\" \${SAB_REACH_TIMEOUT:-120} around its bash -c) -- bounding 21 strings individually would be 21 copies of one mechanism"
    "run_sabotage_matrix.sh's --help PROSE describing what \$PCREC means to a probe (\"\$PCREC = clean binary\"), not a command word"
    "run_bench.sh's COMPILE-SPEED loop: the PCREC variable is a POSITIONAL ARGUMENT to a bash -c heredoc already wrapped in ONE outer \"\$TIMEOUT_BIN\" for the whole loop -- the script's own comment states why per-pattern wrapping was rejected (timeout's fork/exec cost exceeds a base-tier compile)"
    "tests/rxtsource's COUNTING WRAPPER, which execs the real compiler: the wrapper IS the binary for the script under test, and that script bounds its own calls, so the exec adds no unbounded invocation of its own ([DD-13b.W1.1], C0a's external invocation count)"
    "run_longprefix_sweep.sh's python3 continuation line ([REVW.1] stage 0): the PCREC variable is sys.argv[1] to docs/dev/w1stage0_evidence/longprefix_sweep.py, whose every subprocess.run() carries timeout=TIMEOUT_S python-side -- the same recorded python-side-gap class as the compliance_section.py/vm_oracle.py entries above, never a bash command word"
    "run_compound_unit.sh's B0 python3 line ([COMPOUND] B0): the PCREC variable is argv[2] to tests/compound/check_entries.py, whose every compile of an emitted entry carries timeout=GEN_TIMEOUT (tests/lib/gen_timeout.sh's own number) and whose compound_drive call carries timeout=3600 python-side -- the same recorded python-side-bound shape as the longprefix line above; the [COMPOUND] E0 line beside it (check_entry_ranks.py, [e0sw] merge) is the same shape: its PCREC argument is documentation only and its one subprocess.run (the drive's ranks mode) carries timeout=3600"
    "the [COMPOUND] B4 python3 lines (run_compound_unit.sh's G2/G3/admitted checks, run_axes.sh's lever-property check): the PCREC variable is argv[1] to tests/compound/check_{admitted,linear,split_diff,lever,cut_parts}.py, whose every subprocess.run() carries a timeout= python-side -- the same recorded python-side-bound shape as the B0 line above"
    "run_facts_checks.sh's restore-lever rows pick the binary under test by ASSIGNING the compiler variable to a local, then the harness binary for an h row; every compile through it is rget's own bounded call, so the assignment invokes nothing"
    "the reach selftests' PROBE STRINGS (row/faked arguments): like a sabotage row's SAB_REACH they are run only by lib/reach_fake.sh's reach_probe_run, which bounds each with TIMEOUT_BIN"
)
while IFS= read -r k37_hit; do
    [ -n "$k37_hit" ] || continue
    k37_sites=$((k37_sites + 1))
    k37_hitfile="${k37_hit%%:*}"
    if [ -z "${k37_seen[$k37_hitfile]:-}" ]; then
        k37_seen[$k37_hitfile]=1
        k37_scripts=$((k37_scripts + 1))
    fi
    if printf '%s\n' "$k37_hit" | grep -qE "$k37_comment_re"; then continue; fi
    if printf '%s\n' "$k37_hit" | grep -qE "$k37_assign_re"; then continue; fi
    if printf '%s\n' "$k37_hit" | grep -qE "$k37_existtest_re"; then continue; fi
    if printf '%s\n' "$k37_hit" | grep -qE "$k37_guard_re"; then
        k37_guarded=$((k37_guarded + 1)); continue
    fi
    k37_i=0
    k37_matched=0
    for k37_re in "${k37_allow_re[@]}"; do
        if printf '%s\n' "$k37_hit" | grep -qE "$k37_re"; then
            k37_allow_hits[$k37_i]=$(( ${k37_allow_hits[$k37_i]:-0} + 1 ))
            k37_matched=1
            break
        fi
        k37_i=$((k37_i + 1))
    done
    if [ "$k37_matched" -eq 1 ]; then
        k37_allowed=$((k37_allowed + 1))
    else
        k37_bad="$k37_bad
    $k37_hit"
    fi
done < <(cd "$ROOT_DIR" && grep -rnE "$k37_site_re" --include='*.sh' tests)

k37_allow_vacuous=""
for k37_i in "${!k37_allow_re[@]}"; do
    if [ "${k37_allow_hits[$k37_i]:-0}" -eq 0 ]; then
        k37_allow_vacuous="$k37_allow_vacuous
    allowlist entry $((k37_i + 1)) (\"${k37_allow_reason[$k37_i]}\") matched NOTHING"
    fi
done

if [ "$k37_scripts" -lt 40 ] || [ "$k37_sites" -lt 380 ]; then
    bad "[K37] the bare-compiler-call sweep found $k37_scripts tests/**/*.sh scripts and $k37_sites compiler-token site(s), below its floors of 40 and 380 (measured 2026-08-25: 55 scripts / 427 sites). A population that collapses means the SWEEP broke, not that the tree got clean"
elif [ -n "$k37_allow_vacuous" ]; then
    bad "[K37] the allowlist carries an entry nothing matches, which is exactly the check-sharing-a-source trap worn backwards:$k37_allow_vacuous"
elif [ -n "$k37_bad" ]; then
    bad "[K37] $(printf '%s' "$k37_bad" | grep -c .) site(s) invoke the compiler with NO bound (no pcrec_run/\$TIMEOUT_BIN/gen_run/gen_cc on the line) and match no allowlist reason -- route each through tests/lib/gen_timeout.sh's pcrec_run, or add a reasoned allowlist entry if it is not really an invocation:$k37_bad"
else
    ok "[K37] every compiler invocation in tests/**/*.sh ($k37_sites site(s) across $k37_scripts script(s)) is bounded ($k37_guarded guarded directly) or is a reasoned allowlist exception ($k37_allowed, across ${#k37_allow_re[@]} categories, all non-vacuous) -- an unbounded compiler call cannot recur silently (S159's 50-minute hang, this check's founding case)"
fi

# ===========================================================================
# [TT-9] THE SANITIZER SUITE LIST IS STRUCTURAL: every tests/**/run_*.sh
#        is in tests/lib/san_scripts.txt or in a reasoned exclusion
# ===========================================================================
#
# `make ubsan`/`asan`/`san` used to carry three independently hand-
# maintained copies of the same suite list -- wave B+C's first patch added
# tests/recursion/run_recursion_diff.sh to `ubsan`'s copy only, and `san`
# silently never ran it. tests/lib/san_scripts.txt is now the one list all
# three read (see its own header); this check is what stops a NEW
# `run_*.sh` from repeating the drift by simply never being added
# anywhere -- SKIP-is-not-a-pass applies to a suite list exactly as it does
# to a test result.
# [TT-9, widened by lane sanred2] THE POPULATION IS EVERY tests/**/run_*.sh,
# not only the run_*_diff.sh subset: the callout drivers were a run_*_tests.sh
# in neither list, and the san stage never instrumented them. Each script must
# be in the manifest XOR in tests/lib/san_excluded.txt (PATH<TAB>REASON, a
# non-empty reason). `tt9_audit ROOT` prints one problem per line (empty =
# clean) and is run twice: on the real tree, and on a synthetic tree that
# plants each defect (the negative control -- a check that is never seen to
# fail has not been shown to be able to).
# [r198 WITNESS-3] `tt9_py_invoked ROOT REL`: is the run_*.py REL invoked by a
# run_*.sh in the SAME directory? An invocation is a CODE line (not a leading
# `#`, trailing comments cut; echo/printf/ok/bad message lines skipped) with an
# interpreter word (`python`/`python3`) BEFORE the runner's file name, the name
# bounded by a path separator, space or quote. A mention (a message, a comment,
# a same-named file in another directory, a longer name that ends in it) is not
# an invocation. A runner a wrapper in ANOTHER directory runs gets its own
# reasoned exclusion row (tests/subst/d27/lib/run_diff.py's). The wrapper is
# itself held by this audit, so a covered runner INHERITS its wrapper's row
# (manifest or exclusion), it is not independently sanitizer-listed.
tt9_py_invoked() {
    local root="$1" rel="$2" w
    for w in "$root/${rel%/*}"/run_*.sh; do
        [ -f "$w" ] || continue
        awk -v b="${rel##*/}" '
            BEGIN { gsub(/\./, "\\.", b); re = "(^|[/ \"'"'"'=])" b "([ \"'"'"']|$)" }
            { l = $0; sub(/^[[:space:]]+/, "", l); if (l ~ /^#/) next
              sub(/[[:space:]]#.*/, "", l)
              if (l ~ /^(echo|printf|ok|bad)[[:space:]]/) next
              if (match(l, re) && substr(l, 1, RSTART) ~ /(^|[^A-Za-z0-9_.\/-])python3?[[:space:]]/) f = 1 }
            END { exit !f }' "$w" && return 0
    done
    return 1
}
tt9_audit() {
    local root="$1" san="$1/tests/lib/san_scripts.txt" excl="$1/tests/lib/san_excluded.txt"
    local f rel path reason n=0
    [ -f "$san" ] || { echo "MISSING-MANIFEST $san"; return; }
    [ -f "$excl" ] || { echo "MISSING-EXCLUSIONS $excl"; return; }
    while IFS= read -r f; do
        rel="${f#$root/}"
        n=$((n + 1))
        # [U3-CHECKDEBT] 6 / r198 WITNESS-3,4: a `run_*.py` runner is in the
        # population too. One a `run_*.sh` wrapper in its OWN directory invokes
        # on a code line (`tt9_py_invoked`) is reached through that wrapper and
        # inherits the wrapper's row; one nothing there invokes needs a
        # reasoned EXCLUSION row (not a manifest row: every manifest reader
        # runs `bash "$s"`, Makefile ubsan/asan/san and run_san_group.sh, so a
        # .py in san_scripts.txt would be run by bash; it is flagged).
        case "$f" in *.py)
            if grep -qxF "$rel" "$san"; then
                echo "PY-IN-MANIFEST $rel (the manifest readers run bash on each row; a python runner takes an exclusion row)"
                continue
            fi
            if ! awk -F'\t' -v p="$rel" '$1 == p { f = 1 } END { exit !f }' "$excl" && tt9_py_invoked "$root" "$rel"; then
                continue
            fi ;;
        esac
        if grep -qxF "$rel" "$san"; then
            awk -F'\t' -v p="$rel" '$1 == p { f = 1 } END { exit !f }' "$excl" && echo "BOTH $rel (in the manifest AND the exclusions)"
        elif ! awk -F'\t' -v p="$rel" '$1 == p && $2 != "" { f = 1 } END { exit !f }' "$excl"; then
            echo "UNLISTED $rel"
        fi
    done < <(find "$root/tests" \( -name 'run_*.sh' -o -name 'run_*.py' \) | LC_ALL=C sort)
    while IFS=$'\t' read -r path reason; do
        case "$path" in ''|'#'*) continue;; esac
        [ -n "$reason" ] || echo "NO-REASON $path"
        [ -f "$root/$path" ] || echo "VACUOUS $path (no such script)"
        case "$path" in tests/*/run_*.sh|tests/*/*/run_*.sh|tests/*/run_*.py|tests/*/*/run_*.py) ;; *) echo "VACUOUS $path (not a tests/**/run_*.sh or run_*.py)";; esac
    done < "$excl"
    echo "COUNT $n"
}
tt9_out="$(tt9_audit "$ROOT_DIR")"
tt9_pats="$(printf '%s\n' "$tt9_out" | sed -n 's/^COUNT //p')"
tt9_bad="$(printf '%s\n' "$tt9_out" | grep -v '^COUNT ' || true)"

# The negative control: a synthetic tree with one script in neither list, one
# in both, one exclusion with no reason, one that names no script.
tt9_fx="$WORKDIR/tt9fx"
mkdir -p "$tt9_fx/tests/lib" "$tt9_fx/tests/a"
: > "$tt9_fx/tests/a/run_listed.sh"; : > "$tt9_fx/tests/a/run_unlisted.sh"
: > "$tt9_fx/tests/a/run_both.sh";   : > "$tt9_fx/tests/a/run_noreason.sh"
# [U3-CHECKDEBT] 6 / r198 WITNESS-3,4: a python runner no wrapper invokes
# (flagged), one the listed same-dir wrapper invokes (clean), and the mention
# shapes that are NOT an invocation, each flagged: an echo line, a trailing
# comment, a wrapper in ANOTHER directory, a longer file name ending in the
# runner's; plus a .py rowed in the manifest (flagged).
mkdir -p "$tt9_fx/tests/b"
: > "$tt9_fx/tests/a/run_pyloose.py";  : > "$tt9_fx/tests/a/run_pywrapped.py"
: > "$tt9_fx/tests/a/run_pyecho.py";   : > "$tt9_fx/tests/a/run_pytrail.py"
: > "$tt9_fx/tests/a/run_pyother.py";  : > "$tt9_fx/tests/a/run_pyinman.py"
: > "$tt9_fx/tests/a/run_pysub.py";    : > "$tt9_fx/tests/b/run_b.sh"
printf 'python3 run_pywrapped.py\necho "python3 run_pyecho.py is opt-in, not run here"\ntrue  # python3 run_pytrail.py\npython3 xrun_pysub.py\n' > "$tt9_fx/tests/a/run_listed.sh"
printf 'python3 ../a/run_pyother.py\n' > "$tt9_fx/tests/b/run_b.sh"
printf 'tests/a/run_listed.sh\ntests/a/run_both.sh\ntests/b/run_b.sh\ntests/a/run_pyinman.py\n' > "$tt9_fx/tests/lib/san_scripts.txt"
printf '# c\ntests/a/run_both.sh\tr\ntests/a/run_noreason.sh\t\ntests/a/run_gone.sh\tr\n' > "$tt9_fx/tests/lib/san_excluded.txt"
tt9_fxout="$(tt9_audit "$tt9_fx")"
tt9_fx_ok=1
for tt9_want in 'UNLISTED tests/a/run_unlisted.sh' 'BOTH tests/a/run_both.sh' 'NO-REASON tests/a/run_noreason.sh' 'UNLISTED tests/a/run_noreason.sh' 'VACUOUS tests/a/run_gone.sh' 'UNLISTED tests/a/run_pyloose.py' 'UNLISTED tests/a/run_pyecho.py' 'UNLISTED tests/a/run_pytrail.py' 'UNLISTED tests/a/run_pyother.py' 'UNLISTED tests/a/run_pysub.py' 'PY-IN-MANIFEST tests/a/run_pyinman.py'; do
    printf '%s\n' "$tt9_fxout" | grep -qF "$tt9_want" || { tt9_fx_ok=0; echo "tt9 control: did not flag '$tt9_want'" >&2; }
done
printf '%s\n' "$tt9_fxout" | grep -qF 'run_pywrapped.py' && { tt9_fx_ok=0; echo "tt9 control: flagged the wrapped python runner" >&2; }

if [ "$tt9_fx_ok" -ne 1 ]; then
    bad "[TT-9] the check's own negative control (a synthetic tree with an unlisted script, a double-listed one, a reasonless exclusion and a vacuous one) did not flag every planted defect -- the check cannot be trusted"
elif [ "$tt9_pats" -lt 100 ]; then
    bad "[TT-9] found only $tt9_pats tests/**/run_*.sh script(s), below its floor of 100 (measured 2026-10-27: 157). A population that collapses means the SWEEP broke, not that the tree lost its scripts"
elif [ -n "$tt9_bad" ]; then
    bad "[TT-9] run_*.sh script(s) are in NEITHER tests/lib/san_scripts.txt NOR tests/lib/san_excluded.txt (or an exclusion is vacuous/reasonless/also in the manifest) -- add each to the manifest, or record why not (a reason, not a silent gap):
$tt9_bad"
else
    ok "[TT-9] every tests/**/run_*.sh script and every run_*.py no wrapper names ($tt9_pats found) is in tests/lib/san_scripts.txt xor reasoned in tests/lib/san_excluded.txt, no exclusion is vacuous, and the planted-defect control flagged all eleven defects (an unlisted, a double-listed, a reasonless and a vacuous script; an unwrapped python runner and the four mention shapes that are not an invocation; a python runner in the manifest) and passed the wrapped one -- \`make ubsan\`/\`asan\`/\`san\` cannot silently drop a script the way \`san\` dropped run_recursion_diff.sh and never saw run_callouts_tests.sh"
fi

# ===========================================================================
# [SABANCHOR] THE SABOTAGE ANCHOR TRIPWIRE RUNS AS A FAILING CHECK
# ===========================================================================
#
# tests/mech/CLAUDE.md's own standing tripwire
# (scripts/m6read_check_sab_anchors.py) has always been ad-hoc: run by hand,
# gated nowhere in `make test` or `make testscripts`. It caught S67/S179/S183
# stale ([DD-13c]/[OPT-1]'s emitter refactors moving the text three sabotage
# rows anchor against) at the start of a manager battery, not at the point
# the refactor landed -- the battery script that ran it is the manager's own,
# not anything in this tree, so the same drift on the next emitter change
# would again wait for a full `make mech` sweep (up to ~50 minutes) or a
# battery author remembering to run it by hand. This block closes that gap:
# a stale anchor now fails `make test-codegen` in the same run as the change
# that caused it.
#
# The population is the tripwire's OWN "sabotages checked: N" line, not a
# second count taken here -- a floor on THAT number is what keeps this check
# from reading a broken invocation (e.g. a bad ROOT_DIR resolution scanning
# an empty directory) as "0 stale, PASS". Floor 150 against a measured 180
# (2026-08-26) leaves room for the number to move without weakening the
# check's own argument.
#
# VALIDATED (2026-08-26, lane srAnchor) in a scratch copy of the tree
# (`git archive HEAD` extracted to a scratch dir, never the real working
# tree): planting `SAB_BEFORE="    int nout = 0; XYZZY_PLANTED_STALE_ANCHOR"`
# over S01's real anchor reproduced this block's exact bad-branch text
# (`rc=1 pop=180`, `STALE ANCHORS: 1 ... S01_skip_states_off.sh ... ANCHOR
# NOT FOUND`); reverting reproduced the ok-branch (`rc=0 pop=180`, "all
# anchors resolve"). Never run against the real tests/mech/sabotages/ --
# corrupting a live row to prove a check is exactly the failure mode this
# suite's own convention (docs/dev/learnings.md §3) warns against.
#
# TWO HALVES since lane plantfix (2026-11-24), one rc: the mech rows' anchors
# above, and the RUNNER PLANT pass (the four shell runners' own plants, read
# through the one applier in tests/lib; the script's own comment). Each half has its own
# population line, each parsed and floored here (review r94 CA-8), and the
# verdict texts name the half that failed. The plant pass's STANDING CONTROL is
# the script's `--selftest` (r94 CA-5): planted faults in copies of the tracked
# tree, each red with its own status word, the clean copy green, plus the
# applier's decoder rows; it runs CONCURRENTLY with the live run (~15 s of
# mostly-parallel work, the live run's mech half ~14 s).
#
# NOT IN A MECH PLANT TREE (K225). [SABANCHOR], [REACHARM] and [SABAFTER] check the
# sabotage table against the tree, and a plant removes the text its own row is
# anchored on, so [SABANCHOR] was red for EVERY plant: each codegen row read
# DETECTED by it alone. The matrix's codegen arm says so with MECH_PLANT_TREE; a
# checkout (a .git at the top) never skips. Row S5181, an inert plant, holds it.
if [ -n "${MECH_PLANT_TREE:-}" ] && [ ! -e "$ROOT_DIR/.git" ]; then
    echo "SKIP: [SABANCHOR] [REACHARM] [SABAFTER] did not run: this is a sabotage-matrix tree, whose plant moves its own row's anchor" >&2
else
sab_st_log="$WORKDIR/sabanchor_selftest.log"
python3 -I "$ROOT_DIR/scripts/m6read_check_sab_anchors.py" --selftest >"$sab_st_log" 2>&1 &
sab_st_pid=$!
# [SABCOMPILE] (lane plantcheck, review r360 F1): the anchors read a plant's OLD
# text only, so a plant that stopped compiling stayed green (S4984 two days, S4889).
sab_cc_log="$WORKDIR/sabanchor_compile.log"
python3 -I "$ROOT_DIR/scripts/m6read_check_sab_anchors.py" --compile >"$sab_cc_log" 2>&1 &
sab_cc_pid=$!
sab_anchor_out="$(python3 "$ROOT_DIR/scripts/m6read_check_sab_anchors.py" 2>&1)"
sab_anchor_rc=$?
wait "$sab_st_pid"
sab_st_rc=$?
wait "$sab_cc_pid"
sab_cc_rc=$?
sab_cc_pop="$(sed -n 's/^plant compile rows: [0-9]* (\([0-9]*\) compile,.*/\1/p' "$sab_cc_log")"
if [ -z "$sab_cc_pop" ] || [ "$sab_cc_pop" -lt 2000 ]; then
    bad "[SABCOMPILE] m6read_check_sab_anchors.py --compile judged '${sab_cc_pop:-<none>}' compiling plants, below its floor of 2000 (measured 2026-12-24: 2215) -- the pass did not run or its population collapsed:
$(cat "$sab_cc_log")"
elif [ "$sab_cc_rc" -ne 0 ]; then
    bad "[SABCOMPILE] a sabotage row's plant does not compile (or does not apply), so its mech row measures nothing -- repair the row's SAB_AFTER against the live signature:
$(cat "$sab_cc_log")"
else
    ok "[SABCOMPILE] $(sed -n 's/^plant compile rows: //p' "$sab_cc_log"): every plant loads by its row of LOADERS (a link error stays mech's BUILD-FAILED)"
fi
sab_anchor_pop="$(printf '%s\n' "$sab_anchor_out" | sed -n 's/^sabotages checked: \([0-9]*\).*/\1/p')"
sab_plant_pop="$(printf '%s\n' "$sab_anchor_out" | sed -n 's/^runner plants checked: \([0-9]*\).*/\1/p')"
sab_mech_red="$(printf '%s\n' "$sab_anchor_out" | grep -cE '^(UNREADABLE ROWS|STALE ANCHORS):')"
sab_plant_red="$(printf '%s\n' "$sab_anchor_out" | grep -cE '^(UNREADABLE RUNNERS|RUNNER PLANT PINS|BAD RUNNER PLANTS):')"
if [ -z "$sab_anchor_pop" ] || [ "$sab_anchor_pop" -lt 150 ]; then
    bad "[SABANCHOR] scripts/m6read_check_sab_anchors.py's own row count parsed as '${sab_anchor_pop:-<none>}', below its floor of 150 (measured 2026-08-26: 180) -- a population that collapses means the SWEEP broke, not that the tree lost its sabotage rows:
$sab_anchor_out"
elif [ -z "$sab_plant_pop" ] || [ "$sab_plant_pop" -lt 1 ]; then
    bad "[SABANCHOR] scripts/m6read_check_sab_anchors.py's RUNNER PLANT pass printed no population ('runner plants checked: ${sab_plant_pop:-<none>}') -- the plant half did not run, so nothing about the runners' plants was read (its per-runner pins are the script's PLANT_PINS):
$sab_anchor_out"
elif [ "$sab_anchor_rc" -ne 0 ] && [ "$sab_mech_red" -gt 0 ]; then
    bad "[SABANCHOR] scripts/m6read_check_sab_anchors.py's MECH half reports a stale or unreadable anchor among its $sab_anchor_pop sabotage row(s) -- re-derive the anchor from the live source per tests/mech/sabotages/CLAUDE.md's Conventions (never from \`git show HEAD:<path>\` alone once the working tree has moved past HEAD), and never weaken the SAB_COUNT check$([ "$sab_plant_red" -gt 0 ] && echo "; its RUNNER PLANT half is red too (below)"):
$sab_anchor_out"
elif [ "$sab_anchor_rc" -ne 0 ]; then
    bad "[SABANCHOR] scripts/m6read_check_sab_anchors.py's RUNNER PLANT half is red among its $sab_plant_pop runner plant(s) (the mech half's $sab_anchor_pop rows resolve) -- re-aim the runner's plant_spec text (the runner is named below; the applier's docstring, tests/lib, has the dialects), move a runner's PLANT_PINS entry only in the change that moves its plants, and keep a mech twin equal to its row:
$sab_anchor_out"
elif [ "$sab_st_rc" -ne 0 ]; then
    bad "[SABANCHOR] scripts/m6read_check_sab_anchors.py --selftest is red: the plant pass's standing control no longer turns a planted fault red for its own reason (or the clean copy is not green), so the live run's green above certifies less than it says:
$(cat "$sab_st_log")"
else
    ok "[SABANCHOR] scripts/m6read_check_sab_anchors.py: all $sab_anchor_pop sabotage rows' anchors resolve and all $sab_plant_pop runner plants apply at their pins, every shared id an equal declared twin; its --selftest is green ($(sed -n 's/^plant pass selftest: //p' "$sab_st_log")) -- a stale anchor (S67/S179/S183's own [DD-13c]/[OPT-1] drift) or a stale runner plant (FUW-12) now fails make test-codegen instead of waiting for a full make mech sweep, a --plants run or a battery author's memory"
fi

# ---- [REACHARM] every REACH_POP script target is RUN by a declared arm -----
# (lane armfix, r165 R-8) S3953's REACH_POP named axes_registry_check.sh but its
# arm (`registry`) never ran it: the matrix read UNDETECTED for a plant the
# script catches. scripts/check_sab_reach_arms.py reads the matrix's own arm
# dispatch (no hand table) and flags a row whose .sh/.py REACH_POP target no
# declared arm runs; its --selftest holds the two controls red.
reacharm_out="$(python3 -I "$ROOT_DIR/scripts/check_sab_reach_arms.py" 2>&1)"; reacharm_rc=$?
reacharm_st="$(python3 -I "$ROOT_DIR/scripts/check_sab_reach_arms.py" --selftest 2>&1)"; reacharm_st_rc=$?
reacharm_pop="$(printf '%s\n' "$reacharm_out" | sed -n 's/.*, \([0-9]*\) rows with REACH_POP.*/\1/p')"
if [ -z "$reacharm_pop" ] || [ "$reacharm_pop" -lt 150 ]; then
    bad "[REACHARM] reach-arm lint population parsed as '${reacharm_pop:-<none>}', below its floor of 150 (measured 2026-12-04: 244):
$reacharm_out"
elif [ "$reacharm_rc" -ne 0 ]; then
    bad "[REACHARM] a sabotage row's REACH_POP script is run by none of its SAB_SUITES arms (add the arm that runs it to the row, or add the arm to the matrix):
$reacharm_out"
elif [ "$reacharm_st_rc" -ne 0 ]; then
    bad "[REACHARM] check_sab_reach_arms.py --selftest is red (a planted fault no longer turns it red):
$reacharm_st"
else
    ok "[REACHARM] all $reacharm_pop REACH_POP rows' script targets are run by a declared arm; both controls red"
fi

# ---- [REACHSHAPE] no sabotage row's reach probe can pass both ways -------
# The runner matches SAB_REACH_EXPECT as a substring, so a miss line holding
# the expect (`else echo NO-X` against `X`) never says the witness expired.
# One definition (tests/mech/lib/reach_shape.py), which the runner also reads.
reachshape_out="$(python3 -I "$ROOT_DIR/tests/mech/lib/reach_shape.py" --all "$ROOT_DIR/tests/mech/sabotages" 2>&1)"; reachshape_rc=$?
reachshape_st="$(bash "$ROOT_DIR/tests/mech/reach_shape_selftest.sh" 2>&1)"; reachshape_st_rc=$?
reachshape_pop="$(printf '%s\n' "$reachshape_out" | sed -n 's/^reach-shape: \([0-9]*\) with a probe,.*/\1/p')"
if [ -z "$reachshape_pop" ] || [ "$reachshape_pop" -lt 700 ]; then
    bad "[REACHSHAPE] reach-probe population parsed as '${reachshape_pop:-<none>}', below its floor of 700 (measured 2026-12-30: 1110; reach_shape.py itself compares the rows loaded with the files that name a probe):
$reachshape_out"
elif [ "$reachshape_rc" -ne 0 ]; then
    bad "[REACHSHAPE] a sabotage row's reach probe cannot fail (or a row did not load):
$reachshape_out"
elif [ "$reachshape_st_rc" -ne 0 ]; then
    bad "[REACHSHAPE] reach_shape_selftest.sh is red:
$reachshape_st"
else
    ok "[REACHSHAPE] none of $reachshape_pop reach probes prints a miss line holding its expect; the selftest is green"
fi

# ---- [SABAFTER] a sabotage row's AFTER text names only identifiers the tree has -
# (lane mechrot, class A of the 2026-12-09/10 mech-rot finds) [SABANCHOR] proves
# BEFORE occurs, never that the planted tree builds: S222's AFTER called a renamed
# helper and read ANOMALY only in a cloud mech run. scripts/check_sab_after_idents.py
# flags a callee / ALL_CAPS macro / field the AFTER adds that no src/ lib/ cli/
# memfn/src/ shared/ code mentions. Blind spots (a name that still exists but moved
# meaning, S1077's class; locals and types) are in its header.
sabafter_out="$(python3 -I "$ROOT_DIR/scripts/check_sab_after_idents.py" 2>&1)"; sabafter_rc=$?
sabafter_st="$(python3 -I "$ROOT_DIR/scripts/check_sab_after_idents.py" --selftest 2>&1)"; sabafter_st_rc=$?
sabafter_pop="$(printf '%s\n' "$sabafter_out" | sed -n 's/^after-ident lint: \([0-9]*\) rows read.*/\1/p')"
if [ -z "$sabafter_pop" ] || [ "$sabafter_pop" -lt 1000 ]; then
    bad "[SABAFTER] after-ident lint population parsed as '${sabafter_pop:-<none>}', below its floor of 1000 (measured 2026-12-10: 1700):
$sabafter_out"
elif [ "$sabafter_rc" -ne 0 ]; then
    bad "[SABAFTER] a sabotage row's AFTER text names an identifier no source in the tree has (the plant would not compile: re-aim the AFTER at the renamed symbol, as S222 was):
$sabafter_out"
elif [ "$sabafter_st_rc" -ne 0 ]; then
    bad "[SABAFTER] check_sab_after_idents.py --selftest is red:
$sabafter_st"
else
    ok "[SABAFTER] all $sabafter_pop rows' AFTER texts name only identifiers the tree has; selftest green"
fi
fi    # not a mech plant tree

# ---- [ARMBOUND] every mech arm / core checker run is wall-bounded ------------
# (lane mechrot, class C) cloud shard 44 hung 3 h in an unbounded checker binary
# (S3789, lane s44tri). scripts/check_matrix_arm_bounds.py: every `bash "$tree/..."`,
# `python3 "$tree/..."` or built checker run in tests/mech/run_sabotage_matrix.sh's
# arm dispatch carries the matrix's `"${ARMT[@]}"` bound, and every checker run in
# tests/core/run_core_tests.sh carries `$TIMEOUT_BIN`. Blind spots: its header.
armb_out="$(python3 -I "$ROOT_DIR/scripts/check_matrix_arm_bounds.py" 2>&1)"; armb_rc=$?
armb_st="$(python3 -I "$ROOT_DIR/scripts/check_matrix_arm_bounds.py" --selftest 2>&1)"; armb_st_rc=$?
if [ "$armb_rc" -ne 0 ]; then
    bad "[ARMBOUND] an unbounded suite/checker run in a mech arm or the core runner (wrap it: \"\${ARMT[@]}\" in the matrix, \"\$TIMEOUT_BIN\" N in run_core_tests.sh), or the census's population floor broke:
$armb_out"
elif [ "$armb_st_rc" -ne 0 ]; then
    bad "[ARMBOUND] check_matrix_arm_bounds.py --selftest is red:
$armb_st"
else
    ok "[ARMBOUND] $(printf '%s\n' "$armb_out" | sed -n 's/^arm-bound census: \(.*\)$/\1/p' | tr '\n' ';')"
fi

# ---- [OPT-LITSCAN] F5 -- the lit-run floor is THREE bytes, not two --------
# D127 (docs/dev/decisions.md), abi 42 -> 43: `pcrec_lit_run` (src/core/
# cpset.c) declines a two-byte run now, so `vm_cat` falls through to its
# ordinary per-element path for a two-byte pair -- the pre-S2a per-byte
# early-exit chain -- and reserves the one-compare P4 form for runs of
# three or more. Both directions are asserted on real artifacts: a
# two-byte-only run must NOT emit the compare and must stamp
# `RX_VM_LIT_RUNS 0`; a three-byte run must emit it and stamp `1`. This is
# S320's detector -- reverting the floor to two is answer-identity-
# preserving (S2a's own compare form is sound at any L >= 2), so no .rxt
# corpus cell, differential or byte-identity gate anywhere can see the
# floor move; only this structural pair can.
if pcrec_run "$PCREC" -p rx --engine=vm -o "$WORKDIR/litfloor2.c" --pattern 'xy' >/dev/null 2>&1 \
   && pcrec_run "$PCREC" -p rx --engine=vm -o "$WORKDIR/litfloor3.c" --pattern 'xyz' >/dev/null 2>&1; then
    lf2_runs="$(sed -n 's/^#define RX_VM_LIT_RUNS \([0-9]*\)$/\1/p' "$WORKDIR/litfloor2.c" | head -1)"
    lf3_runs="$(sed -n 's/^#define RX_VM_LIT_RUNS \([0-9]*\)$/\1/p' "$WORKDIR/litfloor3.c" | head -1)"
    lf2_bad=0
    if [ "$lf2_runs" != "0" ]; then
        bad "[OPT-LITSCAN F5] a two-byte-only run ('xy') stamps RX_VM_LIT_RUNS $lf2_runs, expected 0 -- the floor has moved back to two"
        lf2_bad=1
    fi
    if grep -qF '!memcmp(subject + scan_position, "xy", 2)' "$WORKDIR/litfloor2.c"; then
        bad "[OPT-LITSCAN F5] a two-byte-only run ('xy') is compared with one memcmp -- the F5 floor is gone and the run took S2a's one-compare form below its own bar"
        lf2_bad=1
    fi
    if ! grep -qF 'subject[scan_position] == 120' "$WORKDIR/litfloor2.c" \
       || ! grep -qF 'subject[scan_position] == 121' "$WORKDIR/litfloor2.c"; then
        bad "[OPT-LITSCAN F5] a two-byte-only run ('xy') does not carry the pre-S2a per-byte chain (two separate class tests on 120 'x' and 121 'y') -- the declined pair emitted neither form"
        lf2_bad=1
    fi
    [ "$lf2_bad" -eq 0 ] && ok "[OPT-LITSCAN F5] two-byte run ('xy'): RX_VM_LIT_RUNS 0, no one-compare form, the byte chain present"

    lf3_bad=0
    if [ "$lf3_runs" != "1" ]; then
        bad "[OPT-LITSCAN F5] a three-byte run ('xyz') stamps RX_VM_LIT_RUNS $lf3_runs, expected 1 -- three bytes must still take S2a's one-compare form"
        lf3_bad=1
    fi
    # [OPT-LITSCAN] S4 C1 (abi 58): L = 3 is an `overlap` length, so the
    # one compare is the run compare's two overlapping words.
    if ! grep -qF 'rx_w2(subject + scan_position) == rx_w2("xy") && rx_w2(subject + scan_position + 1) == rx_w2("yz")' "$WORKDIR/litfloor3.c"; then
        bad "[OPT-LITSCAN F5] a three-byte run ('xyz') carries no one-compare run compare -- the floor over-narrowed past three bytes"
        lf3_bad=1
    fi
    [ "$lf3_bad" -eq 0 ] && ok "[OPT-LITSCAN F5] three-byte run ('xyz'): RX_VM_LIT_RUNS 1, the one run compare present"
else
    bad "[OPT-LITSCAN F5] could not compile the two- and three-byte lit-run witnesses ('xy', 'xyz') under --engine=vm"
fi

# ---- [OPT-HYB-RESEED] the hybrid retry's re-seed table (tuning.md §2.35) ----
# What the VM hybrid's attempt loop does after a failed attempt, held to the
# emitted TEXT and to a BUDGET, never to the row the emitter chose:
#   (1) `<PREFIX>_VM_RESEED` names the expected row on one witness per row,
#       and is ABSENT where no hybrid prefilter exists (both directions of
#       its IFF, match_api.md §6.3). Row 3's predicate reads the compile's
#       byte-rate PRIOR, so its witnesses pin BOTH arms: ` (?=[a-z][a-z])` is
#       dense under `-e byte` (the built-in default prior) and NOT under
#       `-e utf8` (no prior: NONE answers by cardinality, 1/256 for one byte),
#       and `[a-z](?=[a-z][a-z])` is dense under NONE (26/256). The lookahead
#       bodies are two classes, under the run floor, so span_arms L2 lists no
#       run for them (RE-AIMED 2026-12-01, lane l2build: ` (?=the)` and
#       `[a-z](?=the)` became `handoff` artifacts at L2, ` the` and `[a-z]the`,
#       and the landmark scan moved this row's stamp too: ` (?=the)` under
#       `-e utf8` flipped `adaptive` -> `adaptive-dense`, which `nonesingle`
#       would have caught. RETRY prices a landmark scan, which fills no
#       candidate density, at 1,000,000 ppm; review r140 RESEED-1, lane l2fix);
#   (2) an ADAPTIVE artifact's `<prefix>_search_run` carries TWO prefilter
#       call sites (the entry and the retry's re-seed), the step-mode exit
#       and the block's start; an EXACT clamp-free one and a DENIED
#       clamp-free one carry ONE (the pre-abi-49 retry, which steps), and an
#       EXACT or CLAMPED clamped one keeps its pre-abi-49 clamp recompute
#       (TWO) and carries no adaptive text;
#   (3) THE CALIBRATION, per class: each adaptive witness's emitted retry
#       spells its class's four numbers and its row's starting state as
#       literals (the declaration and the three tail lines), hand-typed
#       below from hyb_reseed.md §3 — so a swapped or altered calibration
#       row is red here, where the budget arm cannot see it (r1 chk F4);
#   (4) THE BUDGET ARM, the one a structural reading cannot fake: under
#       `--step-budget=2000` a framed lookbehind witness, on one failing
#       candidate followed by 20,000 non-candidates, answers `nomatch` by
#       default and gives up `steps` under `-fno-hyb-reseed` (today's
#       step-everything retry: one backtrack per position). The same
#       budget on 40 DENSE failing candidates then 20,000 non-candidates is
#       the second block's probe detector: the dense run arms the block and
#       enters it, and only the block's closing re-seed gets the call out.
#       The denied build giving up on both subjects is the arm's own
#       positive control — the witness demonstrably reaches the defect this
#       change removes.
#   (5) [OPT-HYB-RESEED-FORM] A1, row `anchored`: a start-anchored hybrid
#       (`^` and `\G` witnesses) stamps `anchored`, carries ONE call site,
#       and its artifact EQUALS its `-fno-hyb-reseed` artifact byte for
#       byte; the `unbound` witness (the same `^` pattern under
#       `--harness=no-vm-anchor-bound`, which empties the start_anchor fact) is the
#       control that the pattern otherwise takes the adaptive text.
# S370 (the second block never ends), S371 (the adaptive text never emitted
# while the stamp still reads "adaptive"), S372 (the two calibration rows
# swapped) and S441 (row `anchored` deleted) are this block's sabotage rows.
rs_stamp() { sed -n 's/^#define RX_VM_RESEED "\([a-z-]*\)"$/\1/p' "$1" | head -1; }
rs_body() {   # the search loop's body, and nothing past its closing brace: `rx__find`
    # where `_search_run` has a caller-position prologue to split off (the
    # utf8 witnesses), else `rx_search_run` itself
    if grep -q '^static .*int rx__find(' "$1"; then
        awk '/^static .*int rx__find\(/{f=1} f{print} f&&/^}/{exit}' "$1"
    else
        awk '/^static .*int rx_search_run\(/{f=1} f{print} f&&/^}/{exit}' "$1"
    fi
}
rs_calls() { rs_body "$1" | grep -c 'rx_prefilter(subject'; }
rs_ok=1
while IFS=';' read -r rs_name rs_pat rs_flags rs_want rs_calls_want rs_cal; do
    [ -n "$rs_name" ] || continue
    # shellcheck disable=SC2086
    if ! pcrec_run "$PCREC" --features all -p rx $rs_flags -o "$WORKDIR/rs_$rs_name.c" --pattern "$rs_pat" 2>/dev/null; then
        bad "[OPT-HYB-RESEED] could not compile witness $rs_name ('$rs_pat' $rs_flags)"; rs_ok=0; continue
    fi
    got="$(rs_stamp "$WORKDIR/rs_$rs_name.c")"
    if [ "$got" != "$rs_want" ]; then
        bad "[OPT-HYB-RESEED] $rs_name ('$rs_pat' $rs_flags) stamps RX_VM_RESEED '${got:-<absent>}', expected '${rs_want:-<absent>}'"; rs_ok=0; continue
    fi
    if [ "$rs_calls_want" != "-" ]; then
        n="$(rs_calls "$WORKDIR/rs_$rs_name.c")"
        if [ "$n" != "$rs_calls_want" ]; then
            bad "[OPT-HYB-RESEED] $rs_name ('$rs_pat' $rs_flags): <prefix>_search_run carries $n prefilter call site(s), expected $rs_calls_want — the retry's re-seed is $( [ "$rs_calls_want" = 2 ] && echo MISSING from an adaptive or clamped artifact || echo PRESENT on an artifact whose row keeps the step)"; rs_ok=0; continue
        fi
    fi
    case "$rs_want" in
    adaptive*)
        # (3) steps0 block0 gap block cap, the literals the class and row spell
        read -r c_s0 c_b0 c_gap c_blk c_cap <<<"$rs_cal"
        rs_body "$WORKDIR/rs_$rs_name.c" > "$WORKDIR/rs_$rs_name.body"
        miss=""
        for want in \
            "unsigned reseed_steps = $c_s0, reseed_block = $c_b0;" \
            'if (reseed_steps) reseed_steps--;' \
            "if ((size_t)window[0][0] - attempt_position >= $c_gap) reseed_block = 0;" \
            "else if (!reseed_block) reseed_block = $c_blk;" \
            "else { reseed_steps = reseed_block; if (reseed_block < $c_cap) reseed_block *= 2; }"; do
            grep -qF "$want" "$WORKDIR/rs_$rs_name.body" || miss="$miss [$want]"
        done
        if [ -n "$miss" ]; then
            bad "[OPT-HYB-RESEED] $rs_name ('$rs_pat' $rs_flags): the adaptive retry does not spell its class's calibration (steps0 $c_s0, block0 $c_b0, gap $c_gap, block $c_blk, cap $c_cap) — missing:$miss"; rs_ok=0; continue
        fi ;;
    *)
        if grep -q 'reseed_' "$WORKDIR/rs_$rs_name.c"; then
            bad "[OPT-HYB-RESEED] $rs_name ('$rs_pat' $rs_flags): row '${rs_want:-<absent>}' keeps today's retry, but the artifact carries adaptive text"; rs_ok=0; continue
        fi ;;
    esac
    ok "[OPT-HYB-RESEED] $rs_name ('$rs_pat' $rs_flags): RX_VM_RESEED '${rs_want:-<absent>}'$( [ "$rs_calls_want" != "-" ] && echo ", $rs_calls_want prefilter call site(s) in the search loop")$( [ -n "$rs_cal" ] && echo ", calibration '$rs_cal'")"
done <<'RSEOF'
framed;(?<=a|é)x;-e utf8 -fno-long-lookaround-dfa;adaptive;2;2 0 4 16 64
frameless;(?<=é)x;-e utf8 -fno-long-lookaround-dfa;adaptive;2;64 0 16 64 1024
dense; (?=[a-z][a-z]);-fno-long-lookaround-dfa;adaptive-dense;2;1024 64 16 64 1024
nonedense;[a-z](?=[a-z][a-z]);-e utf8 -fno-long-lookaround-dfa;adaptive-dense;2;1024 64 16 64 1024
nonesingle; (?=[a-z][a-z]);-e utf8 -fno-long-lookaround-dfa;adaptive;2;64 0 16 64 1024
exact;(abc)d;-fno-vm-free-search;exact;1;
exactclamp;a(b|c)+d;-fno-vm-free-search;exact;2;
split;a(b|c)+d;;exact;1;
clamped;x*(?>a|ab)c|abcd;;clamped;2;
anchored;^(?>a|ab): (.*)$;;anchored;1;
gstart;\G(?>a|ab)c;;anchored;1;
unbound;^(?>a|ab): (.*)$;--harness=no-vm-anchor-bound;adaptive-dense;2;64 16 4 16 64
denied;(?<=é)x;-e utf8 -fno-long-lookaround-dfa -fno-hyb-reseed;fixed;1;
forcedvm;(?<=é)x;-e utf8 --engine=vm;;-;
dfa;abc;;;-;
RSEOF
if ! rs_body "$WORKDIR/rs_clamped.c" 2>/dev/null | grep -qF 'window_end = subject_length;'; then
    bad "[OPT-HYB-RESEED] clamped witness ('x*(?>a|ab)c|abcd'): <prefix>_search_run lost today's clamp recompute (window_end = subject_length) — the clamped row must keep the pre-abi-49 retry"
else
    ok "[OPT-HYB-RESEED] clamped witness: <prefix>_search_run keeps today's clamp recompute (window_end = subject_length)"
fi
# [OPT-HYB-RESEED-FORM] A1: an `anchored` artifact IS its -fno-hyb-reseed
# artifact, byte for byte, stamp included — the row is undeniable and sits
# above the two the flag denies, so the retry is the deny's (tuning.md
# §2.35 row 3). The `unbound` witness above is the control: the same
# pattern with its start_anchor fact emptied takes the adaptive text, so
# this equality is not two copies of a pattern that never had any.
for rs_name in anchored gstart; do
    case $rs_name in anchored) rs_pat='^(?>a|ab): (.*)$' ;; gstart) rs_pat='\G(?>a|ab)c' ;; esac
    # The same basename in its own directory: `-o` writes the file's name
    # into the artifact, so two names would differ for that reason alone.
    mkdir -p "$WORKDIR/rs_deny"
    if pcrec_run "$PCREC" --features all -p rx -fno-hyb-reseed -o "$WORKDIR/rs_deny/rs_$rs_name.c" --pattern "$rs_pat" 2>/dev/null \
       && [ -f "$WORKDIR/rs_$rs_name.c" ] && cmp -s "$WORKDIR/rs_$rs_name.c" "$WORKDIR/rs_deny/rs_$rs_name.c"; then
        ok "[OPT-HYB-RESEED-FORM] $rs_name witness ('$rs_pat'): the artifact equals its -fno-hyb-reseed artifact byte for byte (row 'anchored' carries the deny's retry)"
    else
        bad "[OPT-HYB-RESEED-FORM] $rs_name witness ('$rs_pat'): the artifact differs from its -fno-hyb-reseed artifact (or did not build) — a start-anchored hybrid must carry the deny's retry, its adaptive tail is unreachable"
    fi
done
rs_s1="yx$(printf '%20000s' '' | tr ' ' y)"
rs_s2="$(printf 'yx%.0s' $(seq 1 40))$(printf '%20000s' '' | tr ' ' y)"
# [CHECKERS] U3 step 4: both arms carry the lookaround deny, which keeps the
# witness a VM hybrid (by default its lookbehind is the DFA's checker product,
# which has no retry to re-seed); the reseed rows above carry it likewise.
# [K262] ... and -fno-req-byte: a search asks for the needed `x` before it gives
# up, so with the fact in hand the denied arm answers nomatch over the same
# spent budget, and the control could not see the retry step everywhere.
for rs_f in default deny; do
    rs_fl="-fno-long-lookaround-dfa -fno-req-byte"; [ "$rs_f" = deny ] && rs_fl="$rs_fl -fno-hyb-reseed"
    # shellcheck disable=SC2086
    if pcrec_run "$PCREC" --features all -p rx -e utf8 $rs_fl --step-budget=2000 --emit-main -o "$WORKDIR/rsb_$rs_f.c" --pattern '(?<=a|é)x' 2>/dev/null \
       && gen_cc "reseed budget $rs_f" "$CC" $GENCFLAGS -o "$WORKDIR/rsb_$rs_f" "$WORKDIR/rsb_$rs_f.c"; then
        eval "rs_o1_$rs_f=\"\$(gen_run 'reseed budget $rs_f sparse' \"\$WORKDIR/rsb_$rs_f\" \"\$rs_s1\" 2>/dev/null)\""
        eval "rs_o2_$rs_f=\"\$(gen_run 'reseed budget $rs_f dense' \"\$WORKDIR/rsb_$rs_f\" \"\$rs_s2\" 2>/dev/null)\""
    else
        bad "[OPT-HYB-RESEED] budget arm: could not build the $rs_f witness '(?<=a|é)x' -e utf8 -fno-long-lookaround-dfa -fno-req-byte --step-budget=2000"
    fi
done
if [ "${rs_o1_deny:-}" = "steps" ] && [ "${rs_o2_deny:-}" = "steps" ]; then
    ok "[OPT-HYB-RESEED] budget arm's control: -fno-hyb-reseed gives up 'steps' on both subjects (the witness reaches the step-everything retry)"
else
    bad "[OPT-HYB-RESEED] budget arm's control: -fno-hyb-reseed answered '${rs_o1_deny:-?}' / '${rs_o2_deny:-?}', expected 'steps' / 'steps' — the witness no longer reaches the defect, so the default arm below proves nothing"
fi
if [ "${rs_o1_default:-}" = "nomatch" ]; then
    ok "[OPT-HYB-RESEED] budget arm: one failing candidate then 20,000 non-candidates answers nomatch under --step-budget=2000 (the retry re-seeds)"
else
    bad "[OPT-HYB-RESEED] budget arm: one failing candidate then 20,000 non-candidates answered '${rs_o1_default:-?}', expected nomatch — the adaptive retry is stepping every position (its re-seed is lost)"
fi
if [ "${rs_o2_default:-}" = "nomatch" ]; then
    ok "[OPT-HYB-RESEED] budget arm: 40 dense failing candidates then 20,000 non-candidates answers nomatch (the step block's probe re-seeds out of step mode)"
else
    bad "[OPT-HYB-RESEED] budget arm: 40 dense failing candidates then 20,000 non-candidates answered '${rs_o2_default:-?}', expected nomatch — once in step mode the retry never probes out (the block's closing re-seed is gone)"
fi

# =========================================================================
# [OPT-LITSCAN S4] THE RUN COMPARE (src/gen/runcmp.c, abi 58;
# docs/design/literal_scan/litscan_s4.md §5.4, docs/spec/tuning.md §2.38)
# =========================================================================
# The overlap row is ANSWER-IDENTITY-preserving, so the corpus cannot see a
# word that over-reads behind a guard that happens to hold, a last word that
# leaves the run's final byte uncovered on a subject that never differs
# there, a constant spelled as an integer literal of this box's byte order,
# or a deny that leaves a word behind. runcmp_check.py decodes every word
# compare back to (offset, bytes) and holds it to the run each witness names
# from its PATTERN text; see its own header. Sabotage rows S443/S444.
rc_out="$("$TIMEOUT_BIN" 1200 python3 "$SCRIPT_DIR/runcmp_check.py" "$PCREC" "$WORKDIR" "${CC:-gcc}" 2>&1)"
while IFS= read -r rc_line; do
    case "$rc_line" in
        "PASS: "*) ok "${rc_line#PASS: }" ;;
        "FAIL: "*) bad "${rc_line#FAIL: }" ;;
    esac
done <<EOF_RC
$rc_out
EOF_RC
if ! printf '%s\n' "$rc_out" | grep -q '^runcmp_check: '; then
    bad "[OPT-LITSCAN S4] runcmp_check.py did not run to completion: $(printf '%s' "$rc_out" | tail -3 | tr '\n' ' ')"
fi

# =========================================================================
# [OPT-LITSCAN S4 C3] THE CASELESS NECESSARY RUN (src/facts/req.c, the pair
# arm in src/gen/emit_dfa.c, runcmp.c's masked rows; abi 59;
# docs/design/literal_scan/litscan_s4.md §5.4, docs/spec/tuning.md §2.39)
# =========================================================================
# Answer-identity-preserving: a masked verify spelling a mask the fact does
# not carry, a pair block scanning one member, a search hoisted above the
# loop guard, a REQ_BYTE naming T and a non-canonical position are all
# invisible to an answer check on most subjects. reqcube_check.py reads
# each witness's facts from `--emit-facts` and holds the emitted blocks and
# stamps to them; see its own header. Sabotage rows S446-S455.
rq_out="$("$TIMEOUT_BIN" 1200 python3 "$SCRIPT_DIR/reqcube_check.py" "$PCREC" "$WORKDIR" "${CC:-gcc}" 2>&1)"
while IFS= read -r rq_line; do
    case "$rq_line" in
        "PASS: "*) ok "${rq_line#PASS: }" ;;
        "FAIL: "*) bad "${rq_line#FAIL: }" ;;
    esac
done <<EOF_RQ
$rq_out
EOF_RQ
if ! printf '%s\n' "$rq_out" | grep -q '^reqcube_check: '; then
    bad "[OPT-LITSCAN S4 C3] reqcube_check.py did not run to completion: $(printf '%s' "$rq_out" | tail -3 | tr '\n' ' ')"
fi

# =========================================================================
# [walk-cap-edge] THE WALK MACRO's SIZE-CAP EDGE, both arms' stamps pinned
# (review r415 F14, main's ruling (a): the cap counts the bytes actually
# emitted, limits.md §8.1, so the macro's text can move a pattern near a cap
# onto rung 4b; tuning.md §2.43¶3c, limits.md §8.4¶4a). At the shipped caps,
# with the NON-default --window-search-width=4095, this pattern ships the
# size-cap VM by default (the macro's bytes put the DFA over the code cap)
# and the DFA under --memfn=no-walk-vector; under --size-cap=refuse the
# default is refused and the deny compiles. A red here means the edge moved
# (the macro's text, a cap or the DFA's size changed): re-aim the count with
# the reason, never drop the pin. Compiles in well under a second.
wce_pat='(?:[aeiou0-9_][A-Z]){1357}\s'
wce_st() { grep -E '^#define RX_(ENGINE|ENGINE_SEL|VM_PREFILTER) ' "$1" | tr '\n' ';'; }
wce_bad=""
mkdir -p "$WORKDIR/wce_n" "$WORKDIR/wce_o"
if ! "$TIMEOUT_BIN" 60 "$PCREC" -p rx --window-search-width=4095 -o "$WORKDIR/wce_n/a.c" --pattern "$wce_pat" 2>/dev/null; then
    wce_bad="$wce_bad the default did not compile;"
elif [ "$(wce_st "$WORKDIR/wce_n/a.c")" != '#define RX_ENGINE "vm";#define RX_ENGINE_SEL "size-cap-retry";#define RX_VM_PREFILTER "none";' ]; then
    wce_bad="$wce_bad the default is not the size-cap VM ($(wce_st "$WORKDIR/wce_n/a.c"));"
fi
if ! "$TIMEOUT_BIN" 60 "$PCREC" -p rx --window-search-width=4095 --memfn=no-walk-vector -o "$WORKDIR/wce_o/a.c" --pattern "$wce_pat" 2>/dev/null; then
    wce_bad="$wce_bad the deny did not compile;"
elif [ "$(wce_st "$WORKDIR/wce_o/a.c")" != '#define RX_ENGINE "dfa";#define RX_ENGINE_SEL "selected";' ]; then
    wce_bad="$wce_bad the deny is not the selected DFA ($(wce_st "$WORKDIR/wce_o/a.c"));"
fi
if "$TIMEOUT_BIN" 60 "$PCREC" -p rx --window-search-width=4095 --size-cap=refuse -o "$WORKDIR/wce_n/r.c" --pattern "$wce_pat" 2>/dev/null; then
    wce_bad="$wce_bad --size-cap=refuse compiled the default;"
fi
if ! "$TIMEOUT_BIN" 60 "$PCREC" -p rx --window-search-width=4095 --size-cap=refuse --memfn=no-walk-vector -o "$WORKDIR/wce_o/r.c" --pattern "$wce_pat" 2>/dev/null; then
    wce_bad="$wce_bad --size-cap=refuse refused the deny;"
fi
if [ -n "$wce_bad" ]; then
    bad "[walk-cap-edge]$wce_bad"
else
    ok "[walk-cap-edge] at the shipped caps the walk macro moves $wce_pat (width 4095) to rung 4b (vm, size-cap-retry, no prefilter); the deny keeps the DFA; --size-cap=refuse refuses the default and compiles the deny"
fi

# ---- [K290] the range test is the FIRST reader of the caller's start --------
# match_api.md §3.1¶6. A pre-check for a necessary text runs `pos + K < n`,
# which wraps for a start near SIZE_MAX, so in both default search bodies the
# test stands before it, and once. No answer can show a late test (it still
# returns 0), only a sanitizer, so the order is held here. Witnesses: one scan body, one attempt body, both with a pre-check,
# and (r453 F3) the moving-group pattern whose `_match` reaches the pre-check through `<p>__span` with the caller's own pos
# (SIZE_MAX - k read the heap before K290): there the test is held in `rx__span`.
for k290pat in 'foo\d+' '(?m)^foobar' '(?m:^)([^\n ]{2,})?(\W{2}|ab{2}\b)*(b)(?=a)'; do
    k290bad=""
    k290fn=rx_search k290eng=
    case "$k290pat" in *'(?=a)') k290fn=rx__span k290eng=--engine=dfa ;; esac
    if ! "$TIMEOUT_BIN" 60 "$PCREC" -p rx --features all $k290eng -o "$WORKDIR/k290.c" --pattern "$k290pat" 2>/dev/null; then
        k290bad=" did not compile"
    else
        body "$WORKDIR/k290.c" "$k290fn" "$WORKDIR/k290.body"
        k290n="$(grep -c 'if (search_from > subject_length) return 0;' "$WORKDIR/k290.body")"
        k290first="$(sed 1d "$WORKDIR/k290.body" | grep 'search_from' | grep -v '^[[:space:]]*[/*]' | head -n 1)"
        grep -q 'rx_reqrun(' "$WORKDIR/k290.body" || k290bad="$k290bad the witness has no pre-check;"
        [ "$k290n" = 1 ] || k290bad="$k290bad $k290n range tests, not 1;"
        [ "$k290first" = "    if (search_from > subject_length) return 0;" ] ||
            k290bad="$k290bad the first reader of the start is '$k290first';"
    fi
    if [ -n "$k290bad" ]; then bad "[K290] $k290pat:$k290bad"
    else ok "[K290] $k290pat: one range test, before every other reader of the start"; fi
done

echo
echo "== Summary =="
echo "checks passed: $pass"
echo "checks failed: $fail"
if [ $((pass + fail)) -eq 0 ]; then
    echo "codegen: NO CHECKS RAN" >&2; exit 1
fi
[ "$fail" -eq 0 ] && exit 0
exit 1
