# cases.py -- the case table for the u2fd27 spec-first tests. Derived from the PROMISES in
# docs/design/checkers/checkers_d27_extract.md only (re-cut for the lookaround default flip, lane u3d27). Keys:
#  p promise id; pat; fl flag list; dfl/den expected engine under the DEFAULT / under the DENY
#  (`-fno-long-lookaround-dfa`, the VM-side reference). A dfl of 'dfa' also accepts the spec's budget DECLINE
#  (vm, RX_ENGINE_SEL declined-lookaround-dfa; limits.md 3.3.4a: which pattern crosses the cells budget is not
#  stated), counted as AMBIG in summary.txt
#  ('dfa','vm','refuse','ok' = compiles any engine, None/'?' = not checked); eng '--engine=..';
#  alpha/extra subject alphabet; subs extra explicit (subject, from_in_chars); why_dfl/why_den regex;
#  offs acceptable offsets for a refusal/why; s1_equiv pattern libpcre2 accepts standing for S1's rewrite
import re
C = []
def add(p, pat, fl=(), dfl="dfa", den="vm", **kw):
    if p.startswith("P6") and den == "vm":
        den = "?"          # P6 cells gate answers; engines are gated by the P2/P3 rows
    d = dict(p=p, pat=pat, fl=list(fl), dfl=dfl, den=den); d.update(kw); C.append(d)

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
# The DENY (-fno-long-lookaround-dfa) engine of a hosted pattern, from the extract's own sentences: sec.1 "the deny
# restores the VM, RX_ENGINE_WHY naming the lookaround"; P12 "under the deny a lookaround of P2 is vm (RX_ENGINE_WHY
# `(\\?=...) at pattern offset N`)"; P2 "a body that is just one single-character set is NOT changed by the deny: it
# stays on the dfa engine (row 1)".  la_bodies/body_kind read the PATTERN TEXT only (byte mode); where the text
# does not decide (empty body, a group or flag group in the body, a lone quantified atom, (?x)) the cell says nothing.
def la_bodies(pat):
    out = []; i = 0; n = len(pat); stack = []
    while i < n:
        ch = pat[i]
        if ch == "\\":
            i += 2; continue
        if ch == "[":
            j = i + 1
            if j < n and pat[j] == "^": j += 1
            if j < n and pat[j] == "]": j += 1
            while j < n and pat[j] != "]":
                j += 2 if pat[j] == "\\" else 1
            i = j + 1; continue
        if ch == "(":
            m = re.match(r"\(\?(<=|<!|=|!)", pat[i:])
            if m:
                stack.append((i, m.group(1), i + m.end()))
            else:
                stack.append(None)
        elif ch == ")" and stack:
            e = stack.pop()
            if e:
                out.append((e[0], e[1], pat[e[2]:i]))
        i += 1
    return sorted(out)

def body_kind(body):
    if body == "" or "(" in body:
        return "unknown"
    alts = []; cur = ""; i = 0
    while i < len(body):
        ch = body[i]
        if ch == "\\":
            cur += body[i:i + 2]; i += 2; continue
        if ch == "[":
            j = i + 1
            if j < len(body) and body[j] == "^": j += 1
            if j < len(body) and body[j] == "]": j += 1
            while j < len(body) and body[j] != "]":
                j += 2 if body[j] == "\\" else 1
            cur += body[i:j + 1]; i = j + 1; continue
        if ch == "|":
            alts.append(cur); cur = ""; i += 1; continue
        cur += ch; i += 1
    alts.append(cur)
    kind = "single"
    for a in alts:
        atoms = re.findall(r"(\\x\{[0-9a-fA-F]+\}|\\x[0-9a-fA-F]{1,2}|\\.|\[(?:\\.|[^\]\\])*\]|.)(\{\d+(?:,\d*)?\}|[?*+])?[?+]?", a)
        cnt = 0; unk = False
        for _atom, q in atoms:
            if not q:
                cnt += 1
            elif re.fullmatch(r"\{(\d+)\}", q) and int(q[1:-1]) >= 2:
                cnt += int(q[1:-1])
            elif re.fullmatch(r"\{(\d+),\d*\}", q) and int(q[1:].split(",")[0]) >= 2:
                cnt += int(q[1:].split(",")[0])
            else:
                cnt += 1; unk = True
        if cnt >= 2 and not (unk and cnt == len(atoms) and False):
            if cnt >= 2 and not unk or len(atoms) >= 2:
                return "multi"
        if unk or cnt == 0:
            kind = "unknown"
    return kind

def default_expect(pat):
    """-> (engine or '?', why regex or None, [offset]) for the DENY compile of an ASCII hosted pattern"""
    if "(?x)" in pat:
        return "?", None, None
    los = la_bodies(pat)
    kinds = [(o, sp, body_kind(b)) for o, sp, b in los]
    if kinds and all(k == "single" for _, _, k in kinds):
        return "dfa", None, None
    firstm = next((x for x in kinds if x[2] == "multi"), None)
    if not firstm:
        return "?", None, None
    pre = [x for x in kinds if x[0] < firstm[0]]
    if all(k == "single" for _, _, k in pre):
        off = firstm[0]
        return "vm", "^" + re.escape("(\\?" + firstm[1] + "...) at pattern offset ") + "(%d)$" % off, [off]
    return "vm", None, None

