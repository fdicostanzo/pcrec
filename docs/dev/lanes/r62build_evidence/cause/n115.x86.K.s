	.build_version macos, 13, 0	sdk_version 26, 5
	.section	__TEXT,__text,regular,pure_instructions
	.globl	_rx_search                      ## -- Begin function rx_search
	.p2align	4
_rx_search:                             ## @rx_search
	.cfi_startproc
## %bb.0:
	pushq	%rbp
	.cfi_def_cfa_offset 16
	.cfi_offset %rbp, -16
	movq	%rsp, %rbp
	.cfi_def_cfa_register %rbp
	xorl	%eax, %eax
	cmpq	%rsi, %rdx
	jbe	LBB0_1
LBB0_15:
	popq	%rbp
	retq
LBB0_1:
	movabsq	$128849019007, %r9              ## imm = 0x1E0000007F
LBB0_2:                                 ## =>This Loop Header: Depth=1
                                        ##     Child Loop BB0_4 Depth 2
	cmpq	%rsi, %rdx
	jae	LBB0_15
## %bb.3:                               ##   in Loop: Header=BB0_2 Depth=1
	movq	%rdx, %r8
	.p2align	4
LBB0_4:                                 ##   Parent Loop BB0_2 Depth=1
                                        ## =>  This Inner Loop Header: Depth=2
	movzbl	(%rdi,%r8), %edx
	leal	-58(%rdx), %r10d
	cmpb	$-11, %r10b
	ja	LBB0_7
## %bb.5:                               ##   in Loop: Header=BB0_4 Depth=2
	andb	$-33, %dl
	addb	$-71, %dl
	cmpb	$-7, %dl
	ja	LBB0_7
## %bb.6:                               ##   in Loop: Header=BB0_4 Depth=2
	incq	%r8
	cmpq	%r8, %rsi
	jne	LBB0_4
	jmp	LBB0_15
	.p2align	4
LBB0_7:                                 ##   in Loop: Header=BB0_2 Depth=1
	leaq	1(%r8), %rdx
	cmpq	%rsi, %rdx
	jae	LBB0_13
## %bb.8:                               ##   in Loop: Header=BB0_2 Depth=1
	movzbl	1(%rdi,%r8), %r10d
	cmpb	$48, %r10b
	jb	LBB0_13
## %bb.9:                               ##   in Loop: Header=BB0_2 Depth=1
	movzbl	%r10b, %r11d
	addl	$-58, %r11d
	cmpl	$36, %r11d
	ja	LBB0_11
## %bb.10:                              ##   in Loop: Header=BB0_2 Depth=1
	btq	%r11, %r9
	jb	LBB0_13
LBB0_11:                                ##   in Loop: Header=BB0_2 Depth=1
	cmpb	$96, %r10b
	je	LBB0_13
## %bb.12:                              ##   in Loop: Header=BB0_2 Depth=1
	cmpb	$123, %r10b
	jb	LBB0_2
LBB0_13:
	movl	$1, %eax
	testq	%rcx, %rcx
	je	LBB0_15
## %bb.14:
	movq	%r8, (%rcx)
	incq	%r8
	movq	%r8, 8(%rcx)
	popq	%rbp
	retq
	.cfi_endproc
                                        ## -- End function
	.globl	_rx_match                       ## -- Begin function rx_match
	.p2align	4
_rx_match:                              ## @rx_match
	.cfi_startproc
## %bb.0:
	movq	8(%rdi), %rdx
	movq	16(%rdi), %rcx
	movq	$-1, %rax
	cmpq	%rdx, %rcx
	ja	LBB1_6
## %bb.1:
	pushq	%rbp
	.cfi_def_cfa_offset 16
	.cfi_offset %rbp, -16
	movq	%rsp, %rbp
	.cfi_def_cfa_register %rbp
	pushq	%rbx
	.cfi_offset %rbx, -24
	movq	(%rdi), %rax
	xorl	%r11d, %r11d
	movq	$-1, %rsi
	leaq	_rx__match.rx_anchored_byte_class(%rip), %rdi
	leaq	_rx__match.rx_anchored_is_accepting_by_class(%rip), %r8
	leaq	_rx__match.rx_anchored_next_state(%rip), %r9
	movq	%rcx, %r10
	.p2align	4
