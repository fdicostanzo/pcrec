"""patch5.py (u3bdfix2: patch4.py with pin/pinb searched at the row's own signed offset; patch4.py was u3bdplan: patch3.py with the primed reseed through 3d-A's emitted walk `rx_prime_fwd`, today's tree)
patch3.py IN.c OUT.c MODE ARGS... [--retest replay|plain|class|none] [--utf] [--seeded] [--noreseed] [--walk]
u3fixd3 prototype of 3d-B REVISION 12.2 (derived from r201 soundB's patch2.py, same landing modes).

Inserts the row's block where the build emits the NEXT block: in the generic path after the loop's top
accept statement (plain order) or at the loop top (by-class / viewed order); or, where the forward
start state `s0` is a scan-edge HEAD, on the edge path after its replayed accept probe (scan-edge entry
shape) -- emit_dfa.c's `s0head` placement.

--retest replay (REVISION 12.2's rule [r201 B-7]): after a MOVED landing's reseed, REPLAY the loop's own
    top accept statement (axis E's `emit_top`, scalar-plain only) verbatim; where the loop has none
    (by-class, scalar-viewed: the loop itself tests the accept at the landing after the block), emit
    nothing.
--retest plain : REVISION 12.1's literal text (the plain table, every loop shape) -- r201 B-7's bug.
--retest class : r201 soundB's control (by-class read at cls(s[L]) when L < n).
--noreseed     : the landing is the bare assignment (r201 B-8's bug: `pf_emit_ofs_land`'s own guard).
MODES as patch2.py: hand K | memchr BYTE K | pin O HEX | pinb O HEX."""
import re, sys
a = sys.argv[1:]
src, dst, mode = a[0], a[1], a[2]
retest = "replay"; utf = "--utf" in a; seeded = "--seeded" in a or "--unseeded" in a; unseeded = "--unseeded" in a; walk = "--walk" in a
if "--retest" in a: retest = a[a.index("--retest") + 1]
t = open(src).read()
Wb = NP = NF = 0
if not seeded:
    # u3bdplan: since 3d-A the priming is ONE emitted walk `rx_prime_fwd(subject, n, at)` (SYNC-PRIME, FOLD);
    # 3d-B's reseed text calls it at the landing, exactly as REVISION 12.2 writes it.
    if "rx_prime_fwd(subject, subject_length, " not in t: sys.exit("no 3d-A priming walk")
    NF = int(re.search(r"rx_forward_primed_seed_state\[forward_prime_row \* (\d+) \+", t).group(1))
    Wb = int(re.search(r"size_t low = at > (\d+) \? at - \1 : 0", t).group(1))
# the forward scan loop
i0 = t.index("rx_forward_state forward_state = ")
loop = t.index("    for (;;) {\n", i0) + len("    for (;;) {\n")
TOPRE = re.compile(r"        (if \(rx_forward_accepts\([^\n]*\) last_accept_position = scan_position;\n|\{ unsigned accept_cell = rx_forward_accepts\([^\n]*\n[^\n]*\n)")
mtop = TOPRE.match(t, loop)
top_stmt = mtop.group(0) if mtop else None
init = t[i0:t.index(";", i0)]          # `rx_forward_state forward_state = <N>` or `... ? <seed> : <N>`
m_s0 = re.search(r"(?:= |: )(\d+)$", init)
s0 = int(m_s0.group(1)) if m_s0 else 0
m0 = re.search(r"if \(forward_state == %d && last_accept_position == \(size_t\)-1\) \{\n" % s0, t[i0:])
# s0 a scan-edge head?  (its edge `if (forward_state == 0 && scan_position < subject_length` sits after the edge label)
le = t.find("      rx_forward_scan_edge:;\n", i0)
s0head = le >= 0 and re.search(r"\n        if \(forward_state == %d && scan_position < subject_length" % s0, t[le:t.find("goto rx_forward_scan_views;", le)]) is not None
if s0head:
    j = le + len("      rx_forward_scan_edge:;\n")
    me = TOPRE.match(t, j)
    if me: j = me.end()
    shape = "edge-entry"
else:
    j = mtop.end() if mtop else loop
    shape = "plain" if mtop else ("viewed" if "rx_forward_is_accepting_by_class" not in t[i0:i0 + 6000] else "by-class")
I = "            "
if mode in ("hand", "memchr"):
    K = int(a[3]) if mode == "hand" else int(a[4])
    if mode == "hand":
        hit = I + "size_t u3f = (ptrdiff_t)scan_position + (%d) < 0 ? 0 : scan_position + (%d);\n" % (min(K, 0), min(K, 0)) + \
              I + "size_t u3h = u3f < subject_length ? rx_reqrun(subject, subject_length, u3f) : subject_length;\n"
    else:
        B = int(a[3])
        hit = I + "size_t u3f = (ptrdiff_t)scan_position + (%d) < 0 ? 0 : scan_position + (%d);\n" % (min(K, 0), min(K, 0)) + \
              I + "const void *u3q = u3f < subject_length ? memchr(subject + u3f, %d, subject_length - u3f) : 0;\n" % B + \
              I + "size_t u3h = u3q ? (size_t)((const unsigned char *)u3q - subject) : subject_length;\n"
    body = hit + I + "if (u3h >= subject_length) return 0;\n" + \
        I + "size_t u3l = (ptrdiff_t)u3h - (%d) < 0 ? 0 : u3h - (%d);\n" % (K, K)
    if utf: body += I + "while (u3l < subject_length && (subject[u3l] & 0xC0) == 0x80) u3l++;\n"
    body += I + "if (u3l > subject_length) return 0;\n"
    body += I + "if (u3l > scan_position) {\n" + I + "    U3_LAND\n" + I + "}\n"
elif mode in ("pin", "pinb"):
    # u3bdfix2 (r207 U3BD-6 (a)): the run is searched at the ROW'S OWN OFFSET O = the handoff K (signed),
    # from scan_position + O clamped at 0, and the landing is the start that run pins (match - O); a
    # landing past n is no landing. patch4.py searched at O = 0 on every row, a G-violating model on K > 0.
    O = int(a[3]); run = bytes.fromhex(a[4]); R = len(run)
    rc = "".join("\\x%02x" % c for c in run)
    body = I + "size_t u3l = (size_t)-1; { ptrdiff_t u3o_ = (ptrdiff_t)scan_position + (%d); size_t u3o = u3o_ < 0 ? 0 : (size_t)u3o_;\n" % O + \
        I + "  const unsigned char *u3m = u3o + %d <= subject_length ? memmem(subject + u3o, subject_length - u3o, \"%s\", %d) : 0;\n" % (R, rc, R) + \
        I + "  if (u3m) { size_t u3c = (size_t)((ptrdiff_t)(u3m - subject) - (%d)); if (u3c <= subject_length) u3l = u3c; } }\n" % O
    if mode == "pin":
        body += I + "if (u3l == (size_t)-1) return 0;\n" + I + "if (u3l != scan_position) {\n" + I + "    U3_LAND\n" + I + "}\n"
    else:
        body += I + "if (u3l != (size_t)-1) { if (u3l != scan_position) {\n" + I + "    U3_LAND\n" + I + "} }\n" + \
            I + "else if (scan_position + 1 < subject_length) { u3l = subject_length - 1; u3_fb++;\n" + I + "    U3_LAND\n" + I + "}\n"
else:
    sys.exit("mode?")
if unseeded:
    land = "scan_position = u3l; u3_moves++;\n"
elif seeded:
    land = "scan_position = u3l; u3_moves++;\n" + I + "    forward_state = u3l ? rx_forward_seed_state[rx_forward_byte_class[subject[u3l - 1]]] : 0;\n"
else:
    land = ("scan_position = u3l; u3_moves++;\n"
            + I + "    forward_state = u3l ? rx_forward_primed_seed_state[rx_prime_fwd(subject, subject_length, u3l) * %d + rx_forward_byte_class[subject[u3l - 1]]] : %d;\n" % (NF, s0))
if "--noreseed" in a:
    land = "scan_position = u3l; u3_moves++;\n"
if walk:
    land = ("if (u3l - scan_position < %d) { while (scan_position < u3l) forward_state = rx_forward_step(rx_forward_next_state, forward_state, rx_forward_byte_class[subject[scan_position++]]); u3_fb++; } else { " % Wb) + land + I + "    }\n"
ACC = "rx_forward_accepts(rx_forward_is_accepting, forward_state)"
if retest == "replay":
    if top_stmt:   # the loop's own top statement, verbatim, at the landing (scan_position == u3l)
        land += "".join(I + "    " + ln.strip() + "\n" for ln in top_stmt.splitlines()) + I + "    u3_rt++;\n"
elif retest == "plain":
    land += I + "    if (%s) { last_accept_position = u3l; u3_rt++; }\n" % ACC
elif retest == "class":
    land += I + "    if (u3l < subject_length ? rx_forward_accepts_class(rx_forward_is_accepting_by_class, forward_state, rx_forward_byte_class[subject[u3l]]) : %s) { last_accept_position = u3l; u3_rt++; }\n" % ACC
body = body.replace("U3_LAND\n", land)
new = "        if (forward_state == %d && last_accept_position" % s0 + " == (size_t)-1) {\n" + body + "        }\n"
t = t[:j] + new + t[j:]
hdr = "#define _GNU_SOURCE\n#include <string.h>\n#define U3_MOVES 1\nstatic unsigned long u3_moves, u3_rt, u3_fb;\n"
open(dst, "w").write(hdr + t)
print("patched %s shape=%s window=%d NP=%d NF=%d retest=%s top=%s" % (mode, shape, Wb, NP, NF, retest, "yes" if top_stmt else "no"))
