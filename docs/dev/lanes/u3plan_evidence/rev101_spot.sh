#!/usr/bin/env bash
# u3rev101: the new-witness facts checkers.md revision 10.1 states (r192 F1,
# F5, F6), re-runnable. W = this worktree (its build/), CNT = the counter
# build dir (patch_counter.py, as rev10_spot.sh), OUT = a scratch dir.
# Output: rev101_spot.txt beside this script (committed).
set -u
: "${W:?}" "${CNT:?}" "${OUT:?}"
mkdir -p "$OUT"
D="$W/build/pcrec"; L="$W/build/pcrec-harness"; C="$CNT/pcrec-harness"
art() { grep -o 'RX_ENGINE "[a-z]*"' "$1" | tr '\n' ' '; grep -o 'RX_ENGINE_SEL "[a-z-]*"' "$1" | tr '\n' ' '; wc -c < "$1"; }
trace() { PCREC_DFA_BUILD_TRACE=1 "$@" 2>&1 >/dev/null | grep -E 'DFABUILD|DFACHK' ; }
echo "== F1: a DEAD lookaround, (?:(?<=ab)x){0}[ab]*a[ab]{12}c"
P='(?:(?<=ab)x){0}[ab]*a[ab]{12}c'
"$D" --features all -p rx -o "$OUT/f1d.c" --pattern "$P"; echo "default: $(art "$OUT/f1d.c")"
"$L" --harness=product --features all -p rx -o "$OUT/f1l.c" --pattern "$P"; echo "lever: $(art "$OUT/f1l.c")"
echo "counter at budget 16384 (rc, then the trace's last lines):"
PCREC_U3_BUDGET=16384 "$C" --harness=product --features all -p rx -o "$OUT/f1c.c" --pattern "$P" 2>/dev/null; echo "rc=$?"
trace "$C" --harness=product --features all -p rx -o "$OUT/f1t.c" --pattern "$P" | tail -4
echo "== F5: (?<=a{8000})x under --engine=dfa"
P='(?<=a{8000})x'
"$D" --features all -p rx --engine=dfa -o "$OUT/f5d.c" --pattern "$P" 2>&1 | tail -1; echo "default rc=${PIPESTATUS[0]}"
"$L" --harness=product --features all -p rx --engine=dfa -o "$OUT/f5l.c" --pattern "$P"; echo "lever rc=$? $(art "$OUT/f5l.c")"
PCREC_U3_BUDGET=16384 PCREC_DFA_BUILD_TRACE=1 "$C" --harness=product --features all -p rx --engine=dfa -o "$OUT/f5c.c" --pattern "$P" 2>&1 >/dev/null | grep -E 'decline'; echo "counter rc=${PIPESTATUS[0]}"
echo "== F6: ^(?s)(?=.{2}).{12000} (the attempt machine's >10000-state cap behind site B)"
P='^(?s)(?=.{2}).{12000}'
"$D" --features all -p rx -o "$OUT/f6d.c" --pattern "$P"; echo "default: $(art "$OUT/f6d.c")"
"$L" --harness=product --features all -p rx -o "$OUT/f6l.c" --pattern "$P"; echo "lever: $(art "$OUT/f6l.c")"; grep -o 'RX_ENGINE_WHY "[^"]*"' "$OUT/f6l.c"
trace "$C" --harness=product --features all -p rx -o "$OUT/f6t.c" --pattern "$P" | head -4
