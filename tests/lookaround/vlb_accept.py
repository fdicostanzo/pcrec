#!/usr/bin/env python3
"""tests/lookaround/vlb_accept.py — gate 3 of [VLOOKBEHIND] stages 1 and 2
(docs/design/vlookbehind.md §6 gate 3, §6.2.6 gate 3): pcrec's lookbehind
ACCEPT SET stays inside libpcre2 10.46's, pcrec's per-branch "one length"
judgment equals libpcre2's own at `max_varlookbehind = 0`, and (stage 2)
pcrec's `rx_VALID_LB` equals libpcre2's PCRE2_INFO_MAXLOOKBEHIND.

Two checks over one generated population (K35: counted, pinned by the caller):

  ACCEPT   every pattern pcrec compiles, libpcre2 (default compile context,
           max_varlookbehind 255) compiles. One stated divergence: an
           unbounded repeat of a ZERO-WIDTH body inside a lookbehind branch
           (`(?:)*`, `(?:\\b)*`, ...), which pcrec accepts and libpcre2 refuses
           with err 125 (pattern_language.md §7.4). Those cells are IN the
           population, classified by the generator (never by either answer)
           and counted on their own line.
  CLASSIFY for every pattern both accept (the divergent class excluded),
           pcrec's judgment that some lookbehind branch VARIES (a `width
           LO..HI` branch label in `--emit-ir`, role text 1) holds exactly when
           libpcre2 refuses the pattern at max_varlookbehind = 0. libpcre2 at 0
           accepts exactly the lookbehinds with no varying branch, so this is
           the independent check that pcrec's width range is exact (§5.2).

  LB       ([VLOOKBEHIND] stage 2, §6.2.6 gate 3 [F10]) for every pattern both
           accept, `rx_VALID_LB` (the artifact's lookbehind reach) equals
           libpcre2's PCRE2_INFO_MAXLOOKBEHIND. The only check that sees an
           over-estimated `hi` on a varying branch BELOW the cap: gate 1 is
           silent there (the extra candidates fail the end-check).

STAGE 2's rows (`STAGE2`, from §6.2.5's acceptance table) carry a DECLARED
class, written here and never derived from either answer at run time:
  accept       libpcre2 accepts; pcrec must too, or the row counts pcre2only
  refuse:WHY   libpcre2 refuses; WHY is §6.2.2's refusing order (bound, dup,
               reentry, cap, ceiling) or the reference resolution error /
               the callout refusal. Counted per class (K35): a class that
               vanishes from the population moves the pin
  zw           a STATED divergence: a reference to a group holding an
               unbounded zero-width repeat (pcrec accepts, libpcre2 125);
               counted with the BODIES' zero-width class in `divergent`
  ceil0        a STATED divergence (G4): a `{0}` body over 65535 characters
               (pcrec accepts, libpcre2 187)
  zc           a STATED divergence (the owner's ruling 2026-12-02,
               "zero-count-accept: width"): a `{0}` section is width 0, so
               an unbounded body, a reference or a call under it adds
               nothing (pcrec accepts, libpcre2 125; pattern_language.md
               §7.4)
  budget       a STATED divergence (lb-budget, side A): the zero-width
               doubling chain at k = 2001 (pcrec accepts, libpcre2 135)
  pcre2bug     a lookbehind in a DEFINE inside a lookbehind (libpcre2
               accepts, pcrec refuses, §0 G1): its own line, never pcre2only
  latent       libpcre2 accepts, pcrec refuses by a module not built yet
               (`branch-reset`, `verbs`): these ARE `pcre2only`, so a module's
               day moves the pin on purpose
The branch-reset rows libpcre2 REFUSES (the latent refuse rows) stay out:
both refuse them, for a reason this script cannot see. So do the `${v}`
rows: `${v}` is literal text to libpcre2.

Also counted, never failed: patterns libpcre2 accepts and pcrec refuses
(`pcre2only`), so a growing gap is visible.

Usage: vlb_accept.py <pcrec>     (needs PCREC_PCRE2_PATH like every oracle user)
Prints `vlb_accept: total=N both=N divergent=N pcre2only=N bad=N` and a second
line `vlb_accept2: lb=N ceil0=N zc=N budget=N pcre2bug=N refuse=CLASS:N,...` last;
every bad cell above them. Exit 1 on any bad cell.
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "docs", "design",
                                "eng_brep_measurements", "probes"))
import pcre2_ctypes as P                                    # noqa: E402

FEATS = ("lookaround,backrefs,atomic-groups,assertions,classes,modifiers,"
         "named-groups,recursion")
VARIES = re.compile(r"\blookbehind branch \d+ of \d+, width \d+\.\.\d+")
VALID_LB = re.compile(r"^#define \w+_VALID_LB (\d+)$", re.M)

SPELL = ["(?<=%s)x", "(?<!%s)x", "(?<*%s)x", "(*naplb:%s)x"]

# (body, zero-width-unbounded-repeat?) — the class is declared HERE, by shape.
BODIES = [
    ("a", False), ("ab", False), ("a|bc", False), ("ab|cd", False),
    ("a{2}", False), ("a{1,2}", False), ("a{0,2}", False), ("a?", False),
    ("ab?", False), ("(a|bc)", False), ("(?:a|bc)d", False),
    ("(?:ab|cd)e", False), ("(?:a{1,2}){2}", False), ("(?:a|b){3}", False),
    ("a(?=b)", False), ("a{1,2}(?!c)", False), ("(?<=b)a", False),
    ("(?<=b{1,2})a", False), ("(?>a|ab)", False), ("a{1,2}+", False),
    ("a++", False), ("a*", False), ("a+", False), ("a{2,}", False),
    ("\\d{1,3}", False), ("[ab]{0,4}", False), ("\\ba{1,2}", False),
    ("^a{1,2}", False), ("\\Ga", False), ("(?i)a{1,2}", False),
    ("a|(?:b|cd)", False), ("(?:)", False), ("(?:a{0})", False),
    ("(a)(?:b|c)", False), ("a{255}", False), ("a{1,255}", False),
    ("a{1,256}", False), ("a{256}|b", False), ("a{255}|b{1,2}", False),
    ("a{256}|b{1,2}", False), ("a{300}|b{1,2}", False),
    ("a{65535}", False), ("a{65535}b", False), ("a{65536}", False),
    ("(?:a{1000}){65}", False), ("(?:a{1000}){66}", False),
    ("(?:a{1000}){65}|b{1,2}", False),
    ("(?:)*", True), ("(?:\\b)*", True), ("(?:)+", True),
    ("(?:(?=b))*", True), ("a(?:)*", True),
    # [VLOOKBEHIND] the zero-width class: `a{0}` is width 0 (the owner's
    # ruling 2026-12-02, "zero-count-accept: width", which superseded stage
    # 2's lexical bound), so `(?:a{0})*` is an unbounded repeat of a
    # zero-width body; libpcre2's lexical bound refuses it (125).
    ("(?:a{0})*", True),
    ("(?:(?=b))*a{1,2}", True), ("a{1,2}(?:\\b)+", True),
]

# Whole patterns: calls to bounded groups (the [DD-14.LB] reversal), the two
# stage-1-era backreference rows, and UTF-8 boundary cells (mode, pattern,
# zw).
EXTRA = [
    ("byte", "^(?(DEFINE)(?<g>a|ab))ab(?<=(?&g))$", False),
    ("byte", "^(?:(?<g>a|ab)){0}ab(?<=(?&g))$", False),
    ("byte", "(?(DEFINE)(?<g>ab))(?<=(?&g))x", False),
    ("byte", "(?(DEFINE)(?<g>a{1,2}))(?<=(?&g)|c)x", False),
    ("byte", "(a)(?<=\\1)x", False),
    ("byte", "(a|bc)(?<=\\1)x", False),
    ("byte", "(?<=a{1,2})x|(?<=b)y", False),
    ("byte", "(?<=a)(?<=b{1,2})x", False),
    ("utf8", "(?<=é{1,255})x", False),
    ("utf8", "(?<=é{1,256})x", False),
    ("utf8", "(?<=é|bc)x", False),
    ("utf8", "(?<=éé)x", False),
    ("utf8", "(?<=.{1,3})x", False),
    ("utf8", "(?<=\\X)x", False),
    # K168 (lane lbcount): which lookbehinds count toward LB. One written in a
    # DEFINE body in another lookbehind's text counts only when a lookbehind's
    # length reaches it through a call. The generated family is
    # lb_count_check.py (opt-in); libpcre2's LB beside each cell.
    ("byte", "(?<=a(?(DEFINE)(?<=bcd)))x", False),                    # 1
    ("byte", "(ab|b)(?<=\\1a(?(DEFINE)(?<=\\g{1}bc)))x", False),      # 3
    ("byte", "(?(DEFINE)(?<=a(?(DEFINE)(?<=bcd))))x", False),         # 1
    ("byte", "(?<=(?(DEFINE)(?<=b)))x", False),                       # 0
    ("byte", "(?<=(?(DEFINE)\\b))x", False),                          # 1
    ("byte", "(?<=(?<=b))x", False),                                  # 1
    ("byte", "(?<=a(?=(?(DEFINE)(?<=bcd))))x", False),                # 3
    ("byte", "(?<=a(?:(?(DEFINE)(?<=bcd))){0})x", False),             # 1
    ("byte", "(?<=a(?(DEFINE)(?<g>(?<=bcd)e)))x(?&g)", False),        # 1
    ("byte", "(?<=a(?(DEFINE)(?<g>(?<=bcd)e)))x(?<=(?&g))", False),   # 3
    ("byte", "(?<=(?(DEFINE)(?<g>(?<=b))))x(?<=(?&g))", False),       # 1
    ("byte", "(?<=a(?(DEFINE)(?<g>(?<=bcd))(?<=(?&g))))x", False),    # 1
]

# [VLOOKBEHIND] stage 2: §6.2.5's acceptance table (rev 5.4), every cell that
# is a whole pattern with a lookbehind, minus the latent REFUSE rows and the
# `${v}` rows (module docstring). The class is declared per row; the refuse
# reasons were set from §6.2.5's "stage 2" column (each row's order).
STAGE2 = [
    ('(a|bc)(?<=\\1)x', 'accept'),
    ('(a)(?<=\\1)x', 'accept'),
    ('(a{300})(?<=\\1)x', 'accept'),
    ('(a)(?<=\\1|b{300})x', 'accept'),
    ('(a{300})(?<=\\1|b{1,2})x', 'refuse:cap'),
    ('(a{1,255})(?<=\\1)x', 'accept'),
    ('(a{1,256})(?<=\\1)x', 'refuse:cap'),
    ('(?<=(a|bc)\\1)x', 'accept'),
    ('(?<=(a)\\1)x', 'accept'),
    ('(?<=\\1(a))x', 'accept'),
    ('(?<=\\1)(a)', 'accept'),
    ('(?<=\\g{+1})(a)x', 'accept'),
    ('(?<=\\1)(a{300})x', 'accept'),
    ('(a)?(?<=\\1)x', 'accept'),
    ('(?J)(?<n>a)|(?<n>bc)(?<=\\1)x', 'accept'),
    ('(?J)(?:(?<n>a)|(?<n>b))(?<=\\k<n>)x', 'refuse:dup'),
    ('(?J)(?<n>a)(?<n>b)?(?<=\\k<n>)x', 'refuse:dup'),
    ('(?J)(?<n>a)|(?<n>bc)(?<=\\k<n>)x', 'refuse:dup'),
    ('(?J)(?<n>a)(?<n>a)?(?<=\\k<n>)x', 'refuse:dup'),
    ('(?J)(?<n>a)(?<n>b)?(?(DEFINE)(?<g>\\k<n>))(?<=(?&g))x', 'refuse:dup'),
    ('(?J)(?<n>a)(?<n>b)?(c\\k<n>)(?<=\\3)x', 'refuse:dup'),
    ('(?J)(?<n>a)(?<n>b)?(?<=x(?=\\k<n>))y', 'accept'),
    ('(?J)(?<n>a)(?<n>b)?(?<=x(?(DEFINE)\\k<n>))y', 'accept'),
    ('(?J)(?<n>a)(?<n>b)?(?<=x(?:\\k<n>){0})y', 'zc'),
    ('(?|(a)|(bc))(?<=(?1))x', 'latent'),
    ('(?|(bc)|(a))(?<=(?1))x', 'latent'),
    ('(?<=(?|(a)|(b)))\\1x', 'latent'),
    ('(a+)(?<=\\1)x', 'refuse:bound'),
    ('(a+)(b\\1)(?<=\\2)x', 'refuse:bound'),
    ('(a|bc)(?<=\\1{2,})x', 'refuse:bound'),
    ('(a(?1)?)(?<=\\1)x', 'refuse:bound'),
    ('(a(?1){0})(?<=\\1)x', 'zc'),
    ('(a(?2){0})(b(?2)?){0}(?<=\\1)x', 'zc'),
    ('(?<=(a\\1))x', 'refuse:bound'),
    ('(a|b\\1)(?<=\\1)x', 'refuse:bound'),
    ('(a(?:\\1)?)(?<=\\1)x', 'refuse:bound'),
    ('(a\\1?)x(?<=\\1)', 'refuse:bound'),
    ('(a\\1{0})(?<=\\1)x', 'zc'),
    ('(a(?:\\1){0})(?<=\\1)x', 'zc'),
    ('(a(?=\\1)|b)(?<=\\1)x', 'accept'),
    ('(a(?=\\1))(?<=\\1)x', 'accept'),
    ('(a(?=(?1)))(?<=\\1)x', 'accept'),
    ('(a(?=\\2))(b\\1)?(?<=\\1)x', 'accept'),
    ('(a\\2)?(b\\1)?(?<=\\1)x', 'refuse:bound'),
    ('(a|\\2)(b|\\1)(?<=\\1)x', 'refuse:bound'),
    ('(a|\\2)(b|\\1)(?<=\\2)x', 'refuse:bound'),
    ('(a\\2)(b\\1)(?<=\\1)x', 'refuse:bound'),
    ('(a(?:\\2){0})(b\\1)(?<=\\2)x', 'zc'),
    ('(a|\\3)(b|\\1)(c)(?<=\\3)x', 'accept'),
    ('(a(?2)?)(b\\1)(?<=\\2)x', 'refuse:bound'),
    ('(a)(\\1)(?<=\\2)x', 'accept'),
    ('(a)(b\\1)(?<=\\2)x', 'accept'),
    ('(a|bc)(d\\1)(?<=\\2)x', 'accept'),
    ('((a|bc)\\2)(?<=\\1)x', 'accept'),
    ('(?<=(a|bc)(d\\1))x', 'accept'),
    ('(a|bc)(\\1)(?<=\\2)x', 'accept'),
    ('(\\2)(\\3)(a)(?<=\\1)x', 'accept'),
    ('(\\2)?(\\3)?(a|bc)(?<=\\1)x', 'accept'),
    ('(?<=\\1)(\\2)(\\3)(a)x', 'accept'),
    ('(a{300})(\\1)(?<=\\2)x', 'accept'),
    ('(a{300})(\\1)(?<=\\2|b{1,2})x', 'refuse:cap'),
    ('(a\\2)?(b)(?<=\\1)x', 'accept'),
    ('(a|\\2)(b)(?<=\\1)x', 'accept'),
    ('(b\\2)(a)(?<=\\1)x', 'accept'),
    ('(a(?2))(b){0}(?<=\\1)x', 'accept'),
    ('(a)(\\1)(?<=(?2))x', 'accept'),
    ('(a)(?(DEFINE)(?<g>\\1b))(?<=(?&g))x', 'accept'),
    ('(?(DEFINE)(?<g>a\\2))(b)(?<=(?&g))x', 'accept'),
    ('(?(DEFINE)(?<g>a\\2))(b|cd)(?<=(?&g))x', 'accept'),
    ('(b)(?(DEFINE)(?<g>a\\1))(?<=(?&g))x', 'accept'),
    ('(?(DEFINE)(?<g>\\2))(a)(?<=(?&g))x', 'accept'),
    ('(?(DEFINE)(?<g>a\\2))(b+)(?<=(?&g))x', 'refuse:bound'),
    ('(?(DEFINE)(?<g>a\\1))(?<=(?&g))x', 'refuse:bound'),
    ('(?(DEFINE)(?<g>\\1))(a)(?<=(?&g))x', 'refuse:bound'),
    ('(?<=(a(?2)))x(b\\1)?', 'refuse:bound'),
    ('(?<=(a(?2)))x(?(DEFINE)(b\\1))', 'refuse:bound'),
    ('(a)(?(DEFINE)(?<g>\\1{1,300}))(?<=(?&g))x', 'refuse:cap'),
    ('(a(?1){0})(?<=(?1))x', 'zc'),
    ('(?(DEFINE)(?<g>a(?&g){0}))(?<=(?&g))x', 'zc'),
    ('(a(?1)?)(?<=(?1){0}x)y', 'zc'),
    ('(?<=(?1))(a(?2){0})(b)x', 'accept'),
    ('(a)(?<=(?1))x', 'accept'),
    ('(a)(?<=\\1(?1))x', 'accept'),
    ('(a|bc)(?<=\\1(?1))x', 'accept'),
    ('(a(?<=\\1))x', 'refuse:reentry'),
    ('(a(?<=\\1)|b)x', 'refuse:reentry'),
    ('(?<=(a(?<=\\1)))x', 'refuse:reentry'),
    ('((?<=\\2)a)(b(?1))?x', 'refuse:reentry'),
    ('((?<=(?1))a)x', 'refuse:reentry'),
    ('(a(?<=\\2))(b)(?<=\\1)x', 'accept'),
    ('(a)(b(?<=\\1))(?<=\\2)x', 'accept'),
    ('(?<=\\2)(a)(b(?<=\\1))x', 'accept'),
    ('(a(?<=b(?<=\\1)))x', 'refuse:reentry'),
    ('(?J)(?<n>a)(?<n>b)?(?<=c(?<=\\k<n>))x', 'refuse:dup'),
    ('(a(?<=b(?<=(?1))))x', 'refuse:reentry'),
    ('(a)(?<=b(?<=\\1+)c+)x', 'refuse:bound'),
    ('(?<=x(a(?<=b(?<=\\1))))y', 'refuse:reentry'),
    ('(?<=b(?<=(a\\1)))x', 'refuse:bound'),
    ('(a(?<=b(?<=(?1))c+))x', 'refuse:reentry'),
    ('(a(?<=(?<=(?1))|c+))x', 'refuse:reentry'),
    ('(a(?<=b+(?<=(?1))))x', 'refuse:bound'),
    ('(a(?<=c+|(?<=(?1))))x', 'refuse:bound'),
    ('(a(?<=b+(?<=\\1)))x', 'refuse:bound'),
    ('(a)(?<=b+(?<=\\1+))x', 'refuse:bound'),
    ('(?J)(?<n>a)(?<n>b)?(?<=c+(?<=\\k<n>))x', 'refuse:bound'),
    ('(a(?<=b+(?=(?<=\\1))))x', 'refuse:bound'),
    ('(?<=b+(?<=c+))x', 'refuse:bound'),
    ('(?<=b+(?<=c+)d)x', 'refuse:bound'),
    ('(?<=b+|(?<=c+))x', 'refuse:bound'),
    ('(?<=b+(?=(?<=c+)))x', 'refuse:bound'),
    ('(?<=(?:b+|(?<=c+)))x', 'refuse:bound'),
    ('(?<=a(?(DEFINE)(?<=b+))c+)x', 'refuse:bound'),
    ('(?<=b(?<=c+)d+)x', 'refuse:bound'),
    ('(?<=(?<=c+)|b+)x', 'refuse:bound'),
    ('(?<=(?=(?<=c+))b+)x', 'refuse:bound'),
    ('(?<=a{30000}(?:a{40000}(?<=c+)))x', 'refuse:bound'),
    ('(?<=b{30000}\\1)(a{40000}(?<=c+))x', 'refuse:bound'),
    ('(a{40000}(?<=c+))(?<=a{30000}\\1)x', 'refuse:bound'),
    ('(?<=a(?:b(?:c{40000}(?<=d+))c{30000}))x', 'refuse:bound'),
    ('(?<=(?:a{40000}a{40000}(?<=c+)))x', 'refuse:ceiling'),
    ('(a)(?<=\\1(?<=c+))x\\2', 'refuse:resolve'),
    ('(a)(?<=(?1)(?<=c+))x\\2', 'refuse:resolve'),
    ('(a)(?<=\\1(?<=c+)(?C1))x', 'refuse:callout'),
    ('(a)(?<=\\1|(?<=c+))x\\3', 'refuse:resolve'),
    ('(?<=a{60000}b{6000}(?<=c+))x', 'refuse:ceiling'),
    ('(?<=(?:a{60000}|b)c{6000}(?<=d+))x', 'refuse:ceiling'),
    ('(?<=a{1,300}(?<=c+))x', 'refuse:bound'),
    ('(?<=a{1,300}|(?<=c+))x', 'refuse:bound'),
    ('(?<=a{1,300}(?<=c{1,300}))x', 'refuse:cap'),
    ('(?J)(?<=\\3)(?<n>a)(?<n>b)?(c(?<=\\k<n>))x', 'refuse:dup'),
    ('(?<=\\1)(c(?<=\\1))x', 'refuse:reentry'),
    ('(?<=\\1)(a(?<=\\1))x', 'refuse:reentry'),
    ('(?<=\\1b+)(c(?<=\\1))x', 'refuse:reentry'),
    ('(?<=a(?1)b+)(c(?<=\\1))x', 'refuse:reentry'),
    ('((?<=(?2)))(a(?<=(?1)))', 'refuse:reentry'),
    ('((?<=\\2))(a(?<=\\1))', 'refuse:reentry'),
    ('(?<=\\1)(b(?<=\\2))(c(?<=\\1))x', 'refuse:reentry'),
    ('(a(?<=\\2))(b\\1)x', 'refuse:reentry'),
    ('()(\\1\\1)(\\2\\2)(?<=\\3)x', 'accept'),
    ('(?<=(x(?<=\\2)))(b\\1)y', 'refuse:reentry'),
    ('(?<=(x\\2(?<=c+)))(b\\1)y', 'refuse:bound'),
    ('((?<=\\2))(a(?=(?<=\\1)))', 'refuse:reentry'),
    ('((?<=\\2))(a(?!(?<=\\1)))', 'refuse:reentry'),
    ('((?<=\\2))(a(?=(?=(?<=\\1))))', 'refuse:reentry'),
    ('((?<=\\2))(a(?=x|(?<=\\1)))', 'refuse:reentry'),
    ('((?<=\\2))(a(?=(?(DEFINE)(?<=\\1))))', 'refuse:reentry'),
    ('((?<=(?2)))(a(?=(?<=(?1))))', 'refuse:reentry'),
    ('(a(?=(?<=\\1)))x', 'refuse:reentry'),
    ('(a(?<=b(?=(?<=\\1))))x', 'refuse:reentry'),
    ('(?<=\\1)(a(?=(?<=\\1)))x', 'refuse:reentry'),
    ('((?=(?<=\\2)))(a(?=(?<=\\1)))', 'refuse:reentry'),
    ('((?=(?<=(?2))))(a(?=(?<=(?1))))', 'refuse:reentry'),
    ('((?<=\\2))(a(?=\\1))', 'accept'),
    ('((?<=(?2)))(a(?=(?1)))', 'accept'),
    ('((?=(?<=\\2)))(a(?=\\1))', 'accept'),
    ('((?<=\\2))(a(?(DEFINE)(?<=\\1)))', 'accept'),
    ('((?<=(?2)))(a(?(DEFINE)(?<=(?1))))', 'accept'),
    ('(?<=\\1)(a(?=(?<=b)))x', 'accept'),
    ('(?<=a(?(DEFINE)(?<=b+)))x', 'pcre2bug'),
    ('(?<=a(?(DEFINE)(?<g>(?<=b+))))x(?&g)', 'pcre2bug'),
    ('(?<=(?:a+){0}x)y', 'zc'),
    ('(?<=(a+){0}x)y', 'zc'),
    ('(?<=(?:a|b+){0}x)y', 'zc'),
    ('(a+)(?<=\\1{0}x)y', 'zc'),
    ('(?<=(?:\\1+){0}x)(b)y', 'zc'),
    ('((?<=x(?:\\1){0})a)', 'zc'),
    ('((?<=x(?:(?1)){0})a)', 'zc'),
    ('(a)(?<=\\1{0}x)y', 'accept'),
    ('(?<=(?:a{0,2}){0}x)y', 'accept'),
    ('(?<=(?:a{1,300}){0}x|b{1,2})y', 'accept'),
    ('(a{1,300})(?<=\\1{0}x|b{1,2})y', 'accept'),
    ('(?<=a(?(DEFINE)(?<g>b+)))x', 'accept'),
    ('(?<=a(?(DEFINE)b+))x', 'accept'),
    ('(?<=a(?(DEFINE)(?<g>(?&g)b)))x', 'accept'),
    ('(?<=(?(DEFINE)a+)x)y', 'accept'),
    ('(?<=a(?:b+){0})x', 'zc'),
    ('(a(?(DEFINE)(?<g>b+)))(?<=\\1)x', 'accept'),
    ('(?<=(?1))(a(?(DEFINE)(b+)))x', 'accept'),
    ('(a(?(DEFINE)(?<g>\\1)))(?<=\\1)x', 'accept'),
    ('((?<=x(?(DEFINE)\\1))a)', 'accept'),
    ('(a(?(DEFINE)(?<g>b{40000}c{40000})))(?<=\\1)x', 'accept'),
    ('((?<=x(?(DEFINE)(?1)))a)', 'accept'),
    ('(a(?(DEFINE)(?<g>(?<=\\1)b)))x', 'refuse:reentry'),
    ('(?<=(?:a{30000}b{35536}){0}x)y', 'ceil0'),
    ('(?<=(?:a{30000}){0}(?:b{30000}){0}(?:c{30000}){0}x)y', 'accept'),
    ('(a{40000}b{40000})(?<=\\1{0}x)y', 'ceil0'),
    ('(a(?:b{40000}c{40000}){0})(?<=\\1)x', 'ceil0'),
    ('(a{65535})(?<=\\1)x', 'accept'),
    ('(a{65535})(?<=\\1b)x', 'refuse:ceiling'),
    ('(a{30000})(?<=\\1\\1)x', 'accept'),
    ('(a{40000})(?<=\\1\\1)x', 'refuse:ceiling'),
    ('(a{65535})(\\1\\1)(\\2\\2)(?<=\\3)x', 'refuse:ceiling'),
    ('(a{65535})(\\1\\1)...(\\25\\25)(?<=\\26)x', 'accept'),
    ('(a{65535})(\\1\\1)(?<=\\2)x', 'refuse:ceiling'),
    ('(?<=(?:(?:a{65535}){65535}){65535})x', 'refuse:ceiling'),
    ('(?<=(?:(?:(?:a{65535}){65535}){65535}){2})x', 'refuse:ceiling'),
    ('(a{1,127})(?<=\\1\\1)x', 'accept'),
    ('(a{1,128})(?<=\\1\\1)x', 'refuse:cap'),
    ('(a{200})(?<=\\1\\1)x', 'accept'),
    ('(a|bc)(?<=\\1{2})x', 'accept'),
    ('(a|bc)(?<=\\1?)x', 'accept'),
    ('()(?<=\\1a)x', 'accept'),
    ('(a{0})(?<=\\1)x', 'accept'),
    ('(a?)(?<=\\1)x', 'accept'),
    ('((?:)*)(?<=\\1)x', 'zw'),
    ('((?:)*a)(?<=\\1)x', 'zw'),
    ('(a(?:\\b)*)(?<=\\1)x', 'zw'),
    ('(?<n>a|bc)', 'accept'),
    ('(a|bc)(?<!\\1)x', 'accept'),
    ('(a|bc)(?<*\\1)x', 'accept'),
    ('(?i)(a|bc)(?<=\\1)x', 'accept'),
    ('(?i)(k)(?<=\\1)x', 'accept'),
    ('(?i)(s)(?<=\\1)x', 'accept'),
    ('(a)(?<=a(?=\\1))x', 'accept'),
    ('(a(?<=b(?=\\1)))x', 'accept'),
    ('(a)(?<=\\2)x', 'refuse:resolve'),
    ('(a)(?<=\\1|b+)x', 'refuse:bound'),
    ('(a)(?<=\\1|b+)(?<=c+)x', 'refuse:bound'),
    ('(a)(?<=\\1|b+)x\\2', 'refuse:resolve'),
    ('(a)(?<=\\1|b+(?C1))x', 'refuse:callout'),
    ('(a)(?<=\\2|b+)x', 'refuse:resolve'),
    ('(?=(a(*ACCEPT)bc))\\w+(?<=\\1)x', 'latent'),
    ('(?<=(?:b{60000}){2}|c+)x', 'refuse:bound'),
    ('(?<=(?:a{40000}){2}(?:a+){0})y', 'refuse:ceiling'),   # vlbfix2: 80000 by width once the {0} is 0
    ('(?<=(?:a+){0}(?:a{40000}){2})y', 'refuse:ceiling'),   # vlbfix2: 80000 by width once the {0} is 0
]

# The zero-width doubling chain `()(\\1\\1)...(?<=\\k)x` (§6.2.5, COMPLEXITY-1):
# k = 20 and k = 2000 both accept (lb 0); k = 2001 is lb-budget side A's
# stated divergence (libpcre2: too complicated, 135).
def doubling(k):
    return "()" + "".join("(\\%d\\%d)" % (i, i) for i in range(1, k)) \
        + "(?<=\\%d)x" % k


STAGE2 += [(doubling(20), "accept"), (doubling(2000), "accept"),
           (doubling(2001), "budget")]
# The ten reference spellings (§6.2.5 "spellings"): each lb 2, range [1,2].
STAGE2 += [("(?<n>a|bc)(?<=%s)x" % r, "accept")
           for r in ("\\k<n>", "\\k{n}", "\\k'n'", "(?P=n)", "\\g{n}")]
STAGE2 += [("(a|bc)(?<=%s)x" % r, "accept")
           for r in ("\\g1", "\\g{1}", "\\g{-1}")]
STAGE2 += [("(?<=\\g{+1}x)(a|bc)", "accept"), ("(?<=\\1x)(a|bc)", "accept")]


def population():
    """(mode, pattern, class) rows: class is "zw" for the BODIES/EXTRA
    zero-width class, "accept"/"refuse:*" otherwise (stage 1's rows carry
    no reason, so their refusals count as "refuse:s1")."""
    rows = []
    for body, zw in BODIES:
        for sp in SPELL:
            rows.append(("byte", sp % body, "zw" if zw else None))
    rows += [(m, p, "zw" if zw else None) for m, p, zw in EXTRA]
    rows += [("byte", p, c) for p, c in STAGE2]
    return rows


# [K37] The compile of a LONG pattern (the k = 2000/2001 doubling chains, 21 KB)
# is the one a planted compiler turns into a RUNAWAY ALLOCATION (S3711: 4 GB in
# 8 s, ~640 MB/s): a bare subprocess timeout let it reach tens of GB and killed
# cloud mech shard 66's runner (run 47027275422). So a long pattern goes
# through the SAME scripts/watchdog bound pcrec_run --hostile uses
# (tests/lib/gen_timeout.sh: wall 60 s, CPU 20 s, tree RSS PCRECRUNMEM = 512m).
# Short patterns keep the bare call: watchdog costs ~170 ms a call (measured,
# gen_timeout.sh), far too much for the other 470 cells, and the doubling
# blow-up needs the long chain. A watchdog kill (122 memory, 123 CPU, 124 wall)
# is a CRASH, never a refusal.
HOSTILE_LEN = 4096
WATCHDOG = os.path.join(ROOT, "scripts", "watchdog")
WD_KILLED = (122, 123, 124)


def run_pcrec(argv, pat):
    """(returncode, stdout) of one pcrec invocation; returncode -1 is a kill
    the bare timeout made, WD_KILLED a kill the hostile path made."""
    if len(pat) > HOSTILE_LEN:
        argv = [WATCHDOG, "-l", "vlb_accept", "-S", "vlb_accept",
                "-s", "60", "-c", "20",
                "-m", os.environ.get("PCRECRUNMEM", "512m"),
                "-L", os.path.join(ROOT, "build", "watchdog.log"), "--"] + argv
    try:
        r = subprocess.run(argv, capture_output=True, timeout=120)
    except subprocess.TimeoutExpired:
        return -1, b""
    return r.returncode, r.stdout


def pcrec_judge(pcrec, mode, pat):
    """(None, None) if pcrec refuses (the DEFAULT route, `-o -`), else
    (judgment, rx_VALID_LB). The judgment is True/False:
    some lookbehind branch varies, read from the VM listing (`--emit-ir`
    lists the VM program only, so it is asked under --engine=vm; a pattern
    the default route accepts and the listing cannot describe is "NOJUDGE",
    a bad cell, never a silent False)."""
    enc = "byte" if mode == "byte" else "utf8"
    # The emitted-size caps are raised: the k = 2000 chain's artifact is
    # 3.7 MB (a resource refusal is not the accept set's question).
    base = [pcrec, "--features", FEATS, "-e", enc, "--max-emit-bytes=100000000",
            "--max-emit-code-bytes=100000000", "--warn-emit-bytes=0",
            "--pattern", pat]
    rc, out = run_pcrec(base + ["-o", "-"], pat)
    # A CRASH is never a refusal (review r146 SAB-3): a signal (rc < 0) or a
    # shell-style signal code (rc >= 128) scores BAD on every cell, or a crash
    # on a `refuse:*` cell would pass as the expected refusal.
    if rc < 0 or rc >= 128 or rc in WD_KILLED:
        return "CRASH", None
    if rc != 0:
        return None, None
    m = VALID_LB.search(out.decode("utf-8", "replace"))
    lb = int(m.group(1)) if m else None
    rc, out = run_pcrec(base + ["--engine=vm", "--emit-ir"], pat)
    if rc < 0 or rc in WD_KILLED:
        return "CRASH", lb
    if rc != 0:
        return "NOJUDGE", lb
    return bool(VARIES.search(out.decode("utf-8", "replace"))), lb


def pcre2_accepts(mode, pat, mvlb):
    """None if libpcre2 refuses, else its PCRE2_INFO_MAXLOOKBEHIND."""
    opts = 0 if mode == "byte" else P.PCRE2_UTF
    try:
        c = P.compile(pat if mode == "byte" else pat.encode("utf-8"), opts, mvlb)
        return c.max_lookbehind()
    except P.Pcre2Error:
        return None


def main():
    pcrec = sys.argv[1]
    total = both = divergent = pcre2only = bad = 0
    lbn = 0
    stated = {"ceil0": 0, "zc": 0, "budget": 0, "pcre2bug": 0}
    refuse = {}
    for mode, pat, cls in population():
        total += 1
        mine, mylb = pcrec_judge(pcrec, mode, pat)
        if mine == "CRASH":
            bad += 1
            print("CRASH\t%s\t%s\tpcrec crashed" % (mode, pat))
            continue
        theirs = pcre2_accepts(mode, pat, None)
        if mine is None:
            if theirs is not None:
                if cls == "pcre2bug":
                    stated["pcre2bug"] += 1
                else:
                    pcre2only += 1
            elif cls is not None and cls.startswith("refuse:"):
                refuse[cls[7:]] = refuse.get(cls[7:], 0) + 1
            elif cls is None:
                refuse["s1"] = refuse.get("s1", 0) + 1
            else:
                bad += 1
                print("CLASS\t%s\t%s\tdeclared %s, both refuse"
                      % (mode, pat, cls))
            continue
        if cls == "pcre2bug":
            bad += 1
            print("CLASS\t%s\t%s\tdeclared pcre2bug, pcrec compiles" % (mode, pat))
            continue
        if theirs is None:
            if cls == "zw":
                divergent += 1
            elif cls in ("ceil0", "zc", "budget"):
                stated[cls] += 1
            else:
                bad += 1
                print("ACCEPT\t%s\t%s\tpcrec compiles, libpcre2 refuses"
                      % (mode, pat))
            continue
        if cls not in (None, "accept"):
            # Accepted by both: not the declared class's shape after all, a
            # generator error, never a pass.
            bad += 1
            print("CLASS\t%s\t%s\tdeclared %s, both accept"
                  % (mode, pat, cls))
            continue
        both += 1
        if mine == "NOJUDGE":
            bad += 1
            print("NOJUDGE\t%s\t%s\tpcrec compiles, --engine=vm --emit-ir "
                  "refuses" % (mode, pat))
            continue
        if mylb != theirs:
            bad += 1
            print("LB\t%s\t%s\trx_VALID_LB %s, libpcre2 MAXLOOKBEHIND %d"
                  % (mode, pat, mylb, theirs))
        else:
            lbn += 1
        at0 = pcre2_accepts(mode, pat, 0) is not None
        if mine == at0:
            bad += 1
            print("CLASSIFY\t%s\t%s\tpcrec varies=%s, libpcre2@0 accepts=%s"
                  % (mode, pat, mine, at0))
    print("vlb_accept: total=%d both=%d divergent=%d pcre2only=%d bad=%d"
          % (total, both, divergent, pcre2only, bad))
    print("vlb_accept2: lb=%d ceil0=%d zc=%d budget=%d pcre2bug=%d refuse=%s"
          % (lbn, stated["ceil0"], stated["zc"], stated["budget"], stated["pcre2bug"],
             ",".join("%s:%d" % kv for kv in sorted(refuse.items()))))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
