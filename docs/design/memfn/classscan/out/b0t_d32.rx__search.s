_rx__search:
LFB9:
	cmp	x2, x1
	bhi	L2
	add	x4, x2, 31
	adrp	x6, _rx_mf1_sh@PAGE
	add	x6, x6, _rx_mf1_sh@PAGEOFF;
	cmp	x1, x4
	bls	L2
	.p2align 5,,15
L3:
	ldrb	w5, [x0, x4]
	sub	w4, w5, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x0, x2]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	add	x7, x0, x2
	ldrb	w4, [x7, 1]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 2]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 3]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 4]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 5]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 6]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 7]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 8]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 9]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 10]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 11]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 12]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 13]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 14]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 15]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 16]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 17]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 18]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 19]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 20]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 21]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 22]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 23]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 24]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 25]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 26]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 27]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 28]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 29]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	ldrb	w4, [x7, 30]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L5
	cmp	x1, x2
	beq	L2
	cbz	x3, L7
	add	x0, x2, 32
	stp	x2, x0, [x3]
L7:
	mov	w0, 1
	ret
	.p2align 2,,3
L5:
	ldrb	w4, [x6, w5, sxtw]
	add	x2, x2, x4
	add	x4, x2, 31
	cmp	x4, x1
	bcc	L3
L2:
	mov	w0, 0
	ret
LFE9:
