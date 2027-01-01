	.arch armv8.5-a
	.build_version macos,  27, 0
	.text
	.align	2
	.p2align 5,,15
	.globl _run_rt
_run_rt:
LFB1:
	add	x2, x0, x2
	add	x4, x0, x1
	cmp	x2, x4
	bcc	L4
	b	L5
	.p2align 2,,3
L8:
	add	x2, x2, 1
	cmp	x4, x2
	beq	L5
L4:
	ldrb	w3, [x2]
	sub	w3, w3, #80
	and	w3, w3, 255
	cmp	w3, 2
	bhi	L8
	sub	x2, x2, x0
	add	x0, x2, 1
	cmp	x1, x0
	csel	x1, x1, x2, ls
L5:
	mov	x0, x1
	ret
LFE1:
	.align	2
	.p2align 5,,15
	.globl _run_k64
_run_k64:
LFB2:
	add	x3, x0, 64
	mov	x2, x0
	b	L11
	.p2align 2,,3
L16:
	add	x2, x2, 1
	cmp	x3, x2
	beq	L15
L11:
	ldrb	w1, [x2]
	sub	w1, w1, #80
	and	w1, w1, 255
	cmp	w1, 2
	bhi	L16
	sub	x0, x2, x0
	add	x1, x0, 1
	cmp	x1, 64
	mov	x1, 64
	csel	x0, x0, x1, cc
	ret
	.p2align 2,,3
L15:
	mov	x0, 64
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
