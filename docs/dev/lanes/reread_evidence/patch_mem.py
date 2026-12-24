#!/usr/bin/env python3
"""patch_mem.py IN.c OUT.c -- put scanmem.h's memory into one emitted artifact's forward and reverse scans.
Exit 3 with a reason where the scan is of a form the prototype does not take."""
import re, sys


def loops_bound(text, var, frm, to):
    """`frm` -> `to` in the run loops (the stay and edge skips), which may stop early without harm. A COUNTED run may not (cut
    short it leaves a state that never was): it keeps its bound, passes the mark, and the mark is taken where it ends."""
    out, block = [], []
    def flush():
        one = "\n".join(block)
        ok = "scan_run_length" not in one
        out.extend(l.replace(frm, to) if ok and ("while (" in l or l.lstrip().startswith("if (%s_state ==" % var)) else l for l in block)
        block.clear()
    for l in text.split("\n"):
        if re.match(r" *(else )?if \(%s_state == " % var, l): flush()
        block.append(l)
    flush()
    return "\n".join(out)


def patch_attempt(c):
    """The attempt scan: every attempt lays marks, so a later attempt that meets one in the same state has its answer."""
    i = c.index("    for (start = "); j = c.index("\nrx_dead: __attribute__((unused));\nrx_done:\n", i)
    e = c.index("    return 0;\n}\n", j)
    body, tail = c[i:j], c[j:e]
    o = "        size_t last_accept_position = (size_t)-1;\n"
    if body.count(o) != 1 or "accept_cell" in body: return None, "attempt shape"
    k = body.index(o) + len(o)
    head, st = body[:k], body[k:]
    parts = re.split(r"(?m)^(rx_s(\d+): __attribute__\(\(unused\)\);\n)", st)
    out, ids = parts[0], []
    for lab, n, txt in zip(parts[1::3], parts[2::3], parts[3::3]):
        a = "        if (scan_position >= subject_length) goto rx_done;\n"
        m = re.search(r"        if \(scan_position == subject_length\) \{\n((?:            .*\n)*?)        \}\n", txt)
        go = "att_state = %s; goto rx_mark;" % n
        if txt.count(a) == 1: txt = txt.replace(a, "        if (scan_position >= scan_stop) { %s }\nrx_r%s:;\n" % (go, n))
        elif m: txt = txt[:m.start()] + "        if (scan_position >= scan_stop) {\n            if (scan_position < subject_length) { %s }\n%s        }\nrx_r%s:;\n" % (go, m[1], n) + txt[m.end():]
        else: return None, "attempt state without an end test"
        out += lab + txt; ids.append(int(n))
    if not ids or ids != list(range(len(ids))): return None, "attempt states"
    d = "    static const void *const rx_resume[] = { %s };\n    size_t sm_land; unsigned att_state;\n" % ", ".join("&&rx_r%d" % n for n in ids)
    mk = ("\nrx_mark:\n        if (scan_position >= subject_length) goto rx_done;\n        { int merged = 1; do { unsigned forward_state = att_state; SM_FWD_MARK(subject_length, sm_land) merged = 0; } while (0);\n"
          "          if (merged) goto rx_done; }\n        goto *rx_resume[att_state];")
    # an attempt sets one bound; the rest is set up at its first mark, 64 bytes in, which most attempts never see
    d += "    SM_FWD_VARS;\n"
    head += "        sm_armed = 0; SM_FWD_AT(start, subject_length);\n"
    mk = mk.replace("        { int merged", "        if (!sm_armed) sm_land = start;\n        { int merged")
    tail = tail.replace("rx_done:\n", "rx_done:\n        SM_FWD_CLOSE(sm_land)\n", 1)
    return '#include "scanmem.h"\n' + c[:i] + d + head + out + mk + tail + c[e:], None