for h in host:
    if h.strip():
        if h in MOVE_VM:
            add("P4/P5-mixed", h, dfl="vm", den="vm")
        else:
            de, wre, offs = default_expect(h)
            if wre:
                add("P2/P3", h, den=de, why_den=wre, offs=offs)
            else:
                add("P2/P3", h, den=de)
# (?<=^)a is not hosted by the DFA (a zero-width ^ body): filed under P4, the same expectations as before
# (default vm, deny not checked) it carried when add() special-cased it inside the P2/P3 rows (r187 F16)
add("P4", r"(?<=^)a", dfl="vm", den="?")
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
        add("P2/P3-onech", h, den="dfa")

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
        add("P4", h, dfl="vm", den="vm")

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
# D206's form, a third exception, GRANTED by main 2026-12-30 (lane capu4d4; D208 section 6 puts the VM-free search on by
# default): no subject matches this pattern (the byte before `c` is the group's `a`, never `b`), so by default it is the
# empty DFA artifact. The deny keeps the old promise, which this cell now tests; the expectation is unchanged.
P5_NEVER = [r"(a)(?<=ab)c"]
for h in p5:
    if h.strip():
        # extract P5: "the other reason is named in RX_ENGINE_WHY": a vm artifact carries a non-empty why (its wording
        # is stated only for (a)(?=b) = "capture group at pattern offset 0", sec 3.4, pinned in W3.4)
        add("P5", h, fl=["-fno-vm-free-search"] if h in P5_NEVER else (), dfl="vm", den="vm", why_nonempty=True)

# ---------------------------------------------------------------- hosted lookaround beside constructs that are DFA-able anyway
for h in [r"(?=ab)a++b", r"(?=ab)a?+b", r"(?<=ab)c++", r"(?<=ab)c*+", r"(?<=ab)c?+d", r"\G(?=ab)a", r"(?=ab)\Aa", r"(?=ab)a\Gb",
          r"(?=ab)(?:a)(?(DEFINE)(?<x>q))b", r"(?<=ab)c{2,3}+", r"(?=ab)a(?:b|c)*+", r"(?<=ab)c(?:d|e)*+f"]:
    add("P3-neighbour", h, dfl="dfa", den="?")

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
        add("P8", h, dfl="dfa", den="?", nm=True)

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
add("P6", r"(?<=^)a", dfl="vm", subs=[("a", 0), ("ba", 1)], only_subs=True)   # not hosted: vm under the default (r187 F16)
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
    add("P6-empty", pat, subs=subs, only_subs=True, den="vm" if len(pat) > 7 and ("ab" in pat) else None,
        dfl=None)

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
        add("P7", h, fl=U, alpha=UA + ["Σ", "σ", "ς", "ß", "s", "k"] if ("Σ" in h or "ß" in h or "3a3" in h or "212a" in h or "ſ" in h or "σ" in h or "ς" in h or "k" in h) else UA, dfl="dfa", den="?")
# non-UTF variants: é is two bytes
nonutf = [r"(?<=é)x", r"(?<=..)x", r"(?<=.)x", r"(?<=\x{e9}|ab)x" if False else r"(?<=\xe9|ab)x", r"(?<!é)x", r"a(?=é)", r"(?<=é{1,2})x", r"(?<=[é])x",
          r"(?<=[^a]{2})b", r"(?<=\xc3\xa9)x", r"(?<=\xc3)x", r"a(?=\xc3)", r"(?<=.{3})x", r"(?<!..)x", r"(?<=€)x", r"(?<=😀)x"]
for h in nonutf:
    add("P7-byte", h, alpha=UA, dfl="?", den="?")
# UTF + ucp / caseless composition
for h in [r"(?<=ab)c", r"(?<=\w\w)c", r"(?<=\w)c", r"(?<=\W)c", r"(?=\w\w)a", r"(?<=\d\d)x", r"(?<=\s\s)x", r"(?<![[:alpha:]]{2})x", r"(?<=[[:upper:]]{1,2})x", r"(?<=\p{L}\p{L})x", r"(?<=\p{Lu}\p{Ll})x", r"(?=\p{Greek}\p{Greek})a",
          r"(?<=\X)x", r"(?<=\R)x"]:
    add("P7-ucp", h, fl=UU, alpha=UA + ["1", " ", "Σ", "٣"], dfl="?", den="?")
