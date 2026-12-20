#!/usr/bin/env python3
# SPDX-License-Identifier: 0BSD
# Provenance: original pcrec-memory-functions text (G2's landmark-context family "pctx", R-55 unit LC-1b, lane lc1b).
"""memfn/tests/g2/g2_pctx_join.py -- G2's landmark-context family, THE JOIN (landctx_design.md "G2 tests and
sabotage rows": THE EXPECTED CHOICE, THE REACH COUNTERS' SOURCE, THE PC2 IDENTITY GATE, THE COMMENTS-OPEN RENDER).

  g2_pctx_join.py --tag TAG --stated STATED.tsv --trace TRACE.err --expect-out EXPECT.tsv [--drop oml]

STATED.tsv is g2_pctx_gen.c's per-site STATED facts (held byte-equal between the plain and the trace generator by the
runner); TRACE.err the trace generator's stderr (the kit's MFTRACE records and G2's `G2SITE id=N art=A` lines). THE
JOIN IS KEYED PER ART (r254 FIXIND-1): a record is site N's only if it names N's ANSWER art A; the generator's extra
arts (the twin, the comments-open renders, the firewall asks) never match an answer art.

THE EXPECTED CHOICE, from STATED facts and two kit PICKS read off the answer art's trace (never from PCTX): PC1 iff the
landmark states a context (kinds member/run), the deny `no-pres-ctx` is absent, the render row's stated inputs keep the
landmark (on_miss_leaves 1; at a member landmark, `no-precheck-assign-byte` absent), and at a run landmark the BODY
slot's `END table=fn phase=define chosen=` is a scalar row (fn-memchr, fn-pair, fn-every-pos) and the PREFIX slot's is
`none` (the RUNG reply). `--drop oml` is the CONTROL-ON-THE-CONTROL: the derivation with the on_miss_leaves input
removed (it must red the generic pass).

Checks (FAIL lines): exactly ONE `SEL table=pc` per site of THE ASK POPULATION and NONE elsewhere; the `pc` END row and
the landmark's PCTX row/why/checked/rungs/render/body equal the expected; every other PCTX entry PC2 `why=role`; the
PCTX entries are exactly the stated w >= 1 entries; the render row the stated inputs name; the twin flag equals
"expected PC2"; the comments-open render: PC2 => equal to the twin's, PC1 => the PC1 form. Writes EXPECT.tsv (`id PC1|PC2`,
the driver's reading) and one `G2CJOIN` reach line.
"""
import argparse, re, sys

