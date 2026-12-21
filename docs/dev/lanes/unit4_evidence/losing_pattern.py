#!/usr/bin/env python3
"""Why key 0f5cf166da (`(?<=é)x`, -e utf8) lost unit 4's verdict: counters and instructions:u for both arms.

usage: losing_pattern.py TREE OUTDIR      (TREE built; instructions:u only, never cycles)

Arms are timing.py's (A = --memfn=no-pres-ctx, B = default). Subjects: the four census subjects the timing used
(same generator, same seed) and three reverse-case ones where `é` is common. Each arm is run twice: once as built
for instructions:u (with the one-byte-subject baseline), once from a copy of rx.c with counters inserted:
  hits   landmark (`x`) occurrences the entry's pre-check stopped at
  jumps  calls of the engine's own scan for the byte 0xC3 (the first byte of `é`)
  skipped  bytes that scan passed over     steps  bytes the engine stepped through one at a time"""
import os, random, subprocess, sys, importlib.util

TREE, OUT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = ['timing.py', '--v1-selftest']
spec = importlib.util.spec_from_file_location('timing', HERE + '/timing.py')
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
t.TREE, t.P, t.EV = TREE, TREE + '/build/pcrec', TREE + '/docs/dev/lanes/flipcen_evidence'
PAT, KEY = '(?<=é)x', '0f5cf166da'


def put(src, old, new):
    assert src.count(old) == 1, (old, src.count(old))
    return src.replace(old, new)


def counted(d):
    c = open(d + '/rx.c', encoding='utf-8').read()
    c = put(c, '#define rx_VALID_LB', '#include <stdio.h>\nstatic unsigned long C_hits, C_jumps, C_skip, C_steps;\n'
            '__attribute__((destructor)) static void C_dump(void)\n'
            '{ fprintf(stderr, "%lu %lu %lu %lu\\n", C_hits, C_jumps, C_skip, C_steps); }\n#define rx_VALID_LB')
    found = 'rx_mf1_c = (size_t)((const unsigned char *)rx_mf1_q - (const unsigned char *)subject);'
    if found in c:                                  # arm B: the filter loop visits each hit
        c = put(c, found, found + ' C_hits++;')
    else:                                           # arm A: one memchr per call
        c = put(c, 'if (handoff_position >= subject_length) return 0;',
                'if (handoff_position >= subject_length) return 0; C_hits++;')
    c = put(c, 'if (!q) return 0;\n            scan_position = (size_t)((const unsigned char *)q - subject);',
            'C_jumps++; C_skip += (q ? (size_t)((const unsigned char *)q - subject) : subject_length) - scan_position;\n'
            '            if (!q) return 0;\n            scan_position = (size_t)((const unsigned char *)q - subject);')
    c = put(c, 'forward_state = rx_forward_step(', 'C_steps++; forward_state = rx_forward_step(')
    open(d + '/counted.c', 'w', encoding='utf-8').write(c)
    subprocess.run(['gcc', '-O2', '-w', '-std=gnu11', '-I' + TREE + '/lib', '-I' + d, '-o', d + '/counted.exe',
                    d + '/counted.c', d + '/drv.c'], check=True)
    return d + '/counted.exe'


def reverse_subjects(d):
    rnd, n = random.Random(KEY), 100000
    out = {}
    for name, toks, weights in (
            ('e-common x-rare, no match', ['é', ' ', ' x'], [128, 127, 1]),
            ('e-common x-rare, all match', ['é', ' ', 'éx'], [128, 127, 1]),
            ('e-common x-common, no match', ['é ', 'x '], [1, 1])):
        fn = f'{d}/{name.replace(" ", "_").replace(",", "")}.subj'
        open(fn, 'wb').write(''.join(rnd.choices(toks, weights, k=n)).encode())
        out[name] = fn
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    arm = {}
    for name, flags in t.ARMS.items():
        exe = t.compile_arm(t.P, PAT, 'utf8', flags, f'{OUT}/{name}', False)[0]
        arm[name] = (exe, counted(f'{OUT}/{name}'))
    subs = dict(t.subjects(PAT, KEY, OUT))
    subs.update(reverse_subjects(OUT))
    empty = OUT + '/empty.subj'
    open(empty, 'wb').write(b'\n')
    base = {a: t.perf(arm[a][0], empty, 'instructions:u', 1)[0] for a in arm}
    print('subject\tarm\tmatches\thits\tjumps\tskipped\tsteps\tinstructions\tnet_of_baseline')
    for sn, fn in subs.items():
        got = {}
        for a, (exe, cexe) in arm.items():
            ins, o = t.perf(exe, fn, 'instructions:u', 1)
            r = subprocess.run([cexe, fn, '1'], capture_output=True, text=True, timeout=60)
            assert r.stdout.strip() == o, (sn, a, r.stdout, o)
            got[a] = (ins, o)
            print('\t'.join([sn, a, o.split()[0], *r.stderr.split(), str(ins), str(ins - base[a])]))
        assert got['A'][1] == got['B'][1], ('answers differ', sn)
        print(f'{sn}\tB/A\traw {got["B"][0] / got["A"][0]:.3f}\tnet {(got["B"][0] - base["B"]) / (got["A"][0] - base["A"]):.3f}')


main()
