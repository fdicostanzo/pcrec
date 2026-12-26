HEAD='''# tests/assertions/never_item.rxt -- K263 (lane k263, 2026-12-25): a
# possessive or atomic item whose body holds a floor anchor after a byte
# (`c\\G`), or a floor anchor in every branch, so that past the search start
# it can never match. The defect: the split compound's part `q` (the pattern
# with its floor anchors killed) kept the cut the whole pattern had lost, a
# cut needs the VM, and the compile ended in an internal error.
#
# WHAT A ROW PROVES. Before the fix every pattern here was refused under
# --no-captures. A .rxt run compiles with captures, where the rows with a
# capture inside the cut (`(c^|\\Gb)?+`, `a(\\Gc)?+`, `a*(?>(^c)?)$` ..)
# compiled (on the VM): in this file those rows pin ANSWERS only, and the
# refusal they guard is run by check_cut_parts.py's --no-captures arm (its
# ALWAYS list holds `(c\\G)?+`). The other rows were refused as this file
# compiles them.
#
# The five spellings K263 names, then one pattern per (context, cut) shape of
# tests/compound/check_cut_parts.py's population that the compiler before the
# fix refused (491 patterns, each in both encodings; `--list-refused`); then
# one more body pruned to never, under an atomic group.
#
# Generated: python3 tests/lib/p2gen.py tests/assertions/never_item.gen.py
# Last, three patterns of review r380 (lane caretrmfix): a `^` branch beside a
# never branch holding the same cut. With RM-3 and without K263's fix each ends
# in that internal error under the default options (RM-3 passes them on to the
# split, whose part `q` is compiled).
#
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe). Every block carries `# pcre2-only` (python has no `\\G` and no
# start position for `^`); tests/assertions/verify_pcre2.py re-verifies them.
'''
S = ['', 'a', 'c', 'ca', 'ac', 'aab', 'xacd', (1, 'ca'), (1, 'aab'), (2, 'abca')]
NAMED = ['(?:c\\G)?+', '(?:c^)?+', '(?:c\\G)*+', 'a(?:c^)?+', '(?>(?:c\\G)?)']
SWEPT = [
 ('byte', '(?:c\\G)?+'),
 ('utf8', '(?:c\\A)*+'),
 ('byte', '(?:\\Gc){0,2}+'),
 ('utf8', '(?:c^|\\Gb)++'),
 ('byte', '(?>(?:c^)?)'),
 ('utf8', '(?>(?:c^d)*)'),
 ('byte', '(c^|\\Gb)?+'),
 ('utf8', '(?>(\\xe9^)?)'),
 ('byte', 'a(?:c\\A)?+'),
 ('utf8', 'a(?:^c)*+'),
 ('byte', 'a(?:^a|^b){0,2}+'),
 ('utf8', 'a(?>(?:c\\G)?)'),
 ('byte', 'a(?>(?:c^d)*)'),
 ('utf8', 'a(\\Gc)?+'),
 ('byte', 'a(?>(\\xe9^)?)'),
 ('utf8', '(?:c\\A)?+a'),
 ('byte', '(?:c\\G)*+a'),
 ('utf8', '(?:c\\A){0,2}+a'),
 ('byte', '(?>(?:c\\G)?)a'),
 ('utf8', '(?>(?:c\\A)*)a'),
 ('byte', '(c\\G)?+a'),
 ('utf8', '(?>(c\\A)?)a'),
 ('byte', '^a|(?:c^)?+'),
 ('utf8', '^a|(?:c^d)*+'),
 ('byte', '^a|(?:c^|\\Gb){0,2}+'),
 ('utf8', '^a|(?>(?:\\xe9^)?)'),
 ('byte', '^a|(?>(?:c\\A)*)'),
 ('utf8', '^a|(^c)?+'),
 ('byte', '^a|(?>(^a|^b)?)'),
 ('utf8', '(?:c\\G)?+|a$'),
 ('byte', '(?:c^d)*+|a$'),
 ('utf8', '(?:\\Gc){0,2}+|a$'),
 ('byte', '(?>(?:\\xe9^)?)|a$'),
 ('utf8', '(?>(?:c^)*)|a$'),
 ('byte', '(^c)?+|a$'),
 ('utf8', '(?>(c^|\\Gb)?)|a$'),
 ('byte', '((?:c\\G)?+)a'),
 ('utf8', '((?:c\\A)*+)a'),
 ('byte', '((?:c\\G){0,2}+)a'),
 ('utf8', '((?>(?:c\\A)?))a'),
 ('byte', '((?>(?:c\\G)*))a'),
 ('utf8', '((c\\A)?+)a'),
 ('byte', '((?>(c\\G)?))a'),
 ('utf8', '(?:a(?:c\\A)?+)+'),
 ('byte', '(?:a(?:c\\G)*+)+'),
 ('utf8', '(?:a(?:c\\A){0,2}+)+'),
 ('byte', '(?:a(?>(?:c\\G)?))+'),
 ('utf8', '(?:a(?>(?:c\\A)*))+'),
 ('byte', '(?:a(c\\G)?+)+'),
 ('utf8', '(?:a(?>(c\\A)?))+'),
 ('byte', '(?<=a)(?:c\\G)?+b'),
 ('utf8', '(?<=a)(?:c\\A)*+b'),
 ('byte', '(?<=a)(?:c\\G){0,2}+b'),
 ('utf8', '(?<=a)(?>(?:c\\A)?)b'),
 ('byte', '(?<=a)(?>(?:c\\G)*)b'),
 ('utf8', '(?<=a)(c\\A)?+b'),
 ('byte', '(?<=a)(?>(c\\G)?)b'),
 ('utf8', '(?:a(?:c\\A)?+|b)*$'),
 ('byte', '(?:a(?:c\\G)*+|b)*$'),
 ('utf8', '(?:a(?:c\\A){0,2}+|b)*$'),
 ('byte', '(?:a(?>(?:c\\G)?)|b)*$'),
 ('utf8', '(?:a(?>(?:c\\A)*)|b)*$'),
 ('byte', '(?:a(c\\G)?+|b)*$'),
 ('utf8', '(?:a(?>(c\\A)?)|b)*$'),
 ('byte', 'a*(?:^a|^b)?+$'),
 ('utf8', 'a*(?:c\\G)*+$'),
 ('byte', 'a*(?:c^d){0,2}+$'),
 ('utf8', 'a*(?>(?:\\Gc)?)$'),
 ('byte', 'a*(?>(?:\\xe9^)*)$'),
 ('utf8', 'a*(c^)?+$'),
 ('byte', 'a*(?>(^c)?)$'),
]
# a second witness of the never-node half of the rule (sabotage S5473)
NEVER = ['(?>(?:c^|\\Gb)+)']
ROWS = [('byte', p) for p in NAMED] + [r for r in SWEPT if r[1] not in NAMED]
MORE = len(ROWS)
ROWS += [('byte', p) for p in NEVER]
BLOCKS = [dict(c='The five spellings K263 names.' if i == 0 else
               'One per refused shape.' if i == len(NAMED) else
               'A second body pruned to never, under an atomic group.' if i == MORE else '',
               p=p, f='all', po=1, s=S, **({'e': 'utf8'} if e == 'utf8' else {}))
          for i, (e, p) in enumerate(ROWS)]
# review r380 F1: the split compound reaches K263's part through RM-3's walk
CARET = ['^b|(?!)(?:c^)?+', '^b|(?!)(?:^c)?+$', '(?!)(?>(?:c\\G)?)$|^b$']
CS = S + ['b', 'bc', 'xb', (1, 'cb')]
BLOCKS += [dict(c='A `^` branch beside a never branch with the cut (r380 F1).' if i == 0 else '',
                p=p, f='all', po=1, s=CS) for i, p in enumerate(CARET)]
