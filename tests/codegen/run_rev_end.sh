#!/usr/bin/env bash
# tests/codegen/run_rev_end.sh — [OPT-REVEND] L2: the `rev-end` LOCATE row's
# STRUCTURAL checks (docs/design/locate_finish.md §5 L2; revend.md §9.1 item
# 3), the facts a `.rxt` answer cannot see because the row is
# answer-identical by construction:
#
#   §1 NAMED WITNESSES, one per tie arm and per decline, the expectation
#      written here (never read off the row): `RX_DFA_SCAN "rev-end"` and the
#      walk's own text (`revend_seed`), and the TIE TEXT by arm: none where a
#      match cannot end by consuming the final newline (`nl_last` false, or
#      `\z`'s one seed), the anchored run where the anchored machine exists
#      (`_match(&revend_ctx)`), the relocate to the composite where it does not
#      (`search_from = revend_start;`), and on a VM hybrid always the relocate
#      (an ENDSET never reaches the VM's verify-at, LR-S3);
#   §2 THE CORPUS, both directions of the deny: every distinct `pattern` line
#      under tests/ compiled default and `-fno-rev-end`. Where the default
#      artifact is not a walk the two are BYTE-IDENTICAL (a declining pattern
#      moves nothing); where it is, its text carries `revend_seed` and its
#      stamp reads `rev-end`, and the denied one carries neither. Populations
#      floored (K35).
#
# The stamp is checked against the TEXT, not against the row (the row is
# what is under test): `run_dfa_stamps.sh` holds `RX_DFA_SCAN "rev-end"` <=>
# the walk's loop over the whole corpus as its scan derivation; this file
# adds the arms and the deny's byte identity.
#
# Usage: bash tests/codegen/run_rev_end.sh   (PCREC, PROCS honoured)
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
export LC_ALL=C
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
. "$ROOT_DIR/tests/lib/timeout_bin.sh" >/dev/null
. "$ROOT_DIR/tests/lib/gen_timeout.sh"   # [K37] pcrec_run (its lever rule runs a --harness= call on pcrec-harness)
WORKDIR="$(mktemp -d "${TMPDIR:-/tmp}/revend.XXXXXX")"
trap 'rm -rf "$WORKDIR"' EXIT
pass=0; fail=0
ok()  { echo "PASS: $1"; pass=$((pass + 1)); }
bad() { echo "FAIL: $1" >&2; fail=$((fail + 1)); }
[ -x "$PCREC" ] || { echo "FAIL: rev-end: no compiler at $PCREC" >&2; exit 1; }

comp() {   # comp OUT FLAGS... -- PATTERN
    local out="$1"; shift
    pcrec_run "$PCREC" --features all -p rx -o - "$@" > "$out" 2>/dev/null
}
# D164 B3 (endmark.md §R.1) the walk has three TEXTS, one per form family:
# the two-seed loop (`denied`, `two-seed`, `overflow`, and a `\z` pin), the
# one-seed seed choice (`one-seed`) and the tagged walk's distance record
# (`tagged`). WALK_RE matches any of them; `form_of` names which.
WALK_RE='for \(int revend_seed = 0;|^    if \(subject_length > 0 && subject\[subject_length - 1\] == |unsigned revend_dist = 0;'
form_of() {   # form_of ARTIFACT -> two-seed | one-seed | tagged | -
    if grep -q 'for (int revend_seed = 0;' "$1"; then echo two-seed
    elif grep -q 'unsigned revend_dist = 0;' "$1"; then echo tagged
    elif grep -qE '^    if \(subject_length > 0 && subject\[subject_length - 1\] == ' "$1"; then echo one-seed
    else echo -; fi
}

