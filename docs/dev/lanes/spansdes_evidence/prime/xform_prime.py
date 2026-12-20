#!/usr/bin/env python3
"""spansdes priming-walk probe: hand-edit arms of the EMITTED rx.c of `(?<!x{300})c+`
(flipspike/spanspike's method: a mechanical text edit, answer-checked against T).
Arms: T today; S the sync scan (reverse skip over STAY = {x}) as an 8-byte SWAR; J the row walk over
the run replaced by one lookup (the prime machine's row after L bytes of the run's one class, from the
sync row: valid because every byte between the sync stop and `at` is a non-sync byte, and here every
non-sync byte is prime class 1); SJ both.
Usage: xform_prime.py IN.c OUTDIR"""
import sys, os
src = open(sys.argv[1]).read()
SYNC = "    while (position > low && !rx_prime_fwd_sync[subject[position - 1]]) position--;\n"
WALK = ("    for (; position < at; position++)\n"
        "        row = rx_prime_fwd_next[row * 2 + rx_prime_fwd_class[subject[position]]];\n")
assert src.count(SYNC) == 1 and src.count(WALK) == 1
SWAR = ("    while (position - low >= 8) {\n"
        "        uint64_t w; memcpy(&w, subject + position - 8, 8);\n"
        "        uint64_t d = w ^ 0x7878787878787878ull;\n"
        "        if (d) { position -= (size_t)(__builtin_clzll(d) >> 3); goto sync_done; }\n"
        "        position -= 8;\n"
        "    }\n"
        "    while (position > low && !rx_prime_fwd_sync[subject[position - 1]]) position--;\n"
        "  sync_done:;\n")
JUMP = ("    { static short jt[301]; static int jt_ok; if (!jt_ok) { unsigned r = 0; jt[0] = 0;\n"
        "        for (int L = 1; L <= 300; L++) { r = rx_prime_fwd_next[r * 2 + 1]; jt[L] = (short)r; } jt_ok = 1; }\n"
        "      if (row == 0) { row = (unsigned)jt[at - position]; position = at; } }\n" + WALK)
hdr = "#include <stdint.h>\n#include <string.h>\n"
arms = {"T": src, "S": src.replace(SYNC, SWAR), "J": src.replace(WALK, JUMP),
        "SJ": src.replace(SYNC, SWAR).replace(WALK, JUMP)}
for k, v in arms.items():
    open(os.path.join(sys.argv[2], f"pw_{k}.c"), "w").write(hdr + v)
