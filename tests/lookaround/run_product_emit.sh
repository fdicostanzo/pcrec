#!/usr/bin/env bash
# tests/lookaround/run_product_emit.sh -- [CHECKERS] U2e-2 gate item 3a
# (docs/design/checkers/checkers.md, "U2e-2: the emitter"; u2e2b1 F1, r168b): each
# emitter commit's own `.rxt` file, run through the product route the day
# the commit lands, with its REACH read off the artifact.
#
# For every row of FILES (`file|table`):
#   1. the file exists (a listed file missing is red);
#   2. tests/harness/run.sh runs it with PCREC=build/pcrec-harness and
#      RXTFLAGS="--engine=dfa": every case passes, at least one runs, and no
#      pattern fails to compile. The forced engine REFUSES a lookaround the
#      product row does not take (the fallback row is the VM's), so a row
#      that stopped admitting is a compile failure here, never a VM pass
#      (the test-only lever `--harness=product` rode here until U3 step 4c);
#   3. each pattern block's artifact under the same flags is
#      `RX_ENGINE "dfa"` and carries the row's table (the site's own text):
#      an answer-only file is green on the VM if the row misses.
# And for every row of MATCHES (`file|subject|startpos|end|pattern`), the
# artifact's `<prefix>_match` from `startpos` ends at `end` (`-` = no match):
# no `.rxt` line reaches `_match` (the driver's `ms`/`mg` lines drive
# `_search` and `_next`). Every cell but the `x*(?=ab)[ab]+` one starts at a
# primed `_match` site (that one's `rx_match` is unprimed: a reverse-only
# column). Each expected end is libpcre2 10.46's with PCRE2_ANCHORED,
# recorded at write time.
#
# ROLES (`pattern|table`, r171 CHECKS-2): a per-ROLE reach, one artifact per
# machine role: the artifact carries that role's priming table. A table
# SUBSTRING in FILES cannot tell which machine's column is present, and the
# retry machine's answers are (b)'s, so no `.rxt` answer reaches its column.
#
# FINDALL (`file|pattern|subject|list`): the artifact's `<prefix>_next` list
# from offset 0 (through `__retry` where a match is empty), each list
# libpcre2 10.46's global loop (NOTEMPTY_ATSTART|ANCHORED retry after an
# empty match), recorded at write time. The `.rxt` `mg` line cannot carry an
# empty match (tests/lib/p2gen.py refuses one).
#
# DEADSTART (`subject|startpos|span|pattern`, K176): a RECOVER walk whose
# seeded start the machine-level fact (`dfa_seeded_entry_can_be_dead`) cannot
# rule out keeps its dead-entry test, and the test is NEVER TAKEN: since (c)
# the walk is seeded at the DECODED end, where the forward scan proved a match
# ends, so the reverse machine has a live start there (the proof is
# docs/dev/known_issues.md K176's "SINCE (c)" paragraph; r172 DEADSTART-2).
# The nine cells are a REGRESSION GUARD (one subject per host), not the
# proof: 0 dead entries over 18.9M differential cases is the proof's
# measurement. Each cell's `_search` runs under ASan+UBSan (no
# recover; plain when the compiler cannot build them, which still catches the
# SEGV), must exit clean and answer libpcre2's span (`-` = nomatch); the
# artifact must carry the test (the fact's answer: S4063/S4080 drop it); and
# a copy whose dead-entry statement also writes a marker must NOT print it.
# Before (c) these cells reached the dead entry (the undecoded seed); the
# marker going live again is a machine disagreement, never a K176 pass.
#
# DEADCOST (`pattern`, K176's cost, lane u2e2b2abi2): a DEFAULT compile (no
# levers) of a lookahead whose forward accept already reads the reverse
# seed's context: its RECOVER seed table holds dead cells, but no forward
# accept can land the walk on one (`dfa_seeded_entry_can_be_dead`), so the
# artifact is `RX_ENGINE "dfa"`, carries `rx_reverse_seed_state[` and does
# NOT carry the dead-entry line (it cost +1 instruction per reverse byte on
# the last row, u2e2b2abi's cost spot). The DEADSTART cells above are the
# other half: the same test still lands where a dead cell is reachable.
#
# RESOLVE (r173 CHECKS-2/5/6, lane u2e2b4fix): `flags|subject|startpos|span|
# reach|pattern` (pattern last: it may hold '|'). Each cell compiles under the
# levers plus the row's pcrec FLAGS, must carry `rx_reverse_twin[` and the
# REACH text (a literal, grep -F), and runs `_search` from startpos under
# ASan+UBSan (plain when the compiler cannot build them), clean and answering
# libpcre2's span. Three nets the .rxt answers cannot be: (1) the dead-twin
# stop `if (<m>_is_dead(state)) break;` after the switch (cells `xabc` from 1,
# `aaabc` from 2: found by brute force over a four-letter alphabet, 36 of 7,736
# cells trip it): without it the walk
# steps from the dead sentinel, an out-of-bounds table read whose ANSWER
# depends on what the static layout puts there; the sanitizer is the net, not
# luck (plant V1DT); (2) the switch's floor move, text-pinned
# (`reverse_floor = 0;`): since lane u2e2b5 there is no resolve floor (the
# twin's bounded checker dies at most one byte below `search_from - before`,
# r173b NETS-1), the switch moves the floor to 0, and a floor left above 0
# loses the EDGE accept the twin reaches at 0 (product_edge.rxt's `bcc`
# from 1 is that value net, plant S4190);
# (3) the twin table's INDEXED layout (`--harness=no-premul-table`: every machine over
# the premultiplied cap), which no .rxt block compiles (plant V4IX, 635 wrong
# cells). The by-class row covers that tail's bound arm.
#
# At (f) (lane u2e2b6) the second lever went; at U3 step 4c the first: LEVERS
# is the forced engine alone (the name kept for its readers).
#
# Env: PCREC_HARNESS (default: the pcrec-harness beside $PCREC, so a
# sanitizer tree -- make ubsan/asan/san set PCREC to their own build dir --
# runs its own instrumented harness; [TT-9]), PCREC (default build/pcrec),
# CC (default gcc), GENCFLAGS (read by tests/harness/run.sh).
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
. "$ROOT/scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
cd "$ROOT" || exit 2
. tests/lib/timeout_bin.sh
PCREC="${PCREC_HARNESS:-$(dirname "${PCREC:-build/pcrec}")/pcrec-harness}"
CC="${CC:-gcc}"
LEVERS="--engine=dfa"