# ---- §1 named witnesses: EXPECT-SCAN EXPECT-FORM EXPECT-TIE FLAGS PATTERN --
# form: the walk text family (`form_of`); tie: none | anchored | relocate |
# prio (D164 B3's `prio-const`) | - (not a walk)
witness() {
    local scan="$1" form="$2" tie="$3" flags="$4" pat="$5" art="$WORKDIR/w.c" got_scan got_tie got_form
    local fl=(); [ "$flags" != "-" ] && read -r -a fl <<< "$flags"
    if ! comp "$art" "${fl[@]}" --pattern "$pat"; then
        bad "[witness] '$pat' ($flags) does not compile"; return
    fi
    got_scan="$(sed -n 's/^#define RX_DFA_SCAN "\(.*\)"$/\1/p' "$art")"
    got_form="$(form_of "$art")"
    if [ "$got_form" != - ]; then
        # [CHECKERS] U3 step 3d-C: the tie verify calls `_match`'s static twin
        if grep -q 'ptrdiff_t revend_len = rx__match(&revend_ctx);' "$art"; then got_tie=anchored
        elif grep -q '^    search_from = revend_start;$' "$art"; then got_tie=relocate
        elif grep -q 'if (revend_dist & (revend_dist - 1)) revend_end = subject_length - ' "$art"; then got_tie=prio
        elif grep -q 'revend_tie' "$art"; then got_tie=other
        else got_tie=none; fi
    else got_tie=-; fi
    if [ "$got_scan" = "$scan" ] && [ "$got_form" = "$form" ] && [ "$got_tie" = "$tie" ]; then
        ok "[witness] '$pat' ($flags): RX_DFA_SCAN \"$scan\", $form walk, tie arm $tie"
    else
        bad "[witness] '$pat' ($flags): RX_DFA_SCAN \"$got_scan\", $got_form walk, tie arm $got_tie; expected \"$scan\", $form, $tie"
    fi
}
witness rev-end    one-seed none     -                 '\d+$'
witness rev-end    one-seed none     -                 '[a-z]+\.txt$'
witness rev-end    one-seed none     -                 '.*\.txt$'
witness rev-end    two-seed none     -                 '\w+\z'
witness rev-end    one-seed none     -                 '\d+$(?=\n)'
witness rev-end    tagged   prio     -                 '\s+$'
witness rev-end    tagged   prio     -                 '\s*?$'
witness rev-end    tagged   anchored -                 '(?:\s+|x\s*?)$'
witness rev-end    tagged   relocate --harness=no-anchored-dfa '(?:\s+|x\s*?)$'
witness rev-end    two-seed anchored --harness=no-rev-end-onewalk '\s+$'
witness rev-end    two-seed relocate '--harness=no-rev-end-onewalk --harness=no-anchored-dfa' '\s+$'
witness rev-end    tagged   prio     -                 '(\s+){2}$'
witness rev-end    tagged   prio     -                 '(\s+?){2}$'
witness rev-end    tagged   relocate -                 '(?:(\s+)|x(\s*?))$'
witness rev-end    two-seed relocate --harness=no-rev-end-onewalk '(\s+){2}$'
witness rev-end    two-seed none     -                 'a\n$'
witness rev-end    one-seed none     -                 '(\d+)$'
witness rev-end    tagged   prio     -                 '(\s+)$'
witness unanchored -        -        -fno-rev-end      '\d+$'
witness unanchored -        -        -                 '(?m)\d+$'
witness unanchored -        -        -fno-vm-free-search 'a(b|c)+d'
witness attempt    -        -        -                 '^\w+$'
witness empty      -        -        -                 '[^\x00-\xff]$'

# ---- §2 the corpus, default against -fno-rev-end -------------------------
grep -rhE '^pattern ' "$ROOT_DIR/tests" 2>/dev/null | sed 's/^pattern //' \
    | LC_ALL=C sort -u > "$WORKDIR/pats"
