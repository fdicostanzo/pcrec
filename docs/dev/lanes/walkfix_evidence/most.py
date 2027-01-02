"""walkfix: the largest list of words that is still a DFA, by the letters the words begin with and are made of.   most.py NAME=PCREC .. [-- OPTION ..]
Words are random, 4 to 9 letters, one seed; a family is a set of first letters and of the others. By bisection up to 600 words (`+`: all of them), forms `^.*(..)` and `^[^,]*(..)$`."""
import random, re, string, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
L, U, D = 'abcdefghiklmnoprstuvwxyz', 'ABCDEFGHIKLMNOPRSTUVWXYZ', string.digits
RU, CN = 'абвгдежзиклмнопрстуфхцчшщыэюя', ''.join(chr(0x4e00 + 37 * i) for i in range(200))
FAM = {'any first letter': (L, L), '3 first letters': ('efw', L), '4 first letters': ('efwt', L), '5 first letters': ('efwtp', L), 'capitals': (U, U), 'a capital first': (U, L), 'digits': (D, D), 'Russian': (RU, RU), 'Chinese': (CN, CN)}
def words(f):
    r = random.Random(11); a, b = FAM[f]; w = {}
    while len(w) < 600: w.setdefault(r.choice(a) + ''.join(r.choice(b) for _ in range(r.randint(1, 3) if f == 'Chinese' else r.randint(3, 8))))
    return list(w)
def dfa(B, o, p):
    t = subprocess.run([B, '-p', 'rx', '--features', 'all', *o, '-o', '-', '--pattern', p], capture_output=True).stdout
    return b'#define RX_ENGINE "dfa"' in t
def most(a):
    B, o, f, form = a; w = words(f); ok = lambda n: dfa(B, o, form % '|'.join(w[:n])); lo, hi = 1, 600
    if ok(hi): return '600+'
    while hi - lo > 1:
        m = (lo + hi) // 2; lo, hi = (m, hi) if ok(m) else (lo, m)
    return str(lo)
if __name__ == '__main__':
    a = sys.argv[1:]; o = a[a.index('--') + 1:] if '--' in a else ['-e', 'byte']; arms = [x.split('=', 1) for x in (a[:a.index('--')] if '--' in a else a)]
    with ThreadPoolExecutor(2) as X: R = iter(list(X.map(most, [(b, o, f, form) for form in ('^.*(?:%s)', '^[^,]*(?:%s)$') for f in FAM for _, b in arms])))
    print('options', *o, '; arms', ' / '.join(n for n, _ in arms))
    for form in ('^.*(?:%s)', '^[^,]*(?:%s)$'):
        for f in FAM: print('  %-16s %-18s %s' % (form.replace('%s', '..'), f, ' / '.join(next(R) for _ in arms)))
