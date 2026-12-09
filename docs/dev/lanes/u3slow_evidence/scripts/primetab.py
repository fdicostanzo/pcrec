"""Parse an artifact's priming tables (rx_prime_fwd_class / rx_prime_fwd_next) and the
prime loop's width, and report the facts a priming shortcut would rely on:
 - W (the loop's look-back width), rows, classes
 - SYNC classes: a class c whose column next[r][c] is the same row for every r
   (after such a byte the prime row no longer depends on earlier bytes)
 - single-class (every byte one class: the row depends on the count k only)
usage: python3 -I primetab.py ART.c..."""
import re, sys

def arr(text, name):
    m = re.search(r"static const (?:unsigned )?(?:char|short|int) %s\[(\d+)\] = \{(.*?)\};" % name, text, re.S)
    if not m:
        return None
    return [int(x) for x in re.findall(r"\d+", m.group(2))]

for path in sys.argv[1:]:
    t = open(path).read()
    cls = arr(t, "rx_prime_fwd_class")
    nxt = arr(t, "rx_prime_fwd_next")
    if cls is None:
        print("%s\tno-prime" % path.split("/")[-1]); continue
    ncls = max(cls) + 1
    rows = len(nxt) // ncls
    w = re.search(r"forward_prime_position = handoff_position > (\d+)", t) or \
        re.search(r"_prime_position = \w+ > (\d+)", t)
    W = int(w.group(1)) if w else -1
    sync = [c for c in range(ncls) if len({nxt[r * ncls + c] for r in range(rows)}) == 1]
    sync_bytes = sum(1 for b in range(256) if cls[b] in sync)
    nloops = len(re.findall(r"for \(size_t \w+_prime_position", t))
    print("%s\tW=%d\trows=%d\tclasses=%d\tsync_classes=%s\tsync_bytes=%d/256\tsingle_class=%s\tprime_loops=%d"
          % (path.split("/")[-1], W, rows, ncls, sync, sync_bytes, ncls == 1, nloops))
