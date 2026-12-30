"""The one-change arms: ARMS[id][name] = (arm whose emission is changed, function text, name -> text). TEXTS[id]: the texts timed.
Z = the caller that copies start and end into a record (capnight's `copying loop`)."""
import re
def once(old, new, n=1):
    def f(s, a):
        o = old.replace('@', a); assert s.count(o) == n, ('sites', s.count(o), o); return s.replace(o, new.replace('@', a))
    return f
LOOK = '        while (landmark_position < subject_length && !@_landmark_bytes[subject[landmark_position]]) landmark_position++;\n'
def kit(s, a):   # the window search's statement expression
    m = re.search(r'scan_position = \(\{ const unsigned char \*%s_mf1_s.*?\}\);\n' % a, s); return m[0]
def table(C, name): return '    static const unsigned char %s[256] = {%s};\n' % (name, ','.join(str(int(bool(C(b)))) for b in range(256)))
def pair(first, window, probe):
    """two memchr -> one table loop (probe: only for the first 16 bytes, then the two memchr as emitted)"""
    def f(s, a):
        k = kit(s, a); t = table(first, 'lw_t'); w = window
        if not probe: return s.replace(k, '{ size_t c = scan_position; for (;; c++) { while (c < subject_length && !lw_t[subject[c]]) c++; if (c >= subject_length) break; if (%s) break; } scan_position = c; }\n' % w).replace('static int %s_prefilter(' % a, t.replace('    static', 'static', 1) + 'static int %s_prefilter(' % a, 1)
        return s.replace(k, '{ size_t c = scan_position, e = subject_length - c > 16 ? c + 16 : subject_length; int hit = 0; for (; c < e; c++) if (lw_t[subject[c]] && (%s)) { hit = 1; break; } scan_position = c; if (!hit) %s }\n' % (w, k.rstrip('\n'))).replace('static int %s_prefilter(' % a, t.replace('    static', 'static', 1) + 'static int %s_prefilter(' % a, 1)
    return f
def joined(s, a):   # the search's two stores of group 0 spelled so that gcc joins them, as the VM's report does
    t, n = re.subn(r'\*\(unsigned __PTRDIFF_TYPE__ \*\)&(capture_spans\[\d\]\[1\]) = \(unsigned __PTRDIFF_TYPE__\)\((.*?)\);', r'\1 = \2;', s); assert n; return t
def vector(s, a):   # group 0 stored by one 16-byte store
    t, n = re.subn(r'if \(capture_spans\) \{ capture_spans\[0\]\[0\] = (.*?); \*\(unsigned __PTRDIFF_TYPE__ \*\)&capture_spans\[0\]\[1\] = \(unsigned __PTRDIFF_TYPE__\)\((.*)\); \}',
        r'if (capture_spans) { typedef long long lw_v __attribute__((vector_size(16), aligned(8), may_alias)); *(lw_v *)capture_spans[0] = (lw_v){\1, \2}; }', s); assert n, 'no site'; return t
hop = lambda s, a: re.sub(r'(\w+_c) \+= \w+_sh\[\w+\];', r'\1++;', s)
WORD = lambda b: chr(b).isalnum() and b < 128 or b == 95
def hop_table(s, a, step=True):   # the hop as one step, and the byte's compares as one table look
    t = hop(s, a) if step else s
    t, n = re.subn(r'if \(!\(\(\(%s_mf1_b >= 48 .*?%s_mf1_b <= 122\)\)\)\)' % (a, a), 'if (!lw_t[%s_mf1_b])' % a, t); assert n
    return t.replace('static int %s_prefilter(' % a, table(WORD, 'lw_t') + 'static int %s_prefilter(' % a, 1)
def hop_quiet(s, a):   # hop as one step + table + a loop that only skips
    t = hop_table(s, a); o = 'unsigned char %s_mf1_b = %s_mf1_s[%s_mf1_c + 1]; if (!lw_t[%s_mf1_b]) { %s_mf1_c++; continue; }' % ((a,) * 5); n = t.count(o); assert n, 'no site'
    return t.replace(o, 'while (%s_mf1_c + 1 < %s_mf1_n && !lw_t[%s_mf1_s[%s_mf1_c + 1]]) %s_mf1_c++; if (!(%s_mf1_c + 1 < %s_mf1_n)) break;' % ((a,) * 7))
COMMA = '    if (subject_length <= search_from ||\n        !memchr(subject + search_from, 44, subject_length - search_from))\n        return 0;\n'
def drop_comma(s, a): assert COMMA in s; return s.replace(COMMA, '', 1)
def drop_reqrun(s, a): o = '    if (%s_reqrun(subject, subject_length, search_from) >= subject_length) return 0;\n' % a; assert o in s; return s.replace(o, '', 1)
aligned = lambda s, a: '#pragma GCC optimize ("align-labels=64")\n' + s   # nothing but where gcc puts each state's block
ARMS = {
    'email-loops': {'fw': ('sp', once('        if (lmwalk_read > lmwalk_pays) {\n', '        { lmwalk_start = search_from; break; }\n        if (lmwalk_read > lmwalk_pays) {\n')),
                    'bd': ('sp', once('                return 0;\n        }\n        if (landmark_position >= subject_length) return 0;\n', '                return 0;\n            lmwalk_start = search_from; break;\n        }\n        if (landmark_position >= subject_length) return 0;\n'))},
    'w92': {'br': ('sp', once(LOOK, LOOK + '        __asm__("" : "+r"(landmark_position));\n'))},
    'g66': {'tb': ('sp', pair(lambda b: b in (98, 99), '1', 0)), 'pr': ('sp', pair(lambda b: b in (98, 99), '1', 1))},
    'w80': {'tb': ('sp', pair(lambda b: b in (43, 45), 'c + 1 < subject_length && (unsigned)(subject[c + 1] - 48) <= 9u', 0)), 'pr': ('sp', pair(lambda b: b in (43, 45), 'c + 1 < subject_length && (unsigned)(subject[c + 1] - 48) <= 9u', 1))},
    'c46': {'js': ('sp', joined), 'jv': ('sp', vector)},
    'g69': {'ck': ('sp', once('            if (subject_length - scan_position < 2ULL) return 0;\n', ''))},
    'c15': {'st': ('sp', hop), 'ht': ('sp', lambda s, a: hop_table(s, a, False)), 'tt': ('sp', hop_table), 'qt': ('sp', hop_quiet)},
    'comma-8': {'nm': ('sp', drop_comma), 'al': ('sp', aligned)}, 'comma-8-lazy': {'nm': ('sp', drop_comma), 'al': ('sp', aligned)},
    'log-class': {'rq': ('sp', drop_reqrun), 'al': ('sp', aligned)}, 'iso8601-moment': {'rq': ('sp', drop_reqrun), 'al': ('sp', aligned)},
}
TEXTS = {'email-loops': 'DS', 'iso8601-moment': 'D', 'comma-8-lazy': 'SN', 'log-class': 'S', 'comma-8': 'N', 'dots-any-8': 'N',
         'g66': 'FNZ', 'w80': 'FN', 'c46': 'FZ', 'w92': 'SN', 'g69': 'S', 'c15': 'NF'}
