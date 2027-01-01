#!/usr/bin/env bash
# tests/codegen/run_landmark_walk.sh — [LANDWALK] stage 1 (lane p1build): the
# `landmark-walk` LOCATE row's STRUCTURAL checks (docs/spec/tuning.md §2.54),
# the facts a `.rxt` answer cannot see because the row is answer-identical by
# construction (tests/landwalk/landwalk.rxt holds the answers):
#
#   §1 NAMED WITNESSES, one per admission row: the expected `RX_DFA_SCAN`
#      written here (never read off the row), and for a walk its own text
#      (`lmwalk_reach`, the reach guard) present, for any other scan absent;
#   §2 THE DENY, both directions: under `-fno-landmark-walk` (and under
#      `--harness=no-anchored-dfa`, whose machine the walk runs) a walk witness reads
#      `"unanchored"` with no walk text, and a declining witness is
#      BYTE-IDENTICAL to its default artifact (the deny is masked out of
#      `rx_info.flags` and moves nothing else);
#   §3 THE REACH GUARD, as a cost: a subject of landmarks every one of which
#      starts an anchored run to the subject's end; the steps a search takes
#      (a count, never a time) grow linearly from n to 4n landmarks, and (the
#      control) quadratically once the guard is cut out of the artifact's text.
#   §4 the measurement card (tests/landwalk/card_lwalk.sh) builds and runs
#      in its smoke form (never a timing);
#   §5 THE ROTATED WALK (R-70, R-71, R-72, tuning.md §2.66; D258): ON by
#      default, the walk's byte loop is one `#if` block, gcc's arm
#      `if (__builtin_expect(C, 1)) do pos++; while (C);`, the other
#      `while (C) pos++;`; forced the rotated line alone, denied the plain one
#      (the text before R-70); no other byte loop is rotated or moved. THE
#      SHAPE CHECK of the owner's note (pffind.c pf_walk_use; S6074).
#
# The size-cap rung `drop-landmark-walk` is tests/codegen/run_fallback_table.sh's
# (seq-lwdrop, seq-lwref, att-sclw).
#
# Usage: bash tests/codegen/run_landmark_walk.sh   (PCREC honoured)
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
export LC_ALL=C
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
CC="${CC:-gcc}"
. "$ROOT_DIR/tests/lib/timeout_bin.sh" >/dev/null
. "$ROOT_DIR/tests/lib/gen_timeout.sh"   # [K37] pcrec_run (its lever rule)
WORKDIR="$(mktemp -d "${TMPDIR:-/tmp}/landwalk.XXXXXX")"
trap 'rm -rf "$WORKDIR"' EXIT
pass=0; fail=0
ok()  { echo "PASS: $1"; pass=$((pass + 1)); }
bad() { echo "FAIL: $1" >&2; fail=$((fail + 1)); }
[ -x "$PCREC" ] || { echo "FAIL: landmark-walk: no compiler at $PCREC" >&2; exit 1; }

comp() {   # comp OUT FLAGS... -- the last argument is the pattern
    local out="$1"; shift
    pcrec_run "$PCREC" --features all -p rx -o - "$@" > "$out" 2>/dev/null
}
scan_of() { sed -n 's/^#define RX_DFA_SCAN "\(.*\)"$/\1/p' "$1"; }
has_walk() { grep -q 'size_t lmwalk_reach = search_from;' "$1"; }

