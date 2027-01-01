# dev (scratch): the lint's WL plants, as built and with each admission clause deleted (mutation), at each vector target
import os, sys, subprocess, re, types
W = sys.argv[1]; S = sys.argv[2]
sys.path.insert(0, W + '/tests/memfn'); sys.path.insert(0, W + '/scripts')
SRC = open(W + '/tests/memfn/simd_floor_check.py').read()
MUTS = {'none': None,
        '(1) copy': ("        if name not in elses or d != elses[name]:\n", "        if name not in elses:\n"),
        '(2) place': ("        if not tcut[:at1].endswith(block):\n", "        if False:\n"),
        '(3) walk': ("        if name[:-2] + 'WV' not in walks:\n", "        if False:\n")}
P = W + '/build/pcrec'
def emit(flag, pat):
    subprocess.run([P, '-p', 'rx', '--features', 'all', '--warn-emit-bytes=1', flag, '-o', S + '/dev/a.c', '--pattern', pat], capture_output=True)
    return open(S + '/dev/a.c', encoding='utf-8', errors='surrogateescape').read()
pat = r'\d{8}'
for mk, mu in MUTS.items():
    src = SRC if mu is None else SRC.replace(*mu)
    assert mu is None or src != SRC, mk
    sf = types.ModuleType('sfm'); sf.__file__ = W + '/tests/memfn/simd_floor_check.py'
    exec(compile(src, sf.__file__, 'exec'), sf.__dict__)
    levels, alltargets = sf.read_table(S + '/dev/simd_levels')
    sf.set_stamps(levels); sf.WV_INSN = sf.wv_row_insn()
    targets = [t for t in alltargets if t['family'] != '-' and sf.admitted(t, levels)]
    toff0 = emit('-fno-memfn-simd', pat)
    for t in targets:
        raw = emit('-fmemfn-simd=' + t['name'], pat)
        ton = sf.moved_headers_aside(raw, toff0, t); aside = len(raw.encode('utf-8','surrogateescape')) - len(ton.encode('utf-8','surrogateescape'))
        toff = sf.moved_out(toff0, raw, t); adm = sf.admitted(t, levels)
        res = []
        for name, leg, plant in sf.WL_PLANTS:
            a, b = plant(toff, ton)
            if (a, b) == (toff, ton): res.append('NA'); continue
            _, _, why = sf.text_legs(a, b, t, adm, aside)
            own = [w for w in why if leg in w and (not leg.startswith("'") or w.startswith("guard lint: '#define ") and '_WL(' in w)]
            res.append('red' if own else 'NOT')
        _, _, why = sf.text_legs(toff, ton, t, adm, aside)
        print('%-9s %-10s built=%s  %s' % (mk, t['name'], 'green' if not why else 'RED', ' '.join(res)))
