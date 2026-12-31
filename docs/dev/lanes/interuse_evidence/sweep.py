#!/usr/bin/env python3
"""sweep.py TREE OUT.tsv [STRIDE] -- over the corpus: each pattern's stated facts, proved or not by `A&~CLAIM`.

Per pattern: the facts come from a plain `--emit-facts` compile, the proof from a second program (ask.py). One line a claim:
id, pattern, options, fact, claim, answer (empty = proved), and for every proved claim the PLANT, the same claim made false.
Kinds: byte (req_set), byteK (req_set_maxoff), run (req_whole_run), width, start (start_set), group (group_offsets), pieces."""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
TREE, OUT = sys.argv[1], sys.argv[2]
STRIDE = int(sys.argv[3]) if len(sys.argv) > 3 else 1
sys.path[:0] = [os.path.join(TREE, 'tests/startset'), os.path.dirname(os.path.abspath(__file__))]
sys.dont_write_bytecode = True
import startset_lib as L, ask as Q
FACTS = os.environ.get('PCREC_FACTS', Q.BIN)          # the compiler whose facts are judged; the proofs always run in Q.BIN
X = lambda b: '\\x%02x' % b

def groups(p):
    """[(open index, close index)] of the capture groups of pattern text `p`; None where this small reader is unsure."""
    if re.search(r'\(\?[a-zA-Z^-]*n', p): return None               # (?n): plain parentheses do not count
    out, st, i, n = [], [], 0, len(p)
    while i < n:
        c = p[i]
        if c == '\\':
            if p[i+1:i+2] in ('Q', 'E', ''): return None
            i += 2; continue
        if c == '[':
            j = i + 1 + (p[i+1:i+2] == '^'); j += p[j:j+1] == ']'
            while j < n and p[j] != ']':
                if p[j] == '\\': j += 2; continue
                if p.startswith('[:', j):
                    k = p.find(':]', j)
                    if k > 0: j = k + 2; continue
                j += 1
            i = j + 1; continue
        if c == '(':
            m = re.match(r"\(\?P?<[A-Za-z_]\w*>|\(\?'\w+'", p[i:])
            if m: out.append([i, m.end(), None]); st.append(out[-1])
            elif p[i+1:i+2] == '*' or p.startswith('(?#', i): return None
            elif p[i+1:i+2] == '?': st.append(None)
            else: out.append([i, 1, None]); st.append(out[-1])
        elif c == ')':
            if not st: return None
            g = st.pop()
            if g: g[2] = i
        i += 1
    return None if st else out

def claims(p, f, enc):
    """(kind, proof program's right side, the plant's) from the facts record `f`; ('kind', None, why) where it cannot be said."""
    v = {k: r['value'] for k, r in f.items() if r['status'] == 'derived'}
    utf = enc == 'utf8'
    ok = lambda bs: not utf or all(b < 128 for b in bs)
    if v.get('req_set', 'none') != 'none':
        for b in map(int, re.split('[, ]+', v['req_set'])):
            if ok([b]): yield 'byte', '~(?s-i:.*%s.*)' % X(b), '~(?s-i:.*\\x01.*)'
            else: yield 'byte', None, 'part of a character'
    if v.get('req_set_maxoff', 'none') != 'none':
        for m in v['req_set_maxoff'].split(','):
            b, k = m.split(':')
            if k == 'unbounded': continue
            if utf: yield 'byteK', None, 'offset in bytes'
            else: yield 'byteK', '~(?s-i:[^%s]{0,%s}%s.*)' % (X(int(b)), k, X(int(b))), '~(?s-i:.{0,%s}\\x01.*)' % k
    r = v.get('req_whole_run', 'none')
    if r not in ('none', ''):
        mk = re.fullmatch('((?:[0-9a-f]{2})+)/((?:[0-9a-f]{2})+)', r)          # value/mask, two hex digits a place
        if mk:
            val, msk = map(bytes.fromhex, mk.groups())
            r = ''.join('[' + ''.join('%02x' % b for b in range(256) if b & m == x) + ']' for x, m in zip(val, msk))
        toks = re.findall(r'\[[^\]]*\]|[0-9a-f]{2}', r)
        one = lambda t: '[' + re.sub(r'([0-9a-f]{2})', r'\\x\1', t.strip('[]').replace(',', '')) + ']'
        bs = [int(h, 16) for h in re.findall('[0-9a-f]{2}', r)]
        k = v.get('req_landmark_maxoff', 'none')
        if ''.join(toks) != r: yield 'run', None, 'spelling not read: ' + r
        elif not ok(bs): yield 'run', None, 'part of a character'
        elif k.startswith('-'): yield 'run', None, 'begins before the match'
        else:
            t = ''.join(map(one, toks)); yield 'run', '~(?s-i:.*%s.*)' % t, '~(?s-i:.*%s\\x01.*)' % t
    m = re.fullmatch(r'\[(\d+),(\d+|inf)[\])]', v.get('width', ''))
    if m:
        lo, hi = m.group(1), m.group(2).replace('inf', '')
        if utf: yield 'width', None, 'counted in bytes'
        else: yield 'width', '~(?s-i:.{%s,%s})' % (lo, hi), '~(?s-i:.{%d,%s})' % (int(lo) + 1, hi and str(max(int(hi), int(lo) + 1)))
    s = v.get('start_set', '')
    if ':' in s:
        h = bytes.fromhex(s.split(':')[1]); bs = [b for b in range(256) if h[b >> 3] >> (b & 7) & 1]
        if utf: yield 'start', None, 'a set of bytes'
        elif bs: yield 'start', '~(?-i:%s(?s-i:.*)|)' % Q.cls(bs), '~(?-i:%s(?s-i:.*)|)' % (Q.cls(bs[1:]) if bs[1:] else X(1))

def group_claims(p, f, enc):
    r = f.get('group_offsets', {}).get('value', 'none')
    if not r.startswith('g'): return
    gs = groups(p)
    if enc == 'utf8': yield None, 'group', None, 'counted in bytes'; return
    if not gs: yield None, 'group', None, 'groups not read'; return
    for it in r.split(';'):
        if '=tracked' in it: continue                                # the fact says nothing about this group's place
        m = re.fullmatch(r'g(\d+)=([SE])([+-]\d+)?\.\.([SE])([+-]\d+)?', it)
        if not m: yield None, 'group', None, 'spelling not read: ' + it; continue
        g, a, b = int(m.group(1)), int(m.group(3) or 0), int(m.group(5) or 0)
        if g > len(gs): yield None, 'group', None, 'groups not read'; continue
        o, l, c = gs[g - 1]
        if re.match(r'\{|\*|\+|\?', p[c+1:c+2] or 'x'): yield None, 'group', None, 'a repeat stands on the group'; continue
        q = p[:o] + '(?:\\x01(?:' + p[o+l:c] + ')\\x02)' + p[c+1:]
        N = r'[^\x01\x02]'
        def side(a, b):
            if m.group(2) + m.group(4) == 'SS': return r'%s{%d}\x01%s{%d}\x02%s*' % (N, a, N, b - a, N)
            if m.group(2) + m.group(4) == 'EE': return r'%s*\x01%s{%d}\x02%s{%d}' % (N, N, b - a, N, -b)
            return r'%s{%d}\x01%s*\x02%s{%d}' % (N, a, N, N, -b)
        yield q, 'group', '%s*\\x01%s*\\x02%s*&~%s' % (N, N, N, side(a, b)), '%s*\\x01%s*\\x02%s*&~%s' % (N, N, N, side(a + 1, b + 1) if m.group(2) == 'S' and m.group(4) == 'S' else side(a, b - 1) if m.group(4) == 'E' and m.group(2) == 'S' else side(a - 1, b - 1))

def one(b):
    p, args, out = b['pattern'].decode('latin-1'), list(b['args']), []
    row = lambda *c: out.append('\t'.join([b['id'], repr(p)[1:-1], ' '.join(args), *c]))
    enc = 'utf8' if '--encoding=utf8' in args else 'byte'
    r = subprocess.run([FACTS, *args, '--emit-facts', '--pattern', b['pattern']], capture_output=True, timeout=120)
    if r.returncode: row('-', '', 'pattern refused', ''); return out
    args = [a for a in args if not a.startswith('--engine')]
    if '--features' in args:
        i = args.index('--features'); args[i+1] = ('' if args[i+1] == 'none' else args[i+1] + ',') + 'modifiers,bool-ops'
    else: args += ['--features', 'std1,modifiers,bool-ops']
    if 'bool-ops' not in ' '.join(b['args']): p = lit(p)
    host = '(?:%s)' % p
    base = Q.ask(host + '&(?s-i:.*)', args)
    if base != 'some': row('-', '', 'operand ' + base, ''); return out
    f, _ = L.facts(r.stdout.decode('latin-1'))
    todo = [(host, *c) for c in claims(p, f, enc)] + [('(?:%s)' % q if q else None, k, c, w) for q, k, c, w in group_claims(p, f, enc)]
    if not todo: row('none', '', 'no claim', '')
    for h, kind, good, bad in todo:
        if good is None: row(kind, '', 'not sayable: ' + bad, ''); continue
        a = Q.ask(h + '&' + good, args)
        if kind == 'group' and a == 'empty' and Q.ask(h + '&' + good.split('&')[0], args) != 'some': a = 'vacuous (an anchor inside the group?)'
        row(kind, good, a, Q.ask(h + '&' + bad, args) if a == 'empty' else '')
    return out

def lit(p):
    """`&` and `~` are plain characters without the module: escape them outside classes and escapes."""
    out, i, k = '', 0, False
    while i < len(p):
        c = p[i]
        if c == '\\': out += p[i:i+2]; i += 2; continue
        if c == '[' and not k: k = True; out += p[i:i+2] if p[i+1:i+2] in '^]' else c; i += 2 if p[i+1:i+2] and p[i+1] in '^]' else 1; continue
        if c == ']': k = False
        out += '\\' + c if c in '&~' and not k and not p.startswith('(?&', i - 2) else c; i += 1
    return out

if __name__ == '__main__':
    blocks, n = L.corpus_blocks(Q.BIN, TREE); blocks = blocks[::STRIDE]
    with ThreadPoolExecutor(2) as ex, open(OUT, 'w') as o:
        for ls in ex.map(one, blocks): o.write('\n'.join(ls) + '\n')
    print('blocks', len(blocks), n, 'questions', Q.calls[0])
