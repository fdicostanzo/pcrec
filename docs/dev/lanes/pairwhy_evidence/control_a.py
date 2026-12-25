"""control_a.py -- cell A's cause, forced both ways. L = the byte where BEFORE hands over, S = where AFTER does (handoff.txt).
  after@L   AFTER, its first search told to go on past every hit before L      before@S  BEFORE, its first search stopped at S
  auto      the automaton alone from byte 0 (the same code in both arms)"""
import common as c, ctr, variant as v
cl, f = c.cell(*c.A); a, b = cl[3]; L, S = 109917, 6096
LINE = "size_t handoff_position = rx_reqrun(subject, subject_length, search_from);"
late = lambda s: v.rep(s, LINE, LINE + " while (handoff_position < %d) handoff_position = rx_reqrun(subject, subject_length, handoff_position + 1);" % L)
early = lambda s: v.rep(s, LINE, "size_t handoff_position = search_from ? rx_reqrun(subject, subject_length, search_from) : (rx_reqrun(subject, %d, 0), %d);" % (S, S))
auto = lambda s: v.rep(s, LINE, "size_t handoff_position = search_from;")
X = [a, b, a, v.make(b, "late", late), v.make(a, "early", early), v.make(a, "auto", auto), v.make(b, "auto", auto)]; N = ["before", "after", "before'", "after@L", "before@S", "auto(b)", "auto(a)"]
for _ in range(3):
    R = ctr.read(X, f, 9); print("cycles over before: " + "  ".join("%s %.3f" % (n, r["cycles:u"] / R[0]["cycles:u"]) for n, r in zip(N, R)) + " | instructions " + " ".join("%.0f" % r["instructions:u"] for r in R), flush=True)
