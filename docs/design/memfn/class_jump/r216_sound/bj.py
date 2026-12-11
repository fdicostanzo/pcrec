"""bj.py ART OUT PFX WLO WHI CHI SPELL [GPROVE]
Splice the design's B-jump text (class_jump.md §2.3) into the scan statement of a rendered
D-hors cover artifact. IN(x) is lifted from D-hors's probe test. TEST = the artifact's own
full test (a superset of 'wf_test_to less the proved range': sound by the proof).
SPELL: loop (J-loop with G) | front (J-front) | rev (J-rev).
GPROVE=1: also set G = C + whi + 1 on the proved path (NOT in the design's text)."""
import re, sys
art, out, P, wlo, whi, chi, spell = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
gprove = len(sys.argv) > 8 and sys.argv[8] == '1'
src = open(art).read()
m = re.search(r'    scan_position = \(\{ .*? \}\);\n', src)
stmt = m.group(0)
pm = re.search(r'unsigned char %s_mf1_b = %s_mf1_s\[%s_mf1_c \+ %d\]; if \(!\((.*?)\)\) \{ %s_mf1_c \+= %s_mf1_sh' % (P, P, P, whi, P, P), stmt)
assert pm, 'no D-hors probe at whi'
pred = pm.group(1)
IN = lambda e: '(' + pred.replace('%s_mf1_b' % P, '(%s)' % e) + ')'
tm = re.search(r'continue; \} if (.*) \{ %s_mf1_f = 1; break; \}' % P, stmt)
test = tm.group(1)
S, C, N = '%s_mf1_s' % P, '%s_mf1_c' % P, '%s_mf1_n' % P
K = whi - wlo + 1
def at(o): return '%s + %d' % (C, o) if o >= 0 else '%s - %d' % (C, -o)
head = 'if (!(%s + %d < %s)) break; if (!%s) { %s += %d; G = %s; continue; } ' % (C, chi, N, IN('%s[%s]' % (S, at(whi))), C, K, at(wlo))
if spell == 'loop':
    head += ('{ size_t lo = %s > G ? %s : G; size_t q = %s; while (q > lo && %s) { CNT; q--; } '
             'if (q > lo) { G = %s + 1; %s = q - (%d); continue; } %s} ') % (
        at(wlo), at(wlo), at(whi), IN('%s[q - 1]' % S), at(whi), C, wlo,
        ('G = %s + 1; ' % at(whi)) if gprove else '')
elif spell == 'front':
    for i in range(wlo, whi):
        head += 'CNT; if (!%s) { %s += %d; continue; } ' % (IN('%s[%s]' % (S, at(i))), C, i - wlo + 1)
elif spell == 'rev':
    for i in range(whi - 1, wlo - 1, -1):
        head += 'CNT; if (!%s) { %s = %s - (%d) + 1; continue; } ' % (IN('%s[%s]' % (S, at(i))), C, C, wlo - i)
new = ('    scan_position = ({ const unsigned char *%s = (const unsigned char *)(subject); size_t %s = subject_length; '
       'size_t %s = scan_position; int %s_mf1_f = 0; size_t G = %s; for (;;) { %sif %s { %s_mf1_f = 1; break; } %s++; } '
       '%s_mf1_f ? %s : (subject_length); });\n') % (S, N, C, P, C, head, test, P, C, P, C)
src = src.replace(stmt, new, 1)
src = '#ifndef CNT\n#define CNT ((void)0)\n#endif\n' + src
open(out, 'w').write(src)
print('spliced', spell, 'K', K, 'gprove', gprove)
