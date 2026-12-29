	.arch armv8.5-a
	.build_version macos,  27, 0
	.text
	.align	2
	.p2align 5,,15
_rx__search:
LFB6:
	cmp	x2, x1
	bhi	L2
	.p2align 5,,15
L3:
	cmp	x2, x1
	bcs	L4
L16:
	ldrb	w4, [x0, x2]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bls	L4
	add	x2, x2, 1
	cmp	x2, x1
	bcc	L16
	.p2align 5,,15
L4:
	add	x6, x2, 15
	cmp	x6, x1
	bcs	L2
	add	x5, x2, 1
	ldrb	w4, [x0, x5]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L6
	add	x7, x0, x2
	ldrb	w4, [x7, 2]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L6
	ldrb	w4, [x7, 3]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L6
	ldrb	w4, [x7, 4]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L6
	ldrb	w4, [x7, 5]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L6
	ldrb	w4, [x7, 6]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L6
	ldrb	w4, [x7, 7]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L6
	ldrb	w4, [x7, 8]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L6
	ldrb	w4, [x7, 9]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L6
	ldrb	w4, [x7, 10]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L6
	ldrb	w4, [x7, 11]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L6
	ldrb	w4, [x7, 12]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L6
	ldrb	w4, [x7, 13]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L6
	ldrb	w4, [x7, 14]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L6
	ldrb	w4, [x0, x6]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L6
	cmp	x2, x1
	beq	L2
	cbz	x3, L11
	add	x0, x2, 16
	stp	x2, x0, [x3]
L11:
	mov	w0, 1
	ret
	.p2align 2,,3
L6:
	mov	x2, x5
	b	L3
	.p2align 2,,3
L2:
	mov	w0, 0
	ret
LFE6:
	.align	2
	.p2align 5,,15
_rx__match:
LFB12:
	ldp	x3, x4, [x0, 8]
	cmp	x3, x4
	bhi	L29
L18:
	mov	x0, -1
	ret
	.p2align 2,,3
L29:
	ldr	x5, [x0]
	ldrb	w0, [x5, x4]
	sub	w0, w0, #48
	cmp	w0, 9
	bhi	L18
	add	x0, x4, 1
	mov	x2, 1
	cmp	x3, x0
	bhi	L21
	b	L18
	.p2align 2,,3
L23:
	add	x2, x2, 1
	add	x0, x0, 1
	cmp	x2, 16
	cset	w1, ne
	cmp	w1, 0
	ccmp	x3, x0, 0, ne
	bls	L30
L21:
	ldrb	w1, [x5, x0]
	sub	w1, w1, #48
	cmp	w1, 9
	bls	L23
	b	L18
	.p2align 2,,3
L30:
	cmp	w1, 0
	ccmn	x0, #1, 4, eq
	sub	x0, x0, x4
	beq	L18
	ret
LFE12:
	.align	2
	.p2align 5,,15
_rx__one_local:
LFB23:
	mov	x8, x0
	ldr	w0, [x0]
	mov	w1, 770
	movk	w1, 0x4954, lsl 16
	cmp	w0, w1
	bne	L46
L32:
	ldp	x1, x2, [x8, 24]
	cmp	x1, x2
	bcs	L47
	mov	x0, 771
	movk	x0, 0x4954, lsl 16
	str	x0, [x8]
L41:
	mov	w0, 0
	ret
	.p2align 2,,3
L47:
	stp	x29, x30, [sp, -32]!
LCFI0:
	mov	x29, sp
LCFI1:
	add	x3, x29, 16
	ldr	x0, [x8, 16]
	stp	xzr, xzr, [x29, 16]
	bl	_rx__search
	cmp	w0, 1
	bne	L37
	ldp	x1, x2, [x29, 16]
	cmp	x2, x1
	csinc	x1, x2, x1, gt
	str	x1, [x8, 32]
	ldp	x29, x30, [sp], 32
LCFI2:
	ret
	.p2align 2,,3
L37:
LCFI3:
	mov	x0, 771
	movk	x0, 0x4954, lsl 16
	str	x0, [x8]
	mov	w0, 0
	ldp	x29, x30, [sp], 32
LCFI4:
	ret
	.p2align 2,,3