# file | the table every block's artifact must carry
FILES='
tests/lookaround/product_prime.rxt|primed_seed_state
tests/lookaround/product_value.rxt|accept_value - 1\|accept_cell - 1\|accept_position = scan_position - [0-9]\|last = at - [2-9]
tests/lookaround/product_resolve.rxt|rx_reverse_twin\[
tests/lookaround/product_edge.rxt|rx_reverse_is_accepting_at_edge\[
tests/lookaround/product_never.rxt|_DFA_SCAN *"empty"
tests/lookaround/product_walk.rxt|_prime_\(fwd\|rev\)(subject, subject_length,
tests/lookaround/product_reseed.rxt|_primed_seed_state\[rx_prime_fwd(subject, subject_length, scan_position)
'
# (K178) product_never.rxt's "table" is the empty engine's stamp: each block
# can never match and its only accept hangs off an infeasible start-index
# cell, so the never-match proof (the run-reachable walk) must call it empty.
# EDGE FOLDS (r174 STRUCTURE-2, lane u2e2b6): `file|pattern` blocks whose
# EDGE cells all equal their accept cells, so the edge table is NOT emitted
# (`fold_edge`, emit_dfa.c): the block's artifact carries the twin table and
# NO edge table, instead of the row's table. A positive lookbehind never
# accepts at the edge beyond its plain accept. A fold that never fires is red
# here; one that fires on a negative lookbehind is red on its answers and on
# the row's table. The last two (r175 ANSWERS-1/-2) fold because their
# only edge distances sit on states no reverse run reads (a dead branch:
# `\Z\w`, `\z\w+`): the fold, the guard and the table read
# the run-read population (`PcrecDfaFacts.edge_read`); before the fix the
# guard read every state and refused the compile. (Their multiline kin
# `(?m)(?<=\n[ab])$[ab]+?` is dead as a WHOLE pattern: since K178 the
# never-match proof calls it empty, so it moved to product_never.rxt.)
EDGE_FOLDS='
tests/lookaround/product_edge.rxt|[ab]+(?<=ab)$
tests/lookaround/product_edge.rxt|c$|\Z\w(?<=\nb)$
tests/lookaround/product_edge.rxt|c|\z\w+(?<=[^a]b)
'
# DECLINED (K186, review r208 ANSWERS-2): `file|pattern` blocks that must
# compile under the levers WITHOUT the row's table: product_reseed.rxt's
# fact-FAILS cousins, whose restart the RESEED decline refuses (no primed
# reseed text). Before K186's fix the lever refused their compile with an
# internal error (a window reply set RE-SEED that no row could honour), so the
# compile is the red; a reseed text on one is RESEED's decline lost.
DECLINED='
tests/lookaround/product_reseed.rxt|(?<!xc)xac(?:xcxac)*w
tests/lookaround/product_reseed.rxt|(?<!xb)x(?!ab)ac(?:xbx(?!ab)ac)*w
tests/lookaround/product_reseed.rxt|(?<!xbc)xac(?:xbcxac)*d
tests/lookaround/product_reseed.rxt|(?<!xc)x(?!ab)a[bc](?:xcx(?!ab)a[bc])*w
'
# file | subject | startpos | end of `_match` (`-` none), libpcre2 ANCHORED | pattern (last: it may hold '|')
MATCHES='
tests/lookaround/product_prime.rxt|abc|2|3|(?<=ab)c
tests/lookaround/product_prime.rxt|abc|1|-|(?<=ab)c
tests/lookaround/product_prime.rxt|xabcabc|6|7|(?<=ab)c
tests/lookaround/product_prime.rxt|abcx|3|4|(?<=abc)x
tests/lookaround/product_prime.rxt|acx|2|3|(?<=a[bc])x
tests/lookaround/product_prime.rxt|abc|2|-|(?<!ab)c
tests/lookaround/product_prime.rxt|bc|1|2|(?<!ab)c
tests/lookaround/product_prime.rxt|ax|1|2|x(?<=ax)
tests/lookaround/product_prime.rxt|ab|1|2|(?<=a)b(?<=ab)
tests/lookaround/product_prime.rxt|xxab|1|4|x*(?=ab)[ab]+
tests/lookaround/product_prime.rxt|aaaax|4|5|(?<=aaaa)x
tests/lookaround/product_prime.rxt|aaaax|3|-|(?<=aaaa)x
tests/lookaround/product_prime.rxt|aaaaax|5|6|(?<=aaaa)x
tests/lookaround/product_prime.rxt|aabx|3|4|(?<=aab)x
tests/lookaround/product_prime.rxt|abx|2|-|(?<=aab)x
tests/lookaround/product_value.rxt|barbaz|0|3|bar(?=baz)
tests/lookaround/product_value.rxt|abcda|0|2|abcd\b|ab(?=cd)d*
'
# the scan-edge chain's witness (r172 CENSUS-1): `x(?=y{300})` on x + 300 y
# emits the chain record `forward_accept_value = 301u` in `rx_match`
MATCHES="$MATCHES
tests/lookaround/product_value.rxt|x$(printf 'y%.0s' $(seq 300))|0|1|x(?=y{300})
"
# pattern | the role's table the artifact must carry
ROLES='
(?<=ab)c?|retry_primed_seed_state[
(?<=ab)c|anchored_primed_seed_state[
(?<=ab)c|forward_primed_seed_state[
x*(?=ab)[ab]+|reverse_primed_seed_state[
'
# pattern | side | the walk SHAPE its emitted `<prefix>_prime_<side>` takes (r205
# R-3): the three shapes are answer-identical BY CONSTRUCTION, so no answer
# cell can see a defect that sends SYNC or FOLD down to the plain walk; only
# the walk's text can. sync: the side's scan loop (forward: back from `position`
# to `low`; reverse: on from `position` to `high`) over `_prime_<side>_sync[`;
# fold: the count expression and no table; walk: the table loop, no scan, no
# fold. Two lines per shape, one per direction; each pattern is a
# product_walk.rxt witness.
SHAPES='
(?<=ab)c|fwd|sync
a+(?=baz)|rev|sync
(?<=(?s).{3})x|fwd|fold
a+(?=(?s).{4})|rev|fold
(?<=a(?s).{2})x|fwd|walk
x+(?=(?s).a)|rev|walk
'
# file | pattern | subject | `_next` list from 0, libpcre2's global loop
FINDALL='
tests/lookaround/product_value.rxt|(?=ab)|a|ab|(0,0)(0,1)
tests/lookaround/product_value.rxt|(?=ab)|a|abab|(0,0)(0,1)(2,2)(2,3)
tests/lookaround/product_value.rxt|(?=ab)|a|xab|(1,1)(1,2)
'
# subject | startpos | `_search`'s span (`-` none, libpcre2) | pattern (last:
# it may hold '|'): the walk keeps K176's test and never takes it
DEADSTART='
xab|0|0,0|x*(?!ab)
xaaab|0|0,0|x*(?!a{3}b)
xab|0|0,0|[ab]*(?!ab)
xxab|0|0,1|x+(?!ab)
bab|0|0,0|[ax]*(?!ab)
xbc|0|0,0|x*(?!a|bc)
ab|0|0,0|x*(?=ab)
ab|0|0,0|[ab]*(?=ab)
a123|0|0,1|\w+(?=\d{3})
'
RESOLVE='
|abc|2|2,3|reverse_floor = 0;|(?<=ab)c+
|xabc|3|3,4|reverse_state = rx_reverse_twin[reverse_state];|(?<=ab)c+
|abcabc|5|5,6|reverse_state = rx_reverse_twin[reverse_state];|(?<=ab)c+
|xabc|1|3,4|reverse_state = rx_reverse_twin[reverse_state];|(?<=ab)c+
|aaabc|2|4,5|reverse_state = rx_reverse_twin[reverse_state];|(?<=ab)c+
--harness=no-premul-table|abc|2|2,3|RX_DFA_TABLE "indexed"|(?<=ab)c+
--harness=no-premul-table|aabc|2|3,4|RX_DFA_TABLE "indexed"|(?<=ab)c+
--harness=no-premul-table|xabc|3|3,4|RX_DFA_TABLE "indexed"|(?<=ab)c+
|ab cd|3|3,5|reverse_floor = 0;|(?<![a-z]{2})\b\w+
|ab1 cd|4|4,6|reverse_floor = 0;|(?<![a-z]{2})\b\w+
|cc|0|0,2|rx_reverse_is_accepting_at_edge[reverse_state]|(?<!ab)c+
|bcc|1|1,3|rx_reverse_is_accepting_at_edge[reverse_state]|(?<!ab)c+
--harness=no-premul-table|c|0|0,1|rx_reverse_is_accepting_at_edge[|(?<!ab)c+
--harness=no-premul-table|cc|1|1,2|rx_reverse_is_accepting_at_edge[|(?<!ab)c+
||0|0,0|rx_reverse_is_accepting_at_edge[|(?<!ab)c*\z
'
# DECLINE (U2e-2 (i), lane u2e2b6; ONE-DECLINE-TABLE since U3 step 1, r175
# GENERAL-5, ruling R-2): the witness cells live in src/ir/dfa.c's
# `decline_rows[]` `witness` column, read by tests/lookaround/
# decline_witnesses.py (this script keeps NO list of its own): `site|entry|
# subject|startpos|answer|pattern` (pattern last). One or more cells per
# `PcrecDeclineSite` whose DELETION (its reader call removed, its `cand_rows[]`
# `.decline` role emptied, or its row's fact set emptied) moves the witness's
# artifact AND its answer: compiled under the levers, `entry` s = `_search`
# from startpos (answer `a,b` or `-`), m = `_match` (answer the end or `-`);
# every answer libpcre2 10.46's (ANCHORED for m), the subject read with printf
# %b. The reader-deletion plants are S4253, S4255-S4258, S4301, S4302 (S4254,
# window-reseed's, retired by U3 3d-B with the row's `cost` kind: its net is
# now S4489 on the STAMPS section, review r208 CHECK-3; pinned's go
# red as a COMPILE failure: a second guard behind the reader,
# checkers.md (i); S4412/S4413 remove those guards too); the GENERATED plants
# (DECLINE_PLANTS below, `--plants`) empty each witnessed row's fact set.
# A row of the declared kind `cost` (DECLINE_COST: `landmark`, which declines
# on PRICE, no answer red by construction; S3998/S4000 its nets) has no cell.
# The site column is TIED TO THE SITE TABLE (r175 CHECKS-3, K35): every row of
# `decline_rows[]` carries cells or the `cost` kind (an empty column is red),
# and the row count is pinned.
DECLINE_ROWS="$(python3 -I tests/lookaround/decline_witnesses.py src/ir/dfa.c)" ||
    { echo "FAIL: product-emit: the decline_rows[] witness column is unreadable"; exit 2; }
DECLINE="$(printf '%s\n' "$DECLINE_ROWS" | grep -v -e '|cost$' -e '|-$')"
DECLINE_COST="$(printf '%s\n' "$DECLINE_ROWS" | sed -n 's/|cost$//p')"

# THE GENERATED DECLINE PLANTS (U3 step 1 ONE-DECLINE-TABLE, ruling R-2): one
# plant per WITNESSED `decline_rows[]` row, GENERATED from the table: the row's
# fact set emptied (`{ "site", FACTS,` -> `{ "site", 0,`), so
# `pcrec_dfa_site_declines` never declines that site; `--plant ID`/`--plants`
# builds a planted copy of the tree and requires its own witness cell red (a
# FAIL line `decline SITE`). The id map is the only hand part; the tie below
# holds it to the witnessed rows both ways. Applied through tests/lib/plants.py
# (dialect wreply); `--plant-check` is scripts/m6read_check_sab_anchors.py's
# pass (no build, no lock).
# U3 3d-B (lane u3bb): window-reseed=S4416 RETIRED (the row is a `cost` row:
# emptied, it moves no answer; until K186's fix it made fact-FAILS compiles
# REFUSE, which the class fix removed, so its net is a stamp: S4489, the
# STAMPS section, r208 CHECK-3); hat-reseed=S4482 added (its witness
# fact-FAILS; red as a gcc compile failure of the emitted C, not an answer:
# the one-byte `<m>_seed_state` is not emitted on a primed machine, r208
# CHECK-5).
DECLINE_PLANTS="reseed=S4415 pinned=S4417 landing=S4418 scan-head=S4419 rev-end=S4420 cover-entry=S4421 cover-accept=S4422 hat-reseed=S4482"
PLANTS="$(for kv in $DECLINE_PLANTS; do printf '%s ' "${kv#*=}"; done)"
PLANT_TWINS=""
# plant_spec ID: the plant's one edit, generated from the row's text in dfa.c
plant_spec() {
    local kv site="" from
    for kv in $DECLINE_PLANTS; do [ "${kv#*=}" = "$1" ] && site="${kv%%=*}"; done
    [ -n "$site" ] || return 1
    from="$(grep -oE "= \{ \"$site\", +[A-Z0-9_ |]+," "$ROOT/src/ir/dfa.c")" || return 1
    case "$1" in
        *) echo "src/ir/dfa.c@@$from@@$(printf '%s' "$from" | sed -E 's/, +[A-Z0-9_ |]+,$/, 0,/')" ;;
    esac
}
# the one lister (K225: `git ls-files` lists nothing in a tree with no .git); floor 100:
# the plant pass's self-test copies hold about 300 files
. "$ROOT/tests/lib/list_files.sh"
tracked_files() { list_files "$ROOT" 100 . | tr '\n' '\0'; }
if [ "${1:-}" = "--plant-check" ]; then
    case "${2:-check}" in check|dump) ;; *) echo "--plant-check [check|dump]" >&2; exit 2 ;; esac
    args=()
    for id in $PLANTS; do
        if e="$(plant_spec "$id")"; then args+=(--plant "$id" 1 "$e"); else args+=(--plant "$id" 0); fi
    done
    exec python3 -I "$ROOT/tests/lib/plants.py" "${2:-check}" wreply "$ROOT" "$ROOT/tests/lookaround/run_product_emit.sh" \
        --labels <(declare -f plant_spec) --files base <(tracked_files) --twins "$PLANT_TWINS" -- "${args[@]}"
fi
if [ "${1:-}" = "--plant" ] || [ "${1:-}" = "--plants" ]; then
    # a tree build per plant: over the sweep cap, so under the box lock
    if ! bash "$ROOT/scripts/boxlock" held; then
        exec bash "$ROOT/scripts/boxlock" run --label prodemit-plants -- bash "${BASH_SOURCE[0]}" "$@"
    fi
    ids="${2:-}"; [ "$1" = "--plants" ] && ids="$PLANTS"
    [ -n "$ids" ] || { echo "FAIL: --plant needs an id ($PLANTS)"; exit 2; }
    PW="$(mktemp -d "$TMPDIR/product_emit_plants.XXXXXX")" || exit 2
    trap 'rm -rf "$PW"' EXIT
    red=0 n=0
    for id in $ids; do
        n=$((n + 1))
        e="$(plant_spec "$id")" || { echo "FAIL: no plant $id"; exit 2; }
        site=""; for kv in $DECLINE_PLANTS; do [ "${kv#*=}" = "$id" ] && site="${kv%%=*}"; done
        d="$PW/$id"; mkdir -p "$d"
        tracked_files | tar --null -T - -cf - | tar -xf - -C "$d" || { echo "FAIL: $id: copy"; exit 2; }
        python3 -I "$ROOT/tests/lib/plants.py" apply wreply "$d" -- "$e" || { echo "FAIL: $id: does not apply"; exit 2; }
        "$TIMEOUT_BIN" 900 make -C "$d" -j"${JOBS:-16}" all >"$PW/$id.build.log" 2>&1 ||
            { echo "FAIL: $id: the planted copy does not build"; exit 2; }
        env -u PCREC -u PCREC_HARNESS bash "$d/tests/lookaround/run_product_emit.sh" >"$PW/$id.log" 2>&1
        first="$(grep -m1 "^FAIL: product-emit: decline $site " "$PW/$id.log")"
        if [ -n "$first" ]; then red=$((red + 1)); echo "PLANT $id ($site): RED ($first)"
        else echo "PLANT $id ($site): GREEN (not caught: $(grep -c '^FAIL' "$PW/$id.log") other FAIL lines)"; fi
    done
    echo "plants: $red of $n red"
    [ "$red" -eq "$n" ]
    exit $?
fi
# CHKBUILDS (`nodes|flags|pattern`, checkers.md U3 step 1 NESTED-LOOP-GROWTH
# R1, r193 F19: its own binding, two-sided): under the lever and
# PCREC_DFA_BUILD_TRACE, the checker builds (`site=checker-*` lines) of EACH
# NFA (the run of them before its host's build line) EQUAL the distinct
# lookaround NODES the pattern hosts. Before R1 a counted repeat built one
# checker per COPY (docs/dev/lanes/u3plan_evidence/rev11_r1except.txt's
# `checkers` column: 2 on each of the five corpus rows, 26/65/130 on r161
# reps 2/5/10, 5001 and 200 on the F1/F2 rows, 3 on the pin row); after it,
# the `nodes` column. product_state_count.tsv excludes exactly these
# multi-occurrence rows, so no state-count pin sees R1. The F1 row runs
# under --harness=no-ctx-node (row 1 would take its `(?<=x)` copies).
CHKBUILDS='
1||(?=(?m))+a
1||(?:abc(?=ab)){2}
1||(?:(?<=foo)bar)+
1||(?:(?=ln)..){2}
1||(?:(?=ln)[a-z]{2}){2}
13||(?:n(?<=an{1,250})|o(?<=bo{1,250})|p(?<=cp{1,250})|q(?<=dq{1,250})|r(?<=er{1,250})|s(?<=fs{1,250})|t(?<=gt{1,250})|u(?<=hu{1,250})|v(?<=iv{1,250})|w(?<=jw{1,250})|x(?<=kx{1,250})|y(?<=ly{1,250})|z(?<=mz{1,250})){2}
13||(?:n(?<=an{1,250})|o(?<=bo{1,250})|p(?<=cp{1,250})|q(?<=dq{1,250})|r(?<=er{1,250})|s(?<=fs{1,250})|t(?<=gt{1,250})|u(?<=hu{1,250})|v(?<=iv{1,250})|w(?<=jw{1,250})|x(?<=kx{1,250})|y(?<=ly{1,250})|z(?<=mz{1,250})){5}
13||(?:n(?<=an{1,250})|o(?<=bo{1,250})|p(?<=cp{1,250})|q(?<=dq{1,250})|r(?<=er{1,250})|s(?<=fs{1,250})|t(?<=gt{1,250})|u(?<=hu{1,250})|v(?<=iv{1,250})|w(?<=jw{1,250})|x(?<=kx{1,250})|y(?<=ly{1,250})|z(?<=mz{1,250})){10}
2|--harness=no-ctx-node|(?<=ab{3})x(?:(?<=x)){5000}y
1||(?:(?<=a{40})a){200}
1||(?:(?<=ab{40})c){2,}
'
DEADCOST='
a*(?=b)
\w+(?=\W)
x*(?!a)
\b(?<![aeiou])\w+(?=[aeiou])
'

[ -x "$PCREC" ] || { echo "product-emit: $PCREC not built" >&2; exit 2; }
WORK="$(mktemp -d "$TMPDIR/product_emit.XXXXXX")" || exit 2
trap 'rm -rf "$WORK"' EXIT
fails=0 passes=0 nfiles=0 nblocks=0 nmatch=0 nfolds=0 ndeclined=0
bad() { echo "FAIL: product-emit: $*"; fails=$((fails + 1)); }
ok()  { echo "PASS: product-emit: $*"; passes=$((passes + 1)); }

# compile one pattern block under the levers into $WORK/art.c; 0 on success
compile() {   # pattern features
    "$TIMEOUT_BIN" 120 "$PCREC" $LEVERS -p rx --features "$2" -o "$WORK/art.c" \
        --pattern "$1" 2>"$WORK/err"
}

while IFS='|' read -r file table; do
    [ -n "$file" ] || continue
    nfiles=$((nfiles + 1))
    if [ ! -f "$file" ]; then bad "$file: listed and missing"; continue; fi
    out="$(PCREC="$PCREC" RXTFLAGS="$LEVERS" "$TIMEOUT_BIN" 1200 bash tests/harness/run.sh "$file" 2>&1)"
    pass=$(printf '%s\n' "$out" | sed -n 's/^cases passed: //p')
    fail=$(printf '%s\n' "$out" | sed -n 's/^cases failed: //p')
    cerr=$(printf '%s\n' "$out" | sed -n 's/^pattern-compile failures (distinct): //p')
    if [ "${pass:-0}" -gt 0 ] && [ "${fail:-1}" -eq 0 ] && [ "${cerr:-1}" -eq 0 ]; then
        ok "$file: $pass cases under the levers"
    else
        bad "$file: passed ${pass:-?} failed ${fail:-?} compile failures ${cerr:-?} under the levers"
        printf '%s\n' "$out" | grep -E '^FAIL' | head -5
    fi
    # REACH: every block's artifact is the DFA and carries the site's table
    blocks=0 reached=0
    while IFS=$'\t' read -r pat feats; do
        # the listing's cells are TSV-escaped (table_contract.md: `\\`,
        # `\t`, `\n`); a pattern with a backslash compiled as listed is
        # another pattern (`x\\n`, a literal backslash)
        printf -v pat '%b' "$pat"
        blocks=$((blocks + 1))
        if ! compile "$pat" "$feats"; then bad "$file: '$pat' does not compile: $(head -1 "$WORK/err")"; continue; fi
        if ! grep -q '^#define RX_ENGINE "dfa"' "$WORK/art.c"; then bad "$file: '$pat' is not a DFA artifact"; continue; fi
        if printf '%s\n' "$EDGE_FOLDS" | grep -qxF "$file|$pat"; then
            if grep -q 'rx_reverse_is_accepting_at_edge\[' "$WORK/art.c" ||
               ! grep -q 'rx_reverse_twin\[' "$WORK/art.c"; then
                bad "$file: '$pat' should FOLD its edge table (twin, no edge table)"; continue
            fi
            nfolds=$((nfolds + 1))
        elif printf '%s\n' "$DECLINED" | grep -qxF "$file|$pat"; then
            if grep -q "$table" "$WORK/art.c"; then
                bad "$file: '$pat' should DECLINE the reseed (it carries $table)"; continue
            fi
            ndeclined=$((ndeclined + 1))
        elif ! grep -q "$table" "$WORK/art.c"; then bad "$file: '$pat' carries no $table"; continue; fi
        reached=$((reached + 1))
    done < <("$TIMEOUT_BIN" 60 "$PCREC" --list-source "$file" |
             awk -F'\t' '/^#section/ { exit } !/^#/ && $1 == "pattern" { print $5 "\t" $7 }')
    nblocks=$((nblocks + blocks))
    if [ "$blocks" -gt 0 ] && [ "$reached" -eq "$blocks" ]; then
        ok "$file: $reached of $blocks blocks reach '$table' on RX_ENGINE \"dfa\""
    else
        bad "$file: $reached of $blocks blocks reach '$table'"
    fi
done <<< "$FILES"

# HYBRID (review r208 CHECK-1, U3 3d-B C-B1): every compile above forces
# `--engine=dfa`, where a VM hybrid is never built, so the scope assertion in
# dfa_form_derive (a lever hybrid's prefilter machine must be unprimed) had no
# cell here that could fail THROUGH it. These are UN-FORCED lever compiles of
# lookbehind VM hybrids (K < 0): each must exit 0 and stamp `hybrid`. Its
# sabotage row S4481 (the hybrid lowered from the product) is red here by
# the assertion's own refusal, on this witness, which is its REACH.
# TWO CELLS per witness ([K291]): by default the DFA finishes this witness's
# searches (`RX_VM_SEARCH "dfa"`), so no VM search sees the hybrid's machine
# and the plant changes nothing there. The `-fno-vm-free-search` cell keeps the
# VM search, the path the assertion guards; its stamp is checked.
HYBRIDS='
((?<=xyz)a+xyz)
'
nhyb=0
nvmsearch=0
while IFS= read -r pat; do
    [ -n "$pat" ] || continue
    if ! "$TIMEOUT_BIN" 120 "$PCREC" -p rx --features all -o "$WORK/art.c" \
            --pattern "$pat" 2>"$WORK/err"; then
        bad "hybrid: '$pat' does not compile un-forced: $(head -1 "$WORK/err")"; continue
    fi
    if ! grep -q '^#define RX_VM_PREFILTER "hybrid"' "$WORK/art.c"; then
        bad "hybrid: '$pat' is not a VM hybrid by default"; continue
    fi
    nhyb=$((nhyb + 1))
    if ! "$TIMEOUT_BIN" 120 "$PCREC" -p rx --features all -fno-vm-free-search -o "$WORK/art.c" \
            --pattern "$pat" 2>"$WORK/err"; then
        bad "hybrid: '$pat' does not compile under -fno-vm-free-search: $(head -1 "$WORK/err")"; continue
    fi
    if ! grep -q '^#define RX_VM_PREFILTER "hybrid"' "$WORK/art.c" ||
       ! grep -q '^#define RX_VM_SEARCH "vm"' "$WORK/art.c"; then
        bad "hybrid: '$pat' under -fno-vm-free-search is not a VM hybrid whose search the VM finishes"; continue
    fi
    nvmsearch=$((nvmsearch + 1))
done <<< "$HYBRIDS"
[ "$nhyb" -gt 0 ] && ok "hybrid: $nhyb product VM hybrid(s) compile un-forced" ||
    bad "hybrid: no product VM hybrid compiled (K35)"
[ "$nvmsearch" -gt 0 ] && ok "hybrid: $nvmsearch product VM hybrid(s) whose search the VM finishes compile" ||
    bad "hybrid: no product VM hybrid with a VM search compiled (K35)"

# STAMPS (review r208 CHECK-3): a `cost` decline row has no answer red by
# construction (decline_rows[], src/ir/dfa.c), so its net is the NEXT stamp
# of a primed artifact it keeps off a row family. WINDOW_RESEED (a price)
# keeps the window's RESEED alternative, and so the offset-set rows, off
# primed machines: emptied (S4489), these movers take `offset-set` instead of
# `handoff` (30 of the 153 byte lever movers move, u3bbfix V2 run).
# The two `none` rows bind the start-accept widening (S4620, r247 CHECKS-1+3):
# unanch_start's seed-image iterator reading only row 0 moves them off none.
# `stamp|pattern`, compiled under the levers.
STAMPS='
handoff|(?<!item )done
handoff|(?<=foo)bar
none|(?<=c|zca)a*
none|(?<=a|bc)d*
'
nstamp=0
while IFS='|' read -r want pat; do
    [ -n "$want" ] || continue
    if ! compile "$pat" all; then bad "stamp: '$pat' does not compile: $(head -1 "$WORK/err")"; continue; fi
    got=$(sed -n 's/^#define RX_DFA_PREFILTER "\(.*\)"$/\1/p' "$WORK/art.c")
    if [ "$got" != "$want" ]; then bad "stamp: '$pat' NEXT is '$got', want '$want'"; continue; fi
    nstamp=$((nstamp + 1))
done <<< "$STAMPS"
nstamp_want=$(printf '%s\n' "$STAMPS" | grep -c .)
[ "$nstamp" -eq "$nstamp_want" ] && ok "stamps: $nstamp NEXT stamps as declared" ||
    bad "stamps: $nstamp of $nstamp_want NEXT stamps as declared"

# `_match` from a start position (no `.rxt` line reaches it)
cat > "$WORK/drv.c" <<'EOF'
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "art.c"
int main(int argc, char **argv)
{
    rx_ctx c = {0};
    c.subject = (const unsigned char *)argv[1];
    c.len = strlen(argv[1]);
    c.pos = (size_t)atol(argv[2]);
    ptrdiff_t m = rx_match(&c);
    if (m >= 0) printf("%td\n", (ptrdiff_t)c.pos + m); else printf("-\n");
    return 0;
}
EOF
mfails0=$fails
while IFS='|' read -r file subj pos want pat; do
    [ -n "$file" ] || continue
    nmatch=$((nmatch + 1))
    if ! compile "$pat" all; then bad "_match '$pat': does not compile"; continue; fi
    if ! "$CC" -O1 -std=gnu11 -w -o "$WORK/drv" "$WORK/drv.c" -I"$WORK"; then
        bad "_match '$pat': the driver does not build"; continue
    fi
    got="$("$TIMEOUT_BIN" 10 "$WORK/drv" "$subj" "$pos")"
    [ "$got" = "$want" ] || bad "_match '$pat' on \"$subj\" from $pos: got $got, libpcre2 $want"
done <<< "$MATCHES"
if [ "$nmatch" -gt 0 ] && [ "$fails" -eq "$mfails0" ]; then
    ok "_match: $nmatch cells answer libpcre2's"
fi

# per-role REACH
nroles=0
while IFS='|' read -r pat table; do
    [ -n "$pat" ] || continue
    nroles=$((nroles + 1))
    if ! compile "$pat" lookaround; then bad "role '$pat': does not compile: $(head -1 "$WORK/err")"; continue; fi
    if grep -qF "$table" "$WORK/art.c"; then ok "role '$pat' carries $table"
    else bad "role '$pat' carries no $table"; fi
done <<< "$ROLES"

# the walk SHAPE of each side (r205 R-3): the text of `<prefix>_prime_<side>`
nshapes=0
while IFS='|' read -r pat side shape; do
    [ -n "$pat" ] || continue
    nshapes=$((nshapes + 1))
    if ! compile "$pat" all; then bad "shape '$pat': does not compile: $(head -1 "$WORK/err")"; continue; fi
    body="$(sed -n "/^static inline unsigned [a-z_0-9]*_prime_${side}(/,/^}/p" "$WORK/art.c")"
    if [ -z "$body" ]; then bad "shape '$pat': no ${side} walk emitted"; continue; fi
    case "$shape:$side" in
        sync:fwd) want='while (position > low && !' ;;
        sync:rev) want='while (position < high && !' ;;
        fold:*)   want=' ? ' ;;
        walk:*)   want="_prime_${side}_next[row" ;;
    esac
    if ! printf '%s\n' "$body" | grep -qF -- "$want"; then bad "shape '$pat' (${side}): the walk is not ${shape}-shaped (no \`$want\`)"; continue; fi
    case "$shape" in
        sync) printf '%s\n' "$body" | grep -q "_sync\[" || { bad "shape '$pat': sync shape reads no _sync[ table"; continue; } ;;
        fold) printf '%s\n' "$body" | grep -q "(unsigned)(" && ! printf '%s\n' "$body" | grep -q "_next\[" ||
                  { bad "shape '$pat': fold shape is not the table-free count"; continue; } ;;
        walk) if printf '%s\n' "$body" | grep -q "_sync\[\|(unsigned)("; then bad "shape '$pat': walk shape carries a sync scan or fold"; continue; fi ;;
    esac
    ok "shape '$pat' (${side}) is ${shape}"
done <<< "$SHAPES"
[ "$nshapes" -eq 6 ] || bad "shapes: $nshapes rows, expected 6 (a fast-path shape x a direction)"

# K176: a dead reverse start takes the no-start exit, sanitizer-clean
SAN="-fsanitize=address,undefined -fno-sanitize-recover=all"
if ! printf 'int main(void){return 0;}\n' | "$CC" $SAN -x c - -o "$WORK/probe" 2>/dev/null; then
    echo "SKIP: product-emit: $CC cannot build $SAN; the DEADSTART cells run plain (a SEGV still fails)" >&2
    SAN=""
fi
cat > "$WORK/sdrv.c" <<'EOF'
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include ART
int main(int argc, char **argv)
{
    ptrdiff_t caps[1][2];
    (void)argc;
    /* the subject lives in an EXACT-SIZE heap copy (r174 CHECKS-2): ASan
     * guards a malloc'd block's redzones, never argv storage, so a walk that
     * reads one byte below the subject (a floor-0 arm that stops stopping,
     * plant VNB) or past its end is a sanitizer report here */
    size_t len = strlen(argv[1]);
    unsigned char *subj = malloc(len ? len : 1);
    if (!subj) return 2;
    memcpy(subj, argv[1], len);
    int rc = rx_search(subj, len, (size_t)atol(argv[2]), caps);
    free(subj);
    if (rc == 1) printf("%td,%td\n", caps[0][0], caps[0][1]); else printf("-\n");
    return rc < 0;
}
EOF
ndead=0 dfails0=$fails
while IFS='|' read -r subj pos want pat; do
    [ -n "$pat" ] || continue
    ndead=$((ndead + 1))
    if ! compile "$pat" all; then bad "deadstart '$pat': does not compile: $(head -1 "$WORK/err")"; continue; fi
    grep -q '^ *if (rx_reverse_is_dead(reverse_state)) return 0;$' "$WORK/art.c" ||
        bad "deadstart '$pat': RECOVER's dead-entry test is gone (the seeded fact answered no)"
    # the marked copy: the dead-entry statement also writes K176-DEAD-ENTRY
    sed 's/^\( *if (rx_reverse_is_dead(reverse_state))\) return 0;$/\1 { fputs("K176-DEAD-ENTRY\\n", stderr); return 0; }/' \
        "$WORK/art.c" > "$WORK/mark.c"
    if ! "$CC" -O1 -g -std=gnu11 -w $SAN -DART='"art.c"' -I"$WORK" -o "$WORK/sdrv" "$WORK/sdrv.c" ||
       ! "$CC" -O1 -std=gnu11 -w -DART='"mark.c"' -I"$WORK" -o "$WORK/mdrv" "$WORK/sdrv.c"; then
        bad "deadstart '$pat': the driver does not build"; continue
    fi
    got="$(ASAN_OPTIONS=detect_leaks=0 "$TIMEOUT_BIN" 20 "$WORK/sdrv" "$subj" "$pos" 2>"$WORK/san")"
    rc=$?
    if [ "$rc" -ne 0 ] || grep -qE 'runtime error|AddressSanitizer' "$WORK/san"; then
        bad "deadstart '$pat' on \"$subj\" from $pos: rc $rc $(grep -m1 -E 'runtime error|ERROR: AddressSanitizer' "$WORK/san" | cut -c1-120)"
        continue
    fi
    [ "$got" = "$want" ] || bad "deadstart '$pat' on \"$subj\" from $pos: got $got, libpcre2 $want"
    "$TIMEOUT_BIN" 20 "$WORK/mdrv" "$subj" "$pos" 2>"$WORK/mark" >/dev/null
    grep -q K176-DEAD-ENTRY "$WORK/mark" &&
        bad "deadstart '$pat' on \"$subj\" from $pos: the dead entry was TAKEN (the decoded seed is dead: the machines disagree)"
done <<< "$DEADSTART"
if [ "$ndead" -gt 0 ] && [ "$fails" -eq "$dfails0" ]; then
    ok "deadstart: $ndead cells keep K176's test, never take it, answer libpcre2's, sanitizer-clean${SAN:+ under ASan+UBSan}"
fi

# DECLINE cells ((i)): one per decline site, libpcre2's answer under the levers
ndecl=0 xfails0=$fails ranwsites=""
while IFS='|' read -r dsite dent dsubj dpos dwant dpat; do
    [ -n "$dpat" ] || continue
    ndecl=$((ndecl + 1)) ranwsites="$ranwsites$dsite
"
    printf -v dsubj '%b' "$dsubj"
    if ! compile "$dpat" all; then bad "decline $dsite '$dpat': does not compile: $(head -1 "$WORK/err")"; continue; fi
    if [ "$dent" = m ]; then
        "$CC" -O1 -std=gnu11 -w -o "$WORK/drv" "$WORK/drv.c" -I"$WORK" &&
            got="$("$TIMEOUT_BIN" 10 "$WORK/drv" "$dsubj" "$dpos")" ||
            { bad "decline $dsite '$dpat': the driver does not build"; continue; }
    else
        "$CC" -O1 -std=gnu11 -w -DART='"art.c"' -I"$WORK" -o "$WORK/xdrv" "$WORK/sdrv.c" &&
            got="$("$TIMEOUT_BIN" 10 "$WORK/xdrv" "$dsubj" "$dpos")" ||
            { bad "decline $dsite '$dpat': the driver does not build or run"; continue; }
    fi
    [ "$got" = "$dwant" ] || bad "decline $dsite '$dpat' ($dent) from $dpos: got $got, libpcre2 $dwant"
done <<< "$DECLINE"
# r195 NEWCHECKS-1: the cell count is PINNED (a deleted cell was green at 9; the
# reader reds a malformed one, so a cell cannot be skipped by a dropped field)
# U3 3d-B: 12 (reseed 1 -> 3, window-reseed 1 -> cost, hat-reseed 1 new)
[ "$ndecl" -eq 12 ] || bad "decline: $ndecl witness cells ran, pinned 12 (re-derive DELIBERATELY)"
if [ "$ndecl" -eq 12 ] && [ "$fails" -eq "$xfails0" ]; then
    ok "decline: $ndecl decline-site witnesses answer libpcre2's (U2e-2 (i))"
fi
# THE TIE to the site table (r175 CHECKS-3): the table's names, read from the
# table itself, against the union of the two lists, each name in exactly one
export LC_ALL=C   # K35: sort/comm/uniq below compare site names byte-wise
tsites="$(sed -n 's/^ *\[PCREC_DSITE_[A-Z_]*\] *= *{ *"\([a-z-]*\)".*/\1/p' src/ir/dfa.c | sort)"
ntsites=$(printf '%s\n' "$tsites" | grep -c .)
listed="$( { printf '%s\n' "$DECLINE" | cut -d'|' -f1 | grep . | sort -u | sed 's/$/ cell/';
             printf '%s\n' $DECLINE_COST | sed 's/$/ cost/'; } | sort)"