# ---- §1 + §2: ENC EXPECT-SCAN ROW PATTERN (ROW: the admission row that
# decides it, `admitted/REQ_WHY` for a walk; documentation only, the trace build's
# LMWALK record is where the row is read) -----------------------------------
nwalk=0; ndecl=0
while IFS='|' read -r enc scan row pat; do
    [ -z "$enc" ] && continue
    fl=(); [ "$enc" = u ] && fl=(-e utf8)
    a="$WORKDIR/d.c"; n="$WORKDIR/n.c"; x="$WORKDIR/x.c"
    if ! comp "$a" "${fl[@]}" --pattern "$pat"; then bad "[witness] '$pat' ($enc) does not compile"; continue; fi
    got="$(scan_of "$a")"
    if [ "$scan" = landmark-walk ]; then
        if [ "$got" = landmark-walk ] && has_walk "$a"; then ok "[witness] '$pat' ($enc): \"landmark-walk\" with the walk text"
        else bad "[witness] '$pat' ($enc): \"$got\" (walk text $(has_walk "$a" && echo present || echo absent)); expected \"landmark-walk\" ($row)"; fi
        nwalk=$((nwalk + 1))
        # [K249] the walk's search proves its landmark's own byte and nothing
        # else, so the pre-check is declined only where no other byte is needed
        # (tuning.md §2.29); ROW's `admitted/VALUE` states which, by hand.
        # Where it is kept (`(?<=q)@(?:a|b)*z`: its bound is finite, so the handoff
        # row would take it but for the walk) it stands inside the walk, behind what the
        # failed landmarks have cost, and hands no start over.
        want="${row#admitted/}"
        why="$(sed -n 's/^#define RX_REQ_WHY "\(.*\)"$/\1/p' "$a")"
        hand="$(sed -n 's/^#define RX_REQ_HANDOFF "\(.*\)"$/\1/p' "$a")"
        kept="$(grep -c 'if (lmwalk_read > lmwalk_pays) {' "$a")"
        if [ "$why" = "$want" ] && [ "$hand" = none ] && [ "$kept" = "$([ "$want" = emitted ] && echo 1 || echo 0)" ]; then
            ok "[presence] '$pat' ($enc): RX_REQ_WHY \"$why\", $kept pre-check in the walk, no handoff"
        else bad "[presence] '$pat' ($enc): RX_REQ_WHY \"$why\", REQ_HANDOFF \"$hand\", $kept pre-check(s) in the walk; expected \"$want\", \"none\""; fi
        for deny in -fno-landmark-walk --harness=no-anchored-dfa; do
            comp "$n" "${fl[@]}" "$deny" --pattern "$pat" || { bad "[deny] '$pat' $deny does not compile"; continue; }
            g2="$(scan_of "$n")"
            if [ "$g2" != landmark-walk ] && ! has_walk "$n"; then ok "[deny] '$pat' ($enc) $deny: \"$g2\", no walk text"
            else bad "[deny] '$pat' ($enc) $deny: still \"$g2\" / walk text present"; fi
        done
    else
        if [ "$got" = "$scan" ] && ! has_walk "$a"; then ok "[witness] '$pat' ($enc): \"$scan\" ($row)"
        else bad "[witness] '$pat' ($enc): \"$got\"; expected \"$scan\" ($row), no walk text"; fi
        ndecl=$((ndecl + 1))
        comp "$x" "${fl[@]}" -fno-landmark-walk --pattern "$pat" || { bad "[deny] '$pat' does not compile denied"; continue; }
        if cmp -s "$a" "$x"; then ok "[deny] '$pat' ($enc): a declining pattern is byte-identical under -fno-landmark-walk"
        else bad "[deny] '$pat' ($enc): the deny moved a declining artifact"; fi
    fi
