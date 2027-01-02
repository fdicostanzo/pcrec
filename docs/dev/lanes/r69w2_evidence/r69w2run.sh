#!/usr/bin/env bash
# r69w2run.sh STEP B RUN T CC J CPU: the steps of lane r69w2's check job (NNN-kit-r69w2time; D233 (3)), one per call. It reads job 107's
# BUILD B (R-69 v2's objects, texts, driver and tools, verified by the job against B's own manifest before this file runs) and
# writes ONLY under RUN. T = RUN/tools (this lane's files, each checked by the job against its sha256 pin). Nothing of B is changed.
#   listing  the walk's byte loops of job 114's OWN objects (B/so, arms O N O2) for the rows: loop69w2.py (head offset, length,
#            64-byte lines per placement, the instructions) -> RUN/loops114.txt; B/place.txt's lines for the rows -> RUN/place114.txt;
#            the TEXT-PINNED split of job 114's losers (B/place.txt joined with cause114.tsv) -> RUN/pinned_split.txt
#   build    the one-change arms, each x 4 placements the way job 107 built O and N (gcc -O2 -w -fPIC -S, place69b.py pad Z right
#            before the search functions, gcc -O2 -w -shared -fPIC): NH = N's text less the hint (mkvar69w2.py nohint), NA = N's
#            text with -falign-loops=64, OA = O's text with -falign-loops=64; O, N, O2 are B's own objects, linked in by name (the
#            timed objects of job 114, unchanged); their listing -> RUN/loopsvar.txt; RUN/texts.tsv = B/texts.tsv's lines of the rows
#   time     ptime69w2.py (R-67's timer, arms as an argument) --check, then the timing on core CPU -> RUN/times.out
#   read     check69w2.py --selftest, then check69w2.py RUN/times.out cause114.tsv cause114_swap.tsv pred69w2.tsv loops -> RUN/check.txt
# Each step prints one `r69w2 STEP COMPLETE ...` line or exits non-zero.
set -u
[ $# = 7 ] || { echo "usage: r69w2run.sh STEP B RUN T CC J CPU" >&2; exit 2; }
STEP=$1 B=$2 RUN=$3 T=$4 CC=$5 J=$6 CPU=$7
ROWS="b0000 b0002 b0022 b0027 b0028 b0029 b0031 b0032 b0033 b0038 b0039 b0041 b0044 b0047 b0052 b0054 b0057 b0061 b0062 b0064 b0067 b0079 b0086 b0088 b0091 b0107 b0108 b0112 b0149 b0162 b0174 b0180 b0184 b0188 b0197 b0207 b0219 b0238 b0246 b0001 b0003 b0025 b0037"
ARMS=O,N,O2,NH,NA,OA
export TMPDIR=$RUN/tmp
mkdir -p "$TMPDIR" || exit 1
case $STEP in
listing)
  python3 -I -B "$T/loop69w2.py" "$B/tools/place69b.py" "$B/so" O,N,O2 $ROWS > "$RUN/loops114.txt" || exit 1
  for i in $ROWS; do grep "^$i " "$B/place.txt"; done > "$RUN/place114.txt" || exit 1
  python3 -I -B - "$B/place.txt" "$T/cause114.tsv" "$B/in/timed69b.tsv" > "$RUN/pinned_split.txt" <<'EOF' || exit 1
import collections, sys
pin = collections.defaultdict(set)
for l in open(sys.argv[1], encoding='latin-1'):
    f = l.split()
    if len(f) > 2 and f[1] in ('O', 'N', 'O2'):
        pin[f[1]].update([f[0]] if 'TEXT-PINNED' in l else [])
L = [l.rstrip('\n').split('\t') for l in open(sys.argv[2], encoding='latin-1') if l[:1] == 'b']
rows = {f[0]: f for f in (l.rstrip('\n').split('\t') for l in open(sys.argv[3], encoding='latin-1')) if f[13] == 'fresh' and f[5] in ('c1', 'c2', 'c3', 'c4')}
for c in ('wd', 'z'):
    R = [i for i in rows if rows[i][12] == c]
    for a in ('N', 'O'):
        lose = [f for f in L if f[1] == c]
        lp = sum(f[0] in pin[a] for f in lose)
        print('PINSPLIT %s arm %s: rows %d, text-pinned %d (%.0f %%); cells over 1.10 %d, on %s-pinned rows %d (%.0f %%); losing rows %d, pinned %d' % (
            c, a, len(R), sum(i in pin[a] for i in R), 100 * sum(i in pin[a] for i in R) / max(1, len(R)), len(lose), a, lp,
            100 * lp / max(1, len(lose)), len({f[0] for f in lose}), len({f[0] for f in lose} & pin[a])))
    for g in sorted({f[5] for f in L if f[1] == c}):
        x = [f for f in L if f[1] == c and f[5] == g]
        print('PINSPLIT %s %-10s cells %2d: N pinned %2d, O pinned %2d' % (c, g, len(x), sum(f[0] in pin['N'] for f in x), sum(f[0] in pin['O'] for f in x)))
EOF
  cat "$RUN/pinned_split.txt"
  echo "r69w2 listing COMPLETE loops $(grep -c '^LOOP ' "$RUN/loops114.txt") place $(wc -l < "$RUN/place114.txt" | tr -d ' ')" ;;
build)
  mkdir -p "$RUN/so" "$RUN/c/NH" || exit 1
  for i in $ROWS; do
    for a in O N O2; do for z in 0 16 32 48; do
      [ -f "$B/so/$i.$a.$z.so" ] || { echo "no $B/so/$i.$a.$z.so"; exit 1; }
      ln -sf "$B/so/$i.$a.$z.so" "$RUN/so/$i.$a.$z.so"; ln -sf "$B/so/$i.$a.$z.s" "$RUN/so/$i.$a.$z.s"; done; done
    cp "$B/c/N/$i.h" "$RUN/c/NH/" 2>/dev/null
    python3 -I -B "$T/mkvar69w2.py" nohint "$B/c/N/$i.c" "$RUN/c/NH/$i.c"; rc=$?
    case $rc in 0) ;; 3) echo "NH-COPY $i (no gcc arm: NH is N's text)" >> "$RUN/nh_copies.txt" ;; *) echo "mkvar failed on $i ($rc)"; exit 1 ;; esac
  done
  mkv() { # ID ARM SRCDIR EXTRA: the arm's .s once, then x 4 placements, as job 107's mkso
    $CC -O2 $4 -w -fPIC -S -I "$3" -o "$RUN/so/$1.$2.s" "$3/$1.c" || { echo "build failed $1 $2 .s"; return 1; }
    for z in 0 16 32 48; do
      python3 -I -B "$B/tools/place69b.py" pad $z "$RUN/so/$1.$2.s" "$RUN/so/$1.$2.$z.s" || { echo "pad failed $1 $2 $z"; return 1; }
      $CC -O2 -w -shared -fPIC -o "$RUN/so/$1.$2.$z.so" "$RUN/so/$1.$2.$z.s" || { echo "build failed $1 $2 $z"; return 1; }
    done; }
  export -f mkv; export CC RUN B
  # the ONE change of each arm: NH its text (the 4th field repeats -O2: no flag of its own), NA and OA the flag -falign-loops=64
  for i in $ROWS; do echo "$i NH $RUN/c/NH -O2"; echo "$i NA $B/c/N -falign-loops=64"; echo "$i OA $B/c/O -falign-loops=64"; done |
    xargs -P "$J" -L1 bash -c 'mkv $0 $1 $2 $3' || exit 1
  for i in $ROWS; do grep "^$i	" "$B/texts.tsv"; done > "$RUN/texts.tsv" || exit 1
  python3 -I -B "$T/loop69w2.py" "$B/tools/place69b.py" "$RUN/so" NH,NA,OA $ROWS > "$RUN/loopsvar.txt" || exit 1
  n=$(find "$RUN/so" -name '*.so' | wc -l | tr -d ' ')
  [ "$n" = $(( $(echo $ROWS | wc -w) * 24 )) ] || { echo "r69w2: $n objects, not 24 a row"; exit 1; }
  [ "$(wc -l < "$RUN/texts.tsv" | tr -d ' ')" = "$(echo $ROWS | wc -w | tr -d ' ')" ] || { echo "r69w2: a row has no texts line"; exit 1; }
  { cd "$RUN" && find so c texts.tsv -type f -o -type l | LC_ALL=C sort | xargs sha256sum; } > "$RUN/variants.sha256" || exit 1
  echo "r69w2 build COMPLETE objects $n rows $(echo $ROWS | wc -w | tr -d ' ') nh-copies $(cat "$RUN/nh_copies.txt" 2>/dev/null | wc -l | tr -d ' ') variants.sha256 $(sha256sum < "$RUN/variants.sha256" | cut -c1-16)" ;;
time)
  python3 -I -B "$T/ptime69w2.py" x "$RUN/so" "$B/bundle" "$RUN/texts.tsv" "$B/drv" "$CPU" 300000 "$ARMS" --check || exit 1
  python3 -I -B "$T/ptime69w2.py" "$RUN/times.out" "$RUN/so" "$B/bundle" "$RUN/texts.tsv" "$B/drv" "$CPU" 300000 "$ARMS" > "$RUN/ptime.log" 2>&1 || { tail -5 "$RUN/ptime.log"; exit 1; }
  tail -1 "$RUN/ptime.log"
  echo "r69w2 time COMPLETE lines $(wc -l < "$RUN/times.out" | tr -d ' ')" ;;
read)
  python3 -I -B "$T/check69w2.py" --selftest || exit 1
  cat "$RUN/loops114.txt" "$RUN/loopsvar.txt" > "$RUN/loops_all.txt" || exit 1
  { cat "$RUN/pinned_split.txt"; cat "$RUN/nh_copies.txt" 2>/dev/null
    python3 -I -B "$T/check69w2.py" "$RUN/times.out" "$T/cause114.tsv" "$T/cause114_swap.tsv" "$T/pred69w2.tsv" "$RUN/loops_all.txt"; } > "$RUN/check.txt" || exit 1
  grep '^PRED ' "$RUN/check.txt"; tail -1 "$RUN/check.txt" ;;
*) echo "r69w2run: no step $STEP" >&2; exit 2 ;;
esac
