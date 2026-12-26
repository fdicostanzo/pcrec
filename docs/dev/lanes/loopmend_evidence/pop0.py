"""loopmend: pcrec's arguments for a flags word (pop.py and build.py)"""
def args(fl):return ['--features','all','--no-captures','-p','rx']+(['-i'] if 'i' in fl else [])+(['--ucp'] if 'u' in fl else [])+(['-e','utf8'] if '8' in fl else [])