L46:
	add	w2, w1, 1
	cmp	w0, w2
	beq	L41
	and	w0, w0, -241
	sub	w2, w2, #2
	cmp	w0, w2
	beq	L35
	mov	x0, -64765
	movk	x0, 0x4954, lsl 16
	movk	x0, 0xfff6, lsl 32
	str	x0, [x8]
	b	L41
	.p2align 2,,3
L35:
	str	w1, [x8]
	b	L32
LFE23:
	.align	2
	.p2align 5,,15
	.globl _rx_next_n
_rx_next_n:
LFB25:
	stp	x29, x30, [sp, -16]!
LCFI5:
	mov	x29, sp
LCFI6:
	mov	x9, x0
	mov	x11, x2
	cbz	x1, L70
	cbz	x2, L51
	ldr	w0, [x0]
	mov	w2, 770
	movk	w2, 0x4954, lsl 16
	cmp	w0, w2
	bne	L71
L54:
	ldr	x8, [x9, 32]
	mov	x3, x1
	mov	x10, 0
	ldp	x13, x12, [x9, 16]
L57:
	cmp	x12, x8
	bcs	L72
L59:
	mov	x0, 771
	movk	x0, 0x4954, lsl 16
	str	x0, [x9]
L58:
	str	x8, [x9, 32]
L48:
	mov	x0, x10
	ldp	x29, x30, [sp], 16
LCFI7:
	ret
	.p2align 2,,3
L72:
LCFI8:
	mov	x2, x8
	mov	x1, x12
	mov	x0, x13
	bl	_rx__search
	cmp	w0, 1
	bne	L59
	ldp	x8, x0, [x3], 16
	add	x10, x10, 1
	cmp	x0, x8
	csinc	x8, x0, x8, gt
	cmp	x11, x10
	bne	L57
	b	L58
	.p2align 2,,3
L70:
	mov	x10, 0
	cbz	x2, L51
	.p2align 5,,15
L50:
	mov	x0, x9
	bl	_rx__one_local
	cbz	w0, L48
	add	x10, x10, 1
	cmp	x11, x10
	bne	L50
L51:
	mov	x10, x11
	ldp	x29, x30, [sp], 16
LCFI9:
	mov	x0, x10
	ret
	.p2align 2,,3
L71:
LCFI10:
	add	w3, w2, 1
	cmp	w0, w3
	beq	L55
	and	w0, w0, -241
	sub	w3, w3, #2
	cmp	w0, w3
	beq	L56
	mov	x0, -64765
	movk	x0, 0x4954, lsl 16
	movk	x0, 0xfff6, lsl 32
	str	x0, [x9]
L55:
	mov	x10, 0
	b	L48
	.p2align 2,,3
L56:
	str	w2, [x9]
	b	L54
LFE25:
	.align	2
	.p2align 5,,15
	.globl _rx_next
_rx_next:
LFB26:
	cbz	x1, L88
	mov	x8, x0
	ldr	w0, [x0]
	mov	w2, 770
	movk	w2, 0x4954, lsl 16
	cmp	w0, w2
	bne	L89
L75:
	ldp	x0, x9, [x8, 24]
	cmp	x0, x9
	bcs	L90
	mov	x0, 771
	str	x9, [x8, 32]
	movk	x0, 0x4954, lsl 16
	str	x0, [x8]
L83:
	mov	w0, 0
	ret
	.p2align 2,,3
L90:
	stp	x29, x30, [sp, -16]!
LCFI11:
	mov	x3, x1
	mov	x29, sp
LCFI12:
	mov	x1, x0
	mov	x2, x9
	ldr	x0, [x8, 16]
	bl	_rx__search
	cmp	w0, 1
	bne	L79
	ldp	x1, x2, [x3]
	ldp	x29, x30, [sp], 16
LCFI13:
	cmp	x2, x1
	csinc	x1, x2, x1, gt
	str	x1, [x8, 32]
	ret
	.p2align 2,,3
L79:
LCFI14:
	mov	x0, 771
	str	x9, [x8, 32]
	movk	x0, 0x4954, lsl 16
	str	x0, [x8]
	mov	w0, 0
	ldp	x29, x30, [sp], 16
LCFI15:
	ret
	.p2align 2,,3
L88:
	b	_rx__one_local
	.p2align 2,,3
L89:
	add	w3, w2, 1
	cmp	w0, w3
	beq	L83
	and	w0, w0, -241
	sub	w3, w3, #2
	cmp	w0, w3
	beq	L77
	mov	x0, -64765
	movk	x0, 0x4954, lsl 16
	movk	x0, 0xfff6, lsl 32
	str	x0, [x8]
	b	L83
	.p2align 2,,3
