import os, sys, glob, subprocess, random, tempfile, hashlib
W, BASE, S = sys.argv[1], sys.argv[2], sys.argv[3]
NEW = W + "/build/pcrec"
def run(b, args, d):
    r = subprocess.run(["timeout", "60", b] + args, capture_output=True, cwd=d)
    files = sorted((f, hashlib.sha256(open(os.path.join(d, f), "rb").read()).hexdigest()) for f in os.listdir(d) if f.startswith("o"))
    return (r.returncode, r.stdout, r.stderr, files)
def cmp(args, tally):
    a, b = tempfile.mkdtemp(dir=S), tempfile.mkdtemp(dir=S)
    x, y = run(BASE, args, a), run(NEW, args, b)
    tally[0] += 1; tally[1] += x[0] == 0
    if x != y:
        tally[2] += 1
        if tally[2] < 4: print("MOVED", args[:6], x[0], y[0], x[2][:200], y[2][:200])
files = sorted(glob.glob(W + "/tests/**/*.rxt*", recursive=True) + glob.glob(W + "/examples/**/*.rxt*", recursive=True))
t = [0, 0, 0]
for f in files:
    cmp(["--features", "all", "--list-callouts", f], t)
print("list-callouts: runs %d ok %d moved %d" % tuple(t))
t = [0, 0, 0]
random.seed(223)
atoms = ["a", "$$", "$1", "${2}", "${name}", "$name", "${n2}", "${!v}", "${!name}", "${v1:-x}", "${n:+a:b}", "${1:-d}", "$0", "\\U", "\\E", "\\n", "\\3", "${", "$", "}", ":", "*MARK", "$*MARK", "${!a:-b}", "${other}", "$name2"]
for i in range(2500):
    tm = "".join(random.choice(atoms) for _ in range(random.randint(1, 12)))
    for extra in ([], ["--features", "subst-extended"]):
        cmp(["-p", "rx", "--subst", tm, "-o", "o.c"] + extra, t)
print("subst: runs %d ok %d moved %d" % tuple(t))
t = [0, 0, 0]
sets = glob.glob(W + "/measure_store/*/*/set.tsv")
d = tempfile.mkdtemp(dir=S)
subprocess.run([sys.executable, "-I", W + "/tests/knowledge/mfixtures.py", sets[0], d], check=True, capture_output=True)
fx = sorted(glob.glob(d + "/**/*.tsv", recursive=True)) + sets
for f in fx:
    for v in ([], ["--view=decoded"], ["--view=canonical"], ["--view=item"], ["--view=readers"]):
        cmp(["--list-measurements=" + f] + v, t)
    cmp(["--measures=" + f, "-p", "rx", "--pattern", "a(b|c)+d", "-o", "o.c"], t)
print("measures: runs %d ok %d moved %d over %d files" % (*t, len(fx)))
