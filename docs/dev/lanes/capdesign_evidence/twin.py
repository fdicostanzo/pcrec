"""lane capdesign: is the trial's artifact the group-free artifact of the same pattern plus the group lines? For every admitted
pattern, TRIAL's .c against BASE --no-captures' .c with the group writes, the stamps/info that name slots and comments removed."""
import csv, os, re, subprocess, sys, difflib
from multiprocessing import Pool
csv.field_size_limit(1 << 24)
def gen(exe, r, x):
    a = [exe, "--features", "all", "-p", "rx"] + (["-i"] if "i" in r["flags"] else []) + (["--ucp"] if "u" in r["flags"] else []) + (["-e", "utf8"] if r["enc"] == "utf8" else [])
    o = subprocess.run(a + x + ["--pattern", r["pattern_esc"].encode("latin-1").decode("unicode_escape").encode("latin-1")], capture_output=True).stdout.decode("latin-1")
    o = re.sub(r"\n *if \(capture_spans\) \{\n(?: *capture_spans\[\d+\]\[[01]\] = [^\n]*\n)+ *\}", "", o)
    o = re.sub(r"\n *capture_spans_out\[[1-9]\d*\]\[[01]\] = [^\n]*", "", o)
    o = re.sub(r"\n *for \(int rx_g = 1;.*?\n *\}(?=\n)", "", o, flags=re.S)
    i = o.find("rx__search("); return o
def one(r):
    t, b = gen(os.environ["TRIAL"], r, []), gen(os.environ["BASE"], r, ["--no-captures"])
    d = [l for l in difflib.unified_diff(b.split("\n"), t.split("\n"), n=0, lineterm="") if l[0] in "+-" and l[:3] not in ("+++", "---")]
    d = [l for l in d if not re.search(r"NCAPS|ncaps|no-captures|groups|entries|Generated|\.flags|flags|nnames|ngroups", l)]
    return len(d), r["pattern_esc"], d[:4]
if __name__ == "__main__":
    R = [r for r in csv.DictReader(open(sys.argv[1]), delimiter="\t", quoting=csv.QUOTE_NONE) if r["engine"] == "vm" and r["why"].startswith("capture group") and r["trial_engine"] == "dfa"]
    with Pool(3) as p: O = p.map(one, R)
    print("admitted %d; program equal to the group-free artifact %d" % (len(O), sum(o[0] == 0 for o in O)))
    for o in O:
        if o[0]: print(o[0], o[1][:70], [x[:110] for x in o[2]])
