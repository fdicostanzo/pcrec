"""For each artifact's rx_search (or rx__find) forward loop: the entry handoff (req-byte memchr)
and the state-0 in-scan skip (a memchr byte or the can_begin_match table's byte count).
Reports whether the in-scan skip is on a DIFFERENT, wider byte set than the handoff.
usage: python3 -I skipfacts.py ART.c..."""
import re, sys

for path in sys.argv[1:]:
    t = open(path).read()
    name = path.split("/")[-1]
    h = re.search(r"handoff_position = \(\{ const void \*\w+ = [^;]*?memchr\(subject \+ search_from, (\d+)", t)
    hand = h.group(1) if h else "-"
    # first forward loop's state-0 skip
    fwd = t[t.find("FORWARD SCAN: where"):] if "FORWARD SCAN: where" in t else ""
    fwd = fwd[:fwd.find("\n}\n")]
    skip = "-"
    m = re.search(r"forward_state == 0 && last_accept_position == \(size_t\)-1\) \{(.*?)\n        \}", fwd, re.S)
    if m:
        body = m.group(1)
        mm = re.search(r"memchr\(subject \+ scan_position, (\d+)", body)
        if mm:
            skip = "memchr(%s)" % mm.group(1)
        elif "rx_can_begin_match" in body:
            cb = re.search(r"static const unsigned char rx_can_begin_match\[256\] = \{(.*?)\};", t, re.S)
            vals = [int(x) for x in re.findall(r"\d+", cb.group(1))] if cb else []
            bs = [i for i, v in enumerate(vals) if v]
            skip = "table(%d bytes: %s)" % (len(bs), ",".join(map(str, bs[:8])))
        else:
            skip = "other"
    edge = len(re.findall(r"\[OPT-5\] SCAN EDGE", fwd))
    prime = re.search(r"forward_prime_position = handoff_position > (\d+)", fwd)
    print("%s\thandoff=%s\tstate0_skip=%s\tscan_edges=%d\tprime_W=%s" %
          (name, hand, skip, edge, prime.group(1) if prime else "-"))
