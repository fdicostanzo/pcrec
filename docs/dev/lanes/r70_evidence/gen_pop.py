"""r70 gen_pop: R-70's FRESH population, patterns whose landmark walk finds a landmark of several bytes by a byte loop (the
LMHIT site, the rotated walk), generated from a fixed seed, kept only where the build says so, and never seen before.

  python3 -I gen_pop.py PCREC REPO OUT.tsv [N] [i]   (N fresh rows kept, default 64; `i`: the -i draw, R-4)

Generation: a seeded (SEED) walk over a small grammar, `P L S`: P a run the walk's reverse machine walks back over, L a
class of 2 to 14 bytes (the landmark), S an optional tail; flags drawn per row (-i, -e utf8, --no-captures). Order: the
draw's order; a row is kept when
  1. `pcrec -p rx --features all FLAGS` compiles it to `RX_DFA_SCAN "landmark-walk"` and its text holds the rotated
     loop exactly once (the LMHIT site's byte loop: the landmark is a set found by a table), and the deny's text equals
     it with that line in the plain form (the census rule of r70time_rule.md);
  2. it is UNSEEN: the pattern, as written and with every backslash doubled, is a substring of no tracked file of REPO
     (`git grep -F`, every path; this file's own output excluded by its path), and is not one of the 14
     (loopstep's units14.tsv);
  3. no earlier kept row has the same (pattern, flags).
Columns: id (sha256 of `flags TAB pattern`, 10 hex), flags, pattern_esc (unicode_escape), plus the draw index.
The file's sha256 is pinned in the rule when it freezes."""
import hashlib, os, random, subprocess, sys

SEED = 70_2026_12_31
P = ['[a-z]+', r'\w+', '[0-9]+', '[a-z0-9]*', r'\d{2,}', '[^ ]+', r'\p{Ll}+', '[a-f]+', '(?:ab)+', 'x[a-c]*', '[a-z]{2,}',
     r'[\w.]+', '[A-Za-z]+', '(?:[a-z]+-)*[a-z]+', r'[a-z]+\s']
L = ['[A-Z]', '[.!?]', '[@#]', '[;:]', '[XYZ]', r'[\]{}]', '[%&*]', '[<>]', r'[\p{Lu}]', '[QJZ]', '[_=]', '[0-3]', '[$^~]',
     '[A-F]', '[,;]', r'[\t|]']
S = ['', r'\d', '[a-z]', 'x', r'\s', '[0-9]{2}', 'q?z', '']
FLAGS_I = [['-i'], ['-i', '-e', 'utf8'], ['--no-captures', '-i'], ['--no-captures', '-i', '-e', 'utf8']]
FLAGS = [[], ['-i'], ['-e', 'utf8'], ['--no-captures'], ['--no-captures', '-i'], ['-e', 'utf8', '--no-captures']]
LMC = 'landmark_position < subject_length && !rx_landmark_bytes[subject[landmark_position]]'
ROT = '        if (%s) do landmark_position++; while (%s);' % (LMC, LMC)
PLAIN = '        while (%s) landmark_position++;' % LMC


def emit(pcrec, flags, pat, extra=()):
    r = subprocess.run([pcrec, '-p', 'rx', '--features', 'all', *flags, *extra, '-o', '-', '--pattern', pat],
                       capture_output=True, timeout=60)
    return r.stdout.decode('latin-1') if r.returncode == 0 else None


def seen(repo, pat, own):
    for s in {pat, pat.replace('\\', '\\\\')}:
        r = subprocess.run(['git', '-C', repo, 'grep', '-F', '-l', '-e', s, 'HEAD', '--', '.', ':!' + own],
                           capture_output=True, text=True, errors='replace')
        if r.stdout.strip():
            return True
    return False


def main(pcrec, repo, out, n=64, mode=''):
    # the -i draw (R-4: main, fresh -i movers drawn by hash) has its own seed and flag set
    rnd = random.Random(SEED + 1 if mode == 'i' else SEED)
    flagset = FLAGS_I if mode == 'i' else FLAGS
    here = os.path.dirname(os.path.abspath(__file__))
    own = os.path.relpath(os.path.join(here, os.path.basename(out)), repo) if os.path.dirname(os.path.abspath(out)) == here \
        else os.path.relpath(os.path.abspath(out), repo)
    known = set()
    for l in open(os.path.join(here, 'units14.tsv'), encoding='latin-1').read().split('\n')[1:]:
        if l:
            known.add(l.split('\t')[4].encode('latin-1').decode('unicode_escape'))
    fresh_known = set()
    if mode == 'i':
        for l in open(os.path.join(here, 'fresh.tsv'), encoding='latin-1').read().split('\n')[1:]:
            if l:
                fresh_known.add(l.split('\t')[2].encode('latin-1').decode('unicode_escape'))
    rows, keys, draw = [], set(), 0
    while len(rows) < n and draw < 20000:
        draw += 1
        pat = rnd.choice(P) + rnd.choice(L) + rnd.choice(S)
        flags = rnd.choice(flagset)
        key = (pat, ' '.join(flags))
        if key in keys or pat in known:
            continue
        keys.add(key)
        t = emit(pcrec, flags, pat)
        if not t or '#define RX_DFA_SCAN "landmark-walk"' not in t:
            continue
        lines = t.split('\n')
        if lines.count(ROT) != 1 or PLAIN in lines:
            continue
        d = emit(pcrec, flags, pat, ('--memfn=no-walk-rotated',))
        if d is None or d != '\n'.join(PLAIN if x == ROT else x for x in lines):
            continue
        if seen(repo, pat, own) or (mode == 'i' and pat in fresh_known):
            continue
        rid = hashlib.sha256(('%s\t%s' % (' '.join(flags), pat)).encode()).hexdigest()[:10]
        rows.append((rid, ' '.join(flags) or '-', pat.encode('unicode_escape').decode('latin-1'), draw))
    with open(out, 'w') as f:
        f.write('id\tflags\tpattern_esc\tdraw\n')
        for r in rows:
            f.write('F%s\t%s\t%s\t%d\n' % r)
    print('gen_pop: %d rows from %d draws -> %s sha256 %s' % (len(rows), draw, out,
                                                           hashlib.sha256(open(out, 'rb').read()).hexdigest()))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], *(int(x) for x in sys.argv[4:5]), *sys.argv[5:6])
