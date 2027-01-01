	.arch armv8.5-a
	.build_version macos,  27, 0
	.text
	.align	2
	.p2align 5,,15
_rx__match:
LFB11:
	ldp	x7, x11, [x0, 8]
	cmp	x7, x11
	bcc	L2
	adrp	x6, _rx_anchored_byte_class.1@PAGE
	adrp	x5, _rx_anchored_next_state.0@PAGE
	ldr	x10, [x0]
	adrp	x8, _rx_anchored_is_accepting.2@PAGE
	mov	x2, x11
	mov	w1, 0
	mov	w3, 0
	mov	x4, -1
	add	x6, x6, _rx_anchored_byte_class.1@PAGEOFF;
	add	x5, x5, _rx_anchored_next_state.0@PAGEOFF;
	mov	w9, 65535
	add	x8, x8, _rx_anchored_is_accepting.2@PAGEOFF;
	b	L5
	.p2align 2,,3
L10:
	ldrb	w1, [x10, x2]
	ldrb	w1, [x6, w1, sxtw]
	add	w1, w1, w3
	ubfiz	x1, x1, 1, 17
	ldrh	w3, [x5, x1]
	cmp	w3, w9
	beq	L4
	ldrb	w1, [x8, w3, uxtw]
	add	x2, x2, 1
L5:
	cmp	w1, 0
	csel	x4, x4, x2, eq
	cmp	x2, x7
	bne	L10
L4:
	sub	x0, x4, x11
	cmn	x4, #1
	beq	L2
	ret
L2:
	mov	x0, -1
	ret
LFE11:
	.align	2
	.p2align 5,,15
_rx__one_local:
LFB22:
	ldr	w1, [x0]
	mov	w2, 770
	movk	w2, 0x4954, lsl 16
	cmp	w1, w2
	bne	L20
L12:
	ldp	x3, x2, [x0, 24]
	cmp	x3, x2
	bcs	L21
L15:
	mov	x1, 771
	movk	x1, 0x4954, lsl 16
	str	x1, [x0]
L13:
	mov	w0, 0
L11:
	ret
	.p2align 2,,3
L21:
	ldr	x5, [x0, 16]
	add	x2, x5, x2
	add	x4, x5, x3
	cmp	x2, x4
	bcc	L17
	b	L15
	.p2align 2,,3
L22:
	add	x2, x2, 1
	cmp	x4, x2
	beq	L15
L17:
	ldrb	w1, [x2]
	sub	w1, w1, #97
	and	w1, w1, 255
	cmp	w1, 25
	bhi	L22
	sub	x2, x2, x5
	cmp	x3, x2
	csel	x3, x3, x2, ls
	bls	L15
	add	x3, x3, 1
	str	x3, [x0, 32]
	mov	w0, 1
	ret
	.p2align 2,,3
L20:
	add	w3, w2, 1
	cmp	w1, w3
	beq	L13
	and	w1, w1, -241
	sub	w3, w3, #2
	cmp	w1, w3
	beq	L14
	mov	x1, -64765
	movk	x1, 0x4954, lsl 16
	movk	x1, 0xfff6, lsl 32
	str	x1, [x0]
	mov	w0, 0
	b	L11
	.p2align 2,,3
L14:
	str	w2, [x0]
	b	L12
LFE22:
	.align	2
	.p2align 5,,15
	.globl _rx_next_n
_rx_next_n:
LFB24:
	mov	x6, x0
	mov	x8, x2
	cbz	x1, L49
	cbz	x2, L46
	ldr	w0, [x0]
	mov	w2, 770
	movk	w2, 0x4954, lsl 16
	cmp	w0, w2
	bne	L50
L29:
	ldr	x2, [x6, 32]
	mov	x7, 0
	ldp	x9, x4, [x6, 16]
L35:
	cmp	x2, x4
	bls	L51
L32:
	mov	x0, 771
	movk	x0, 0x4954, lsl 16
	str	x0, [x6]
L36:
	str	x2, [x6, 32]
L47:
	mov	x0, x7
	ret
	.p2align 2,,3
L51:
	add	x0, x9, x2
	add	x5, x9, x4
	cmp	x0, x5
	bcc	L34
	b	L32
	.p2align 2,,3
L52:
	add	x0, x0, 1
	cmp	x5, x0
	beq	L32