for h in [r"(?<=ab)c", r"(?<=ab|É)x", r"(?=aB)a", r"(?<![é]{2})x", r"(?<=\w\w)x", r"(?<!É)x"]:
    add("P7-ci", h, fl=["-i"], alpha=UA + ["A", "B"], dfl="?", den="?")
    add("P7-ci", h, fl=U + ["-i"], alpha=UA + ["A", "B"], dfl="?", den="?")
    add("P7-ci", h, fl=UU + ["-i"], alpha=UA + ["A", "B"], dfl="?", den="?")
    add("P7-ci", h, fl=["--ucp", "-i"], alpha=UA + ["A", "B"], dfl="?", den="?")
# the extract's own utf rows incl. (?aW)
add("P7", r"(?aW)(?<=ab)c\b", fl=UU, alpha=["a", "b", "c", " ", "é"], dfl="dfa", den="?")
add("P7", r"(?<=ab)c\b", fl=U, alpha=["a", "b", "c", " ", "é", "d"], dfl="dfa", den="?")
add("P7", r"(?<=ab)c", fl=UU, dfl="dfa")
add("P7", r"(?<=ab)c", fl=["-i"], dfl="dfa")

# ---------------------------------------------------------------- P10 excluding shape A
FIRST_LA = re.compile(r"\(\?(<=|<!|=|!)")
FIRST_LB = re.compile(r"\(\?(<=|<!)")
# D206's form, a second ruled exception (manager, 2026-12-27): beside a `^` or `\A` on SOME branches the promise holds
# under -fno-one-pass-caret (tuning.md 2.32 row 2, 2.64), so these cells take the switch; expectations unchanged.
CARET_SOME = [r"(?<=ab)c|^d", r"(?<=ab)c|\Ad", r"(?<!ab)c|^d", r"(?=ab)(?<=ab)a|^d"]
NO_ONE_PASS = ["-fno-one-pass-caret"]
def p10(pat, eng_auto=False):
    # extract P10 (tuning.md 2.32 row 2; cli.md 1.13 para 1): under the DEFAULT the why and the refusal name the earliest
    # node the DFA EXCLUDES -- the product lookbehind itself when no earlier one does, NEVER a lookaround the DFA hosts
    # (a lookahead). Under the DENY a lookahead is a VM need too, so the earliest lookaround is named (old default).
    mb = FIRST_LB.search(pat); ma = FIRST_LA.search(pat)
    fl = NO_ONE_PASS if pat in CARET_SOME else ()
    offb, spb = mb.start(), "(?" + mb.group(1) + "...)"
    offa, spa = ma.start(), "(?" + ma.group(1) + "...)"
    whyb = "^" + re.escape("(\\?" + mb.group(1) + "...) at pattern offset ") + "(%d)$" % offb
    whya = "^" + re.escape("(\\?" + ma.group(1) + "...) at pattern offset ") + "(%d)$" % offa
    add("P10", pat, fl=fl, dfl="vm", den="vm", why_dfl=whyb, why_den=whya, offs_default=[offb], offs_deny=[offa], alpha=list("abcdz\n"))
    add("P10", pat, fl=fl, dfl="refuse", den="refuse", eng="--engine=dfa", offs_default=[offb], offs_deny=[offa], off_re=True,
        alpha=list("abcd"), subs=[("abc", 0)], only_subs=True,
        msg_has_default="pcrec: %s requires the VM engine, which --engine=dfa excludes" % spb,
        msg_has_deny="pcrec: %s requires the VM engine, which --engine=dfa excludes" % spa)
    if eng_auto:
        add("P10", pat, fl=fl, dfl="vm", den="vm", eng="--engine=auto", why_dfl=whyb, why_den=whya, offs_default=[offb], offs_deny=[offa], alpha=list("abcdz\n"))
for _p in [r"(?<=ab)c|^d", r"^(?<=ab)c", r"\A(?<=ab)c", r"\G(?<=ab)c", r"\Gab(?<=cb)", r"(?m)^(?<=a\n)b", r"^(?<!ab)c", r"\A(?<!ab)c",
           r"(?<=ab)c|\Ad", r"(?<=ab)c|\Gd", r"(?<!ab)c|^d", r"^(?<=ab)", r"^x(?<=ab)", r"^(?<=a|bc)d", r"^(?<=a{1,2})b", r"(?:^)(?<=ab)c",
           r"^(?:(?<=ab)c)", r"^(?<=ab)c*"]:
    p10(_p)
# a lookahead EARLIER than the lookbehind: the DEFAULT names the lookbehind (the lookahead is hosted, never named); the DENY
# names the lookahead (extract 3.7); also under --engine=auto
for _p in [r"^(?=ab)(?<=ab)a", r"\A(?=ab)(?<=ab)a", r"(?m)^(?=ab)(?<=ab)a", r"\G(?=ab)(?<=ab)a", r"^x(?=ab)(?<=ab)a", r"^(?=a{1,2}b)(?<=ab)a",
           r"^(?!ab)(?<=ab)a", r"(?=ab)(?<=ab)a|^d", r"^(?<=ab)(?=ab)a"]:
    p10(_p, eng_auto=True)
