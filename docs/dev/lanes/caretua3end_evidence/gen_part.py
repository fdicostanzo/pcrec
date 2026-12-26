"""gen_part.py N SEED ENC > FILE -- hex patterns of the shape `^P|Q$` where Q holds its own start anchor (review r386 F1): the split's part
Q is a moved pattern of its own. A third have a byte every branch needs, so the WHOLE pattern states one."""
import random, sys
n, R, enc = int(sys.argv[1]), random.Random(int(sys.argv[2])), sys.argv[3]; c = R.choice; U = enc == "utf8"
P = ["^x", "^GET ", r"^\d+", r"^ab\b", r"\Aq", "^(a|b)c", r"^\s*x"] + ([r"^\x{e9}", r"^\p{L}+;"] if U else [r"^\xe9"])
H = [r"\n(?m:^)", r"(?:^|\s)", r"(?:\n(?m:^)|\s)", r"(?:(?m:^)|,)", r"(?:^|\b)", r"(?<=\n)(?m:^)", r"(\n(?m:^))"] + ([r"(?:(?m:^)|\x{e9})"] if U else [])
X = ["#", "END", "=", "(?i:err)", "@", "[#@]", "a"] + ([r"\x{e9}", r"\x{20ac}", r"(?i:\x{e9})"] if U else [])
M = [r"\w+", r"(\w+)", "[^;]*", ".*", r"(?:\w+\s)*", ""] + ([r"\p{L}+", r"[^\x{e9}]*"] if U else [])
T = ["$", r"\z", r"\b$", r"\Z", r"(?!\w)$"]
seen = {}
while len(seen) < n:
    x = c(X); seen.setdefault(c(P) + (x if R.random() < .33 else "") + "|" + c(H) + x + c(M) + c(T))
sys.stdout.write("".join(p.encode("latin1").hex() + "\n" for p in seen))
