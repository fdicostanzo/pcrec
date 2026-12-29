	.arch armv8.5-a
	.build_version macos,  27, 0
	.text
	.align	2
	.p2align 5,,15
_rx__search:
LFB6:
	cmp	x2, x1
	bhi	L2
	mov	x10, -128
	add	x9, x0, 1
	movk	x10, 0xffa1, lsl 32
	sub	x8, x0, #1
	.p2align 5,,15
L3:
	add	x4, x2, 1
	cmp	x2, x1
	bcs	L4
	ldrb	w5, [x8, x4]
	sub	w5, w5, #65
	and	w5, w5, 255
	cmp	w5, 25
	bhi	L5
L4:
	cmp	x1, x4
	bls	L2
	ldrb	w5, [x0, x4]
	sub	w5, w5, #65
	and	w5, w5, 255
	cmp	w5, 25
	bhi	L5
	add	x7, x2, 2
	cmp	x1, x7
	bls	L12
	ldrb	w6, [x9, x4]
	sub	w5, w6, #58
	and	w5, w5, 255
	cmp	w5, 38
	bhi	L8
	asr	x5, x10, x5
	tbz	x5, 0, L12
	.p2align 5,,15
L5:
	mov	x2, x4
	b	L3
	.p2align 2,,3
L8:
	sub	w6, w6, #48
	and	w6, w6, 255
	cmp	w6, 74
	bls	L5
L12:
	cmp	x2, x1
	cset	w0, eq
	cbnz	w0, L2
	cbz	x3, L9
	stp	x2, x7, [x3]
L9:
	mov	w0, 1
	ret
	.p2align 2,,3
L2:
	mov	w0, 0
	ret
LFE6:
	.align	2
	.p2align 5,,15
_rx__match:
LFB12:
	ldp	x7, x10, [x0, 8]
	cmp	x7, x10
	bcc	L24
	adrp	x6, _rx_anchored_byte_class.2@PAGE
	adrp	x5, _rx_anchored_is_accepting_by_class.1@PAGE
	ldr	x9, [x0]
	adrp	x4, _rx_anchored_next_state.0@PAGE
	mov	x2, x10
	mov	w3, 0
	add	x6, x6, _rx_anchored_byte_class.2@PAGEOFF;
	add	x5, x5, _rx_anchored_is_accepting_by_class.1@PAGEOFF;
	add	x4, x4, _rx_anchored_next_state.0@PAGEOFF;
	mov	w8, 65535
	mov	x0, -1
	b	L23
	.p2align 2,,3
L20:
	ldrb	w1, [x9, x2]
	ldrb	w1, [x6, w1, sxtw]
	add	w1, w1, w3
	ldrb	w3, [x5, w1, uxtw]
	ubfiz	x1, x1, 1, 17
	cmp	w3, 0
	ldrh	w3, [x4, x1]
	csel	x0, x0, x2, eq
	add	x2, x2, 1
	cmp	w3, w8
	beq	L21
L23:
	cmp	x2, x7
	bne	L20
	adrp	x1, _rx_anchored_is_accepting.3@PAGE
	add	x1, x1, _rx_anchored_is_accepting.3@PAGEOFF;
	ldrb	w1, [x1, w3, uxtw]
	cmp	w1, 0
	csel	x0, x0, x2, eq
L21:
	cmn	x0, #1
	beq	L24
	sub	x0, x0, x10
	ret
L24:
	mov	x0, -1
	ret
LFE12:
	.align	2
	.p2align 5,,15
_rx__one_local:
LFB23:
	mov	x11, x0
	ldr	w0, [x0]
	mov	w1, 770
	movk	w1, 0x4954, lsl 16
	cmp	w0, w1
	bne	L46
L32:
	ldp	x1, x2, [x11, 24]
	cmp	x1, x2
	bcs	L47
	mov	x0, 771
	movk	x0, 0x4954, lsl 16
	str	x0, [x11]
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
	ldr	x0, [x11, 16]
	stp	xzr, xzr, [x29, 16]
	bl	_rx__search
	cmp	w0, 1
	bne	L37
	ldp	x1, x2, [x29, 16]
	cmp	x2, x1
	csinc	x1, x2, x1, gt
	str	x1, [x11, 32]
	ldp	x29, x30, [sp], 32
LCFI2:
	ret
	.p2align 2,,3
L37:
LCFI3:
	mov	x0, 771
	movk	x0, 0x4954, lsl 16
	str	x0, [x11]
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
	str	x0, [x11]
	b	L41
	.p2align 2,,3
L35:
	str	w1, [x11]
	b	L32
LFE23:
	.align	2
	.p2align 5,,15
	.globl _rx_next_n
_rx_next_n:
LFB25:
	stp	x29, x30, [sp, -32]!