# no exclusion
for pat, dfl in [(r"^(?=ab)a", "dfa"), (r"\A(?=ab)a", "dfa"), (r"(?m)^(?=ab)a", "dfa"), (r"\G(?=ab)a", "dfa"), (r"^(?!ab)a", "dfa"), (r"^(?=a{1,2}b)a", "dfa"),
                 (r"^(?<=a)b|c", "dfa"), (r"(?m)^(?<!a)b", "dfa"), (r"(?<=ab)c$", "?"), (r"(?<=ab)c\z", "?"), (r"(?=ab)a$", "?"), (r"a^(?<=ab)c", "?"), (r"(?<=ab)^c", "?"), (r"(?<=ab)c|d^", "?")]:
    add("P10", pat, dfl=dfl, den="?", alpha=list("abcdz\n"))
    add("P10", pat, dfl="ok", den="?", eng="--engine=dfa" if dfl == "dfa" else None, alpha=list("abcdz\n")) if dfl == "dfa" else None

# ---------------------------------------------------------------- P11 excluding shape B
P11_RE = r"\(pattern offset (\d+)\)"
p11_ref = [r"\b(?<=ab)c", r"(?<=ab)c\b", r"(?<=ab)c\B", r"a(?=bc)\b", r"(?<=ab)c|\Bd", r"(?<=ab)\bc", r"a\b(?=bc)", r"(?=ab)\ba", r"(?<!ab)\Bc",
           r"(?:(?<=ab)c)\b", r"\b(?:(?<=ab)c)", r"(?<=ab)(?:c|\b)", r"(?<=ab)c(?:\b)", r"a(?!bc)\b", r"(?<!ab)c\B", r"\B(?=ab)a",
           r"(?<=ab)c\b(?<=bc)", r"(?=ab)a(?=b)\b", r"\b\b(?<=ab)c", r"(?<=ab)c(?:\bx|\By)", r"(?:\b)+(?<=ab)c", r"(?<=ab)(?:c\b)+",
           r"(?<=a{1,2})b\b", r"(?<=a|bc)d\b", r"(?<![ab]{2})c\b", r"(?=a{1,2}b)\ba", r"x\b(?<=ab)c", r"(?<=ab)c\b|d", r"d|(?<=ab)c\b", r"\bd|(?<=ab)c",
           r"(?m)(?<=ab)c\b", r"(?s)(?<=a.)c\b", r"(?i)(?<=ab)c\b", r"(?<=ab)c\b\b"]
for pat in p11_ref:
    add("P11", pat, fl=UU, dfl="refuse", den="?", off_first_lookaround=True, alpha=list("abcdxé _"))
    # restricted word set: compiles, hosted, libpcre2's answers
    add("P11-ok", "(?aW)" + pat, fl=UU, dfl="dfa", den="?", alpha=list("abcdxé _"))
    # no ucp: compiles
    add("P11-ok", pat, fl=U, dfl="dfa", den="?", alpha=list("abcdxé _"))
    add("P11-ok", pat, fl=["--ucp"], dfl="dfa", den="?", alpha=list("abcdx _"))
    add("P11-ok", pat, dfl="dfa", den="?", alpha=list("abcdx _"))
add("P11-ok", r"(?<=ab)c(?aW)\b", fl=UU, dfl="dfa", den="?", alpha=list("abcdxé _"))
# which compile crosses the 16,384-cell budget is not stated (limits.md 3.3.4a): `dfa` here also accepts the decline
add("P11-ok", r"a(?=bc)\w", fl=UU, dfl="dfa", den="?", alpha=list("abcdxé _"))
add("P11-ok", r"(?<=ab)c\w\W\d\s", fl=UU, dfl="dfa", den="?", alpha=list("abcdxé _1"))
add("P11-ok", r"(?<=ab)c(?:(?aW)\b)", fl=UU, dfl="dfa", den="?", alpha=list("abcdxé _"))
add("P11-ok", r"(?<=ab)c(?aW:\b)", fl=UU, dfl="dfa", den="?", alpha=list("abcdxé _"))
add("P11-ok", r"(?<=a)b\b", fl=UU, dfl="ok", den="?", alpha=list("abcdxé _"))     # one-char body: not hosted
add("P11-ok", r"(?=a)\ba", fl=UU, dfl="ok", den="?", alpha=list("abcdxé _"))
add("P11", r"(?<=ab)c\b", fl=["-i"] + UU, dfl="refuse", den="?", alpha=list("abcdxé _AB"), off_first_lookaround=True)
add("P11", r"\b(?aW)(?<=ab)c", fl=UU, dfl="?", den="?", alpha=list("abcdxé _"))
add("P11", r"(?<=ab)(?aW)c\b", fl=UU, dfl="dfa", den="?", alpha=list("abcdxé _"))
add("P11", r"\bx(?<=\bx)", fl=UU, dfl="refuse", den="refuse", no_off=True)
add("P11", r"(?<=ab)c\b", fl=UU, dfl="refuse", den="refuse", only_deny_refuse=True)