L34:
	ldrb	w3, [x0]
	sub	w3, w3, #97
	and	w3, w3, 255
	cmp	w3, 25
	bhi	L52
	sub	x0, x0, x9
	cmp	x4, x0
	csel	x0, x4, x0, ls
	bls	L32
	add	x2, x0, 1
	add	x7, x7, 1
	stp	x0, x2, [x1], 16
	cmp	x8, x7
	bne	L35
	b	L36
	.p2align 2,,3
L49:
	mov	x7, 0
	cbz	x2, L46
	stp	x29, x30, [sp, -16]!
LCFI0:
	mov	x29, sp
LCFI1:
	b	L25
	.p2align 2,,3
L28:
	add	x7, x7, 1
	cmp	x8, x7
	beq	L53
L25:
	mov	x0, x6
	bl	_rx__one_local
	cbnz	w0, L28
	mov	x0, x7
	ldp	x29, x30, [sp], 16
LCFI2:
	ret
	.p2align 2,,3
L53:
LCFI3:
	mov	x7, x8
	ldp	x29, x30, [sp], 16
LCFI4:
	mov	x0, x7
	ret
	.p2align 2,,3
L50:
	add	w3, w2, 1
	cmp	w0, w3
	beq	L30
	and	w0, w0, -241
	sub	w3, w3, #2
	cmp	w0, w3
	beq	L31
	mov	x0, -64765
	movk	x0, 0x4954, lsl 16
	movk	x0, 0xfff6, lsl 32
	str	x0, [x6]
L30:
	mov	x7, 0
	b	L47
	.p2align 2,,3
L31:
	str	w2, [x6]
	b	L29
	.p2align 2,,3
L46:
	mov	x7, x8
	b	L47
LFE24:
	.align	2
	.p2align 5,,15
	.globl _rx_next
_rx_next:
LFB25:
	mov	x4, x0
	cbz	x1, L65
	ldr	w0, [x0]
	mov	w2, 770
	movk	w2, 0x4954, lsl 16
	cmp	w0, w2
	bne	L66
L56:
	ldp	x0, x3, [x4, 24]
	cmp	x0, x3
	bcs	L67
L61:
	mov	x0, 771
	movk	x0, 0x4954, lsl 16
	str	x0, [x4]
L60:
	mov	w0, 0
L54:
	ret
	.p2align 2,,3
L67:
	ldr	x6, [x4, 16]
	add	x3, x6, x3
	add	x5, x6, x0
	cmp	x3, x5
	bcc	L63
	b	L61
	.p2align 2,,3
L68:
	add	x3, x3, 1
	cmp	x5, x3
	beq	L61
L63:
	ldrb	w2, [x3]
	sub	w2, w2, #97
	and	w2, w2, 255
	cmp	w2, 25
	bhi	L68
	sub	x3, x3, x6
	cmp	x0, x3
	csel	x0, x0, x3, ls
	bls	L61
	add	x2, x0, 1
	stp	x0, x2, [x1]
	mov	w0, 1
	str	x2, [x4, 32]
	ret
	.p2align 2,,3
L65:
	b	_rx__one_local
	.p2align 2,,3
L66:
	add	w3, w2, 1
	cmp	w0, w3
	beq	L60
	and	w0, w0, -241
	sub	w3, w3, #2
	cmp	w0, w3
	beq	L59
	mov	x0, -64765
	movk	x0, 0x4954, lsl 16
	movk	x0, 0xfff6, lsl 32
	str	x0, [x4]
	mov	w0, 0
	b	L54
	.p2align 2,,3
L59:
	str	w2, [x4]
	b	L56
LFE25:
	.align	2
	.p2align 5,,15
	.globl _rx_search
_rx_search:
LFB7:
	cmp	x1, x2
	bcc	L72
	add	x2, x0, x2
	add	x5, x0, x1
	cmp	x2, x5
	bcc	L74
	b	L72
	.p2align 2,,3
L80:
	add	x2, x2, 1
	cmp	x5, x2
	beq	L72
L74:
	ldrb	w4, [x2]
	sub	w4, w4, #97
	and	w4, w4, 255
	cmp	w4, 25
	bhi	L80
	sub	x2, x2, x0
	cmp	x1, x2
	bls	L72
	cbz	x3, L75
	add	x0, x2, 1
	stp	x2, x0, [x3]
