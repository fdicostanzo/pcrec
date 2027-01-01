# r448fix (R-10 item 4): each clause of wrap_shape_check.py's walk-loop form disabled in turn (a source edit,
# exec'd in place of the script); its own per-clause control must then FAIL. Usage: shapemut.py TREE PCREC OUTDIR
import concurrent.futures as cf, os, subprocess, sys
W, P, OUT = sys.argv[1:4]
SRC = os.path.join(W, "tests/memfn/wrap_shape_check.py")
src = open(SRC).read()
MUT = {
 "no-walk-macro": ('probs.append(f"{name.decode()}: no walk macro {wv.decode()} is defined before the WL block")', 'pass'),
 "place": ("        if not placed:\n", "        if False:\n"),
 "pair-dropped": ('if vector and not m.group("pair"):', 'if False:'),
 "pair-at-scalar": ('if not vector and m.group("pair"):', 'if False:'),
 "pair-copy": ('if m.group("pair") and m.group("o1") != m.group("o"):', 'if False:'),
 "else-arm": ('probs.append(f"{name.decode()}: the #else arm is not today\'s loop through the walk macro and WT")', 'pass'),
 "not-b-walk": ('        return None, "the walk macro\'s body is not B-walk\'s (a table walk takes no loop macro)"', '        return None, "x"'),
 "band": ("    if not 1 <= n <= WALK_LOOP_CMPS:\n", "    if False:\n"),
 "not-chain": ("    if mem is None:\n        return None", "    if False:\n        return None"),
 "bound-folded": ('elif m.group("g") == folded and folded != want:', 'elif False:'),
 "literal": ('elif m.group("g") != want:', 'elif False:'),
 "redefined": ('if use and re.search(rb"^(?:#undef|#define) "', 'if False and re.search(rb"^(?:#undef|#define) "'),
 "uses": ('m.group(2) == m.group(5).upper()]\n    calls = [m.group(1).decode() for m in cm]\n    if sorted(calls) != sorted(defs) or len(set(calls)) != len(calls):', 'm.group(2) == m.group(5).upper()]\n    calls = [m.group(1).decode() for m in cm]\n    if False:'),
 "guarded": ('if not gm or int(gm.group(2), 16) < pb:', 'if False and (not gm or int(gm.group(2), 16) < pb):'),
 "stray": ('if WL_ANY.search(undone) or undone.count(GNUC_IF) != deny.count(GNUC_IF):', 'if False:'),
 "undo": ('    if undone != deny:\n        dl, ul = deny.split(b"\\n"), undone.split(b"\\n")\n        i = next((k for k in range(min(len(dl), len(ul))) if dl[k] != ul[k]), min(len(dl), len(ul)))\n        probs.append(f"the default with its loop block cut', '    if False:\n        dl, ul = deny.split(b"\\n"), undone.split(b"\\n")\n        i = next((k for k in range(min(len(dl), len(ul))) if dl[k] != ul[k]), min(len(dl), len(ul)))\n        probs.append(f"the default with its loop block cut'),
 "move-call": ('if moves != (nc > 0) or calls_in(form, dtxt):', 'if False:'),
 "class": ('if form == "walk-loop" and wcls and wl_class(wtxt) != wcls:', 'if False:'),
 "holds": ('elif not body or holds.encode() not in body:', 'elif False:'),
 "no-move": ('    if not ok or not mv:\n        probs.append("the witness does not move', '    if False:\n        probs.append("the witness does not move'),
 "null-no-walk": ('if b"_WV(" not in wtxt:', 'if False:'),
 "null-text": ('if b"_WL(" in wtxt or wtxt != dtxt:', 'if False:'),
}
RUN = ("import sys; sys.argv=['wrap_shape_check.py','--pcrec',%r,'--root',%r,'--form','walk-loop','--every','100000','--jobs','2'];"
       "f=%r; g={'__name__':'__main__','__file__':f}; sys.path.insert(0, %r); exec(compile(open(sys.argv.pop() if False else %r).read(),f,'exec'),g)")
def one(k):
    o, n = MUT[k]
    if src.count(o) != 1:
        return k, "EDIT-NOT-UNIQUE (%d)" % src.count(o), ""
    mp = os.path.join(OUT, "mut_%s.py" % k)
    open(mp, "w").write(src.replace(o, n))
    r = subprocess.run([sys.executable, "-I", "-c", RUN % (P, W, SRC, os.path.join(W, "tests/lib"), mp)],
                       capture_output=True, timeout=600)
    out = r.stdout.decode(errors="replace") + r.stderr.decode(errors="replace")
    own = [l for l in out.splitlines() if l.startswith("FAIL: [wrap-shape-control] [%s]" % k)]
    return k, ("KILLED by its own control (%d line(s))" % len(own) if own else
               "crashed rc %d" % r.returncode if r.returncode and "Traceback" in out else "SURVIVED"), (own[:1] or [out[-300:]])[0]
res = {}
with cf.ThreadPoolExecutor(os.cpu_count()) as ex:
    for k, v, line in ex.map(one, MUT):
        res[k] = (v, line)
base = subprocess.run([sys.executable, "-I", SRC, "--pcrec", P, "--root", W, "--form", "walk-loop", "--every", "100000"],
                      capture_output=True).stdout.decode()
print("unmutated: " + " / ".join(l for l in base.splitlines() if l.startswith("checks ")))
for k in MUT:
    print("%-15s %s\n                %s" % (k, res[k][0], res[k][1][:200]))
