#!/usr/bin/env python3
"""lane capdesign4 (r359 COVER): for each reader a split sweep did not cover, a witness: a split pattern whose artifact changes when
that ONE call gets the other asker (FLIP=func:line of the instrumented trial). Every asked site of every split pattern is
flipped, until a site has WANT witnesses; `asked` counts all patterns whose compile reaches the site.
TRACE=1: TRIAL is a -DPCREC_CAND_TRACE -DPCREC_SIZE_FLOOR_CHECK build, and its record stream (stderr) counts as a change too.
  TRIAL= [XS="|--tune=2|-fno-x"] [WANT=3] python3 flip4.py pop.json OUTDIR > flip.tsv"""
import collections, json, os, re, subprocess, sys
import edge4 as G
TRACE = bool(os.environ.get("TRACE")); trc = lambda e: re.sub(r"^ASK .*\n", "", e, flags=re.M)
SITES = """site_kind_of pf_emit_handoff req_handoff_applies pcrec_cand_lang_exact cand_project emit_rev_end unanch_scan emit_attempt
 empty_finish_ask dfa_search_calls_match emit_orientation_block req_route_one_attempt pf_handoff_applies pcrec_req_handoff_in_vm req_pick_shadow""".split()
P = json.load(open(sys.argv[1])); b = sys.argv[2] + "/f"; WANT = int(os.environ.get("WANT", "3"))
asked, tried, wit = collections.Counter(), collections.Counter(), collections.defaultdict(list)
def run(pat, enc, fl, x, **kv):
    env = {k: v for k, v in os.environ.items() if k not in ("CAPMODE", "TIE", "FLIP", "ASKLOG")}; env.update(CAPMODE="splitb", TIE="inline", **kv)
    q = subprocess.run([G.TRIAL, "--features", "all", "-p", "rx"] + x + G.args(enc, fl) + ["-o", b + ".c", "--pattern", pat.encode("latin1")], capture_output=True, env=env, timeout=120)
    err = q.stderr.decode("utf8", "replace")
    return (None if q.returncode else open(b + ".c", encoding="latin1").read() + open(b + ".h", encoding="latin1").read()), err
for x in os.environ.get("XS", "").split("|"):
    for tag, enc, fl, pat in P:
        t, err = run(pat, enc, fl, x.split(), ASKLOG="1")
        if t is None or G.SPLIT not in t: continue
        for s in sorted(set(re.findall(r"^ASK (\w+:\d+)", err, flags=re.M))):
            if s.split(":")[0] not in SITES: continue
            asked[s] += 1
            if len(wit[s]) >= WANT: continue
            tried[s] += 1; u, e2 = run(pat, enc, fl, x.split(), FLIP="," + s + ",")
            if u == t and not (TRACE and trc(e2) != trc(err)): continue
            if u is None: what = "refused: " + e2.replace("\n", " ")[:90]
            elif u == t:
                a, z = trc(err).splitlines(), trc(e2).splitlines(); ca, cz = collections.Counter(a), collections.Counter(z)
                what = "records only: " + " | ".join(["-" + k for k in ca - cz][:2] + ["+" + k for k in cz - ca][:2])[:220].replace("\t", " ")
            else:
                d = lambda z: dict(re.findall(r"#define (RX_\w+) ([^\n]*)", z)); dt, du = d(t), d(u)
                st = ["%s %s->%s" % (k[3:], dt.get(k, "none"), du.get(k, "none")) for k in sorted(set(dt) | set(du)) if dt.get(k) != du.get(k)]
                body = lambda z: re.sub(r"#define RX_\w+ [^\n]*|/\*.*?\*/|//[^\n]*", "", z, flags=re.S)
                what = ("code " if body(t) != body(u) else "stamps only " if st else "comments only ") + "; ".join(st)[:140]
            wit[s].append("%s %s %s %s" % (enc, x, pat.encode("unicode_escape").decode(), "=> " + what))
for f in SITES:
    ss = sorted(s for s in asked if s.split(":")[0] == f)
    if not ss: print(f, "never asked", sep="\t")
    for s in ss: print(s, "asked %d" % asked[s], "tried %d" % tried[s], *(wit[s] or ["no witness"]), sep="\t")