# ---------------------------------------------------------------- P12 default unchanged, contrast
add("P12", "a(?=bc)", dfl="dfa", den="vm", why_den=r"\(\\\?=\.\.\.\) at pattern offset 1")
add("P12", "(?<=ab)c", dfl="dfa", den="refuse", eng="--engine=dfa", only_deny_check=True, subs=[("abc", 0)], only_subs=True)
add("P12", "(?<=ab)c", dfl="dfa", den="refuse", eng="--engine=dfa", subs=[("abc", 0)], only_subs=True, offs=[0], off_re=True)
add("P12", "(?<=ab)c", dfl="vm", den="vm", eng="--engine=vm", subs=[("abc", 0)], only_subs=True)
add("P12", "(?<=ab)c", dfl="dfa", den="vm", eng="--engine=auto", subs=[("abc", 0), ("zabc", 1)], only_subs=True)
# a P10-shape/P4-shape under --engine=vm for answer identity, and --engine=dfa refusals of inadmissible
add("P12", "(?=a+b)a", dfl="refuse", den="refuse", eng="--engine=dfa", subs=[("aab", 0)], only_subs=True, offs=[0], off_re=True)
add("P4", "(?=(a))a", dfl="refuse", den="refuse", eng="--engine=dfa", subs=[("a", 0)], only_subs=True, offs=[0], off_re=True)
add("P4", "(?=a+b)a", dfl="vm", den="vm", eng="--engine=vm", alpha=list("abz"))
add("P4", "(?=a+b)a", dfl="vm", den="vm", eng="--engine=auto", alpha=list("abz"))
for pat in ["(?<=a)b", "(?=a|b)a", "(?:a(?=b))+b", "(?<=a)b?c", "a(?=b)b|a(?!b)c"]:
    add("P12", pat, dfl="dfa", den="dfa", alpha=list("abcz"))
add("P12", "(?<=ab)c", fl=["--engine=dfa"], dfl="dfa", den="refuse", subs=[("abc", 0)], only_subs=True) if False else None

# ---------------------------------------------------------------- refusals (section 4), default and deny alike
refs = [r"(?<=a+)b", r"(?<=a{1,300})b", r"(?=a\K)a", r"(?<=a*)b", r"(?<=a{2,})b", r"(?<=a|b+)c", r"(?<!a+)b", r"(?<!a*)b", r"(?<=a{1,300}|b)c",
        r"(?!a\K)a", r"(?<=a\K)b", r"(?<!a\K)b", r"(?<=a+?)b", r"(?<=(?:ab)+)c", r"(?<=(?:ab)*)c", r"(?<=a|b*)c", r"(?<=ab+|c)d", r"(?<=a?b*)c", r"(?=a)(?<=b+)c",
        r"(?<=(?:a{1,2})+)b", r"(?<=a{0,256})b", r"(?<=a|b{1,300})c", r"(?<=a{1,300}|bc)d"]
for r_ in refs:
    add("R", r_, dfl="refuse", den="refuse", off_re=True, offs=([5] if r_ == r"(?=a)(?<=b+)c" else None), subs=[("ab", 0)], only_subs=True)
for r_ in [r"(?<=a{256})b", r"(?<=a{1,255})b", r"(?<=a{0,255})b", r"(?<=a{255})b", r"(?<=a|b{1,255})c"]:
    add("R-edge", r_, dfl="?", den="?", alpha=list("abz"), nrand=5)

# ---------------------------------------------------------------- S1
add("S1", r"(?<=(?:a+){0}x)y", dfl="vm", den="vm", s1_equiv=r"(?<=x)y", alpha=list("axyz"))
add("S1", r"(?<=(?:a{1,300}){0}x|b{1,2})y", dfl="dfa", den="vm", alpha=list("axbyz"), subs=[("by", 0), ("xy", 0), ("bby", 0)])
add("S1", r"(?<=(?:a+){0}x)y", dfl="vm", den="vm", s1_equiv=r"(?<=x)y", subs=[("xy", 0), ("xy", 1), ("axy", 0), ("y", 0)], only_subs=True)
add("S1", r"(?<=(?:a*){0})y", dfl="vm", den="vm", s1_equiv=r"(?<=)y", alpha=list("ayz"))
add("S1", r"(?<=(?:a+){0}x|b)y", dfl="vm", den="vm", s1_equiv=r"(?<=x|b)y", alpha=list("abxyz"))
add("S1", r"(?<!(?:a+){0}x)y", dfl="vm", den="vm", s1_equiv=r"(?<!x)y", alpha=list("axyz"))
add("S1", r"(?<=(?:ab){0}x)y", dfl="dfa", den="vm", alpha=list("abxyz"))
add("S1", r"(?<=a{0}x)y", dfl="dfa", den="vm", alpha=list("axyz"))
add("S1", r"(?<=(?:ab){0,0}x)y", dfl="dfa", den="vm", alpha=list("abxyz"))
add("S1", r"(?<=x(?:a+){0})y", dfl="vm", den="vm", s1_equiv=r"(?<=x)y", alpha=list("axyz"))
add("S1", r"(?<=(?:a+){0,0}x)y", dfl="vm", den="vm", s1_equiv=r"(?<=x)y", alpha=list("axyz"))
add("S1", r"(?<=(?:(?:a+){0}b){1,2})y", dfl="vm", den="vm", s1_equiv=r"(?<=b{1,2})y", alpha=list("abyz"))

