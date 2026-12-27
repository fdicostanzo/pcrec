#!/usr/bin/env bash
# tests/compound/run_shell_checks.sh -- [COMPOUND] B4: the shell's structural
# facts no answer check can see (docs/design/compound.md §A.5, §A.8, §A.14;
# sabotage rows CMP-7, CMP-16, CMP-18).
#
#   (1) THE CALL-SITE TABLE EMITS ONLY WHAT THE CALLEE CAN RETURN (§A.14,
#       CMP-18): a split compound's parts are DFA, guards-off, check-clear, so
#       every part call is handled by rows 1, 2 and 8 alone -- one `r > 0`
#       line and one dead trap per call, no give-up, internal, utf, startpos
#       or unset-variable line. Counted against the number of part calls in
#       the controller text, so a row that stopped being emitted fails too.
#   (2) THE NAMESPACE RESERVATION TABLE (§A.5, cli.md §1.6¶2, CMP-16): a `-p`
#       containing `__` is refused (row `parts`), a `-p` beginning with the
#       lever's reserved prefix is refused (row `harness-lever`), and the
#       control `a_f` compiles.
#   (3) `drop-compound` (§A.8, limits.md §8.4¶1a, CMP-7): under a cap between
#       the witness's plain and compound sizes (the midpoint of the two sizes
#       the compiler itself MEASURES, so the witness keeps bracketing the cap
#       as either moves) the plain artifact ships, stamping `"none"`,
#       identical to the lever's output past that stamp, with the note naming
#       the drop; under `--size-cap=refuse` (the rung is degrading) the same
#       compile is refused.
#   (4) THE SPAN-HEAD LEVER (R-45; r36 G10, r37 H8): `--harness=span-head=N`'s
#       strict value parse (a sign, a space, an empty value, a trailing byte
#       and one past the top refused) and the forwarded value, read at ONE
#       absolute anchor (head 8 renders `_j = 8; for (`); S3286, S3302, S3303,
#       S3312 (the CLI's stored span head + 2; r38 J5), S3321 (the largest head
#       refused by a MAX - 1 bound; r39 K10, its own call's stderr printed).
# Env: PCREC, PCREC_HARNESS, CC, KEEP=1.
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
HARNESS="${PCREC_HARNESS:-$(dirname "${PCREC:-$ROOT_DIR/build/pcrec}")/pcrec-harness}"
CC="${CC:-gcc}"
. "$ROOT_DIR/tests/lib/gen_timeout.sh"   # [K37] pcrec_run
. "$ROOT_DIR/tests/lib/lib_srcs.sh"
W="$(mktemp -d "${TMPDIR:-/tmp}/pcrec-shell.XXXXXX")"
[ "${KEEP:-0}" = 1 ] || trap 'rm -rf "$W"' EXIT
pass=0; fail=0
ok()  { echo "PASS: $*"; pass=$((pass + 1)); }
bad() { echo "FAIL: $*"; fail=$((fail + 1)); }
WIT='^\s+|\s+$'
stamp() { sed -n "s/^#define RX_$1 \"\(.*\)\"\$/\1/p" "$2" | head -1; }

# ---- (1) the call-site rows ---------------------------------------------------
pcrec_run "$PCREC" --features all -p rx -o "$W/c.c" --pattern "$WIT" 2>"$W/c.err" \
    || bad "(1) the witness '$WIT' did not compile: $(head -1 "$W/c.err")"