SCALAR = ("fn-memchr", "fn-pair", "fn-every-pos")
KV = re.compile(r"(\w+)=(\S*)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--stated", required=True)
    ap.add_argument("--trace", required=True)
    ap.add_argument("--expect-out", required=True)
    ap.add_argument("--drop", default="")
    a = ap.parse_args()

    fails, passed = [], [0]

    def check(cond, sid, what):
        if cond:
            passed[0] += 1
        else:
            fails.append("FAIL %s site %s: %s" % (a.tag, sid, what))

    stated = []
    with open(a.stated) as f:
        hdr = None
        for ln in f:
            ln = ln.rstrip("\n")
            if ln.startswith("#"):
                hdr = ln[1:].split("\t")
                continue
            stated.append(dict(zip(hdr, ln.split("\t"))))

    # the trace, per art
    sel_pc, end_pc, arms, fns, pctx, g2site = {}, {}, {}, {}, {}, {}
    last_def_art = None
    with open(a.trace, errors="replace") as f:
        for ln in f:
            if ln.startswith("G2SITE "):
                d = dict(KV.findall(ln))
                g2site[d["id"]] = (d["art"], last_def_art)
                continue
            if not ln.startswith("MFTRACE "):
                continue
            w = ln.split()
            if len(w) < 3:
                continue
            what = w[1]
            if what in ("SEL", "END"):
                d = dict(KV.findall(ln))
                if d.get("phase") != "define":
                    continue
                art, table = d.get("art"), d.get("table")
                if what == "SEL" and table == "pc":
                    sel_pc[art] = sel_pc.get(art, 0) + 1
                elif what == "END" and table == "pc":
                    end_pc.setdefault(art, []).append(d.get("chosen"))
                elif what == "END" and table == "arms":
                    arms.setdefault(art, []).append(d.get("chosen"))
                    last_def_art = art
                elif what == "END" and table == "fn" and d.get("site") != "-":
                    fns.setdefault(art, []).append(d.get("chosen"))
            elif what == "PCTX":
                d = dict(KV.findall(ln))
                pctx.setdefault(d["art"], {})[d["entry"]] = d

    reach = dict(sites=0, asked=0, pc1=0, pc2=0, member_sites=0, lm_not0=0, memchr_k0=0, memchr_k1=0, pair=0,
                 every=0, mfind=0, prefix_rung=0, c_deny=0, c_render=0, c_body=0, c_rung=0, c_role=0,
                 role_records=0, twins=0)
    cmts = {}
    expect = []
    for st in stated:
        sid, kind, lmkind = st["id"], st["kind"], st["lmkind"]
        deny, oml = st["deny"], int(st["oml"])
        art = st["art"]
        reach["sites"] += 1
        gs = g2site.get(sid)
        check(gs is not None and gs[0] == art and gs[1] == art, sid,
              "JOIN: the G2SITE line's art (%s) is not the answer define's art (%s; last define art %s)"
              % (gs[0] if gs else None, art, gs[1] if gs else None))
        widths = [int(x) for x in st["widths"].split(",") if x != ""]
        w_lm = int(st["w_lm"])
        ask = kind in ("member", "run") and w_lm >= 1
        render = (arms.get(art) or [None])[-1]
        fl = fns.get(art, [])
        body = fl[0] if len(fl) >= 1 else None
        prefix = fl[1] if len(fl) >= 2 else "none"
        # the render row the STATED inputs name (THE EXPECTED CHOICE's render input)
        if kind != "onmiss":
            keep = "precheck_assign" if lmkind == "run" else "precheck_assign_byte"
            gen = ((oml == 0 and a.drop != "oml") or (lmkind == "member" and deny == "pab"))
            want_render = "generic" if gen else keep
            check(render == want_render, sid, "RENDER: the define's row is %s, the stated inputs name %s"
                  % (render, want_render))
        else:
            want_render = render
        row, why = "PC2", None
        if ask:
            if deny == "pres-ctx":
                why = "deny"
            elif want_render == "generic":
                why = "render"
            elif lmkind == "run" and body not in SCALAR:
                why = "body"
            elif lmkind == "run" and prefix != "none":
                why = "rung"
            else:
                row, why = "PC1", "-"
        expect.append("%s\t%s" % (sid, row))
        if kind == "member" and render == "precheck_assign_byte":
            reach["member_sites"] += 1
            reach["lm_not0"] += st["lm_not0"] == "1"
        if kind == "run" and render == "precheck_assign":
            if body == "fn-memchr":
                reach["memchr_k0" if st["has_scan"] == "1" and st["scan"] == "0" else "memchr_k1"] += 1
            elif body == "fn-pair":
                reach["pair"] += 1
            elif body == "fn-every-pos":
                reach["every"] += 1
            elif body == "fn-mfind":
                reach["mfind"] += 1
            reach["prefix_rung"] += prefix != "none"
        # exactly ONE ask per site of THE ASK POPULATION, NONE elsewhere
        n = sel_pc.get(art, 0)
        check(n == (1 if ask else 0), sid, "ASKS: %d `SEL table=pc` records on the answer art (%s site, w %d at the "
              "landmark): want %d" % (n, kind, w_lm, 1 if ask else 0))
        if ask:
            reach["asked"] += 1
            reach["pc1" if row == "PC1" else "pc2"] += 1
            if row == "PC2":
                reach["c_" + why] += 1
            ep = end_pc.get(art, [])
            check(ep[-1:] == [row], sid, "PC: `END table=pc chosen=%s`, the expected choice is %s (why %s)"
                  % (ep[-1] if ep else None, row, why))
        elif any(widths):
            reach["c_role"] += 1
        # PCTX: one record per stated w >= 1 entry; the landmark's the decision, every other why=role
        recs = pctx.get(art, {})
        want_e = sorted(str(i) for i, x in enumerate(widths) if x >= 1)
        check(sorted(recs) == want_e, sid, "PCTX: records for entries %s, the stated contexts are on %s"
              % (sorted(recs), want_e))
        for e, d in recs.items():
            if ask and e == st["lm"]:
                pbody = body if (lmkind == "run" and want_render == "precheck_assign") else "-"
                wantc = (1 << w_lm) - 1 if row == "PC1" else 0
                ok = (d.get("role") == "landmark" and d.get("row") == row and d.get("why") == why
                      and d.get("checked") == str(wantc) and d.get("render") == render
                      and d.get("body") == (pbody or "-") and d.get("w") == str(w_lm))
                rg = int(d.get("rungs", "-1"))
                ok = ok and ((rg >= 1) if why == "rung" else (rg == 0) if row == "PC1" else True)
                check(ok, sid, "PCTX: landmark entry %s says row=%s why=%s checked=%s rungs=%s render=%s body=%s w=%s; "
                      "expected row=%s why=%s checked=%d render=%s body=%s w=%d" % (
                          e, d.get("row"), d.get("why"), d.get("checked"), d.get("rungs"), d.get("render"),
                          d.get("body"), d.get("w"), row, why, wantc, render, pbody, w_lm))
            else:
                reach["role_records"] += 1
                check(d.get("row") == "PC2" and d.get("why") == "role" and d.get("checked") == "0"
                      and d.get("role") != "landmark", sid,
                      "PCTX: entry %s (not the asked landmark) says row=%s why=%s checked=%s role=%s; expected PC2 why=role"
                      % (e, d.get("row"), d.get("why"), d.get("checked"), d.get("role")))
        # THE PC2 IDENTITY GATE: the twin (w = 0) text equal iff PC2
        reach["twins"] += 1
        check((st["twin_eq"] == "1") == (row == "PC2"), sid, "IDENTITY: the widened text %s the twin's (w = 0), the "
              "expected choice is %s%s" % ("equals" if st["twin_eq"] == "1" else "differs from", row,
                                           "" if row == "PC1" else " (why %s)" % (why or "role")))
        # THE COMMENTS-OPEN RENDER
        br = st["branch"]
        if br not in ("-", "nocmt"):
            key = "cmt_%s_%s" % (row, br)
            cmts[key] = cmts.get(key, 0) + 1
            if row == "PC1":
                check(st["cmt_pc1ok"] == "1", sid, "COMMENT: the PC1 comment (branch %s) is not the twin's with exactly "
                      "the PC1 clauses (W %d) inserted" % (br, w_lm))
            else:
                check(st["cmt_eq"] == "1", sid, "COMMENT: the PC2 comments-open text (branch %s, why %s) differs from "
                      "the twin's" % (br, why))

    with open(a.expect_out, "w") as f:
        f.write("#id\trow (%s)\n" % a.tag)
        f.write("\n".join(expect) + "\n")
    for ln in fails[:40]:
        print(ln)
    if len(fails) > 40:
        print("(%d more FAIL lines)" % (len(fails) - 40))
    for k in sorted(("cmt_%s_%s" % (r, b)) for r in ("PC1", "PC2")
                    for b in ("scanless", "nterm", "stretch", "whole", "masked")):
        cmts.setdefault(k, 0)
    print("G2CJOIN %s %s %s" % (a.tag, " ".join("%s=%d" % kv for kv in reach.items()),
                                " ".join("%s=%d" % kv for kv in sorted(cmts.items()))))
    print("checks passed: %d" % passed[0])
    print("checks failed: %d" % len(fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
