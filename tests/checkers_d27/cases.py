# cases.py -- the case table for the u2fd27 spec-first tests. Derived from the PROMISES in
# docs/design/checkers_d27_extract.md only. Keys:
#  p promise id; pat; fl flag list; lev/dfl expected engine under lever / default
#  ('dfa','vm','refuse','ok' = compiles any engine, None/'?' = not checked); eng '--engine=..';
#  alpha/extra subject alphabet; subs extra explicit (subject, from_in_chars); why_lev/why_dfl regex;
#  offs acceptable offsets for a refusal/why; s1_equiv pattern libpcre2 accepts standing for S1's rewrite
import re
C = []
def add(p, pat, fl=(), lev="dfa", dfl="vm", **kw):
    if p.startswith("P6") and dfl == "vm":
        dfl = "?"          # P6 cells gate answers; engines are gated by the P2/P3 rows
    d = dict(p=p, pat=pat, fl=list(fl), lev=lev, dfl=dfl); d.update(kw); C.append(d)

U = ["-e", "utf8"]
UU = ["-e", "utf8", "--ucp"]
# ---------------------------------------------------------------- P2/P3 hosted, ascii
host = r"""a(?=bc)
a(?!bc)
(?<=ab)c
(?<!ab)c
(?<=ab|cde)f
(?<=ab|a)c
(?=a{1,3}b)a
(?<=a{2,3})b
(?<![a-c]{2})d
(?<=\d{2})x
(?<=a.)c
(?s)(?<=a.)c
a(?=b)(?=bc)
a(?=b)(?!bd)
(?<=a)(?<=ba)c
(?<=ab)c|(?<=de)f
x(?=ab)|y(?<=ay)
a(?=bc)|d(?<=cd)
x*(?<=ab)c
(?<=ab)c*
(?<=ab){2}c
(?<=ab)\bc
(?<=ab)
(?<!ab)
(?=ab)
(?!ab)
(?i)(?<=AB)c
(?=a{2}b)a
(?=a{0,2}b)a
(?=a{1,2}?b)a
(?=a?b)a
(?=a??b)a
(?=a{0,1}?b)a
(?=(?:ab){1,2}c)a
(?=(?:ab|c){2}d)a
(?<=a{0,2}b)c
(?<=ab?)c
(?<=a?b)c
(?<=a{0,1}b{0,1})c
(?<=a??b)c
(?<=(?:ab){1,2})c
(?<=a{2})b
(?<=a{3})b
(?<=a{1,3}?)b
(?<=a|bc|def)g
(?<=ab|c)d
(?<!a|bc)d
(?<!ab|c)d
(?=ab|c)a
(?!ab|c)a
(?=a|bc|def)d
(?<=abc)d
(?<=abcd)e
(?<!abc)d
(?<=[ab]{2})c
(?<=[^a]{2})c
(?<=[^a][ab])c
(?<=.{2})c
(?<=.{1,2})c
(?<=\w\d)c
(?<=\W\s)c
(?<=\D\S)c
(?=\d\w)a
(?=\D\W)a
(?<=\s\s)c
(?<!\d\d)c
(?=[ab][cd])a
(?![ab][cd])a
(?=[^a][^b])c
(?=..)a
(?!..)a
(?s)(?=..)a
(?=a.)a
(?<=a)(?=b)
(?<=a)(?=bc)
(?<=ab)(?=c)
(?<=ab)(?!c)
(?<!ab)(?=c)
(?=ab)(?=abc)a
(?=ab)(?!abc)a
(?<=ab)(?<=b)c
(?<!a)(?<!b)c
(?=ab)(?<=b)a
(?<=xa)(?=bc)b
a(?=b)b(?<=ab)c
(?=ab)a(?=bc)b
(?<=ab)c(?=de)
(?<!ab)c(?!de)
(?<=ab)c(?!de)
(?<!ab)c(?=de)
(?:a(?=bc))+
(?:a(?=bc)){2,5}
(?:a(?=bc)){2,5}?
(?:a(?=bc))+?b
(?:a(?=ab))+b
(?:a(?!ab))+
(?:a(?=ab))*b
(?:(?=ab)a)*b
(?:(?<=ab)c)+
(?:(?<=ab)c)*
(?:(?<!ba)a)+
(?:(?<!ba)a){2,3}
(?:b(?<=ab))+
(?:a(?=bc)|b)+
(?:a(?=bc)|b(?<=ab))+c
(?:a(?=bc))?b
(?:a(?=bc))??b
(?:a(?=bc)){0}b
(?:a(?=bc)){3}
(?:ab(?=c)){1,2}c
(?:(?=ab)a|c)+
(?=ab)a|(?=a+c)a
a(?=bc)|b(?=(c))
(?<=ab)c|(?<=a(?=b))b
(?=ab)a|a(?=b*c)
(?=ab)a|(?!ab)b
(?=ab)ab|b(?<=ab)c
a(?=bc)b?c
(?=ab)a(b|c)
(?=ab)(?:a|b)+
((?=ab)a)
(a(?=bc))
(?<=ab)(c|d)
(?=a)|b
(?<=a)|b
(?=ab)|(?<=cd)
x|(?=ab)
(?=ab)?a
(?<=ab)?c
(?=ab)*a
(?=ab){2}a
(?<=ab)+c
(?:(?=ab)|c)a
(?=a{1,3})a{2}
(?<=a{1,3})a{2}
(?=ab)\w
(?=ab)\W
(?=ab)\b
(?<=ab)\B
(?=ab)^a
(?<=ab)$
(?<=ab)c$
(?=ab)a$
(?=ab).b
(?<=ab)\n
a(?=\n)
a(?=b\n)
(?<=a\n)b
(?<=\nb)c
(?m)(?<=a\n)b
(?=ab)(?s).
(?<=\x41)b
(?=\x61\x62)a
(?<=a\x{62})c
(?<=\t\t)x
(?<=\.\.)x
(?<=[.])x
(?<=\\\\)x
(?<=\()x
(?<=\[\])x
(?=\|\|)\|
(?<=\*\+)x
(?i)(?=AB)a
(?i)(?<![A-C]{2})d
(?i:a(?=bc))
(?i:a)(?=bc)
(?=(?i)ab)a
(?<=(?i)ab)c
(?<=(?i:a)b)c
(?<=a(?i:b))c
(?=a(?i)b)a
(?x) a (?= b c )
(?x) (?<= a b ) c
(?x)(?<=a b|c d)e
(?-i)(?<=ab)c
(?i)(?<=a)(?-i)(?<=b)c
(?s:(?<=a.)c)
(?s)(?=a.b)a
(?=a.b)a
(?<=a[\n])c
(?<=ab)(?=)c
(?=)(?<=a)b
(?<=a(?:)b)c
(?=(?:a|b)(?:c|d))a
(?<=(?:a|bc)(?:d|ef))g
(?<=(?:a|bc){2})d
(?<=(?:a|bc){1,2})d
(?=a(?:b|c)?d)a
(?<=a(?:b|c)?d)e
(?<=a(?:b)?){1,2}c
(?<=a)b|(?<!a)c
(?<!a)b|(?<=a)c
(?<=a)b|(?<=b)c|(?<=c)d
(?=ab)a|(?=bc)b|(?=cd)c
(?<=ab)c|(?<!ab)d
(?=ab)a|(?!ab)d
(?<=ab)cd|(?<=ab)ce
(?<=ab)cd(?=e)|(?<=ab)ce(?!f)
""".split("\n")
MOVE_VM = ['(?<=ab)c|(?<=a(?=b))b', '(?=ab)a|(?=a+c)a', 'a(?=bc)|b(?=(c))', '(?=ab)a|a(?=b*c)', '(?=ab)a(b|c)', '((?=ab)a)', '(a(?=bc))', '(?<=ab)(c|d)']
for h in host:
    if h.strip():
        if h in MOVE_VM:
            add("P4/P5-mixed", h, lev="vm", dfl="vm")
        else:
            add("P2/P3", h, dfl="?")
# (?<=^)a is not hosted by the DFA (a zero-width ^ body): filed under P4, the same expectations as before
# (lever vm, default not checked) it carried when add() special-cased it inside the P2/P3 rows (r187 F16)
add("P4", r"(?<=^)a", lev="vm", dfl="?")
# fix hosted ones where the expectation differs from the plain row: lookahead/behind of one char set
# are covered by onech below; these 'host' rows with one-char bodies are dfa under the default too.
for c in C:
    pass

# ---------------------------------------------------------------- one-char-set bodies: dfa both modes
onech = r"""(?<=a)b
(?=a|b)a
(?<=[ab])c
(?:a(?=b))+b
(?<=a)b?c
a(?=b)b|a(?!b)c
(?!a)b
(?<!\d)x
(?=\w)a
(?<=.)x
(?<=a|b)c
(?!a|b)c
(?<![ab])c
(?=[^a])b
(?<=[^a])b
(?<=a)(?<=a)b
(?=a)(?=a|b)a
(?<=\d)x
(?<=\W)x
(?<=\S)x
(?!\s)x
(?=a)
(?<=a)
(?!a)
(?<!a)
(?:(?<=a)b)+
(?:a(?=a))*b
(?<=a)b|(?<=b)c
x(?=a)|y(?!a)
(?i)(?<=A)b
(?<=a)(?i)B
(?s)(?<=.)a
""".split("\n")
for h in onech:
    if h.strip():
        add("P2/P3-onech", h, dfl="dfa")

