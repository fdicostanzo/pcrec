#!/bin/bash
# spec_runs.sh PCREC OUTDIR : the runs behind each spec sentence lane tagt2fix corrected (review r418 F10, F11, F17). A temporary directory for OUTDIR.
P=$1; O=$2; T="timeout 60"
say() { printf '%s\n    ' "$1"; shift; $T "$P" --features all --warn-emit-bytes=0 "$@" 2>&1 >"$O/o.c" | head -1 | cut -c1-330; grep -E '^#define RX_ENGINE ' "$O/o.c" /dev/null 2>/dev/null | sed 's/.*#/    #/'; : >"$O/o.c"; }
echo "== cli 1.13p1: auto and a moving group only the DFA could serve"
say "(a+)(b)?&.*a, auto" --features all,bool-ops -p rx -o - --pattern '(a+)(b)?&.*a'
say "(a+)(b)?&.*a, dfa" --engine=dfa --features all,bool-ops -p rx -o - --pattern '(a+)(b)?&.*a'
say "(a)b&.*b, auto (fixed)" --features all,bool-ops -p rx -o - --pattern '(a)b&.*b'
say "(\\w+)=(\\d+)\\b, auto, utf8 ucp" -e utf8 --ucp -p rx -o - --pattern '(\w+)=(\d+)\b'
echo "== cli 1.13p1, 1.13p1b, tuning 2.11p3: the search is built first"
say '\G(?:(a)|b)*a(?:a|b){20}, dfa' --engine=dfa -p rx -o - --pattern '\G(?:(a)|b)*a(?:a|b){20}'
say '\G(?:(a)|b)c, dfa' --engine=dfa -p rx -o - --pattern '\G(?:(a)|b)c'
say '(?:^|,)(?:(a)|b)*a[ab]{12}c, dfa' --engine=dfa -p rx -o - --pattern '(?:^|,)(?:(a)|b)*a[ab]{12}c'
say 'the same without groups' --engine=dfa --no-captures -p rx -o - --pattern '(?:^|,)(?:(a)|b)*a[ab]{12}c'
echo "== cli 1.13p1a, pattern_language 7.13p3a, limits 8.4p1g: the reasons"
say 'long lookahead' --engine=dfa -p rx -o - --pattern '(?:(a+)(?=bc)|(a+))'
say 'states' --engine=dfa -p rx -o - --pattern '((a)|ab){0,4000}c'
say 'elements' --engine=dfa -p rx -o - --pattern '(?:^|,)((a)|ab){0,4000}c$'
say 'code' --engine=dfa -p rx -o - --pattern '((a)|ab){0,2047}c'
say 'the same without groups' --engine=dfa --no-captures -p rx -o - --pattern '((a)|ab){0,2047}c'
cat >"$O/a.rxt" <<'R'
target = whole

pattern (?<kept>a)(?<other>b+)
name piece
export kept, other

pattern ^(?&s=piece)$
name whole
R
printf 'a delivering call\n    '; $T "$P" --features all --engine=dfa -o "$O/" --target whole "$O/a.rxt" 2>&1 | head -1 | cut -c1-300
echo "== facts_listing 4.1.2p5b: tracked groups on the DFA"
$T "$P" --features all --emit-facts --pattern '(\w+)=(\d+)' 2>/dev/null | grep -a 'group_offsets' | cut -c1-200
say '(\w+)=(\d+), dfa' --engine=dfa -p rx -o - --pattern '(\w+)=(\d+)'