# ---------------------------------------------------------------- P1 (handled in gen.py), P9 (handled in gen.py)
SIZE_TMPL = r"(?<=[^a]{%d})a|(?<=[^b]{%d})b|(?<=[^c]{%d})c|d"

# ================================================================ SECTION 3 WORKED EXAMPLES (every row marked RUN)
# One cell family per sub-section ("W3.1".."W3.8"). Each row is pinned to what the row (or its table header / the
# section intro) STATES: the engine under the default, the engine under the deny ("vm unless the row says dfa", the
# section intro of 3), the stated answers byte for byte, AND libpcre2's answer must equal the stated one (the extract
# says all three are identical in every row): a worked row that contradicts libpcre2 is a finding, never re-pinned.
# w=[(subject, BYTE from, answer)]; answer "m s e" = [s,e), "n" = nomatch.
def M(s, e): return "m %d %d" % (s, e)
N = "n"
def W(grp, pat, rows, fl=(), dfl="dfa", den="vm", **kw):
    add(grp, pat, fl=fl, dfl=dfl, den=den, w=[(s, f, a) for s, f, a in rows], only_subs=True, **kw)

# 3.1 hosted: default dfa, deny vm (no row in 3.1 says dfa under the deny)
for pat, rows, fl in [
    (r"a(?=bc)", [("xabcx", 0, M(1, 2)), ("xabx", 0, N)], ()),
    (r"a(?!bc)", [("abc", 0, N), ("abcad", 0, M(3, 4))], ()),
    (r"(?<=ab)c", [("zabc", 0, M(3, 4)), ("zac", 0, N)], ()),
    (r"(?<!ab)c", [("abc", 0, N), ("zbc", 0, M(2, 3))], ()),
    (r"(?<=ab|cde)f", [("xcdef", 0, M(4, 5))], ()),
    (r"(?<=ab|a)c", [("ac", 0, M(1, 2))], ()),
    (r"(?=a{1,3}b)a", [("aaab", 0, M(0, 1)), ("aaaab", 0, M(1, 2))], ()),
    (r"(?<=a{2,3})b", [("aab", 0, M(2, 3)), ("ab", 0, N)], ()),
    (r"(?<![a-c]{2})d", [("abd", 0, N), ("ad", 0, M(1, 2))], ()),
    (r"(?<=\d{2})x", [("12x", 0, M(2, 3))], ()),
    (r"(?<=a.)c", [("a\nc", 0, N)], ()),
    (r"(?s)(?<=a.)c", [("a\nc", 0, M(2, 3))], ()),
    (r"a(?=b)(?=bc)", [("abc", 0, M(0, 1))], ()),
    (r"a(?=b)(?!bd)", [("abc", 0, M(0, 1))], ()),
    (r"(?<=a)(?<=ba)c", [("bac", 0, M(2, 3))], ()),
    (r"(?<=ab)c|(?<=de)f", [("def", 0, M(2, 3))], ()),
    (r"x(?=ab)|y(?<=ay)", [("zay", 0, M(2, 3))], ()),
    (r"a(?=bc)|d(?<=cd)", [("cd", 0, M(1, 2))], ()),
    (r"x*(?<=ab)c", [("abxc", 0, N)], ()),
    (r"(?<=ab)c*", [("zabcc", 0, M(3, 5))], ()),
    (r"(?<=ab){2}c", [("abc", 0, M(2, 3))], ()),
    (r"(?<=ab)\bc", [("ab c", 0, N)], ()),
    (r"(?<=ab)", [("ab", 0, M(2, 2))], ()),
    (r"(?<!ab)", [("ab", 0, M(0, 0))], ()),
    (r"(?=ab)", [("xab", 0, M(1, 1))], ()),
    (r"(?!ab)", [("ab", 0, M(1, 1))], ()),
    (r"(?<=ab)c\b", [("abc", 0, M(2, 3)), ("abcd", 0, N)], U),
    (r"(?i)(?<=AB)c", [("abc", 0, M(2, 3))], ()),
    (r"(?<=ab)c", [("ABC", 0, M(2, 3))], ["-i"]),
    (r"(?<=ab)c", [("abc", 0, M(2, 3))], UU),
]:
    W("W3.1", pat, rows, fl)

