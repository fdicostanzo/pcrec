"""lane capdesign: patterns with groups whose exact DFA is large. BASE (VM + pre-check) against TRIAL (DFA): engine, pre-check
language, compile seconds (rough, the compiler's own), object bytes of .text+.rodata+.data."""
import os, subprocess, sys, tempfile, time
B, T, S = os.environ["BASE"], os.environ["TRIAL"], os.environ["SCR"]
L = []
for n in (2, 4, 6, 8, 10, 12): L.append("[ab]*a[ab]{%d}(c)" % n)
for n in (20, 100, 500, 2000): L += ["x([a-z]{%d})y" % n, "x([a-z]{1,%d})y" % n, "([a-z]{1,%d})@" % n, '"([^"]{0,%d})"' % n]
L += [r"(\w{1,64})@example\.com", r"^(\d{1,3}(?:\.\d{1,3}){3})$", r"([a-z0-9]{2,30}\.){1,8}com", r"(?:foo|bar).{0,40}(baz)", r"(error|warn).{0,80}timeout$", r"key=([0-9a-f]{32})\b"]
print("pattern\tb_engine\tb_lang\tb_s\tb_bytes\tt_engine\tt_why\tt_s\tt_bytes")
d = tempfile.mkdtemp(dir=S)
for p in L:
    row = [p]
    for exe in (B, T):
        t = time.time(); q = subprocess.run([exe, "--features", "all", "-p", "rx", "-o", d + "/o.c", "--pattern", p], capture_output=True, timeout=300); t = time.time() - t
        if q.returncode: row += ["REFUSED", q.stderr.decode()[:60].strip(), "%.2f" % t, ""]; continue
        st = dict(l.split(None, 2)[1:] for l in open(d + "/o.c").read().split("\n") if l.startswith("#define RX_") and len(l.split(None, 2)) == 3)
        subprocess.run(["gcc", "-O1", "-w", "-c", d + "/o.c", "-o", d + "/o.o"], timeout=600)
        sz = sum(int(l.split()[1]) for l in subprocess.run(["size", "-A", d + "/o.o"], capture_output=True).stdout.decode().split("\n") if l.startswith((".text", ".rodata", ".data")))
        row += [st["RX_ENGINE"].strip('"'), (st.get("RX_VM_PREFILTER_LANG", "-") if exe == B else st.get("RX_ENGINE_WHY", "-"))[:50], "%.2f" % t, str(sz)]
    print("\t".join(row)); sys.stdout.flush()