def patch(c):
    if "    for (start = " in c and "rx_targets_0" in c: return patch_attempt(c)
    i = c.find("    size_t scan_position = search_from;\n    size_t last_accept_position = (size_t)-1;\n")
    if i < 0: return None, "no table-driven forward scan"
    j = c.find("    if (last_accept_position == (size_t)-1) return 0;\n", i)
    f = c[i:j]
    if j < 0 or "rx_forward_step(" not in f: return None, "no forward step"
    if "accept_cell" in f or "forward_dist" in f: return None, "accepts at a distance"
    land = "landing_position" if "landing_position" in f else "sm_land"
    a = f.index("    for (;;) {\n") + len("    for (;;) {\n")
    head, loop = f[:a], f[a:]
    op = ("    size_t sm_land = search_from;\n" if land == "sm_land" else "") + "    SM_FWD_OPEN(search_from, subject_length);\n"
    s = re.search(r"    rx_forward_state forward_state = .*;\n", head)      # before a seeded jump into the loop
    if not s: return None, "no forward state"
    head = head[:s.end()] + op + head[s.end():]
    mark = "SM_FWD_MARK(subject_length, %s)" % land
    # the start search (state 0, nothing accepted) keeps the subject's end; its no-candidate exits end the scan
    m = re.search(r"        if \(forward_state == \w+ && last_accept_position == \(size_t\)-1\) \{\n(?:            .*\n)*?        \}\n", loop)
    if m:
        s = m[0].replace("return 0;", "goto sm_done;")
        lines = s.split("\n")                       # head, body.., "        }", ""
        k = 2 if "skip_from" in lines[1] else 1
        if '#define RX_ENGINE "vm"' in c:            # only a VM asks for the same candidate twice
            s = "\n".join(lines[:k] + ["            size_t sm_at = scan_position;", "            if (sm_mem.s0 <= sm_at && sm_at <= sm_mem.s1) scan_position = sm_mem.s1;"]
                          + lines[k:-2] + ["            if (!(sm_mem.s0 <= sm_at && sm_at <= sm_mem.s1)) { sm_mem.s0 = sm_at; sm_mem.s1 = scan_position; }"] + lines[-2:])
        pre, post = loop[:m.start()], loop[m.end():]
    else:
        if "return 0" in loop or "memchr" in loop: return None, "start search of another shape"
        pre, s, post = "", "", loop
    pre, post = (loops_bound(x, "forward", "subject_length", "scan_stop") for x in (pre, post))
    loop = pre + s + post
    if "return 0" in loop: return None, "an exit inside the scan"
    # the mark's test stands just before the end test, after the skips, which stop at the mark
    ends = [x for x in ("        if (scan_position >= subject_length) break;\n", "        if (scan_position >= subject_length) {\n") if x in loop]
    if len(ends) != 1 or loop.count(ends[0]) != 1: return None, "loop end"
    # one test a step, as before: the scan's bound is the next mark, and the end of the subject is told behind it
    m = re.search(re.escape(ends[0].rstrip("\n")) + r"(?:\n(?:            .*\n)+        \})?", loop)
    end = m[0].replace("if (scan_position >= subject_length)", "else", 1).lstrip()
    loop = loop[:m.start()] + "        if (scan_position >= scan_stop) {\n        if (scan_position < subject_length) %s\n        %s\n        }" % (mark, end) + loop[m.end():]
    c = c[:i] + head + loop + ("sm_done:;\n" if "sm_done" in loop else "") + "    SM_FWD_CLOSE(%s)\n" % land + c[j:]
    r = c.find("        rx_reverse_state reverse_state = ", i)
    if r >= 0 and '#define RX_ENGINE "vm"' in c:   # only a VM asks again about an end it has seen; a find-all's reverse passes are disjoint
        b = c.index("        for (;;) {\n", r); e = c.index("\n        }\n", b) + len("\n        }\n")
        v = c[b:e]
        if v.count("if (rx_reverse_is_dead(reverse_state)) break;") != 1: return None, "reverse loop"
        v = loops_bound(v, "reverse", "search_from", "rewind_stop")
        v = v.replace("if (rx_reverse_is_dead(reverse_state)) break;", "if (rx_reverse_is_dead(reverse_state)) { SM_REV_PUT() break; }")
        ends = [x for x in ("            if (rewind_position <= search_from) break;\n", "            if (rewind_position <= search_from) {\n") if x in v]
        if len(ends) != 1 or v.count(ends[0]) != 1: return None, "reverse loop end"
        v = v.replace(ends[0], "            if (rewind_position <= rewind_stop && rewind_position > search_from) SM_REV_MARK(search_from)\n" + ends[0])
        k = c.index("\n", r) + 1                       # opened before a jump into the loop, which a finished pass must not take
        c = c[:k] + "        SM_REV_OPEN(search_from);\n" + c[k:b].replace("        goto ", "        if (!sm_over) goto ") + "        if (!sm_over) " + v.lstrip() + c[e:]
    return '#include "scanmem.h"\n' + c, None


if __name__ == "__main__":
    out, why = patch(open(sys.argv[1], encoding="latin1").read())
    if why: print("patch_mem: not taken: " + why); sys.exit(3)
    open(sys.argv[2], "w", encoding="latin1").write(out)
