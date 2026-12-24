# STATUS (written by the coordinator's jobs only)

## Identity and movers, 6,411 corpus patterns, features all; stdout, stderr and rc compared
deny-vs-BASE = SUBJECT with no-pair-price against BASE. byte-nolone adds --memfn=no-lone-byte to all three; byte-vmpf is --engine=vm -fprefilter.
```
files 372 unlistable 5 patterns 6411
byte: compile 5834 refuse 577 timeout 0 | deny-vs-BASE differ 0 | movers 16 (rc moved 0) 28s
byte-vm: compile 5834 refuse 577 timeout 0 | deny-vs-BASE differ 0 | movers 14 (rc moved 0) 16s
utf8: compile 5908 refuse 503 timeout 0 | deny-vs-BASE differ 0 | movers 0 (rc moved 0) 37s
utf8-vm: compile 5883 refuse 528 timeout 0 | deny-vs-BASE differ 0 | movers 0 (rc moved 0) 18s
byte-simd: compile 5834 refuse 577 timeout 0 | deny-vs-BASE differ 0 | movers 16 (rc moved 0) 27s
byte-weblog: compile 5834 refuse 577 timeout 0 | deny-vs-BASE differ 0 | movers 9 (rc moved 0) 26s
utf8-weblog: compile 5908 refuse 503 timeout 0 | deny-vs-BASE differ 0 | movers 9 (rc moved 0) 34s
utf8-weblog-vm: compile 5883 refuse 528 timeout 0 | deny-vs-BASE differ 0 | movers 8 (rc moved 0) 16s
byte-nolone: compile 5834 refuse 577 timeout 0 | deny-vs-BASE differ 0 | movers 16 (rc moved 0) 26s
byte-vmpf: compile 5061 refuse 1350 timeout 0 | deny-vs-BASE differ 0 | movers 10 (rc moved 0) 27s
byte-nocap: compile 5834 refuse 577 timeout 0 | deny-vs-BASE differ 0 | movers 17 (rc moved 0) 25s
SWEEP COMPLETE
```
byte movers:
```
(?:(?<=b)|(?<=x))cd
(?:ab\\b|ad\\b)
(?:cat|bat)(?<=[cb]at|a{1,3}t)s
(?:x(?<=ax)|y)cd
(?i)ab(?-i:c)
(a(?i)b)c
(a(b|c)(d|e))
(ab|ac){2,4}
(ab|ac){2,4}?
(ab|cd)e
(dog|cat|bird|fish)
a[\\18]b
ab|abc|ad
a{2,4}(?:bb|c)
e(?i:t)(\\d+)y
x[\\x{e0}-\\x{ff}]y
```
byte-vm movers:
```
(?:(?<=xw)a|(?<=yw)b)cd
(?:cat|bat)(?<=[cb]at|a{1,3}t)s
(?:x(?<=ax)|y)cd
(?<=foo)(?i)bar
(?i)ab(?-i:c)
(a(?i)b)c
(a(b|c)(d|e))
(ab|ac){2,4}
(ab|ac){2,4}?
(ab|cd)e
(dog|cat|bird|fish)
[0-9]*aa[bc]
a{2,4}(?:bb|c)
e(?i:t)(\\d+)y
```
utf8-weblog movers:
```
(?:ab\\b|ad\\b)
(?i)ab(?-i:c)
(?i)x/1234
([Zz]){2,4}y
(a(?i)b)c
(dog|cat|bird|fish)
a.*?(?i:select)
ab|abc|ad
a{3}(?i:cat)
```
byte-weblog movers:
```
(?:ab\\b|ad\\b)
(?i)ab(?-i:c)
(?i)x/1234
([Zz]){2,4}y
(a(?i)b)c
(dog|cat|bird|fish)
a.*?(?i:select)
ab|abc|ad
a{3}(?i:cat)
```
Anchor audit (m6read_check_sab_anchors.py): rc 0. Every sabotage row that names a changed function (27) applies and compiles.

## Plants: the new test script pair_price.py, and corpus artifacts moved against the unplanted SUBJECT
| plant | pair_price.py | corpus artifacts whose C differs |
|---|---|---|
| (none) | rc 0, 0 fail:  | byte 0, byte-vm 0, byte-switch 0, utf8-weblog 0 |
| S294 | rc 0, 0 fail:  | byte 77 (2 refused), byte-vm 77 (2 refused), byte-switch 77 (2 refused), utf8-weblog 182 (2 refused) |
| S329 | rc 0, 0 fail:  | byte 20, byte-vm 20, byte-switch 20, utf8-weblog 46 |
| S458 | rc 1, 1 fail: the run's scan position | byte 514, byte-vm 1387, byte-switch 508, utf8-weblog 584 |
| S461 | rc 0, 0 fail:  | byte 0, byte-vm 0, byte-switch 0, utf8-weblog 0 |
| S1095 | rc 0, 0 fail:  | byte 181, byte-vm 261, byte-switch 180, utf8-weblog 264 |
| S1097 | rc 1, 1 fail: the run's scan position | byte 514, byte-vm 1387, byte-switch 508, utf8-weblog 584 |
| S3006 | rc 0, 0 fail:  | byte 0, byte-vm 0, byte-switch 0, utf8-weblog 0 |
| S3009 | rc 0, 0 fail:  | byte 0, byte-vm 0, byte-switch 0, utf8-weblog 0 |
| S3042 | rc 1, 2 fail: the run's scan position | byte 532, byte-vm 188, byte-switch 538, utf8-weblog 562 |
| S3413 | rc 0, 0 fail:  | byte 40, byte-vm 107, byte-switch 39, utf8-weblog 43 |
| S4889 | rc 0, 0 fail:  | byte 0, byte-vm 0, byte-switch 0, utf8-weblog 0 |
| S5201 | rc 1, 3 fail: cost; pcrec's estimate; the run's scan position | byte 58 (57 refused), byte-vm 79 (78 refused), byte-switch 0, utf8-weblog 51 (51 refused) |
| S5202 | rc 1, 2 fail: the lead; the run's next position | byte 33 (33 refused), byte-vm 63 (63 refused), byte-switch 0, utf8-weblog 44 (44 refused) |
| S5203 | rc 1, 1 fail: the lead | byte 0, byte-vm 0, byte-switch 0, utf8-weblog 1 |
| S5204 | rc 1, 1 fail: the window's stop | byte 5, byte-vm 0, byte-switch 0, utf8-weblog 2 |
| S5205 | rc 1, 1 fail: pcrec's estimate | byte 2, byte-vm 2, byte-switch 0, utf8-weblog 1 |
| S5206 | rc 1, 1 fail: pcrec's estimate | byte 0, byte-vm 0, byte-switch 2, utf8-weblog 0 |
| S5207 | rc 1, 6 fail: cost; pcrec's estimate; the lead; the run's scan position; the window's stop | byte 0, byte-vm 0, byte-switch 15, utf8-weblog 0 |
| X9-price-three | rc 0, 0 fail:  | byte 3, byte-vm 2, byte-switch 0, utf8-weblog 3 |
| X10-both-price-three | rc 0, 0 fail:  | byte 3, byte-vm 2, byte-switch 0, utf8-weblog 3 |
| X4-run-choice-unpriced | rc 0, 0 fail:  | byte 1, byte-vm 1, byte-switch 0, utf8-weblog 1 |
| X2-run-options-unpriced | rc 1, 3 fail: cost; pcrec's estimate; the run's scan position | byte 10, byte-vm 13, byte-switch 0, utf8-weblog 5 |
| X3-reqbyte-pick-unpriced | rc 1, 1 fail: pcrec's estimate | byte 1, byte-vm 1, byte-switch 0, utf8-weblog 0 |
| X1-verifyno-member-unpriced | rc 0, 0 fail:  | byte 0, byte-vm 0, byte-switch 0, utf8-weblog 0 |
| X7-window-stop-stretch-only | rc 1, 1 fail: the window's stop | byte 5, byte-vm 0, byte-switch 0, utf8-weblog 2 |
| X6-only-two-member-sets-priced | rc 1, 1 fail: the window's stop | byte 1, byte-vm 0, byte-switch 0, utf8-weblog 0 |
| X5-three-or-more-counted-as-two | rc 0, 0 fail:  | byte 1, byte-vm 0, byte-switch 0, utf8-weblog 0 |
| X8-lead-compare-member-side-only | rc 1, 1 fail: the lead | byte 0, byte-vm 0, byte-switch 0, utf8-weblog 1 |
PLANT READING COMPLETE
test-memfn-g2 on subject: rc 0
test-cloud-population on subject: rc 0
test-memfn-finder on subject: rc 0
