#!/usr/bin/env python3
"""stopbound.py CC OPT SRCDIR OUTDIR IDS...: the STOP-PATH BOUND COUNTER (walk_bound.md rev 2 §4.3), prototype.

For each artifact ID.c in SRCDIR (the subject text) three texts are compiled with `CC OPT -S`:
  SUBJ = the subject as emitted;
  CUT  = SUBJ with the gcc arm's stop-path statement `if (!(BOUND)) break; ` cut (the ONE change: the pair
         differs only in the property counted; LIM and everything else stay);
  MARK = CUT with `__asm__ volatile ("WLCOPY"); ` in the cut's place: its listing counts the stop path's
         copies per function (a function that inlines WL k times holds k markers).
Per function F (a symbol of the listing): copies(F) = markers in MARK; dcmp(F) = compares in SUBJ - compares in CUT.
dbr(F) = conditional branches in SUBJ - in CUT (the bound is a `break`: kept, it is a branch of its own).
F KEEPS the bound iff copies(F) > 0 and dbr(F) >= copies(F); else it is MERGED (no branch of its own).
dcmp is printed beside it, never judged (arm64 writes `ands` or `tst` for one test by register pressure alone).
A row is KEPT iff every F with copies > 0 keeps it. If SUBJ holds no stop-path bound, CUT == SUBJ and the row reads
MERGED by construction (the S6075 text). Branches: arm64 b.<cc>/b<cc>, cbz cbnz tbz tbnz; x86 j<cc> (not jmp). Compares: arm64 cmp cmn ccmp ccmn subs adds tst; x86 cmp* test*.
Output: one line per row: ID verdict, then F:copies:dbr:dcmp for every F with copies > 0. DIRECTIONAL on the Mac."""
import sys, os, re, subprocess, concurrent.futures as cf
cc, opt, src, out = sys.argv[1:5]; ids = sys.argv[5:]
os.makedirs(out, exist_ok=True)
BOUND = re.compile(r'(#define RX_MF\d+_WL\([^)]*\) \{ const unsigned char.*?rx_mf\d+_c = \(size_t\)\(rx_mf\d+_p - rx_mf\d+_s\); )(if \(!\(rx_mf\d+_c(?: \+ \d+)? < rx_mf\d+_n\)\) break; )')
CMP = re.compile(r'^\s+(cmp|cmn|ccmp|ccmn|subs|adds|tst|cmp[bwlq]?|test[bwlq]?)\s')
BR = re.compile(r'^\s+(b\.?(eq|ne|cs|hs|cc|lo|mi|pl|vs|vc|hi|ls|ge|lt|gt|le)|cbz|cbnz|tbz|tbnz|j(?!mp)[a-z]+)\s')
FN = re.compile(r'^(_?[A-Za-z_][\w.$]*):')
def funcs(s):
    cur, d = None, {}
    for line in s.split('\n'):
        m = FN.match(line)
        if m and not m.group(1).startswith(('L', '_.', '.L', 'lC', 'LC', 'lFE', 'LFE', 'LFB')):
            cur = m.group(1); d.setdefault(cur, [0, 0, 0]); continue
        if cur is None: continue
        if CMP.match(line): d[cur][0] += 1
        if 'WLCOPY' in line: d[cur][1] += 1
        if BR.match(line): d[cur][2] += 1
    return d
def one(i):
    t = open(os.path.join(src, i + '.c'), encoding='latin-1').read()
    m = BOUND.search(t)
    texts = {'subj': t}
    if m:
        texts['cut'] = t[:m.start(2)] + t[m.end(2):]
        texts['mark'] = t[:m.start(2)] + '__asm__ volatile ("WLCOPY"); ' + t[m.end(2):]
    else:   # no stop-path bound in the subject: the marker goes where R-67's text has its WT use
        m2 = re.search(r'(#define RX_MF\d+_WL\([^)]*\) \{ const unsigned char.*?rx_mf\d+_c = \(size_t\)\(rx_mf\d+_p - rx_mf\d+_s\); )', t)
        texts['cut'] = t
        texts['mark'] = t[:m2.end(1)] + '__asm__ volatile ("WLCOPY"); ' + t[m2.end(1):]
    res = {}
    for k, v in texts.items():
        d = os.path.join(out, i, k); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, i + '.c'), 'w', encoding='latin-1').write(v)
        r = subprocess.run([cc, opt, '-S', '-I', src, '-o', os.path.join(d, i + '.s'), os.path.join(d, i + '.c')], capture_output=True)
        if r.returncode: return i + ' CCFAIL ' + k
        res[k] = funcs(open(os.path.join(d, i + '.s'), encoding='latin-1').read())
    parts, kept = [], True
    z = [0, 0, 0]
    for f, (_, cp, _b) in sorted(res['mark'].items()):
        if cp == 0: continue
        dc = res['subj'].get(f, z)[0] - res['cut'].get(f, z)[0]
        db = res['subj'].get(f, z)[2] - res['cut'].get(f, z)[2]
        parts.append('%s:%d:%d:%d' % (f, cp, db, dc))
        if db < cp: kept = False
    if not parts: return i + ' NOCOPY'
    return i + (' KEPT ' if kept else ' MERGED ') + ' '.join(parts)
with cf.ThreadPoolExecutor(4) as ex:
    for line in ex.map(one, ids): print(line, flush=True)
