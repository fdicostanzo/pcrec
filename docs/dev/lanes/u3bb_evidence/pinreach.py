"""pinned-reach: find a PRIMED, s0-fresh lever artifact whose NEXT is run-pinned[-bounded].
Arms per pattern: the lever (as built) and the lever with -fno-req-handoff (the handoff row removed,
to see what the row below it would be). Population: census primed rows, plus every default
run-pinned* pattern with two-byte lookbehind prefixes. Usage: pinreach.py HARNESS CENSUS OUT"""
import os, re, subprocess, sys
harn, census, out = sys.argv[1:4]
pats = []
with open(census) as f:
    hdr = f.readline().rstrip('\n').split('\t')
    for line in f:
        c = dict(zip(hdr, line.rstrip('\n').split('\t')))
        p = bytes.fromhex(c['pattern_hex'])
        if c.get('lev_kind') == 'primed':
            pats.append(p)
        if c.get('dflt_DFA_PREFILTER', '').startswith('run-pinned') or c.get('lev_DFA_PREFILTER', '').startswith('run-pinned'):
            for pre in (b'(?<!xy)', b'(?<=xy)', b'(?<!\\d\\d)', b'(?<![a-z]x)'):
                pats.append(pre + p)
            pats.append(p)
env = dict(os.environ, PCREC_DFA_BUILD_TRACE='1')
def stamps(p, extra):
    r = subprocess.run([harn, '--harness=product', *extra, '--features', 'all', '-p', 'rx', '-o', '/dev/stdout',
                        '--pattern', p], env=env, capture_output=True, timeout=60)
    o = r.stdout
    g = lambda k: (re.search(rb'RX_' + k + rb' "([^"]*)"', o) or [None, b'-'])[1].decode('latin-1')
    fr = re.search(rb'site=search\t.*\ts0_fresh=([01])', r.stderr)
    return g(b'DFA_PREFILTER'), g(b'REQ_HANDOFF'), b'primed_seed_state' in o, fr.group(1).decode() if fr else '-'
n = 0
with open(out, 'w') as o:
    for p in pats:
        try:
            a = stamps(p, [])
            b = stamps(p, ['-fno-req-handoff'])
        except subprocess.TimeoutExpired:
            continue
        n += 1
        o.write('%s\t%s\t%s\t%d\t%s\t%s\t%s\n' % (p.decode('latin-1'), a[0], a[1], a[2], a[3], b[0], b[1]))
print('== pinreach: %d patterns' % n)
