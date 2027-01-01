"""tests/captures/finish_pops.py -- [ENG-TDFA] the patterns finish_check.py asks, with their subjects. Each generator yields
(name, flags, pattern bytes, utf8, subjects) and, where it needs one, a dict: `opts`, more options for pcrec; `judge`, the
pattern libpcre2 is asked instead, which has the same groups. empties is
ruling R-1 of lane tagt1. page, anchored, utf8, family and big28 are the design lane's
(docs/dev/lanes/tagdesign_evidence/pops.py), taken over so that one seed means one population in both places; NAMED and
DECLINED are the patterns of the design's sections 4 and 8, of reviews r412 and r413, and of the build."""
import collections
import itertools
import random
import finish_big as big

# pattern, letters of its subjects, why it is here, what declines it ('' : it has a finish), 'utf8' where it is asked in UTF-8
L_LOOK, L_VM, L_FIXED = 'not a plain test of one byte', 'needs the VM', 'no moving group'
L_SEARCH, L_MACHINE, L_IT = 'the DFA of its search is over a limit', 'declined: the machine that finds them is over a limit', 'declined: building the machine that finds them is over a limit'
L_G = 'declined: \\G'
# what `--engine=dfa` says of a pattern so declined (moving_check.py); a pattern without a moving group compiles
SAID = {L_LOOK: "cannot report this pattern's groups: a lookaround that is not a plain test of one byte;", L_G: "groups: \\G needs the VM where groups move;",
        L_VM: ' requires the VM engine, which --engine=dfa excludes', L_SEARCH: 'pattern too complex for the DFA engine (>32000 states; ',
        L_MACHINE: 'groups: the machine that finds them is over a limit (4096 states);',
        L_IT: 'groups: building the machine that finds them is over a limit (48000000 state-set elements, --max-subset-elems);'}
