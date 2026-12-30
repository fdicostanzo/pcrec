"""r67 prototype census (THROWAWAY): over u2time's population, main's DEFAULT text D against the R-67 text R made from it
by text (gcc arm = loopwhy's arm Q, arms.bounded, the judged spelling; other arm = today's statement loop, the walk macro
kept). Per row: site shape, compare band, d, C-kinds in the test, bytes added; then (stage 2) tokens and machine code.
python3 census.py OUT [N]   (stage 1: emit + transform + classify + sizes)"""
import os, re, sys, subprocess, json
from concurrent.futures import ThreadPoolExecutor
WT = '/Users/claude/pcrec/worktrees/r67design'
sys.path[:0] = [WT + '/tests/memfn/timing', WT + '/docs/dev/lanes/loopwhy_evidence']
import u2time_lib as L, arms
PCREC = WT + '/build/pcrec'
GCC = '#if defined(__GNUC__) && !defined(__clang__)\n'
DEF = re.compile(r'^#define (?P<name>(?P<up>\w+)_MF(?P<k>\d+)_WV)\((?P<s>\w+), (?P<n>\w+), (?P<c>\w+)\) (?P<body>.*) \n', re.M)


def r67(src, form='Q'):
    """(R text, list of per-site info dicts, list of skipped reasons)"""
    out = src; sites = []; skip = []
    for m in list(DEF.finditer(src)):
        name, S, N, C = m['name'], m['s'], m['n'], m['c']; h = C[:-1]
        body = m['body']
        kind = 'walk'
        tm = re.fullmatch(r'\{ size_t (\w+k) = %s; while \(\1(?P<d>(?: [+-] \d+)?) < %s && !(\w+st)\[%s\[\1(?P=d)\]\]\) \1\+\+; %s = \1; \}' % (
            re.escape(C), re.escape(N), re.escape(S), re.escape(C)), body)
        if tm:
            kind = 'table'; d = tm['d']
            body = 'while (%s%s < %s && !(%s[%s[%s%s]])) %s++;' % (C, d, N, tm[3], S, C, d, C)
        use = '%s(%s, %s, %s) ' % (name, S, N, C)
        i = out.find('for (;;) { ' + use)
        if i < 0: skip.append('no-loop-head'); continue
        # today's statement loop with the macro expanded, for arms.SITE
        j = out.find(' } ', i)
        seg_end = None
        for mm in arms.SITE.finditer(out[:i] + out[i:].replace(use, body + ' ', 1)):
            if mm.start() == i: seg_end = mm; break
        if not seg_end: skip.append('site-shape'); continue
        mm = seg_end
        x = re.match(r'if \(!\(%s(?: \+ (\d+))? < %s\)\) break; ' % (re.escape(C), re.escape(N)), mm['rest'])
        if not x: skip.append('bound-shape'); continue
        if re.search(r'\b%sf\b' % re.escape(h), mm['rest'][x.end():].replace('{ %sf = 1; break; }' % h, '')): skip.append('test-reads-F'); continue
        one = '{ ' + arms.bounded('Q', mm) + '}'
        if form == 'Qi':   # the window test over the index: C = P - S at a stop (the test text unchanged)
            hh = h; P = hh + 'p'
            ww = int(x[1] or 0); lim = '%sn' % hh if not ww else '(%sn > %d ? %sn - %d : 0)' % (hh, ww, hh, ww)
            one = ('{ const unsigned char *%s = %s + %s, *%sl = %s + %s; for (; %s < %sl; %s++) { if (__builtin_expect(!(%s), 1)) continue; '
                   '%s = (size_t)(%s - %s); %s } } ' % (P, S, C, hh, S, lim, P, hh, P, arms.ptr(mm, mm['e']), C, P, S, mm['rest'][x.end():]))
        if form == 'Qs':   # the window test as its own macro WT, named by both arms; the stop over *P; C at a stop
            hh = h; P = hh + 'p'; d0 = int((mm['b'].split(C)[1].split('<')[0].replace(' ', '') or '0'))
            ww = int(x[1] or 0); kk = ww
            lim = '%s + %s' % (S, N) if not kk else '%s + (%s > %d ? %s - %d : 0)' % (S, N, kk, N, kk)
            sd = '' if not d0 else ' + %d' % d0 if d0 > 0 else ' - %d' % -d0
            md = '' if not d0 else ' - %d' % d0 if d0 > 0 else ' + %d' % -d0
            stop = re.sub(r'%s\[%s(?: [+-] \d+)?\]' % (re.escape(S), re.escape(C)), '*' + P, mm['e'])
            testm = re.match(r'if (.*) \{ %sf = 1; break; \}$' % re.escape(hh), mm['rest'][x.end():])
            wt = '%s_MF%s_WT' % (m['up'], m['k'])
            wtdef = '#define %s(%s, %s, %s) %s\n' % (wt, S, N, C, testm[1])
            one = ('{ const unsigned char *%s = %s + %s%s, *%sl = %s%s; for (; %s < %sl; %s++) { if (__builtin_expect(!(%s), 1)) continue; '
                   '%s = (size_t)(%s - %s)%s; if %s(%s, %s, %s) { %sf = 1; break; } } } ' % (P, S, C, sd, hh, lim, sd, P, hh, P, stop, C, P, S, md, wt, S, N, C, hh))
        today_len = len(mm[0]) - len(body + ' ') + len(use)
        today = out[i:i + today_len]
        assert today.startswith('for (;;) { ' + use) and today.endswith(' } '), today[-40:]
        wl = '%s_MF%s_WL' % (m['up'], m['k']); F = h + 'f'
        block = (GCC + '#define %s(%s, %s, %s, %s) %s\n#else\n#define %s(%s, %s, %s, %s) %s\n#endif\n' % (
            wl, S, N, C, F, one, wl, S, N, C, F, today))
        if form == 'Qs':
            today = today.replace('if %s {' % testm[1], 'if %s(%s, %s, %s) {' % (wt, S, N, C), 1)
            block = wtdef + (GCC + '#define %s(%s, %s, %s, %s) %s\n#else\n#define %s(%s, %s, %s, %s) %s\n#endif\n' % (
                wl, S, N, C, F, one, wl, S, N, C, F, today))
        out = out[:i] + '%s(%s, %s, %s, %s) ' % (wl, S, N, C, F) + out[i + today_len:]
        out = out.replace(m[0], m[0] + block, 1)
        test = mm['rest'][x.end():]
        ck = sorted(set(re.sub(r'\d+', 'k', y) for y in re.findall(r'%s\[%s(?: [+-] \d+)?\]|%s(?: [+-] \d+)? (?:<|>=|<=|>) %s|%s < \d+|\b%s\b' % (
            re.escape(S), re.escape(C), re.escape(C), re.escape(N), re.escape(C), re.escape(C)), test)))
        sites.append(dict(kind=kind, w=int(x[1] or 0), d=int((mm['b'].split(C)[1].split('<')[0].replace(' ', '') or '0')),
                          ck=ck, unused_e=('*%se = ' % h) in one and ('%se' % h) not in one.split('*%se = ' % h, 1)[1], block=len(block),
                          use_delta=len('%s(%s, %s, %s, %s) ' % (wl, S, N, C, F)) - len(today)))
    return out, sites, skip


def row(r, OUT):
    d = os.path.join(OUT, r['id']); os.makedirs(d, exist_ok=True)
    pat = L.unesc(r['pattern_esc'])
    rc, err = L.compile_c(PCREC, r['args'], pat, d + '/a.c')
    if rc: return dict(id=r['id'], state='refused', err=err.decode('latin-1')[:200])
    src = open(d + '/a.c', encoding='latin-1').read()
    t, sites, skip = r67(src, os.environ.get('R67_FORM', 'Q'))
    open(d + '/r.c', 'w', encoding='latin-1').write(t)
    return dict(id=r['id'], state='ok', band=r['band'], form=r['form'], walks=src.count('_WV('), sites=sites, skip=skip,
                dlen=len(src), rlen=len(t))


if __name__ == '__main__':
    OUT = sys.argv[1]; pop = L.read_pop(WT + '/tests/memfn/timing/u2time_pop.tsv')
    if len(sys.argv) > 2: pop = pop[:int(sys.argv[2])]
    with ThreadPoolExecutor(8) as P: R = list(P.map(lambda r: row(r, OUT), pop))
    json.dump(R, open(OUT + '/stage1.json', 'w'), indent=0)
    ok = [x for x in R if x['state'] == 'ok']
    print('rows', len(R), 'ok', len(ok), 'refused', len(R) - len(ok))
    print('with a walk macro', sum(1 for x in ok if x['walks']), 'rewritten', sum(1 for x in ok if x['sites']))
    from collections import Counter
    print('skips', Counter(s for x in ok for s in x['skip']))
    print('kinds', Counter(s['kind'] for x in ok for s in x['sites']))
    print('ck', Counter(c for x in ok for s in x['sites'] for c in s['ck']))
    print('d', Counter(s['d'] for x in ok for s in x['sites']), 'unused e', sum(s['unused_e'] for x in ok for s in x['sites']))
    dl = sorted(x['rlen'] - x['dlen'] for x in ok if x['sites'])
    if dl: print('bytes added: median', dl[len(dl) // 2], 'min', dl[0], 'max', dl[-1], 'n', len(dl))
