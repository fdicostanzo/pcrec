#!/usr/bin/env python3
"""docs/dev/lanes/r33_sim/collect.py -- R-33's collector: TODAY's answer per search site, as compiled.

    python3 -I collect.py --probe BIN --tree TREE --bench BENCHDIR --out OUT.jsonl
                          [--sources corpus,bench,s588] [--skip N] [--limit N] [--jobs N] [--flags 'F ..']

BIN is build.sh's probe compiler (the traced pcrec with probe.c wrapping the kit's entries). Each
pattern is compiled ONCE per arm, `--features all -p rx` (job 588's and pick_588.py's flags), with
PCREC_MF_ROUTE_TRACE=1; its stderr is parsed here into one JSON line per (source, id, arm):

  sites[]   one per kit define/emit: probe.c's `R33` record (the stated facts; for a window site and
            each window-stating FUNC part, mf_wdecide's reply = today's stop, set, plan, path), plus
              trace  the kit's own MFTRACE selection records for that define (every `END` chosen row
                     by table, FDROUTE, WPATH), the records BEFORE the R33 line since the previous one
              deleg  pcrec's MFROUTED record right AFTER it (the delegated-site id: COVER, OFS, PF..)
  rate      a digest of the art's byte-rate table (the tables themselves go to OUT.rates.json)

Arms: every pattern its default compile (RTE); job 588's patterns also DEF
(`--memfn=no-window-search,no-window-skip`, measure_588.sh's flags_of). Sources: corpus = every distinct
.rxt pattern (scripts/emit_sweep.py's enumerate_corpus, its escapes); bench = every [[patterns]] file
of pcrec-bench/bench/*/subbench.toml (READ-ONLY; compiled with the same flags, no per-subbench encoding:
labelled in the report); s588 = kit_proof/measure/cells.tsv + s3_evidence/sample_588.tsv + pair_588.tsv;
rp = the rule-list pilot's census arms (src_rp; asked only by name, not in the default sources).
--flags (R-43): options appended to EVERY compile, e.g. `-e utf8 --engine=vm`, so one sweep is one of
emit_sweep's (base, stream) cells; each line records them in `flags`.
"""
import argparse
import concurrent.futures
import hashlib
import json
import os
import subprocess
import sys
import tomllib

DEF_FLAGS = ["--memfn=no-window-search,no-window-skip"]


def load_emit_sweep(tree):
    sys.path.insert(0, os.path.join(tree, "scripts"))
    import emit_sweep  # noqa: E402
    return emit_sweep


def src_corpus(tree, es, plain_bin):
    seen, out = set(), []
    for rel, kind, pat in es.enumerate_corpus(plain_bin, tree, 60):
        pat = bytes(pat)
        if pat in seen:
            continue
        seen.add(pat)
        out.append(("corpus", "c%05d" % len(out), pat, rel))
    return out


def src_bench(bench):
    out = []
    for sb in sorted(os.listdir(os.path.join(bench, "bench"))):
        toml = os.path.join(bench, "bench", sb, "subbench.toml")
        if not os.path.exists(toml):
            continue
        for p in tomllib.load(open(toml, "rb")).get("patterns", []):
            f = os.path.join(bench, "bench", sb, p["file"])
            if os.path.exists(f):
                out.append(("bench", "%s/%s" % (sb, p["name"]), open(f, "rb").read(), ",".join(p.get("tags", []))))
    return out