NAMED = [
    (r'(a+)(\s*$)?', 'ab c\n', 'two views, one list', ''), (r'(\w+)(\s*$)?', 'ab c\n', 'the same', ''),
    (r'a(?:$()|)', 'ab c\n', 'the same, an empty group', ''), (r'a(?:\b()|)', 'ab c\n', 'views by the next byte', ''),
    (r'(a+)(\b)?', 'ab c\n', 'the same', ''), (r'(?:(a)\b|.)', 'ab c\n', 'an assertion decided in its view', ''),
    (r'(?:b(?:(\b)|)|a)', 'ab c\n', 'the same', ''), (r'(a)??', 'ab', 'the retry', ''),
    (r'(?:|(a)(b))', 'ab', 'the retry', ''), (r'(|a)(b)?', 'ab', 'the retry', ''), (r'(a??)(b*)', 'ab', 'the retry', ''),
    (r'(a*?)(b*)', 'ab', 'the retry', ''), (r'(a)?(.)*.', 'abb', 'a shift', ''), (r'(?:.b|(a))*(a)', 'abb', 'the label', ''),
    (r'(.)?.*', 'abb', 'the first partition', ''), (r'(?:(?<=a)(b)|(b))', 'abc', 'the byte before S', ''),
    (r'(a*)(b*)', 'ab', 'the start', ''), (r'(?m)^(.*),(.*)$', 'ab,\n', 'lines', ''),
    (r'^(.+)\W(.+)\W(.+)\W(.+)$', 'ab c\n', 'shifts in a chain', ''), (r'(a+)$\n?', 'ab\n', 'the last newline', ''),
    (r'(?:(a)$|(a))(\n)?', 'ab\n', 'the last newline', ''), (r'(a)(?:$(\n)|(.))?', 'ab\n', 'the last newline', ''),
    (r'(\w+)=(\d+)', 'ab=1 ', 'the early end, one end left', ''),
    (r'(?:(a)|b)*', 'ab', 'a loop keeps the older value', ''), (r'(a+)(b|c)*', 'abc', 'the same', ''),
    # tagdesign's three of 3,000 random ones that a wrong shift breaks
    (r'((?:(a)(a)(?:b)+.|(?:(?:(?:b|.)|.)){1,3}).a)', 'aabbc', 'a shift', ''),
    (r'((((b)(?:.)+?))(?:(?:b|a.)|.bb.)a(?:b){1,3}(a))', 'aabbc', 'a shift', ''),
    (r'((((?:.){1,3})))((?:(?:a)*|.)(?:ba|a))(?:(?:b|b)|a)ab', 'aabbc', 'a shift', ''),
    (r'(a)(?1)(b)*', 'ab', 'a called copy has no marks', ''), (r'(?:(ab)|ac|(ad))', 'abcd', 'no shared prefix', ''),
    (r'(?m)^(.+),(.+),(.+),(.+)$', 'a,,\n', 'every byte a separator', ''),
    # an empty last required pass ends the loop (tests/captures/empty_iteration.rxt has more)
    (r'(?:()|a)+?b', 'ab', 'an empty required pass', ''), (r'((?:()|a)+?)b', 'ab', 'the same', ''),
    (r'(?:a|()|b){2,}?c', 'abc', 'the same', ''), (r'(?:(?:()|a)+?b)+', 'ab', 'the same', ''),
    (r'(.)?(?:(a)|b)*(.)b', 'ab', 'a cycle of copies', ''),
    (r'x?(a)(?1)(b)*', 'abx', 'a called copy has no marks', ''),
    (r'(?:abc|(a))', 'abc', 'two ends, no writes between', ''),
    (r'(?s)(.*)\n(.*)', 'ab\n', 'the last newline is an ordinary one', ''),
    # review r416: one-line mistakes that every pattern above and the random ones let pass
    (r'(?:a$(\n)|b$\n)', 'ab\n', 'only the step over the last newline writes', ''),
    (r'(?:(a)$\n|b$(\n))', 'ab\n', 'the same, two groups', ''),
    (r'(?:a$(\n))??', 'ab\n', 'the early end before that step', ''),
    (r'(c)*(?:a$(\n)|b$\n)', 'abc\n', 'that step in the label', ''),
    (r'(?:(?:b$\n|(?s:.)|(a)$))??a$\n', 'ab\n', 'that step in the refinement', ''),
    (r'(?:(?<=a)|(b))', 'ab', 'a retry only behind an a', ''),
    (r'(?:$|(\n))', 'ab\n', 'a retry only at the last newline', ''),
    (r'(?:\b()|(a))+b', 'ab', 'an empty required pass, greedy', ''),
    (r'(?:$\n|(a).a)', 'ab\n', 'a state met at the end first, then with a byte to come', ''),
    (r'(?:(?<=a)()|b)?', 'ab', 'the lists of the starts differ', ''),
    # step T2, for what holds the emitted finish
    (r'x(a+)(b+)(c)', 'abcx', 'an edge a fixed distance before E', ''),
    (r'^(a{2,4})?$', 'ab\n', 'match-here is the search, and finds no group', ''),
    (r'(?:^|,)(\w*)$', 'a,b\n', 'two searches, and a retry of their own', ''),
    (r'(?:^(a)?|(b)*)$', 'ab\n', 'the same, two groups', ''), (r'a*(c^)?+$', 'ac\n', 'the same, a group no match sets', ''),
    (r'(?:^|b)(?:|(\n))$', 'ab\n', 'the same, a group only their retry sets', ''),
    (r'(?m)(?:[^a]|(\b))((\A))+?', 'ab \n', 'a retry that cannot match', ''),
    # review r418: one-line mistakes in the emitted walk that every pattern above let pass
    (r'(?:(a)$|(a)(?!\n))', 'ab\n', 'at the end, a newline only the last one can be', ''),
    (r'(?:|(a)$|a)', 'ab\n', 'a retry that reads what stands after its match', ''),
    (r'(?:^()|)[ab]*c', 'abc', 'two starts that differ in their writes only', ''),
    (r'(?:(a)$|(a))(\n|b)', 'ab\n', 'the step over the last byte is for a newline alone', ''),
    (r'(a)(?:\z()|)', 'ab', 'the reading at the end of the text', ''),
    (r'(?:a$\n(b)?|a\n(b)?c)', 'abc\n', 'the step over the last newline goes elsewhere and writes the same', ''),
    (r'(?:(a+)c*\z|a+c*)', 'ac', 'a register read at the end of the text alone', ''),
    (r'(?:|(a+)b*)', 'ab', 'a register only the retry reads', ''),
    (r'(\w+)=(?:ab|c)+', 'a=bc', 'the walk stops where no byte can change a group (TEXT below)', ''),
    # a run of bytes that decide nothing is one step (r418 F1)
    (r'(?:(a)b|b)cab(k*)', 'abck', 'a run with a write on the way', ''),
    (r'(?:(a)bcd|k)*x', 'abcdkx', 'a run that writes at its end', ''),
    (r'(k*)(?:b(?:c(?:d(e*))?)?)?', 'bcdek', 'a match may end inside the run', ''),
    # review r445: conditions that only a few generated patterns held
    (r'(?:a(?!c)|a())(?:b(?:d(e*))?)?', 'abcde', 'no run over a state whose end asks the next byte', ''),
    (r'(?:(a)\b|a)b?', 'ab ', 'an end that asks the next byte is no one jump', ''),
    (r'(?:(ab))*(?m:^)\w', 'ab\n', 'a line of steps that comes back to itself', ''),
    (r'([^a]*)(?:$\n|aba)', 'ab\n', 'the last newline does not stay where the others do', ''),
    (r'(?:(a)bcd|(b)cd)(k*)', 'abcdk', 'a run entered half way', ''),
    # in UTF-8, where a character takes several bytes: a register that holds its value plus a constant
    (r'(.{0,2})😀..[^a]', 'abé😀', 'a copy with a constant', '', 'utf8'),
    (r'(.(a.|a)){0,3}b', 'abé', 'a position and a reading with a constant', '', 'utf8'),
]
# a pattern whose own matches must meet something (finish_check.py's COUNTS)
# what the walk of a pattern has to look like where every answer stays right without it: an expression, and how often
TEXT = {r'(\w+)=(?:ab|c)+': (rb'at < match_end', 1, 'the walk stops behind the =: only the loop of group 1 is there'),
        r'(?:(a)bcd|k)*x': (rb'\n    at \+= 3;', 1, 'three bytes that decide nothing are one step')}