LBB1_2:                                 ## =>This Inner Loop Header: Depth=1
	cmpq	%r10, %rdx
	je	LBB1_3
## %bb.4:                               ##   in Loop: Header=BB1_2 Depth=1
	movzbl	(%rax,%r10), %ebx
	movzbl	(%rbx,%rdi), %ebx
	movl	%r11d, %r11d
	addq	%rbx, %r11
	cmpb	$0, (%r8,%r11)
	cmovneq	%r10, %rsi
	movzwl	(%r9,%r11,2), %r11d
	incq	%r10
	cmpl	$65535, %r11d                   ## imm = 0xFFFF
	jne	LBB1_2
	jmp	LBB1_5
LBB1_3:
	movl	%r11d, %eax
	leaq	_rx__match.rx_anchored_is_accepting(%rip), %rdi
	cmpb	$0, (%rax,%rdi)
	cmovneq	%rdx, %rsi
LBB1_5:
	movq	%rsi, %rax
	subq	%rcx, %rax
	cmpq	$-1, %rsi
	cmoveq	%rsi, %rax
	popq	%rbx
	popq	%rbp
LBB1_6:
	retq
	.cfi_endproc
                                        ## -- End function
	.globl	_rx_match_caps                  ## -- Begin function rx_match_caps
	.p2align	4
_rx_match_caps:                         ## @rx_match_caps
	.cfi_startproc
## %bb.0:
	movq	8(%rdi), %r8
	movq	16(%rdi), %rcx
	movq	$-1, %rax
	cmpq	%r8, %rcx
	ja	LBB2_11
## %bb.1:
	pushq	%rbp
	.cfi_def_cfa_offset 16
	.cfi_offset %rbp, -16
	movq	%rsp, %rbp
	.cfi_def_cfa_register %rbp
	pushq	%r15
	pushq	%r14
	pushq	%rbx
	.cfi_offset %rbx, -40
	.cfi_offset %r14, -32
	.cfi_offset %r15, -24
	movq	(%rdi), %rax
	xorl	%r14d, %r14d
	movq	$-1, %rdx
	leaq	_rx__match.rx_anchored_byte_class(%rip), %r9
	leaq	_rx__match.rx_anchored_is_accepting_by_class(%rip), %r10
	leaq	_rx__match.rx_anchored_next_state(%rip), %r11
	movq	%rcx, %rbx
	.p2align	4
LBB2_2:                                 ## =>This Inner Loop Header: Depth=1
	cmpq	%rbx, %r8
	je	LBB2_4
## %bb.3:                               ##   in Loop: Header=BB2_2 Depth=1
	movzbl	(%rax,%rbx), %r15d
	movzbl	(%r15,%r9), %r15d
	movl	%r14d, %r14d
	addq	%r15, %r14
	cmpb	$0, (%r10,%r14)
	cmovneq	%rbx, %rdx
	movzwl	(%r11,%r14,2), %r14d
	incq	%rbx
	cmpl	$65535, %r14d                   ## imm = 0xFFFF
	jne	LBB2_2
	jmp	LBB2_5
LBB2_4:
	movl	%r14d, %eax
	leaq	_rx__match.rx_anchored_is_accepting(%rip), %r9
	cmpb	$0, (%rax,%r9)
	cmovneq	%r8, %rdx
LBB2_5:
	movq	%rdx, %rax
	subq	%rcx, %rax
	cmpq	$-1, %rdx
	cmovneq	%rax, %rdx
	testq	%rsi, %rsi
	je	LBB2_9
## %bb.6:
	testq	%rdx, %rdx
	js	LBB2_9
## %bb.7:
	movq	%rcx, (%rsi)
	addq	16(%rdi), %rdx
	movq	%rdx, 8(%rsi)
	jmp	LBB2_10
