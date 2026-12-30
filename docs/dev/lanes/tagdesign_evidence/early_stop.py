# early end of the group walk, today's rule against the widened one (a group ending at a fixed distance from E no longer blocks it)
import sys,types,os,multiprocessing; multiprocessing.set_start_method("fork")
E=sys.argv[1]; wide=sys.argv[2]=='wide'; sys.path.insert(0,E)
src=open(E+'/tagmodel.py').read(); k="v=='U' or v[0]!='p' for p in vs for g in p[1:] for v in g"
assert src.count(k)==1
if wide: src=src.replace(k,"True for p in vs for g in p[1:] for v in g")
m=types.ModuleType('tagmodel'); m.__file__=E+'/tagmodel.py'; sys.modules['tagmodel']=m; exec(compile(src,E+'/tagmodel.py','exec'),m.__dict__)
if sys.argv[3]=='show':
    q=m.Mach(sys.argv[4].encode(),'' ); print(m.code(q))
else:
    import instr; sys.argv=['instr.py']+sys.argv[4:]; instr.main()