def src_588(tree, es):
    ev = os.path.join(tree, "docs/dev/lanes/s3_evidence")
    out = []
    for line in open(os.path.join(tree, "docs/design/kit_proof/measure/cells.tsv"), encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            cid, pat = line.rstrip("\n").split("\t")[:2]
            out.append(("s588", cid, pat.encode(), "§6 cell"))
    for fn in ("sample_588.tsv", "pair_588.tsv"):
        for line in open(os.path.join(ev, fn), encoding="utf-8"):
            if line.startswith("#") or not line.strip():
                continue
            f = line.rstrip("\n").split("\t")
            out.append(("s588", f[0], bytes(es.decode_escape(f[2])), f[1]))
    return out


def src_rp(tree):
    """The rule-list pilot's sites (rulepilot_evidence/inventory, main e0d716c7d): every census arm of
    every compiled site, as (source, site:arm, pattern, argv note, flags): the site's own options plus
    the arm's deny set, so each arm's kit decisions can be held against its timing on file."""
    inv = os.path.join(tree, "docs/dev/lanes/rulepilot_evidence/inventory")
    sites = {}
    for line in open(os.path.join(inv, "sites.tsv"), encoding="utf-8"):
        f = line.rstrip("\n").split("\t")
        if f[0] == "id" or f[2] != "0":
            continue
        sites[f[0]] = (f[8].encode("utf-8", "surrogateescape"), [] if f[7] == "-" else f[7].split())
    out = []
    for line in open(os.path.join(inv, "arms.tsv"), encoding="utf-8"):
        f = line.rstrip("\n").split("\t")
        if f[0] == "id" or f[0] not in sites:
            continue
        pat, opts = sites[f[0]]
        argv = [] if f[4] == "-" else f[4].split()
        out.append(("rp", "%s:%s" % (f[0], f[1]), pat, f[4], opts + argv))
    return out


def summarize(trace):
    """The kit's selections for one define: each END's chosen row by table (phase define/run), and (R-38 Part D,
    part_d.md §5.1 D3) each derived run part's `run_part_terms` record kept RAW in `parts`, for the census's one
    parser (span_pick/census0.py run_part_record)."""
    ends, fdroute, wpath, parts = [], None, None, []
    for t in trace:
        f = t.split()
        kv = dict(x.split("=", 1) for x in f[2:] if "=" in x)
        if f[1] == "run_part_terms":
            parts.append(t)
        elif f[1] == "END" and kv.get("phase") in ("define", "run"):
            ends.append([kv.get("table"), kv.get("chosen")])
        elif f[1] == "FDROUTE":
            fdroute = kv.get("row")
        elif f[1] == "WPATH":
            wpath = {"path": kv.get("path"), "arm": kv.get("arm"), "fd": kv.get("fd")}
    return {"ends": ends, "fdroute": fdroute, "wpath": wpath, "parts": parts}


def run_ships(sites, arts):
    """The art one run ships, of its sites and the arts it began: the last begun (failed attempts and compound trial
    parts begin theirs earlier), but where the sites' arts are out of order the last site's: the parts of a split
    that was tried begin after their parent, and the parent emits last."""
    numbers = [s["art"] for s in sites]
    return numbers[-1] if numbers != sorted(numbers) else max(arts, default=0)


def parse(stderr, rates):
    """(sites, shipped): the site records and the number of the art the compile SHIPS (probe.c numbers each
    `R33RATE` line in the order the arts begin). A pattern searched in one pass may be compiled in two runs
    ([ENG-ABS-CARET], compile_fitted), and WHICH RUN ships is the compiler's word: its trace record `one-pass`
    of the whole compile says where the first run is over (`ended ..`, `lost-match-here ..`) and `held ships`
    where that run's art ships after all. Within a run, run_ships()."""
    sites, pending, art_rate = [], [], {}
    run_sites, run_arts, first, held = 0, [], 0, False
    for raw in stderr.decode("utf-8", "replace").splitlines():
        if raw.startswith("R33RATE "):
            head, _, tab = raw.partition(" rate=")
            art = int(head.split("art=")[1].split()[0])
            h = hashlib.sha256(tab.encode()).hexdigest()[:16]
            rates.setdefault(h, {"head": head, "rate": None if tab == "none" else [int(x) for x in tab.split(",")]})
            art_rate[art] = h
            run_arts.append(art)
        elif raw.startswith("CANDTRACE\tone-pass\t-\t"):
            how = raw.split("\t")[3]
            if how == "held ships":
                held = True
            elif how.split()[0] in ("ended", "lost-match-here"):
                first, run_sites, run_arts = run_ships(sites, run_arts), len(sites), []
        elif raw.startswith("R33 "):
            s = json.loads(raw[4:])
            s["trace"] = summarize(pending)
            s["rate"] = art_rate.get(s["art"])
            pending = []
            sites.append(s)
        elif raw.startswith("MFTRACE ") and not raw.startswith("MFTRACE REACH"):
            pending.append(raw)
        elif raw.startswith("MFROUTED\t") or raw.startswith("MFPRESDROP\t"):
            f = raw.split("\t")
            if sites and "deleg" not in sites[-1] and f[0] == "MFROUTED":
                sites[-1]["deleg"] = f[1]
                sites[-1]["routed_row"] = f[3] if len(f) > 3 else "-"
            elif sites:
                sites[-1].setdefault("pres", []).append(f[1:])
    return sites, first if held else run_ships(sites[run_sites:], run_arts)


def held_check(probe):
    """Two patterns whose first run ships: the shipped art emits, and only before the second run began. Read off the
    raw lines, not through parse()'s runs. Returns the failures."""
    bad = []
    for pat in (r"(?:^|\s)\p{L}+\d", r"(?:^|x|yy)ERR\p{L}+\.\.(?m:$)"):
        r = subprocess.run([probe, "--features", "all", "-p", "rx", "-e", "utf8", "-o", "-", "--pattern", pat],
                           capture_output=True, timeout=120, env=dict(os.environ, PCREC_MF_ROUTE_TRACE="1"))
        text = r.stderr.decode("utf-8", "replace")
        one, sep, two = text.partition("CANDTRACE\tone-pass\t-\tlost-match-here ")
        ships = parse(r.stderr, {})[1]
        emits = [json.loads(ln[4:])["art"] for ln in one.splitlines() if ln.startswith('R33 {"via":"emit"')]
        if not sep or "CANDTRACE\tone-pass\t-\theld ships\t" not in two:
            bad.append("%s: no held art ships any more" % pat)
        elif not emits or ships != emits[-1] or ('"art":%d,' % ships) in two or "R33RATE " not in two:
            bad.append("%s: shipped art %d, the first run's emitting arts %s" % (pat, ships, emits))
    return bad


def req_stamps(text):
    """pcrec's own `<PREFIX>_REQ_RUN` / `_REQ_WHY` stamps, read off the emitted artifact (stdout), every prefix:
    {"run": [...], "why": [...]} (D3's production-path check reads them; it shares no source with the kit trace)"""
    out = {"run": [], "why": []}
    for ln in text.decode("latin-1").splitlines():
        f = ln.split(None, 2)
        if len(f) == 3 and f[0] == "#define" and f[2].startswith('"'):
            if f[1].endswith("_REQ_RUN"):
                out["run"].append(f[2].strip('"'))
            elif f[1].endswith("_REQ_WHY"):
                out["why"].append(f[2].strip('"'))
    return out


def run_one(task):
    probe, src, pid, pat, note, arm, flags, cell = task
    env = dict(os.environ, PCREC_MF_ROUTE_TRACE="1")
    try:
        r = subprocess.run([probe, "--features", "all", "-p", "rx", *cell, *flags, "-o", "-", "--pattern", pat],
                           capture_output=True, timeout=120, env=env)
        rc, err, req = r.returncode, r.stderr, req_stamps(r.stdout)
    except subprocess.TimeoutExpired:
        rc, err, req = "timeout", b"", None
    rates = {}
    sites, arts = parse(err, rates)
    return {"src": src, "id": pid, "arm": arm, "note": note, "pat_hex": pat.hex(),
            "pat": pat.decode("latin-1"), "rc": rc, "req": req, "arts": arts, "sites": sites,
            "flags": " ".join(cell)}, rates


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", required=True)
    ap.add_argument("--tree", required=True)
    ap.add_argument("--held-check", action="store_true", help="only: is the shipped art right where a held one ships?")
    ap.add_argument("--bench", default="/home/pcrec/projects/pcrec-bench")
    ap.add_argument("--out")
    ap.add_argument("--sources", default="corpus,bench,s588")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--skip", type=int, default=0)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--count-only", action="store_true")
    ap.add_argument("--flags", default="", help="options appended to every compile (one emit_sweep cell)")
    a = ap.parse_args()
    if a.held_check:
        bad = held_check(a.probe)
        print("\n".join("FAIL: [held] " + b for b in bad) or "held-check: 2 patterns, the held art is the shipped one")
        return bool(bad)
    if not a.out:
        ap.error("--out is needed")
    es = load_emit_sweep(a.tree)
    plain = os.path.join(a.tree, "build/pcrec")
    items = []
    srcs = a.sources.split(",")
    if "s588" in srcs:
        items += src_588(a.tree, es)
    if "bench" in srcs:
        items += src_bench(a.bench)
    if "corpus" in srcs:
        items += src_corpus(a.tree, es, plain)
    items = [(s, i, p, n, []) for s, i, p, n in items]
    if "rp" in srcs:
        items += src_rp(a.tree)
    items = items[a.skip:]
    if a.limit:
        items = items[:a.limit]
    cell = a.flags.split()
    tasks = []
    for src, pid, pat, note, flags in items:
        tasks.append((a.probe, src, pid, pat, note, "RTE", flags, cell))
        if src == "s588":
            tasks.append((a.probe, src, pid, pat, note, "DEF", DEF_FLAGS, cell))
    if a.count_only:
        print("compiles %d (patterns %d)" % (len(tasks), len(items)))
        return
    allrates, n = {}, 0
    with open(a.out, "w") as out, concurrent.futures.ThreadPoolExecutor(a.jobs) as ex:
        for rec, rates in ex.map(run_one, tasks):
            allrates.update(rates)
            out.write(json.dumps(rec) + "\n")
            n += 1
            if n % 500 == 0:
                print("r33 collect: %d/%d" % (n, len(tasks)), flush=True)
    json.dump(allrates, open(a.out + ".rates.json", "w"))
    print("== r33 collect COMPLETE: %d compiles" % n, flush=True)


if __name__ == "__main__":
    sys.exit(main())