dup="$(printf '%s\n' "$listed" | cut -d' ' -f1 | uniq -d | tr '\n' ' ')"
[ -z "$dup" ] || bad "decline tie: site(s) listed under more than one kind: $dup"
miss="$(comm -23 <(printf '%s\n' "$tsites") <(printf '%s\n' "$listed" | cut -d' ' -f1 | sort -u) | tr '\n' ' ')"
extra="$(comm -13 <(printf '%s\n' "$tsites") <(printf '%s\n' "$listed" | cut -d' ' -f1 | sort -u) | tr '\n' ' ')"
[ -z "$miss" ] || bad "decline tie: decline_rows[] site(s) with no cell or cost row: $miss"
[ -z "$extra" ] || bad "decline tie: listed site(s) not in decline_rows[]: $extra"
[ "$ntsites" -eq 10 ] || bad "decline tie: decline_rows[] has $ntsites named rows, pinned 10 (re-derive DELIBERATELY; U3 3d-B added hat-reseed)"
wsites="$(printf '%s' "$ranwsites" | grep . | sort -u)"   # the cells that RAN
psites="$(for kv in $DECLINE_PLANTS; do echo "${kv%%=*}"; done | sort)"
[ "$wsites" = "$psites" ] || bad "decline tie: the generated plants' sites ($(echo $psites)) are not the witnessed rows ($(echo $wsites))"
[ -z "$dup$miss$extra" ] && [ "$ntsites" -eq 10 ] && [ "$wsites" = "$psites" ] &&
    ok "decline tie: the $ntsites decline_rows[] sites are each one cell or cost row, each witnessed row one generated plant"