L77:
	str	w2, [x8]
	b	L75
LFE26:
	.align	2
	.p2align 5,,15
	.globl _rx_search
_rx_search:
LFB7:
	b	_rx__search
LFE7:
	.align	2
	.p2align 5,,15
	.globl _rx_match
_rx_match:
LFB13:
	b	_rx__match
LFE13:
	.align	2
	.p2align 5,,15
	.globl _rx_match_caps
_rx_match_caps:
LFB15:
	stp	x29, x30, [sp, -16]!
LCFI16:
	mov	x29, sp
LCFI17:
	mov	x6, x1
	mov	x7, x0
	bl	_rx__match
	cmp	x0, 0
	ccmp	x6, 0, 4, ge
	beq	L93
	ldr	x1, [x7, 16]
	str	x1, [x6]
	ldr	x1, [x7, 16]
	add	x1, x1, x0
	str	x1, [x6, 8]
L93:
	ldp	x29, x30, [sp], 16
LCFI18:
	ret
LFE15:
	.align	2
	.p2align 5,,15
	.globl _rx_search_in
_rx_search_in:
LFB16:
	b	_rx__search
LFE16:
	.align	2
	.p2align 5,,15
	.globl _rx_match_in
_rx_match_in:
LFB17:
	b	_rx__match
LFE17:
	.align	2
	.p2align 5,,15
	.globl _rx_match_caps_in
_rx_match_caps_in:
LFB18:
	stp	x29, x30, [sp, -16]!
LCFI19:
	mov	x29, sp
LCFI20:
	mov	x6, x1
	mov	x7, x0
	bl	_rx__match
	cmp	x0, 0
	ccmp	x6, 0, 4, ge
	beq	L101
	ldr	x1, [x7, 16]
	str	x1, [x6]
	ldr	x1, [x7, 16]
	add	x1, x1, x0
	str	x1, [x6, 8]
L101:
	ldp	x29, x30, [sp], 16
LCFI21:
	ret
LFE18:
	.align	2
	.p2align 5,,15
	.globl _rx_next_pos
_rx_next_pos:
LFB27:
	add	x0, x2, 1
	ret
LFE27:
	.align	2
	.p2align 5,,15
	.globl _rx_valid_upto
_rx_valid_upto:
LFB28:
	mov	x0, x1
	ret
LFE28:
	.globl _rx_info
	.cstring
	.align	3
l.str.0:
	.ascii "\\d{16}\0"
	.align	3
l.str.1:
	.ascii "cover\0"
	.align	3
l.str.2:
	.ascii "none\0"
	.align	3
l.str.3:
	.ascii "unwrapped\0"
	.align	3
l.str.4:
	.ascii "rx\0"
	.align	3
l.str.5:
	.ascii "attempt-start\0"
	.align	3
l.str.6:
	.ascii "byte-rate=default:1822fb973b95a4da\0"
	.align	3
l.str.7:
	.ascii "\0"
	.const_data
	.align	3
_rx_info:
	.long	121
	.space 4
	.quad	0
	.long	0
	.long	1
	.long	0
	.long	0
	.long	1
	.space 4
	.quad	-1
	.quad	-1
	.quad	-1
	.quad	0
	.quad	0
	.quad	0
	.long	0
	.long	0
	.quad	l.str.0
	.quad	6
	.quad	0
	.quad	0
	.quad	l.str.1
	.quad	l.str.2
	.quad	l.str.3
	.quad	l.str.4
	.long	0
	.space 4
	.quad	l.str.5
	.quad	0
	.long	0
	.space 4
	.quad	l.str.6
	.quad	l.str.7
	.quad	_rx_next
	.quad	_rx_next_n
	.section __TEXT,__eh_frame,coalesced,no_toc+strip_static_syms+live_support
EH_frame1:
	.set L$set$0,LECIE1-LSCIE1
	.long L$set$0
LSCIE1:
	.long	0
	.byte	0x3
	.ascii "zR\0"
	.uleb128 0x1
	.sleb128 -8
	.uleb128 0x1e
	.uleb128 0x1
	.byte	0x10
	.byte	0xc
	.uleb128 0x1f
	.uleb128 0
	.align	3
