"""patchD.py IN.c OUT.c [--keep-accept|--skip-accept] : u3fixd3 prototype of 3d-D's elision, FORCED (the fact
taken true on every handoff-entry forward scan that has a NEXT block: S-NEW-9's plant shape).

At the handoff entry (the forward scan whose position starts at `handoff_position`), after the state's
initialiser and any `seeded straight onto a scan-edge head` dispatch, insert
    [--keep-accept: the loop's own top accept statement, replayed verbatim]   (REVISION 12.2 [r201 D-2])
    goto u3d_past;
and put `u3d_past:;` right after the NEXT block (`if (forward_state == 0 && last_accept_position == (size_t)-1) {..}`),
wherever the build emitted it (generic loop top, or the scan-edge path where `s0` is a head; there the
entry's `goto rx_forward_scan_edge;` is REPLACED, as r199 ENTRYCD-7 (d) describes).
--skip-accept: no replay (r201 D-2's modeled text: the accept check jumped over)."""
import re, sys
src, dst = sys.argv[1], sys.argv[2]
keep = "--skip-accept" not in sys.argv
t = open(src).read()
i0 = t.find("    size_t scan_position = handoff_position;\n")
if i0 < 0: sys.exit("no handoff entry")
si = t.index("rx_forward_state forward_state = ", i0)
loop = t.index("    for (;;) {\n", si)
end = t.index("\n    }\n", loop)            # the loop's close at 4 spaces
mb = re.compile(r"        if \(forward_state == \d+ && last_accept_position == \(size_t\)-1\) \{\n").search(t, loop, end)
if not mb: sys.exit("no NEXT block")
b = mb.start()
# the block's end: the first line "        }\n" at 8 spaces after b
be = t.index("\n        }\n", b) + len("\n        }\n")
TOPRE = re.compile(r"        (if \(rx_forward_accepts\([^\n]*\) last_accept_position = scan_position;\n|\{ unsigned accept_cell = rx_forward_accepts\([^\n]*\n[^\n]*\n)")
le = t.find("      rx_forward_scan_edge:;\n", loop, end)
onedge = le >= 0 and le < b
if onedge:
    m = TOPRE.match(t, le + len("      rx_forward_scan_edge:;\n"))
else:
    m = TOPRE.match(t, loop + len("    for (;;) {\n"))
top = m.group(0) if m else ""
entry = ("    " + top.strip().replace("\n", "\n    ") + "\n" if (keep and top) else "") + "    goto u3d_past;\n"
t = t[:be] + "      u3d_past:;\n" + t[be:]
carries = t.find("    goto rx_forward_scan_edge;   // the start state carries a scan edge\n", si, loop)
if carries >= 0:
    t = t[:carries] + entry + t[carries + len("    goto rx_forward_scan_edge;   // the start state carries a scan edge\n"):]
    shape = "edge-entry"
else:
    t = t[:loop] + entry + t[loop:]
    shape = "plain" if top and not onedge else ("edge-path" if onedge else "viewed/by-class")
open(dst, "w").write(t)
print("patchedD shape=%s top=%s keep=%s" % (shape, "yes" if top else "no", keep))
