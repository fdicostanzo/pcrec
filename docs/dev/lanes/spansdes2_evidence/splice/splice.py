"""spansdes2 SPLICE (r259 FORMS.md method): replace ONE emitted skip loop of a real pcrec artifact by a rev 1 form's
text (spans_design.md rev 1, "The forms"), with the bound stated the rev 1 way, and check the replaced loop's set is
the one the form assumes (read from the artifact's own table: no pcrec internals).

  splice.py pair-view ARTIFACT OUT   every forward VIEW stay loop
        `while ((scan_position + 1 < subject_length) && (rx_<m>_stay<K>[subject[scan_position]])) {
             scan_position++;
         }`
     becomes the PAIR form (ofs_pair_text's leapfrog, one shot) with n = subject_length, end_back = 1 (the view);
     requires |EXIT| == 2. The entry exit `c + end_back < n` is the form's first line (the site is entered with
     c = n = end + 1: F3).
  splice.py word-prime ARTIFACT OUT  the forward priming walk's REVERSE sync scan
        `while (position > low && !rx_prime_fwd_sync[subject[position - 1]]) position--;`
     becomes the WORD reverse not-in-one-byte form with floor = low; requires the sync set (EXIT) to be the
     complement of exactly one byte.
Every splice also inserts a probe after the replaced loop that aborts if the form's cursor differs from the plain
loop's (the plain loop is re-run on a copy of the entry cursor): an in-situ answer check on every entry, not only a
match-level one."""
import re
import sys


def table(t, name):
    m = re.search(r'static const unsigned char ' + re.escape(name) + r'\[256\] = \{(.*?)\};', t, re.S)
    return [int(x) for x in re.findall(r'\d+', m.group(1))]


PAIR = r'''{   /* rev 1 PAIR (ADVANCE; n = subject_length, end_back = 1) over EXIT {%(a)d, %(b)d} */
            size_t c0_ = scan_position;
            if (scan_position + 1 < subject_length) {
                const size_t N_ = subject_length - 1;
                size_t ha = scan_position, hb = scan_position, wa = 128, wb = 128;
                for (;;) {
                    if (ha <= hb) {
                        size_t e = N_ - ha > wa ? ha + wa : N_;
                        if (e == ha || subject[ha] == %(a)d) break;
                        const void *q = memchr(subject + ha, %(a)d, e - ha);
                        if (q) { ha = (size_t)((const unsigned char *)q - subject); if (ha <= hb) break; } else { ha = e; wa += wa; }
                    } else {
                        size_t e = N_ - hb > wb ? hb + wb : N_;
                        if (subject[hb] == %(b)d) break;
                        const void *q = memchr(subject + hb, %(b)d, e - hb);
                        if (q) { hb = (size_t)((const unsigned char *)q - subject); if (hb < ha) break; } else { hb = e; wb += wb; }
                    }
                }
                scan_position = ha < hb ? ha : hb;
            }
            { size_t p_ = c0_; while ((p_ + 1 < subject_length) && (%(tab)s[subject[p_]])) p_++;
              if (p_ != scan_position) { fprintf(stderr, "SPLICE-MISMATCH %(tab)s c0=%%zu form=%%zu plain=%%zu\n", c0_, scan_position, p_); abort(); } }
        }
'''

WORD = r'''{   /* rev 1 WORD reverse, not-in-{%(x)d} (ADVANCE; floor = low) */
    size_t c0_ = position;
    if (position > low) {
        size_t c_ = position;
        for (;;) {
            if (c_ - low < 8) { while (c_ > low && subject[c_ - 1] == %(x)d) c_--; break; }
            uint64_t w_;
            memcpy(&w_, subject + c_ - 8, 8);
            if (__BYTE_ORDER__ != __ORDER_LITTLE_ENDIAN__) w_ = __builtin_bswap64(w_);
            uint64_t d_ = w_ ^ (0x0101010101010101ull * %(x)du);
            if (d_) { c_ = c_ - 8 + ((size_t)(63 - __builtin_clzll(d_)) >> 3) + 1; break; }
            c_ -= 8;
        }
        position = c_;
    }
    { size_t p_ = c0_; while (p_ > low && !rx_prime_fwd_sync[subject[p_ - 1]]) p_--;
      if (p_ != position) { fprintf(stderr, "SPLICE-MISMATCH sync c0=%%zu form=%%zu plain=%%zu\n", c0_, position, p_); abort(); } }
    }
'''


def main():
    mode, src, dst = sys.argv[1:4]
    t = open(src).read()
    n = 0
    if mode == 'pair-view':
        pat = re.compile(r'while \(\(scan_position \+ 1 < subject_length\) && \((rx_\w+_stay\d+)\[subject\[scan_position\]\]\)\) \{\n\s*scan_position\+\+;\n\s*\}\n')

        def rep(m):
            nonlocal n
            tab = m.group(1)
            ex = [b for b, v in enumerate(table(t, tab)) if v == 0]
            assert len(ex) == 2, (tab, ex)
            n += 1
            print(f'spliced {tab}: EXIT {ex} (view, end_back 1)')
            return PAIR % {'a': ex[0], 'b': ex[1], 'tab': tab}
        t = pat.sub(rep, t)
    elif mode == 'word-prime':
        loop = 'while (position > low && !rx_prime_fwd_sync[subject[position - 1]]) position--;\n'
        sync = table(t, 'rx_prime_fwd_sync')
        stay = [b for b, v in enumerate(sync) if v == 0]
        assert len(stay) == 1, stay
        assert t.count(loop) == 1
        t = t.replace(loop, WORD % {'x': stay[0]})
        n = 1
        print(f'spliced rx_prime_fwd sync: STAY {stay} (reverse, floor = low)')
    if '#include <stdint.h>' not in t:
        t = '#include <stdint.h>\n#include <stdlib.h>\n#include <stdio.h>\n#include <string.h>\n' + t
    assert n, 'nothing spliced'
    open(dst, 'w').write(t)
    print(f'sites spliced: {n}')


main()