L75:
	mov	w0, 1
	ret
	.p2align 2,,3
L72:
	mov	w0, 0
	ret
LFE7:
	.align	2
	.p2align 5,,15
	.globl _rx_match
_rx_match:
LFB12:
	b	_rx__match
LFE12:
	.align	2
	.p2align 5,,15
	.globl _rx_match_caps
_rx_match_caps:
LFB14:
	stp	x29, x30, [sp, -16]!
LCFI5:
	mov	x29, sp
LCFI6:
	mov	x12, x1
	mov	x13, x0
	bl	_rx__match
	cmp	x0, 0
	ccmp	x12, 0, 4, ge
	beq	L82
	ldr	x1, [x13, 16]
	str	x1, [x12]
	ldr	x1, [x13, 16]
	add	x1, x1, x0
	str	x1, [x12, 8]
L82:
	ldp	x29, x30, [sp], 16
LCFI7:
	ret
LFE14:
	.align	2
	.p2align 5,,15
	.globl _rx_search_in
_rx_search_in:
LFB15:
	cmp	x1, x2
	bcc	L91
	add	x2, x0, x2
	add	x5, x0, x1
	cmp	x2, x5
	bcc	L93
	b	L91
	.p2align 2,,3
L99:
	add	x2, x2, 1
	cmp	x5, x2
	beq	L91
L93:
	ldrb	w4, [x2]
	sub	w4, w4, #97
	and	w4, w4, 255
	cmp	w4, 25
	bhi	L99
	sub	x2, x2, x0
	cmp	x1, x2
	bls	L91
	cbz	x3, L94
	add	x0, x2, 1
	stp	x2, x0, [x3]
L94:
	mov	w0, 1
	ret
	.p2align 2,,3
L91:
	mov	w0, 0
	ret
LFE15:
	.align	2
	.p2align 5,,15
	.globl _rx_match_in
_rx_match_in:
LFB16:
	b	_rx__match
LFE16:
	.align	2
	.p2align 5,,15
	.globl _rx_match_caps_in
_rx_match_caps_in:
LFB17:
	stp	x29, x30, [sp, -16]!
LCFI8:
	mov	x29, sp
LCFI9:
	mov	x12, x1
	mov	x13, x0
	bl	_rx__match
	cmp	x0, 0
	ccmp	x12, 0, 4, ge
	beq	L101
	ldr	x1, [x13, 16]
	str	x1, [x12]
	ldr	x1, [x13, 16]
	add	x1, x1, x0
	str	x1, [x12, 8]
L101:
	ldp	x29, x30, [sp], 16
LCFI10:
	ret
LFE17:
	.align	2
	.p2align 5,,15
	.globl _rx_next_pos
_rx_next_pos:
LFB26:
	add	x0, x2, 1
	ret
LFE26:
	.align	2
	.p2align 5,,15
	.globl _rx_valid_upto
_rx_valid_upto:
LFB27:
	mov	x0, x1
	ret
LFE27:
	.const
	.align	1
_rx_anchored_next_state.0:
	.short	-1
	.short	2
	.short	-1
	.short	-1
_rx_anchored_byte_class.1:
	.ascii "\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\1\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0\0"
	.align	3
_rx_anchored_is_accepting.2:
	.ascii "\0\0\1\1"
	.globl _rx_info
	.cstring
	.align	3
l.str.0:
	.ascii "[a-z]\0"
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
	.long	126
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
	.quad	5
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
	.quad	LFB11-.
	.set L$set$2,LFE11-LFB11
	.quad L$set$2
	.uleb128 0
	.align	3
LEFDE1:
LSFDE3:
	.set L$set$3,LEFDE3-LASFDE3
	.long L$set$3
LASFDE3:
	.long	LASFDE3-EH_frame1
	.quad	LFB22-.
	.set L$set$4,LFE22-LFB22
	.quad L$set$4
	.uleb128 0
	.align	3
LEFDE3:
LSFDE5:
	.set L$set$5,LEFDE5-LASFDE5
	.long L$set$5
