	.arch armv8.5-a
	.build_version macos,  27, 0
	.text
	.align	2
	.p2align 5,,15
_rx__search:
LFB8:
	cmp	x2, x1
	bhi	L2
	mov	x6, -128
	movk	x6, 0xffa1, lsl 32
	cmp	x2, x1
	bcc	L3
	b	L2
	.p2align 2,,3
L4:
	add	x2, x2, 1
	cmp	x1, x2
	beq	L2
L3:
	ldrb	w4, [x0, x2]
	sub	w4, w4, #48
	and	w4, w4, 255
	cmp	w4, 9
	bhi	L4
	cbz	x2, L5
	add	x4, x0, x2
	ldrb	w5, [x4, -1]
	sub	w4, w5, #58
	and	w4, w4, 255
	cmp	w4, 38
	bhi	L6
	asr	x4, x6, x4
	tbz	x4, 0, L11
L7:
	add	x2, x2, 1
	cmp	x2, x1
	bcc	L3
L2:
	mov	w0, 0
	ret
	.p2align 2,,3
L6:
	sub	w5, w5, #48
	and	w5, w5, 255
	cmp	w5, 74
	bls	L7
L11:
	cmp	x1, x2
	beq	L2
L5:
	cbz	x3, L10
	add	x0, x2, 1
	stp	x2, x0, [x3]
L10:
	mov	w0, 1
	ret
LFE8:
	.align	2
	.p2align 5,,15
_rx__match:
LFB14:
	ldp	x7, x4, [x0, 8]
	cmp	x7, x4
	bcc	L21
	ldr	x8, [x0]
	cbnz	x4, L42
L22:
	mov	x1, x4
	mov	w2, 0
	mov	w3, 0
	mov	x5, -1
L24:
	adrp	x6, _rx_anchored_byte_class.3@PAGE
	adrp	x0, _rx_anchored_next_state.0@PAGE
	add	x6, x6, _rx_anchored_byte_class.3@PAGEOFF;
	sub	x9, x8, #1
	add	x0, x0, _rx_anchored_next_state.0@PAGEOFF;
L28:
	cmp	w2, 0
	csel	x5, x5, x1, eq
	cmp	x1, x7
	bcs	L26
	add	x1, x1, 1
	ldrb	w2, [x9, x1]
	ldrb	w2, [x6, w2, sxtw]
	add	w2, w2, w3
	ubfiz	x2, x2, 1, 17
	ldrh	w3, [x0, x2]
	cmp	w3, 7
	bls	L43
	mov	w0, 65535
	cmp	w3, w0
	beq	L26
	cmp	w3, 8
	cset	w0, eq
L23:
	cmp	w0, 0
	ccmp	x1, x7, 2, ne
	bcc	L29
	adrp	x0, _rx_anchored_is_accepting.1@PAGE
	add	x0, x0, _rx_anchored_is_accepting.1@PAGEOFF;
	ldrb	w2, [x0, w3, uxtw]
	b	L24
	.p2align 2,,3
L26:
	sub	x0, x5, x4
	cmn	x5, #1
	beq	L21
	ret
	.p2align 2,,3
L42:
	add	x0, x8, x4
	ldrb	w1, [x0, -1]
	adrp	x0, _rx_anchored_byte_class.3@PAGE
	add	x0, x0, _rx_anchored_byte_class.3@PAGEOFF;
	ldrb	w1, [x0, w1, sxtw]
	adrp	x0, _rx_anchored_seed_state.2@PAGE
	add	x0, x0, _rx_anchored_seed_state.2@PAGEOFF;
	ldrh	w3, [x0, w1, sxtw 1]
	cmp	w3, 8
	bne	L22
	mov	x1, x4
	mov	w0, 1
	mov	x5, -1
	b	L23
	.p2align 2,,3
L44:
	add	x1, x1, 1
	cmp	x7, x1
	bls	L37
L29:
	ldrb	w0, [x8, x1]
	sub	w0, w0, #97
	cmp	w0, 25
	bls	L44
L37:
	mov	w2, 0
	mov	w3, 8
	b	L24
	.p2align 2,,3
L43:
	adrp	x2, _rx_anchored_is_accepting.1@PAGE
	add	x2, x2, _rx_anchored_is_accepting.1@PAGEOFF;
	ldrb	w2, [x2, w3, uxtw]
	b	L28
L21:
	mov	x0, -1
	ret
LFE14:
	.align	2
	.p2align 5,,15
_rx__one_local:
LFB25:
	mov	x7, x0
	ldr	w0, [x0]
	mov	w1, 770
	movk	w1, 0x4954, lsl 16
	cmp	w0, w1
	bne	L60
L46:
	ldp	x1, x2, [x7, 24]
	cmp	x1, x2
	bcs	L61
	mov	x0, 771
	movk	x0, 0x4954, lsl 16
	str	x0, [x7]
L55:
	mov	w0, 0
	ret
	.p2align 2,,3
L61:
	stp	x29, x30, [sp, -32]!
LCFI0:
	mov	x29, sp
LCFI1:
	add	x3, x29, 16
	ldr	x0, [x7, 16]
	stp	xzr, xzr, [x29, 16]
	bl	_rx__search
	cmp	w0, 1
	bne	L51
	ldp	x1, x2, [x29, 16]
	cmp	x2, x1
	csinc	x1, x2, x1, gt
	str	x1, [x7, 32]
	ldp	x29, x30, [sp], 32
LCFI2:
	ret
	.p2align 2,,3
L51:
LCFI3:
	mov	x0, 771
	movk	x0, 0x4954, lsl 16
	str	x0, [x7]
	mov	w0, 0
	ldp	x29, x30, [sp], 32
LCFI4:
	ret
	.p2align 2,,3
L60:
	add	w2, w1, 1
	cmp	w0, w2
	beq	L55
	and	w0, w0, -241
	sub	w2, w2, #2
	cmp	w0, w2
	beq	L49
	mov	x0, -64765
	movk	x0, 0x4954, lsl 16
	movk	x0, 0xfff6, lsl 32
	str	x0, [x7]
	b	L55
	.p2align 2,,3
L49:
	str	w1, [x7]
	b	L46
LFE25:
	.align	2
	.p2align 5,,15
	.globl _rx_next_n
_rx_next_n:
LFB27:
	stp	x29, x30, [sp, -16]!
LCFI5:
	mov	x29, sp
LCFI6:
	mov	x8, x0
	mov	x10, x2
	cbz	x1, L84
	cbz	x2, L65
	ldr	w0, [x0]
	mov	w2, 770
	movk	w2, 0x4954, lsl 16
	cmp	w0, w2
	bne	L85
L68:
	ldr	x7, [x8, 32]
	mov	x3, x1
	mov	x9, 0
	ldp	x12, x11, [x8, 16]
L71:
	cmp	x11, x7
	bcs	L86
L73:
	mov	x0, 771
	movk	x0, 0x4954, lsl 16
	str	x0, [x8]
L72:
	str	x7, [x8, 32]
L62:
	mov	x0, x9
	ldp	x29, x30, [sp], 16
LCFI7:
	ret
	.p2align 2,,3
L86:
LCFI8:
	mov	x2, x7
	mov	x1, x11
	mov	x0, x12
	bl	_rx__search
	cmp	w0, 1
	bne	L73
	ldp	x7, x0, [x3], 16
	add	x9, x9, 1
	cmp	x0, x7
	csinc	x7, x0, x7, gt
	cmp	x10, x9
	bne	L71
	b	L72
	.p2align 2,,3
L84:
	mov	x9, 0
	cbz	x2, L65
	.p2align 5,,15
L64:
	mov	x0, x8
	bl	_rx__one_local
	cbz	w0, L62
	add	x9, x9, 1
	cmp	x10, x9
	bne	L64
L65:
	mov	x9, x10
	ldp	x29, x30, [sp], 16
LCFI9:
	mov	x0, x9
	ret
	.p2align 2,,3
L85:
LCFI10:
	add	w3, w2, 1
	cmp	w0, w3
	beq	L69
	and	w0, w0, -241
	sub	w3, w3, #2
	cmp	w0, w3
	beq	L70
	mov	x0, -64765
	movk	x0, 0x4954, lsl 16
	movk	x0, 0xfff6, lsl 32
	str	x0, [x8]
L69:
	mov	x9, 0
	b	L62
	.p2align 2,,3
L70:
	str	w2, [x8]
	b	L68
LFE27:
	.align	2
	.p2align 5,,15
	.globl _rx_next