# ---------------------------------------------------------------- P4: inadmissible, stay vm, same answers
inadm = r"""(?=(a))a
(?=a+b)a
(?=a*b)a
(?=a{2,}b)a
(?=a+?b)a
(?=a*?b)a
(?=a++b)a
(?!a+b)a
(?!a*b)a
a(?=.*b)
a(?!.*b)
(?=(?:ab)+)a
(?=(?:ab)*c)a
(?=a{1,}b)a
(?=ab+)a
(?=a.*)a
(?=ab*c)a
(?<=a(?=b))b
(?<=(?<=a)b)c
(?=(?=a)a)a
(?<=a(?!b))c
(?!(?<=a)b)b
(?<!a(?=b))b
(?<!(?<=a)b)c
(?=(?!b)a)a
(?!(?!a)b)b
(?=a(?=b))a
(?=a(?<=a))a
(?<=a(?<!b))c
(?>a(?=b))b
(?=(?>ab))a
(?<=(?>ab))c
(?!(?>ab))a
(?=a?+b)a
(?=a{1,2}+b)a
(?<=a?+b)c
(?<=a{1,2}+b)c
(?=a{0,2}+b)a
(?<=ab?+)c
(?=(?:ab)?+c)a
(?<=(?:ab){1,2}+)c
(?*a(?=b))ab
(*napla:a(?=b))ab
(?=a$)a
a(?=b$)
a(?=b\b)
a(?=b\B)
a(?=b\z)
a(?=b\Z)
(?=\Aa)a
(?=\ba)a
(?=\Ba)b
(?!\ba)b
(?=^a)a
(?m)(?=^a)a
(?m)a(?=b$)
(?<=\Aab)c
(?<=^a)b
(?<=a$)b
(?<=\ba)b
(?<=a\b)b
(?<=a\B)b
(?<=\Ba)b
(?<=a\z)b
(?<=a\Z)b
(?<=\Ga)b
a(?=\Gb)
(?<!^a)b
(?<!a\b)b
(?<!\bab)c
(?!a\b)a
(?!a$)a
(a)(?<=\1)b
(a)(?=\1)a
(a)(?!\1)b
(a)(?<!\1)b
(?<n>a)(?=\k<n>)a
(a)(?<=a)b
(a)(?=(?1))a
(a)(?=(?1)b)a
(?=(?R))a
(?=a(?R)?)a
(?<=a)(?=(?R))b
""".split("\n")
for h in inadm:
    if h.strip():
        add("P4", h, lev="vm", dfl="vm")

# ---------------------------------------------------------------- P4/P5 captures outside + other reasons for vm
p5 = r"""(a)(?=bc)
(a)(?!bc)
(a)(?<=a)b
(a)(?<=ab)c
(?<=ab)(c)
(?=ab)(a)
(?=ab)(a)(b)
(?=ab)a(?:(b)|c)
(?=ab)(?<n>a)
(?<=ab)c(?<n>d)?
(a)(?=ab)\1
(?=ab)(a)\1
(a)(?=b)\1?b
(?=ab)a(?>b)
a(?=bc)(?>bc)
(?>a(?=bc))bc
(?=ab)a(?1)?(a)?
(a)(?=ab)(?1)
(?<=ab)\Kc
a\K(?=b)b
(?=ab)\Ka
(?>(?=ab)a)b
(?<=ab)(?>c)
(?:(a)|b)(?<!ab)c
""".split("\n")
for h in p5:
    if h.strip():
        add("P5", h, lev="vm", dfl="vm")

# ---------------------------------------------------------------- hosted lookaround beside constructs that are DFA-able anyway
for h in [r"(?=ab)a++b", r"(?=ab)a?+b", r"(?<=ab)c++", r"(?<=ab)c*+", r"(?<=ab)c?+d", r"\G(?=ab)a", r"(?=ab)\Aa", r"(?=ab)a\Gb",
          r"(?=ab)(?:a)(?(DEFINE)(?<x>q))b", r"(?<=ab)c{2,3}+", r"(?=ab)a(?:b|c)*+", r"(?<=ab)c(?:d|e)*+f"]:
    add("P3-neighbour", h, lev="dfa", dfl="?")

