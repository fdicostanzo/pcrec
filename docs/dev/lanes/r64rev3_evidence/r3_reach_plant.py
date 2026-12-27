"""r64rev3: writes the REACH plant for g2_gen_render.sh (walk_vector.md rev 3
§9.1, r395 R3): one emitted-text byte (a trailing space) in each of vany's
level loop, vrun's block loop and mfind's entry test. The parent-against-plant
render diff must name files of all three members.
Usage: python3 -I r3_reach_plant.py TREE OUT.patch"""
import os, subprocess, sys, tempfile
tree, outp = sys.argv[1], sys.argv[2]
tmp = tempfile.mkdtemp(prefix='r3.')
subs = {
    'vany.c': [('"    size_t i = pos;\\n"', '"    size_t i = pos; \\n"')],
    'vrun.c': [('kit_out(o, "        i += %u;\\n"', 'kit_out(o, "        i += %u; \\n"'),
               ('"    if (pos + %d >= n) return n;\\n"', '"    if (pos + %d >= n) return n; \\n"')],
}
for side in 'ab':
    os.makedirs(os.path.join(tmp, side, 'memfn', 'src'))
    for f, pairs in subs.items():
        t = open(os.path.join(tree, 'memfn', 'src', f)).read()
        if side == 'b':
            for old, new in pairs:
                assert t.count(old) == 1, (f, old, t.count(old))
                t = t.replace(old, new)
        open(os.path.join(tmp, side, 'memfn', 'src', f), 'w').write(t)
r = subprocess.run(['diff', '-ru', 'a', 'b'], cwd=tmp, capture_output=True, text=True)
open(outp, 'w').write(r.stdout)
print('patch lines', r.stdout.count('\n'))