# 3.2 start offsets (the `from` column is the search offset; ASCII subjects so bytes = chars)
for pat, rows, den in [
    (r"(?<=ab)c", [("abc", 2, M(2, 3)), ("abc", 3, N), ("zabc", 1, M(3, 4)), ("abcabc", 3, M(5, 6))], "vm"),
    (r"(?<!ab)c", [("abc", 2, N)], "vm"),
    (r"(?!ab)", [("abab", 1, M(1, 1))], "vm"),
    (r"(?<=a)(?=b)", [("ab", 1, M(1, 1))], "dfa"),   # "dfa (default also dfa)"
]:
    W("W3.2", pat, rows, den=den)

# 3.3 UTF; subjects UTF-8, offsets in BYTES. Engine under the default is vm unless the row says dfa (none does).
# Cell subjects are python str; the harness encodes them UTF-8, so `from` is in bytes here (a byte count).
for pat, rows, fl in [
    (r"(?<=é)x", [("éx", 0, M(2, 3)), ("ex", 0, N), ("éx", 2, M(2, 3))], U),
    (r"(?<=é)x", [("éx", 0, M(2, 3))], ()),
    (r"(?<=\x{e9}|ab)x", [("éx", 0, M(2, 3))], U),
    (r"(?<=.)x", [("éx", 0, M(2, 3))], U),
    (r"(?<=..)x", [("éx", 0, N)], U),
    (r"(?<=..)x", [("éx", 0, M(2, 3))], ()),
    (r"(?<!é)x", [("éx", 0, N)], U),
    (r"a(?=é)", [("aé", 0, M(0, 1))], U),
    (r"a(?!é)", [("aéa", 0, M(3, 4))], U),
    (r"a(?=\x{20ac})", [("a€", 0, M(0, 1))], U),
    (r"(?<=\x{20ac}{1,2})x", [("€€x", 0, M(6, 7))], U),
    (r"(?<=\x{1F600})x", [("😀x", 0, M(4, 5))], U),
    (r"(?<=[^a]{2})b", [("éb", 0, N), ("ééb", 0, M(4, 5))], U),
    (r"(?<=[é])x", [("éx", 0, M(2, 3))], U),
    (r"(?<=[^é]{2})x", [("aéx", 0, N)], U),
    (r"(?i:(?<=É))x", [("éx", 0, M(2, 3))], U),
    (r"(?aW)(?<=ab)c\b", [("abc é", 0, M(2, 3))], UU),
]:
    W("W3.3", pat, rows, fl)

# 3.4 not hosted: engine vm under the default AND the deny; same answers
for pat, rows in [
    (r"(?=(a))a", [("a", 0, M(0, 1))]),
    (r"(?=a+b)a", [("aab", 0, M(0, 1))]),
    (r"a(?=.*b)", [("axxb", 0, M(0, 1))]),
    (r"(?<=a(?=b))b", [("ab", 0, M(1, 2))]),
    (r"(?<=(?<=a)b)c", [("abc", 0, M(2, 3))]),
    (r"(?=(?=a)a)a", [("a", 0, M(0, 1))]),
    (r"(?<=a(?!b))c", [("ac", 0, M(1, 2))]),
    (r"(?!(?<=a)b)b", [("ab", 0, N)]),
    (r"(?>a(?=b))b", [("ab", 0, M(0, 2))]),
    (r"(?*a(?=b))ab", [("ab", 0, M(0, 2))]),
    (r"(*napla:a(?=b))ab", [("ab", 0, M(0, 2))]),
    (r"(a)(?<=\1)b", [("aab", 0, M(1, 3))]),
    (r"a(?=b$)", [("ab", 0, M(0, 1)), ("ab\n", 0, M(0, 1))]),
    (r"a(?=b\b)", [("ab", 0, M(0, 1))]),
    (r"(?<=\Aab)c", [("abc", 0, M(2, 3))]),
    (r"(?<=^a)b", [("ab", 0, M(1, 2))]),
    (r"(a)(?=b)", [("ab", 0, M(0, 1))]),
]:
    W("W3.4", pat, rows, dfl="vm", den="vm",
      **({"why_dfl": r"^capture group at pattern offset (0)$", "why_den": r"^capture group at pattern offset (0)$", "offs": [0]}
         if pat == r"(a)(?=b)" else {}))

# 3.5 never-match: engines per row; the facts rows are in gen.py (p8_extra, family W3.5)
W("W3.5", r"ab(?<=cb)", [("ab", 0, N)], dfl="dfa", den="vm")
W("W3.5", r"(?=ab)ac", [("ac", 0, N)], dfl="dfa", den="vm")
W("W3.5", r"a(?!a)(?=a)", [("aa", 0, N)], dfl="dfa", den="dfa")

