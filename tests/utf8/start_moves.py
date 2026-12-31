#!/usr/bin/env python3
"""start_moves.py [--pcrec P] [--cc CC] [--no-oracle] [--fuzz N SEED] WORK
-- every act that MOVES a match start, held to match_api.md 9.5 ([K242],
[K245]; run by run_startbnd_diff.sh section 7).

K242 was a jump that landed inside a character, K245 a walk back that passed
the caller's start; both were rows of a table no test asked from every
position over ill-formed text. So the population here is the TABLE'S: each
WITNESS names the row it is there for, the artifact's own stamp must say it
took that row, and every row `--list-axes` lists on AXES must have a witness
(a new listed row is red until it gets one). A row the axes do not list, as
both of these were, is seen only if someone adds it to UNLISTED (r335 CS-1).
start_moves_driver.c compiles the three
startpos-guard settings of one pattern into one program and asks the rules in
its header over every short text from every position.

--fuzz N SEED asks the same rules of N random patterns instead: the opt-in
generator that surveyed the class. An exponential pattern can make libpcre2
give up (-47); that is no finding. WORK is an empty directory."""
import argparse
import concurrent.futures
import os
import random
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DRIVER = os.path.join(HERE, 'start_moves_driver.c')
UTF, UCP = 0x00080000, 0x00020000        # PCRE2_UTF, PCRE2_UCP

# the compiler's axes whose rows move or recover a start, and their stamps
AXES = {'prefilter': 'DFA_PREFILTER', 'locate': 'DFA_SCAN',
        'search-start': 'DFA_START', 'hyb-reseed': 'VM_RESEED'}
STAMP = dict(AXES, **{'vm-start': 'VM_START_SCAN', 'attempt': 'DFA_PREFILTER'})
# rows --list-axes does not list: the attempt loop's jump (it stamps
# `memchr`), and the locate rows without a candidate list
UNLISTED = ['attempt:memchr', 'attempt:none', 'locate:char-step', 'locate:empty']

SHORT = '61 0a c3a9 a9 c3 e282ac 62'     # a \n e-acute, a stray, a cut lead, euro, b
WORD = '61 0a c3a9 a9 c3 666f6f 62'      # with `foo` for the euro
WIDE = 'f09d92b3 c3a9e0a495666f6f 0a a9'  # a letter of 4 bytes, letters of 2 and 3 with `foo`, \n, a stray
FULL = 'f09d92b3 c3a9 666f6f 0a a9'      # a letter of 4 bytes alone, so that two can stand in front of `foo`
W = [                                    # row, pattern, flags, tokens
    ('attempt:memchr', '(?m)^', '', SHORT),
    ('attempt:memchr', '(?m)^(?<!a)é?', '', SHORT),
    ('attempt:memchr', r'(?m)^|\Gé?', '', SHORT),
    ('attempt:memchr', '(?m)^(a|é)+b', '', SHORT),
    ('attempt:none', r'(?m)^|\B', '-fno-one-pass-caret', SHORT),
    # the same two patterns as built by default, searched in one pass
    ('prefilter:none', r'(?m)^|\B', '', SHORT),
    ('search-start:reverse-pass', r'(?m)^|\Bé', '', SHORT),
    ('locate:char-step', r'\b\w*\b', '--ucp', SHORT),
    ('locate:char-step', r'\bfoo|\w+', '--ucp', WORD),
    ('locate:char-step', r'\B', '--ucp', SHORT),
    # the walk's start is the pre-check's hand-off (D232): at the word, and K bytes before it, where
    # the round-up decides (a start inside a character reads its tail as no word character, accepts
    # there, and the search ends on a match that is none: the next word is lost)
    ('locate:char-step', r'\bfoo\b', '--ucp', WORD),
    # its reverse pass stops at that start and still reads the character that holds the caller's one as
    # stray bytes (K245): with the caller's start overwritten, `foo` behind the tail of an e-acute is lost
    ('locate:char-step', r'\bfoo', '--ucp', WORD),
    ('locate:char-step', r'\Bfoo[a-z]+?', '--ucp', WORD),
    ('locate:char-step', r'\b\w{2}foo', '--ucp', WIDE),
    # two letters of 4 bytes in front of `foo` use all of K: a start that stops short of K bytes back
    # is seen only there. It does not replace the row above, which alone sees the dropped round-up
    ('locate:char-step', r'\b\w{2}foo', '--ucp', FULL),
    ('locate:rev-end', r'\B$', '', SHORT),
    ('locate:rev-end', '[^a]*$', '', SHORT),
    ('locate:cover', 'foo', '', WORD),
    ('locate:landmark-walk', r'(?:a|é)\x{20ac}+bab', '', SHORT),
    ('locate:unanchored', '(?!a)é*', '', SHORT),
    ('locate:empty', '(?:a|é)+(?<=foo|b)', '', WORD),
    ('prefilter:run-pinned-bounded', r'é{2}|((?:éa)){1,3}\B', '', SHORT),
    ('prefilter:run-pinned', 'é[aé]b{1,3}', '', SHORT),
    ('prefilter:offset-set-bounded', r'(?:foo){1,3}b?\b', '', WORD),
    ('prefilter:offset-set-bounded', '(?<=a)éb*', '', SHORT),
    ('prefilter:offset-set', '(?:éa){1,3}', '', SHORT),
    ('prefilter:handoff', '.{1,4}foo', '', WORD),
    ('prefilter:handoff', '(?=é)', '', SHORT),
    ('prefilter:handoff', '(?<=é)a?', '', SHORT),
    ('prefilter:first-memchr-bounded', r'\Ba+', '', SHORT),
    ('prefilter:first-class-bounded', r'(?<!\n)[^\n]', '', SHORT),
    ('vm-start:first-class', '(é|b)a', '--engine=vm', SHORT),
    ('prefilter:memchr-bounded', r'aé*\b', '', SHORT),
    ('prefilter:memchr', 'x*é', '', SHORT),
    ('prefilter:byte-class-bounded', r'\b(?:a|é)', '', SHORT),
    ('prefilter:byte-class', '(?:a|é){1,3}[^a]', '', SHORT),
    ('prefilter:none', '(?<!.)', '', SHORT),
    ('search-start:pinned', 'a*', '', SHORT),
    ('search-start:end-minus-width', '(?<=.)', '--ucp', SHORT),
    ('search-start:landing', 'éa?|b', '', SHORT),
    ('search-start:reverse-pass', 'éa|$', '', SHORT),
    ('search-start:attempt-start', r'(?m)^|\Bé', '-fno-one-pass-caret', SHORT),
    ('hyb-reseed:exact', r'(\w)*a', '', SHORT),
    ('hyb-reseed:clamped', r'(a|é)?(?<=.)\w', '', SHORT),
    ('hyb-reseed:anchored', '^((?:foo)+)(?<!é)', '', WORD),
    ('hyb-reseed:adaptive-dense', r'((?:éa){2})|(?<=ab)^\w+', '', SHORT),
    ('hyb-reseed:adaptive', '((?:foo)+)(?:foo)?(?<!é)', '', WORD),
    ('hyb-reseed:fixed', '((?:foo)+)(?:foo)?(?<!é)', '-fno-hyb-reseed', WORD),
    ('vm-start:none', r'(a)|\B', '', SHORT),
    ('vm-start:none', '(?<!é)', '--engine=vm', SHORT),
]
SILENT = {'locate:empty'}                # rows whose patterns match nothing
LONGEST = 5                              # tokens in the longest text


