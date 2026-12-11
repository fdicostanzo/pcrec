_rx__search:
LFB3903:
	cmp	x2, x1
	bhi	L17
	cmp	x1, 31
	bls	L17
	movi	v31.4s, 0
	sub	x9, x1, #32
	adrp	x1, lC0@PAGE
	ldr	q30, [x1, #lC0@PAGEOFF]
	cmp	x2, x9
	bhi	L17
	adrp	x7, lC1@PAGE
	sub	x8, x0, #16
	movi	v28.16b, 0x7
	ldr	q29, [x7, #lC1@PAGEOFF]
	b	L34
	.p2align 2,,3
L42:
	add	x2, x2, 17
	cmp	x9, x2
	bcc	L17
L34:
	add	x4, x2, 16
	ldr	q2, [x0, x4]
	ushr	v3.16b, v2.16b, 3
	and	v2.16b, v2.16b, v28.16b
	tbl	v3.16b, {v30.16b - v31.16b}, v3.16b
	tbl	v2.16b, {v29.16b}, v2.16b
	cmtst	v2.16b, v3.16b, v2.16b
	uminv	b2, v2.16b
	umov	w1, v2.b[0]
	cmp	w1, 255
	bne	L42
	ldr	q0, [x0, x2]
	ushr	v1.16b, v0.16b, 3
	and	v0.16b, v0.16b, v28.16b
	tbl	v1.16b, {v30.16b - v31.16b}, v1.16b
	tbl	v0.16b, {v29.16b}, v0.16b
	cmtst	v0.16b, v1.16b, v0.16b
	uminv	b0, v0.16b
	umov	w1, v0.b[0]
	cmp	w1, 255
	csel	x4, x4, x2, ne
	b	L25
	.p2align 2,,3
L43:
	sub	x5, x4, #1
	ldrb	w1, [x0, x5]
	sub	w1, w1, #48
	and	w1, w1, 255
	cmp	w1, 9
	bhi	L24
	mov	x4, x5
L25:
	cmp	x4, x2
	bhi	L43
L24:
	cmp	x9, x4
	bcc	L17
	add	x5, x4, 32
	add	x2, x2, 32
	b	L30
	.p2align 2,,3
L27:
	ldr	q27, [x8, x2]
	ldr	q25, [x7, #lC1@PAGEOFF]
	ushr	v26.16b, v27.16b, 3
	and	v27.16b, v27.16b, v28.16b
	tbl	v26.16b, {v30.16b - v31.16b}, v26.16b
	tbl	v27.16b, {v25.16b}, v27.16b
	cmtst	v27.16b, v26.16b, v27.16b
	uminv	b27, v27.16b
	umov	w6, v27.b[0]
	cmp	w6, 255
	bne	L31
L30:
	mov	x1, x2
	add	x2, x2, 16
	cmp	x5, x2
	bcs	L27
L31:
	cmp	x5, x1
	bhi	L28
	b	L29
	.p2align 2,,3
L33:
	add	x1, x1, 1
	cmp	x5, x1
	beq	L32
L28:
	ldrb	w2, [x0, x1]
	sub	w2, w2, #48
	and	w2, w2, 255
	cmp	w2, 9
	bls	L33
L29:
	cmp	x5, x1
	beq	L32
	add	x2, x1, 1
	cmp	x9, x2
	bcs	L34
L17:
	mov	w0, 0
	ret
	.p2align 2,,3
L32:
	cbz	x3, L36
	stp	x4, x5, [x3]
L36:
	mov	w0, 1
	ret
LFE3903:
