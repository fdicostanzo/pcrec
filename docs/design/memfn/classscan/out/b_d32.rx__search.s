_rx__search:
LFB3903:
	cmp	x1, 31
	ccmp	x2, x1, 2, hi
	bls	L2
L4:
	mov	w0, 0
	ret
	.p2align 2,,3
L2:
	sub	x8, x1, #32
	cmp	x2, x8
	bhi	L4
	mov	x7, x2
	b	L11
	.p2align 2,,3
L19:
	add	x7, x7, 32
	mov	x2, x7
L6:
	cmp	x8, x7
	bcc	L4
L11:
	add	x4, x7, 31
	ldrb	w5, [x0, x4]
	sub	w5, w5, #48
	and	w5, w5, 255
	cmp	w5, 9
	bhi	L19
	cmp	x7, x2
	csel	x6, x7, x2, cs
	b	L8
	.p2align 2,,3
L20:
	sub	x5, x4, #1
	ldrb	w2, [x0, x5]
	sub	w2, w2, #48
	and	w2, w2, 255
	cmp	w2, 9
	bhi	L9
	mov	x4, x5
L8:
	cmp	x6, x4
	bcc	L20
	beq	L10
L9:
	add	x2, x7, 32
	mov	x7, x4
	b	L6
L10:
	cmp	x1, x7
	beq	L4
	cbz	x3, L12
	add	x0, x7, 32
	stp	x7, x0, [x3]
L12:
	mov	w0, 1
	ret
LFE3903:
