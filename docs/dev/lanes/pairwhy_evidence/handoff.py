"""handoff.py -- cell A: where each arm's first search (rx_reqrun) hands the text to the automaton, and how often it is entered."""
import subprocess
import common as c, variant as v
cl, f = c.cell(*c.A)
def e(s):
    s = v.rep(s, "size_t handoff_position = rx_reqrun(subject, subject_length, search_from);", 'size_t handoff_position = rx_reqrun(subject, subject_length, search_from); fprintf(stderr, "enter %zu handoff %zu of %zu\\n", search_from, handoff_position, subject_length);')
    return s
for n, x in zip(("before", "after"), cl[3]):
    r = subprocess.run([v.make(x, "ho", e), f, "0"], capture_output=True, text=True); print(n, r.stdout.strip(), "|", len(r.stderr.split("\n")) - 1, "entries:", r.stderr.replace("\n", "; ")[:400])