# STATE COUNT (U2e-2 gate item 4, lane u2e2b6): tests/lookaround/
# product_state_count.tsv's 51 census rows; the lever-on minimized SEARCH
# count (PCREC_DFA_BUILD_TRACE's `site=search` line) must be <= the census's
# n_after (the empirical ceiling, red only by growth) AND equal the row's
# exact pin (two-sided: a shrink is a finding too); the row count is pinned.
# The default (no forced engine; the lever alone until U3 step 4c): six rows are fixed-place groups on the VM,
# whose search the DFA finishes (U4d-iv): the exact machine is counted, not the VM's start filter.
nsc=0 scfails0=$fails
while IFS=$'\t' read -r scid scceil scpin scpat; do
    case "$scid" in ''|'#'*) continue ;; esac
    nsc=$((nsc + 1))
    scm="$(PCREC_DFA_BUILD_TRACE=1 "$TIMEOUT_BIN" 120 "$PCREC" -p rx --features all \
            -o "$WORK/sc.c" --pattern "$scpat" 2>&1 | grep -P 'site=search\t' | grep -o 'minimized=[0-9]*' |
            head -1 | cut -d= -f2)"
    if [ -z "$scm" ]; then bad "state count $scid '$scpat': no search build traced"; continue; fi
    [ "$scm" -le "$scceil" ] || bad "state count $scid '$scpat': minimized $scm > the census n_after $scceil"
    [ "$scm" -eq "$scpin" ] || bad "state count $scid '$scpat': minimized $scm, pinned $scpin (re-pin only with a reason)"
