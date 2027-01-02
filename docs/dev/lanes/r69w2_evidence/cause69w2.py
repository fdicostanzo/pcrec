"""python3 -I cause69w2.py TIMES.out.gz timed69b.tsv [PINNED.txt]: lane r69w2 (D233 causes for job 114's cells over 1.10). A READING
of job 114's times.out; it judges nothing and changes no mark. For every FRESH cell of stratum c (both classes) whose N/O is over
1.10 by verdict69b.py's figure (per placement the median of its 4 rounds, then the mean of the 4 placements), it reads the
timer's OTHER columns (r67time_ptime.py's line: `cy ins jumps misses` a byte, the counters of the same runs) and sorts the cell
into ONE cause group by the FIRST rule that holds (`--swap` reads O against N by the same rules: where TODAY's text loses to N's, the D233 (4) count):
  MISPREDICT  more wrong guesses a byte in N: dM * 13 cycles (Zen 4's refill, about) is at least half of the cell's cycle loss.
  STOP-PATH   N retires more taken jumps a byte than O (dJ >= 0.05) or more instructions (dI >= 0.30): the stop's path costs more
              work in N's loop, at every placement (the counts do not move with the placement).
  SPLIT       the same counts; N's slow placements are slow in only SOME of their rounds (the process's two levels, the rule's
              known effect: rounds of one placement at two levels), no placement slow in all four rounds.
  STEP        the same counts; N is slow in all four rounds of 1 or 2 placements and level with O (within 0.15 c/B) at the others:
              the loop's place in its 64-byte lines (the placement moves it 16 bytes a step).
  LEVEL       the same counts; N is slower at 3 or 4 placements: O's loop reaches a lower cycle level (often 1.5 a byte) at
              placements where N's sits a level up.
  STEP+LEVEL  the same counts; 1 or 2 placements slow in all rounds, and N above O (not level) at another.
  OTHER       none of these.
Columns: id cls wt text N/O group dI dJ dM then O's and N's placement medians (cycles a byte; short: a call) and N's
slow placements (all four rounds above O's highest round there by > 0.2 c/B, 5 % for short). With PINNED.txt (ids, one a line:
the rows TEXT-PINNED in N by job 107's place proof) a column `pinN` says whether the row is one; without it the column is `?`.
Last: the counts per group and class, and the split of losers by text-pinned rows and by N's slow placement."""
import collections, gzip, sys

P, R = 4, 4
COLS = ('id', 'src', 'cmps', 'pattern_esc', 'args', 'stratum', 'freq', 'share', 'd', 'w', 'bits', 'wt', 'cls', 'set')


def med(x):
    x = sorted(x)
    return (x[1] + x[2]) / 2


def mean(x):
    return sum(x) / len(x)