# ---------------------------------------------------------------- P8 never-match
nev = r"""ab(?<=cb)
(?=ab)ac
a(?!a)(?=a)
(?<=a)(?<!a)b
(?=a)(?!a)
(?!)
(?<!)
a(?!)
a(?<!)b
x(?=y)(?=z)
(?<=a)(?<=b)c
(?=ab)(?=ac)a
(?!a)a
(?<!a)(?<=a)
(?<=ab)b(?<!ab)
(?=a)(?!a|b)
(?<=ab)(?<!b)c
ab(?<=x)
a(?!b|c)(?=b)
(?=a|b)(?!a|b)
(?=abc)(?!ab)a
(?<=abc)(?<!bc)
(?=a)(?<=b)
(?=ab)(?!a)a
(?<!a)(?<=a)b
a(?=b)(?<=c)b
(?<=a|b)(?<!a|b)c
(?=a{1,2}b)(?!a{1,2}b)a
""".split("\n")
# the never-matches of lookahead-only/behind-only that are NOT empty machines are left to the
# answers; only the answers are gated for those. 'nm' marks cases the extract/promise names or
# that are plain contradictions between two lookarounds.
for h in nev:
    if h.strip():
        add("P8", h, lev="dfa", dfl="?", nm=True)

# ---------------------------------------------------------------- P6 start offsets (explicit)
for pat, subs in [
    (r"(?<=ab)c", [("abc", 2), ("abc", 3), ("zabc", 1), ("abcabc", 3), ("abcabc", 2), ("abcabc", 6), ("abcabc", 5), ("ab", 2), ("abcc", 3)]),
    (r"(?<!ab)c", [("abc", 2), ("abc", 3), ("abcxc", 3), ("abcc", 3), ("abcc", 2)]),
    (r"(?!ab)", [("abab", 1), ("abab", 0), ("abab", 4), ("abab", 3), ("", 0)]),
    (r"(?<=a)(?=b)", [("ab", 1), ("ab", 0), ("ab", 2), ("abab", 2)]),
    (r"(?<=abc)(?=d)", [("abcd", 3), ("abcd", 2), ("abcd", 4), ("abcdabcd", 4)]),
    (r"(?<=a{2,3})b", [("aab", 2), ("aab", 1), ("aab", 0), ("aaab", 3), ("aaab", 1), ("aaaab", 4), ("ab", 1)]),
    (r"a(?=bc)", [("abc", 0), ("abc", 1), ("abcabc", 1), ("abcabc", 3), ("ab", 0), ("abcab", 3)]),
    (r"(?=ab)", [("ab", 0), ("ab", 1), ("ab", 2), ("xabab", 2)]),
    (r"(?<![ab])(?<!c)x", [("abx", 2), ("zx", 1), ("x", 0), ("cx", 1)]),
]:
    add("P6", pat, subs=subs, only_subs=True)
add("P6", r"(?<=^)a", lev="vm", subs=[("a", 0), ("ba", 1)], only_subs=True)   # not hosted: vm under the lever (r187 F16)
# lookbehind reach crossing from and subject start
for n in (1, 2, 3, 5, 8):
    add("P6", "(?<=a{%d})b" % n, subs=[("a" * n + "b", k) for k in range(0, n + 2)] +
        [("a" * (n - 1) + "b", k) for k in range(0, n + 1)] + [("z" + "a" * n + "b", k) for k in range(0, n + 3)],
        only_subs=True)
    add("P6", "(?<!a{%d})b" % n, subs=[("a" * n + "b", k) for k in range(0, n + 2)] +
        [("a" * (n - 1) + "b", k) for k in range(0, n + 1)] + [("z" + "a" * n + "b", k) for k in range(0, n + 3)],
        only_subs=True)
add("P6", r"(?<=a{1,4})b", subs=[("aaaab", k) for k in range(6)] + [("aaaaab", k) for k in range(7)] + [("aab", k) for k in range(4)], only_subs=True)
add("P6", r"a(?=b{1,3}c)", subs=[("abbbc", k) for k in range(6)] + [("abbbbc", k) for k in range(7)] + [("abbb", k) for k in range(5)], only_subs=True)
# empty matches then next search from the empty match end (iterate searches)
for pat in [r"(?<=a)", r"(?<!a)", r"(?=a)", r"(?!a)", r"(?<=ab)", r"(?<=a)(?=b)", r"(?<=ab)c*", r"(?<!ab)", r"(?=ab)", r"(?<=a|b)(?!a)", r"(?<=ab)(?=)"]:
    subs = []
    for s in ["abab", "aabb", "ba", "ab", "", "a", "aab", "xaby", "abcabc", "cab"]:
        subs += [(s, k) for k in range(len(s) + 1)]
    add("P6-empty", pat, subs=subs, only_subs=True, dfl="vm" if len(pat) > 7 and ("ab" in pat) else None,
        lev=None)

