"""the patterns, all from tests/**/*.rxt or the bench's lists (survey.py), byte mode, no assertion, 2 to 64 forward states"""
PATS=[l.split(' ',1) for l in r'''
lower [a-z]+
nondig [^0-9]+
dig8 \d{1,8}
sp2 \s{0,2}\S
eqword [a-z]*=
eqline [^\n]*=
wdig [a-z]{4}\d+
abcd (?:[ab]{0,2}c)+d
dot864 .{8,64}
hex0x 0x[0-9a-fA-F]+
quoted (?U)".+"
mail \S+@\S+
xy x.*y
mail5 [a-z]{2,5}@x
pairs [ab]p|[bc]x|[ab]xy
colour colou?r
catsat cat\s+sat
abatc a.*b@c
aws AKIA|AGPA|AIDA|AROA
kw4 cat|dog|bird|catfish
quad3 (?:\d{1,3}\.){3}\d{1,3}
kw2 needle|haystack
kw5 frank|fred|brad|bobby|janet
union (?i)union.*?select.*?from
runs5 [a-c]{2,4}[0-9]{2,4}[A-C]{2,4}[j-l]{2,4}[x-z]{2,4}
quad (?:(?:25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9]?[0-9])\.){3}(?:25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9]?[0-9])
uuid [A-Fa-f0-9]{8}-(?:[A-Fa-f0-9]{4}-){3}[A-Fa-f0-9]{12}
foobar foo(?:username|password|passphrase)bar
isots \d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:[.,]\d{1,6})?(?:Z|[+-]\d{2}:?\d{2})?
kw8 (?:yoslwssiyybw|dybf|oodo|omykisp|idox|oemrbp|xzxj|qnhl)
ipv6 (?:(?:[0-9a-f]{1,4}:){4,7}[0-9a-f]{1,4}|(?:[0-9a-f]{1,4}:){1,7}:[0-9a-f]{0,4})
hexgz [0-9a-f]{20}[g-z]{20}
alt8 (?:ab|cd|aqr|cst){8}z
sleep (?i:sleep\s*?\(.*?\)|benchmark\s*?\(.*?\,.*?\))
'''.strip('\n').split('\n')]
