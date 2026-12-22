src=open('my.py').read()
def sub(a,b):
    global src
    assert a in src,a
    src=src.replace(a,b)
if MUT=='early': sub("                else: go(x[4],mem|{(x[1],q)},ent)","                else: go(x[4],mem|({(x[1],q)} if not K.accepting(q) or not x[2] else frozenset()),ent)"); sub("if not m: assert not x[2]; go","if not m: go")
if MUT=='stay': sub("go(x[4],mem-{(x[1],m[0])},ent)","go(x[4],mem,ent)"); sub("assert not mem\n","pass\n"); sub("; assert not any(k==x[1] for k,_ in mem)","")
if MUT=='seen': sub("if (i,mem,ent) in seen: return\n            seen.add((i,mem,ent))","if (i,ent) in seen: return\n            seen.add((i,ent))")
if MUT=='empty': sub("go(x[2] if x[1] in ent else x[1],mem,ent-{x[1]})","go(x[1],mem,ent)")
if MUT=='loopanch': sub("if n[3]!=1:\n            o=adv(fl","if False:\n            o=adv(fl")
if MUT=='erase': sub("if (M.of(x[3]).accepting(m[0]))==x[2]","if True")
exec(compile(src,'mutated','exec'),my.__dict__); from my import *
