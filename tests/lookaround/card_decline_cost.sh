#!/usr/bin/env bash
# tests/lookaround/card_decline_cost.sh -- [CHECKERS] U3 step 3's COMPILE PINS
# (docs/design/checkers/checkers.md "U3: the default flip", step 3, "THE COMPILE PINS"
# [r193 F16]): an OPT-IN card (the house's card shape, tests/code/
# card_inline.sh), NOT in `make test` or CI; run at step 3's landing and at 4a,
# its log named in the landing report.
#
# Per DECLINED pin, auto arm only: the declined compile's user-mode
# instructions (`build/pcrec-harness` at the default, the product row on since
# U3 step 4) over the TWIN (the SAME binary under the row's deny
# `-fno-long-lookaround-dfa`, r197 F14: a harness-only cost would otherwise
# count as decline cost; until step 4c the subject was the test-only lever
# `--harness=product` and the reference this binary's default), one run, `perf stat -e instructions:u`,
# `nice -n 19`, each compile bounded by `$TIMEOUT_BIN` (outside perf, so its
# own instructions are not counted). Instructions are not a timing, so any box reads them. Each
# bound was FIXED before the data: 1.10 x the pin's R10-4 ratio at 16,384
# (u3plan_evidence/score11_4a887001c.txt §3, the per-witness instr column);
# a site-A pin with no probe takes the site-A class bound x1.66; a site-C pin
# with no probe 1.10 x its (L + D) / D bound (the NFA-cap pins x2.02 / x2.20,
# the goto pin x2.27). `-` = no reference: measured and printed, unpinned.
# The two C-la40 rows (r197 F7, R-3) are the TWO-N1 family: the product
# attempt spends its own N1 budget, then the retry (today's compile) spends
# today's; bounds 1.10 x the u3s3fix measurement (x3.15 at K=4000, x1.69 at
# K=8000, taskset -c 3, nice 19).
# `--engine=dfa` is not pinned (its decline ends in today's refusal) and
# `-fprefilter` is byte identity (run_decline_pins.py).
#
# Usage: card_decline_cost.sh [-o OUT.tsv]    (exit 1 on any ratio over its bound)
# Env: PCREC_HARNESS.
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root
SCRIPT_DIR="$(builtin cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(builtin cd "$SCRIPT_DIR/../.." && pwd)"
. "$ROOT_DIR/tests/lib/timeout_bin.sh"
HARN="${PCREC_HARNESS:-$(dirname "${PCREC:-$ROOT_DIR/build/pcrec}")/pcrec-harness}"
out=/dev/stdout
[ "${1:-}" = "-o" ] && out="$2"
command -v perf >/dev/null || { echo "card_decline_cost: no perf: UNMEASURED" >&2; exit 2; }

