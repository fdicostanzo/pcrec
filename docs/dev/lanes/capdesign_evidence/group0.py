"""lane capdesign: `L(?<0>B)R` modelled by three PCRE2 spellings, find-all by PCRE2's own global loop (libpcre2):
  forward  = L\\K(?:B)(?=R)     the next match's leading part starts at or after the reported end
  back     = (?<=L)(?:B)(?=R)  the next match's leading part may lie in text already reported
  whole    = L(B)R, group 1    the next search starts after ALL the text used"""
import os, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../.."); os.environ.setdefault("SPIKE_DIR", R + "/studies/dfacap_spike")
sys.path[:0] = [R + "/docs/design/dfa_engine/dfa_captures", os.environ["SPIKE_DIR"]]
import fixcap_fact as F, oracle
def loop(pat, s, n, g):
    try: P = oracle.Pcre2(pat.encode(), "", False, n)
    except Exception as e: return "REFUSED"
    out = []; pos, opt = 0, 0
    while pos <= len(s):
        m = F.pmatch(P, s, pos, opt)
        if m is None:
            if not opt: break
            pos, opt = pos + 1, 0; continue
        a, b = m[1][0] if g else m[0]; out.append("%d-%d %r" % (a, b, s[a:b].decode()))
        S0, E0 = m[0]
        pos, opt = E0, (F.PCRE2_NOTEMPTY_ATSTART | F.PCRE2_ANCHORED) if S0 == E0 else 0
    return ", ".join(out) or "none"
print("libpcre2", oracle.pcre2_version())
for L, B, T, s in [(r"\d", r"\d", "", "123"), (r"\d", r"\d", "", "123456"), (",", "[^,]*", "", "a,b,,c"), ("a", "a", "", "aaaa"), ('"', '[^"]*', '"', '"a" "b"'),
                   (r"\$", r"\d+", r"\b", "$15 $7"), ("frank", "fred", "fish", "frankfredfish"), ("a", "", "b", "abab"), (" ", r"\w+", " ", " one two three "), (r"\w", r"\w", r"\w", "abcdef")]:
    print("%s(?<0>%s)%s  on %r" % (L, B, T, s))
    print("   forward %s\n   back    %s\n   whole   %s" % (loop("%s\\K(?:%s)(?=%s)" % (L, B, T), s.encode(), 0, 0), loop("(?<=%s)(?:%s)(?=%s)" % (L, B, T), s.encode(), 0, 0), loop("%s(%s)%s" % (L, B, T), s.encode(), 1, 1)))