LASFDE5:
	.long	LASFDE5-EH_frame1
	.quad	LFB24-.
	.set L$set$6,LFE24-LFB24
	.quad L$set$6
	.uleb128 0
	.byte	0x4
	.set L$set$7,LCFI0-LFB24
	.long L$set$7
	.byte	0xe
	.uleb128 0x10
	.byte	0x9d
	.uleb128 0x2
	.byte	0x9e
	.uleb128 0x1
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
	.align	3
LEFDE7:
LSFDE9:
	.set L$set$14,LEFDE9-LASFDE9
	.long L$set$14
LASFDE9:
	.long	LASFDE9-EH_frame1
	.quad	LFB7-.
	.set L$set$15,LFE7-LFB7
	.quad L$set$15
	.uleb128 0
	.align	3
LEFDE9:
LSFDE11:
	.set L$set$16,LEFDE11-LASFDE11
	.long L$set$16
LASFDE11:
	.long	LASFDE11-EH_frame1
	.quad	LFB12-.
	.set L$set$17,LFE12-LFB12
	.quad L$set$17
	.uleb128 0
	.align	3
LEFDE11:
LSFDE13:
	.set L$set$18,LEFDE13-LASFDE13
	.long L$set$18
LASFDE13:
	.long	LASFDE13-EH_frame1
	.quad	LFB14-.
	.set L$set$19,LFE14-LFB14
	.quad L$set$19
	.uleb128 0
	.byte	0x4
	.set L$set$20,LCFI5-LFB14
	.long L$set$20
	.byte	0xe
	.uleb128 0x10
	.byte	0x9d
	.uleb128 0x2
	.byte	0x9e
	.uleb128 0x1
	.byte	0x4
	.set L$set$21,LCFI6-LCFI5
	.long L$set$21
	.byte	0xd
	.uleb128 0x1d
	.byte	0x4
	.set L$set$22,LCFI7-LCFI6
	.long L$set$22
	.byte	0xde
	.byte	0xdd
	.byte	0xc
	.uleb128 0x1f
	.uleb128 0
	.align	3
LEFDE13:
LSFDE15:
	.set L$set$23,LEFDE15-LASFDE15
	.long L$set$23
LASFDE15:
	.long	LASFDE15-EH_frame1
	.quad	LFB15-.
	.set L$set$24,LFE15-LFB15
	.quad L$set$24
	.uleb128 0
	.align	3
LEFDE15:
LSFDE17:
	.set L$set$25,LEFDE17-LASFDE17
	.long L$set$25
LASFDE17:
	.long	LASFDE17-EH_frame1
	.quad	LFB16-.
	.set L$set$26,LFE16-LFB16
	.quad L$set$26
	.uleb128 0
	.align	3
LEFDE17:
LSFDE19:
	.set L$set$27,LEFDE19-LASFDE19
	.long L$set$27
LASFDE19:
	.long	LASFDE19-EH_frame1
	.quad	LFB17-.
	.set L$set$28,LFE17-LFB17
	.quad L$set$28
	.uleb128 0
	.byte	0x4
	.set L$set$29,LCFI8-LFB17
	.long L$set$29
	.byte	0xe
	.uleb128 0x10
	.byte	0x9d
	.uleb128 0x2
	.byte	0x9e
	.uleb128 0x1
	.byte	0x4
	.set L$set$30,LCFI9-LCFI8
	.long L$set$30
	.byte	0xd
	.uleb128 0x1d
	.byte	0x4
	.set L$set$31,LCFI10-LCFI9
	.long L$set$31
	.byte	0xde
	.byte	0xdd
	.byte	0xc
	.uleb128 0x1f
	.uleb128 0
	.align	3
LEFDE19:
LSFDE21:
	.set L$set$32,LEFDE21-LASFDE21
	.long L$set$32
LASFDE21:
	.long	LASFDE21-EH_frame1
	.quad	LFB26-.
	.set L$set$33,LFE26-LFB26
	.quad L$set$33
	.uleb128 0
	.align	3
LEFDE21:
LSFDE23:
	.set L$set$34,LEFDE23-LASFDE23
	.long L$set$34
LASFDE23:
	.long	LASFDE23-EH_frame1
	.quad	LFB27-.
	.set L$set$35,LFE27-LFB27
	.quad L$set$35
	.uleb128 0
	.align	3
LEFDE23:
	.ident	"GCC: (Homebrew GCC 16.2.0) 16.2.0"
	.subsections_via_symbols
