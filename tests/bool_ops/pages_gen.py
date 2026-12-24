#!/usr/bin/env python3
"""tests/bool_ops/pages_gen.py > tests/bool_ops/pages.rxt -- the examples printed in docs/spec/pattern_language.md 7.13 and
docs/guide/matching-two-conditions.md, with expectations from libpcre2, never from pcrec.

libpcre2 has no `&`, so each example is written twice: as the page prints it, and as a libpcre2 pattern in which the left
operand is a capture group followed by a callout that judges the captured text against each filter, anchored at both ends
(the arm span_answers.py uses, with the same optimizations off). An anchor written inside an operand means the stretch's end,
which libpcre2 would read as the subject's: the second spelling drops it, since each filter is anchored anyway.

A new example on a page is a new row here; `python3 -I` this file and commit both."""
import ctypes, os, sys

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'studies/andspike'))
os.environ.setdefault('ANDSPIKE_PCRE2', 'libpcre2-8.so.0')
import p2cb

MATCHES_ALL, MATCH_WHOLE = p2cb.NO_OPT, p2cb.ANCHORED | 0x20000000      # PCRE2_ENDANCHORED
NOTEMPTY_ATSTART = 0x00000008

# (comment, printed pattern, libpcre2 host with one (?C) per chain, [chain filters as (negated, pattern)], subjects,
#  find-all count subjects)
A = lambda *f: [list(f)]
ROWS = [
    ('a filter fixes the length', 'a+&aa', r'(a+)(?C1)', A((False, 'aa')), ['aaaa', 'a'], []),
    ('greedy left side', 'a+&(?:aa)*', r'(a+)(?C1)', A((False, '(?:aa)*')), ['aaaaa'], []),
    ('lazy left side', 'a+?&(?:aa)*', r'(a+?)(?C1)', A((False, '(?:aa)*')), ['aaaaa'], ['aaaaa']),
    ('the start moves on', '.*&b.*', r'(.*)(?C1)', A((False, 'b.*')), ['ab'], []),
    ('the first choice is rejected', '(?:a|ab|abb)&~a', r'((?:a|ab|abb))(?C1)', A((True, 'a')), ['abb'], []),
    ('& binds looser than concatenation, tighter than |', 'ab&a.|cd', r'(?:(ab)(?C1)|cd)', A((False, 'a.')), ['cd', 'ab', 'ac'], []),
    ('a complement may be written first', '~b&[ab]', r'([ab])(?C1)', A((True, 'b')), ['ba', 'b'], []),
    ('an anchor inside an operand is the stretch end', '^a+$&aa', r'(a+)(?C1)', A((False, 'aa')), ['xaay'], []),
    ('a filter sees only the stretch', r'\d+&~7\d*', r'(\d+)(?C1)', A((True, r'7\d*')), ['7 12 77 37'], ['7 12 77 37']),
    ('each pass of a repeat is judged alone', r'(?:(?:\d+&~13),)+', r'(?:(\d+)(?C1),)+', A((True, '13')), ['1,13,2,'], []),
    ('a filter with . does not see past a newline', r'(?s:.*)&~.*x.*', r'((?s:.*))(?C1)', A((True, '.*x.*')), ['a\\nx'], []),
    ('a filter with (?s:) does', r'(?s:.*)&~(?s:.*x.*)', r'((?s:.*))(?C1)', A((True, '(?s:.*x.*)')), ['a\\nx'], []),
    ('guide: anchors inside the operands', r'^\w+&~if$', r'(\w+)(?C1)', A((True, 'if')), ['  foo', 'foo'], []),
    ('guide: the group put in', r'^(?:\w+&~if)$', r'^(\w+)(?C1)$', A((True, 'if')), ['  foo', 'foo', 'if'], []),
    ('a literal & and ~', r'x\&y[~]', r'x&y~', [], ['x&y~', 'xy'], []),
    ('an option inside an operand', '(?i:id-)(?:[a-z]+&(?i:b).*)', r'(?i:id-)([a-z]+)(?C1)', A((False, '(?i:b).*')), ['x ID-bLah id-blah'], []),
    ('guide: a word that is not one of a list', r'\b(?:\w+&~(?:if|else|while))\b', r'\b(\w+)(?C1)\b', A((True, '(?:if|else|while)')), ['if x', 'iffy', 'else while if'], ['if a else bc']),
    ('guide: without the boundaries the match starts and ends inside a word', r'\w+&~(?:if|else|while)', r'(\w+)(?C1)', A((True, '(?:if|else|while)')), ['if x'], []),
    ('guide: the same list as a lookahead', r'\b(?!(?:if|else|while)\b)\w+\b', r'\b(?!(?:if|else|while)\b)\w+\b', [], ['if x', 'iffy', 'else while if'], ['if a else bc']),
    ('guide: a token with two conditions', r'^(?:\S{8,}&.*\d.*&.*[A-Z].*)$', r'^(\S{8,})(?C1)$', A((False, r'.*\d.*'), (False, '.*[A-Z].*')), ['Secr3tpass', 'secretpass', 'SECR3T', 'Secr3t pass'], []),
    ('guide: a line with one thing and without another', r'(?m:^)(?:.*&.*ERROR.*&~.*healthcheck.*)(?m:$)', r'(?m:^)(.*)(?C1)(?m:$)', A((False, '.*ERROR.*'), (True, '.*healthcheck.*')), ['ERROR healthcheck ok\\nERROR disk full\\n', 'all fine\\n'], []),
    ('guide: one C comment, not two', r'/\*(?:(?s:.*)&~(?s:.*\*/.*))\*/', r'/\*((?s:.*))(?C1)\*/', A((True, r'(?s:.*\*/.*)')), ['/* a */ x /* b */'], []),
]