npat="$(wc -l < "$WORKDIR/pats")"
cat > "$WORKDIR/worker.sh" <<'WORKER'
set -u
a="$WORKDIR/a.$$.c"; b="$WORKDIR/b.$$.c"
while IFS= read -r pat; do
    "$TIMEOUT_BIN" 60 "$PCREC" --features all -p rx -o - --pattern "$pat" > "$a" 2>/dev/null || { echo REFUSED; continue; }
    "$TIMEOUT_BIN" 60 "$PCREC" --features all -p rx -fno-rev-end -o - --pattern "$pat" > "$b" 2>/dev/null || { echo BREFUSED; echo "BAD: refused only under -fno-rev-end: $pat"; continue; }
    # [COMPOUND] a compound artifact stamps "compound" for its scan (match_api.md
    # §6.3.12); its Q part walks when Q is end-pinned, and the split row
    # admits only that Q or a never one (conjunct A5), so under -fno-rev-end
    # a walking compound DECLINES to the plain artifact and a walk-free one
    # is byte-identical. Counted as its own bucket. A walk is any of
    # WALK_RE's three forms (D164 B3: the one-seed and tagged walks carry no
    # `revend_seed` loop), so the compound's test reads WALK_RE too.
    if ! grep -q '^#define RX_COMPOUND "none"$' "$a"; then
        echo COMPOUND
        if grep -qE "$WALK_RE" "$a"; then
            grep -q '^#define RX_COMPOUND "none"$' "$b" || { echo WALKBAD; echo "BAD: a walking compound stays a compound under -fno-rev-end (A5): $pat"; }
            grep -qE "$WALK_RE" "$b" && { echo WALKBAD; echo "BAD: the compound's walk survives -fno-rev-end: $pat"; }
        else
            cmp -s "$a" "$b" || { echo DECLBAD; echo "BAD: a walk-free compound moves under -fno-rev-end: $pat"; }
        fi
    elif grep -q '^#define RX_DFA_SCAN "rev-end"$' "$a"; then
        echo WALK
        grep -qE "$WALK_RE" "$a" || { echo WALKBAD; echo "BAD: stamps rev-end, no walk in the text: $pat"; }
        grep -qE "$WALK_RE" "$b" && { echo WALKBAD; echo "BAD: the walk survives -fno-rev-end: $pat"; }
        grep -q '^#define RX_DFA_SCAN "rev-end"$' "$b" && { echo WALKBAD; echo "BAD: -fno-rev-end still stamps rev-end: $pat"; }
    else
        echo DECLINE
        grep -qE "$WALK_RE" "$a" && { echo WALKBAD; echo "BAD: the walk without the stamp: $pat"; }
        cmp -s "$a" "$b" || { echo DECLBAD; echo "BAD: a declining pattern moves under -fno-rev-end: $pat"; }
    fi
done
WORKER
. "$ROOT_DIR/tests/lib/shard_split.sh"
NSHARD="${PROCS:-$(bash "$ROOT_DIR/tests/lib/procs_default.sh")}"
mkdir -p "$WORKDIR/sh"
shard_split "$NSHARD" "$WORKDIR/pats" "$WORKDIR/sh/p" || exit 1
export WORKDIR PCREC TIMEOUT_BIN WALK_RE
for f in "$WORKDIR"/sh/p*; do bash "$WORKDIR/worker.sh" < "$f" > "$f.out" & done
wait
cat "$WORKDIR"/sh/p*.out > "$WORKDIR/verdicts"
tok() { grep -cx "$1" "$WORKDIR/verdicts" || true; }
nwalk=$(tok WALK); ndecl=$(tok DECLINE); nwb=$(tok WALKBAD); ndb=$(tok DECLBAD); nbr=$(tok BREFUSED)
ncomp=$(tok COMPOUND)
grep '^BAD: ' "$WORKDIR/verdicts" | head -10 >&2
# FLOORS, ~90% of what this tree measures (2026-10-10: 4,632 distinct lines,
# 232 walks -- DFA bodies and VM hybrids' inlined bodies -- and 3,988
# declines); a red here is "the population moved": find out why before
# re-pinning.
[ "$npat" -ge 4150 ] && ok "[corpus] $npat distinct pattern lines" \
                     || bad "[corpus] only $npat distinct pattern lines (floor 4150)"
