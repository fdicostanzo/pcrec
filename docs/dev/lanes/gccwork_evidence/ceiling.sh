#!/bin/bash
# ceiling.sh SCRATCH -- which limit stops the group step of a pattern, by options; and gcc's and clang's work on the largest walks that pass
H=$(cd "$(dirname "$0")" && pwd); W=$(cd "$H/../../../.." && pwd); S=$1; P=$W/build/pcrec
t() { local p=$1 r rc; shift
    r=$(timeout 60 "$P" -p rx --features all --engine=dfa --warn-emit-bytes=0 "$@" -o "$S/ceil.c" --pattern "$p" 2>&1); rc=$?
    if [ $rc = 0 ]; then echo "$p	$*	compiles, $(grep -c '^s[0-9]*:$' "$S/ceil.c") states written, walk of $(python3 -c "
import sys;sys.path.insert(0,'$H');import variant
m=variant.WALK.search(open('$S/ceil.c').read());print(len(m[6]) if m else 0)") bytes"
    else echo "$p	$*	$(echo "$r" | tail -1 | sed 's/; pass --no-captures.*//;s/ (pattern offset.*//' | cut -c1-200)"; fi; }
BIG='--max-emit-code-bytes=100000000 --max-emit-bytes=100000000'
echo "pattern	options	result"
for k in 10 11 12; do t "(a|b)*a(?:a|b){$k}"; done
t '(a|b)*a(?:a|b){11}' $BIG; t '(a|b)*a(?:a|b){12}' $BIG; t '(a|b)*a(?:a|b){12}' $BIG --max-dfa-states-goto=1000000
t '(a+)x*b{4000}c'; t '(a+)x*b{5000}c'; t '(a+)x*b{5000}c' --max-dfa-states-goto=1000000; t '(a+)x*b{5000}c' --no-captures
t '^(a+)x*b{5000}c'; t '^(a+)x*b{5000}c' $BIG; t '^(a+)x*b{12000}c' $BIG; t '^(a+)x*b{12000}c' $BIG --max-dfa-states-goto=1000000
t '^(a|b)*a(?:a|b){12}' $BIG; t '^(a|b)*a(?:a|b){12}' $BIG --max-subset-elems=1000000000
t '(?:(a{1,2000})b)*c'; t '(?:(a{1,3000})b)*c'
t '(\w+)=.{0,10}(\d+)'; t '(\w+)\W+(?:\w+\W+){0,5}(\w+)'; t '(\w+) .{0,12}x'; t '(\w+)[^\n]{0,8}error'