def decode(s):
    return s.replace('\\n', '\n')

def searcher(host, chains, subject):
    codes = [[(neg, p2cb.Code(p, MATCHES_ALL)) for neg, p in f] for f in chains]
    b = subject.encode()
    def callout(blk):
        ov = blk.offset_vector
        g = blk.callout_number
        t = ctypes.string_at(blk.subject, blk.subject_length)[ov[2 * g]:ov[2 * g + 1]]
        for neg, code in codes[g - 1]:
            if (code.match(t, 0, MATCH_WHOLE)[0] > 0) == neg:
                return 1
        return 0
    code = p2cb.Code(host, MATCHES_ALL)
    def run(frm, opts=0):
        rc, ov = code.match(b, frm, opts, callout if codes else None)
        return ov[0] if rc > 0 else None
    return run, len(b)

def count(host, chains, subject):
    run, n = searcher(host, chains, subject)
    found, p = 0, 0
    while p <= n:
        m = run(p)
        if m is None:
            break
        found, p = found + 1, m[1]
        while m is not None and m[0] == m[1]:
            m = run(p, p2cb.ANCHORED | NOTEMPTY_ATSTART)
            if m is None:
                p += 1
            else:
                found, p = found + 1, m[1]
    return found

def quoted(s):
    return '"%s"' % s.replace('"', '\\"')

def main():
    print('# Examples printed in docs/spec/pattern_language.md 7.13 and docs/guide/matching-two-conditions.md.')
    print('# GENERATED by tests/bool_ops/pages_gen.py (libpcre2 with a callout per filter); edit that, not this.')
    print('# Every block is `# pcre2-only`: python re reads & and ~ as characters.')
    for comment, pat, host, chains, subjects, counts in ROWS:
        print()
        print('# %s' % comment)
        print('# pcre2-only')
        print('pattern %s' % pat)
        print('features all,bool-ops')
        for s in subjects:
            run, _ = searcher(host, chains, decode(s))
            m = run(0)
            print('n %s' % quoted(s) if m is None else 'm %s %d %d' % (quoted(s), m[0], m[1]))
        for s in counts:
            print('mc %s %d' % (quoted(s), count(host, chains, decode(s))))

main()
