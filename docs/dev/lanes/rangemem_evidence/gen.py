import sys
def fam(k,n):
    W=r'\p{L}'
    return {
     'cls':lambda:r'[\p{L}]'*n, 'bare':lambda:W*n, 'ucpw':lambda:'(*UCP)'+r'\w'*n,
     'ci':lambda:'(?i)'+r'[\p{Lu}x]'*n, 'look':lambda:r'(?<=\p{L})a'*n, 'lookahead':lambda:r'(?=\p{L}).'*n,
     'alt':lambda:'|'.join(r'\p{L}%d'%i for i in range(n)), 'alt2':lambda:r'(?:\p{L}|\p{Nd}x)'*n,
     'plus':lambda:r'\p{L}+,'*n, 'cap':lambda:r'(\p{L})'*n, 'neg':lambda:r'\P{L}'*n,
     'rep':lambda:r'\p{L}{%d}'%n, 'compound':lambda:'^abc|'+r'\p{L}'*n+'$', 'ascii':lambda:'[a-z]'*n,
     'distinct':lambda:''.join(r'[\p{L}%s]'%''.join(chr(0x2190+j) for j in range(12) if i>>j&1) for i in range(1,n+1)),
     'dot':lambda:'.'*n, 'lit':lambda:'é'*n, 'neghan':lambda:r'\p{Han}'*n,
    }[k]()
if __name__=='__main__': sys.stdout.write(fam(sys.argv[1],int(sys.argv[2])))
