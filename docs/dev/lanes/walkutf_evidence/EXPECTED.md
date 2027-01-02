# walkutf: what I expect, written before any measurement (2027-01-01 18:58)

1. Without rates the share of the bytes says nothing about a text: 245 of 256 byte VALUES go back to the start of `^.*(..)`, which is no claim
   that 245 of 256 bytes of a text do. So the share test should be passed over there, and the number of ways decide alone.
2. Lists have five ways on or more in nearly all states (0.9 and up) under utf8 too. I expect a gap above 0.5 but a narrower one than with rates:
   properties (`\p{L}`) have lead bytes with many ways, and continuation bytes with fewer.
3. A flat table of rates is no more a claim than none. Both have to take the same branch, so the question is one of the findings, with one NONE answer.
4. The newline: without rates and with flat ones the row wants no way on. A flat table is made by hand only, so nothing shipped moves by that.
5. No artifact with the shipped rates moves.
6. Range under utf8 comes back to at least main's; gcc time to about main's.
