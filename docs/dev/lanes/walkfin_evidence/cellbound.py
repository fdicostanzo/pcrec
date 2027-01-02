"""walkfin R-1 step 4: the most cells a DFA of main's (786e8782c) can have, derived from its text, not sampled.   cellbound.py MAIN_PCREC
What main wrote for state i of n, with k byte classes (emit_attempt there), at the least:
    the table     `    static const void *const rx_targets_I[K] = { L, L, .. };`      no emitted CODE: it counts for --max-emit-bytes alone
    its text      `rx_sI: __attribute__((unused));`, the test for the end, `goto *rx_targets_I[rx_byte_class[subject[scan_position++]]];`
A label L is `&&rx_sT`, with one digit at the least. What else there is (the start, the functions, writes of an end, a `$`) only adds.
The prefix does not count: the limits measure as if it were `rx`.  So for each k the largest n with both sums under main's limits, 500,000 and 1,000,000, is a bound,
and the cells n * max(k + 24, 36) have a largest value over k = 1..256.   Then the formula is held against main's own texts: no state is shorter than it says."""
import re, subprocess, sys
CODE, SOURCE, EACH, LEAST = 500000, 1000000, 24, 36
code = lambda i: len('rx_s%d: __attribute__((unused));\n        if (scan_position >= subject_length) goto rx_done;\n        goto *rx_targets_%d[rx_byte_class[subject[scan_position++]]];\n' % (i, i))
table = lambda i, k: len('    static const void *const rx_targets_%d[%d] = { ' % (i, k)) + k * len('&&rx_s1') + (k - 1) * len(', ') + len(' };\n')
def most(k, base=0):
    n = c = s = 0
    while True:
        c += code(n); s += code(n) + table(n, k)
        if base + c > CODE or base + s > SOURCE: return n, 'code' if base + c > CODE else 'source'
        n += 1
cells = lambda n, k: n * max(k + EACH, LEAST)
def bound(base):
    R = [(cells(most(k, base)[0], k), k, *most(k, base)) for k in range(1, 257)]; a = max(R); b = max(r for r in R if r[3] == 'code')
    print('with %6d bytes for the rest of the artifact: at most %d cells (%d classes, %d states, by the %s limit); where the code limit binds %d (%d classes, %d states)' % (base, *a, *b[:3]))
def text(exe, p, *o):
    r = subprocess.run([exe, '-p', 'rx', '--features', 'all', '--warn-emit-bytes=1', '--engine=dfa', *o, '-o', '-', '--pattern', p], capture_output=True)
    return r.stdout.decode('latin-1'), r.stderr.decode('latin-1')
def hold(exe, p, *o):
    """are all states of main's text for `p` at least as long as the formula says? and its size"""
    t, e = text(exe, p, *o)
    if not t: return None
    T = {int(m[1]): (int(m[2]), len(m[0]) + 1) for m in re.finditer(r'(?m)^    static const void \*const rx_targets_(\d+)\[(\d+)\] = \{.*$', t)}
    B = {int(m[1]): len(m[0]) for m in re.finditer(r'(?ms)^rx_s(\d+): .*?(?=^rx_(?:s\d+|dead):)', t)}
    k = T[0][0]; n = len(T); short = [i for i in T if T[i][1] < table(i, k) or B[i] < code(i)]
    size = [int(x) for x in re.search(r'(\d+) bytes of emitted C source \((\d+) of code\)', e).groups()]
    return n, k, size, len(short), min(sum(size) * 0 + size[0] - sum(code(i) + table(i, k) for i in T), 10 ** 9), size[1] - sum(code(i) for i in T)
if __name__ == '__main__':
    M = sys.argv[1]
    bound(0); bound(13000)
    import random, string
    A = string.ascii_letters + string.digits
    def longest(make, hi, *o):
        """the longest text of the family `make` that main has as a DFA"""
        lo = 1
        while hi - lo > 1:
            m = (lo + hi) // 2; lo, hi = (m, hi) if hold(M, make(m), *o) else (lo, m)
        return hold(M, make(lo), *o)
    def lit(m, wide=0):
        r = random.Random(m); al = A[:m] if not wide else [r'\x%02x' % b for b in range(1, 1 + m)]
        w = [r.choice(al) for _ in range(6000)]
        return lambda n: r'^(?s:.)*' + ''.join(w[:n])
    F = [('literal of %d letters' % m, lit(m), 6000) for m in (2, 5, 14, 30, 45, 60)] + [('literal of %d byte values' % m, lit(m, 1), 6000) for m in (100, 180, 250)]
    F += [('few classes, many states: digits', lambda n: r'^(?:\d{1,%d}[;,])*' % n, 6000), ('.. a run to a newline', lambda n: r'^(?:.{1,%d}\n)*' % n, 6000), ('.. one class', lambda n: r'(?s)^.{%d}' % n, 6000), ('.. one class, an end anywhere', lambda n: r'(?s)^.{0,%d}' % n, 6000), ('.. two classes', lambda n: r'^a{%d}' % n, 6000)]
    worst = 0
    for name, make, hi in F:
        n, k, size, short, rest, crest = longest(make, hi); worst = max(worst, cells(n, k))
        print('%-36s %5d states %3d classes %7d cells; source %7d code %6d, beside the formula\'s %6d and %6d; states shorter than it says: %d' % (name, n, k, cells(n, k), *size, rest, crest, short), flush=True)
    print('the most cells asked for: %d' % worst)
