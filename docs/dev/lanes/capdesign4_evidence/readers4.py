#!/usr/bin/env python3
"""lane capdesign4: the reader census behind section 4.2's table and the rule of the search-to-match edge, by grep over src/ with
comments blanked: (1) calls of cand_finish_of / dfa_writes_entries by function; (2) functions that read `chosen`; (3) every
place that writes an entry's NAME (the accessors pcrec_entry_call_name/_text), with the entry named.  python3 readers4.py SRCDIR"""
import collections, glob, re, sys
def blank(s):
    return re.sub(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\\n])*"', lambda m: re.sub(r"[^\n]", " ", m[0]), s, flags=re.S)
R = collections.OrderedDict((k, collections.defaultdict(list)) for k in ("cand_finish_of", "dfa_writes_entries", "chosen", "entry-name"))
for f in sorted(glob.glob(sys.argv[1] + "/**/*.[ch]", recursive=True)):
    fn = "?"
    for i, l in enumerate(blank(open(f, encoding="latin1").read()).split("\n"), 1):
        m = re.match(r"^[A-Za-z_][^;=]*?\b(\w+)\s*\((?!\()", l)
        if m and not l.rstrip().endswith(";"): fn = m[1]
        w = "%s %s" % (f.split("/")[-1], fn)
        for k, p in (("cand_finish_of", r"\bcand_finish_of\("), ("dfa_writes_entries", r"\bdfa_writes_entries\(")):
            if re.search(p, l) and fn != k and not re.match(r"^static", l): R[k][w] += [i] * len(re.findall(p, l))
        if re.search(r"(\.|->)chosen\b", l): R["chosen"][w].append(i)
        m = re.search(r"pcrec_entry_call_(?:name|text)\((.*)\);?", l)
        if m and not re.match(r"^\w", l): R["entry-name"][w + " -> " + m[1].split(",")[-1].strip(" );")].append(i)
for k, d in R.items():
    print("== %s: %d sites in %d functions" % (k, sum(map(len, d.values())), len({x.split(" -> ")[0] for x in d})))
    for w, n in d.items(): print("  ", w, *n)
