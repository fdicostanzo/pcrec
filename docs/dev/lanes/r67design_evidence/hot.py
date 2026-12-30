"""r67 prototype (THROWAWAY): the hot loop of a gcc-16 arm64 object, read statically: the smallest range [target, b]
of a BACKWARD conditional branch b that holds a byte load; its instruction count and its other branches.
python3 hot.py OBJ -> 'n_insns n_branches_inside'"""
import re, subprocess, sys
def hot(obj):
    out = subprocess.run(['objdump', '-d', '--no-show-raw-insn', obj], capture_output=True, text=True).stdout
    fn = None; I = []
    for l in out.splitlines():
        m = re.match(r'^[0-9a-f]+ <(.*)>:$', l)
        if m: fn = m[1]; continue
        m = re.match(r'^\s*([0-9a-f]+):\s+(\S+)\s*(.*)$', l)
        if m: I.append((fn, int(m[1], 16), m[2], m[3]))
    best = None
    for k, (fn, a, op, arg) in enumerate(I):
        if not (op.startswith('b.') or op in ('cbz', 'cbnz', 'tbz', 'tbnz')): continue
        t = re.search(r'0x([0-9a-f]+) <', arg)
        if not t: continue
        t = int(t[1], 16)
        if t >= a: continue
        rng = [x for x in I if x[0] == fn and t <= x[1] <= a]
        if not any(x[2].startswith('ldrb') or x[2].startswith('ldurb') for x in rng): continue
        n = len([x for x in rng if x[2] != 'nop'])
        br = sum(1 for x in rng if x[2].startswith(('b', 'cb', 'tb')) and x[2] not in ('bic', 'bfi', 'bfxil', 'bics'))
        if best is None or n < best[0]: best = (n, br, fn)
    return best
if __name__ == '__main__': print(hot(sys.argv[1]))
