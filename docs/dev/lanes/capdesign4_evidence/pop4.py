#!/usr/bin/env python3
"""lane capdesign4: the populations of this lane, one JSON list [tag, enc, flags, pattern(latin1)] on stdout.
census: the 503 resolved captures-only patterns (capdesign_evidence/results/recount.tsv.gz); hand: named witnesses;
gen: made-up end-pinned patterns with fixed groups whose tail can end in two places (seeded).  python3 pop4.py recount.tsv N"""
import csv, json, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../studies/dfacap_spike'))
import population as F
csv.field_size_limit(1 << 24)
out = []
for r in csv.DictReader(open(sys.argv[1]), delimiter="\t", quoting=csv.QUOTE_NONE):
    if r["engine"] == "vm" and r["why"].startswith("capture group") and r["trial_engine"] == "dfa":
        out.append(["census", "utf8" if r["enc"] in ("utf8", "utf-8") else "byte", r["flags"], F.dec(r["pattern_esc"].encode("latin1") if isinstance(r["pattern_esc"], str) else r["pattern_esc"]).decode("latin1")])
HAND = [r"(x)(?:(?:a|ab|b)*(?:\n|\n\n)?)$", r"(\s$){1,3}", r"(x)(?:(?:ab?|b)+(?:\n|\n\n)?)$", r"(x)(?:(?:a+)+c|a+(?:\n|\n\n)?)$",
        r"(a)$", r"(ab)\z", r"(a)(?:b|bc)$", r"(a)[\n]?$", r"(a)(?:\n|\n\n)?$", r"(a)(?:b?|bb)$", r"(a)(?:\n?)$", r"(a|b)(?:c|cd)?\Z", r"(a)(?:\n|\n\n)?(?:)$"]
out += [["hand", "byte", "", p] for p in HAND]
rnd = random.Random(4); seen = {p for _, _, _, p in out}
G = ["(x)", "(a)", "(ab)", "([ab])", "(\\s)", "(x)(a)", "(?i:(x))", "(\\d\\d)", "(?<n>b)", "(é)", "([é-ÿ])"]
V = ["", "(?:a|ab|b)*", "[ab]*", "(?:ab?|b)+", "\\s*", "(?:a|b)*?", ".*", "(?s:.)*", "\\w+", "(?:ab)*", "a*?", "(?:a+)+", "\\s+?", "(?:\\n|a)*"]
T = ["", "(?:\\n|\\n\\n)?", "(?:\\n|\\n\\n)??", "\\n?", "\\n??", "(?:\\n\\n|\\n)?", "\\s?", "\\s{0,2}?", "(?:b|b\\n)", "(?:b\\n|b)", "[\\n]*", "\\R?", "(?:|\\n)", "(?:\\s|\\n\\s)"]
Z = ["$", "$", "$", "\\Z", "\\Z", "\\z", "(?:$|\\z)", "(?m:$)"]
while sum(x[0] == "gen" for x in out) < int(sys.argv[2]):
    g = rnd.choice(G); u = ord(max(g)) > 127 or rnd.random() < .15
    p = rnd.choice(["", "", "", "^", "\\b", "a?", "\\n?"]) + g + rnd.choice(V) + rnd.choice(["", "", "(b)", "(?:c|)"]) + rnd.choice(T) + rnd.choice(Z)
    if rnd.random() < .12: p = "(%s){1,3}" % (rnd.choice(["\\s$", "\\n$", "[\\nb]$", "\\n\\Z", "\\s\\Z"])); u = rnd.random() < .5
    if rnd.random() < .06: p = rnd.choice(["(?:%s)+", "(?:%s){1,2}", "(?>%s)"]) % p
    if (p, u) in seen: continue
    seen.add((p, u)); out.append(["gen", "utf8" if u else "byte", "", p.encode("utf8").decode("latin1")])
json.dump(out, sys.stdout)