_rx_next:
LFB28:
	cbz	x1, L102
	mov	x7, x0
	ldr	w0, [x0]
	mov	w2, 770
	movk	w2, 0x4954, lsl 16
	cmp	w0, w2
	bne	L103
L89:
	ldp	x0, x8, [x7, 24]
	cmp	x0, x8
	bcs	L104
	mov	x0, 771
	str	x8, [x7, 32]
	movk	x0, 0x4954, lsl 16
	str	x0, [x7]
L97:
	mov	w0, 0
	ret
	.p2align 2,,3
L104:
	stp	x29, x30, [sp, -16]!
LCFI11:
	mov	x3, x1
	mov	x29, sp
LCFI12:
	mov	x1, x0
	mov	x2, x8
	ldr	x0, [x7, 16]
	bl	_rx__search
	cmp	w0, 1
	bne	L93
	ldp	x1, x2, [x3]
	ldp	x29, x30, [sp], 16
LCFI13:
	cmp	x2, x1
	csinc	x1, x2, x1, gt
	str	x1, [x7, 32]
	ret
	.p2align 2,,3
L93:
LCFI14:
	mov	x0, 771
	str	x8, [x7, 32]
	movk	x0, 0x4954, lsl 16
	str	x0, [x7]
	mov	w0, 0
	ldp	x29, x30, [sp], 16
LCFI15:
	ret
	.p2align 2,,3
L102:
	b	_rx__one_local
	.p2align 2,,3
L103:
	add	w3, w2, 1
	cmp	w0, w3
	beq	L97
	and	w0, w0, -241
	sub	w3, w3, #2
	cmp	w0, w3
	beq	L91
	mov	x0, -64765
	movk	x0, 0x4954, lsl 16
	movk	x0, 0xfff6, lsl 32
	str	x0, [x7]
	b	L97
	.p2align 2,,3
L91:
	str	w2, [x7]
	b	L89
LFE28:
	.align	2
	.p2align 5,,15
	.globl _rx_search
_rx_search:
LFB9:
	b	_rx__search
LFE9:
	.align	2
	.p2align 5,,15
	.globl _rx_match
_rx_match:
LFB15:
	b	_rx__match
LFE15:
	.align	2
	.p2align 5,,15
	.globl _rx_match_caps
_rx_match_caps:
LFB17:
	stp	x29, x30, [sp, -16]!
LCFI16:
	mov	x29, sp
LCFI17:
	mov	x10, x1
	mov	x11, x0
	bl	_rx__match
	cmp	x0, 0
	ccmp	x10, 0, 4, ge
	beq	L107
	ldr	x1, [x11, 16]
	str	x1, [x10]
	ldr	x1, [x11, 16]
	add	x1, x1, x0
	str	x1, [x10, 8]
L107:
	ldp	x29, x30, [sp], 16
LCFI18:
	ret
LFE17:
	.align	2
	.p2align 5,,15
	.globl _rx_search_in
_rx_search_in:
LFB18:
	b	_rx__search
LFE18:
	.align	2
	.p2align 5,,15
	.globl _rx_match_in
_rx_match_in:
LFB19:
	b	_rx__match
LFE19:
	.align	2
	.p2align 5,,15
	.globl _rx_match_caps_in
_rx_match_caps_in:
LFB20:
	stp	x29, x30, [sp, -16]!
LCFI19:
	mov	x29, sp
LCFI20:
	mov	x10, x1
	mov	x11, x0
	bl	_rx__match
	cmp	x0, 0
	ccmp	x10, 0, 4, ge
	beq	L115
	ldr	x1, [x11, 16]
	str	x1, [x10]
	ldr	x1, [x11, 16]
	add	x1, x1, x0
	str	x1, [x10, 8]
L115:
	ldp	x29, x30, [sp], 16
LCFI21:
	ret
LFE20:
	.align	2
	.p2align 5,,15
	.globl _rx_next_pos
_rx_next_pos:
LFB29:
	add	x0, x2, 1
	ret
LFE29:
	.align	2
	.p2align 5,,15
	.globl _rx_valid_upto
_rx_valid_upto:
LFB30:
	mov	x0, x1
	ret
LFE30:
	.const
	.align	1
_rx_anchored_next_state.0:
	.short	-1
	.short	4
	.short	-1
	.short	8
	.short	-1
	.short	-1
	.short	-1
	.short	-1
	.short	-1
	.short	-1
	.short	-1
	.short	8
	.align	3
