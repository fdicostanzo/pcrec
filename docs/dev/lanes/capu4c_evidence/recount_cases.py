"""lane capu4c: the admitted patterns of capdesign's recount (engine VM today only for a capture group, DFA without it, every
offset resolved) as `fixed_check.py --from` lines, with fixcap_fact.py's subjects. recount_cases.py recount.tsv.gz OUT
SPIKE_DIR as fixcap_fact.py wants it."""
import csv, gzip, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../design/dfa_engine/dfa_captures"))
import census, fixcap_fact
csv.field_size_limit(1 << 24)
n = nsub = 0
with open(sys.argv[2], "w") as out:
    for r in csv.DictReader(gzip.open(sys.argv[1], "rt"), delimiter="\t", quoting=csv.QUOTE_NONE):
        if not (r["engine"] == "vm" and r["why"].startswith("capture group") and r["trial_engine"] == "dfa"): continue
        pat = census.dec(r["pattern_esc"].encode())
        utf8 = r["enc"].startswith("utf")
        subs = fixcap_fact.subjects(pat, r["flags"].replace("u", ""), utf8, random.Random(n))
        opts = ("u" if utf8 else "") + ("i" if "i" in r["flags"] else "") + ("p" if "u" in r["flags"] else "")
        out.write("%s\t%s\t%s\n" % (opts or "-", pat.hex(), ",".join(s.hex() for s in subs)))
        n += 1; nsub += len(subs)
print(n, "patterns,", nsub, "subjects")
