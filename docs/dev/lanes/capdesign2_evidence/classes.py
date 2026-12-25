#!/usr/bin/env python3
"""lane capdesign2: per resolved pattern, the stamps of today's artifact and the split's, and whether the text of the
match-here functions (everything from <p>_match_anchored to <p>_report_captures, and the two _run bodies) is the same.
  TRIAL= python3 classes.py recount.tsv > classes.tsv"""
import csv, os, re, subprocess, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "../../../..")
sys.path[:0] = [os.path.join(ROOT, "docs/design/dfa_engine/dfa_captures"), os.path.join(ROOT, "studies/dfacap_spike")]
os.environ.setdefault("SPIKE_DIR", os.path.join(ROOT, "studies/dfacap_spike"))
import fixcap_fact as F
csv.field_size_limit(1 << 24)
K = ["ENGINE", "ENGINE_WHY", "VM_PREFILTER", "DFA_SCAN", "DFA_START", "DFA_PREFILTER", "RESUME_FRAMES", "TRAIL_FRAMES", "STEP_BUDGET", "WORK_BUDGET", "VM_FRAMELESS", "VM_PROGRAM_BYTES", "VM_ENTRY_SHAPE"]
def fn(t, name):
    m = re.search(r"^static [^\n;]*\b%s\([^;{]*\)\n\{.*?^\}" % name, t, re.S | re.M)
    return m.group(0) if m else None
def one(r):
    out = []; tx = {}
    for mode in ("", "splitb"):
        env = dict(os.environ); env.pop("CAPMODE", None)
        if mode: env["CAPMODE"] = mode
        a = [os.environ["TRIAL"], "--features", "all", "-p", "rx", "-o", "-"] + (["-i"] if "i" in r["flags"] else []) + (["--ucp"] if "u" in r["flags"] else []) + (["-e", "utf8"] if r["enc"].startswith("utf") else [])
        t = subprocess.run(a + ["--pattern", F.dec(r["pattern_esc"])], capture_output=True, env=env).stdout.decode("latin1")
        tx[mode] = t
        out.append([(re.search(r"#define RX_%s (.*)" % k, t) or [0, "-"])[1].strip('"') for k in K])
    f = [(fn(tx[""], n), fn(tx["splitb"], n)) for n in ("rx_match_anchored", "rx_match_run", "rx_match_caps_run", "rx_report_captures", "rx_run_state_init")]
    same = "same" if all(a is not None and a == b for a, b in f) else "missing" if any(a is None for a, _ in f) else "differs"
    return "\t".join([r["enc"], same] + out[0] + out[1] + [r["pattern_esc"]])
R = [r for r in csv.DictReader(open(sys.argv[1]), delimiter="\t", quoting=csv.QUOTE_NONE)
     if r["engine"] == "vm" and r["why"].startswith("capture group") and r["trial_engine"] == "dfa"]
if __name__ == "__main__":
    print("\t".join(["enc", "match_text"] + ["t_" + k for k in K] + ["s_" + k for k in K] + ["pattern_esc"]))
    with Pool(1) as p:
        for l in p.imap(one, R): print(l)