LCFI5:
	mov	x29, sp
LCFI6:
	mov	x12, x0
	mov	x14, x2
	cbz	x1, L70
	cbz	x2, L51
	ldr	w0, [x0]
	mov	w2, 770
	movk	w2, 0x4954, lsl 16
	cmp	w0, w2
	bne	L71
L54:
	ldr	x11, [x12, 32]
	mov	x3, x1
	mov	x13, 0
	ldp	x4, x15, [x12, 16]
L57:
	cmp	x15, x11
	bcs	L72
L59:
	mov	x0, 771
	movk	x0, 0x4954, lsl 16
	str	x0, [x12]
L58:
	str	x11, [x12, 32]
L48:
	mov	x0, x13
	ldp	x29, x30, [sp], 32
LCFI7:
	ret
	.p2align 2,,3
L72:
LCFI8:
	mov	x2, x11
	mov	x1, x15
	str	x4, [x29, 24]
	mov	x0, x4
	bl	_rx__search
	cmp	w0, 1
	bne	L59
	ldp	x11, x0, [x3], 16
	add	x13, x13, 1
	ldr	x4, [x29, 24]
	cmp	x0, x11
	csinc	x11, x0, x11, gt
	cmp	x14, x13
	bne	L57
	b	L58
	.p2align 2,,3
L70:
	mov	x13, 0
	cbz	x2, L51
	.p2align 5,,15
L50:
	mov	x0, x12
	bl	_rx__one_local
	cbz	w0, L48
	add	x13, x13, 1
	cmp	x14, x13
	bne	L50
L51:
	mov	x13, x14
	ldp	x29, x30, [sp], 32
LCFI9:
	mov	x0, x13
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
	str	x0, [x12]
L55:
	mov	x13, 0
	b	L48
	.p2align 2,,3
L56:
	str	w2, [x12]
	b	L54
LFE25:
	.align	2
	.p2align 5,,15
	.globl _rx_next
_rx_next:
LFB26:
	cbz	x1, L88
	mov	x11, x0
	ldr	w0, [x0]
	mov	w2, 770
	movk	w2, 0x4954, lsl 16
	cmp	w0, w2
	bne	L89
L75:
	ldp	x0, x12, [x11, 24]
	cmp	x0, x12
	bcs	L90
	mov	x0, 771
	str	x12, [x11, 32]
	movk	x0, 0x4954, lsl 16
	str	x0, [x11]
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
	mov	x2, x12
	ldr	x0, [x11, 16]
	bl	_rx__search
	cmp	w0, 1
	bne	L79
	ldp	x1, x2, [x3]
	ldp	x29, x30, [sp], 16
LCFI13:
	cmp	x2, x1
	csinc	x1, x2, x1, gt
	str	x1, [x11, 32]
	ret
	.p2align 2,,3
L79:
LCFI14:
	mov	x0, 771
	str	x12, [x11, 32]
	movk	x0, 0x4954, lsl 16
	str	x0, [x11]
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
	str	x0, [x11]
	b	L83
	.p2align 2,,3
L77:
	str	w2, [x11]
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
	mov	x11, x1
	mov	x12, x0
	bl	_rx__match
	cmp	x0, 0
	ccmp	x11, 0, 4, ge
	beq	L93
	ldr	x1, [x12, 16]
	str	x1, [x11]
	ldr	x1, [x12, 16]
	add	x1, x1, x0
	str	x1, [x11, 8]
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
	mov	x11, x1
	mov	x12, x0
	bl	_rx__match
	cmp	x0, 0
	ccmp	x11, 0, 4, ge
	beq	L101
	ldr	x1, [x12, 16]
	str	x1, [x11]
	ldr	x1, [x12, 16]
	add	x1, x1, x0
	str	x1, [x11, 8]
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
	.const
	.align	1
_rx_anchored_next_state.0:
	.short	-1
	.short	-1
	.short	3
	.short	-1
	.short	-1
	.short	6
	.short	-1
	.short	-1
	.short	-1
	.align	3
_rx_anchored_is_accepting_by_class.1:
	.ascii "\0\0\0\0\0\0\1\0\0"
_rx_anchored_byte_class.2:
	.ascii "\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\1\1\1\1\1\1\1\1\1\1\0\0\0\0\0\0\0\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\0\0\0\0\1\0\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0"
	.align	3
_rx_anchored_is_accepting.3:
	.ascii "\0\0\0\0\0\0\1\1\1"
	.globl _rx_info
	.cstring
	.align	3
l.str.0:
	.ascii "([[:upper:]]{2})\\b\0"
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
	.quad	4
	.long	0
	.long	1
	.long	1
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
	.quad	18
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
	.uleb128 0x20
	.byte	0x9d
	.uleb128 0x4
	.byte	0x9e
	.uleb128 0x3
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