# patterns with a group that no match can set, and the group: every other group of NAMED is set by some subject
NEVER_SET = {r'(?:(?:b$\n|(?s:.)|(a)$))??a$\n': [1], r'(?:a$\n(b)?|a\n(b)?c)': [1], r'a*(c^)?+$': [1], r'(?:(ab))*(?m:^)\w': [1]}
MUST = {r'(\w+)=(\d+)': 'early', r'(.{0,2})😀..[^a]': 'copyk'}
DECLINED = [
    (r'(?:(a+)(?=bc)|(a+))', L_LOOK), (r'(?:(a)(?=bc)|(\w))', L_LOOK), (r'(?:(a)(?=bc)|(a))', L_LOOK),
    (r'(?:(?<=fo)(a+)|(a+))', L_LOOK), (r'(?:(?<=ab{0})(b)|(b))', L_LOOK), (r'^(?!foo)(\w+) (\w+)$', L_LOOK),
    (r'(?:\G(a)|(a))', L_G), (r'^(?=.*\d)(\w+) (\w+)$', L_VM), (r'(?:(?=(a))a|b)', L_VM),
    (r'(a+|b)\1', L_VM), (r'(a|b(?1)c)(d)?', L_VM), (r'(?>a+|ab)(b|c)*', L_VM), (r'(a+)\K(b*)', L_VM), (r'(a+)(?C1)b', L_VM),
    (r'(\d{4})-(\d\d)', L_FIXED), (r'(|a)', L_FIXED), (r'(a|)', L_FIXED), (r'([a-z]*)', L_FIXED), (r'a+', L_FIXED),
    (r'(a(?:$|b))(?!c)', L_FIXED),
    (r'(?!)(a)?|(b)*', L_LOOK), (r'(a)?b(?=a?)', L_LOOK), (r'(a)?b(?=.)', L_LOOK, '-e', 'utf8'), (r'(a)?b(?!é)', L_LOOK, '-e', 'utf8'),
    # the DFA was tried and passed a limit: no construct here needs the VM; in the fourth one does
    (r'(a*)(.*)x.{14}', L_SEARCH), (r'(b)?(.{100})(b)*', L_SEARCH), (r'(a)?(?<=ab)c.*x.{14}', L_SEARCH), (r'(a+|b)\1.*x.{14}', L_VM),
    (r'((a)|ab){0,4000}c', L_MACHINE), (r'(?:^|,)((a)|ab){0,4000}c$', L_IT),   # the second: its part has none, then the whole
    ('^' + ','.join(['(.*)'] * 256) + '$', L_IT),
    (r'(a+)b*&\w+', "a program with '&'", '--features', 'all,bool-ops', '--no-captures'),
]


def _all(letters, longest):
    return [''.join(x).encode() for n in range(longest + 1) for x in itertools.product(sorted(set(letters))[:5], repeat=n)]


def named(seed=1, n=0, ns=1500):
    r = random.Random(seed)
    for p, letters, _, _, *u in NAMED:
        f = p[2:p.index(')')] if p.startswith(('(?m)', '(?s)')) else ''
        yield p, f, (p[4:] if f else p).encode(), bool(u), _all(letters, 5) + [
            ''.join(r.choice(letters) for _ in range(r.randrange(0, 40 if i % 9 else 90))).encode() for i in range(ns)]


def declined(seed=1, n=0):
    for p, _, *opts in DECLINED:
        yield ' '.join([p, *opts]), '', p.encode(), False, [b'ab'], dict(opts=opts)


def page(seed,n,ns=1500):                    # loops, options, nested groups over a, b and .
    r=random.Random(seed)
    def g(d):
        q=r.randrange(9 if d else 3)
        return r.choice('ab') if q<2 else '.' if q==2 else '('+g(d-1)+')' if q<5 else g(d-1)+g(d-1) if q<7 else '(?:'+g(d-1)+'|'+g(d-1)+')' if q==7 else '(?:'+g(d-1)+')'+r.choice(['*','+','?','*?','+?','??','{1,3}','{2}'])
    for i in range(n):
        p=g(6)
        while not 6<len(p)<60 or '(' not in p.replace('(?:',''):p=g(6)
        yield 'r%d.%d'%(seed,i),'',p.encode(),False,[bytes(r.choice(b'aabbc') for _ in range(r.randrange(0,14))) for _ in range(ns)]