# ---------------------------------------------------------------- UTF (P7)
UA = ["a", "é", "€", "😀", "x", "b", "É"]
utf = r"""(?<=é)x
(?<=\x{e9}|ab)x
(?<=.)x
(?<=..)x
(?<!é)x
a(?=é)
a(?!é)
a(?=\x{20ac})
(?<=\x{20ac}{1,2})x
(?<=\x{1F600})x
(?<=[^a]{2})b
(?<=[é])x
(?<=[^é]{2})x
(?i:(?<=É))x
(?<=€€)x
(?<=é€)x
(?<=€é)x
(?<=😀é)x
(?<=é😀)x
(?<=😀{1,2})x
(?<!😀)x
(?<!é€)x
(?<!..)x
(?<=.{1,3})x
(?<=.{2})x
(?<=a.)x
(?<=.a)x
(?<=.é)x
(?<=é.)x
(?=é€)é
(?=€😀)€
(?!é€)é
(?!.)
(?=..)a
(?!..)a
(?=.{2,3})a
a(?=.é)
a(?=é.)
a(?=...)
a(?!...)
x(?=😀)
x(?!😀)
é(?=€)
é(?=a|€)
(?<=é|€)x
(?<=é|€€)x
(?<=ab|é)x
(?<=[a-z]é)x
(?<=[é-€])x
(?<=[^a-z]{2})x
(?<=\W\W)x
(?<=\w\w)x
(?<=\s)x
(?=\w\W)a
(?i)(?<=É)x
(?i)(?<=é)x
(?i)(?=É)é
(?i)(?<=É€)x
(?i)(?<=[É])x
(?i)(?<![É])x
(?i)(?=[é€])É
(?<=\x{3a3})x
(?i)(?<=\x{3a3})x
(?i)(?<=ς)x
(?i)(?<=σ)x
(?i)(?<=Σ)x
(?i)(?=ß)s
(?i)(?<=ſ)x
(?i)(?<=k)x
(?i)(?<=\x{212a})x
(?<=é)(?=€)
(?<=é)(?!€)
(?<!é)(?=€)
(?<=é)€|(?<=€)é
(?:é(?=€))+
(?:é(?=€)){2,3}
(?:(?<=é)€)+
(?<=é)c*
x*(?<=é)y
(?<=\x{1f600})(?<=.)x
(?<=.)(?<=é)x
""".split("\n")
for h in utf:
    if h.strip():
        add("P7", h, fl=U, alpha=UA + ["Σ", "σ", "ς", "ß", "s", "k"] if ("Σ" in h or "ß" in h or "3a3" in h or "212a" in h or "ſ" in h or "σ" in h or "ς" in h or "k" in h) else UA, lev="dfa", dfl="?")
# non-UTF variants: é is two bytes
nonutf = [r"(?<=é)x", r"(?<=..)x", r"(?<=.)x", r"(?<=\x{e9}|ab)x" if False else r"(?<=\xe9|ab)x", r"(?<!é)x", r"a(?=é)", r"(?<=é{1,2})x", r"(?<=[é])x",
          r"(?<=[^a]{2})b", r"(?<=\xc3\xa9)x", r"(?<=\xc3)x", r"a(?=\xc3)", r"(?<=.{3})x", r"(?<!..)x", r"(?<=€)x", r"(?<=😀)x"]
for h in nonutf:
    add("P7-byte", h, alpha=UA, lev="?", dfl="?")
# UTF + ucp / caseless composition
for h in [r"(?<=ab)c", r"(?<=\w\w)c", r"(?<=\w)c", r"(?<=\W)c", r"(?=\w\w)a", r"(?<=\d\d)x", r"(?<=\s\s)x", r"(?<![[:alpha:]]{2})x", r"(?<=[[:upper:]]{1,2})x", r"(?<=\p{L}\p{L})x", r"(?<=\p{Lu}\p{Ll})x", r"(?=\p{Greek}\p{Greek})a",
          r"(?<=\X)x", r"(?<=\R)x"]:
    add("P7-ucp", h, fl=UU, alpha=UA + ["1", " ", "Σ", "٣"], lev="?", dfl="?")
for h in [r"(?<=ab)c", r"(?<=ab|É)x", r"(?=aB)a", r"(?<![é]{2})x", r"(?<=\w\w)x", r"(?<!É)x"]:
    add("P7-ci", h, fl=["-i"], alpha=UA + ["A", "B"], lev="?", dfl="?")
    add("P7-ci", h, fl=U + ["-i"], alpha=UA + ["A", "B"], lev="?", dfl="?")
    add("P7-ci", h, fl=UU + ["-i"], alpha=UA + ["A", "B"], lev="?", dfl="?")
    add("P7-ci", h, fl=["--ucp", "-i"], alpha=UA + ["A", "B"], lev="?", dfl="?")
# the extract's own utf rows incl. (?aW)
add("P7", r"(?aW)(?<=ab)c\b", fl=UU, alpha=["a", "b", "c", " ", "é"], lev="dfa", dfl="?")
add("P7", r"(?<=ab)c\b", fl=U, alpha=["a", "b", "c", " ", "é", "d"], lev="dfa", dfl="?")
add("P7", r"(?<=ab)c", fl=UU, lev="dfa")
add("P7", r"(?<=ab)c", fl=["-i"], lev="dfa")

# ---------------------------------------------------------------- P10 excluding shape A
FIRST_LA = re.compile(r"\(\?(<=|<!|=|!)")
def p10(pat, eng_auto=False):
    # extract P10: the why and the refusal name the EARLIEST DFA-excluding node (in these patterns the first
    # lookaround), with its own spelling and offset.
    m = FIRST_LA.search(pat)
    off = m.start(); sp = "(?" + m.group(1) + "...)"
    why_re = "^" + re.escape("(\\?" + m.group(1) + "...) at pattern offset ") + "(%d)$" % off
    add("P10", pat, lev="vm", dfl="vm", why_lev=why_re, why_dfl=why_re, offs=[off], alpha=list("abcdz\n"))
    add("P10", pat, lev="refuse", dfl="refuse", eng="--engine=dfa", offs=[off], off_re=True, alpha=list("abcd"), subs=[("abc", 0)], only_subs=True,
        msg_has="pcrec: %s requires the VM engine, which --engine=dfa excludes" % sp)
    if eng_auto:
        add("P10", pat, lev="vm", dfl="vm", eng="--engine=auto", why_lev=why_re, why_dfl=why_re, offs=[off], alpha=list("abcdz\n"))
for _p in [r"(?<=ab)c|^d", r"^(?<=ab)c", r"\A(?<=ab)c", r"\G(?<=ab)c", r"\Gab(?<=cb)", r"(?m)^(?<=a\n)b", r"^(?<!ab)c", r"\A(?<!ab)c",
           r"(?<=ab)c|\Ad", r"(?<=ab)c|\Gd", r"(?<!ab)c|^d", r"^(?<=ab)", r"^x(?<=ab)", r"^(?<=a|bc)d", r"^(?<=a{1,2})b", r"(?:^)(?<=ab)c",
           r"^(?:(?<=ab)c)", r"^(?<=ab)c*"]:
    p10(_p)
# a lookahead EARLIER than the lookbehind is the named node (extract 3.7); also without the lever and under --engine=auto
for _p in [r"^(?=ab)(?<=ab)a", r"\A(?=ab)(?<=ab)a", r"(?m)^(?=ab)(?<=ab)a", r"\G(?=ab)(?<=ab)a", r"^x(?=ab)(?<=ab)a", r"^(?=a{1,2}b)(?<=ab)a",
           r"^(?!ab)(?<=ab)a", r"(?=ab)(?<=ab)a|^d", r"^(?<=ab)(?=ab)a"]:
    p10(_p, eng_auto=True)
# no exclusion
for pat, lev in [(r"^(?=ab)a", "dfa"), (r"\A(?=ab)a", "dfa"), (r"(?m)^(?=ab)a", "dfa"), (r"\G(?=ab)a", "dfa"), (r"^(?!ab)a", "dfa"), (r"^(?=a{1,2}b)a", "dfa"),
                 (r"^(?<=a)b|c", "dfa"), (r"(?m)^(?<!a)b", "dfa"), (r"(?<=ab)c$", "?"), (r"(?<=ab)c\z", "?"), (r"(?=ab)a$", "?"), (r"a^(?<=ab)c", "?"), (r"(?<=ab)^c", "?"), (r"(?<=ab)c|d^", "?")]:
    add("P10", pat, lev=lev, dfl="?", alpha=list("abcdz\n"))
    add("P10", pat, lev="ok", dfl="?", eng="--engine=dfa" if lev == "dfa" else None, alpha=list("abcdz\n")) if lev == "dfa" else None