[ "$nwalk" -ge 205 ] && ok "[corpus] $nwalk artifacts walk (floor 205)" \
                     || bad "[corpus] only $nwalk artifacts walk (floor 205): the row stopped reaching its population"
[ "$ndecl" -ge 3550 ] && ok "[corpus] $ndecl artifacts decline (floor 3550)" \
                      || bad "[corpus] only $ndecl declining artifacts compared (floor 3550)"
[ "$ncomp" -gt 0 ] && ok "[corpus] $ncomp compound artifacts held to A5 under -fno-rev-end (a walking one declines, a walk-free one is identical)" \
                   || bad "[corpus] no compound artifact in the corpus: tests/compound/split.rxt stopped landing as compounds"
[ "$nwb" -eq 0 ] && ok "[corpus] the stamp, the walk's text and the deny agree on all $nwalk walks and $ndecl declines" \
                 || bad "[corpus] $nwb stamp/text/deny disagreement(s)"
[ "$ndb" -eq 0 ] && ok "[corpus] every declining artifact is byte-identical under -fno-rev-end ($ndecl)" \
                 || bad "[corpus] $ndb declining artifact(s) move under -fno-rev-end"
[ "$nbr" -eq 0 ] || bad "[corpus] $nbr pattern(s) refused only under -fno-rev-end"

# ---- §3 the size ladder's rev-end clause (locate_finish.md §5 L2, LR-S12) --
# A drop rung applies only if the member set it leaves is a STRICT SUBSET of
# the one before it. A tie-capable walk that loses its anchored machine
# relocates through the composite and GROWS (it gains the forward machine), so
# under an emitted-size cap between the walk's size with the premultiplied
# table dropped and its size as built, the ladder must skip the anchored rung
# and take the next (premul): the witness then compiles, still `unwrapped`,
# with no forward machine. Without the clause it takes the anchored rung,
# grows past the cap and refuses (or ships the bigger composite). The cap is
# DERIVED from the witness's own sizes on the default build (the comment-
# excluded artifact size `--warn-emit-bytes` reports, the cap's own measure), and the three sizes'
# order is asserted first, so a witness whose sizes stop straddling reads as
# its own failure rather than as a pass. The pass is the artifact ITSELF: the
# capped one must be the premul-dropped build byte for byte (but for its
# ENGINE_SEL and cap lines), with the premul rung's note and no further-position run
# ([K244]: a refused ladder is run again at `--tune=min-size`, which ships an
# `unwrapped`, `size-cap-retry` artifact too, so stamps alone read a broken
# ladder as a pass; S776, S781). A reference compiler is built with
# that cap (`PCREC_MAX_EMIT_BYTES`, FLAG_D), run_size_term.sh's shape.
. "$ROOT_DIR/tests/lib/lib_srcs.sh"
# D164 B3: the tie walk this clause guards is the TWO-SEED one (a `tagged`
# walk's tie is `prio-const` on `\s+$`, and runs no anchored machine), so
# every compile here is under `--harness=no-rev-end-onewalk`.
LADDER='\s+$'
size_of() {
    # a harness lever (the premultiplied-table denial) runs on pcrec-harness: pcrec_run's lever rule
    pcrec_run "$PCREC" --features all -p rx --harness=no-rev-end-onewalk "$@" --warn-emit-bytes=1 -o "$WORKDIR/sz.c" \
        --pattern "$LADDER" 2>&1 | sed -n 's/.*artifact: \([0-9]*\) bytes of emitted C source.*/\1/p' | head -1
}
s_def=$(size_of); s_np=$(size_of --harness=no-premul-table)
s_grow=$(size_of --harness=no-anchored-dfa --harness=no-premul-table)
if [ -z "$s_def" ] || [ -z "$s_np" ] || [ -z "$s_grow" ] || [ "$s_np" -ge "$s_def" ] ||
   [ "$s_grow" -le "$s_def" ]; then
    bad "[ladder] the witness '$LADDER' no longer straddles: built $s_def, premul-dropped $s_np, anchored-and-premul-dropped $s_grow (need premul < built < grown)"