LECIE1:
LSFDE1:
	.set L$set$1,LEFDE1-LASFDE1
	.long L$set$1
LASFDE1:
	.long	LASFDE1-EH_frame1
	.quad	LFB6-.
	.set L$set$2,LFE6-LFB6
	.quad L$set$2
	.uleb128 0
	.align	3
LEFDE1:
LSFDE3:
	.set L$set$3,LEFDE3-LASFDE3
	.long L$set$3
LASFDE3:
	.long	LASFDE3-EH_frame1
	.quad	LFB12-.
	.set L$set$4,LFE12-LFB12
	.quad L$set$4
	.uleb128 0
	.align	3
LEFDE3:
LSFDE5:
	.set L$set$5,LEFDE5-LASFDE5
	.long L$set$5
LASFDE5:
	.long	LASFDE5-EH_frame1
	.quad	LFB23-.
	.set L$set$6,LFE23-LFB23
	.quad L$set$6
	.uleb128 0
	.byte	0x4
	.set L$set$7,LCFI0-LFB23
	.long L$set$7
	.byte	0xe
	.uleb128 0x20
	.byte	0x9d
	.uleb128 0x4
	.byte	0x9e
	.uleb128 0x3
	.byte	0x4
	.set L$set$8,LCFI1-LCFI0
	.long L$set$8
	.byte	0xd
	.uleb128 0x1d
	.byte	0x4
	.set L$set$9,LCFI2-LCFI1
	.long L$set$9
	.byte	0xa
	.byte	0xde
	.byte	0xdd
	.byte	0xc
	.uleb128 0x1f
	.uleb128 0
	.byte	0x4
	.set L$set$10,LCFI3-LCFI2
	.long L$set$10
	.byte	0xb
	.byte	0x4
	.set L$set$11,LCFI4-LCFI3
	.long L$set$11
	.byte	0xde
	.byte	0xdd
	.byte	0xc
	.uleb128 0x1f
	.uleb128 0
	.align	3
LEFDE5:
LSFDE7:
	.set L$set$12,LEFDE7-LASFDE7
	.long L$set$12
LASFDE7:
	.long	LASFDE7-EH_frame1
	.quad	LFB25-.
	.set L$set$13,LFE25-LFB25
	.quad L$set$13
	.uleb128 0
	.byte	0x4
	.set L$set$14,LCFI5-LFB25
	.long L$set$14
	.byte	0xe
	.uleb128 0x10
	.byte	0x9d
	.uleb128 0x2
	.byte	0x9e
	.uleb128 0x1
	.byte	0x4
	.set L$set$15,LCFI6-LCFI5
	.long L$set$15
	.byte	0xd
	.uleb128 0x1d
	.byte	0x4
	.set L$set$16,LCFI7-LCFI6
	.long L$set$16
	.byte	0xa
	.byte	0xde
	.byte	0xdd
	.byte	0xc
	.uleb128 0x1f
	.uleb128 0
	.byte	0x4
	.set L$set$17,LCFI8-LCFI7
	.long L$set$17
	.byte	0xb
	.byte	0x4
	.set L$set$18,LCFI9-LCFI8
	.long L$set$18
	.byte	0xa
	.byte	0xde
	.byte	0xdd
	.byte	0xc
	.uleb128 0x1f
	.uleb128 0
	.byte	0x4
	.set L$set$19,LCFI10-LCFI9
	.long L$set$19
	.byte	0xb
	.align	3
LEFDE7:
LSFDE9:
	.set L$set$20,LEFDE9-LASFDE9
	.long L$set$20
LASFDE9:
	.long	LASFDE9-EH_frame1
	.quad	LFB26-.
	.set L$set$21,LFE26-LFB26
	.quad L$set$21
	.uleb128 0
	.byte	0x4
	.set L$set$22,LCFI11-LFB26
	.long L$set$22
	.byte	0xe
	.uleb128 0x10
	.byte	0x9d
	.uleb128 0x2
	.byte	0x9e
	.uleb128 0x1
	.byte	0x4
	.set L$set$23,LCFI12-LCFI11
	.long L$set$23
	.byte	0xd
	.uleb128 0x1d
	.byte	0x4
	.set L$set$24,LCFI13-LCFI12
	.long L$set$24
	.byte	0xa
	.byte	0xde
	.byte	0xdd
	.byte	0xc
	.uleb128 0x1f
	.uleb128 0
	.byte	0x4
	.set L$set$25,LCFI14-LCFI13
	.long L$set$25
	.byte	0xb
	.byte	0x4
	.set L$set$26,LCFI15-LCFI14
	.long L$set$26
	.byte	0xde
	.byte	0xdd
	.byte	0xc
	.uleb128 0x1f
	.uleb128 0
	.align	3
