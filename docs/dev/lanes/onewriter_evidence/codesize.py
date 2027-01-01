"""onewriter: bytes of CODE (no tables, no comments: what the 500,000 limit counts) of today's walker, of the trial's text, and of the trial's text in the group step's spelling
(short labels, `at`, four spaces; made here by rewriting the trial's text, and compiled once a pattern to show it is C).   codesize.py PCREC_TRIAL POPDIR SCRATCH"""
import sys, re, json, os, subprocess, statistics as st
P, D, S = sys.argv[1:4]
def code(t):
    t = re.sub(r'/\*.*?\*/', '', t, flags=re.S); t = re.sub(r'(?m)^[ \t]*static const [^\n]*\[[^\n]*= *\{.*?\};\n', '', t, flags=re.S); return len(re.sub(r'\n[ \t]*(?=\n)', '', t))
def short(t, p):
    m = re.search(r'(?m)^int %s__search|^int %s__find|size_t scan_position = start;' % (p, p), t); a = t.index('        size_t scan_position = start;\n'); b = t.index(p + '_done:\n', a); x = t[a:b]
    x = x.replace('size_t scan_position = start;', 'size_t at = start;').replace('scan_position', 'at').replace('last_accept_position', 'last').replace(': __attribute__((unused));', ':')
    x = re.sub(r'\b%s_(s\d+|dead|done)\b' % p, r'\1', x); x = re.sub(r'(?m)^        (?=\s*\S)', '    ', x)
    x = re.sub(r'(?m)^\s*case (\d+):\n(?=\s*case)', r'    case \1: ', x); x = re.sub(r'\n +at\+\+;\n +goto (s\d+);', r' at++; goto \1;', x); x = re.sub(r'(case \d+:|default:)\n\s+goto', r'\1 goto', x)
    x = re.sub(r'\{ at\+\+; goto (s\d+);\n\s*\}', r'{ at++; goto \1; }', x)
    y = t[b:]; return t[:a] + '    __label__ unused_;\n'[:0] + x + y.replace(p + '_done:\n', 'done:\n', 1).replace('last_accept_position', 'last')
def emit(form, k, extra=()):
    e = {q: v for q, v in os.environ.items() if q != 'OW_FORM'}
    if form: e['OW_FORM'] = form
    a = [P, '-p', 'rx', '--features', 'all', '--max-emit-code-bytes=2000000', '--max-emit-bytes=4000000', '-o', '-'] + (['-e', 'utf8'] if 'u' in k[0] else []) + (['-i'] if 'i' in k[0] else []) + (['--ucp'] if 'p' in k[0] else []) + ['--pattern', k[1].encode('latin-1')]
    r = subprocess.run(a, capture_output=True, env=e); return r.stdout.decode('latin-1') if not r.returncode else None
big = [('', '^(?:[a-f]\\d?){900}$'), ('', '^(?:[a-f]\\d?){1300}$'), ('', '^(?:[a-f]+\\d){1300}$'), ('', '^(?:\\w+ ){1200}\\w+$'), ('', '^(?:[^,\\n]*,){1200}'), ('', '^[ab]*a[ab]{8}$'), ('', '^(?:[a-f]\\d){1000}$'), ('', '^\\w{1,500}$')]
R = []; bad = 0
for k in [tuple(x['k']) for x in json.load(open(D + '/pop.json'))] + big:
    t, s = emit('', k), emit('S', k)
    if t is None or s is None or 'rx_dead' not in t or 'rx_dead' not in s: print('left out', k[1][:50], t is None, s is None); continue
    z = short(s, 'rx'); q = subprocess.run(['gcc', '-fsyntax-only', '-w', '-x', 'c', '-'], input=z.encode('latin-1'), capture_output=True); bad += q.returncode != 0
    if q.returncode and bad < 4: print(k, q.stderr.decode()[:300])
    r = (k, code(t), code(s), code(z)); R.append(r)
    if k in big: print('%-34s today %7d trial %7d short %7d' % (k[1], *r[1:]))
print('patterns', len(R), 'not C', bad); g = sorted(R[:-len(big)], key=lambda r: r[1] - r[3])
print('short against today: median %+d; grows on %d; most:' % (st.median(r[3] - r[1] for r in R), sum(r[3] > r[1] for r in R)), *['\n  %-60.60r %d -> %d' % (r[0], r[1], r[3]) for r in g[:8]])