# ---------------------------------------------------------------- P11 excluding shape B
P11_RE = r"\(pattern offset (\d+)\)"
p11_ref = [r"\b(?<=ab)c", r"(?<=ab)c\b", r"(?<=ab)c\B", r"a(?=bc)\b", r"(?<=ab)c|\Bd", r"(?<=ab)\bc", r"a\b(?=bc)", r"(?=ab)\ba", r"(?<!ab)\Bc",
           r"(?:(?<=ab)c)\b", r"\b(?:(?<=ab)c)", r"(?<=ab)(?:c|\b)", r"(?<=ab)c(?:\b)", r"a(?!bc)\b", r"(?<!ab)c\B", r"\B(?=ab)a",
           r"(?<=ab)c\b(?<=bc)", r"(?=ab)a(?=b)\b", r"\b\b(?<=ab)c", r"(?<=ab)c(?:\bx|\By)", r"(?:\b)+(?<=ab)c", r"(?<=ab)(?:c\b)+",
           r"(?<=a{1,2})b\b", r"(?<=a|bc)d\b", r"(?<![ab]{2})c\b", r"(?=a{1,2}b)\ba", r"x\b(?<=ab)c", r"(?<=ab)c\b|d", r"d|(?<=ab)c\b", r"\bd|(?<=ab)c",
           r"(?m)(?<=ab)c\b", r"(?s)(?<=a.)c\b", r"(?i)(?<=ab)c\b", r"(?<=ab)c\b\b"]
for pat in p11_ref:
    add("P11", pat, fl=UU, lev="refuse", dfl="?", off_first_lookaround=True, alpha=list("abcdxé _"))
    # restricted word set: compiles, hosted, libpcre2's answers
    add("P11-ok", "(?aW)" + pat, fl=UU, lev="dfa", dfl="?", alpha=list("abcdxé _"))
    # no ucp: compiles
    add("P11-ok", pat, fl=U, lev="dfa", dfl="?", alpha=list("abcdxé _"))
    add("P11-ok", pat, fl=["--ucp"], lev="dfa", dfl="?", alpha=list("abcdx _"))
    add("P11-ok", pat, lev="dfa", dfl="?", alpha=list("abcdx _"))
add("P11-ok", r"(?<=ab)c(?aW)\b", fl=UU, lev="dfa", dfl="?", alpha=list("abcdxé _"))
add("P11-ok", r"a(?=bc)\w", fl=UU, lev="dfa", dfl="?", alpha=list("abcdxé _"))
add("P11-ok", r"(?<=ab)c\w\W\d\s", fl=UU, lev="dfa", dfl="?", alpha=list("abcdxé _1"))
add("P11-ok", r"(?<=ab)c(?:(?aW)\b)", fl=UU, lev="dfa", dfl="?", alpha=list("abcdxé _"))
add("P11-ok", r"(?<=ab)c(?aW:\b)", fl=UU, lev="dfa", dfl="?", alpha=list("abcdxé _"))
add("P11-ok", r"(?<=a)b\b", fl=UU, lev="ok", dfl="?", alpha=list("abcdxé _"))     # one-char body: not hosted
add("P11-ok", r"(?=a)\ba", fl=UU, lev="ok", dfl="?", alpha=list("abcdxé _"))
add("P11", r"(?<=ab)c\b", fl=["-i"] + UU, lev="refuse", dfl="?", alpha=list("abcdxé _AB"))
add("P11", r"\b(?aW)(?<=ab)c", fl=UU, lev="?", dfl="?", alpha=list("abcdxé _"))
add("P11", r"(?<=ab)(?aW)c\b", fl=UU, lev="dfa", dfl="?", alpha=list("abcdxé _"))
add("P11", r"\bx(?<=\bx)", fl=UU, lev="refuse", dfl="refuse", no_off=True)
add("P11", r"(?<=ab)c\b", fl=UU, lev="refuse", dfl="refuse", only_default_refuse=True)

# ---------------------------------------------------------------- P12 default unchanged, contrast
add("P12", "a(?=bc)", lev="dfa", dfl="vm", why_dfl=r"\(\\\?=\.\.\.\) at pattern offset 1")
add("P12", "(?<=ab)c", lev="dfa", dfl="refuse", eng="--engine=dfa", only_default_check=True, subs=[("abc", 0)], only_subs=True)
add("P12", "(?<=ab)c", lev="dfa", dfl="refuse", eng="--engine=dfa", subs=[("abc", 0)], only_subs=True, offs=[0], off_re=True)
add("P12", "(?<=ab)c", lev="vm", dfl="vm", eng="--engine=vm", subs=[("abc", 0)], only_subs=True)
add("P12", "(?<=ab)c", lev="dfa", dfl="vm", eng="--engine=auto", subs=[("abc", 0), ("zabc", 1)], only_subs=True)
# a P10-shape/P4-shape under --engine=vm for answer identity, and --engine=dfa refusals of inadmissible
add("P12", "(?=a+b)a", lev="refuse", dfl="refuse", eng="--engine=dfa", subs=[("aab", 0)], only_subs=True, offs=[0], off_re=True)
add("P4", "(?=(a))a", lev="refuse", dfl="refuse", eng="--engine=dfa", subs=[("a", 0)], only_subs=True, offs=[0], off_re=True)
add("P4", "(?=a+b)a", lev="vm", dfl="vm", eng="--engine=vm", alpha=list("abz"))
add("P4", "(?=a+b)a", lev="vm", dfl="vm", eng="--engine=auto", alpha=list("abz"))
for pat in ["(?<=a)b", "(?=a|b)a", "(?:a(?=b))+b", "(?<=a)b?c", "a(?=b)b|a(?!b)c"]:
    add("P12", pat, lev="dfa", dfl="dfa", alpha=list("abcz"))
