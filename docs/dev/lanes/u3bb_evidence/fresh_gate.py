"""B-5 gate: on every PRIMED lever corpus artifact (census C-1's lev_kind == primed),
the build's s0_fresh (PCREC_DFA_BUILD_TRACE, site=search) equals product_check's
independent letter (S0FRESH line, one-pattern mode), and the census's emitted-table
reading (fresh_fact2/3, lev_s0fresh) where it has one. Also F-4's four fact-FAILS
rows: FALSE on both. Usage: fresh_gate.py TREE PRODUCT_CHECK CENSUS OUT"""
import os, re, resource, subprocess, sys
tree, pc, census, out = sys.argv[1:5]
harn = os.path.join(tree, 'build/pcrec-harness')
rows = []
with open(census) as f:
    hdr = f.readline().rstrip('\n').split('\t')
    for line in f:
        c = dict(zip(hdr, line.rstrip('\n').split('\t')))
        if c.get('lev_kind') == 'primed':
            rows.append((bytes.fromhex(c['pattern_hex']),
                         {'HOLDS': '1', 'FAILS': '0'}.get(c.get('lev_s0fresh', '-'), '-')))
F4 = [b'(?<!bc)XYZ(?:bcXYZ)*d', b'(?<!-x)XY(?:-xXY)*!', b'(?<=zq)(?<!bzq)X(?:bzqX)*c',
      b'(?<=YZQW)(?<!bYZQW)(?:bYZQW)*[^b]']
for p in F4: rows.append((p, 'F4'))
env = dict(os.environ, PCREC_DFA_BUILD_TRACE='1')
bad = 0; n = 0; tally = {}
with open(out, 'w') as o:
    for pat, cen in rows:
        r = subprocess.run([harn, '--harness=product', '--features', 'all', '-p', 'rx', '-o', '/dev/null',
                            '--pattern', pat], env=env, capture_output=True, timeout=120)
        m = re.search(rb'^DFABUILD\tsite=search\t.*\ts0_fresh=([01])', r.stderr, re.M)
        build = m.group(1).decode() if m else '-'
        alpha = bytes(sorted(set(re.sub(rb'[\\()?<=!:*+\[\]{}|^$.]', b'', pat))))[:6] or b'a'
        q = subprocess.run([pc, pat, alpha], capture_output=True, timeout=400,
                           preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (2000000 * 1024,) * 2))
        ms = re.findall(rb'^S0FRESH\t(-?\d)\t(\d)\t', q.stdout, re.M)
        indep = ms[0][0].decode() if ms else '-'
        pcb = ms[0][1].decode() if ms else '-'
        if not ms and re.search(rb'^SKIP: .*libpcre2 does not compile', q.stdout, re.M):
            o.write('SKIP\t%s\t-\t-\t%s\t%s\n' % (build, cen, pat.decode('latin-1')))
            tally[('skip-pcre2', build, cen)] = tally.get(('skip-pcre2', build, cen), 0) + 1
            continue
        ok = build in '01' and build == indep == pcb
        if cen == 'F4': ok = ok and build == '0'
        elif cen in ('0', '1'): ok = ok and cen == build
        n += 1; bad += not ok
        key = (build, indep, cen if cen in ('0', '1', 'F4') else 'unread')
        tally[key] = tally.get(key, 0) + 1
        o.write('%s\t%s\t%s\t%s\t%s\t%s\n' % ('OK' if ok else 'BAD', build, indep, pcb, cen, pat.decode('latin-1')))
for k, v in sorted(tally.items()):
    print('build=%s indep=%s census=%s: %d' % (k + (v,)))
print('== fresh_gate: %d rows, %d BAD' % (n, bad))
sys.exit(1 if bad else 0)