Q=['*','+','?','*?','+?','??','{1,3}','{2}','{0,2}','{2,}','{1,2}?','{0,3}?','{3}']
def anchored(seed,n,utf=False,ns=900):
    """r412 lens `sound`'s grammar: every one-character assertion, `$` `\\z` `\\Z` also in the middle and quantified, empty branches, nullable bodies, flags,
    newlines, runs to 400 bytes; and every string to length 4 over five letters"""
    r=random.Random(seed*7919+utf)
    zero=['\\b','\\B','(?=a)','(?!a)','(?<=a)','(?<!b)','(?=\\n)','(?<=\\n)','(?![ab])','^','\\A','()','(?m:^)','(?m:$)','(?m:^)','(?m:$)','(?:|a)','(|a)','(a|)','(?<=\\w)','(?!\\n)','(?=[b ])','$','\\z','\\Z','(?:\\b)?','(?:$)*']
    at=['a','b','.','a','b','[ab]','[^a]','\\w','\\W','\\n',' ','(?i:a)','(?s:.)','[a-c]'] if not utf else ['a','é','.','[é-ü]','[aé]','€','[^a]','b','😀','.']
    if utf:zero=[z for z in zero if 'w' not in z and '\\b' not in z and '\\B' not in z]
    def g(d):
        q=r.randrange(14 if d else 4)
        if q<3:return r.choice(at)
        if q==3:return r.choice(zero)
        if q<6:return '('+g(d-1)+')'
        if q<8:return g(d-1)+g(d-1)
        if q==8:return g(d-1)+g(d-1)+g(d-1)
        if q==9:return '(?:'+g(d-1)+'|'+g(d-1)+')'
        if q==10:return '('+g(d-1)+'|'+g(d-1)+(('|'+g(d-1)) if r.random()<.3 else '')+')'
        if q==11:return '(?:'+g(d-1)+')'+r.choice(Q)
        return '('+g(d-1)+')'+r.choice(Q)
    al='aabb A\nc' if not utf else 'aabéü€😀\nc';ex=[''.join(x).encode() for L in range(5) for x in itertools.product('ab \nA' if not utf else 'aé€\nb',repeat=L)]
    for i in range(n):
        while 1:
            p=g(5)
            if r.random()<.2:p+=r.choice(['$','\\z','\\Z','(?:$|b)','(?:\\z|a)','$\\n?'])
            if 4<len(p)<70 and '(' in p.replace('(?',''):break
        f=''.join(c for c in 'ism' if r.random()<.15) if not utf else ''.join(c for c in 'sm' if r.random()<.15);s=[]
        for k in range(ns):
            L=r.randrange(0,14) if k%3 else r.randrange(14,30)
            if k%30==0:L=r.randrange(60,400)
            if k%4==0:
                x=''
                while len(x)<L:x+=r.choice(al)*r.randrange(1,2+L//3)
            else:x=''.join(r.choice(al) for _ in range(L))
            s.append((x+('\n' if k%7==0 else '')).encode())
        yield 'a%d.%d'%(seed,i),f,p.encode(),utf,s+ex
    yield from newline_ends(seed,n//4,utf)


def newline_ends(seed, n, utf=False, ns=300):
    """branches that end by crossing a newline, most of them the text's last one: what they write there may be all that tells two
    branches apart (r416 F1; 56 million matches of the other random patterns missed it). A quarter as many as `anchored` has"""
    r = random.Random(seed * 104729 + utf)
    a, b = ('a', 'b') if not utf else ('é', '€')
    head = [a, b, a, b, '(%s)' % a, '(%s)' % b, '[%s%s]' % (a, b), '(.)', '.', a + '?', '(%s)?' % b, '(?:%s|(%s))' % (a, b), '(?s:.)', '']
    over = ['$(\\n)', '$\\n', '$(\\n)', '$\\n', '\\Z(\\n)', '(\\n)', '\\n', '$()\\n', '(?:$(\\n))?', '(?:$\\n)?', '(?m:$)(\\n)', '$\\n(%s)?' % a]
    texts = _all(a + b + '\n', 5) + [(''.join(r.choice(a + b + '\n') for _ in range(r.randrange(6, 30))) + '\n').encode() for _ in range(ns)]
    for i in range(n):
        p = ''
        while '(' not in p.replace('(?', ''):
            p = '|'.join(r.choice(head) + r.choice(over) for _ in range(r.choice([2, 2, 2, 3])))
            p = '(?:%s)%s' % (p, r.choice(['', '', '', '', '?', '??', '*', '+', '{1,2}']))
            p = r.choice(['', '', '', '(%s)?' % a, b + '*', '(?:%s|(%s))*' % (a, b)]) + p + r.choice(['', '', '', '', '\\z', '(%s)?' % b])
        yield 'n%d.%d' % (seed, i), '', p.encode(), utf, texts
def family(seed,n=0,ns=1500):                # r412's: an optional group, a loop with a group, a tail that takes the loop's last byte
    r=random.Random(seed);s=[bytes(r.choice(b'aabbc') for _ in range(r.randrange(0,14))) for _ in range(ns)]
    for o in['(a)?','(.)?','(b)?','(?:(a)|.)?','(?:(a)b)?','(a|)','(a){0,2}','(.){1,2}','(a)?(b)?']:
        for l in['(.)*','(a)*','(?:(a)|b)*','(.)+','(?:(.))*?','(a|b)+','(?:.(.)?)*']:
            for t in['a','.','(a)','(.)','(.*)','(a|b)','(a)*','(.)(.)','.(.)','b','(.)b']:yield o+l+t,'',(o+l+t).encode(),False,s

def big28(seed=0,n=0,mut=3000):
    for n,f,p,o,t in big.rows():
        r=random.Random(n);L=t.split(b'\n');al=bytes(set(t));mu=[]
        for _ in range(mut):
            x=bytearray(r.choice(L))[:400]
            for _ in range(r.randrange(1,5)):
                i=r.randrange(len(x)+1)
                if r.random()<.5:x[i:i+1]=bytes([r.choice(al)])
                elif r.random()<.5:x[i:i]=bytes([r.choice(al)])
                else:x[i:i+r.randrange(6)]=b''
            mu.append(bytes(x))
        yield n,f,p,False,[t]+[x[:4000] for x in L]+mu


def fields(seed=1, n=0):
    """8 to 64 comma fields: what the slot analysis costs, and a chain of 63 registers"""
    for k in (8, 16, 32, 64):
        p = '^' + ','.join(['(.*)'] * k) + '$'
        # libpcre2 tries split after split of that; here only the first field can hold a comma, which is what greedy fields do
        judge = '^(.*)' + ',([^,\n]*)' * (k - 1) + '$'
        yield p, 'm', p.encode(), False, [b','.join([b'ab', b'', b'c'][(i + j) % 3] for i in range(k + j)) for j in range(3)], dict(judge=judge.encode())


BODIES = ['()|a', 'a|()', '(a)|()', '()|(a)', '(a)?', '(a)??', '(a*)', '(a*?)', '(|a)b?', 'a|()|b', '()(a)?', '(a?)(b?)', '(a??)(b)?',
          '(a)|\\b()', '$()|(a)', '(a)|(b)|']
LOOPS = ['*', '*?', '+', '+?', '{2,}', '{2,}?', '{3,}', '{1,3}', '{1,3}?', '{0,2}', '{0,2}?', '{2,3}', '{2,3}?', '{2}', '{3}', '++', '*+', '?+']


def empties(seed=1, n=0):
    """(one in `n`, where given) every body here can match empty and holds a group; every kind of repeat over it, alone, with a tail, and one deep in another"""
    subs = _all('abc', 6) + [x + b'\n' for x in _all('ab', 4)]
    k = -seed
    for b in BODIES:
        for q in LOOPS:
            x = '(?:%s)%s' % (b, q)
            for p in [x + t for t in ('', 'b', 'c', '$', '(b)?', '.')] + ['(?:%s%s)%s' % (x, t, o) for t in ('', 'b?', '|c') for o in LOOPS[::3] + ['+?']]:
                k += 1
                if n and k % n:
                    continue
                yield p, '', p.encode(), False, subs


def get(pop, seed, n):
    g = dict(named=named, declined=declined, page=page, anchored=anchored, family=family, big=big28, empties=empties, fields=fields).get(pop)
    if pop == 'utf8':
        return anchored(seed, n, True)
    return g and g(seed, n)


def expect(pop):
    """by pattern, what declines it ('' : it has a finish); None: the population does not say"""
    if pop in ('big', 'family', 'fields'):
        return collections.defaultdict(str)     # all have one
    if pop == 'named':
        return {p: d for p, _, _, d, *_ in NAMED}
    if pop == 'declined':
        return {' '.join([p, *opts]): d for p, d, *opts in DECLINED}
    return None