if [ -s "$W/c.c" ]; then
    [ "$(stamp COMPOUND "$W/c.c")" = split ] \
        || bad "(1) the witness '$WIT' stamps '$(stamp COMPOUND "$W/c.c")', not \"split\": the check measures nothing"
    # the controller: everything after the last part's text, i.e. after the
    # last `rx__q_` DEFINITION; a part call is a line calling rx__<role>_search.
    ncall=$(grep -cE '^ *(int r = |int r = )rx__[a-z0-9]+_search\(' "$W/c.c")
    nsucc=$(grep -cE '^ *if \(r > 0\)' "$W/c.c")
    ntrap=$(grep -cE '^ *if \(r < 0\) __builtin_trap\(\);$' "$W/c.c")
    nover=$(grep -cE '^ *if \(r (>= PCREC_ERR_FLOOR|== PCREC_ERR_(INTERNAL|UTF|STARTPOS|UNSET_VAR))' "$W/c.c")
    if [ "$ncall" -ge 4 ] && [ "$nsucc" -eq "$ncall" ] && [ "$ntrap" -eq "$ncall" ] && [ "$nover" -eq 0 ]; then
        ok "(1) $ncall part calls, each handled by rows 1, 2 and 8 alone ($nsucc success lines, $ntrap dead traps, 0 rows the DFA callee cannot return)"
    else
        bad "(1) $ncall part calls (floor 4: F and Q in _search, F in _match and _match_caps): $nsucc success lines, $ntrap traps, $nover rows a DFA guards-off callee cannot return"
    fi
fi

# ---- (2) the namespace table ----------------------------------------------------
for row in "a__f|parts|__" "pcrec_harness_x|harness-lever|reserved"; do
    pfx="${row%%|*}"; rest="${row#*|}"; name="${rest%%|*}"; word="${rest#*|}"
    if pcrec_run "$PCREC" --features all -p "$pfx" -o "$W/n.c" --pattern "$WIT" 2>"$W/n.err"; then
        bad "(2) -p $pfx compiled: the namespace row '$name' does not refuse it"
    elif grep -q "$word" "$W/n.err"; then
        ok "(2) -p $pfx refused by row '$name': $(head -1 "$W/n.err")"
    else
        bad "(2) -p $pfx refused, but not by row '$name': $(head -1 "$W/n.err")"
    fi
done
pcrec_run "$PCREC" --features all -p a_f -o "$W/n.c" --pattern "$WIT" 2>"$W/n.err" \
    && ok "(2) control: -p a_f compiles" \
    || bad "(2) control: -p a_f refused: $(head -1 "$W/n.err")"

# ---- (3) drop-compound ------------------------------------------------------------
# One reference compiler with a built-in cap far below the witness; the cap is
# then RAISED per compile (--max-emit-bytes is raise-only), so every cap below
# is read off the compiler's own measure: N_p, the plain artifact's size (the
# figure a degrade compile at the floor refuses with, the compound having been
# dropped first), N_c, the compound's (what --size-cap=refuse quotes at N_p+1).
# All under -fno-one-pass-caret: searched in one pass the plain artifact is another
# one, larger, and the size of the refusal would not be its size.
lsrcs=$(pcrec_lib_srcs "$ROOT_DIR" | tr '\n' ' ')
size_of() { sed -n 's/^pcrec: pattern too large: \([0-9]*\) bytes.*/\1/p' "$1" | head -1; }
# shellcheck disable=SC2086
if "$CC" -O1 -std=gnu11 -I"$ROOT_DIR/lib" -I"$ROOT_DIR/src" -DPCREC_MAX_EMIT_BYTES=1000 \
        -o "$W/pcrec_low" "$ROOT_DIR/cli/main.c" $lsrcs 2>"$W/low.err"; then
    low() { pcrec_run "$W/pcrec_low" --features all -fno-one-pass-caret -p rx "$@" --pattern "$WIT"; }
    low -o "$W/x.c" 2>"$W/np.err"; np=$(size_of "$W/np.err")
    low --size-cap=refuse --max-emit-bytes=$(( ${np:-0} + 1 )) -o "$W/x.c" 2>"$W/nc.err"
    nc=$(size_of "$W/nc.err")
    if [ -n "$np" ] && [ -n "$nc" ] && [ "$nc" -gt "$np" ]; then
        cap=$(( (np + nc) / 2 ))
        # the lever's plain artifact (the default build's: a cap is raise-only,
        # so it differs from the low build's only in RX_MAX_EMIT_BYTES)
        mkdir -p "$W/p" "$W/d"     # one basename: the .c includes its .h by name
        pcrec_run "$HARNESS" --harness=no-compound --features all -fno-one-pass-caret -p rx \
            -o "$W/p/rx.c" --pattern "$WIT" 2>/dev/null
        if low --max-emit-bytes=$cap -o "$W/d/rx.c" 2>"$W/d.err"; then
            norm() { sed -e 's/^#define RX_COMPOUND ".*"$/#define RX_COMPOUND/' \
                         -e 's/^#define RX_MAX_EMIT_BYTES [0-9]*$/#define RX_MAX_EMIT_BYTES/' "$1"; }
            if [ "$(stamp COMPOUND "$W/d/rx.c")" = none ] && cmp -s <(norm "$W/d/rx.c") <(norm "$W/p/rx.c") \
                    && grep -q 'dropped the compound' "$W/d.err"; then
                ok "(3) under a cap of $cap (plain $np, compound $nc, the compiler's measure) the plain artifact ships: \"none\", the lever's text past the two cap-dependent stamps, the note names the drop"
            else
                bad "(3) under a cap of $cap the compile shipped '$(stamp COMPOUND "$W/d/rx.c")', not the plain artifact, or no note named the drop"
            fi
        else
            bad "(3) under a cap of $cap (plain $np, compound $nc) the compile was REFUSED: drop-compound did not fire: $(head -1 "$W/d.err")"
        fi
        if low --size-cap=refuse --max-emit-bytes=$cap -o "$W/r.c" 2>/dev/null; then
            bad "(3) --size-cap=refuse shipped an over-cap compound's plain artifact: drop-compound is degrading and the switch denies it"
        else
            ok "(3) --size-cap=refuse refuses the over-cap compound at $cap (the rung is degrading)"
        fi
        low --max-emit-bytes=$(( nc + 1 )) -o "$W/u.c" 2>/dev/null
        [ "$(stamp COMPOUND "$W/u.c")" = split ] \
            && ok "(3) control: under a cap above $nc the compound ships" \
            || bad "(3) control: under a cap above $nc the compound did not ship"
    else
        bad "(3) the compiler's own sizes do not bracket a cap: plain '${np:-?}', compound '${nc:-?}' (np.err: $(head -1 "$W/np.err"))"
    fi