def main():
    pats = {f[0]: dict(zip(COLS, f)) for f in (l.rstrip('\n').split('\t') for l in open(sys.argv[2], encoding='latin-1') if l.strip())}
    swap = '--swap' in sys.argv
    argv = [a for a in sys.argv if a != '--swap']
    pinned = set(open(argv[3]).read().split()) if len(argv) > 3 else None
    V = collections.defaultdict(lambda: collections.defaultdict(list))   # (i, t, a) -> z -> [cy]
    C = collections.defaultdict(list)                                    # (i, t, a) -> [(ins, jumps, misses)]
    with gzip.open(sys.argv[1], 'rt', encoding='latin-1') as fh:
        for l in fh:
            f = l.rstrip('\n').split('\t')
            if len(f) < 13 or ':' not in f[0]:
                continue
            i = f[0].split(':')[-1]
            p = pats.get(i)
            if not p or p['set'] != 'fresh' or p['stratum'] not in ('c1', 'c2', 'c3', 'c4'):
                continue
            t, a, k = f[3].replace('.set', ''), f[1], int(f[2])
            if swap and a in ('O', 'N'):   # --swap: read O against N (the same rules, the arms' roles exchanged)
                a = 'N' if a == 'O' else 'O'
            V[i, t, a][k // R % P].append(float(f[9]))
            C[i, t, a].append((float(f[10]), float(f[11]), float(f[12])))
    rows, G, PL = [], collections.Counter(), collections.Counter()
    tot = collections.Counter()
    for (i, t, a) in sorted(V):
        if a != 'O':
            continue
        p = pats[i]
        mO = [med(V[i, t, 'O'][z]) for z in range(P)]
        mN = [med(V[i, t, 'N'][z]) for z in range(P)]
        r = mean(mN) / mean(mO)
        tot[p['cls'], 'all'] += 1
        if r <= 1.10:
            continue
        cO = [mean([x[j] for x in C[i, t, 'O']]) for j in range(3)]
        cN = [mean([x[j] for x in C[i, t, 'N']]) for j in range(3)]
        dI, dJ, dM = (cN[j] - cO[j] for j in range(3))
        tol = 0.05 * mean(mO) if t == 'short' else 0.2
        slow = [z for z in range(P) if min(V[i, t, 'N'][z]) > max(V[i, t, 'O'][z]) + tol]
        some = [z for z in range(P) if max(V[i, t, 'N'][z]) > max(V[i, t, 'O'][z]) + tol]
        lvl = 0.15 if t != 'short' else 0.02 * mean(mO)
        level_else = all(mN[z] - mO[z] < lvl for z in range(P) if z not in slow)
        loss = mean(mN) - mean(mO)
        unit = 1.0   # the counts are a byte (a call, for short), as the cycles are
        if dM * 13 >= loss / 2:
            g = 'MISPREDICT'
        elif dJ >= 0.05 * unit or dI >= 0.30 * unit:
            g = 'STOP-PATH'
        elif not slow and some:
            g = 'SPLIT'
        elif slow and len(slow) <= 2 and level_else:
            g = 'STEP'
        elif sum(mN[z] - mO[z] >= lvl for z in range(P)) >= 3:
            g = 'LEVEL'
        elif slow and len(slow) <= 2:
            g = 'STEP+LEVEL'
        else:
            g = 'OTHER'
        pin = '?' if pinned is None else ('pinned' if i in pinned else 'moved')
        rows.append((i, p['cls'], p['wt'], t, '%.3f' % r, g, '%+.2f' % dI, '%+.3f' % dJ, '%+.5f' % dM,
                     ' '.join('%.2f' % x for x in mO), ' '.join('%.2f' % x for x in mN), ','.join(map(str, slow)) or '-', pin, p['pattern_esc']))
        G[p['cls'], g] += 1
        tot[p['cls'], 'over'] += 1
        tot[p['cls'], pin] += 1
        for z in slow:
            PL[p['cls'], z] += 1
    print('\t'.join(('id', 'cls', 'wt', 'text', 'N/O', 'group', 'dI', 'dJ', 'dM', 'O_pl0..3', 'N_pl0..3', 'N_slow_pl', 'pinN', 'pattern')))
    for x in rows:
        print('\t'.join(x))
    print('# groups (cells over 1.10):')
    for c in ('wd', 'z'):
        print('#  %s: %d of %d cells over 1.10: %s' % (c, tot[c, 'over'], tot[c, 'all'], ', '.join('%s %d' % (g, G[c, g]) for g in
              ('MISPREDICT', 'STOP-PATH', 'STEP', 'STEP+LEVEL', 'LEVEL', 'SPLIT', 'OTHER') if G[c, g])))
        print('#  %s: by N text-pinned: %s; N slow placement (pad 0 16 32 48): %s' % (
            c, ', '.join('%s %d' % (k, tot[c, k]) for k in ('pinned', 'moved', '?') if tot[c, k]),
            ' '.join('%d' % PL[c, z] for z in range(P))))


main()