LBB2_9:
	movq	%rdx, %rax
LBB2_10:
	popq	%rbx
	popq	%r14
	popq	%r15
	popq	%rbp
LBB2_11:
	retq
	.cfi_endproc
                                        ## -- End function
	.globl	_rx_search_in                   ## -- Begin function rx_search_in
	.p2align	4
_rx_search_in:                          ## @rx_search_in
	.cfi_startproc
## %bb.0:
	pushq	%rbp
	.cfi_def_cfa_offset 16
	.cfi_offset %rbp, -16
	movq	%rsp, %rbp
	.cfi_def_cfa_register %rbp
	xorl	%eax, %eax
	cmpq	%rsi, %rdx
	jbe	LBB3_1
LBB3_15:
	popq	%rbp
	retq
LBB3_1:
	movabsq	$128849019007, %r9              ## imm = 0x1E0000007F
LBB3_2:                                 ## =>This Loop Header: Depth=1
                                        ##     Child Loop BB3_4 Depth 2
	cmpq	%rsi, %rdx
	jae	LBB3_15
## %bb.3:                               ##   in Loop: Header=BB3_2 Depth=1
	movq	%rdx, %r8
	.p2align	4
LBB3_4:                                 ##   Parent Loop BB3_2 Depth=1
                                        ## =>  This Inner Loop Header: Depth=2
	movzbl	(%rdi,%r8), %edx
	leal	-58(%rdx), %r10d
	cmpb	$-11, %r10b
	ja	LBB3_7
## %bb.5:                               ##   in Loop: Header=BB3_4 Depth=2
	andb	$-33, %dl
	addb	$-71, %dl
	cmpb	$-7, %dl
	ja	LBB3_7
## %bb.6:                               ##   in Loop: Header=BB3_4 Depth=2
	incq	%r8
	cmpq	%r8, %rsi
	jne	LBB3_4
	jmp	LBB3_15
	.p2align	4
LBB3_7:                                 ##   in Loop: Header=BB3_2 Depth=1
	leaq	1(%r8), %rdx
	cmpq	%rsi, %rdx
	jae	LBB3_13
## %bb.8:                               ##   in Loop: Header=BB3_2 Depth=1
	movzbl	1(%rdi,%r8), %r10d
	cmpb	$48, %r10b
	jb	LBB3_13
## %bb.9:                               ##   in Loop: Header=BB3_2 Depth=1
	movzbl	%r10b, %r11d
	addl	$-58, %r11d
	cmpl	$36, %r11d
	ja	LBB3_11
## %bb.10:                              ##   in Loop: Header=BB3_2 Depth=1
	btq	%r11, %r9
	jb	LBB3_13
LBB3_11:                                ##   in Loop: Header=BB3_2 Depth=1
	cmpb	$96, %r10b
	je	LBB3_13
## %bb.12:                              ##   in Loop: Header=BB3_2 Depth=1
	cmpb	$123, %r10b
	jb	LBB3_2
LBB3_13:
	movl	$1, %eax
	testq	%rcx, %rcx
	je	LBB3_15
## %bb.14:
	movq	%r8, (%rcx)
	incq	%r8
	movq	%r8, 8(%rcx)
	popq	%rbp
	retq
	.cfi_endproc
                                        ## -- End function
	.globl	_rx_match_in                    ## -- Begin function rx_match_in
	.p2align	4
_rx_match_in:                           ## @rx_match_in
	.cfi_startproc
## %bb.0:
	movq	8(%rdi), %rdx
	movq	16(%rdi), %rcx
	movq	$-1, %rax
	cmpq	%rdx, %rcx
	ja	LBB4_6
## %bb.1:
	pushq	%rbp
	.cfi_def_cfa_offset 16
	.cfi_offset %rbp, -16
	movq	%rsp, %rbp
	.cfi_def_cfa_register %rbp
	pushq	%rbx
	.cfi_offset %rbx, -24
	movq	(%rdi), %rax
	xorl	%r11d, %r11d
	movq	$-1, %rsi
	leaq	_rx__match.rx_anchored_byte_class(%rip), %rdi
	leaq	_rx__match.rx_anchored_is_accepting_by_class(%rip), %r8
	leaq	_rx__match.rx_anchored_next_state(%rip), %r9
	movq	%rcx, %r10
	.p2align	4