# tag <TAB> bound <TAB> flags <TAB> pattern
PINS='A-x65	1.66	-	(?<=a{65535})x
A-x65b	1.61	-	(?<=(?:a{1000}){65})x
A-31999	1.38	-	(?<=a{31999})x
A-32000	1.38	-	(?<=a{32000})x
A-ahead32000	1.38	-	x(?=y{32000})
A-nest	1.41	-	(?<=(?:ab{99}){400})x
A-two9000	1.66	-	(?<=a{9000})x(?=y{9000})
B-pL	1.18	-e utf8	(?<=\p{L})x
B-npL	1.22	-e utf8	(?<!\p{L})x
B-r161-1	2.22	-	(?:n(?<=an{1,250})|o(?<=bo{1,250})|p(?<=cp{1,250})|q(?<=dq{1,250})|r(?<=er{1,250})|s(?<=fs{1,250})|t(?<=gt{1,250})|u(?<=hu{1,250})|v(?<=iv{1,250})|w(?<=jw{1,250})|x(?<=kx{1,250})|y(?<=ly{1,250})|z(?<=mz{1,250})){1}
B-r161-2	2.40	-	(?:n(?<=an{1,250})|o(?<=bo{1,250})|p(?<=cp{1,250})|q(?<=dq{1,250})|r(?<=er{1,250})|s(?<=fs{1,250})|t(?<=gt{1,250})|u(?<=hu{1,250})|v(?<=iv{1,250})|w(?<=jw{1,250})|x(?<=kx{1,250})|y(?<=ly{1,250})|z(?<=mz{1,250})){2}
B-r161-5	1.63	-	(?:n(?<=an{1,250})|o(?<=bo{1,250})|p(?<=cp{1,250})|q(?<=dq{1,250})|r(?<=er{1,250})|s(?<=fs{1,250})|t(?<=gt{1,250})|u(?<=hu{1,250})|v(?<=iv{1,250})|w(?<=jw{1,250})|x(?<=kx{1,250})|y(?<=ly{1,250})|z(?<=mz{1,250})){5}
B-r161-10	1.17	-	(?:n(?<=an{1,250})|o(?<=bo{1,250})|p(?<=cp{1,250})|q(?<=dq{1,250})|r(?<=er{1,250})|s(?<=fs{1,250})|t(?<=gt{1,250})|u(?<=hu{1,250})|v(?<=iv{1,250})|w(?<=jw{1,250})|x(?<=kx{1,250})|y(?<=ly{1,250})|z(?<=mz{1,250})){10}
B-ucp	1.12	-e utf8 --ucp	(?<!é)\w+
B-aab13	1.69	-	(?<=a[ab]{13})b*
B-AZ12	1.52	-	(?<=[A-Z][A-Za-z]{12})x
B-adot12	1.57	-	(?<=a.{12})x
B-dw10	2.02	-	(?<=\d\w{10})\s
B-a2000	6.66	-	(?<=a{2000})x
B-adot13	1.56	-	(?<=a.{13})x
B-adot14	1.57	-	(?<=a.{14})x
B-aab14	1.66	-	(?<=a[ab]{14})b*
B-zz12	1.17	-	(?<=zz)[ab]*a[ab]{12}c
B-zz13	1.14	-	(?<=zz)[ab]*a[ab]{13}c
B-layered5	2.41	-	(?<=[a-z]{3})(?<!x[0-9])(?<=[a-m][a-z]{2})[a-z0-9]{2,6}(?=[a-z0-9]{4})(?![aeiou]{3})
B-crep	1.13	-	(?<=ab)c{20000}
B-dblexit	1.22	-	(?<=ab)c[ab]*a[ab]{20}
B-two3000	8.92	-	(?<=a{3000})x(?=y{3000})
B-ahead9000	2.16	-	x(?=y{9000})
B-dead	-	-	(?:(?<=ab)x){0}[ab]*a[ab]{12}c
C-a8000	67.5	-	(?<=a{8000})x
C-nfacap	2.02	-	x(?=(?:y{1,50000}){3})
C-goto	2.27	-	^(?s)(?=.{2}).{12000}
C-nfacap-pre	2.20	-	(?:y{1,50000}){3}(?<=ab)c
C-la40K4000	3.47	-	(?:(?<=a{40})a){4000}
C-la40K8000	1.86	-	(?:(?<=a{40})a){8000}'

tmp="$(mktemp -d -p "$TMPDIR" card_decline.XXXXXX)"
trap 'rm -rf "$tmp"' EXIT
ins() { # BIN FLAGS PATTERN -> instructions:u of one compile
    local b=$1 f=$2 p=$3 fl=()
    [ "$f" != "-" ] && read -r -a fl <<< "$f"
    "$TIMEOUT_BIN" 900 nice -n 19 perf stat -x, -e instructions:u -o "$tmp/perf" -- "$b" -p rx --features all \
        "${fl[@]}" -o "$tmp/a.c" --pattern "$p" >/dev/null 2>&1
    awk -F, '/instructions/{print $1; exit}' "$tmp/perf"
}
bad=0; n=0
printf 'tag\tdefault_ins\tdeclined_ins\tratio\tbound\tverdict\n' > "$out"
while IFS=$'\t' read -r tag bound flags pat; do
    case "$tag" in A-*|B-*|C-*) ;; *) continue ;; esac
    d=$(ins "$HARN" "$( [ "$flags" = "-" ] && echo "-fno-long-lookaround-dfa" || echo "-fno-long-lookaround-dfa $flags")" "$pat")
    t=$(ins "$HARN" "$flags" "$pat")
    if ! [[ "$d" =~ ^[0-9]+$ && "$t" =~ ^[0-9]+$ ]]; then
        printf '%s\t%s\t%s\tNA\t%s\tUNMEASURED\n' "$tag" "$d" "$t" "$bound" >> "$out"; continue
    fi
    r=$(awk -v t="$t" -v d="$d" 'BEGIN{printf "%.2f", t/d}')
    v=within
    if [ "$bound" = "-" ]; then v=unpinned
    elif awk -v r="$r" -v b="$bound" 'BEGIN{exit !(r > b)}'; then v=OVER; bad=$((bad+1)); fi
    n=$((n+1))
    printf '%s\t%s\t%s\tx%s\t%s\t%s\n' "$tag" "$d" "$t" "$r" "$bound" "$v" >> "$out"
done <<< "$PINS"
echo "card_decline_cost: $n pins measured, $bad over their bound" >&2
[ "$bad" = 0 ]
