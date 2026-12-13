#!/usr/bin/env python3
"""fixu1k188: prove every emit-ir-auto mover of the fixu1 sweep is the K188 text.

usage: fixu1k188_check.py MOVERS_FILE REF_BIN NEW_BIN TREE EXPECT_PER_STREAM

MOVERS_FILE is emit_sweep's --movers-out file (#stream, class, key). The key is
`file:kind:repr(pattern[:60])`, so it is resolved back to full patterns through
emit_sweep's own enumerate_corpus over TREE (same functions, same options as
the stream: compile_stream_ir_auto at the arm's flag). For each mover both
bins recompile the pattern; the sides must differ ONLY in the K188 sentence:
ref carries the old dead-slot text, new the "promises no capture slots" text;
each is replaced by one placeholder and the whole blobs (rc, stdout, stderr,
pattern offset) must then be byte-equal.  Last line: one counted DONE line.
"""
import importlib.util, os, shlex, sys
from concurrent.futures import ThreadPoolExecutor

OLD = (b"every capture slot it promises is permanently UNSET "
       b"(a zero-count repeat, reached only through a call)")
NEW = b"it promises no capture slots and nothing in it needs the VM"
PH = b"<K188-CAUSE>"
WANT = {"emit-ir-auto", "emit-ir-auto[-fno-prefilter]", "emit-ir-auto[-fno-prefilter-collapse]"}


def main():
    movers_file, ref_bin, new_bin, tree, expect = sys.argv[1:6]
    expect = int(expect)
    spec = importlib.util.spec_from_file_location("emit_sweep", os.path.join(tree, "scripts", "emit_sweep.py"))
    es = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(es)

    rows = []
    if os.path.exists(movers_file):
        for ln in open(movers_file, encoding="utf-8", errors="surrogateescape"):
            ln = ln.rstrip("\n")
            if ln.startswith("#") or not ln:
                continue
            st, cls, key = ln.split("\t", 2)
            rows.append((st, cls, key))
    print(f"fixu1k188: {len(rows)} mover-file rows; streams "
          f"{sorted(set(r[0] for r in rows))}", flush=True)

    byprefix = {}
    for f, kind, pat in es.enumerate_corpus(new_bin, tree, 30):
        byprefix.setdefault(f"{f}:{kind}:{pat[:60]!r}", []).append(pat)

    def arm_of(stream):
        return stream[len("emit-ir-auto["):-1] if stream.endswith("]") else ""

    def judge(row):
        st, cls, key = row
        if cls != "mover" or st not in WANT:
            return "other", "not an emit-ir-auto mover row"
        pats = byprefix.get(key)
        if not pats:
            return "other", "key resolves to no corpus pattern"
        extra = shlex.split(arm_of(st))
        n_k = 0
        for pat in pats:
            _, a, _ = es.compile_stream_ir_auto(ref_bin, pat, 30, extra=extra)
            _, b, _ = es.compile_stream_ir_auto(new_bin, pat, 30, extra=extra)
            if a is None or b is None:
                return "other", "timeout"
            if a == b:
                continue
            if OLD not in a or NEW not in b or a.count(OLD) != 1 or b.count(NEW) != 1:
                return "other", "differs without the K188 old/new sentences"
            if a.replace(OLD, PH) != b.replace(NEW, PH):
                return "other", "differs beyond the K188 sentence"
            n_k += 1
        if n_k == 0:
            return "other", "recompile is identical (not reproducible as a mover)"
        return "k188", ""

    with ThreadPoolExecutor(max_workers=min(8, os.cpu_count() or 4)) as ex:
        verdicts = list(ex.map(judge, rows))

    per = {}
    other = []
    for (st, cls, key), (v, why) in zip(rows, verdicts):
        per.setdefault(st, {"movers": 0, "k188": 0, "other": 0})
        per[st]["movers"] += 1
        per[st][v if v == "k188" else "other"] += 1
        if v == "other":
            other.append((st, key, why))
    for st in sorted(per):
        print(f"fixu1k188: stream {st}: {per[st]}")
    for st, key, why in other[:20]:
        print(f"fixu1k188: OTHER {st} {key} :: {why}")
    movers = len(rows)
    k188 = sum(p["k188"] for p in per.values())
    oth = sum(p["other"] for p in per.values())
    ok = (set(per) == WANT and all(p["movers"] == expect for p in per.values()) and oth == 0)
    if set(per) != WANT:
        print(f"fixu1k188: stream set {sorted(per)} != expected {sorted(WANT)}")
    print(f"fixu1-k188: DONE rc={0 if ok else 1} movers={movers} k188_only={k188} other={oth}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
