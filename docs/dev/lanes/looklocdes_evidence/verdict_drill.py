"""verdict_drill.py: the timing verdict tables of docs/design/memfn/look_locate.md, first match, over constructed outcomes.
A cell is (regime, before, after, answers_equal). usage: python3 -I verdict_drill.py"""
BAND = 1.05


def verdict(unit, cells):
    r = lambda c: c[2] / c[1]
    of = lambda *k: [c for c in cells if c[0] in k]
    if not all(c[3] for c in cells): return "STOP answers"
    need = {"rm": ["any"], "table": ["common", "dense-new", "dense-old", "ascii"], "span": ["common", "dense-new", "dense-old", "neither"]}[unit]
    if not all(of(k) for k in need): return "NO VERDICT missing regime"
    if unit == "rm": return "GO" if all(1 / BAND <= r(c) <= BAND for c in cells) else "STOP not answer-identical in speed"
    if any(r(c) > BAND for c in of("common", "neither", "ascii")): return "STOP a common text loses"
    if sum(r(c) <= 0.2 for c in of("dense-old")) * 2 < len(of("dense-old")): return "STOP the gain is not there"
    if any(r(c) > BAND for c in of("dense-new")): return "OWNER exception dense-in-new-byte"
    return "GO"


T, F = True, False
DRILL = [
    ("rm", [("any", 10, 10.1, T)], "GO"),
    ("rm", [("any", 10, 11, T)], "STOP not answer-identical in speed"),
    ("rm", [("any", 10, 8, T)], "STOP not answer-identical in speed"),
    ("span", [("common", 10, 10, F)], "STOP answers"),
    ("span", [("common", 10, 10, T), ("dense-new", 1, 40, T), ("neither", 1, 1, T)], "NO VERDICT missing regime"),
    ("span", [("common", 10, 11, T), ("dense-new", 1, 1, T), ("dense-old", 40, 1, T), ("neither", 1, 1, T)], "STOP a common text loses"),
    ("span", [("common", 10, 10, T), ("dense-new", 1, 40, T), ("dense-old", 40, 30, T), ("neither", 1, 1, T)], "STOP the gain is not there"),
    ("span", [("common", 10, 10, T), ("dense-new", 1, 40, T), ("dense-old", 40, 1, T), ("neither", 1, 1, T)], "OWNER exception dense-in-new-byte"),
    ("span", [("common", 10, 10, T), ("dense-new", 1, 1, T), ("dense-old", 40, 1, T), ("neither", 1, 1, T)], "GO"),
    ("table", [("common", 10, 1, T), ("dense-new", 1, 40, T), ("dense-old", 40, 1, T), ("ascii", 1, 1.2, T)], "STOP a common text loses"),
    ("table", [("common", 10, 1, T), ("dense-new", 1, 40, T), ("dense-old", 40, 1, T), ("ascii", 1, 1, T)], "OWNER exception dense-in-new-byte"),
]
bad = [(u, c, w, verdict(u, c)) for u, c, w in DRILL if verdict(u, c) != w]
assert len({w for _, _, w in DRILL}) == 7, "a verdict row no outcome reaches"
print("drill: %d outcomes, %d wrong" % (len(DRILL), len(bad)), *bad)
raise SystemExit(bool(bad))
