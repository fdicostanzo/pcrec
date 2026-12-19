#!/usr/bin/env python3
"""flipcen C-b1 population census: for every compiled key of fliploss1's census.tsv (m_all/census.tsv), read the
PRE-site statement (--emit-facts stamps + req_set_maxoff) and derive LC (lcderive.py) for every presence ENTRY.
usage: lc_census.py PCREC census.tsv out.tsv      one row per (key, variant, entry)
variant: 'a' default compile, 'd' = -fno-long-lookaround-dfa compile (the VM consumer)."""
import sys, os, re, subprocess
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lcderive as L

P, tsv, out = sys.argv[1:4]

def decode(p):
    r = []; i = 0
    while i < len(p):
        c = p[i]
        if c == '\\' and i + 1 < len(p):
            e = p[i + 1]
            if e == '\\': r.append('\\'); i += 2
            elif e == '"': r.append('"'); i += 2
            elif e == 'n': r.append('\n'); i += 2
            elif e == 't': r.append('\t'); i += 2
            elif e == 'r': r.append('\r'); i += 2
            elif e == 'x' and re.match(r'[0-9a-fA-F]{2}', p[i + 2:i + 4]): r.append(chr(int(p[i + 2:i + 4], 16))); i += 4
            else: r.append(c); i += 1
        else: r.append(c); i += 1
    return ''.join(r)

def facts(pat, flags, enc, deny):
    cmd = [P, '--features', 'all', '--emit-facts', '--pattern-esc', '--pattern', '"' + pat + '"']
    if 'i' in flags: cmd.append('-i')
    if enc: cmd += ['-e', enc]
    if deny: cmd.append('-fno-long-lookaround-dfa')
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if r.returncode: return None
    f = {}
    for ln in r.stdout.splitlines():
        c = ln.split('\t')
        if len(c) >= 7 and c[0] in ('byte', 'utf8') and c[2] in ('pattern',): f[c[1]] = c[6]
        elif len(c) == 3 and c[0] in ('byte', 'utf8') : f['S:' + c[1]] = c[2].strip('"')
    return f

parse_run = L.parse_run

def bits(s): return 8 - (len(s) - 1).bit_length() if len(s) > 1 else 8

PATS = {}
def entry_row(key, var, kind, ident, K, ex, matcher, stamp):
    row = {'key': key, 'var': var, 'kind': kind, 'ent': ident, 'K': K, 'stamp': stamp}
    if K is not None and K < 0:
        row.update(status='omit-K<0', n='', lc=''); return row
    try:
        r = L.derive(ex, matcher)
    except L.OverCap:
        row.update(status='omit-overcap', n='>MAX'); return row
    row['n'] = r['n']
    if r['n'] > 16: row.update(status='omit-overcap')
    elif r['n'] == 0: row.update(status='nopos-la' if '(?=' in PATS.get(key, '') or '(?!' in PATS.get(key, '') else 'nopos')
    elif r['n_live'] == 0: row.update(status='dead-never')
    elif r['gap'] and r['lc']: row.update(status='omit-gap')
    elif not r['lc']: row.update(status='empty-' + r['cause'])
    else: row.update(status='stated')
    lc = r['lc']
    row['gap'] = int(bool(r.get('gap')))
    row['lclen'] = len(lc)
    row['lc_exact_bits'] = sum(bits(s) for s, e in lc[:8] if e)
    row['lc_hull_bits'] = sum(bits(s) for s, e in lc[:8] if not e)
    row['cut8'] = max(0, len(lc) - 8)
    row['lc'] = ' '.join(('E' if e else 'H') + str(len(s)) for s, e in lc[:8])
    return row

def one(item):
    key, h, src, flags, enc = item
    pat = decode(key); PATS[h] = pat
    rows = []
    for var in ('a', 'd'):
        f = facts(key, flags, enc, var == 'd')
        if f is None: rows.append({'key': h, 'var': var, 'kind': '-', 'ent': '', 'status': 'compile-fail'}); continue
        stamp = f.get('S:RX_ENGINE', '?') + '/' + f.get('S:RX_DFA_PREFILTER', '?')
        run = f.get('S:RX_REQ_RUN', 'none'); mo = f.get('req_set_maxoff', 'none')
        if run == 'none' and f.get('S:RX_REQ_BYTE', 'none') == 'none' and mo == 'none':
            rows.append({'key': h, 'var': var, 'kind': 'nosite', 'ent': '', 'status': 'nosite', 'stamp': stamp}); continue
        try:
            ex = L.expand_top(L.parse(pat, flags))
        except L.Unparsed as e:
            rows.append({'key': h, 'var': var, 'kind': 'site', 'ent': '', 'status': 'unparsed-' + str(e), 'stamp': stamp}); continue
        except L.OverCap:
            rows.append({'key': h, 'var': var, 'kind': 'site', 'ent': '', 'status': 'omit-overcap-expand', 'stamp': stamp}); continue
        except Exception as e:
            rows.append({'key': h, 'var': var, 'kind': 'site', 'ent': '', 'status': 'unparsed-exc-' + type(e).__name__, 'stamp': stamp}); continue
        if run != 'none':
            try: pr = parse_run(run)
            except Exception: pr = None; sys.stderr.write('RUNTOK ' + run + '\n')
            hk = f.get('S:RX_REQ_HANDOFF', 'none'); hk = int(hk) if re.match(r'-?\d+$', hk) else None
            if pr: rows.append(entry_row(h, var, 'run', run, hk, ex, L.run_matcher(pr[0]), stamp))
        if mo != 'none':
            for tk in mo.split(','):
                b, k = tk.split(':')
                k = int(k) if re.match(r'-?\d+$', k) else None
                rows.append(entry_row(h, var, 'byte', b, k, ex, L.byte_matcher(int(b)), stamp))
    return rows

items = []
for ln in open(tsv, encoding='utf8', errors='replace'):
    c = ln.rstrip('\n').split('\t')
    if len(c) < 7 or c[2] == 'ERR': continue
    items.append((c[6], c[0], c[1], c[4], c[5]))
cols = ['key', 'var', 'kind', 'ent', 'K', 'stamp', 'status', 'n', 'gap', 'lclen', 'lc_exact_bits', 'lc_hull_bits', 'cut8', 'lc']
with ThreadPoolExecutor(12) as ex, open(out, 'w') as w:
    w.write('\t'.join(cols) + '\n')
    for rows in ex.map(one, items):
        for r in rows: w.write('\t'.join(str(r.get(c, '')) for c in cols) + '\n')
