#!/usr/bin/env python3
"""tests/memfn/timing/r68a_corpus.py -- R-68 unit (a)'s CORPUS CENSUS and ANSWER LEG (docs/design/memfn/hop_limits.md
rev 3 §2.2, §2.8 U1a; lane r68a). The timing rule's own population census is r68a_census.py; this file is the build's.

census  Over the byte corpus list (r68rev3_evidence/PATS.tsv: every byte-corpus `pattern` row of tests/**/*.rxt by
        `--list-source`, 6,522 (pattern, flags)), each compiled `-p rx --features all` with groups (cap) and
        `--no-captures` (nocap), by THREE pcrecs into directories of their own under the SAME basename `a.c`:
          BASE  --base, the build before (lane r68b: main 71612097e; lane r68a: R-67 4c57fae73), its default
          NEW   --pcrec, the tip, its default (the fact: D-hors declined where the window has k <= 2 positions)
          DENY  --pcrec with `--memfn=no-skip-floor`
        Each compile's (rc, stderr, a.c, a.h) is compared whole. BASE's D-hors sites are read by
        r68rev2_evidence/esh.py (an independent reader of the emitted text: the probe offset D, the shift table);
        k = D + 1 (r68rev3_evidence/replay3.kwin), the window's positions as the emitted probe states them.
        STOP unless ALL hold:
          (1) DENY == BASE at every compile (refusals included): the deny restores the build before, byte for byte;
          (2) NEW == BASE at every compile holding no k <= 2 site, refusals included (nothing else moves);
          (3) NEW != BASE at every compile holding a k <= 2 site, NEW holds no k <= 2 site of its own, and NEW keeps
              every k >= 3 site of BASE's (the same shift tables); where every site is k <= 2, NEW == the same
              build's `--memfn=no-window-skip` text, byte for byte (the row below D-hors, what the decline renders);
          (4) the counts the design states: --sites (59) D-hors sites, --movers (13) moved compiles, no k = 1 site
              (the floors: a census that reads fewer is a STOP, never a pass).
        -> OUT/sites.tsv (every BASE site: arm, pattern, k, largest shift), OUT/moved.tsv, OUT/census.txt.
        Last line `R68ACORPUS PASS ...` or `R68ACORPUS STOP ...`.

answers The answer leg: find-all on r68a_gdriver.c (the two-sided guard-page driver) at its six modes (end, start,
        poison 0/65/97/255) over subjects() (random and sre-planted subjects; seed zlib.crc32(row id), printed in
        answers.tsv, r429 CODE-1) PLUS every subject of length
        0 to 3 over a small alphabet (SHORT_AL), the k = 1 and k = 2 edges included. Rows: the 7 moved corpus
        patterns (cap and nocap), the k >= 3 corpus keep-witnesses, the frozen population's 96 rows (nocap), and
        synthetic k = 1 and k = 2 windows (SYNTH). Arms: BASE, NEW and DENY each under gcc (--gcc) and clang
        (--clang): all six equal BASE-gcc at every mode, else a STOP. FLOOR (K35): BASE-gcc finds a match at
        --min-matching rows or more (a vacuous witness set is a STOP). Last line `R68AANSWERS PASS|STOP ...`.

Usage: r68a_corpus.py census --base B --pcrec P --out DIR [--pats PATS.tsv] [--jobs N] [--sites 59] [--movers 13]
       r68a_corpus.py answers --base B --pcrec P --out DIR [--gcc gcc-16] [--clang clang] [--jobs N]
Exit 0 iff PASS. Opt-in, never run by make. Independent control: BASE is a build of the commit before; the site
reader is esh.py's (it parses the emitted text, not the kit); the planted matches come from the PATTERN (sre).
"""
import argparse
import random
import sre_constants as K
import sre_parse
import struct
import zlib
import os
import re
import shutil
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
EV = os.path.join(TREE, 'docs', 'dev', 'lanes')
sys.path[:0] = [HERE, os.path.join(EV, 'r68rev3_evidence'), os.path.join(EV, 'r68rev2_evidence')]
import esh  # noqa: E402
import replay3  # noqa: E402

