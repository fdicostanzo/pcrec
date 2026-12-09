"""EXPERIMENT ONLY (no compiler change): hand-patch an EMITTED lever artifact to test two fix
hypotheses, then the patched C is measured like any other artifact.

  --sync   SYNC-PRIME: replace each priming walk `for (p = h>W ? h-W : 0; p < h; p++) row = next[row*K + cls[s[p]]]`
           by: scan BACK from h for the latest byte whose class is SYNCHRONIZING (its column of the prime
           table is one row for every row), start the walk just after it from that row; a prime machine with
           ONE class (a pure counter) takes row = after[min(h-lo, W)] in O(1).  Same row, by construction.
  --rehand RE-HANDOFF: the forward scan's state-0 skip (`forward_state == 0 && last_accept_position == -1`)
           restarts the search at scan_position (search_from = scan_position; goto the function's top), so
           the entry's own handoff (req byte / req run memchr) + prime + seed replaces the in-scan skip.
           Valid because state 0 with no accept recorded = nothing pending (S3.1: a fresh search from there
           gives the same leftmost answer; the prime reconstructs the look-behind context).
usage: python3 -I patch.py IN.c OUT.c [--sync] [--rehand]"""
import re, sys

src, dst = sys.argv[1], sys.argv[2]
opts = set(sys.argv[3:])
t = open(src).read()

def arr(name):
    m = re.search(r"static const (?:unsigned )?(?:char|short|int) %s\[(\d+)\] = \{(.*?)\};" % name, t, re.S)
    return [int(x) for x in re.findall(r"-?\d+", m.group(2))]

if "--sync" in opts:
    cls = arr("rx_prime_fwd_class"); nxt = arr("rx_prime_fwd_next")
    K = max(cls) + 1; rows = len(nxt) // K
    sync = {c: nxt[c] for c in range(K) if len({nxt[r * K + c] for r in range(rows)}) == 1}
    syncrow = [sync.get(cls[b], -1) for b in range(256)]
    W = None
    loop = re.compile(r"for \(size_t (\w+)_prime_position = (\w+) > (\d+) \? \2 - \3 : 0; \1_prime_position < \2; \1_prime_position\+\+\)\n(\s+)(\w+)_prime_row = rx_prime_fwd_next\[\5_prime_row \* (\d+) \+ rx_prime_fwd_class\[subject\[\1_prime_position\]\]\];")
    def rep(m):
        pfx, h, w, ind, rowv, k = m.group(1), m.group(2), int(m.group(3)), m.group(4), m.group(5), m.group(6)
        if K == 1:
            return ("{ size_t u3_k = %s > %d ? %d : %s; %s_prime_row = rx_u3_after[u3_k]; }" % (h, w, w, h, rowv))
        return ("{ size_t u3_lo = %s > %d ? %s - %d : 0, u3_p = %s;\n"
                "%s  while (u3_p > u3_lo && rx_u3_syncrow[subject[u3_p - 1]] < 0) u3_p--;\n"
                "%s  if (u3_p > u3_lo) %s_prime_row = (unsigned)rx_u3_syncrow[subject[u3_p - 1]];\n"
                "%s  for (size_t %s_prime_position = u3_p; %s_prime_position < %s; %s_prime_position++)\n"
                "%s    %s_prime_row = rx_prime_fwd_next[%s_prime_row * %s + rx_prime_fwd_class[subject[%s_prime_position]]]; }"
                % (h, w, h, w, h, ind, ind, rowv, ind, pfx, pfx, h, pfx, ind, rowv, rowv, k, pfx))
    t, n = loop.subn(rep, t)
    assert n > 0, "no prime loop"
    m = re.search(r"_prime_position = \w+ > (\d+)", open(src).read()); W = int(m.group(1))
    after = [0]
    for _ in range(W):
        after.append(nxt[after[-1] * K + 0])
    decl = ("static const short rx_u3_syncrow[256] = {%s};\n" % ",".join(map(str, syncrow)) +
            "static const short rx_u3_after[%d] = {%s};\n" % (W + 1, ",".join(map(str, after))))
    t = t.replace("#define rx_VALID_LB", decl + "#define rx_VALID_LB", 1) if "#define rx_VALID_LB" in t else \
        re.sub(r"(static const (?:unsigned )?(?:char|short|int) rx_prime_fwd_next\[\d+\] = \{.*?\};\n)", lambda mm: mm.group(1) + decl, t, count=1, flags=re.S)
    print("sync: K=%d rows=%d sync_classes=%s loops=%d" % (K, rows, sorted(sync), n))

if "--rehand" in opts:
    # the function holding the forward scan with the handoff: rx__find if present, else rx_search
    fn = "rx__find" if re.search(r"int rx__find\(", t) else "rx_search"
    head = re.search(r"(int %s\(const unsigned char \*subject, size_t subject_length, size_t search_from, ptrdiff_t \(\*capture_spans\)\[2\]\)\n\{\n)" % fn, t)
    assert head
    t = t[:head.end()] + "rx_u3_restart:;\n" + t[head.end():]
    start = t.find("FORWARD SCAN: where", head.end())
    blk = re.compile(r"(if \(forward_state == 0 && last_accept_position == \(size_t\)-1\) \{)(.*?)(\n        \})", re.S)
    m = blk.search(t, start)
    nxt = t.find("\n}\n", start)
    if m and m.start() < nxt:
        t = t[:m.start()] + m.group(1) + "\n            if (scan_position != handoff_position) { search_from = scan_position; goto rx_u3_restart; }" + m.group(2) + m.group(3) + t[m.end():]
        print("rehand: %s patched (state-0 skip block)" % fn)
    else:
        # no state-0 skip in this scan (DFA_PREFILTER none): hook the loop head instead
        loop = t.find("    for (;;) {\n", start)
        assert 0 < loop < nxt
        ins = loop + len("    for (;;) {\n")
        t = t[:ins] + "        if (forward_state == 0 && last_accept_position == (size_t)-1 && scan_position != handoff_position) { search_from = scan_position; goto rx_u3_restart; }\n" + t[ins:]
        print("rehand: %s patched (loop head, no skip block)" % fn)

open(dst, "w").write(t)
