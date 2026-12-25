#!/usr/bin/env python3
"""price3.py OUT.json MOVERS.tsv SCRATCH NAME=PCREC .. -- needbyte2's price2.py with the texts of the needed RUN
added: the run absent with its bytes there, early, late, only ahead of the first landmark, near misses of it, and
each of its bytes repeated (the run search's dear case). Every loss is a find-all in instructions; MOVERS as there."""
import os, re, subprocess, sys, threading
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../needbyte2_evidence"))
import price2 as P


def parse(stamp):
    """the bytes of one instance of a RX_REQ_RUN stamp"""
    s = re.sub(r"@\d+", "", stamp).split("/")[0]
    return bytes(int(a or b, 16) for a, b in re.findall(r"\[(?:\^)?(..)[^\]]*\]|(..)", s))


base, LOC = P.texts, threading.local()     # price2 asks unit(), then texts(), in one thread a pattern


def texts(lm, need, u):
    T = base(lm, need, u)
    run = LOC.run
    if not run: return T
    L, k = bytes([lm]), len(run)
    raw = T["none", 65536]
    clean = raw.replace(run, b" " * k)
    miss = run[:-1] + (b"~" if run[-1:] != b"~" else b"!")
    f = b"a" + L + b" "
    for n in (1024, 16384, 65536):
        rep = lambda x: (x * (n // len(x) + 1))[:n]
        lms = rep(b"a" + L + b" ")
        T["run-absent", n] = (run[::-1] + b" " + lms)[:n] if run[::-1] != run else (run[:1] + b" " + lms)[:n]
        T["run-early", n] = (run + b" " + lms)[:n]
        T["run-late", n] = lms[:n - k - 1] + b" " + run
        T["run-only-ahead", n] = (run + b" " + rep(b"a" + L))[:n]
        T["near", n] = rep(miss + b" ")
        T["near-lm", n] = rep(b"a" + L + b" " + miss + b" ")
        T["near-prose", n] = b"".join(clean[i:i + 60] + b" " + miss + b" " for i in range(0, n, 60))[:n]
        for c in sorted(set(run)):
            B = bytes([c])
            T["byte-rep%d" % run.index(B), n] = (f + B * n)[:n]
            T["byte-paid%d" % run.index(B), n] = (b"b" * (n // 32 + 8) + f + B * n)[:n]
            T["byte-lm%d" % run.index(B), n] = rep(b"a" + L + B * 3)
            T["guard-rep%d" % run.index(B), n] = (b"a" + L + b"a" + L + b"-" + B * n)[:n]
            if u: T["byte-match%d" % run.index(B), n] = rep(f + B * 30 + b" " + u + b" ")
    return T


def main():
    ref = sys.argv[4].split("=", 1)[1].split(",")[0]
    orig = P.unit

    def unit(p, u8, rng):
        r = subprocess.run([ref, "-p", "rx", "--features", "all", "-e", "utf8" if u8 else "byte", "-o", "-", "--pattern", p],
                           capture_output=True).stdout
        m = re.search(rb'RX_REQ_RUN "(.*?)"', r)[1].decode()
        LOC.run = None if m == "none" else parse(m)
        return orig(p, u8, rng)
    P.unit, P.texts = unit, texts
    P.main()


if __name__ == "__main__":
    main()
