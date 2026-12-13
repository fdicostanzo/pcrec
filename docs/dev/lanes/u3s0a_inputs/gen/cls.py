import ast, csv, re, sys, collections
D = "/home/pcrec/projects/pcrec/worktrees/u3s0aprep/docs/design/dfa_engine/dfa_captures/classify.py"
src = open(D).read()
tree = ast.parse(src)
keep = [n for n in tree.body if isinstance(n, (ast.FunctionDef,)) and n.name in ("cls", "lookonly")]
keep += [n for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "OTHER"]
ns = {"re": re}
exec(compile(ast.Module(body=keep, type_ignores=[]), D, "exec"), ns)
cls, lookonly = ns["cls"], ns["lookonly"]
rows = list(csv.DictReader(open(sys.argv[1]), delimiter="\t"))
out = open(sys.argv[2], "w")
out.write("\t".join("src name enc flags ncaps engine why prefilter engine_nc why_nc textscan pattern_esc group class".split()) + "\n")
cnt = collections.Counter()
for r in rows:
    if r["engine"] != "vm":
        grp, c = r["engine"], ""
    elif r["why"].startswith("capture group"):
        grp = "capture-forced"
        if r["engine_nc"] == "dfa": c = "captures only -> dfa"
        else:
            c = cls(r["why_nc"])
            if c == "lookaround":
                if lookonly(r): c = "captures + lookaround only" + (" (capture inside look)" if "capinlook" in r["textscan"] else "")
                else: c = "captures + lookaround + other"
            else: c = "captures + " + c
    else:
        grp = "capture-free VM"
        c = cls(r["why"])
        if c == "lookaround" and not lookonly(r): c = "lookaround + other"
        elif c == "lookaround": c = "lookaround only"
    cnt[(r["src"].split(":")[0], grp, c)] += 1
    out.write("\t".join(r[k].replace("\t", " ") for k in "src name enc flags ncaps engine why prefilter engine_nc why_nc textscan pattern_esc".split()) + "\t%s\t%s\n" % (grp, c))
for k, v in sorted(cnt.items()): print(v, *k, sep="\t")
