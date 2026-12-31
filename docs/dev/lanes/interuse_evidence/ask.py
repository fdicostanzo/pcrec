#!/usr/bin/env python3
"""ask.py [-e utf8] [-w] [--pcrec BIN] PATTERN -- does PATTERN (with `&`, `&~`) match any text at all?

Prints `empty` (proved: no text), `some` (not proved empty), or `refused: ...`; with -w a shortest matching text after `some`.
Exit 0 empty, 1 some, 2 refused. The answer is pcrec's fact `never_matches` (docs/spec/facts_listing.md 4.1.2p12). The shortest
text is found with the same question: first its length, by doubling and halving `&(?s:.{0,N})`, then byte by byte, by halving
the byte set. Byte encoding only for -w. Evidence tool of lane interuse; nothing in the build uses it."""
import os, re, subprocess, sys
BIN = os.environ.get('PCREC', 'build/pcrec')
calls = [0]

def ask(pat, args=()):
    """Asked of `^(?:PAT)` first: the same answer, and no states spent on every later start; as written where that is too large."""
    a = ask1('^(?:%s)' % pat, args)
    return ask1(pat, args) if re.match('refused.*(states|too large|budget)', a) else a

def ask1(pat, args=()):
    calls[0] += 1
    a = [x for x in args]
    if '--features' not in a: a += ['--features', 'all,bool-ops']
    p = pat.encode('latin-1') if isinstance(pat, str) else pat
    r = subprocess.run([BIN, *a, '--no-captures', '--emit-facts', '--pattern', p], capture_output=True, timeout=60)
    if r.returncode: return 'refused: ' + r.stderr.decode('latin-1').strip().split('\n')[0].replace('pcrec: ', '', 1)
    m = re.search(rb'\tnever_matches\t.*?\t(?:yes|no)\t([\w-]+)\t', r.stdout)
    if not m: return 'refused: no never_matches row'          # never a default answer
    return {b'empty-machine': 'empty', b'no': 'some'}[m.group(1)]

def cls(bs): return '[' + ''.join('\\x%02x' % b for b in bs) + ']'

def witness(pat, args=(), cap=4096):
    """A shortest text of `pat`; ValueError where a question is refused."""
    def has(f):
        a = ask('(?:%s)&%s' % (pat, f), args)
        if a.startswith('refused'): raise ValueError(a)
        return a == 'some'
    if has('(?:)'): return b''
    hi = 1
    while not has('(?s:.{0,%d})' % hi):
        hi *= 2
        if hi > cap: raise ValueError('longer than %d' % cap)
    lo = hi // 2                                              # no text of length <= lo
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if has('(?s:.{0,%d})' % mid): hi = mid
        else: lo = mid
    got = ''
    pref = sorted(range(256), key=lambda b: (not chr(b).isalnum() or b > 126, not 32 < b < 127, b))   # letters first
    for i in range(hi):
        s = pref
        while len(s) > 1:
            h = s[:len(s) // 2]
            s = h if has('(?s:%s%s.{%d})' % (got, cls(h), hi - i - 1)) else s[len(s) // 2:]
        got += '\\x%02x' % s[0]
    return bytes.fromhex(got.replace('\\x', ''))

if __name__ == '__main__':
    av, w, args = sys.argv[1:], False, []
    while av and av[0] in ('-e', '-w', '--pcrec'):
        o = av.pop(0)
        if o == '-w': w = True
        elif o == '-e': args = ['-e', av.pop(0)]
        else: BIN = av.pop(0)
    a = ask(os.fsencode(av[0]).decode('latin-1'), args)
    print(a, end='')
    if a == 'some' and w: print('  shortest:', repr(witness(av[0], args))[1:], ' (%d questions)' % calls[0], end='')
    print()
    sys.exit({'empty': 0, 'some': 1}.get(a, 2))
