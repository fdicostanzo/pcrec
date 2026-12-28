	.arch armv8.5-a
	.build_version macos,  27, 0
	.text
	.align	2
	.p2align 5,,15
_rx__search:
LFB6:
	cmp	x2, x1
	bhi	L2
	bcs	L2
	adrp	x7, _rx_mf1_st@PAGE
	mov	x8, -128
	add	x7, x7, _rx_mf1_st@PAGEOFF;
	movk	x8, 0xffa1, lsl 32
	.p2align 5,,15
L3:
	ldrb	w4, [x0, x2]
	add	x6, x2, 1
	cmp	x1, x6
	ldrb	w4, [x7, w4, sxtw]
	cbnz	w4, L18
	bhi	L9
L2:
	mov	w0, 0
	ret
	.p2align 2,,3
L18:
	bls	L19
	ldrb	w5, [x0, x6]
	sub	w4, w5, #58
	and	w4, w4, 255
	cmp	w4, 38
	bhi	L8
	asr	x4, x8, x4
	tbz	x4, 0, L7
L9:
	mov	x2, x6
	b	L3
	.p2align 2,,3
L19:
	cmp	x2, x1
	beq	L2
L7:
	cbz	x3, L10
	stp	x2, x6, [x3]
L10:
	mov	w0, 1
	ret
	.p2align 2,,3
L8:
	sub	w5, w5, #48
	and	w5, w5, 255
	cmp	w5, 74
	bhi	L7
	mov	x2, x6
	b	L3
LFE6:
	.align	2
	.p2align 5,,15
_rx__match:
LFB12:
	ldp	x7, x10, [x0, 8]
	cmp	x7, x10
	bcc	L27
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
	b	L26
	.p2align 2,,3
L23:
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
	beq	L24
L26:
	cmp	x2, x7
	bne	L23
	adrp	x1, _rx_anchored_is_accepting.3@PAGE
	add	x1, x1, _rx_anchored_is_accepting.3@PAGEOFF;
	ldrb	w1, [x1, w3, uxtw]
	cmp	w1, 0
	csel	x0, x0, x2, eq
L24:
	cmn	x0, #1
	beq	L27
	sub	x0, x0, x10
	ret
L27:
	mov	x0, -1
	ret
LFE12:
	.align	2
	.p2align 5,,15
_rx__one_local:
LFB23:
	mov	x9, x0
	ldr	w0, [x0]
	mov	w1, 770
	movk	w1, 0x4954, lsl 16
	cmp	w0, w1
	bne	L49
L35:
	ldp	x1, x2, [x9, 24]
	cmp	x1, x2
	bcs	L50
	mov	x0, 771
	movk	x0, 0x4954, lsl 16
	str	x0, [x9]
L44:
	mov	w0, 0
	ret
	.p2align 2,,3
L50:
	stp	x29, x30, [sp, -32]!
LCFI0:
	mov	x29, sp
LCFI1:
	add	x3, x29, 16
	ldr	x0, [x9, 16]
	stp	xzr, xzr, [x29, 16]
	bl	_rx__search
	cmp	w0, 1
	bne	L40
	ldp	x1, x2, [x29, 16]
	cmp	x2, x1
	csinc	x1, x2, x1, gt
	str	x1, [x9, 32]
	ldp	x29, x30, [sp], 32
LCFI2:
	ret
	.p2align 2,,3
L40:
LCFI3:
	mov	x0, 771
	movk	x0, 0x4954, lsl 16
	str	x0, [x9]
	mov	w0, 0
	ldp	x29, x30, [sp], 32
LCFI4:
	ret
	.p2align 2,,3
L49:
	add	w2, w1, 1
	cmp	w0, w2
	beq	L44
	and	w0, w0, -241
	sub	w2, w2, #2
	cmp	w0, w2
	beq	L38
	mov	x0, -64765
	movk	x0, 0x4954, lsl 16
	movk	x0, 0xfff6, lsl 32
	str	x0, [x9]
	b	L44
	.p2align 2,,3
L38:
	str	w1, [x9]
	b	L35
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
	mov	x10, x0
	mov	x12, x2
	cbz	x1, L73
	cbz	x2, L54
	ldr	w0, [x0]
	mov	w2, 770
	movk	w2, 0x4954, lsl 16
	cmp	w0, w2
	bne	L74
L57:
	ldr	x9, [x10, 32]
	mov	x3, x1
	mov	x11, 0
	ldp	x14, x13, [x10, 16]
L60:
	cmp	x13, x9
	bcs	L75
L62:
	mov	x0, 771
	movk	x0, 0x4954, lsl 16
	str	x0, [x10]
L61:
	str	x9, [x10, 32]
L51:
	mov	x0, x11
	ldp	x29, x30, [sp], 16
LCFI7:
	ret
	.p2align 2,,3
