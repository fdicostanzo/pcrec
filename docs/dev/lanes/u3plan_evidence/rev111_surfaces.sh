#!/usr/bin/env bash
# u3rev111 (checkers.md REVISION 11.1, r194 F1): EVERY OUTPUT SURFACE that
# prints the engine stamps, found by RUNNING each surface (not by grepping the
# producing field's readers: r194 lesson 1). D = build/pcrec of the worktree
# (src/ identical to the evidence base 4a887001c). OUT = a scratch dir.
# Output: rev111_surfaces.txt beside this script (committed).
set -u
: "${W:?}" "${OUT:?}"
mkdir -p "$OUT"
D="$W/build/pcrec"
RE='ENGINE_SEL|ENGINE_WHY|engine_why =|forced by:'
for P in '(?<=ab)c' 'a+b'; do
  echo "== pattern $P"
  for A in "" "-fcomments"; do
    $D -p rx --features all $A -o "$OUT/o.c" --pattern "$P" 2>/dev/null
    echo "artifact .c [$A]: $(grep -cE "$RE" "$OUT/o.c") lines"; grep -nE "$RE" "$OUT/o.c" | cut -c1-70 | sed 's/^/    /'
    echo "artifact .h [$A]: $(grep -cE "$RE" "$OUT/o.h") stamp-value lines (the struct field's declaration is not a stamp)"
  done
  for E in "--emit-facts" "--emit-facts=byte,utf8" "--emit-ir" "--emit-ir -fcomments"; do
    echo "$E: $($D -p rx --features all $E --pattern "$P" 2>/dev/null | grep -cE "$RE") lines"
    $D -p rx --features all $E --pattern "$P" 2>/dev/null | grep -E "$RE" | cut -c1-70 | sed 's/^/    /'
  done
done
echo "== readers of the WHY text under src/gen (git grep)"
git -C "$W" grep -n 'fit\.why\|st->why\|st\.why' -- src/gen | cut -c1-110
echo "== the stamp's producers/consumers by NAME under src cli lib scripts tests/lib"
git -C "$W" grep -ln 'ENGINE_SEL\|ENGINE_WHY\|engine_why' -- src cli lib scripts tests/lib