LBB4_2:                                 ## =>This Inner Loop Header: Depth=1
	cmpq	%r10, %rdx
	je	LBB4_3
## %bb.4:                               ##   in Loop: Header=BB4_2 Depth=1
	movzbl	(%rax,%r10), %ebx
	movzbl	(%rbx,%rdi), %ebx
	movl	%r11d, %r11d
	addq	%rbx, %r11
	cmpb	$0, (%r8,%r11)
	cmovneq	%r10, %rsi
	movzwl	(%r9,%r11,2), %r11d
	incq	%r10
	cmpl	$65535, %r11d                   ## imm = 0xFFFF
	jne	LBB4_2
	jmp	LBB4_5
LBB4_3:
	movl	%r11d, %eax
	leaq	_rx__match.rx_anchored_is_accepting(%rip), %rdi
	cmpb	$0, (%rax,%rdi)
	cmovneq	%rdx, %rsi
LBB4_5:
	movq	%rsi, %rax
	subq	%rcx, %rax
	cmpq	$-1, %rsi
	cmoveq	%rsi, %rax
	popq	%rbx
	popq	%rbp
LBB4_6:
	retq
	.cfi_endproc
                                        ## -- End function
	.globl	_rx_match_caps_in               ## -- Begin function rx_match_caps_in
	.p2align	4
_rx_match_caps_in:                      ## @rx_match_caps_in
	.cfi_startproc
## %bb.0:
	movq	8(%rdi), %r8
	movq	16(%rdi), %rcx
	movq	$-1, %rax
	cmpq	%r8, %rcx
	ja	LBB5_11
## %bb.1:
	pushq	%rbp
	.cfi_def_cfa_offset 16
	.cfi_offset %rbp, -16
	movq	%rsp, %rbp
	.cfi_def_cfa_register %rbp
	pushq	%r15
	pushq	%r14
	pushq	%rbx
	.cfi_offset %rbx, -40
	.cfi_offset %r14, -32
	.cfi_offset %r15, -24
	movq	(%rdi), %rax
	xorl	%r14d, %r14d
	movq	$-1, %rdx
	leaq	_rx__match.rx_anchored_byte_class(%rip), %r9
	leaq	_rx__match.rx_anchored_is_accepting_by_class(%rip), %r10
	leaq	_rx__match.rx_anchored_next_state(%rip), %r11
	movq	%rcx, %rbx
	.p2align	4
LBB5_2:                                 ## =>This Inner Loop Header: Depth=1
	cmpq	%rbx, %r8
	je	LBB5_4
## %bb.3:                               ##   in Loop: Header=BB5_2 Depth=1
	movzbl	(%rax,%rbx), %r15d
	movzbl	(%r15,%r9), %r15d
	movl	%r14d, %r14d
	addq	%r15, %r14
	cmpb	$0, (%r10,%r14)
	cmovneq	%rbx, %rdx
	movzwl	(%r11,%r14,2), %r14d
	incq	%rbx
	cmpl	$65535, %r14d                   ## imm = 0xFFFF
	jne	LBB5_2
	jmp	LBB5_5
LBB5_4:
	movl	%r14d, %eax
	leaq	_rx__match.rx_anchored_is_accepting(%rip), %r9
	cmpb	$0, (%rax,%r9)
	cmovneq	%r8, %rdx
LBB5_5:
	movq	%rdx, %rax
	subq	%rcx, %rax
	cmpq	$-1, %rdx
	cmovneq	%rax, %rdx
	testq	%rsi, %rsi
	je	LBB5_9
## %bb.6:
	testq	%rdx, %rdx
	js	LBB5_9
## %bb.7:
	movq	%rcx, (%rsi)
	addq	16(%rdi), %rdx
	movq	%rdx, 8(%rsi)
	jmp	LBB5_10