def listed_rows(pcrec):
    """The rows the compiler lists on AXES, as `axis:value` of their stamp."""
    out = subprocess.run([pcrec, '--list-axes'], capture_output=True, text=True,
                         check=True, timeout=60).stdout
    rows = set()
    for line in out.splitlines():
        f = line.split('\t')
        if len(f) > 5 and f[0] in AXES:
            axis = 'vm-start' if f[4].endswith('VM_START_SCAN') else f[0]
            rows.add('%s:%s' % (axis, f[5]))
    return rows


def took(row, st):
    """The row the stamps `st` name on `row`'s axis."""
    axis = row.split(':')[0]
    got = st.get(STAMP[axis])
    if axis in ('attempt', 'prefilter') and (axis == 'attempt') != (st.get('DFA_SCAN') == 'attempt'):
        axis = 'scan %s, prefilter' % st.get('DFA_SCAN')
    return '%s:%s' % (axis, got)


def ask(a, i, row, pat, flags, toks):
    """Compile the three arms and the driver, run it: (verdict, lines)."""
    d = os.path.join(a.work, 'm%04d' % i)
    os.makedirs(d)
    flags = flags.split()
    text = ''
    for p, arm in (('g', []), ('l', ['-fstartpos-guard=align']), ('o', ['-fno-startpos-guard'])):
        out = os.path.join(d, p + '.c')
        r = subprocess.run([a.pcrec, '-p', p, '-e', 'utf8', '--features', 'all', *flags, *arm,
                            '-o', out, '--pattern', pat], capture_output=True, text=True, timeout=60)
        if r.returncode:
            return 'refused', [r.stderr.strip()[:160]]
        if p == 'g':
            text = open(out).read() + open(out[:-1] + 'h').read()
    st = dict(re.findall(r'^#define G_(\w+) "([^"]*)"', text, re.M))
    if row and took(row, st) != row:
        return 'moved:', ['it takes %s' % took(row, st)]
    exe = os.path.join(d, 'drv')
    r = subprocess.run([a.cc, '-std=gnu11', '-O1', *os.environ.get('GENCFLAGS', '').split(), '-I' + d,
                        '-o', exe, DRIVER, *(['-DNO_ORACLE'] if a.no_oracle else a.libs)],
                       capture_output=True, text=True, timeout=300)
    if r.returncode:
        return 'no build:', r.stderr.splitlines()[:3]
    mode = ('g' if r'\G' in pat else '') + ('s' if st.get('DFA_SCAN') == 'char-step' else '') or '-'
    try:
        r = subprocess.run([exe, pat, hex(UTF | (UCP if '--ucp' in flags else 0)), toks, str(a.longest),
                            '7a', mode], capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return 'timeout', []
    lines = r.stdout.splitlines()
    if r.returncode or not lines or not lines[-1].startswith('COUNT'):
        return 'no count:', ['rc=%d' % r.returncode, (r.stderr or r.stdout)[-300:]]
    return 'ran', lines


def texts(toks, longest):
    """How many texts the driver owes: its loop's arithmetic, kept here."""
    n = len(toks.split())
    return sum(n ** k for k in range(longest + 1)) + 3 * sum(n ** k for k in range(3))


def fuzz_patterns(n, seed):
    rnd = random.Random(seed)
    atoms = ['a', 'b', 'é', '[^a]', '.', r'\w', '[aé]', r'\n', '(?:ab)', '(?:éa)', '(?:foo)', '(?:foé)',
             '(?:foo|bfé)', r'\x{20ac}', '(a|é)', r'(\w)']
    zero = [r'\b', r'\B', '(?m)^', '(?m)$', '$', r'\z', r'\Z', '^', r'\G', '(?<=a)', '(?<=é)', '(?<!a)',
            '(?<!é)', '(?<!.)', '(?<=.)', r'(?<=\n)', '(?<=ab)', '(?=é)', '(?!a)', '(?=a)', '(?!é)']
    quant = ['', '', '', '*', '?', '+', '*?', '{2}', '{1,3}']

    def unit():
        return rnd.choice(zero) if rnd.random() < .42 else rnd.choice(atoms) + rnd.choice(quant)
    seen = set()
    while len(seen) < n:
        pat = '|'.join(''.join(unit() for _ in range(rnd.choice([1, 1, 2, 2, 3])))
                       for _ in range(rnd.choice([1, 1, 1, 2, 2, 3])))
        seen.add(('', pat, '--ucp' if rnd.random() < .35 else '', rnd.choice([SHORT, WORD])))
    return sorted(seen)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pcrec', default=os.path.join(HERE, '..', '..', 'build', 'pcrec'))
    ap.add_argument('--cc', default='gcc')
    ap.add_argument('--libs', default=['-lpcre2-8'], type=str.split)
    ap.add_argument('--no-oracle', action='store_true')
    ap.add_argument('--fuzz', nargs=2, type=int, metavar=('N', 'SEED'))
    ap.add_argument('--longest', type=int, default=LONGEST)
    ap.add_argument('work')
    a = ap.parse_args()
    bad = []
    jobs = fuzz_patterns(*a.fuzz) if a.fuzz else W
    if not a.fuzz:
        have, listed = {w[0] for w in W}, listed_rows(a.pcrec)
        if {r.split(':')[0] for r in listed} != set(AXES) | {'vm-start'}:
            bad.append('--list-axes no longer lists %s: %s' % (', '.join(AXES), sorted(listed)))
        bad += ['row %s has no witness here' % r for r in sorted((listed | set(UNLISTED)) - have)]
    procs = int(os.environ.get('PROCS') or os.environ.get('PROCS_DEFAULT') or 2)
    with concurrent.futures.ThreadPoolExecutor(procs) as ex:
        res = list(ex.map(lambda t: ask(a, t[0], *t[1]), enumerate(jobs)))
    ran = refused = 0
    tot = dict.fromkeys(('calls', 'mid', 'ill', 'oracle'), 0)
    for (row, pat, flags, toks), (how, lines) in zip(jobs, res):
        name = '[%s] %s %s' % (row or 'fuzz', pat, flags)
        if how == 'refused' and a.fuzz:
            refused += 1
            continue
        if how != 'ran':
            bad.append('%s: %s %s' % (name, how, ' '.join(lines)))
            continue
        ran += 1
        bad += ['%s: %s' % (name, ln[5:].replace('\t', ' ')) for ln in lines if ln.startswith('FAIL')]
        n = {k: int(v) for k, v in re.findall(r'(\w+)=(\d+)(?=\t|$)', lines[-1])}
        for k in tot:
            tot[k] += n[k]
        if n['ill'] + n['wf'] != texts(toks, a.longest):
            bad.append('%s: %d texts, not %d' % (name, n['ill'] + n['wf'], texts(toks, a.longest)))
        if not a.fuzz and row not in SILENT and not n['hits']:
            bad.append('%s: no text matched' % name)
        if not n['mid'] or (not a.no_oracle and not n['oracle']):
            bad.append('%s: a rule was never asked (%s)' % (name, lines[-1]))
    for b in bad:
        print('BAD %s' % b)
    print('start_moves: %d of %d patterns ran (%d refused), %d rows; %d calls over %d ill-formed texts, '
          '%d from inside a character, %d answers of libpcre2; %d bad'
          % (ran, len(jobs), refused, len({w[0] for w in jobs}), tot['calls'], tot['ill'], tot['mid'],
             tot['oracle'], len(bad)))
    return 1 if bad or not ran else 0


if __name__ == '__main__':
    sys.exit(main())
