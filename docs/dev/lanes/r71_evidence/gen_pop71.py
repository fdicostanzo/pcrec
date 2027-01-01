"""r71 gen_pop71: R-71's 128 FRESH rows (R-0 item 2), drawn AFTER the form is committed, from R-70's own source
populations: r70_evidence/gen_pop.py's grammar (P L S) and its two flag sets (FLAGS: default / -i / utf8 / groups off;
FLAGS_I: -i only, byte and utf8, groups on and off), IMPORTED from that file, never retyped.

  python3 -I gen_pop71.py PCREC REPO OUT.tsv [N] [i]   (N fresh rows kept, default 64; `i`: the -i draw)

SEED is R-71's own, 71_2026_12_31 (R-70's was 70_2026_12_31), and SEED + 1 for the -i draw, as in R-70. Order: the
draw's order; a row is kept when
  1. `pcrec -p rx --features all FLAGS --memfn=walk-rotated` compiles it to `RX_DFA_SCAN "landmark-walk"` and its text
     holds the LEVER's rotated loop (exp1: `if (__builtin_expect(C, 1)) do landmark_position++; while (C);`) exactly once,
     and the DEFAULT's text (no --memfn option) equals it with that line in the plain form (r71time_rule.md's census);
  2. it is UNSEEN at REPO's HEAD (the draw commit): the pattern, as written and with every backslash doubled, is a
     substring of no tracked file (`git grep -F`, every path; this file's own output excluded by its path). R-70's 556
     rows are tracked there (r70_evidence/time/pop.tsv, fresh.tsv, fresh_i.tsv, movers.tsv, units14.tsv), so no fresh row
     repeats one of them as a pattern;
  3. no earlier kept row has the same (pattern, flags), and the -i draw takes no pattern the first draw kept.
Columns: id (F + sha256 of `flags TAB pattern`, 10 hex), flags, pattern_esc (unicode_escape), plus the draw index.
REPO must be a checkout AT the draw commit (the commit is named in r71time_rule.md with the seed and the file shas)."""
import hashlib, importlib.util, os, random, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('gp70', os.path.join(HERE, '..', 'r70_evidence', 'gen_pop.py'))
GP = importlib.util.module_from_spec(_s); _s.loader.exec_module(GP)
P, L, S, FLAGS, FLAGS_I, emit, seen = GP.P, GP.L, GP.S, GP.FLAGS, GP.FLAGS_I, GP.emit, GP.seen
SEED = 71_2026_12_31
LMC = GP.LMC
ROT = '        if (__builtin_expect(%s, 1)) do landmark_position++; while (%s);' % (LMC, LMC)
PLAIN = GP.PLAIN
LEVER = '--memfn=walk-rotated'


def main(pcrec, repo, out, n=64, mode=''):
    rnd = random.Random(SEED + 1 if mode == 'i' else SEED)
    flagset = FLAGS_I if mode == 'i' else FLAGS
    own = os.path.relpath(os.path.abspath(out), repo)
    first = set()
    if mode == 'i':
        for l in open(os.path.join(os.path.dirname(os.path.abspath(out)), 'fresh71.tsv'), encoding='latin-1').read().split('\n')[1:]:
            if l:
                first.add(l.split('\t')[2].encode('latin-1').decode('unicode_escape'))
    rows, keys, draw = [], set(), 0
    while len(rows) < n and draw < 20000:
        draw += 1
        pat = rnd.choice(P) + rnd.choice(L) + rnd.choice(S)
        flags = rnd.choice(flagset)
        key = (pat, ' '.join(flags))
        if key in keys:
            continue
        keys.add(key)
        t = emit(pcrec, flags, pat, (LEVER,))
        if not t or '#define RX_DFA_SCAN "landmark-walk"' not in t:
            continue
        lines = t.split('\n')
        if lines.count(ROT) != 1 or PLAIN in lines:
            continue
        d = emit(pcrec, flags, pat)
        if d is None or d != '\n'.join(PLAIN if x == ROT else x for x in lines):
            continue
        if pat in first or seen(repo, pat, own):
            continue
        rid = hashlib.sha256(('%s\t%s' % (' '.join(flags), pat)).encode()).hexdigest()[:10]
        rows.append((rid, ' '.join(flags) or '-', pat.encode('unicode_escape').decode('latin-1'), draw))
    with open(out, 'w') as f:
        f.write('id\tflags\tpattern_esc\tdraw\n')
        for r in rows:
            f.write('F%s\t%s\t%s\t%d\n' % r)
    print('gen_pop71: %d rows from %d draws, seed %d -> %s sha256 %s' % (
        len(rows), draw, SEED + 1 if mode == 'i' else SEED, out, hashlib.sha256(open(out, 'rb').read()).hexdigest()))
    return 0 if len(rows) == n else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2], sys.argv[3], *(int(x) for x in sys.argv[4:5]), *sys.argv[5:6]))
