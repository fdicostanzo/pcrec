#!/usr/bin/env python3
"""mksubj.py OUTDIR SAMPLE_HEX DECOY_HEX FILLER_CHARS: four 1 MB subjects (absent, rare, common, decoy).
absent: seeded random FILLER_CHARS; rare: absent + SAMPLE every 65536 bytes; common: SAMPLE every 64 bytes;
decoy: DECOY (a near miss: the old scan byte, no full run) every 16 bytes."""
import sys, random, os
out, sample, decoy, fill = sys.argv[1], bytes.fromhex(sys.argv[2]), bytes.fromhex(sys.argv[3]), sys.argv[4].encode()
N = 1 << 20
rnd = random.Random(140)
base = bytearray(rnd.choice(fill) for _ in range(N))
def put(every, what):
    b = bytearray(base)
    for i in range(0, N - len(what), every):
        b[i:i + len(what)] = what
    return bytes(b)
os.makedirs(out, exist_ok=True)
for name, data in (("absent", bytes(base)), ("rare", put(65536, sample)), ("common", put(64, sample)), ("decoy", put(16, decoy))):
    open(os.path.join(out, name), "wb").write(data)
