_rx__search:
LFB3903:
	cmp	x2, x1
	bhi	L17
	cmp	x1, 31
	bls	L17
	adrp	x4, lC0@PAGE
	sub	x10, x1, #32
	movi	v27.4s, 0
	ldr	q26, [x4, #lC0@PAGEOFF]
	cmp	x2, x10
	bhi	L17
	movi	v28.16b, 0x7
	mov	x6, x2
	adrp	x8, lC1@PAGE
L23:
	add	x9, x6, 32
	cmp	x2, x6
	csel	x5, x2, x6, cs
	mov	x4, x9
	add	x7, x6, 16
	b	L21
	.p2align 2,,3
L25:
	sub	x2, x4, #16
	cmp	x7, x4
	csel	x4, x2, x6, ls
	ldr	q29, [x8, #lC1@PAGEOFF]
	ldr	q30, [x0, x4]
	ushr	v31.16b, v30.16b, 3
	and	v30.16b, v30.16b, v28.16b
	tbl	v31.16b, {v26.16b - v27.16b}, v31.16b
	tbl	v30.16b, {v29.16b}, v30.16b
	cmtst	v31.16b, v31.16b, v30.16b
	not	v31.16b, v31.16b
	shrn	v31.8b, v31.8h, 4
	umov	x2, v31.d[0]
	cbnz	x2, L31
L21:
	cmp	x5, x4
	bcc	L25
	cmp	x1, x6
	beq	L17
	cbz	x3, L27
	stp	x6, x9, [x3]
L27:
	mov	w0, 1
	ret
	.p2align 2,,3
L17:
	mov	w0, 0
	ret
	.p2align 2,,3
L31:
	clz	x2, x2
	mov	w6, 63
	sub	w6, w6, w2
	add	x4, x4, 1
	lsr	w6, w6, 2
	add	x6, x6, x4
	cmp	x10, x6
	bcc	L17
	mov	x2, x9
	b	L23
LFE3903:
