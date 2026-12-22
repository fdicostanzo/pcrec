P={
'dota':lambda n:'.*a'*n,
'astarb':lambda n:'a*b'*n,
'digaz':lambda n:'[0-9]*[a-z]'*n,
'words':lambda n:'(?:get|post|put|delete|patch){1,%d}'%n,
'quote':lambda n:r'(?:[^"]|\\"){1,%d}'%n,
}
N={'dota':(512,1024,2048),'astarb':(512,1024,2048),'digaz':(1000,2000,4000),'words':(500,1000,2000),'quote':(1000,2000,4000)}