else
    bad "(3) the low-cap reference compiler failed to build: $(head -1 "$W/low.err")"
fi

# ---- (4) the span-head lever's strict value parse ----------------------------------
# [MEMFN] R-45 (review r36 G10), moved here from tests/cli/run_cli_tests.sh (lane
# formsfence: the lever fence allows the spelling only under tests/compound/): the
# plain-decimal-digits, 0..4095 parse, pinned on the harness build's
# `--harness=span-head=N` (the tester's spelling of the kit's `span-head=N`). Each
# refused spelling is refused with the option's own text; the accepted ones compile.
# Sabotage S3286 (the CLI's parse accepting an empty value) is detected here.
for v in -0 +8 " 8" 4096 "" 8x; do
    werr="$(pcrec_run "$HARNESS" -p rx "--harness=span-head=$v" -o "$W/sh.c" --pattern a 2>&1 >/dev/null)"; wrc=$?
    if [ "$wrc" -ne 0 ] && printf '%s' "$werr" | grep -q "^pcrec: --harness=span-head= wants a head of 0\.\.4095 positions"; then
        ok "(4) --harness=span-head='$v' is refused"
    else
        bad "(4) --harness=span-head='$v' was not refused with the option's text (rc $wrc): $werr"
    fi
done
# The ACCEPTED rows assert the value FORWARDED to the kit (review r37 H8; the CLI stores n + 1,
# memfn_sites.c sends span_head - 1): the artifact at the spelling is compared with the artifact at
# the head it names, and with a KNOWN-DIFFERENT head. Those comparisons render both sides through the
# same CLI-store / sites-send pair, so they check the PARSE only (r38 J5); the VALUE check is the
# absolute grep below (`_j = 8; for (`), which goes red on a wrong forwarded head or a lost reach.
# `-o -` is load-bearing: with `-o FILE` every artifact differs through its #include line.
# Width 32: `08` names head 8 (a loop from position 8; head 7 and 9 differ); 4095 is past this
# width's reach, so it names the same artifact as 4094 (and 64) and differs from head 8.
SHPAT='[0-9a-f]{32}'
shart() { pcrec_run "$HARNESS" -p rx --features assertions,classes "--harness=span-head=$1" -o - --pattern "$SHPAT" 2>"$W/sh.err.$1"; }
a8="$(shart 8)"; a08="$(shart 08)"; a7="$(shart 7)"; a9="$(shart 9)"; a4095="$(shart 4095)"; a4094="$(shart 4094)"
if [ -n "$a8" ] && printf '%s' "$a8" | grep -q '_j = 8; for ('; then ok "(4) head 8 renders a loop from position 8 (the reach: the artifact reads the head)"
else bad "(4) --harness=span-head=8 renders no '_j = 8; for (' loop on $SHPAT: the forwarded head is wrong (an off-by-one in the CLI store or the sites send) or the lever's reach is lost; the comparisons below only check the parse"; fi
[ "$a08" = "$a8" ] && [ -n "$a08" ] && ok "(4) --harness=span-head=08 is accepted and forwards head 8 (artifact == head 8's)" \
    || bad "(4) --harness=span-head=08 does not give head 8's artifact: $(head -1 "$W/sh.err.08")"
{ [ "$a08" != "$a7" ] && [ "$a08" != "$a9" ] && [ -n "$a7" ] && [ -n "$a9" ]; } \
    && ok "(4) control: heads 7 and 9 give artifacts different from head 8's (the parse differs by value; the forwarded value is the grep above)" \
    || bad "(4) control: head 7 or 9 gives head 8's artifact: the forwarded-value row cannot fail"
[ -n "$a4095" ] && [ "$a4095" = "$a4094" ] && [ "$a4095" != "$a8" ] \
    && ok "(4) --harness=span-head=4095 is accepted and forwards a head past this width's reach (== head 4094, != head 8)" \
    || bad "(4) --harness=span-head=4095 is refused or forwards the wrong head: $(head -1 "$W/sh.err.4095")"

# ---- (5) K172: a harness lever reaches a `.rxt` compile as it reaches `--pattern`'s ----------------
# The `.rxt` path passed the emit input (the lever's only carrier) only when ONE lever was named by hand, so
# the others compiled silently WITHOUT the lever. Each row: a lever and a pattern it moves on `--pattern`
# (control: lever-on != lever-off there), then the same pattern in a `.rxt` block must move too, to the SAME
# bytes as `--pattern`'s modulo the target's name (`.name` normalised; -o in per-case dirs so the #include
# line agrees). Every output is deleted before its compile and all four compiles must exit 0 (the compiler
# leaves a pre-existing -o file in place on failure: a stale file would pass a "moved" compare, r166 CHECKS-2).
# WITNESS COUNT (r166 CHECKS-1): the rows arm-reach, no-min-width, mfind, run-tie-left and span-head=8
# are the K172 witnesses (a sixth, product, retired with its lever, U3 step 4c) (they go red on the pre-fix shape: a hand list naming walk_arms only); the three
# `restore=` rows are walk_arms guards, the one lever the old gate honoured, so they cannot detect K172.
# NOT byte-witnessed here: kit-proof and run-choice (each changes no byte by design), measures= (a trace-build channel only), and
# no-compound: observable on a `.rxt` compile since K175 (a `.rxt` target now makes the compound choice
# `--pattern` makes), and witnessed by section (6) below.
mkdir -p "$W/k172/a" "$W/k172/b" "$W/k172/c" "$W/k172/d"
k172norm() { sed 's/^\( *\.name = \)"[^"]*"/\1"N"/' "$1"; }
k172row() { # LEVER PATTERN [FEATURES]
    local L="$1" P="$2" f="--features ${3:-all}" d
    printf 'target rx = t\npattern %s\nname t\n' "$P" > "$W/k172/t.rxt"
    for d in a b c d; do rm -f "$W/k172/$d/x.c" "$W/k172/$d/x.h"; done
    if ! pcrec_run "$HARNESS" "--harness=$L" $f -p rx -o "$W/k172/a/x.c" --pattern "$P" 2>/dev/null \
       || ! pcrec_run "$HARNESS" $f -p rx -o "$W/k172/b/x.c" --pattern "$P" 2>/dev/null \
       || ! pcrec_run "$HARNESS" "--harness=$L" $f -o "$W/k172/c/x.c" "$W/k172/t.rxt" 2>"$W/k172/c.err" \
       || ! pcrec_run "$HARNESS" $f -o "$W/k172/d/x.c" "$W/k172/t.rxt" 2>/dev/null; then
        bad "(5) K172 --harness=$L: a compile of '$P' failed (rc != 0): $(head -1 "$W/k172/c.err" 2>/dev/null)"
    elif ! [ -s "$W/k172/a/x.c" ] || cmp -s "$W/k172/a/x.c" "$W/k172/b/x.c"; then
        bad "(5) K172 control: --harness=$L does not move '$P' on --pattern: the row measures nothing"
    elif cmp -s "$W/k172/c/x.c" "$W/k172/d/x.c"; then
        bad "(5) K172 --harness=$L is silently DROPPED by the .rxt compile of '$P' (artifact == lever-off's)"
    elif ! cmp -s <(k172norm "$W/k172/a/x.c") <(k172norm "$W/k172/c/x.c"); then
        bad "(5) K172 --harness=$L moves the .rxt artifact of '$P' to a DIFFERENT shape than --pattern's"
    else
        ok "(5) K172 --harness=$L on a .rxt compile moves the artifact to --pattern's bytes"
    fi
}
k172row arm-reach 'foo.*bar'
k172row no-min-width 'foo.*bar'
k172row mfind 'foo.*bar'
# (the `product` row retired with the lever itself: U3 step 4c, bc59ecf30, `--harness=product` is refused by every binary)
k172row run-tie-left 'a.*zqxzqx'
k172row restore=empty 'a(?:)*bc'
k172row restore=zero 'a(?=b)bcd'
k172row restore=rep '(?:abc){3}d'
k172row span-head=8 '[0-9a-f]{32}' assertions,classes

# ---- (5b) the same class one level down: a compound PART compile gets the caller's harness record ------------
# compound.c's part compiles passed `.harness = NULL` and forwarded walk_arms alone (a second hand list, r166
# CORRECT-2). `--harness=arm-reach` on a split compound must stamp a reach counter for EACH part (`__f`, `__q`)
# as it does for the shell; the old shape stamped the shell's alone.
for r in f q; do
    rm -f "$W/k172/p.c"
    if pcrec_run "$HARNESS" --harness=arm-reach --features all -p rx -o "$W/k172/p.c" --pattern '^\s+|\s+$' 2>/dev/null \
       && grep -q "RX_COMPOUND \"split\"" "$W/k172/p.c" \
       && grep -q "^unsigned long pcrec_harness_reach_rx__$r\[" "$W/k172/p.c"; then
        ok "(5b) K172 --harness=arm-reach reaches the compound's part '$r'"
    else
        bad "(5b) K172 --harness=arm-reach does not reach the compound's part '$r' (part compile dropped the lever)"
    fi
done

# ---- (6) K175: the compound choice is the PATTERN's, not the entry point's ----------------------------------
# An `.rxt` target compiled through the composer declined every compound (`defs || compose` gated the walk), so
# `^ab|c$` stamped "none" where `--pattern` stamps "split". Each k175row: the same pattern, same features, via
# `--pattern` and via a one-target `.rxt`, must carry the SAME compound stamp and the same bytes (modulo the
# name and #include line), and the stamp must be `split` (control: the row measures a compound at all).
# A target whose pattern CALLS a definition decides the split exactly as the inline spelling does: the part
# compiles take the parent's definition set (the same record, not none), so the target's `(?&d)` resolves in
# each part (below: the defined-target pair, and an unused-definition control).
mkdir -p "$W/k175/a" "$W/k175/b"
k175row() { # PATTERN
    local P="$1"
    printf 'target rx = t\npattern %s\nname t\n' "$P" > "$W/k175/t.rxt"
    rm -f "$W/k175/a/x.c" "$W/k175/a/x.h" "$W/k175/b/x.c" "$W/k175/b/x.h"
    if ! pcrec_run "$HARNESS" --features all -p rx -o "$W/k175/a/x.c" --pattern "$P" 2>/dev/null \
       || ! pcrec_run "$HARNESS" --features all -o "$W/k175/b/x.c" "$W/k175/t.rxt" 2>"$W/k175/b.err"; then
        bad "(6) K175 a compile of '$P' failed: $(head -1 "$W/k175/b.err" 2>/dev/null)"
    elif [ "$(stamp COMPOUND "$W/k175/a/x.c")" != split ]; then
        bad "(6) K175 control: --pattern '$P' does not stamp RX_COMPOUND split: the row measures no compound"
    elif [ "$(stamp COMPOUND "$W/k175/b/x.c")" != split ]; then
        bad "(6) K175 the .rxt compile of '$P' stamps RX_COMPOUND '$(stamp COMPOUND "$W/k175/b/x.c")' where --pattern stamps split"
    elif ! cmp -s <(k172norm "$W/k175/a/x.c") <(k172norm "$W/k175/b/x.c"); then
        bad "(6) K175 the .rxt compile of '$P' differs from --pattern's beyond the target's name"
    else
        ok "(6) K175 '$P': the .rxt compile and --pattern make the same compound choice (split), same bytes"
    fi
}
k175row '^ab|c$'
k175row '^\s+|\s+$'
# the harness lever reaches the compound a .rxt now admits (the lever row K172 could not witness)
printf 'target rx = t\npattern ^ab|c$\nname t\n' > "$W/k175/t.rxt"; rm -f "$W/k175/b/x.c" "$W/k175/b/x.h"
if pcrec_run "$HARNESS" --harness=no-compound --features all -o "$W/k175/b/x.c" "$W/k175/t.rxt" 2>/dev/null \
   && [ "$(stamp COMPOUND "$W/k175/b/x.c")" = forced-off ]; then
    ok "(6) K175 --harness=no-compound on a .rxt compile stamps forced-off"
