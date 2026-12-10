#!/usr/bin/env python3
"""lbstudy: compile one pattern under default and lever; print one TSV row per mode.
usage: measure.py OUTDIR < patterns (one per line, raw)  -> TSV on stdout
Modes: def = build/pcrec --features all; lev = build/pcrec-harness --harness=product --features all.
Extra args after OUTDIR are passed to both compilers (e.g. -e utf8, -i)."""
import os, re, subprocess, sys, hashlib
from concurrent.futures import ThreadPoolExecutor

R = "/home/pcrec/projects/pcrec"
OUT = sys.argv[1]
EXTRA = sys.argv[2:]
MODES = {
    "def": [R + "/build/pcrec"],
    "lev": [R + "/build/pcrec-harness", "--harness=product"],
}
SZ = {"unsigned char": 1, "signed char": 1, "char": 1, "unsigned short": 2, "short": 2,
      "uint16_t": 2, "int16_t": 2, "unsigned": 4, "int": 4, "uint32_t": 4, "int32_t": 4,
      "unsigned int": 4, "uint64_t": 8}
ARR = re.compile(r"static const ([a-z_0-9 ]+?) (rx_[a-z_0-9]+)\[(\d+)\]\s*=\s*\{")
STAMP = re.compile(r'#define (RX_[A-Z_0-9]+) "?([^"\n]*)"?')
FAMS = ["forward", "reverse", "anchored", "retry", "prime"]


def classes(src, name):
    m = re.search(r"%s\[256\]\s*=\s*\{([^}]*)\}" % re.escape(name), src)
    if not m:
        return 0
    vals = [int(x, 0) for x in re.findall(r"-?\w+", m.group(1)) if re.match(r"-?\d", x)]
    return max(vals) + 1 if vals else 0


def one(pat, mode):
    h = hashlib.sha1((mode + "\0" + pat + "\0" + " ".join(EXTRA)).encode()).hexdigest()[:12]
    out = os.path.join(OUT, h + "." + mode + ".c")
    cmd = ["nice", "-n", "19", "timeout", "120"] + MODES[mode] + ["--features", "all", "-p", "rx"] + EXTRA + ["-o", out, "--pattern", pat]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        msg = (p.stderr.strip().splitlines() or ["?"])[-1][:120]
        return [mode, "rc=%d" % p.returncode, msg] + [""] * 14
    src = open(out).read()
    st = dict(STAMP.findall(src))
    fam = {f: 0 for f in FAMS}
    ent = {}
    for ty, name, n in ARR.findall(src):
        n = int(n)
        for f in FAMS:
            if name.startswith("rx_" + f + "_"):
                fam[f] += n * SZ.get(ty.strip(), 4)
        ent[name] = n
    fc = classes(src, "rx_forward_byte_class")
    rc = classes(src, "rx_reverse_byte_class")
    fn = ent.get("rx_forward_next_state", 0)
    rn = ent.get("rx_reverse_next_state", 0)
    primed = "primed" if ("primed_seed_state" in src or "rx_prime_fwd" in src) else "-"
    row = [mode, st.get("RX_ENGINE", "?"), st.get("RX_ENGINE_SEL", "?"), st.get("RX_DFA_SCAN", "?"), st.get("RX_DFA_START", "?"),
           st.get("RX_DFA_PREFILTER", "?"), st.get("RX_REQ_BYTE", "?")[:20], st.get("RX_REQ_RUN", "?")[:24], primed,
           str(fn // fc if fc else 0), str(fn), str(rn // rc if rc else 0), str(rn),
           str(fam["forward"]), str(fam["reverse"]), str(fam["anchored"]+fam["retry"]+fam["prime"]), str(os.path.getsize(out))]
    os.unlink(out)
    h2 = out[:-2] + ".h"
    if os.path.exists(h2):
        os.unlink(h2)
    return row


HDR = ["pattern", "mode", "engine", "sel", "scan", "start", "prefilter", "req_byte", "req_run", "primed",
       "fwd_states", "fwd_entries", "rev_states", "rev_entries", "fwd_bytes", "rev_bytes", "other_tbl_bytes", "c_bytes"]


def job(pat):
    return [[pat] + one(pat, m) for m in MODES]


def main():
    pats = [l.rstrip("\n") for l in sys.stdin if l.strip()]
    print("\t".join(HDR))
    with ThreadPoolExecutor(int(os.environ.get("J", "3"))) as ex:
        for rows in ex.map(job, pats):
            for r in rows:
                print("\t".join(r), flush=True)


if __name__ == "__main__":
    main()