LBB5_9:
	movq	%rdx, %rax
LBB5_10:
	popq	%rbx
	popq	%r14
	popq	%r15
	popq	%rbp
LBB5_11:
	retq
	.cfi_endproc
                                        ## -- End function
	.globl	_rx_next_n                      ## -- Begin function rx_next_n
	.p2align	4
_rx_next_n:                             ## @rx_next_n
	.cfi_startproc
## %bb.0:
	pushq	%rbp
	.cfi_def_cfa_offset 16
	.cfi_offset %rbp, -16
	movq	%rsp, %rbp
	.cfi_def_cfa_register %rbp
	pushq	%r15
	pushq	%r14
	pushq	%r12
	pushq	%rbx
	.cfi_offset %rbx, -48
	.cfi_offset %r12, -40
	.cfi_offset %r14, -32
	.cfi_offset %r15, -24
	testq	%rsi, %rsi
	je	LBB6_23
## %bb.1:
	testq	%rdx, %rdx
	je	LBB6_21
## %bb.2:
	movl	(%rdi), %eax
	cmpl	$1230242562, %eax               ## imm = 0x49540302
	jne	LBB6_28
LBB6_3:
	movq	16(%rdi), %r8
	movq	24(%rdi), %r9
	movq	32(%rdi), %rcx
	xorl	%eax, %eax
	movabsq	$128849019007, %r10             ## imm = 0x1E0000007F
LBB6_4:                                 ## =>This Loop Header: Depth=1
                                        ##     Child Loop BB6_6 Depth 2
                                        ##       Child Loop BB6_8 Depth 3
	cmpq	%r9, %rcx
	ja	LBB6_19
## %bb.5:                               ##   in Loop: Header=BB6_4 Depth=1
	movq	%rax, %r11
	shlq	$4, %r11
	addq	%rsi, %r11
	movq	%rcx, %r14
LBB6_6:                                 ##   Parent Loop BB6_4 Depth=1
                                        ## =>  This Loop Header: Depth=2
                                        ##       Child Loop BB6_8 Depth 3
	cmpq	%r9, %r14
	jae	LBB6_19
## %bb.7:                               ##   in Loop: Header=BB6_6 Depth=2
	movq	%r14, %rbx
	.p2align	4
LBB6_8:                                 ##   Parent Loop BB6_4 Depth=1
                                        ##     Parent Loop BB6_6 Depth=2
                                        ## =>    This Inner Loop Header: Depth=3
	movzbl	(%r8,%rbx), %r14d
	leal	-58(%r14), %r15d
	cmpb	$-11, %r15b
	ja	LBB6_11
## %bb.9:                               ##   in Loop: Header=BB6_8 Depth=3
	andb	$-33, %r14b
	addb	$-71, %r14b
	cmpb	$-7, %r14b
	ja	LBB6_11
## %bb.10:                              ##   in Loop: Header=BB6_8 Depth=3
	incq	%rbx
	cmpq	%rbx, %r9
	jne	LBB6_8
	jmp	LBB6_19
	.p2align	4
LBB6_11:                                ##   in Loop: Header=BB6_6 Depth=2
	leaq	1(%rbx), %r14
	cmpq	%r9, %r14
	jae	LBB6_17
## %bb.12:                              ##   in Loop: Header=BB6_6 Depth=2
	movzbl	1(%r8,%rbx), %r15d
	cmpb	$48, %r15b
	jb	LBB6_17
## %bb.13:                              ##   in Loop: Header=BB6_6 Depth=2
	movzbl	%r15b, %r12d
	addl	$-58, %r12d
	cmpl	$36, %r12d
	ja	LBB6_15
## %bb.14:                              ##   in Loop: Header=BB6_6 Depth=2
	btq	%r12, %r10
	jb	LBB6_17
LBB6_15:                                ##   in Loop: Header=BB6_6 Depth=2
	cmpb	$96, %r15b
	je	LBB6_17