L75:
LCFI8:
	mov	x2, x9
	mov	x1, x13
	mov	x0, x14
	bl	_rx__search
	cmp	w0, 1
	bne	L62
	ldp	x9, x0, [x3], 16
	add	x11, x11, 1
	cmp	x0, x9
	csinc	x9, x0, x9, gt
	cmp	x12, x11
	bne	L60
	b	L61
	.p2align 2,,3
L73:
	mov	x11, 0
	cbz	x2, L54
	.p2align 5,,15
L53:
	mov	x0, x10
	bl	_rx__one_local
	cbz	w0, L51
	add	x11, x11, 1
	cmp	x12, x11
	bne	L53
L54:
	mov	x11, x12
	ldp	x29, x30, [sp], 16
LCFI9:
	mov	x0, x11
	ret
	.p2align 2,,3
L74:
LCFI10:
	add	w3, w2, 1
	cmp	w0, w3
	beq	L58
	and	w0, w0, -241
	sub	w3, w3, #2
	cmp	w0, w3
	beq	L59
	mov	x0, -64765
	movk	x0, 0x4954, lsl 16
	movk	x0, 0xfff6, lsl 32
	str	x0, [x10]
L58:
	mov	x11, 0
	b	L51
	.p2align 2,,3
L59:
	str	w2, [x10]
	b	L57
LFE25:
	.align	2
	.p2align 5,,15
	.globl _rx_next
_rx_next:
LFB26:
	cbz	x1, L91
	mov	x9, x0
	ldr	w0, [x0]
	mov	w2, 770
	movk	w2, 0x4954, lsl 16
	cmp	w0, w2
	bne	L92
L78:
	ldp	x0, x10, [x9, 24]
	cmp	x0, x10
	bcs	L93
	mov	x0, 771
	str	x10, [x9, 32]
	movk	x0, 0x4954, lsl 16
	str	x0, [x9]
L86:
	mov	w0, 0
	ret
	.p2align 2,,3
L93:
	stp	x29, x30, [sp, -16]!
LCFI11:
	mov	x3, x1
	mov	x29, sp
LCFI12:
	mov	x1, x0
	mov	x2, x10
	ldr	x0, [x9, 16]
	bl	_rx__search
	cmp	w0, 1
	bne	L82
	ldp	x1, x2, [x3]
	ldp	x29, x30, [sp], 16
LCFI13:
	cmp	x2, x1
	csinc	x1, x2, x1, gt
	str	x1, [x9, 32]
	ret
	.p2align 2,,3
L82:
LCFI14:
	mov	x0, 771
	str	x10, [x9, 32]
	movk	x0, 0x4954, lsl 16
	str	x0, [x9]
	mov	w0, 0
	ldp	x29, x30, [sp], 16
LCFI15:
	ret
	.p2align 2,,3
L91:
	b	_rx__one_local
	.p2align 2,,3
L92:
	add	w3, w2, 1
	cmp	w0, w3
	beq	L86
	and	w0, w0, -241
	sub	w3, w3, #2
	cmp	w0, w3
	beq	L80
	mov	x0, -64765
	movk	x0, 0x4954, lsl 16
	movk	x0, 0xfff6, lsl 32
	str	x0, [x9]
	b	L86
	.p2align 2,,3
L80:
	str	w2, [x9]
	b	L78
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
	beq	L96
	ldr	x1, [x12, 16]
	str	x1, [x11]
	ldr	x1, [x12, 16]
	add	x1, x1, x0
	str	x1, [x11, 8]
L96:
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
	beq	L104
	ldr	x1, [x12, 16]
	str	x1, [x11]
	ldr	x1, [x12, 16]
	add	x1, x1, x0
	str	x1, [x11, 8]
L104:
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
	.short	-1
	.align	3
_rx_anchored_is_accepting_by_class.1:
	.ascii "\0\0\0\1\0\0"
_rx_anchored_byte_class.2:
	.ascii "\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\1\1\1\1\1\1\1\1\1\1\0\0\0\0\0\0\0\2\1\1\1\2\1\1\1\2\1\1\1\1\1\2\1\1\1\1\1\2\1\1\1\1\1\0\0\0\0\1\0\2\1\1\1\2\1\1\1\2\1\1\1\1\1\2\1\1\1\1\1\2\1\1\1\1\1\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0"
	.align	3
_rx_anchored_is_accepting.3:
	.ascii "\0\0\0\1\1\1"
	.globl _lm_table
	.data
	.align	3
_lm_table:
	.quad	_rx_mf1_st
	.globl _rx_info
	.cstring
	.align	3
l.str.0:
	.ascii "[aeiou]\\b\0"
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
	.long	120
	.space 4
	.quad	5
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
	.quad	9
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
	.const
_rx_mf1_st:
	.ascii "\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\1\0\0\0\1\0\0\0\1\0\0\0\0\0\1\0\0\0\0\0\1\0\0\0\0\0\0\0\0\0\0\0\1\0\0\0\1\0\0\0\1\0\0\0\0\0\1\0\0\0\0\0\1\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0"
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