DENY = '--memfn=no-skip-floor'
ARMS = (('cap', []), ('nocap', ['--no-captures']))
SHORT_AL = b'ab0 _\n.\xff'
# synthetic windows at the edges: k = 1 (one position; D-hors needs two, today and after) and k = 2 (moved)
SYNTH = [r'[^a]', r'\w', r'(?<=a)[^b]', r'\b\w\b', r'[^a]{2}', r'\w\w', r'\b\w\w', r'.\B.', r'(?s)..', r'[^\n]{2}',
         r'\W\W', r'[^ab]{2}(?=b)']
POPGRP = {}
KEEP3 = [r'...', r'\b[0-9a-f]{8}\b', r'[^\n]{17}', r'\W{2}(?=a|)\W']


def unesc(s):
    out, i = [], 0
    while i < len(s):
        if s[i] == '\\' and i + 1 < len(s):
            out.append({'\\': '\\', 't': '\t', 'n': '\n', 'r': '\r'}.get(s[i + 1], '\\' + s[i + 1])); i += 2
        else:
            out.append(s[i]); i += 1
    return ''.join(out)


def compile_(pcrec, pat, extra, d):
    os.makedirs(d, exist_ok=True)
    c, h = os.path.join(d, 'a.c'), os.path.join(d, 'a.h')
    for f in (c, h):
        if os.path.exists(f):
            os.unlink(f)
    try:
        r = subprocess.run([pcrec, '-p', 'rx', '--features', 'all', *extra, '-o', c, '--pattern', pat],
                           capture_output=True, timeout=120)
    except (ValueError, subprocess.TimeoutExpired) as e:
        return ('EXC', type(e).__name__, b'', b'')
    rd = (lambda f: open(f, 'rb').read() if os.path.exists(f) else b'')
    return (r.returncode, r.stderr, rd(c) if r.returncode == 0 else b'', rd(h) if r.returncode == 0 else b'')


def sites_of(txt):
    if not txt or not esh.SH.search(txt.decode('latin-1')):
        return []
    ss = esh.sites(txt.decode('latin-1'))
    return ss if ss is not None else None