add("P12", "(?<=ab)c", fl=["--engine=dfa"], lev="dfa", dfl="refuse", subs=[("abc", 0)], only_subs=True) if False else None

# ---------------------------------------------------------------- refusals (section 4), lever and default alike
refs = [r"(?<=a+)b", r"(?<=a{1,300})b", r"(?=a\K)a", r"(?<=a*)b", r"(?<=a{2,})b", r"(?<=a|b+)c", r"(?<!a+)b", r"(?<!a*)b", r"(?<=a{1,300}|b)c",
        r"(?!a\K)a", r"(?<=a\K)b", r"(?<!a\K)b", r"(?<=a+?)b", r"(?<=(?:ab)+)c", r"(?<=(?:ab)*)c", r"(?<=a|b*)c", r"(?<=ab+|c)d", r"(?<=a?b*)c", r"(?=a)(?<=b+)c",
        r"(?<=(?:a{1,2})+)b", r"(?<=a{0,256})b", r"(?<=a|b{1,300})c", r"(?<=a{1,300}|bc)d"]
for r_ in refs:
    add("R", r_, lev="refuse", dfl="refuse", off_re=True, offs=([5] if r_ == r"(?=a)(?<=b+)c" else None), subs=[("ab", 0)], only_subs=True)
for r_ in [r"(?<=a{256})b", r"(?<=a{1,255})b", r"(?<=a{0,255})b", r"(?<=a{255})b", r"(?<=a|b{1,255})c"]:
    add("R-edge", r_, lev="?", dfl="?", alpha=list("abz"), nrand=5)

# ---------------------------------------------------------------- S1
add("S1", r"(?<=(?:a+){0}x)y", lev="vm", dfl="vm", s1_equiv=r"(?<=x)y", alpha=list("axyz"))
add("S1", r"(?<=(?:a{1,300}){0}x|b{1,2})y", lev="dfa", dfl="vm", alpha=list("axbyz"), subs=[("by", 0), ("xy", 0), ("bby", 0)])
add("S1", r"(?<=(?:a+){0}x)y", lev="vm", dfl="vm", s1_equiv=r"(?<=x)y", subs=[("xy", 0), ("xy", 1), ("axy", 0), ("y", 0)], only_subs=True)
add("S1", r"(?<=(?:a*){0})y", lev="vm", dfl="vm", s1_equiv=r"(?<=)y", alpha=list("ayz"))
add("S1", r"(?<=(?:a+){0}x|b)y", lev="vm", dfl="vm", s1_equiv=r"(?<=x|b)y", alpha=list("abxyz"))
add("S1", r"(?<!(?:a+){0}x)y", lev="vm", dfl="vm", s1_equiv=r"(?<!x)y", alpha=list("axyz"))
add("S1", r"(?<=(?:ab){0}x)y", lev="dfa", dfl="vm", alpha=list("abxyz"))
add("S1", r"(?<=a{0}x)y", lev="dfa", dfl="vm", alpha=list("axyz"))
add("S1", r"(?<=(?:ab){0,0}x)y", lev="dfa", dfl="vm", alpha=list("abxyz"))
add("S1", r"(?<=x(?:a+){0})y", lev="vm", dfl="vm", s1_equiv=r"(?<=x)y", alpha=list("axyz"))
add("S1", r"(?<=(?:a+){0,0}x)y", lev="vm", dfl="vm", s1_equiv=r"(?<=x)y", alpha=list("axyz"))
add("S1", r"(?<=(?:(?:a+){0}b){1,2})y", lev="vm", dfl="vm", s1_equiv=r"(?<=b{1,2})y", alpha=list("abyz"))

# ---------------------------------------------------------------- P1 (handled in gen.py), P9 (handled in gen.py)
SIZE_TMPL = r"(?<=[^a]{%d})a|(?<=[^b]{%d})b|(?<=[^c]{%d})c|d"