_rx_anchored_is_accepting.1:
	.ascii "\0\0\0\0\1\1\1\1\0\0\0\0"
	.align	1
_rx_anchored_seed_state.2:
	.short	0
	.short	8
	.short	8
	.short	8
_rx_anchored_byte_class.3:
	.ascii "\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\1\1\1\1\1\1\1\1\1\1\0\0\0\0\0\0\0\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\2\0\0\0\0\2\0\3\3\3\3\3\3\3\3\3\3\3\3\3\3\3\3\3\3\3\3\3\3\3\3\3\3\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0"
	.globl _rx_info
	.cstring
	.align	3
l.str.0:
	.ascii "[a-z]*\\b[0-9]\0"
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
	.quad	13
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
	.quad	LFB8-.
	.set L$set$2,LFE8-LFB8
	.quad L$set$2
	.uleb128 0
	.align	3
LEFDE1:
LSFDE3:
	.set L$set$3,LEFDE3-LASFDE3
	.long L$set$3
LASFDE3:
	.long	LASFDE3-EH_frame1
	.quad	LFB14-.
	.set L$set$4,LFE14-LFB14
	.quad L$set$4
	.uleb128 0
	.align	3
LEFDE3:
LSFDE5:
	.set L$set$5,LEFDE5-LASFDE5
	.long L$set$5
LASFDE5:
	.long	LASFDE5-EH_frame1
	.quad	LFB25-.
	.set L$set$6,LFE25-LFB25
	.quad L$set$6
	.uleb128 0
	.byte	0x4
	.set L$set$7,LCFI0-LFB25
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
	.quad	LFB27-.
	.set L$set$13,LFE27-LFB27
	.quad L$set$13
	.uleb128 0
	.byte	0x4
	.set L$set$14,LCFI5-LFB27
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
	.quad	LFB28-.
	.set L$set$21,LFE28-LFB28
	.quad L$set$21
	.uleb128 0
	.byte	0x4
	.set L$set$22,LCFI11-LFB28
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
	.quad	LFB9-.
	.set L$set$28,LFE9-LFB9
	.quad L$set$28
	.uleb128 0
	.align	3
LEFDE11:
LSFDE13:
	.set L$set$29,LEFDE13-LASFDE13
	.long L$set$29
LASFDE13:
	.long	LASFDE13-EH_frame1
	.quad	LFB15-.
	.set L$set$30,LFE15-LFB15
	.quad L$set$30
	.uleb128 0
	.align	3
LEFDE13:
LSFDE15:
	.set L$set$31,LEFDE15-LASFDE15
	.long L$set$31
LASFDE15:
	.long	LASFDE15-EH_frame1
	.quad	LFB17-.
	.set L$set$32,LFE17-LFB17
	.quad L$set$32
	.uleb128 0
	.byte	0x4
	.set L$set$33,LCFI16-LFB17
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
	.quad	LFB18-.
	.set L$set$37,LFE18-LFB18
	.quad L$set$37
	.uleb128 0
	.align	3
LEFDE17:
LSFDE19:
	.set L$set$38,LEFDE19-LASFDE19
	.long L$set$38
LASFDE19:
	.long	LASFDE19-EH_frame1
	.quad	LFB19-.
	.set L$set$39,LFE19-LFB19
	.quad L$set$39
	.uleb128 0
	.align	3
LEFDE19:
LSFDE21:
	.set L$set$40,LEFDE21-LASFDE21
	.long L$set$40
LASFDE21:
	.long	LASFDE21-EH_frame1
	.quad	LFB20-.
	.set L$set$41,LFE20-LFB20
	.quad L$set$41
	.uleb128 0
	.byte	0x4
	.set L$set$42,LCFI19-LFB20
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
	.quad	LFB29-.
	.set L$set$46,LFE29-LFB29
	.quad L$set$46
	.uleb128 0
	.align	3
LEFDE23:
LSFDE25:
	.set L$set$47,LEFDE25-LASFDE25
	.long L$set$47
LASFDE25:
	.long	LASFDE25-EH_frame1
	.quad	LFB30-.
	.set L$set$48,LFE30-LFB30
	.quad L$set$48
	.uleb128 0
	.align	3
LEFDE25:
	.ident	"GCC: (Homebrew GCC 16.2.0) 16.2.0"
	.subsections_via_symbols