done < tests/lookaround/product_state_count.tsv
[ "$nsc" -eq 51 ] || bad "state count: $nsc rows, pinned 51"
if [ "$nsc" -eq 51 ] && [ "$fails" -eq "$scfails0" ]; then
    ok "state count: 51 census rows within n_after and at their exact pins"
fi

# CHKBUILDS: one checker build per hosted node, per NFA (R1)
nchkb=0 kbfails0=$fails
while IFS='|' read -r kbn kbflags kbpat; do
    [ -n "$kbpat" ] || continue
    nchkb=$((nchkb + 1))
    kbg="$(PCREC_DFA_BUILD_TRACE=1 "$TIMEOUT_BIN" 120 "$ROOT/tests/lib/pcrec_lever" "$PCREC" $kbflags -p rx --features all \
            -o "$WORK/kb.c" --pattern "$kbpat" 2>&1 |
        awk -F'\t' '/^DFABUILD\t/ { split($2, a, "=");
                       if (a[2] ~ /^checker-/) c++; else if (c) { printf "%d ", c; c = 0 } }
                     END { if (c) printf "%d ", c }')"
    if [ -z "$kbg" ]; then bad "checker builds '${kbpat:0:60}': no checker build traced"; continue; fi
    for kbc in $kbg; do
        [ "$kbc" -eq "$kbn" ] ||
            { bad "checker builds '${kbpat:0:60}' $kbflags: an NFA built $kbc checkers for $kbn hosted node(s) (groups: $kbg)"; break; }
    done
