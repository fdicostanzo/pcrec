import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D
for rx in ["(?:a(?=a{0,3}b))*", "(?:a(?=a{0,6}b))*", "(?:a(?=a{0,6}b))*a*b", "(?:a(?=a?b))*", "a+(?=a?b)", "(?:[ab](?=[ab]{0,4}c))*c"]:
    M = D.build(('rx', D.lit(rx)))
    print("SUBSUME=%s %-26s states=%s" % (os.environ["SUBSUME"], rx, D.count_states(M, cap=100000)), flush=True)