else
    bad "(6) K175 --harness=no-compound on a .rxt compile does not stamp forced-off"
fi
# the intended difference, and its control
printf 'target rx = t\npattern ab\nname d\npattern ^(?&d)|c$\nname t\n' > "$W/k175/d.rxt"
printf 'target rx = t\npattern zz\nname d\npattern ^ab|c$\nname t\n' > "$W/k175/u.rxt"
# the defined-target pair: `define d = ab` from the .rxt and the inline DEFINE spelling are the same matcher,
# so both must stamp split (red before K175's part compiles took the parent's definitions: the .rxt said none)
rm -f "$W/k175/a/x.c" "$W/k175/a/x.h" "$W/k175/b/x.c" "$W/k175/b/x.h"
pcrec_run "$HARNESS" --features all -p rx -o "$W/k175/a/x.c" --pattern '^(?&d)|c$(?(DEFINE)(?<d>ab))' 2>/dev/null
pcrec_run "$HARNESS" --features all -o "$W/k175/b/x.c" "$W/k175/d.rxt" 2>/dev/null
if [ "$(stamp COMPOUND "$W/k175/a/x.c")" != split ]; then
    bad "(6) K175 control: the inline DEFINE spelling stamps '$(stamp COMPOUND "$W/k175/a/x.c")', want split"
elif [ "$(stamp COMPOUND "$W/k175/b/x.c")" != split ]; then
    bad "(6) K175 the .rxt target calling its definition stamps '$(stamp COMPOUND "$W/k175/b/x.c")' where the inline spelling stamps split"
else
    ok "(6) K175 a target calling a definition decides the split as the inline DEFINE spelling does (split both)"
fi
rm -f "$W/k175/b/x.c" "$W/k175/b/x.h"; pcrec_run "$HARNESS" --features all -o "$W/k175/b/x.c" "$W/k175/u.rxt" 2>/dev/null
[ "$(stamp COMPOUND "$W/k175/b/x.c")" = split ] \
    && ok "(6) K175 a file whose definitions the pattern never names does not decline" \
    || bad "(6) K175 a file with an unused definition stamps '$(stamp COMPOUND "$W/k175/b/x.c")', want split"

echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" -eq 0 ]