done <<< "$CHKBUILDS"
[ "$nchkb" -eq 11 ] || bad "checker builds: $nchkb rows, pinned 11"
if [ "$nchkb" -eq 11 ] && [ "$fails" -eq "$kbfails0" ]; then
    ok "checker builds: 11 rows build one checker per hosted node per NFA (NESTED-LOOP-GROWTH R1)"
fi

# RESOLVE cells: twin REACH + floor/layout REACH, sanitizer-clean, libpcre2's span
nres=0 rfails0=$fails
while IFS='|' read -r rflags subj pos want reach pat; do
    [ -n "$pat" ] || continue
    nres=$((nres + 1))
    if ! "$TIMEOUT_BIN" 120 "$PCREC" $LEVERS $rflags -p rx --features all -o "$WORK/art.c" \
            --pattern "$pat" 2>"$WORK/err"; then
        bad "resolve '$pat' $rflags: does not compile: $(head -1 "$WORK/err")"; continue
    fi
    grep -q 'rx_reverse_twin\[' "$WORK/art.c" || { bad "resolve '$pat' $rflags: no twin table"; continue; }
    grep -qF "$reach" "$WORK/art.c" || { bad "resolve '$pat' $rflags: the artifact carries no \`$reach\`"; continue; }
    if ! "$CC" -O1 -g -std=gnu11 -w $SAN -DART='"art.c"' -I"$WORK" -o "$WORK/sdrv" "$WORK/sdrv.c"; then
        bad "resolve '$pat': the driver does not build"; continue
    fi
    got="$(ASAN_OPTIONS=detect_leaks=0 "$TIMEOUT_BIN" 20 "$WORK/sdrv" "$subj" "$pos" 2>"$WORK/san")"
    rc=$?
    if [ "$rc" -ne 0 ] || grep -qE 'runtime error|AddressSanitizer' "$WORK/san"; then
        bad "resolve '$pat' on \"$subj\" from $pos: rc $rc $(grep -m1 -E 'runtime error|ERROR: AddressSanitizer' "$WORK/san" | cut -c1-120)"
        continue
    fi
    [ "$got" = "$want" ] || bad "resolve '$pat' $rflags on \"$subj\" from $pos: got $got, libpcre2 $want"
