#!/usr/bin/env python3
"""mfstay_count.py -- count a trace build's MFSTAY records (R-54 U1; spans_design
rev 4.1 "The ask, pcrec's side", H10; K35: a population is counted by a script,
never typed).

  mfstay_count.py STDERR [--artifact ARTIFACT.c] [--prefix rx]
                  [--expect MACHINE=N,...]

STDERR is one compile's stderr from a pcrec built with -DPCREC_CAND_TRACE
(that build asks the kit about EVERY eligible state, so its counts are exact;
no artifact byte depends on it). Its records:

  MFSTAY <machine> <fwd|rev> <state> <stay_count> skip|step chosen=<0|1> order=<k>
  MFSTAY <machine> <fwd|rev> <state> <stay_count> decline=<why> chosen=0 order=-
  MFSTAY <machine> <fwd|rev> cap=<CAP> accepted=<n>

Per machine it prints the states seen, the declines by reason, the asks, the
kit-ACCEPTED states (every SKIP verdict, chosen or not: may exceed the cap),
the chosen ones, and checks the machine line's `accepted` against the SKIP
lines it follows and the chosen list against the cap and the ask order (the
first CAP accepted states in order).

THE ROW JOIN (the build also has -DMF_TRACE): `mf_ask` returns a class, not
the deciding row, so the row is the kit's own record, `MFTRACE FD ... slot=STAY
... row=ID admit=SKIP|STEP ... phase=ask`, written inside the ask that the
MFSTAY verdict line follows. Each verdict line is joined to the ONE such
record since the previous MFSTAY line; its `members` must equal the line's
stay_count and its `admit` the verdict. Rows are counted per machine. Without
MF_TRACE there are no records and the join is skipped (said so).

THE INDEPENDENT COUNT (--artifact): every state's stay count is re-derived
from the EMITTED transition tables (`<prefix>_<machine>_next_state` and
`_byte_class`; spansdes2_evidence/u1/stays.py's method: no pcrec internals),
and must equal the MFSTAY line's stay_count for every state the trace names;
the machine's accepted count must equal the emitted states at >= 192 bytes
less the declined ones at >= 192 (S192's threshold; the kit's rule restated
HERE ONLY as the independent control, never in pcrec).

--expect MACHINE=N,... : the accepted count per machine (the N2 witness
`a[^\\n]*b[^\\n]*c[^\\n]*d[^\\n]*e[^\\n]*f`: forward=6,reverse=5,anchored=5).

Exit 0 when every check holds, 1 otherwise (each problem printed)."""
import argparse
import collections
import re
import sys

S192 = 192      # the independent control's threshold (S192's row), not pcrec's


def parse(path):
    machines = collections.OrderedDict()
    problems = []
    pending_ask = []        # FD STAY ask records since the last MFSTAY line
    saw_fd = False
    with open(path, encoding="utf-8", errors="replace") as f:
        for ln in f:
            ln = ln.rstrip("\n")
            if ln.startswith("MFTRACE FD ") and " slot=STAY " in ln and " phase=ask" in ln:
                saw_fd = True
                pending_ask.append(dict(t.partition("=")[::2] for t in ln.split()[2:]))
                continue
            if not ln.startswith("MFSTAY "):
                continue
            w = ln.split()
            name, direction = w[1], w[2]
            m = machines.setdefault((name, direction), {
                "states": {}, "declines": collections.Counter(), "asks": 0, "accepted": [],
                "chosen": [], "order": [], "rows": collections.Counter(), "cap": None,
                "cap_accepted": None})
            if w[3].startswith("cap="):
                m["cap"] = int(w[3][4:])
                m["cap_accepted"] = int(w[4].split("=", 1)[1])
                pending_ask = []
                continue
            st, cnt, verdict = int(w[3]), int(w[4]), w[5]
            chosen = int(w[6].split("=", 1)[1])
            m["states"][st] = cnt
            if verdict.startswith("decline="):
                m["declines"][verdict[8:]] += 1
                if chosen:
                    problems.append("%s/%s state %d: declined yet chosen" % (name, direction, st))
                if pending_ask:
                    problems.append("%s/%s state %d: a kit ask record before a DECLINED state"
                                    % (name, direction, st))
                pending_ask = []
                continue
            m["asks"] += 1
            m["order"].append((int(w[7].split("=", 1)[1]), st, verdict, chosen, cnt))
            if verdict == "skip":
                m["accepted"].append(st)
            elif verdict != "step":
                problems.append("%s/%s state %d: verdict %r" % (name, direction, st, verdict))
            if chosen:
                m["chosen"].append(st)
            if saw_fd:
                if len(pending_ask) != 1:
                    problems.append("%s/%s state %d: %d kit ask records before the verdict (want 1)"
                                    % (name, direction, st, len(pending_ask)))
                else:
                    r = pending_ask[0]
                    m["rows"][r.get("row", "?")] += 1
                    if int(r.get("members", -1)) != cnt:
                        problems.append("%s/%s state %d: kit members=%s, MFSTAY stay_count %d"
                                        % (name, direction, st, r.get("members"), cnt))
                    if r.get("admit", "?").lower() != verdict:
                        problems.append("%s/%s state %d: kit admit=%s, MFSTAY verdict %s"
                                        % (name, direction, st, r.get("admit"), verdict))
            pending_ask = []
    return machines, problems, saw_fd


