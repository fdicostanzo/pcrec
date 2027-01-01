	.arch armv8.5-a
	.build_version macos,  27, 0
	.text
	.align	2
	.p2align 5,,15
	.globl _run_rt
_run_rt:
LFB1:
	add	x3, x0, x2
	add	x6, x0, x1
	add	x2, x2, 1
	cmp	x3, x6
	bcc	L6
	b	L5
	.p2align 2,,3
L4:
	add	x3, x3, 1
	add	x2, x2, 1
	cmp	x6, x3
	beq	L5
L6:
	ldrb	w5, [x3]
	sub	w4, w5, #80
	and	w4, w4, 255
	cmp	w4, 2
	bhi	L4
	cmp	x1, x2
	bls	L5
	cmp	w5, 81
	beq	L4
	ldrb	w0, [x3, 1]
	cmp	w0, 113
	beq	L4
	sub	x0, x2, #1
	ret
	.p2align 2,,3
L5:
	mov	x0, x1
	ret
LFE1:
	.align	2
	.p2align 5,,15
	.globl _run_k64
_run_k64:
LFB2:
	mov	x3, x0
	mov	x0, 0
	add	x4, x3, 1
	b	L21
	.p2align 2,,3
L17:
	add	x0, x0, 1
	cmp	x0, 64
	beq	L16
L21:
	ldrb	w2, [x3, x0]
	sub	w1, w2, #80
	and	w1, w1, 255
	cmp	w1, 2
	bhi	L17
	add	x1, x0, 1
	cmp	x0, 63
	beq	L22
	cmp	w2, 81
	beq	L19
	ldrb	w2, [x4, x0]
	cmp	w2, 113
	bne	L16
L19:
	mov	x0, x1
	b	L21
L22:
	mov	x0, x1
L16:
	ret
LFE2:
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
	.quad	LFB1-.
	.set L$set$2,LFE1-LFB1
	.quad L$set$2
	.uleb128 0
	.align	3
LEFDE1:
LSFDE3:
	.set L$set$3,LEFDE3-LASFDE3
	.long L$set$3
LASFDE3:
	.long	LASFDE3-EH_frame1
	.quad	LFB2-.
	.set L$set$4,LFE2-LFB2
	.quad L$set$4
	.uleb128 0
	.align	3
LEFDE3:
	.ident	"GCC: (Homebrew GCC 16.2.0) 16.2.0"
	.subsections_via_symbols