done <<< "$RESOLVE"
if [ "$nres" -gt 0 ] && [ "$fails" -eq "$rfails0" ]; then
    ok "resolve: $nres cells reach their twin/floor/layout text, answer libpcre2's${SAN:+, sanitizer-clean under ASan+UBSan}"
fi

# FINDALL: `_next` lists from offset 0 (empty matches retry through `__retry`)
cat > "$WORK/fdrv.c" <<'EOF'
#include <stdio.h>
#include <string.h>
#include "art.c"
int main(int argc, char **argv)
{
    ptrdiff_t caps[RX_NCAPS][2];
    (void)argc;
    rx_iter it = rx_iter_init((const unsigned char *)argv[1], strlen(argv[1]));
    while (rx_next(&it, caps)) printf("(%td,%td)", caps[0][0], caps[0][1]);
    printf("\n");
    return 0;
}
EOF
nfind=0 ffails0=$fails
while IFS='|' read -r file rest; do
    [ -n "$file" ] || continue
    nfind=$((nfind + 1))
    want="${rest##*|}"; rest="${rest%|*}"; subj="${rest##*|}"; pat="${rest%|*}"
    if ! compile "$pat" lookaround; then bad "findall '$pat': does not compile: $(head -1 "$WORK/err")"; continue; fi
    if ! "$CC" -O1 -std=gnu11 -w -o "$WORK/fdrv" "$WORK/fdrv.c" -I"$WORK"; then
        bad "findall '$pat': the driver does not build"; continue
    fi
    got="$("$TIMEOUT_BIN" 10 "$WORK/fdrv" "$subj")"
    [ "$got" = "$want" ] || bad "findall '$pat' on \"$subj\": got $got, libpcre2 $want"
