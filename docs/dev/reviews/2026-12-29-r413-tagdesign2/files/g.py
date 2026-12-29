import sys,time;sys.path.insert(0,sys.argv[1]);sys.dont_write_bytecode=True
import tagmodel as M
for k in(1,2,3):
  for t in(r'(?:(?:([ab]){3}){1,%d}(bb(\w)|([^a].)))+'%k, r'((?:([ab]){3}){1,%d}(bb(?:\b)?(\w|(?i:a))|([^a].)))+\z'%k):
    a=time.time()
    try:
        m=M.Mach(t.encode(),'',False);u=M.Mach(t.encode(),'',False,tagged=False);f=m.facts();print(t,'raw',m.raw,'with',m.n,'without',u.n,'registers',f['regs'],round(time.time()-a),flush=True)
    except Exception as e:print(t,type(e).__name__,e,flush=True)