## %bb.16:                              ##   in Loop: Header=BB6_6 Depth=2
	cmpb	$123, %r15b
	jb	LBB6_6
LBB6_17:                                ##   in Loop: Header=BB6_4 Depth=1
	movq	%rbx, (%r11)
	leaq	1(%rbx), %rcx
	movq	%rcx, 8(%r11)
	incq	%rax
	cmpq	%rdx, %rax
	jne	LBB6_4
## %bb.18:
	incq	%rbx
	movq	%rbx, %rcx
	movq	%rdx, %rax
	jmp	LBB6_20
LBB6_19:
	movq	$1230242563, (%rdi)             ## imm = 0x49540303
LBB6_20:
	movq	%rcx, 32(%rdi)
	jmp	LBB6_22
LBB6_23:
	testq	%rdx, %rdx
	je	LBB6_21
## %bb.24:
	xorl	%ebx, %ebx
LBB6_25:                                ## =>This Inner Loop Header: Depth=1
	movq	%rdx, %r15
	movq	%rdi, %r14
	callq	_rx__one_local
	testl	%eax, %eax
	je	LBB6_31
## %bb.26:                              ##   in Loop: Header=BB6_25 Depth=1
	incq	%rbx
	movq	%r15, %rdx
	cmpq	%rbx, %r15
	movq	%r14, %rdi
	jne	LBB6_25
## %bb.27:
	movq	%rdx, %rax
	jmp	LBB6_22
LBB6_28:
	cmpl	$1230242563, %eax               ## imm = 0x49540303
	je	LBB6_21
## %bb.32:
	andl	$-241, %eax
	cmpl	$1230242561, %eax               ## imm = 0x49540301
	jne	LBB6_34
## %bb.33:
	movl	$1230242562, (%rdi)             ## imm = 0x49540302
	jmp	LBB6_3
LBB6_31:
	movq	%rbx, %rax
	jmp	LBB6_22
LBB6_34:
	movabsq	$-41719430397, %rax             ## imm = 0xFFFFFFF649540303
	movq	%rax, (%rdi)
LBB6_21:
	xorl	%eax, %eax
LBB6_22:
	popq	%rbx
	popq	%r12
	popq	%r14
	popq	%r15
	popq	%rbp
	retq
	.cfi_endproc
                                        ## -- End function
	.p2align	4                               ## -- Begin function rx__one_local
_rx__one_local:                         ## @rx__one_local
	.cfi_startproc
## %bb.0:
	pushq	%rbp
	.cfi_def_cfa_offset 16
	.cfi_offset %rbp, -16
	movq	%rsp, %rbp
	.cfi_def_cfa_register %rbp
	subq	$32, %rsp
	movq	___stack_chk_guard@GOTPCREL(%rip), %rax
	movq	(%rax), %rax
	movq	%rax, -8(%rbp)
	xorps	%xmm0, %xmm0
	movaps	%xmm0, -32(%rbp)
	leaq	-32(%rbp), %rsi
	callq	_rx__next
	movq	___stack_chk_guard@GOTPCREL(%rip), %rcx
	movq	(%rcx), %rcx
	cmpq	-8(%rbp), %rcx
	jne	LBB7_2
## %bb.1:
	addq	$32, %rsp
	popq	%rbp
	retq
LBB7_2:
	callq	___stack_chk_fail
	.cfi_endproc
                                        ## -- End function
	.globl	_rx_next                        ## -- Begin function rx_next
	.p2align	4
_rx_next:                               ## @rx_next
	.cfi_startproc
## %bb.0:
	pushq	%rbp
	.cfi_def_cfa_offset 16
	.cfi_offset %rbp, -16
	movq	%rsp, %rbp
	.cfi_def_cfa_register %rbp
	popq	%rbp
	jmp	_rx__next                       ## TAILCALL
	.cfi_endproc
                                        ## -- End function
	.p2align	4                               ## -- Begin function rx__next
_rx__next:                              ## @rx__next
	.cfi_startproc