done <<< "$FINDALL"
if [ "$nfind" -gt 0 ] && [ "$fails" -eq "$ffails0" ]; then
    ok "findall: $nfind lists answer libpcre2's"
fi

# DEADCOST: default compiles, no levers
ncost=0 cfails0=$fails
while IFS= read -r pat; do
    [ -n "$pat" ] || continue
    ncost=$((ncost + 1))
    if ! "$TIMEOUT_BIN" 120 "$PCREC" -p rx --features all -o "$WORK/cost.c" --pattern "$pat" 2>"$WORK/err"; then
        bad "deadcost '$pat': does not compile: $(head -1 "$WORK/err")"; continue
    fi
    if ! grep -q '^#define RX_ENGINE "dfa"' "$WORK/cost.c" || ! grep -q 'rx_reverse_seed_state\[' "$WORK/cost.c"; then
        bad "deadcost '$pat': not a seeded RECOVER walk on the DFA (the row no longer reaches the site)"; continue
    fi
    grep -q 'if (rx_reverse_is_dead(reverse_state)) return 0;' "$WORK/cost.c" &&
        bad "deadcost '$pat': the default artifact carries RECOVER's dead-entry test, which no forward accept reaches"
done <<< "$DEADCOST"
if [ "$ncost" -gt 0 ] && [ "$fails" -eq "$cfails0" ]; then
    ok "deadcost: $ncost default artifacts carry no unreachable dead-entry test"
fi

nfolds_want=$(printf '%s\n' "$EDGE_FOLDS" | grep -c .)
[ "$nfolds" -eq "$nfolds_want" ] || bad "edge folds: $nfolds of $nfolds_want listed blocks fold (STRUCTURE-2)"
ndeclined_want=$(printf '%s\n' "$DECLINED" | grep -c .)
[ "$ndeclined" -eq "$ndeclined_want" ] || bad "declined: $ndeclined of $ndeclined_want listed blocks compile and decline the reseed (K186)"
if [ "$nfiles" -eq 0 ] || [ "$nblocks" -eq 0 ] || [ "$nroles" -eq 0 ] || [ "$ndead" -eq 0 ] || [ "$ncost" -eq 0 ] || [ "$nfind" -eq 0 ] || [ "$nres" -eq 0 ] || [ "$ndecl" -eq 0 ] || [ "$nsc" -eq 0 ] || [ "$nchkb" -eq 0 ]; then
    bad "an empty population ($nfiles files, $nblocks blocks, $nroles roles, $ndead deadstart cells, $ncost deadcost rows, $nfind findall lists, $nres resolve cells, $ndecl decline cells, $nsc state-count rows, $nchkb checker-build rows)"
fi
echo "product-emit: $nfiles file(s), $nblocks blocks ($nfolds edge folds, $ndeclined declined), $nmatch _match cells, $nroles roles, $ndead deadstart cells, $ncost deadcost rows, $nfind findall lists, $nres resolve cells"
echo "checks passed: $passes"
echo "checks failed: $fails"
[ "$fails" -eq 0 ]