def census(a):
    rows = [l.rstrip('\n').split('\t') for l in open(a.pats, encoding='latin-1')]
    rows = [(r[0], r[1] if len(r) > 1 else '') for r in rows if r and r[0]]
    work = []
    for pat, flags in rows:
        p = unesc(pat)
        if flags and re.fullmatch(r'[imsx]+', flags):
            p = '(?%s)%s' % (flags, p)
        elif flags:
            continue
        for arm, extra in ARMS:
            work.append((pat, p, arm, extra))
    tmp = os.path.join(a.out, 'w')

    def one(ix):
        pat, p, arm, extra = work[ix]
        d = os.path.join(tmp, 't%d' % threading.get_ident())   # one directory a worker thread, never shared
        b = compile_(a.base, p, extra, d + '/b')
        n = compile_(a.pcrec, p, extra, d + '/n')
        y = compile_(a.pcrec, p, extra + [DENY], d + '/y')
        res = dict(pat=pat, p=p, arm=arm, extra=extra, b=b, n_eq=(n == b), y_eq=(y == b), n=n)
        ss = sites_of(b[2])
        res['sites'] = None if ss is None else [(replay3.kwin(s), s.k, s.h) for s in ss]
        ns = sites_of(n[2])
        res['nsites'] = None if ns is None else [(replay3.kwin(s), s.k, s.h) for s in ns]
        if res['sites'] and any(k <= 2 for k, _, _ in res['sites']):
            res['ws'] = compile_(a.pcrec, p, extra + ['--memfn=no-window-skip'], d + '/w')
        return res

    with ThreadPoolExecutor(a.jobs) as tp:
        out = list(tp.map(one, range(len(work)), chunksize=8))
    stops, sites, moved = [], [], []
    for r in out:
        if r['sites'] is None:
            stops.append('UNPARSED %s %s' % (r['arm'], r['pat']))
            continue
        for k, mx, _h in r['sites']:
            sites.append((r['arm'], r['pat'], k, mx))
        if not r['y_eq']:
            stops.append('DENY-MOVED %s %s (the deny does not restore the build before)' % (r['arm'], r['pat']))
        short = [s for s in r['sites'] if s[0] <= 2]
        if not short:
            if not r['n_eq']:
                stops.append('MOVED-WITHOUT-K2 %s %s' % (r['arm'], r['pat']))
            continue
        moved.append(r)
        if r['n_eq']:
            stops.append('NOT-MOVED %s %s (a k <= 2 site kept the hop)' % (r['arm'], r['pat']))
            continue
        if r['nsites'] is None or any(k <= 2 for k, _, _ in r['nsites']):
            stops.append('K2-LEFT %s %s' % (r['arm'], r['pat']))
        keep = sorted(mx for k, mx, _ in r['sites'] if k >= 3)
        if sorted(mx for k, mx, _ in (r['nsites'] or [])) != keep:
            stops.append('K3-LOST %s %s (a k >= 3 site of the same compile moved)' % (r['arm'], r['pat']))
        if not keep and r['ws'] != r['n']:
            stops.append('NOT-THE-ROW-BELOW %s %s (NEW differs from --memfn=no-window-skip)' % (r['arm'], r['pat']))
    diff_sh = [s for s in sites if s[2] != s[3]]
    k1 = [s for s in sites if s[2] <= 1]
    pats = {s[1] for s in sites}
    if len(sites) != a.sites:
        stops.append('SITES %d, not the design\'s %d' % (len(sites), a.sites))
    if len(moved) != a.movers:
        stops.append('MOVERS %d, not the design\'s %d' % (len(moved), a.movers))
    if k1:
        stops.append('K1 sites %d (D-hors needs two positions today)' % len(k1))
    n_eq = sum(r['n_eq'] for r in out)
    y_eq = sum(r['y_eq'] for r in out)
    refused = sum(1 for r in out if r['b'][0] != 0)
    with open(os.path.join(a.out, 'sites.tsv'), 'w', encoding='latin-1') as f:
        f.write('arm\tpattern\tk\tmax_sh\tmoved\n')
        for s in sorted(sites, key=lambda s: (s[2], s[1], s[0])):
            f.write('%s\t%s\t%d\t%d\t%s\n' % (s[0], s[1], s[2], s[3], 'y' if s[2] <= 2 else 'n'))
    with open(os.path.join(a.out, 'moved.tsv'), 'w', encoding='latin-1') as f:
        f.write('arm\tpattern\tk_sites\tbytes_base\tbytes_new\tnew_eq_no_window_skip\n')
        for r in sorted(moved, key=lambda r: (r['pat'], r['arm'])):
            f.write('%s\t%s\t%s\t%d\t%d\t%s\n' % (r['arm'], r['pat'], ','.join(str(s[0]) for s in r['sites']),
                                                len(r['b'][2]), len(r['n'][2]), 'y' if r.get('ws') == r['n'] else 'n'))
    byk = {}
    for s in sites:
        byk[s[2]] = byk.get(s[2], 0) + 1
    lines = ['compiles %d (patterns %d x cap/nocap; skipped flags rows %d); refused at BASE %d' % (
                 len(out), len(work) // 2, len(rows) - len(work) // 2, refused),
             'D-hors sites at BASE %d over %d patterns; unparsed %d' % (len(sites), len(pats),
                                                                       sum(r['sites'] is None for r in out)),
             'sites by k: ' + ' '.join('%d:%d' % kv for kv in sorted(byk.items())),
             'sites whose largest shift differs from k: %d' % len(diff_sh),
             'moved compiles (a k <= 2 site): %d over %d patterns: %s' % (
                 len(moved), len({r['pat'] for r in moved}), ' '.join(sorted({r['pat'] for r in moved}))),
             'NEW == BASE: %d of %d (every other compile, refusals included)' % (n_eq, len(out)),
             'DENY == BASE: %d of %d' % (y_eq, len(out)),
             'moved with NEW == --memfn=no-window-skip: %d of %d' % (sum(r.get('ws') == r['n'] for r in moved),
                                                                  len(moved))]
    lines += ['STOP-ITEM ' + s for s in stops]
    v = ('R68ACORPUS %s compiles=%d sites=%d movers=%d new_eq=%d deny_eq=%d stops=%d' %
         ('STOP' if stops else 'PASS', len(out), len(sites), len(moved), n_eq, y_eq, len(stops)))
    lines.append(v)
    open(os.path.join(a.out, 'census.txt'), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    shutil.rmtree(tmp, ignore_errors=True)
    return 0 if not stops else 1


# ---- the answer leg's subjects and arms (lane r68b: written for this file; no other lane's tool is read) ----
MODES = (['end'], ['start'], ['poison', '0'], ['poison', '65'], ['poison', '97'], ['poison', '255'])
PROSE = (b'The quick brown fox, 1234 jumps over the lazy dog; caf\xe9 au lait.\n'
         b'Error 404: path /usr/local/x not found (code=0x1f)\tok\r\n')
ALPHA = bytes(range(32, 127)) + b'\t\n\r\x00\x7f\x80\xc3\xe9\xff'


def seed_of(rid):
    """CODE-1 (r429): a row's seed is zlib.crc32 of its id, the same in every process (never the salted hash())."""
    return zlib.crc32(rid.encode('latin-1')) & 0xffff


def members(items):
    """the byte set of an sre IN item list (latin-1 bytes; \\d \\s \\w as ASCII, the byte corpus's reading)."""
    neg, s = False, set()
    for op, av in items:
        if op == K.NEGATE:
            neg = True
        elif op == K.LITERAL:
            s.add(av)
        elif op == K.RANGE:
            s.update(range(av[0], min(av[1], 255) + 1))
        elif op == K.CATEGORY:
            n = str(av)
            f = ((lambda c: 48 <= c <= 57) if 'DIGIT' in n else
                 (lambda c: c in (9, 10, 11, 12, 13, 32)) if 'SPACE' in n else
                 (lambda c: c < 128 and (chr(c).isalnum() or c == 95)))
            v = {c for c in range(256) if f(c)}
            s.update(set(range(256)) - v if 'NOT' in n else v)
        else:
            raise ValueError(op)
    return sorted(set(range(256)) - s if neg else s)


def gen(nodes, R):
    """one string the parsed pattern can match, ignoring assertions (a near match is as useful as a match here)."""
    out = []
    for op, av in nodes:
        if op == K.LITERAL:
            out.append(av)
        elif op == K.NOT_LITERAL:
            out.append(R.choice([c for c in ALPHA if c != av]))
        elif op == K.ANY:
            out.append(R.choice([c for c in ALPHA if c != 10]))
        elif op == K.IN:
            m = members(av)
            if not m:
                raise ValueError('empty class')
            out.append(R.choice(m))
        elif op in (K.MAX_REPEAT, K.MIN_REPEAT):
            lo, hi, sub = av
            hi = lo + 3 if hi == K.MAXREPEAT else min(hi, lo + 3)
            for _ in range(R.randint(lo, hi)):
                out += gen(sub, R)
        elif op == K.SUBPATTERN:
            out += gen(av[-1], R)
        elif op == K.BRANCH:
            out += gen(R.choice(av[1]), R)
        elif op in (K.AT, K.ASSERT, K.ASSERT_NOT, K.GROUPREF):
            pass
        else:
            raise ValueError(op)
        if len(out) > 4000:
            raise ValueError('long')
    return out


def subjects(pat, seed, path):
    """random subjects over the pattern's own bytes and ALPHA, plus matches made from the pattern (sre) planted at
    the start, the middle and flush at the end, each with a one-byte-mutated copy. -> (how, planted count)."""
    R = random.Random(seed)
    al = sorted(set(c for c in pat if 32 <= c < 127)) or [97]
    S = [b'', PROSE, PROSE * 20, bytes(range(256))]
    for i in range(300):
        n = R.choice([1, 2, 3, 4, 5, 8, 13, 21, 40, 80, 200]) if i < 285 else R.randint(1000, 4096)
        mix = R.random()
        S.append(bytes(R.choice(al) if R.random() < mix else R.choice(ALPHA) for _ in range(n)))
    P, how = [], 'gen'
    try:
        tree = sre_parse.parse(pat.decode('latin-1'))
        ms = [bytes(gen(list(tree), R)) for _ in range(8)]
    except Exception:          # a construct sre does not read (PCRE-only syntax): random subjects only
        ms, how = [], 'nogen'
    for m in ms:
        k = R.randint(1, 60)
        for x in (m, PROSE[:k] + m, m + PROSE[:k], PROSE + m + PROSE[:k], PROSE * 30 + m):
            P.append(x)
            if m:
                y = bytearray(x)
                y[x.index(m) + R.randrange(len(m))] = R.choice(ALPHA)
                P.append(bytes(y))
    with open(path, 'wb') as f:
        for x in S + P:
            f.write(struct.pack('<I', len(x)) + x)
    return how, len(P)


def run_arm(d, cc):
    """build the guard driver against the arm's a.c in d with cc -O2, run the six modes: {mode: 'MATCHES HASH'}."""
    r = subprocess.run([cc, '-O2', '-w', '-I', '.', '-o', 'g', 'gdriver.c', 'a.c'], cwd=d, capture_output=True,
                       timeout=300)
    if r.returncode:
        return {'*': 'NOBUILD ' + r.stderr.decode('latin-1')[:160]}
    res = {}
    for m in MODES:
        try:
            q = subprocess.run(['./g', 'subj.bin'] + m, cwd=d, capture_output=True, timeout=300)
            res[' '.join(m)] = q.stdout.decode().strip() if q.returncode == 0 else 'RC%d' % q.returncode
        except subprocess.TimeoutExpired:
            res[' '.join(m)] = 'TIMEOUT'
    return res


def short_subjects():
    S = [b'']
    for n in (1, 2, 3):
        cur = [b'']
        for _ in range(n):
            cur = [c + bytes([x]) for c in cur for x in SHORT_AL]
        S += cur
    return S


def answers(a):
    rows = []
    mv = [l.rstrip('\n').split('\t') for l in open(os.path.join(EV, 'r68rev3_evidence', 'census', 'moved.tsv'),
                                                    encoding='latin-1')]
    seen = set()
    for r in mv:
        if len(r) > 2 and r[0] == 'moved':
            p = r[2].encode('latin-1').decode('unicode_escape')
            key = (r[1], p)
            if key not in seen:
                seen.add(key)
                rows.append(('moved_%s_%d' % (r[1], len(rows)), p, [] if r[1] == 'cap' else ['--no-captures']))
    for i, p in enumerate(KEEP3):
        for arm, extra in ARMS:
            rows.append(('keep3_%d_%s' % (i, arm), p, extra))
    for i, p in enumerate(SYNTH):
        for arm, extra in ARMS:
            rows.append(('synth_%d_%s' % (i, arm), p, extra))
    pop = [l.rstrip('\n').split('\t') for l in open(os.path.join(EV, 'r68rev3_evidence', 'r68a_pop.tsv'),
                                                     encoding='latin-1')][2:]
    for r in pop:
        POPGRP[r[0]] = r[1]
        rows.append((r[0], r[14].encode('latin-1').decode('unicode_escape'), ['--no-captures']))
    if a.ids:
        rows = [r for r in rows if r[0] in a.ids]
    short = short_subjects()
    arms = [('BASE', a.base, []), ('NEW', a.pcrec, []), ('DENY', a.pcrec, [DENY])]
    ccs = [('gcc', a.gcc), ('clang', a.clang)]

    def one(row):
        rid, pat, extra = row
        d = os.path.join(a.out, 'rows', rid)
        os.makedirs(d, exist_ok=True)
        shutil.copy(os.path.join(HERE, 'r68a_gdriver.c'), d + '/gdriver.c')
        seed = seed_of(rid)
        how, nplant = subjects(pat.encode('latin-1'), seed, d + '/subj.bin')
        with open(d + '/subj.bin', 'ab') as f:
            for s in short:
                f.write(struct.pack('<I', len(s)) + s)
        res, texts = {}, {}
        for an, pc, ax in arms:
            ad = os.path.join(d, an)
            rc, err, c, h = compile_(pc, pat, extra + ax, ad)
            if rc != 0:
                res[an] = {'*': 'REFUSED %s' % err[:120]}
                continue
            texts[an] = c
            shutil.copy(ad + '/a.c', d + '/%s.c' % an)
            for cn, cc in ccs:
                # the driver includes "a.h": each arm's header beside its own copy
                sub = os.path.join(d, an + '_' + cn)
                os.makedirs(sub, exist_ok=True)
                for f in ('a.c', 'a.h'):
                    shutil.copy(os.path.join(ad, f), os.path.join(sub, f))
                shutil.copy(d + '/gdriver.c', sub + '/gdriver.c')
                shutil.copy(d + '/subj.bin', sub + '/subj.bin')
                res[an + '-' + cn] = run_arm(sub, cc)
        ref = res.get('BASE-gcc')
        bad = [k for k, v in res.items() if v != ref]
        nm = int(ref.get('end', '0 0').split()[0]) if ref and 'end' in ref and ref['end'][:1].isdigit() else -1
        moved = texts.get('NEW') != texts.get('BASE')
        return rid, pat, extra, bad, nm, moved, '%s seed=%d' % (how, seed), nplant, ref

    with ThreadPoolExecutor(a.jobs) as tp:
        out = list(tp.map(one, rows))
    stops = []
    lines = []
    for rid, pat, extra, bad, nm, moved, how, nplant, ref in out:
        lines.append('%s\t%s\t%s\tmoved=%s\tmatches_end=%d\tplanted=%s/%d\t%s' % (
            rid, pat.encode('latin-1').decode('latin-1').encode('unicode_escape').decode('ascii'), ' '.join(extra) or '-', 'y' if moved else 'n', nm, how, nplant, 'EQUAL' if not bad else
            'DIFFER ' + ','.join(bad)))
        if bad:
            stops.append('ANSWERS %s %s: %s differ from BASE-gcc' % (rid, pat, ','.join(bad)))
    for rid, pat, extra, bad, nm, moved, how, nplant, ref in out:
        grp = POPGRP.get(rid)
        if grp == 'M' and not moved:
            stops.append('M-UNMOVED %s %s (a k = 2 population row kept the hop)' % (rid, pat))
        if grp == 'N' and moved:
            stops.append('N-MOVED %s %s (a k >= 3 population row moved)' % (rid, pat))
    matching = sum(1 for x in out if x[4] > 0)
    if matching < a.min_matching:
        stops.append('FLOOR: %d rows find a match at BASE-gcc, under %d' % (matching, a.min_matching))
    nmoved = sum(1 for x in out if x[5])
    open(os.path.join(a.out, 'answers.tsv'), 'w', encoding='latin-1').write('\n'.join(lines) + '\n')
    summ = ['population rows: M %d (moved %d), N %d (moved %d)' % (
                sum(1 for x in out if POPGRP.get(x[0]) == 'M'), sum(1 for x in out if POPGRP.get(x[0]) == 'M' and x[5]),
                sum(1 for x in out if POPGRP.get(x[0]) == 'N'), sum(1 for x in out if POPGRP.get(x[0]) == 'N' and x[5])),
            'rows %d (moved at NEW %d); subjects a row: r68a_corpus.subjects (seed zlib.crc32(id) & 0xffff) + %d short (length 0..3 over %r)' % (
                len(out), nmoved, len(short), SHORT_AL),
            'arms BASE NEW DENY x %s, six guard modes; rows with a match at BASE-gcc: %d' % (
                ' '.join(c for c, _ in ccs), matching)]
    summ += ['STOP-ITEM ' + s for s in stops]
    summ.append('R68AANSWERS %s rows=%d moved=%d matching=%d stops=%d' % (
        'STOP' if stops else 'PASS', len(out), nmoved, matching, len(stops)))
    open(os.path.join(a.out, 'answers.txt'), 'w').write('\n'.join(summ) + '\n')
    print('\n'.join(summ))
    return 0 if not stops else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=('census', 'answers'))
    ap.add_argument('--base', required=True)
    ap.add_argument('--pcrec', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--pats', default=os.path.join(EV, 'r68rev3_evidence', 'PATS.tsv'))
    ap.add_argument('--jobs', type=int, default=8)
    ap.add_argument('--sites', type=int, default=59)
    ap.add_argument('--movers', type=int, default=13)
    ap.add_argument('--gcc', default='gcc-16')
    ap.add_argument('--clang', default='clang')
    ap.add_argument('--min-matching', type=int, default=100)
    ap.add_argument('--ids', nargs='*')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    sys.exit(census(a) if a.mode == 'census' else answers(a))


if __name__ == '__main__':
    main()