## %bb.0:
	pushq	%rbp
	.cfi_def_cfa_offset 16
	.cfi_offset %rbp, -16
	movq	%rsp, %rbp
	.cfi_def_cfa_register %rbp
	pushq	%rbx
	.cfi_offset %rbx, -24
	testq	%rsi, %rsi
	je	LBB9_22
## %bb.1:
	movl	(%rdi), %ecx
	xorl	%eax, %eax
	cmpl	$1230242562, %ecx               ## imm = 0x49540302
	jne	LBB9_2
LBB9_6:
	movq	24(%rdi), %rcx
	movq	32(%rdi), %r10
	cmpq	%rcx, %r10
	jbe	LBB9_7
LBB9_13:
	movq	$1230242563, (%rdi)             ## imm = 0x49540303
LBB9_21:
	popq	%rbx
	popq	%rbp
	retq
LBB9_7:
	movq	16(%rdi), %rdx
	movabsq	$128849019007, %r8              ## imm = 0x1E0000007F
LBB9_8:                                 ## =>This Loop Header: Depth=1
                                        ##     Child Loop BB9_10 Depth 2
	cmpq	%rcx, %r10
	jae	LBB9_13
## %bb.9:                               ##   in Loop: Header=BB9_8 Depth=1
	movq	%r10, %r9
	.p2align	4
LBB9_10:                                ##   Parent Loop BB9_8 Depth=1
                                        ## =>  This Inner Loop Header: Depth=2
	movzbl	(%rdx,%r9), %r10d
	leal	-58(%r10), %r11d
	cmpb	$-11, %r11b
	ja	LBB9_14
## %bb.11:                              ##   in Loop: Header=BB9_10 Depth=2
	andb	$-33, %r10b
	addb	$-71, %r10b
	cmpb	$-7, %r10b
	ja	LBB9_14
## %bb.12:                              ##   in Loop: Header=BB9_10 Depth=2
	incq	%r9
	cmpq	%r9, %rcx
	jne	LBB9_10
	jmp	LBB9_13
	.p2align	4
LBB9_14:                                ##   in Loop: Header=BB9_8 Depth=1
	leaq	1(%r9), %r10
	cmpq	%rcx, %r10
	jae	LBB9_20
## %bb.15:                              ##   in Loop: Header=BB9_8 Depth=1
	movzbl	1(%rdx,%r9), %r11d
	cmpb	$48, %r11b
	jb	LBB9_20
## %bb.16:                              ##   in Loop: Header=BB9_8 Depth=1
	movzbl	%r11b, %ebx
	addl	$-58, %ebx
	cmpl	$36, %ebx
	ja	LBB9_18
## %bb.17:                              ##   in Loop: Header=BB9_8 Depth=1
	btq	%rbx, %r8
	jb	LBB9_20
LBB9_18:                                ##   in Loop: Header=BB9_8 Depth=1
	cmpb	$96, %r11b
	je	LBB9_20
## %bb.19:                              ##   in Loop: Header=BB9_8 Depth=1
	cmpb	$123, %r11b
	jb	LBB9_8
LBB9_20:
	movq	%r9, (%rsi)
	incq	%r9
	movq	%r9, 8(%rsi)
	movq	%r9, 32(%rdi)
	movl	$1, %eax
	jmp	LBB9_21
LBB9_22:
	popq	%rbx
	popq	%rbp
	jmp	_rx__one_local                  ## TAILCALL
LBB9_2:
	cmpl	$1230242563, %ecx               ## imm = 0x49540303
	je	LBB9_21
## %bb.3:
	andl	$-241, %ecx
	cmpl	$1230242561, %ecx               ## imm = 0x49540301
	jne	LBB9_4
## %bb.5:
	movl	$1230242562, (%rdi)             ## imm = 0x49540302
	jmp	LBB9_6
LBB9_4:
	movabsq	$-41719430397, %rcx             ## imm = 0xFFFFFFF649540303
	movq	%rcx, (%rdi)
	jmp	LBB9_21
	.cfi_endproc
                                        ## -- End function
	.globl	_rx_next_pos                    ## -- Begin function rx_next_pos
	.p2align	4
_rx_next_pos:                           ## @rx_next_pos
	.cfi_startproc
## %bb.0:
	pushq	%rbp
	.cfi_def_cfa_offset 16
	.cfi_offset %rbp, -16
	movq	%rsp, %rbp
	.cfi_def_cfa_register %rbp
	leaq	1(%rdx), %rax
	popq	%rbp
	retq
	.cfi_endproc
                                        ## -- End function
	.globl	_rx_valid_upto                  ## -- Begin function rx_valid_upto
	.p2align	4
_rx_valid_upto:                         ## @rx_valid_upto
	.cfi_startproc
## %bb.0:
	pushq	%rbp
	.cfi_def_cfa_offset 16
	.cfi_offset %rbp, -16
	movq	%rsp, %rbp
	.cfi_def_cfa_register %rbp
	movq	%rsi, %rax
	popq	%rbp
	retq
	.cfi_endproc
                                        ## -- End function
	.section	__TEXT,__cstring,cstring_literals
L_.str:                                 ## @.str
	.asciz	"[[:xdigit:]](?!\\w)"

L_.str.1:                               ## @.str.1
	.asciz	"cover"

L_.str.2:                               ## @.str.2
	.asciz	"none"

L_.str.3:                               ## @.str.3
	.asciz	"unwrapped"

L_.str.4:                               ## @.str.4
	.asciz	"rx"

L_.str.5:                               ## @.str.5
	.asciz	"attempt-start"

L_.str.6:                               ## @.str.6
	.asciz	"byte-rate=default:1822fb973b95a4da"

L_.str.7:                               ## @.str.7
	.space	1

	.section	__DATA,__const
	.globl	_rx_info                        ## @rx_info
	.p2align	3, 0x0
_rx_info:
	.long	120                             ## 0x78
	.space	4
	.quad	4                               ## 0x4
	.long	0                               ## 0x0
	.long	1                               ## 0x1
	.long	0                               ## 0x0
	.long	0                               ## 0x0
	.long	1                               ## 0x1
	.space	4
	.quad	-1                              ## 0xffffffffffffffff
	.quad	-1                              ## 0xffffffffffffffff
	.quad	-1                              ## 0xffffffffffffffff
	.quad	0                               ## 0x0
	.quad	0                               ## 0x0
	.quad	0                               ## 0x0
	.long	0                               ## 0x0
	.long	0                               ## 0x0
	.quad	L_.str
	.quad	18                              ## 0x12
	.quad	0
	.quad	0
	.quad	L_.str.1
	.quad	L_.str.2
	.quad	L_.str.3
	.quad	L_.str.4
	.long	0                               ## 0x0
	.space	4
	.quad	L_.str.5
	.quad	0
	.long	0                               ## 0x0
	.space	4
	.quad	L_.str.6
	.quad	L_.str.7
	.quad	_rx_next
	.quad	_rx_next_n

	.section	__TEXT,__const
	.p2align	4, 0x0                          ## @rx__match.rx_anchored_byte_class
_rx__match.rx_anchored_byte_class:
	.ascii	"\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\001\001\001\001\001\001\001\001\001\001\000\000\000\000\000\000\000\001\001\001\001\001\001\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\000\000\000\000\002\000\001\001\001\001\001\001\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002"
	.space	133

	.p2align	1, 0x0                          ## @rx__match.rx_anchored_next_state
_rx__match.rx_anchored_next_state:
	.short	65535                           ## 0xffff
	.short	3                               ## 0x3
	.short	65535                           ## 0xffff
	.short	65535                           ## 0xffff
	.short	65535                           ## 0xffff
	.short	65535                           ## 0xffff

_rx__match.rx_anchored_is_accepting:    ## @rx__match.rx_anchored_is_accepting
	.ascii	"\000\000\000\001\001\001"

_rx__match.rx_anchored_is_accepting_by_class: ## @rx__match.rx_anchored_is_accepting_by_class
	.asciz	"\000\000\000\001\000"

.subsections_via_symbols