LEFDE9:
LSFDE11:
	.set L$set$27,LEFDE11-LASFDE11
	.long L$set$27
LASFDE11:
	.long	LASFDE11-EH_frame1
	.quad	LFB7-.
	.set L$set$28,LFE7-LFB7
	.quad L$set$28
	.uleb128 0
	.align	3
LEFDE11:
LSFDE13:
	.set L$set$29,LEFDE13-LASFDE13
	.long L$set$29
LASFDE13:
	.long	LASFDE13-EH_frame1
	.quad	LFB13-.
	.set L$set$30,LFE13-LFB13
	.quad L$set$30
	.uleb128 0
	.align	3
LEFDE13:
LSFDE15:
	.set L$set$31,LEFDE15-LASFDE15
	.long L$set$31
LASFDE15:
	.long	LASFDE15-EH_frame1
	.quad	LFB15-.
	.set L$set$32,LFE15-LFB15
	.quad L$set$32
	.uleb128 0
	.byte	0x4
	.set L$set$33,LCFI16-LFB15
	.long L$set$33
	.byte	0xe
	.uleb128 0x10
	.byte	0x9d
	.uleb128 0x2
	.byte	0x9e
	.uleb128 0x1
	.byte	0x4
	.set L$set$34,LCFI17-LCFI16
	.long L$set$34
	.byte	0xd
	.uleb128 0x1d
	.byte	0x4
	.set L$set$35,LCFI18-LCFI17
	.long L$set$35
	.byte	0xde
	.byte	0xdd
	.byte	0xc
	.uleb128 0x1f
	.uleb128 0
	.align	3
LEFDE15:
LSFDE17:
	.set L$set$36,LEFDE17-LASFDE17
	.long L$set$36
LASFDE17:
	.long	LASFDE17-EH_frame1
	.quad	LFB16-.
	.set L$set$37,LFE16-LFB16
	.quad L$set$37
	.uleb128 0
	.align	3
LEFDE17:
LSFDE19:
	.set L$set$38,LEFDE19-LASFDE19
	.long L$set$38
LASFDE19:
	.long	LASFDE19-EH_frame1
	.quad	LFB17-.
	.set L$set$39,LFE17-LFB17
	.quad L$set$39
	.uleb128 0
	.align	3
LEFDE19:
LSFDE21:
	.set L$set$40,LEFDE21-LASFDE21
	.long L$set$40
LASFDE21:
	.long	LASFDE21-EH_frame1
	.quad	LFB18-.
	.set L$set$41,LFE18-LFB18
	.quad L$set$41
	.uleb128 0
	.byte	0x4
	.set L$set$42,LCFI19-LFB18
	.long L$set$42
	.byte	0xe
	.uleb128 0x10
	.byte	0x9d
	.uleb128 0x2
	.byte	0x9e
	.uleb128 0x1
	.byte	0x4
	.set L$set$43,LCFI20-LCFI19
	.long L$set$43
	.byte	0xd
	.uleb128 0x1d
	.byte	0x4
	.set L$set$44,LCFI21-LCFI20
	.long L$set$44
	.byte	0xde
	.byte	0xdd
	.byte	0xc
	.uleb128 0x1f
	.uleb128 0
	.align	3
LEFDE21:
LSFDE23:
	.set L$set$45,LEFDE23-LASFDE23
	.long L$set$45
LASFDE23:
	.long	LASFDE23-EH_frame1
	.quad	LFB27-.
	.set L$set$46,LFE27-LFB27
	.quad L$set$46
	.uleb128 0
	.align	3
LEFDE23:
LSFDE25:
	.set L$set$47,LEFDE25-LASFDE25
	.long L$set$47
LASFDE25:
	.long	LASFDE25-EH_frame1
	.quad	LFB28-.
	.set L$set$48,LFE28-LFB28
	.quad L$set$48
	.uleb128 0
	.align	3
LEFDE25:
	.ident	"GCC: (Homebrew GCC 16.2.0) 16.2.0"
	.subsections_via_symbols
