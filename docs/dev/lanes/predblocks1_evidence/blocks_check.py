#!/usr/bin/env python3
"""blocks_check.py -- lane predblocks1's checker for blocks.tsv (the building-block decomposition).

Reads blocks.tsv (beside this file) and the three predicate documents' piece tags
(docs/design/predicates/core.md, library.md, parked.md: every heading line carrying a `[tag]`).

Checks (each has one planted bad row below, which must be caught):
  C1 every id unique
  C2 every dependency names an existing block
  C3 the dependency graph is acyclic (each cycle printed as a finding)
  C4 every piece of the three documents is covered by a block or a noblock row
  C5 every piece the TSV names exists in the documents (no stale or misspelt tag)
  C6 category 1 is closed: no category-1 block depends on a category-2 or -3 block
  C7 every block has category 1, 2 or 3, a non-empty status and a builder (`main: why` or `pred: why`);
     a noblock row has none
  C8 the edges the pieces themselves imply are in the graph: every piece's `needs:` line, mapped through
     the piece->block table, gives block pairs (A needs B); each pair whose B is not in A's dependency
     closure is a FINDING unless needs_waivers.tsv (beside this file, the declared allowlist) names it with a
     class and a reason; a waiver naming a pair that is no longer derived is a finding too (r119, process
     change C8)

Then computed (reported, not checked): the phases of category 1 by dependency depth, the FIRST
CANDIDATES (category-1 blocks that depend on nothing and are depended upon), the partial pieces
(pieces whose blocks span more than one category), and each category-1 block's open questions
(the `owner:` and `main:` parts of its status), the builders, and every waived C8 pair with its class.

Run from anywhere: python3 -I docs/dev/lanes/predblocks1_evidence/blocks_check.py [--root REPO]
Exit 0 iff every check passed and every plant was caught; the last line says which.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
COLS = ["kind", "id", "meaning", "pieces", "depends", "category", "reason", "pcrec_benefit", "status", "builder"]
WCOLS = ["block", "target", "class", "reason"]
WCLASSES = {
    "READ": "the needs: line is read order (what must be read first); the piece cites the target to explain or "
            "contrast it, and the block is designed and built without it",
    "SHARED": "the needed piece maps to several blocks; the part this block uses is carried by a block it "
              "already reaches",
    "LATER": "the part of the needing piece that uses the target arrives with the target; until then the build "
             "refuses it with the under-construction error",
    "OPEN": "an open owner question decides it",
    "RULED": "a ruled r119 disposition decides it",
}
DOCS = ["core.md", "library.md", "parked.md"]
TAG_RE = re.compile(r"^#+ .*\[((?:core|lib|parked)(?:/[a-z0-9-]+)*)\]")


def find_root(argv):
    if "--root" in argv:
        return argv[argv.index("--root") + 1]
    return os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))


class Pieces(list):
    """The piece tags in document order; .needs maps a tag to the tags on its `needs:` lines."""
    needs = None


def read_pieces(root):
    pieces = Pieces()
    pieces.needs = {}
    for d in DOCS:
        cur = None
        with open(os.path.join(root, "docs", "design", "predicates", d), encoding="utf-8") as f:
            for line in f:
                m = TAG_RE.match(line)
                if m:
                    cur = m.group(1)
                    pieces.append(cur)
                    pieces.needs.setdefault(cur, [])
                    continue
                if line.startswith("#"):
                    cur = None
                elif cur and line.startswith("needs:"):
                    pieces.needs[cur].extend(line[len("needs:"):].split())
    return pieces


def read_waivers(path):
    out = []
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    if lines[0].split("\t") != WCOLS:
        raise SystemExit("blocks_check: bad waiver header: %r" % lines[0])
    for n, line in enumerate(lines[1:], 2):
        if not line.strip():
            continue
        f = line.split("\t")
        if len(f) != len(WCOLS):
            raise SystemExit("blocks_check: waiver line %d has %d fields" % (n, len(f)))
        w = dict(zip(WCOLS, f))
        w["line"] = n
        out.append(w)
    return out


WAIVERS = []


def read_rows(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    header = lines[0].split("\t")
    if header != COLS:
        raise SystemExit("blocks_check: bad header: %r" % header)
    for n, line in enumerate(lines[1:], 2):
        if not line.strip():
            continue
        f = line.split("\t")
        if len(f) != len(COLS):
            raise SystemExit("blocks_check: line %d has %d fields" % (n, len(f)))
        r = dict(zip(COLS, f))
        r["line"] = n
        rows.append(r)
    return rows


def words(s):
    return [] if s.strip() in ("", "-") else s.split()


def blocks(rows):
    return [r for r in rows if r["kind"] == "block"]


# ---- the checks: each returns a list of finding strings (empty = pass) ----

def c1_unique(rows, pieces):
    seen, out = {}, []
    for r in rows:
        if r["id"] in seen:
            out.append("duplicate id %s (lines %d and %d)" % (r["id"], seen[r["id"]], r["line"]))
        seen.setdefault(r["id"], r["line"])
    return out


def c2_deps_exist(rows, pieces):
    ids = {r["id"] for r in blocks(rows)}
    out = []
    for r in rows:
        for d in words(r["depends"]):
            if d not in ids:
                out.append("%s depends on %s, which is no block" % (r["id"], d))
    return out


def find_cycles(rows):
    g = {r["id"]: [d for d in words(r["depends"])] for r in blocks(rows)}
    color, stack, cycles = {}, [], []

    def visit(v):
        color[v] = 1
        stack.append(v)
        for w in g.get(v, []):
            if w not in g:
                continue
            if color.get(w) == 1:
                cycles.append(stack[stack.index(w):] + [w])
            elif color.get(w) is None:
                visit(w)
        stack.pop()
        color[v] = 2

    for v in sorted(g):
        if color.get(v) is None:
            visit(v)
    return cycles


def c3_acyclic(rows, pieces):
    return ["cycle: " + " -> ".join(c) for c in find_cycles(rows)]


def c4_covered(rows, pieces):
    named = set()
    for r in rows:
        named.update(words(r["pieces"]))
    return ["piece %s is covered by no block and has no noblock row" % p for p in pieces if p not in named]


def c5_pieces_exist(rows, pieces):
    known = set(pieces)
    out = []
    for r in rows:
        for p in words(r["pieces"]):
            if p not in known:
                out.append("%s names piece %s, which no document has" % (r["id"], p))
    return out


def c6_cat1_closed(rows, pieces):
    cat = {r["id"]: r["category"] for r in blocks(rows)}
    out = []
    for r in blocks(rows):
        if r["category"] != "1":
            continue
        for d in words(r["depends"]):
            if cat.get(d) not in (None, "1"):
                out.append("category-1 block %s depends on %s (category %s)" % (r["id"], d, cat[d]))
    return out


def c7_categories(rows, pieces):
    out = []
    for r in rows:
        if r["kind"] == "block":
            if r["category"] not in ("1", "2", "3"):
                out.append("block %s has category %r" % (r["id"], r["category"]))
            if r["status"].strip() in ("", "-"):
                out.append("block %s has no status" % r["id"])
            if not re.match(r"^(main|pred): \S", r["builder"]):
                out.append("block %s has builder %r (want `main: why` or `pred: why`)" % (r["id"], r["builder"]))
        elif r["kind"] == "noblock":
            if r["category"] != "-":
                out.append("noblock row %s has a category" % r["id"])
            if r["builder"] != "-":
                out.append("noblock row %s has a builder" % r["id"])
        else:
            out.append("row %s has kind %r" % (r["id"], r["kind"]))
    return out


def closure(g, v):
    seen, st = set(), list(g.get(v, []))
    while st:
        x = st.pop()
        if x in seen:
            continue
        seen.add(x)
        st.extend(g.get(x, []))
    return seen


def derived_pairs(rows, pieces):
    """{(A, B): [why, ...]} for every block pair a piece's needs: line implies that A's closure lacks."""
    bl = blocks(rows)
    p2b = {}
    for r in bl:
        for p in words(r["pieces"]):
            p2b.setdefault(p, set()).add(r["id"])
    g = {r["id"]: words(r["depends"]) for r in bl}
    out = {}
    for r in bl:
        a = r["id"]
        reach = closure(g, a)
        for p in words(r["pieces"]):
            for q in pieces.needs.get(p, []):
                for b in sorted(p2b.get(q, ())):
                    if b != a and b not in reach:
                        out.setdefault((a, b), []).append("%s needs %s" % (p, q))
    return out


def c8_needs_edges(rows, pieces):
    pairs = derived_pairs(rows, pieces)
    waived = {}
    out = []
    for w in WAIVERS:
        key = (w["block"], w["target"])
        if key in waived:
            out.append("waiver %s -> %s listed twice (line %d)" % (key + (w["line"],)))
        waived[key] = w
        if w["class"] not in WCLASSES or not w["reason"].strip() or w["reason"].strip() == "-":
            out.append("waiver %s -> %s has class %r or no reason (line %d)" % (key + (w["class"], w["line"])))
        if key not in pairs:
            out.append("waiver %s -> %s names a pair the pieces no longer derive (stale; line %d)"
                       % (key + (w["line"],)))
    for (a, b), why in sorted(pairs.items()):
        if (a, b) not in waived:
            out.append("derived pair %s -> %s is not in the graph (%s): add the edge or a waiver"
                       % (a, b, "; ".join(why[:2])))
    return out


CHECKS = [
    ("C1 ids unique", c1_unique),
    ("C2 dependencies exist", c2_deps_exist),
    ("C3 acyclic", c3_acyclic),
    ("C4 every piece covered", c4_covered),
    ("C5 every named piece exists", c5_pieces_exist),
    ("C6 category 1 closed", c6_cat1_closed),
    ("C7 categories, status and builder", c7_categories),
    ("C8 needs-derived edges", c8_needs_edges),
]


# ---- the plants: one bad row (or edit) per check; each returns (rows, marker) and is caught only
# when its check reports a finding naming the marker (not merely any finding) ----

def mkrow(**kw):
    r = dict(zip(COLS, ["block", "x", "m", "-", "-", "1", "r", "none", "ruled", "pred: plant"]))
    r.update(kw)
    r["line"] = 0
    return r


def plant_c1(rows, pieces):
    return rows + [dict(blocks(rows)[0])], "duplicate id " + blocks(rows)[0]["id"]


def plant_c2(rows, pieces):
    return rows + [mkrow(id="plant-c2", depends="no-such-block")], "plant-c2"


def plant_c3(rows, pieces):
    return rows + [mkrow(id="plant-c3a", depends="plant-c3b"), mkrow(id="plant-c3b", depends="plant-c3a")], "plant-c3a"


def plant_c4(rows, pieces):
    victim = pieces[-1]
    out = []
    for r in rows:
        r = dict(r)
        r["pieces"] = " ".join(p for p in words(r["pieces"]) if p != victim) or "-"
        out.append(r)
    return out, "piece %s " % victim


def plant_c5(rows, pieces):
    return rows + [mkrow(id="plant-c5", pieces="core/no/such-piece")], "core/no/such-piece"


def plant_c6(rows, pieces):
    cat3 = [r["id"] for r in blocks(rows) if r["category"] == "3"][0]
    return rows + [mkrow(id="plant-c6", depends=cat3, category="1")], "plant-c6"


def plant_c7(rows, pieces):
    return rows + [mkrow(id="plant-c7", category="4")], "plant-c7"


def plant_c8(rows, pieces):
    # Sabotage the GRAPH, not the waivers: drop one real edge that a piece's needs: line supports and that
    # no other path restores; C8 must name exactly that pair as a derived pair missing from the graph.
    base = derived_pairs(rows, pieces)
    for r in blocks(rows):
        for d in words(r["depends"]):
            out = [dict(x) for x in rows]
            for x in out:
                if x["id"] == r["id"]:
                    x["depends"] = " ".join(y for y in words(x["depends"]) if y != d) or "-"
            pairs = derived_pairs(out, pieces)
            if (r["id"], d) in pairs and (r["id"], d) not in base:
                return out, "derived pair %s -> %s " % (r["id"], d)
    return rows, "plant_c8 found no edge to drop"


PLANTS = [plant_c1, plant_c2, plant_c3, plant_c4, plant_c5, plant_c6, plant_c7, plant_c8]


# ---- computed reports ----

def phases(rows):
    b = {r["id"]: r for r in blocks(rows) if r["category"] == "1"}
    depth = {}

    def d(v):
        if v not in depth:
            deps = [x for x in words(b[v]["depends"]) if x in b]
            depth[v] = 0 if not deps else 1 + max(d(x) for x in deps)
        return depth[v]

    for v in b:
        d(v)
    return depth


def main(argv):
    root = find_root(argv)
    tsv = os.path.join(HERE, "blocks.tsv")
    rows = read_rows(tsv)
    WAIVERS[:] = read_waivers(os.path.join(HERE, "needs_waivers.tsv"))
    pieces = read_pieces(root)
    bl = blocks(rows)
    print("blocks_check: %d rows (%d blocks: %s; %d noblock rows); %d pieces in the three documents" % (
        len(rows), len(bl),
        ", ".join("cat %s %d" % (c, sum(1 for r in bl if r["category"] == c)) for c in "123"),
        len(rows) - len(bl), len(pieces)))

    failed = 0
    print("\n== checks")
    for name, fn in CHECKS:
        found = fn(rows, pieces)
        print("%s: %s" % (name, "PASS" if not found else "FAIL (%d)" % len(found)))
        for f in found:
            print("  finding: " + f)
        failed += bool(found)

    print("\n== plants (one bad row per check; each must be caught)")
    caught = 0
    for (name, fn), plant in zip(CHECKS, PLANTS):
        prow, marker = plant(rows, pieces)
        hits = [f for f in fn(prow, pieces) if marker in f]
        ok = bool(hits)
        caught += ok
        print("%s: plant %s -> %s" % (name, plant.__name__, ("caught: " + hits[0]) if ok else "MISSED"))

    if failed == 0:
        depth = phases(rows)
        cat1 = {r["id"]: r for r in bl if r["category"] == "1"}
        used = set()
        for r in cat1.values():
            used.update(words(r["depends"]))
        print("\n== category 1: phases by dependency depth")
        for p in range(max(depth.values()) + 1):
            ids = sorted(v for v in depth if depth[v] == p)
            print("phase %d: %s" % (p + 1, " ".join(ids)))
        first = sorted(v for v in cat1 if not words(cat1[v]["depends"]) and v in used)
        print("FIRST CANDIDATES (depend on nothing, depended upon): " + " ".join(first))
        lone = sorted(v for v in cat1 if not words(cat1[v]["depends"]) and v not in used)
        print("depend on nothing, depended upon by nothing: " + (" ".join(lone) or "none"))
        built = sorted(v for v in cat1 if cat1[v]["status"].startswith("built"))
        print("category-1 blocks that exist in pcrec today (status built): " + " ".join(built))

        print("\n== partial pieces (blocks in more than one category)")
        bycat = {}
        for r in bl:
            for p in words(r["pieces"]):
                bycat.setdefault(p, {}).setdefault(r["category"], []).append(r["id"])
        n = 0
        for p in pieces:
            if len(bycat.get(p, {})) > 1:
                n += 1
                print("%s: %s" % (p, "; ".join("cat %s %s" % (c, ",".join(ids))
                                             for c, ids in sorted(bycat[p].items()))))
        print("partial pieces: %d" % n)

        print("\n== category 1: open questions per block (status owner:/main:/open/expected: parts)")
        for v in sorted(cat1, key=lambda x: (depth[x], x)):
            st = cat1[v]["status"]
            parts = [s.strip() for s in st.split(";")]
            qs = [s for s in parts if s.startswith(("owner:", "main:", "open", "expected:"))]
            print("phase %d %s: %s" % (depth[v] + 1, v, " | ".join(qs) if qs else "none open"))

        print("\n== builders (the build-ownership PROPOSAL, not ruled: main = shared, pred = predicate-particular)")
        for c in "123":
            for who in ("main", "pred"):
                ids = sorted(r["id"] for r in bl if r["category"] == c and r["builder"].startswith(who + ":"))
                print("cat %s %s (%d): %s" % (c, who, len(ids), " ".join(ids) or "-"))

        print("\n== C8 waived pairs (needs_waivers.tsv; each derived from a piece's needs: line)")
        pairs = derived_pairs(rows, pieces)
        bycls = {}
        for w in WAIVERS:
            bycls.setdefault(w["class"], []).append(w)
            print("waived %s %s -> %s: %s" % (w["class"], w["block"], w["target"],
                                              "; ".join(pairs.get((w["block"], w["target"]), ["-"])[:2])))
        print("derived pairs outside the graph: %d, all waived: %s" % (
            len(pairs), ", ".join("%s %d" % (c, len(bycls.get(c, []))) for c in WCLASSES)))

    plants_ok = caught == len(PLANTS)
    print("\nblocks_check: %d checks, %d failed; plants %d/%d caught; %s" % (
        len(CHECKS), failed, caught, len(PLANTS),
        "OK" if failed == 0 and plants_ok else "FAILURE"))
    return 0 if failed == 0 and plants_ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
