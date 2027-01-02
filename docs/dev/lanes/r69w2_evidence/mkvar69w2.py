"""python3 -I mkvar69w2.py nohint IN.c OUT.c | --selftest: lane r69w2's ONE-CHANGE variant text NH (D233 (3)). A TEXT PATCH of N's
emitted C (the kit's R-69 v2 text, lane/memfn-r69b ba9473e61), nothing else:

  NH  the gcc arm of the walk loop macro `<UP>_MF<h>_WL` (window_find.c wf_loop_define at ba9473e61, its `g` text) loses its
      branch hint and nothing else:
        `if (__builtin_expect(!(STOP), 1)) continue;`   ->   `if ((!(STOP))) continue;`
      (the parentheses kept, so STOP's own text is byte for byte N's). Every other byte of the file is N's.

The patch is made on the ONE `#define ..._WL(` line that follows `#if defined(__GNUC__) && !defined(__clang__)`, and must match
there exactly once; the `#else` arm (today's loop) is never touched. A file with no gcc arm (R-69 v2's one-arm rows, the window
test `(1)`: N's text is the #else line under every compiler) is COPIED unchanged and the exit is 3, so the job names it (its NH
arm is N's text). Any other miss (no WL line, two hints, a hint outside the gcc arm) exits 1: the variant is not made.
Exit: 0 patched, 3 copied (no gcc arm), 1 refused, 2 usage."""
import re, sys

GCC_IF = '#if defined(__GNUC__) && !defined(__clang__)\n'
HINT_OPEN = '__builtin_expect(!('
HINT_CLOSE = '), 1)) continue;'


def nohint(text):
    """(new text, 'patched'|'copied'|reason)"""
    lines = text.split('\n')
    wl = [k for k, l in enumerate(lines) if re.match(r'#define \w+_WL\(', l)]
    if not wl:
        return None, 'no _WL( define'
    gcc = [k for k in wl if k > 0 and lines[k - 1] + '\n' == GCC_IF]
    if not gcc:
        return (text, 'copied') if text.count(HINT_OPEN) == 0 else (None, 'a hint outside a gcc arm')
    if len(gcc) != 1:
        return None, '%d gcc arms' % len(gcc)
    k = gcc[0]
    l = lines[k]
    if l.count(HINT_OPEN) != 1 or l.count(HINT_CLOSE) != 1 or text.count(HINT_OPEN) != 1:
        return None, 'the gcc arm does not hold exactly one hint (%d in the line, %d in the file)' % (l.count(HINT_OPEN), text.count(HINT_OPEN))
    a = l.index(HINT_OPEN)
    b = l.index(HINT_CLOSE, a)
    stop = l[a + len(HINT_OPEN):b]
    if stop.count('(') != stop.count(')'):
        return None, 'the stop text between the hint\'s brackets is not balanced'
    lines[k] = l[:a] + '(!(' + stop + '))) continue;' + l[b + len(HINT_CLOSE):]
    return '\n'.join(lines), 'patched'


def selftest():
    g = ('#define RX_MF1_WT(s, n, c) (1)\n' + GCC_IF +
         '#define RX_MF1_WL(s, n, c, f) { const unsigned char *p = s + c, *l = s + n; for (; p < l; p++) { '
         'if (__builtin_expect(!(((*p >= 68 && *p <= 71))), 1)) continue; c = (size_t)(p - s); if (!(c < n)) break; '
         'if RX_MF1_WT(s, n, c) { f = 1; break; } } } \n#else\n#define RX_MF1_WL(s, n, c, f) for (;;) { X } \n#endif\n')
    t, why = nohint(g)
    ok = [why == 'patched' and 'if ((!(((*p >= 68 && *p <= 71))))) continue;' in t and '__builtin_expect' not in t
          and t.replace('if ((!(((*p >= 68 && *p <= 71))))) continue;', '') == g.replace(
              'if (__builtin_expect(!(((*p >= 68 && *p <= 71))), 1)) continue;', ''),
          nohint('#define RX_MF1_WL(s, n, c, f) for (;;) { X } \n') == ('#define RX_MF1_WL(s, n, c, f) for (;;) { X } \n', 'copied'),
          nohint('int x;\n')[0] is None,
          nohint(g.replace('continue;', 'continue; if (__builtin_expect(!(1), 1)) continue;', 1))[0] is None,
          nohint(g + '#if 0\nint y = __builtin_expect(!(0), 1);\n#endif\n')[0] is None]
    # the patched text is balanced C: the hint's two brackets become the if's extra pair, so the counts are equal
    ok.append(t.count('(') == g.count('(') and t.count(')') == g.count(')'))
    print('mkvar selftest', sum(ok), 'of', len(ok))
    return 0 if all(ok) else 1


if __name__ == '__main__':
    if sys.argv[1:2] == ['--selftest']:
        sys.exit(selftest())
    if len(sys.argv) != 4 or sys.argv[1] != 'nohint':
        sys.exit(2)
    t, why = nohint(open(sys.argv[2], encoding='latin-1').read())
    if t is None:
        print('mkvar REFUSED %s: %s' % (sys.argv[2], why), file=sys.stderr)
        sys.exit(1)
    open(sys.argv[3], 'w', encoding='latin-1').write(t)
    sys.exit(3 if why == 'copied' else 0)
