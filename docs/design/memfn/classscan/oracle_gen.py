"""classscan oracle-case generator (NON-BINDING study; docs/design/memfn/classscan.md §Correctness).

usage: python3 -I oracle_gen.py OUT.bin [SEED]

Writes binary cases for oracle_test.c. The EXPECTED answer of every case comes from
python3 `re` alone: re.compile(rb'CLASS{K}').search(buf, pos) -> the match start, or
n when there is none. The C side's class bitmap is built from CLASS_MEMBERS below, a
separate statement of the class, so the oracle does not share the version's table.

Record: u8 class id, u32 K, u32 n, u32 pos, u32 expected, then n bytes.
"""
import random
import re
import struct
import sys

# id: (re class text, member predicate for generating inputs)
CLASSES = [
    (rb'\d', lambda b: 48 <= b <= 57),
    (rb'[0-9a-f]', lambda b: 48 <= b <= 57 or 97 <= b <= 102),
    (rb'\w', lambda b: 48 <= b <= 57 or 65 <= b <= 90 or 97 <= b <= 122 or b == 95),
    (rb'[\x80]', lambda b: b == 0x80),                 # 1 member (a high byte)
    (rb'[^\x00]', lambda b: b != 0),                    # 255 members
    (rb'[^\x00-\xff]', lambda b: False),                # empty
]
KS = list(range(1, 71)) + [100, 128, 256, 1000]   # 128: the class_jump d128 cell (L0JOB-2)


def members(pred):
    return [b for b in range(256) if pred(b)]


def gen_inputs(rng, K, mem, non):
    """Yield (name, bytes) inputs for one (class, K)."""
    def m():
        return rng.choice(mem) if mem else rng.choice(non)

    def x():
        return rng.choice(non) if non else rng.choice(mem)

    out = []
    big = K >= 256
    sizes = [0, 1, K - 1, K, K + 1, 2 * K, 3 * K + 17] if not big else [K - 1, K, K + 1, 2 * K + 5, 3 * K]
    sizes = [s for s in sizes if s >= 0]
    reps_random = 3 if big else 10
    # random, at three member densities
    for q in (0.5, 0.9, 0.99, 1.0):
        for _ in range(reps_random):
            n = rng.choice(sizes) + rng.randrange(0, 8)
            out.append(('rand%g' % q, bytes(m() if rng.random() < q else x() for _ in range(n))))
    # run-boundary adversarial: runs of length near K, at the ends and in the middle
    for _ in range(reps_random * 2):
        parts = []
        if rng.random() < 0.5:
            parts.append(bytes(m() for _ in range(max(0, K + rng.randrange(-2, 2)))))  # touches start
        for _ in range(rng.randrange(0, 4)):
            parts.append(bytes(x() for _ in range(rng.randrange(1, 4))))
            parts.append(bytes(m() for _ in range(max(0, K + rng.randrange(-3, 2)))))
        parts.append(bytes(x() for _ in range(rng.randrange(0, 3))))
        if rng.random() < 0.5:
            parts.append(bytes(m() for _ in range(max(0, K + rng.randrange(-2, 2)))))  # touches end
        out.append(('runs', b''.join(parts)))
    # near-miss: runs of K-1 separated by one non-member; sometimes one K run planted
    for _ in range(reps_random):
        parts = []
        for _ in range(rng.randrange(1, 5)):
            parts.append(bytes(m() for _ in range(K - 1)))
            parts.append(bytes([x()]))
        buf = bytearray(b''.join(parts))
        if rng.random() < 0.5 and len(buf) > 0:
            at = rng.randrange(0, len(buf) + 1)
            buf[at:at] = bytes(m() for _ in range(K))
        out.append(('nearmiss', bytes(buf)))
    # a single K run exactly at the end, and exactly at the start
    pad = bytes(x() for _ in range(rng.randrange(0, 40)))
    run = bytes(m() for _ in range(K))
    out.append(('end', pad + run))
    out.append(('start', run + pad))
    out.append(('only', run))
    return out


def positions(rng, buf, K, pred):
    n = len(buf)
    ps = {0, n, min(1, n), max(0, n - K), max(0, n - K + 1), max(0, n - K - 1)}
    # run starts and their neighbours (back-extension must not cross pos)
    starts = [i for i in range(n) if pred(buf[i]) and (i == 0 or not pred(buf[i - 1]))]
    for s in rng.sample(starts, min(4, len(starts))):
        for d in (-1, 0, 1, 2, K // 2):
            if 0 <= s + d <= n:
                ps.add(s + d)
    for _ in range(3):
        ps.add(rng.randrange(0, n + 1))
    return sorted(ps)


def main():
    out = sys.argv[1]
    rng = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
    count = 0
    with open(out, 'wb') as f:
        for cid, (ctext, pred) in enumerate(CLASSES):
            mem = members(pred)
            non = [b for b in range(256) if not pred(b)]
            for K in KS:
                rx = re.compile(ctext + b'{%d}' % K)
                for _, buf in gen_inputs(rng, K, mem, non):
                    for pos in positions(rng, buf, K, pred):
                        mo = rx.search(buf, pos)
                        exp = mo.start() if mo else len(buf)
                        f.write(struct.pack('<BIIII', cid, K, len(buf), pos, exp))
                        f.write(buf)
                        count += 1
    print('cases', count)


if __name__ == '__main__':
    main()