def emitted_counts(path, prefix, machine):
    """{state: stay_count} from the emitted tables of `machine` (stays.py's method)."""
    t = open(path, encoding="utf-8", errors="replace").read()

    def arr(name):
        a = re.search(r"static const (?:unsigned )?\w+ " + re.escape(name) + r"\[\d+\] = \{(.*?)\};", t, re.S)
        return [int(x) for x in re.findall(r"-?\d+", a.group(1))] if a else None

    m = "%s_%s" % (prefix, machine)
    nxt, cls = arr(m + "_next_state"), arr(m + "_byte_class")
    if not nxt or not cls:
        return None
    f = re.search(re.escape(m) + r"_step\([^)]*\)\s*\{\s*return transitions\[s(?: \* (\d+))? \+ cl\]", t)
    if f and f.group(1):
        ncls, scaled = int(f.group(1)), False
    else:
        from math import gcd
        g = 0
        for v in nxt:
            if v > 0 and v != 65535:
                g = gcd(g, v)
        ncls, scaled = (g or len(nxt)), True
    out = {}
    for s in range(len(nxt) // ncls):
        cell = s * ncls if scaled else s
        out[s] = sum(1 for b in range(256) if nxt[s * ncls + cls[b]] == cell)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("stderr")
    ap.add_argument("--artifact")
    ap.add_argument("--prefix", default="rx")
    ap.add_argument("--expect", default="")
    a = ap.parse_args()
    machines, problems, saw_fd = parse(a.stderr)
    if not machines:
        problems.append("no MFSTAY record (a build without -DPCREC_CAND_TRACE, or no DFA machine)")
    for (name, direction), m in machines.items():
        cap = m["cap"]
        if cap is None:
            problems.append("%s/%s: no machine line (cap=, accepted=)" % (name, direction))
            continue
        if m["cap_accepted"] != len(m["accepted"]):
            problems.append("%s/%s: machine line accepted=%d, SKIP lines %d"
                            % (name, direction, m["cap_accepted"], len(m["accepted"])))
        order = sorted(m["order"])
        want_chosen = [st for _k, st, v, _c, _n in order if v == "skip"][:cap]
        if sorted(m["chosen"]) != sorted(want_chosen):
            problems.append("%s/%s: chosen %s, the first %d accepted in ask order are %s"
                            % (name, direction, m["chosen"], cap, want_chosen))
        keys = [(-n, st) for _k, st, _v, _c, n in order]
        if keys != sorted(keys):
            problems.append("%s/%s: the ask order is not (stay count desc, index asc)" % (name, direction))
        print("%s %s: states=%d declines=%s asks=%d accepted=%d chosen=%d cap=%d rows=%s"
              % (name, direction, len(m["states"]),
                 ",".join("%s:%d" % kv for kv in sorted(m["declines"].items())) or "-",
                 m["asks"], len(m["accepted"]), len(m["chosen"]), cap,
                 ",".join("%s:%d" % kv for kv in sorted(m["rows"].items())) if saw_fd else "(no MF_TRACE records)"))
        if a.artifact:
            em = emitted_counts(a.artifact, a.prefix, name)
            if em is None:
                problems.append("%s/%s: no emitted tables for %s_%s in %s"
                                % (name, direction, a.prefix, name, a.artifact))
                continue
            bad = {st: (cnt, em.get(st)) for st, cnt in m["states"].items() if em.get(st) != cnt}
            if bad:
                problems.append("%s/%s: stay counts differ from the emitted tables (state: trace, emitted) %s"
                                % (name, direction, dict(sorted(bad.items())[:8])))
            declined_hi = sum(1 for st, cnt in m["states"].items()
                              if cnt >= S192 and st not in dict((o[1], 1) for o in m["order"]))
            indep = sum(1 for cnt in em.values() if cnt >= S192) - declined_hi
            print("  independent (emitted tables): states=%d at>=%d=%d declined-at->=%d=%d -> accepted %d"
                  % (len(em), S192, indep + declined_hi, S192, declined_hi, indep))
            if indep != len(m["accepted"]):
                problems.append("%s/%s: accepted %d, the emitted tables say %d"
                                % (name, direction, len(m["accepted"]), indep))
    for kv in filter(None, a.expect.split(",")):
        mach, n = kv.split("=")
        got = [len(m["accepted"]) for (nm, _d), m in machines.items() if nm == mach]
        if got != [int(n)]:
            problems.append("--expect %s=%s: got %s" % (mach, n, got))
    for p in problems:
        print("PROBLEM: " + p)
    print("mfstay_count: %s" % ("OK" if not problems else "%d PROBLEM(S)" % len(problems)))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