else
    cap=$(( (s_np + s_def) / 2 ))
    REF="$WORKDIR/pcrec_cap"
    # -DPCREC_HARNESS: the witness passes --harness=no-rev-end-onewalk (an
    # internal key since [FLAG-DEMOTE] C4); a build not named `pcrec` is not
    # rerouted by the lever rule (tests/lib/lever_bin.sh), so it must accept it.
    # shellcheck disable=SC2046
    if ${CC:-gcc} -O1 -std=gnu11 -I"$ROOT_DIR/lib" -I"$ROOT_DIR/src" \
           -DPCREC_MAX_EMIT_BYTES=$cap -DPCREC_HARNESS -o "$REF" "$ROOT_DIR/cli/main.c" \
           $(pcrec_lib_srcs "$ROOT_DIR" | tr '\n' ' ') 2>"$WORKDIR/ref.err"; then
        # the same file name in two directories: the artifact includes its header by name
        mkdir -p "$WORKDIR/capped" "$WORKDIR/premul"
        if "$TIMEOUT_BIN" 60 "$REF" --features all -p rx --harness=no-rev-end-onewalk -o "$WORKDIR/capped/lad.c" --pattern "$LADDER" 2>"$WORKDIR/lad.err" &&
           pcrec_run "$PCREC" --features all -p rx --harness=no-rev-end-onewalk --harness=no-premul-table -o "$WORKDIR/premul/lad.c" --pattern "$LADDER" 2>/dev/null &&
           grep -qF '#define RX_DFA_MATCH "unwrapped"' "$WORKDIR/capped/lad.c" &&
           grep -qF '#define RX_ENGINE_SEL "size-cap-retry"' "$WORKDIR/capped/lad.c" &&
           grep -qF 'dropped the premultiplied DFA transition table' "$WORKDIR/lad.err" &&
           ! grep -qF 'built at --tune=' "$WORKDIR/lad.err" &&
           cmp -s <(grep -vE '^#define RX_(ENGINE_SEL|MAX_EMIT_BYTES) ' "$WORKDIR/capped/lad.c") <(grep -vE '^#define RX_(ENGINE_SEL|MAX_EMIT_BYTES) ' "$WORKDIR/premul/lad.c") &&
           ! grep -q 'rx_forward_' "$WORKDIR/capped/lad.c"; then
            ok "[ladder] under a cap of $cap (built $s_def, premul-dropped $s_np, grown $s_grow) the premul rung is reached and the anchored one skipped: the premul-dropped artifact, no further-position run"
        else
            bad "[ladder] under a cap of $cap the tie witness '$LADDER' is not the premul-dropped artifact: $(grep -E 'RX_DFA_MATCH|RX_ENGINE_SEL' "$WORKDIR/capped/lad.c" 2>/dev/null | tr '\n' ' ') $(grep -F 'pcrec:' "$WORKDIR/lad.err" | cut -c1-120 | tr '\n' ' ')"
        fi
    else
        bad "[ladder] the reference compiler (PCREC_MAX_EMIT_BYTES=$cap) did not build: $(head -3 "$WORKDIR/ref.err")"
    fi
fi