# 3.7 excluding shapes (the default unless noted)
def why(sp, off): return "^" + re.escape("(\\?" + sp + "...) at pattern offset ") + "(%d)$" % off
def refmsg(sp): return "pcrec: (?%s...) requires the VM engine, which --engine=dfa excludes" % sp
W("W3.7", r"(?<=ab)c|^d", [("abc", 0, M(2, 3)), ("dc", 0, M(0, 1)), ("zd", 0, N)], fl=NO_ONE_PASS, dfl="vm", den="?", why_dfl=why("<=", 0), offs=[0])
add("W3.7", r"(?<=ab)c|^d", fl=NO_ONE_PASS, dfl="refuse", den="?", eng="--engine=dfa", only_subs=True, subs=[], offs=[0], msg_has=refmsg("<="))
W("W3.7", r"\Gab(?<=cb)", [("ab", 0, N)], dfl="vm", den="?", why_dfl=why("<=", 4), offs=[4])
W("W3.7", r"(?m)^(?<=a\n)b", [("a\nb", 0, M(2, 3))], dfl="vm", den="?")
# the default names the lookbehind at 7 (the lookahead at 1 is hosted, never named: tuning.md 2.32 row 2, cli.md 1.13 para 1);
# the deny names the lookahead at 1 (a VM need under the deny)
W("W3.7", r"^(?=ab)(?<=ab)a", [("ab", 0, N)], dfl="vm", den="vm", why_dfl=why("<=", 7), why_den=why("=", 1), offs_default=[7], offs_deny=[1])
for eo in ("--engine=dfa",):
    add("W3.7", r"^(?=ab)(?<=ab)a", dfl="refuse", den="refuse", eng=eo, only_subs=True, subs=[], offs_default=[7], offs_deny=[1],
        msg_has_default=refmsg("<="), msg_has_deny=refmsg("="))
add("W3.7", r"^(?=ab)(?<=ab)a", dfl="vm", den="vm", eng="--engine=auto", only_subs=True, subs=[], why_dfl=why("<=", 7), why_den=why("=", 1),
    offs_default=[7], offs_deny=[1])
add("W3.7", r"^(?<=ab)c", dfl="refuse", den="?", eng="--engine=dfa", only_subs=True, subs=[], offs=[1], msg_has=refmsg("<="))
W("W3.7", r"^(?=ab)a", [("ab", 0, M(0, 1))], dfl="dfa", den="?")
add("W3.7", r"^(?=ab)a", dfl="dfa", den="?", eng="--engine=dfa", only_subs=True, subs=[("ab", 0)])
W("W3.7", r"^(?<=a)b|c", [("c", 0, M(0, 1))], dfl="dfa", den="?")
for pat, off in [(r"\b(?<=ab)c", 2), (r"(?<=ab)c\b", 0), (r"(?<=ab)c\B", 0), (r"a(?=bc)\b", 1), (r"(?<=ab)c|\Bd", 0)]:
    add("W3.7", pat, fl=UU, dfl="refuse", den="?", only_subs=True, subs=[], offs=[off])
W("W3.7", r"(?<=ab)c\b", [("abc", 0, M(2, 3))], fl=U, dfl="dfa", den="?")
W("W3.7", r"(?aW)(?<=ab)c\b", [("abc", 0, M(2, 3)), ("abc é", 0, M(2, 3))], fl=UU, dfl="dfa", den="?")
W("W3.7", r"(?<=ab)c(?aW)\b", [("abc", 0, M(2, 3)), ("abc é", 0, M(2, 3))], fl=UU, dfl="dfa", den="?")
W("W3.7", r"(?<=ab)c\b", [("abc", 0, M(2, 3))], fl=["--ucp"], dfl="dfa", den="?")
# `dfa`, or the budget decline (limits.md 3.3.4a does not say which pattern crosses it); the stated answer unchanged.
W("W3.7", r"a(?=bc)\w", [("abcd", 0, M(0, 2))], fl=UU, dfl="dfa", den="?")
# the body holds \b: not hosted; refused with a message naming the word boundary and the lookbehind (default and deny alike)
add("W3.7", r"\bx(?<=\bx)", fl=UU, dfl="refuse", den="refuse", only_subs=True, subs=[], no_off=True)
# under the deny: the character-stepped refusal, at offset 8 (tuning.md 2.32 para 5)
add("W3.7", r"(?<=ab)c\b", fl=UU, dfl="?", den="refuse", only_subs=True, subs=[], offs=[8])

# 3.8 the deny restores the VM (den) beside the default (dfl)
add("W3.8", r"a(?=bc)", dfl="dfa", den="vm", why_den=why("=", 1), offs=[1], only_subs=True, subs=[("xabcx", 0)])
add("W3.8", r"(?<=ab)c", dfl="dfa", den="refuse", eng="--engine=dfa", only_subs=True, subs=[("abc", 0)], offs=[0],
    msg_has=refmsg("<="))
for pat in ["(?<=a)b", "(?=a|b)a", "(?:a(?=b))+b", "(?<=a)b?c", "a(?=b)b|a(?!b)c"]:
    add("W3.8", pat, dfl="dfa", den="dfa", alpha=list("abcz"))