done <<'EOF'
b|landmark-walk|admitted/emitted|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}
u|landmark-walk|admitted/emitted|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}
b|landmark-walk|admitted/emitted|[a-z]+@x
b|landmark-walk|admitted/emitted|a+b
b|landmark-walk|admitted/emitted|(?<=q)@(?:a|b)*z
b|landmark-walk|admitted/emitted|[0-9]*aa[bc]
b|landmark-walk|admitted/dominated|[a-z]+@(?:[a-z]+@)*[a-z]+
b|landmark-walk|admitted/emitted|\b[a-z]+@x\b
b|landmark-walk|admitted/emitted|(?:ab|cd)+@x
u|landmark-walk|admitted/emitted|[a-zé]+@x
u|landmark-walk|admitted/emitted|[^@ ]+@x
b|unanchored|finisher-dfa|a+\Kb
b|landmark-walk|admitted/emitted|([a-z]+)@x
b|unanchored|finisher-dfa (a VM hybrid's prefilter)|([a-z]+?)([a-z]*)@x
b|attempt|anchored scan (\G)|\Ga+b
b|unanchored|g1/gstart (\G in a {0} body)|[a-z]+@x(?:\G){0}
b|unanchored|g1/gstart (\G in a {0} body, the prefix head)|(?:\G){0}[a-z]+@x
b|unanchored|g1/gstart (\G in a named group in DEFINE)|[a-z]+@x(?(DEFINE)(?<g>y\G))
b|unanchored|g1/gstart (\G in an alternation in a repeat)|[a-z]+@x(?:(y|\G)+){0}
b|unanchored|g1/gstart (\G after a class)|[a-z]+@x(?:[yz]\G){0}
b|unanchored|branches|ab|cd
b|unanchored|exclusion|a.*b@c
b|unanchored|next-landmark/handoff|[a-z]{2,5}@x
b|unanchored|rarity|[^@]+@x
b|unanchored|narrow-place (D257, temporary)|([aeiou])[bcdfg][hjklm][npqrs][tvwxz][AEIOU][BCDFG][HJKLM][NPQRS][TVWXZ]
b|unanchored|rarity|x*@y
b|unanchored|rarity|[a-z]+\d
u|unanchored|rarity (no utf8 byte prior)|a+b
u|unanchored|rarity (no utf8 byte prior)|(*UCP)a\sb
b|rev-end|outranked by rev-end|[a-z]+@x$
EOF
# K35: the populations are counted, so a list that silently loses its walks
# (or its declines) is a failure, not a smaller pass.
[ "$nwalk" -ge 10 ] && ok "[floor] $nwalk walk witnesses (floor 10)" || bad "[floor] $nwalk walk witnesses, floor 10"
[ "$ndecl" -ge 18 ] && ok "[floor] $ndecl declining witnesses (floor 18)" || bad "[floor] $ndecl declining witnesses, floor 18"

# ---- §3 the reach guard as a cost ------------------------------------------
# Judged by the growth of a COUNT, which no busy or fast machine can move: the
# basic blocks of the emitted C that one search over n and over 4n landmarks
# enters (gcc -fsanitize-coverage=trace-pc). The bytes `memchr` reads are not in
# it: each landmark's search stops at the next one, and the test for the needed
# byte runs once a call. The guarded walk is linear (x4), the unguarded one quadratic
# (x16); the line between them is x8. THE CONTROL builds the same artifact with the
# guard disarmed in its text and must be over the line: if it is not, the
# witness no longer reaches the guard and this cell certifies nothing. The cut
# is the one place that moves the guard's bound, which every form of the guard
# reads. The text ends in the needed byte (a space no match can use): without
# it the needed-byte test (D232) answers first and hides the guard.
# TWO CELLS, one for each form the guard is written in: with the needed-byte
# test's own cost account beside it (`lmwalk_pays`), and without. Each cell
# asserts its form, so neither can move onto the other unseen (r367 F1).
guard='lmwalk_reach = scan_position;'
cat > "$WORKDIR/reach.c" <<'DRIVER'
#include <stdio.h>
#include <stdlib.h>
#include LWART
static volatile unsigned long blocks;   /* volatile: gcc takes its own callback to touch nothing */
__attribute__((no_sanitize_coverage)) void __sanitizer_cov_trace_pc(void) { blocks = blocks + 1; }
__attribute__((no_sanitize_coverage)) int main(int argc, char **argv) {
    size_t n = argc > 1 ? strtoul(argv[1], 0, 10) : 0;
    unsigned char *s = malloc(2 * n + 1);
    if (!s) return 2;
    for (size_t i = 0; i < n; i++) { s[2 * i] = 'a'; s[2 * i + 1] = '@'; }
    s[2 * n] = ' ';
    ptrdiff_t caps[1][2];
    blocks = 0;
    if (rx_search(s, 2 * n + 1, 0, caps) != 0) return 3;
    printf("%lu\n", blocks);
    return 0;
}
DRIVER
reach_growth() {   # $1 = artifact .c, $2 = label -> "b1 b2", the blocks of one search at n and 4n
    "$TIMEOUT_BIN" 120 "$CC" -O1 -fsanitize-coverage=trace-pc -DLWART="\"$1\"" -o "$WORKDIR/reach_$2" "$WORKDIR/reach.c" 2>"$WORKDIR/reach_$2.log" || return 1
    local a b
    a="$("$TIMEOUT_BIN" 30 "$WORKDIR/reach_$2" 2000)" || return 1
    b="$("$TIMEOUT_BIN" 30 "$WORKDIR/reach_$2" 8000)" || return 1
    # fewer blocks than landmarks is a build without the instrumentation, never a fast search
    [ "$a" -ge 2000 ] && [ "$b" -ge 8000 ] || { echo "only $a and $b blocks counted" > "$WORKDIR/reach_$2.log"; return 1; }
    echo "$a $b"
}
while IFS='|' read -r form pat; do
if "$TIMEOUT_BIN" 60 "$PCREC" --features all -p rx -o "$WORKDIR/g.c" --pattern "$pat" 2>/dev/null; then
    if grep -q lmwalk_pays "$WORKDIR/g.c"; then have=needed-byte; else have=plain; fi
    if [ "$have" = "$form" ]; then ok "[reach $form] '$pat' writes the guard in this form"
    else bad "[reach $form] '$pat' writes the guard in the $have form: this cell no longer holds its own"; fi
    if g="$(reach_growth "$WORKDIR/g.c" guarded)"; then
        read -r t1 t2 <<< "$g"
        if [ "$t2" -lt $((8 * t1)) ]; then ok "[reach $form] 2,000 -> 8,000 landmarks, no match: $t1 -> $t2 blocks (under x8: linear)"
        else bad "[reach $form] 2,000 -> 8,000 landmarks: $t1 -> $t2 blocks (x8 or more): the reach guard does not hold the walk linear"; fi
    else
        bad "[reach $form] the witness did not build, or did not answer no match: $(head -3 "$WORKDIR/reach_guarded.log" 2>/dev/null)"
    fi
    # the control: the case is reached only if taking the guard out of the text makes the growth quadratic
    if [ "$(grep -cF "$guard" "$WORKDIR/g.c")" != 1 ]; then
        bad "[reach $form] control: the artifact does not hold the guard line '$guard' exactly once"
    else
        sed 's/lmwalk_reach = scan_position;/(void)scan_position;/' "$WORKDIR/g.c" > "$WORKDIR/u.c"
        if u="$(reach_growth "$WORKDIR/u.c" unguarded)"; then
            read -r u1 u2 <<< "$u"
            if [ "$u2" -ge $((8 * u1)) ]; then ok "[reach $form] control, reached: with the guard cut out $u1 -> $u2 blocks (x8 or more)"
            else bad "[reach $form] control: with the guard cut out $u1 -> $u2 blocks (under x8): the witness no longer reaches the guard"; fi
        else
            bad "[reach $form] control: the cut artifact did not build or run"
        fi
    fi
else
    bad "[reach $form] the witness does not compile"
fi
done <<'EOF'
needed-byte|[a-z]+@(?:[a-z]+@)*[a-z]+[ ]
plain|[a-z]+@(?:[a-z]+@)*[0-9]
EOF

# ---- §4 the measurement card builds and runs (smoke: never a timing) ------
if PCREC="$PCREC" CC="$CC" TMPDIR="$WORKDIR" bash "$ROOT_DIR/tests/landwalk/card_lwalk.sh" --smoke \
        -o "$WORKDIR/card.tsv" 2>"$WORKDIR/card.log" \
   && [ "$(grep -c '^lwalk	lwhit	' "$WORKDIR/card.tsv")" = 6 ] \
   && grep -q '^lwalk	lwcall	' "$WORKDIR/card.tsv"; then
    ok "[card] tests/landwalk/card_lwalk.sh --smoke: six lwhit rows and lwcall"
else
    bad "[card] tests/landwalk/card_lwalk.sh --smoke did not produce its rows"; cat "$WORKDIR/card.log" >&2
fi

# ---- §5 THE ROTATED WALK (R-70, R-71, R-72, tuning.md §2.66; D258) ----
# THE SHAPE CHECK of the owner's note (R-70 R-8: "Add notes around that loop
# code if it passes so it doesn't get edited away in the future"; the note
# itself is at memfn/src/pffind.c pf_walk_use). R-72: ON BY DEFAULT. Where
# pcrec states the hit stream (mf_site.hit_stream: the LMHIT site only), the
# DEFAULT text holds the landmark walk's byte loop over its table as ONE
# five-line block, exactly once:
#     #if defined(__GNUC__) && !defined(__clang__)
#         if (__builtin_expect(C, 1)) do pos++; while (C);
#     #else
#         while (C) pos++;
#     #endif
# (one text for every compiler, D252: gcc reads the hinted rotated loop R-71
# timed, clang and the rest the plain one). FORCED (`--memfn=walk-rotated`)
# the rotated line alone, no `#if`; DENIED (`--memfn=no-walk-rotated`) the
# plain line alone, the text before R-70; each is the default with the block
# written as that one line and differs in nothing else; the deny wins over
# the force. Every other byte loop of the same text (the DFA prefilter's, the
# VM hat's) and a landmark found by memchr carry no rotation and no `#if`,
# by default, forced or denied. The texts are written here, never read off
# the kit. Planted: S6074 (the hint or the rotation dropped from the default).
LMC='landmark_position < subject_length && !rx_landmark_bytes[subject[landmark_position]]'
ROT="        if (__builtin_expect($LMC, 1)) do landmark_position++; while ($LMC);"
PLAIN="        while ($LMC) landmark_position++;"
IFL='#if defined(__GNUC__) && !defined(__clang__)'
nblock() {   # nblock FILE: how many times the five-line default block stands in FILE
    awk -v i="$IFL" -v r="$ROT" -v p="$PLAIN" '
        { l[NR] = $0 }
        END { n = 0; for (k = 1; k + 4 <= NR; k++)
                  if (l[k] == i && l[k+1] == r && l[k+2] == "#else" && l[k+3] == p && l[k+4] == "#endif") n++
              print n }' "$1"
}
to_block() {   # to_block LINE FILE: FILE with each line equal to LINE written as the default block
    awk -v x="$1" -v i="$IFL" -v r="$ROT" -v p="$PLAIN" \
        '$0 == x { print i; print r; print "#else"; print p; print "#endif"; next } { print }' "$2"
}
while IFS='|' read -r kind fl pat; do
    [ -z "$kind" ] && continue
    a="$WORKDIR/r_d.c"; f="$WORKDIR/r_f.c"; n="$WORKDIR/r_n.c"; fn="$WORKDIR/r_fn.c"
    read -r -a fla <<< "$fl"
    if ! comp "$a" "${fla[@]}" --pattern "$pat" || ! comp "$f" "${fla[@]}" --memfn=walk-rotated --pattern "$pat" ||
       ! comp "$n" "${fla[@]}" --memfn=no-walk-rotated --pattern "$pat" ||
       ! comp "$fn" "${fla[@]}" --memfn=walk-rotated,no-walk-rotated --pattern "$pat"; then
        bad "[rotated $kind] '$pat' ($fl) does not compile"; continue
    fi
    if cmp -s "$n" "$fn"; then ok "[rotated $kind] '$pat' ($fl): the deny wins over the force"
    else bad "[rotated $kind] '$pat' ($fl): --memfn=walk-rotated,no-walk-rotated is not the deny's text"; fi
    if [ "$kind" = walk ]; then
        if [ "$(nblock "$a")" = 1 ] && [ "$(grep -cxF "$ROT" "$a")" = 1 ] && [ "$(grep -cxF "$PLAIN" "$a")" = 1 ] &&
           [ "$(grep -cxF "$IFL" "$a")" = 1 ]; then
            ok "[rotated walk] '$pat' ($fl): by default the walk's loop is the #if block, hinted and rotated for gcc, plain else (ON by default)"
        else bad "[rotated walk] '$pat' ($fl): the default artifact does not hold the #if block (rotated, hinted, #else plain) exactly once"; fi
        if [ "$(grep -cxF "$ROT" "$f")" = 1 ] && ! grep -qxF "$PLAIN" "$f" && ! grep -qxF "$IFL" "$f"; then
            ok "[rotated walk] '$pat' ($fl): forced, the rotated hinted loop alone for every compiler"
        else bad "[rotated walk] '$pat' ($fl): --memfn=walk-rotated does not hold the rotated loop alone exactly once"; fi
        if [ "$(grep -cxF "$PLAIN" "$n")" = 1 ] && ! grep -qF 'do landmark_position++;' "$n" && ! grep -qxF "$IFL" "$n"; then
            ok "[rotated walk] '$pat' ($fl): denied, the plain loop alone (the text before R-70)"
        else bad "[rotated walk] '$pat' ($fl): --memfn=no-walk-rotated does not hold the plain loop alone exactly once"; fi
        to_block "$ROT" "$f" > "$WORKDIR/r_xf.c"; to_block "$PLAIN" "$n" > "$WORKDIR/r_xn.c"
        if cmp -s "$WORKDIR/r_xf.c" "$a" && cmp -s "$WORKDIR/r_xn.c" "$a"; then
            ok "[rotated walk] '$pat' ($fl): the block is the only difference from the force and from the deny"
        else bad "[rotated walk] '$pat' ($fl): the default, the force or the deny differ in more than the walk's loop"; fi
    else
        if ! grep -qE 'do [a-z_]+\+\+; while \(' "$a" "$f" && ! grep -qxF "$IFL" "$a"; then
            ok "[rotated $kind] '$pat' ($fl): no rotated loop and no #if, by default or forced"
        else bad "[rotated $kind] '$pat' ($fl): a byte loop is rotated (or an #if written) where pcrec states no hit stream"; fi
        if grep -qE "^ *while \([a-z_]+ < subject_length && !rx_[a-z_]+\[subject\[[a-z_]+\]\]\) [a-z_]+\+\+;$" "$a"; then
            ok "[rotated $kind] '$pat' ($fl): the plain table loop is there (the witness reaches a byte loop)"
        elif [ "$kind" = memchr ]; then ok "[rotated memchr] '$pat' ($fl): no table loop at the landmark"
        else bad "[rotated $kind] '$pat' ($fl): no table loop: the witness no longer reaches the loop it guards"; fi
        if cmp -s "$a" "$f" && cmp -s "$a" "$n"; then ok "[rotated $kind] '$pat' ($fl): the lever and the deny move nothing"
        else bad "[rotated $kind] '$pat' ($fl): --memfn=walk-rotated or its deny moves an artifact with no landmark byte loop"; fi
    fi
done <<'EOF'
walk||\p{Lowercase}+\p{Uppercase}
walk|--no-captures -i|(?:a+)+b
walk|-e utf8|(?:^|b)[a-c]+\d
walk||[0-9]*aa[bc]
pf||\d[a-z]+\d
vmhat|--engine=vm|[a-c]x(?=y)
memchr||[a-c][0-9]+z
EOF

echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" -eq 0 ]
