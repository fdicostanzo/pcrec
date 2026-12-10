"""patch_reentry.py IN.c OUT.c B [memchr:BYTE] : EXPERIMENT ONLY. Hand-patches an emitted --harness=product
artifact whose entry is the req-run handoff (`rx_reqrun`, K = -B, B >= 0) to carry fix B's
in-scan PRIMED handoff re-entry with NO S0-IS-FRESH guard: at the forward scan's state-0 point
(not the entry position), the run's least hit at or after max(0, pos - B), the move to hit + B
where it is ahead, the priming walk over the window before the landing, the reseed from the
start-index column. The skip block below it runs unchanged. With `memchr:BYTE` (an entry whose
handoff is a single req byte at K = 0, B must be 0) the hit is `memchr` for BYTE instead."""
import re, sys
src, dst, B = sys.argv[1], sys.argv[2], int(sys.argv[3])
mc = int(sys.argv[4].split(":")[1]) if len(sys.argv) > 4 else None
assert mc is None or B == 0
t = open(src).read()
m = re.search(r"for \(size_t forward_prime_position = handoff_position > (\d+) \? handoff_position - \1 : 0; forward_prime_position < handoff_position; forward_prime_position\+\+\)\n\s+forward_prime_row = rx_prime_fwd_next\[forward_prime_row \* (\d+) \+", t)
Wb, K = int(m.group(1)), int(m.group(2))
m2 = re.search(r"rx_forward_primed_seed_state\[forward_prime_row \* (\d+) \+", t); NF = int(m2.group(1))
old = "        if (forward_state == 0 && last_accept_position == (size_t)-1) {\n"
assert t.count(old) == 1
hit = ("            size_t u3h = rx_reqrun(subject, subject_length, scan_position >= %d ? scan_position - %d : 0);\n" % (B, B)
       if mc is None else
       "            const void *u3q = memchr(subject + scan_position, %d, subject_length - scan_position);\n"
       "            size_t u3h = u3q ? (size_t)((const unsigned char *)u3q - subject) : subject_length;\n" % mc)
new = ("        if (forward_state == 0 && last_accept_position == (size_t)-1 && scan_position != handoff_position) {\n"
       + hit +
       ("            if (u3h >= subject_length) return 0;\n"
        "            if (u3h + %d > scan_position) {\n"
        "                size_t u3l = u3h + %d; unsigned u3r = 0;\n"
        "                for (size_t u3p = u3l > %d ? u3l - %d : 0; u3p < u3l; u3p++)\n"
        "                    u3r = rx_prime_fwd_next[u3r * %d + rx_prime_fwd_class[subject[u3p]]];\n"
        "                scan_position = u3l; u3_moves++;\n"
        "                forward_state = rx_forward_primed_seed_state[u3r * %d + rx_forward_byte_class[subject[u3l - 1]]];\n"
        "            }\n"
        "        }\n" % (B, B, Wb, Wb, K, NF))) + old
t = "#define U3_MOVES 1\nstatic unsigned long u3_moves;\n" + t
open(dst, "w").write(t.replace(old, new))
print("patched: B=%d window=%d prime classes=%d forward classes=%d" % (B, Wb, K, NF))
