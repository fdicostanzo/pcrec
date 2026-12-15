#!/usr/bin/env python3
"""spanspike: Mac vs Linux (architecture differences).

usage: compare.py CELLS_A.tsv CELLS_B.tsv          per (cell, subject, arm): each box's ratio to its own
                                                   today's arm T, and B's ratio over A's (the arch delta)
       compare.py --xover XOVER_A.tsv XOVER_B.tsv  per (set, law, arm): each box's crossover run length (the
                                                   smallest L from which the arm stays cheaper per run than
                                                   the table step Tt) and the ns/run at L = 4, 16, 256
Subjects are matched by name; a `:bench` row has no Mac twin (the bench files are not on the Mac) and is
printed against its `:syn` twin's Mac row, marked `~`."""
import csv, sys


def rows(p):
    return list(csv.DictReader(open(p), delimiter="\t"))


def cells(a, b):
    A, B = rows(a), rows(b)
    ma = A[0]["machine"] if A else "A"
    mb = B[0]["machine"] if B else "B"
    idx = {(r["cell"], r["subject"], r["arm"]): r for r in A}
    print("%-5s %-24s %-4s %9s %9s %9s %9s %8s  %s" % ("cell", "subject", "arm", ma + "/T", mb + "/T",
          ma + " ns/B", mb + " ns/B", mb + "÷" + ma, "forms"))
    for r in B:
        k = (r["cell"], r["subject"], r["arm"])
        twin = idx.get(k)
        mark = ""
        if not twin and r["subject"].endswith(":bench"):
            twin = idx.get((r["cell"], r["subject"].replace(":bench", ":syn"), r["arm"]))
            mark = "~"
        ra = twin["ratio_vs_T"] if twin and twin["answer"] == "ok" else "-"
        rb = r["ratio_vs_T"] if r["answer"] == "ok" else "-"
        na = twin["ns_per_B"] if twin else "-"
        d = "%.2f" % (float(rb) / float(ra)) if ra not in ("-", "") and rb not in ("-", "") else "-"
        print("%-5s %-24s %-4s %9s %9s %9s %9s %8s  %s" % (r["cell"], r["subject"], r["arm"], mark + ra, rb, na,
              r["ns_per_B"], d, r["forms"][:60]))


def xover(a, b):
    out = {}
    for tag, p in (("A", a), ("B", b)):
        for r in rows(p):
            out.setdefault((r["set"], r["law"], r["arm"]), {}).setdefault(tag, {})[int(r["L"])] = float(r["ns_per_run"])
    print("%-4s %-4s %-4s %8s %8s   %s" % ("set", "law", "arm", "xover_A", "xover_B", "ns/run A|B at L=4, 16, 256"))
    for (s, law, arm), d in sorted(out.items()):
        if arm == "Tt":
            continue
        base = out.get((s, law, "Tt"), {})
        res = []
        for tag in ("A", "B"):
            m, t = d.get(tag, {}), base.get(tag, {})
            Ls = sorted(set(m) & set(t))
            x = "never"
            for i, L in enumerate(Ls):
                if all(m[L2] < t[L2] for L2 in Ls[i:]):
                    x = str(L)
                    break
            res.append(x)
        pts = " ".join("%s|%s" % ("%.1f" % d.get("A", {}).get(L, float("nan")), "%.1f" % d.get("B", {}).get(L, float("nan")))
                       for L in (4, 16, 256))
        print("%-4s %-4s %-4s %8s %8s   %s" % (s, law, arm, res[0], res[1], pts))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--xover":
        xover(a[1], a[2])
    elif len(a) == 2:
        cells(a[0], a[1])
    else:
        raise SystemExit(__doc__)