# ---- §4 the dead seed under the sanitizer (revend.md X1) -------------------
# A speculative seed whose reverse state is DEAD (a trailing lookahead the
# view at that end refutes) must be skipped before the walk indexes its row:
# `rx_reverse_is_dead` then `continue`. Unskipped, the walk reads the table at
# the dead row, which no answer check sees reliably (the bytes there are often
# readable) and the sanitizer sees on every call. Each witness, DFA and VM
# hybrid, is built with --emit-main under -fsanitize=address,undefined
# (first hit aborts) and its answer compared with the -fno-rev-end build's
# (the composite: the reference shares no walk). SKIPS loudly where the
# toolchain has no sanitizer.
# THE HYBRIDS ARE BUILT TWICE ([K291]): by default the DFA finishes their
# searches (`RX_VM_SEARCH "dfa"`), and the inlined walk the VM's search reads
# is not emitted. The `-fno-vm-free-search` cells keep that walk; their stamp
# is checked.
printf 'int main(void){return 0;}\n' > "$WORKDIR/sanprobe.c"
if ! ${CC:-gcc} -fsanitize=address,undefined -o "$WORKDIR/sanprobe" "$WORKDIR/sanprobe.c" 2>/dev/null ||
   ! "$TIMEOUT_BIN" 60 "$WORKDIR/sanprobe"; then
    echo "SKIP: [dead-seed] no -fsanitize=address,undefined on ${CC:-gcc}: §4 measured nothing"
else
    san_cells=0
    for cell in '\d+$(?=\n)' '\d$(?!\n)' 'a\Z(?=\n)' '(\d+)$(?=\n)' '(\d)$(?!\n)' 'vm:(\d+)$(?=\n)' 'vm:(\d)$(?!\n)'; do
        pat="${cell#vm:}"; flag=""
        [ "$pat" = "$cell" ] || flag=-fno-vm-free-search
        "$TIMEOUT_BIN" 60 "$PCREC" --features all -p rx --emit-main ${flag:+"$flag"} -o "$WORKDIR/ds.c" --pattern "$pat" 2>/dev/null &&
        "$TIMEOUT_BIN" 60 "$PCREC" --features all -p rx --emit-main ${flag:+"$flag"} -fno-rev-end -o "$WORKDIR/dr.c" --pattern "$pat" 2>/dev/null ||
            { bad "[dead-seed] '$cell' did not compile"; continue; }
        [ -z "$flag" ] || grep -qF '#define RX_VM_SEARCH "vm"' "$WORKDIR/ds.c" ||
            { bad "[dead-seed] '$cell': the VM does not finish the search, so the inlined walk is not reached"; continue; }
        grep -qE "$WALK_RE" "$WORKDIR/ds.c" ||
            { bad "[dead-seed] '$pat' carries no rev-end walk: the witness no longer reaches the site"; continue; }
        if ! ${CC:-gcc} -O1 -fsanitize=address,undefined -fno-sanitize-recover=all -o "$WORKDIR/ds" "$WORKDIR/ds.c" 2>"$WORKDIR/ds.err" ||
           ! ${CC:-gcc} -O1 -o "$WORKDIR/dr" "$WORKDIR/dr.c" 2>>"$WORKDIR/ds.err"; then
            bad "[dead-seed] '$cell': the artifact did not build: $(head -2 "$WORKDIR/ds.err")"; continue
        fi
        bad_cells=""
        for subj in "12" $'12\n' "1" $'1\n' "a" $'a\n' $'a\n\n' ""; do
            got="$("$TIMEOUT_BIN" 10 "$WORKDIR/ds" "$subj" 2>&1)"
            want="$("$TIMEOUT_BIN" 10 "$WORKDIR/dr" "$subj" 2>&1)"
            san_cells=$((san_cells + 1))
            [ "$got" = "$want" ] || bad_cells="$bad_cells [$(printf %q "$subj"): $(printf %s "$got" | head -1 | cut -c1-90)]"
        done
        [ -z "$bad_cells" ] && ok "[dead-seed] '$cell': 8 subjects under the sanitizer answer as the composite does" \
                            || bad "[dead-seed] '$cell':$bad_cells"
    done
    [ "$san_cells" -ge 56 ] || bad "[dead-seed] only $san_cells sanitizer cells ran (floor 56)"
fi

echo
echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" -eq 0 ]
