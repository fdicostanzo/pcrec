	.file	"c0069.c"
	.text
	.globl	rx_search                       # -- Begin function rx_search
	.p2align	4
	.type	rx_search,@function
rx_search:                              # @rx_search
	.cfi_startproc
# %bb.0:
	xorl	%eax, %eax
	cmpq	%rsi, %rdx
	ja	.LBB0_17
# %bb.1:
	movabsq	$128849019007, %r9              # imm = 0x1E0000007F
	movq	%rdx, %r8
	cmpq	%rsi, %rdx
	jae	.LBB0_6
.LBB0_3:
	movq	%rdx, %r8
	.p2align	4
.LBB0_4:                                # =>This Inner Loop Header: Depth=1
	movzbl	(%rdi,%r8), %r10d
	addb	$-48, %r10b
	cmpb	$10, %r10b
	jb	.LBB0_6
# %bb.5:                                #   in Loop: Header=BB0_4 Depth=1
	incq	%r8
	cmpq	%r8, %rsi
	jne	.LBB0_4
	jmp	.LBB0_17
	.p2align	4
.LBB0_6:                                # =>This Inner Loop Header: Depth=1
	cmpq	%rsi, %r8
	jae	.LBB0_14
# %bb.7:                                #   in Loop: Header=BB0_6 Depth=1
	testq	%r8, %r8
	je	.LBB0_14
# %bb.8:                                #   in Loop: Header=BB0_6 Depth=1
	movzbl	-1(%rdi,%r8), %r10d
	cmpb	$48, %r10b
	jb	.LBB0_14
# %bb.9:                                #   in Loop: Header=BB0_6 Depth=1
	movzbl	%r10b, %r11d
	addl	$-58, %r11d
	cmpl	$36, %r11d
	ja	.LBB0_11
# %bb.10:                               #   in Loop: Header=BB0_6 Depth=1
	btq	%r11, %r9
	jb	.LBB0_14
.LBB0_11:                               #   in Loop: Header=BB0_6 Depth=1
	cmpb	$96, %r10b
	je	.LBB0_14
# %bb.12:                               #   in Loop: Header=BB0_6 Depth=1
	cmpb	$122, %r10b
	ja	.LBB0_14
# %bb.13:                               #   in Loop: Header=BB0_6 Depth=1
	incq	%r8
	movq	%r8, %rdx
	cmpq	%rsi, %rdx
	jb	.LBB0_3
	jmp	.LBB0_6
.LBB0_14:
	cmpq	%rsi, %r8
	cmovaeq	%rsi, %r8
	cmpq	%rsi, %rdx
	jae	.LBB0_17
# %bb.15:
	movl	$1, %eax
	testq	%rcx, %rcx
	je	.LBB0_17
# %bb.16:
	movq	%r8, (%rcx)
	incq	%r8
	movq	%r8, 8(%rcx)
.LBB0_17:
	retq
.Lfunc_end0:
	.size	rx_search, .Lfunc_end0-rx_search
	.cfi_endproc
                                        # -- End function
	.globl	rx_match                        # -- Begin function rx_match
	.p2align	4
	.type	rx_match,@function
rx_match:                               # @rx_match
	.cfi_startproc
# %bb.0:
	pushq	%rbx
	.cfi_def_cfa_offset 16
	.cfi_offset %rbx, -16
	movq	8(%rdi), %rdx
	movq	16(%rdi), %rcx
	movq	$-1, %rax
	cmpq	%rdx, %rcx
	ja	.LBB1_17
# %bb.1:
	movq	(%rdi), %rax
	testq	%rcx, %rcx
	je	.LBB1_2
# %bb.3:
	movzbl	-1(%rax,%rcx), %esi
	leaq	rx__match.rx_anchored_byte_class(%rip), %rdi
	movzbl	(%rsi,%rdi), %esi
	leaq	rx__match.rx_anchored_seed_state(%rip), %rdi
	movzwl	(%rdi,%rsi,2), %esi
	jmp	.LBB1_4
.LBB1_2:
	xorl	%esi, %esi
.LBB1_4:
	movq	$-1, %rdi
	movq	%rcx, %r8
	cmpl	$7, %esi
	ja	.LBB1_9
.LBB1_5:
	leaq	rx__match.rx_anchored_is_accepting(%rip), %r9
	leaq	rx__match.rx_anchored_byte_class(%rip), %r10
	leaq	rx__match.rx_anchored_next_state(%rip), %r11
	.p2align	4
.LBB1_6:                                # =>This Inner Loop Header: Depth=1
	movl	%esi, %ebx
	cmpb	$0, (%rbx,%r9)
	cmovneq	%r8, %rdi
	cmpq	%rdx, %r8
	jae	.LBB1_16
# %bb.7:                                #   in Loop: Header=BB1_6 Depth=1
	movzbl	(%rax,%r8), %ebx
	incq	%r8
	movzbl	(%rbx,%r10), %ebx
	addl	%ebx, %esi
	movzwl	(%r11,%rsi,2), %esi
	cmpl	$8, %esi
	jb	.LBB1_6
# %bb.8:
	cmpl	$65535, %esi                    # imm = 0xFFFF
	je	.LBB1_16
.LBB1_9:
	cmpl	$8, %esi
	jne	.LBB1_5
# %bb.10:
	cmpq	%rdx, %r8
	jae	.LBB1_5
# %bb.11:
	movzbl	(%rax,%r8), %r9d
	addb	$-97, %r9b
	cmpb	$25, %r9b
	ja	.LBB1_5
# %bb.12:
	leaq	-1(%rdx), %r9
	.p2align	4
.LBB1_13:                               # =>This Inner Loop Header: Depth=1
	cmpq	%r8, %r9
	je	.LBB1_14
# %bb.15:                               #   in Loop: Header=BB1_13 Depth=1
	movzbl	1(%rax,%r8), %r10d
	incq	%r8
	addb	$-97, %r10b
	cmpb	$26, %r10b
	jb	.LBB1_13
	jmp	.LBB1_5
.LBB1_16:
	movq	%rdi, %rax
	subq	%rcx, %rax
	cmpq	$-1, %rdi
	cmoveq	%rdi, %rax
.LBB1_17:
	popq	%rbx
	.cfi_def_cfa_offset 8
	retq
.LBB1_14:
	.cfi_def_cfa_offset 16
	movq	%rdx, %r8
	jmp	.LBB1_5
.Lfunc_end1:
	.size	rx_match, .Lfunc_end1-rx_match
	.cfi_endproc
                                        # -- End function
	.globl	rx_match_caps                   # -- Begin function rx_match_caps
	.p2align	4
	.type	rx_match_caps,@function
rx_match_caps:                          # @rx_match_caps
	.cfi_startproc
# %bb.0:
	jmp	rx__match_caps                  # TAILCALL
.Lfunc_end2:
	.size	rx_match_caps, .Lfunc_end2-rx_match_caps
	.cfi_endproc
                                        # -- End function
	.p2align	4                               # -- Begin function rx__match_caps
	.type	rx__match_caps,@function
rx__match_caps:                         # @rx__match_caps
	.cfi_startproc
# %bb.0:
	pushq	%rbp
	.cfi_def_cfa_offset 16
	pushq	%r15
	.cfi_def_cfa_offset 24
	pushq	%r14
	.cfi_def_cfa_offset 32
	pushq	%rbx
	.cfi_def_cfa_offset 40
	.cfi_offset %rbx, -40
	.cfi_offset %r14, -32
	.cfi_offset %r15, -24
	.cfi_offset %rbp, -16
	movq	8(%rdi), %rdx
	movq	16(%rdi), %rcx
	movq	$-1, %rax
	cmpq	%rdx, %rcx
	ja	.LBB3_20
# %bb.1:
	movq	(%rdi), %rax
	testq	%rcx, %rcx
	je	.LBB3_3
# %bb.2:
	movzbl	-1(%rax,%rcx), %r8d
	leaq	rx__match.rx_anchored_byte_class(%rip), %r9
	movzbl	(%r8,%r9), %r8d
	leaq	rx__match.rx_anchored_seed_state(%rip), %r9
	movzwl	(%r9,%r8,2), %r9d
	jmp	.LBB3_4
.LBB3_3:
	xorl	%r9d, %r9d
.LBB3_4:
	movq	$-1, %r8
	movq	%rcx, %r10
	cmpl	$7, %r9d
	ja	.LBB3_9
.LBB3_5:
	leaq	rx__match.rx_anchored_is_accepting(%rip), %r11
	leaq	rx__match.rx_anchored_byte_class(%rip), %rbx
	leaq	rx__match.rx_anchored_next_state(%rip), %r14
	.p2align	4
.LBB3_6:                                # =>This Inner Loop Header: Depth=1
	movl	%r9d, %r15d
	cmpb	$0, (%r15,%r11)
	cmovneq	%r10, %r8
	cmpq	%rdx, %r10
	jae	.LBB3_15
# %bb.7:                                #   in Loop: Header=BB3_6 Depth=1
	movzbl	(%rax,%r10), %r15d
	incq	%r10
	movzbl	(%r15,%rbx), %ebp
	addl	%ebp, %r9d
	movzwl	(%r14,%r9,2), %r9d
	cmpl	$8, %r9d
	jb	.LBB3_6
# %bb.8:
	cmpl	$65535, %r9d                    # imm = 0xFFFF
	je	.LBB3_15
.LBB3_9:
	cmpl	$8, %r9d
	jne	.LBB3_5
# %bb.10:
	cmpq	%rdx, %r10
	jae	.LBB3_5
# %bb.11:
	movzbl	(%rax,%r10), %r11d
	addb	$-97, %r11b
	cmpb	$25, %r11b
	ja	.LBB3_5
# %bb.12:
	leaq	-1(%rdx), %r11
	.p2align	4
.LBB3_13:                               # =>This Inner Loop Header: Depth=1
	cmpq	%r10, %r11
	je	.LBB3_21
# %bb.14:                               #   in Loop: Header=BB3_13 Depth=1
	movzbl	1(%rax,%r10), %ebx
	incq	%r10
	addb	$-97, %bl
	cmpb	$26, %bl
	jb	.LBB3_13
	jmp	.LBB3_5
.LBB3_15:
	movq	%r8, %rax
	subq	%rcx, %rax
	cmpq	$-1, %r8
	cmovneq	%rax, %r8
	testq	%rsi, %rsi
	je	.LBB3_19
# %bb.16:
	testq	%r8, %r8
	js	.LBB3_19
# %bb.17:
	movq	%rcx, (%rsi)
	addq	16(%rdi), %r8
	movq	%r8, 8(%rsi)
	jmp	.LBB3_20
.LBB3_19:
	movq	%r8, %rax
.LBB3_20:
	popq	%rbx
	.cfi_def_cfa_offset 32
	popq	%r14
	.cfi_def_cfa_offset 24
	popq	%r15
	.cfi_def_cfa_offset 16
	popq	%rbp
	.cfi_def_cfa_offset 8
	retq
.LBB3_21:
	.cfi_def_cfa_offset 40
	movq	%rdx, %r10
	jmp	.LBB3_5
.Lfunc_end3:
	.size	rx__match_caps, .Lfunc_end3-rx__match_caps
	.cfi_endproc
                                        # -- End function
	.globl	rx_search_in                    # -- Begin function rx_search_in
	.p2align	4
	.type	rx_search_in,@function
rx_search_in:                           # @rx_search_in
	.cfi_startproc
# %bb.0:
	xorl	%eax, %eax
	cmpq	%rsi, %rdx
	ja	.LBB4_17
# %bb.1:
	movabsq	$128849019007, %r9              # imm = 0x1E0000007F
	movq	%rdx, %r8
	cmpq	%rsi, %rdx
	jae	.LBB4_6
.LBB4_3:
	movq	%rdx, %r8
	.p2align	4
.LBB4_4:                                # =>This Inner Loop Header: Depth=1
	movzbl	(%rdi,%r8), %r10d
	addb	$-48, %r10b
	cmpb	$10, %r10b
	jb	.LBB4_6
# %bb.5:                                #   in Loop: Header=BB4_4 Depth=1
	incq	%r8
	cmpq	%r8, %rsi
	jne	.LBB4_4
	jmp	.LBB4_17
	.p2align	4
.LBB4_6:                                # =>This Inner Loop Header: Depth=1
	cmpq	%rsi, %r8
	jae	.LBB4_14
# %bb.7:                                #   in Loop: Header=BB4_6 Depth=1
	testq	%r8, %r8
	je	.LBB4_14
# %bb.8:                                #   in Loop: Header=BB4_6 Depth=1
	movzbl	-1(%rdi,%r8), %r10d
	cmpb	$48, %r10b
	jb	.LBB4_14
# %bb.9:                                #   in Loop: Header=BB4_6 Depth=1
	movzbl	%r10b, %r11d
	addl	$-58, %r11d
	cmpl	$36, %r11d
	ja	.LBB4_11
# %bb.10:                               #   in Loop: Header=BB4_6 Depth=1
	btq	%r11, %r9
	jb	.LBB4_14
.LBB4_11:                               #   in Loop: Header=BB4_6 Depth=1
	cmpb	$96, %r10b
	je	.LBB4_14
# %bb.12:                               #   in Loop: Header=BB4_6 Depth=1
	cmpb	$122, %r10b
	ja	.LBB4_14
# %bb.13:                               #   in Loop: Header=BB4_6 Depth=1
	incq	%r8
	movq	%r8, %rdx
	cmpq	%rsi, %rdx
	jb	.LBB4_3
	jmp	.LBB4_6
.LBB4_14:
	cmpq	%rsi, %r8
	cmovaeq	%rsi, %r8
	cmpq	%rsi, %rdx
	jae	.LBB4_17
# %bb.15:
	movl	$1, %eax
	testq	%rcx, %rcx
	je	.LBB4_17
# %bb.16:
	movq	%r8, (%rcx)
	incq	%r8
	movq	%r8, 8(%rcx)
.LBB4_17:
	retq
.Lfunc_end4:
	.size	rx_search_in, .Lfunc_end4-rx_search_in
	.cfi_endproc
                                        # -- End function
	.globl	rx_match_in                     # -- Begin function rx_match_in
	.p2align	4
	.type	rx_match_in,@function
rx_match_in:                            # @rx_match_in
	.cfi_startproc
# %bb.0:
	pushq	%rbx
	.cfi_def_cfa_offset 16
	.cfi_offset %rbx, -16
	movq	8(%rdi), %rdx
	movq	16(%rdi), %rcx
	movq	$-1, %rax
	cmpq	%rdx, %rcx
	ja	.LBB5_17
# %bb.1:
	movq	(%rdi), %rax
	testq	%rcx, %rcx
	je	.LBB5_2
# %bb.3:
	movzbl	-1(%rax,%rcx), %esi
	leaq	rx__match.rx_anchored_byte_class(%rip), %rdi
	movzbl	(%rsi,%rdi), %esi
	leaq	rx__match.rx_anchored_seed_state(%rip), %rdi
	movzwl	(%rdi,%rsi,2), %esi
	jmp	.LBB5_4
.LBB5_2:
	xorl	%esi, %esi
.LBB5_4:
	movq	$-1, %rdi
	movq	%rcx, %r8
	cmpl	$7, %esi
	ja	.LBB5_9
.LBB5_5:
	leaq	rx__match.rx_anchored_is_accepting(%rip), %r9
	leaq	rx__match.rx_anchored_byte_class(%rip), %r10
	leaq	rx__match.rx_anchored_next_state(%rip), %r11
	.p2align	4
.LBB5_6:                                # =>This Inner Loop Header: Depth=1
	movl	%esi, %ebx
	cmpb	$0, (%rbx,%r9)
	cmovneq	%r8, %rdi
	cmpq	%rdx, %r8
	jae	.LBB5_16
# %bb.7:                                #   in Loop: Header=BB5_6 Depth=1
	movzbl	(%rax,%r8), %ebx
	incq	%r8
	movzbl	(%rbx,%r10), %ebx
	addl	%ebx, %esi
	movzwl	(%r11,%rsi,2), %esi
	cmpl	$8, %esi
	jb	.LBB5_6
# %bb.8:
	cmpl	$65535, %esi                    # imm = 0xFFFF
	je	.LBB5_16
.LBB5_9:
	cmpl	$8, %esi
	jne	.LBB5_5
# %bb.10:
	cmpq	%rdx, %r8
	jae	.LBB5_5
# %bb.11:
	movzbl	(%rax,%r8), %r9d
	addb	$-97, %r9b
	cmpb	$25, %r9b
	ja	.LBB5_5
# %bb.12:
	leaq	-1(%rdx), %r9
	.p2align	4
.LBB5_13:                               # =>This Inner Loop Header: Depth=1
	cmpq	%r8, %r9
	je	.LBB5_14
# %bb.15:                               #   in Loop: Header=BB5_13 Depth=1
	movzbl	1(%rax,%r8), %r10d
	incq	%r8
	addb	$-97, %r10b
	cmpb	$26, %r10b
	jb	.LBB5_13
	jmp	.LBB5_5
.LBB5_16:
	movq	%rdi, %rax
	subq	%rcx, %rax
	cmpq	$-1, %rdi
	cmoveq	%rdi, %rax
.LBB5_17:
	popq	%rbx
	.cfi_def_cfa_offset 8
	retq
.LBB5_14:
	.cfi_def_cfa_offset 16
	movq	%rdx, %r8
	jmp	.LBB5_5
.Lfunc_end5:
	.size	rx_match_in, .Lfunc_end5-rx_match_in
	.cfi_endproc
                                        # -- End function
	.globl	rx_match_caps_in                # -- Begin function rx_match_caps_in
	.p2align	4
	.type	rx_match_caps_in,@function
rx_match_caps_in:                       # @rx_match_caps_in
	.cfi_startproc
# %bb.0:
	jmp	rx__match_caps                  # TAILCALL
.Lfunc_end6:
	.size	rx_match_caps_in, .Lfunc_end6-rx_match_caps_in
	.cfi_endproc
                                        # -- End function
	.globl	rx_next_n                       # -- Begin function rx_next_n
	.p2align	4
	.type	rx_next_n,@function
rx_next_n:                              # @rx_next_n
	.cfi_startproc
# %bb.0:
	pushq	%rbp
	.cfi_def_cfa_offset 16
	pushq	%r15
	.cfi_def_cfa_offset 24
	pushq	%r14
	.cfi_def_cfa_offset 32
	pushq	%rbx
	.cfi_def_cfa_offset 40
	pushq	%rax
	.cfi_def_cfa_offset 48
	.cfi_offset %rbx, -40
	.cfi_offset %r14, -32
	.cfi_offset %r15, -24
	.cfi_offset %rbp, -16
	testq	%rsi, %rsi
	je	.LBB7_24
# %bb.1:
	testq	%rdx, %rdx
	je	.LBB7_22
# %bb.2:
	movl	(%rdi), %eax
	cmpl	$1230242562, %eax               # imm = 0x49540302
	jne	.LBB7_29
.LBB7_3:
	movq	16(%rdi), %r8
	movq	24(%rdi), %r9
	movq	32(%rdi), %rcx
	xorl	%eax, %eax
	movabsq	$128849019007, %r10             # imm = 0x1E0000007F
.LBB7_4:                                # =>This Loop Header: Depth=1
                                        #     Child Loop BB7_7 Depth 2
                                        #     Child Loop BB7_9 Depth 2
	cmpq	%r9, %rcx
	ja	.LBB7_20
# %bb.5:                                #   in Loop: Header=BB7_4 Depth=1
	movq	%rax, %r11
	shlq	$4, %r11
	addq	%rsi, %r11
	movq	%rcx, %r14
	movq	%rcx, %rbx
	cmpq	%r9, %r14
	jae	.LBB7_9
.LBB7_6:                                #   in Loop: Header=BB7_4 Depth=1
	movq	%r14, %rbx
	.p2align	4
.LBB7_7:                                #   Parent Loop BB7_4 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	movzbl	(%r8,%rbx), %ebp
	addb	$-48, %bpl
	cmpb	$10, %bpl
	jb	.LBB7_9
# %bb.8:                                #   in Loop: Header=BB7_7 Depth=2
	incq	%rbx
	cmpq	%rbx, %r9
	jne	.LBB7_7
	jmp	.LBB7_20
	.p2align	4
.LBB7_9:                                #   Parent Loop BB7_4 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	cmpq	%r9, %rbx
	jae	.LBB7_17
# %bb.10:                               #   in Loop: Header=BB7_9 Depth=2
	testq	%rbx, %rbx
	je	.LBB7_17
# %bb.11:                               #   in Loop: Header=BB7_9 Depth=2
	movzbl	-1(%r8,%rbx), %ebp
	cmpb	$48, %bpl
	jb	.LBB7_17
# %bb.12:                               #   in Loop: Header=BB7_9 Depth=2
	movzbl	%bpl, %r15d
	addl	$-58, %r15d
	cmpl	$36, %r15d
	ja	.LBB7_14
# %bb.13:                               #   in Loop: Header=BB7_9 Depth=2
	btq	%r15, %r10
	jb	.LBB7_17
.LBB7_14:                               #   in Loop: Header=BB7_9 Depth=2
	cmpb	$96, %bpl
	je	.LBB7_17
# %bb.15:                               #   in Loop: Header=BB7_9 Depth=2
	cmpb	$122, %bpl
	ja	.LBB7_17
# %bb.16:                               #   in Loop: Header=BB7_9 Depth=2
	incq	%rbx
	movq	%rbx, %r14
	cmpq	%r9, %r14
	jb	.LBB7_6
	jmp	.LBB7_9
	.p2align	4
.LBB7_17:                               #   in Loop: Header=BB7_4 Depth=1
	cmpq	%r9, %r14
	jae	.LBB7_20
# %bb.18:                               #   in Loop: Header=BB7_4 Depth=1
	cmpq	%r9, %rbx
	cmovaeq	%r9, %rbx
	movq	%rbx, (%r11)
	movq	%rbx, %rcx
	incq	%rcx
	movq	%rcx, 8(%r11)
	incq	%rax
	cmpq	%rdx, %rax
	jne	.LBB7_4
# %bb.19:
	movq	%rdx, %rax
	jmp	.LBB7_21
.LBB7_20:
	movq	$1230242563, (%rdi)             # imm = 0x49540303
.LBB7_21:
	movq	%rcx, 32(%rdi)
	jmp	.LBB7_23
.LBB7_24:
	testq	%rdx, %rdx
	je	.LBB7_22
# %bb.25:
	xorl	%ebx, %ebx
.LBB7_26:                               # =>This Inner Loop Header: Depth=1
	movq	%rdx, %r15
	movq	%rdi, %r14
	callq	rx__one_local
	testl	%eax, %eax
	je	.LBB7_32
# %bb.27:                               #   in Loop: Header=BB7_26 Depth=1
	incq	%rbx
	movq	%r15, %rdx
	cmpq	%rbx, %r15
	movq	%r14, %rdi
	jne	.LBB7_26
# %bb.28:
	movq	%rdx, %rax
	jmp	.LBB7_23
.LBB7_29:
	cmpl	$1230242563, %eax               # imm = 0x49540303
	je	.LBB7_22
# %bb.33:
	andl	$-241, %eax
	cmpl	$1230242561, %eax               # imm = 0x49540301
	jne	.LBB7_35
# %bb.34:
	movl	$1230242562, (%rdi)             # imm = 0x49540302
	jmp	.LBB7_3
.LBB7_32:
	movq	%rbx, %rax
	jmp	.LBB7_23
.LBB7_35:
	movabsq	$-41719430397, %rax             # imm = 0xFFFFFFF649540303
	movq	%rax, (%rdi)
.LBB7_22:
	xorl	%eax, %eax
.LBB7_23:
	addq	$8, %rsp
	.cfi_def_cfa_offset 40
	popq	%rbx
	.cfi_def_cfa_offset 32
	popq	%r14
	.cfi_def_cfa_offset 24
	popq	%r15
	.cfi_def_cfa_offset 16
	popq	%rbp
	.cfi_def_cfa_offset 8
	retq
.Lfunc_end7:
	.size	rx_next_n, .Lfunc_end7-rx_next_n
	.cfi_endproc
                                        # -- End function
	.p2align	4                               # -- Begin function rx__one_local
	.type	rx__one_local,@function
rx__one_local:                          # @rx__one_local
	.cfi_startproc
# %bb.0:
	subq	$24, %rsp
	.cfi_def_cfa_offset 32
	xorps	%xmm0, %xmm0
	movaps	%xmm0, (%rsp)
	movq	%rsp, %rsi
	callq	rx__next
	addq	$24, %rsp
	.cfi_def_cfa_offset 8
	retq
.Lfunc_end8:
	.size	rx__one_local, .Lfunc_end8-rx__one_local
	.cfi_endproc
                                        # -- End function
	.globl	rx_next                         # -- Begin function rx_next
	.p2align	4
	.type	rx_next,@function
rx_next:                                # @rx_next
	.cfi_startproc
# %bb.0:
	jmp	rx__next                        # TAILCALL
.Lfunc_end9:
	.size	rx_next, .Lfunc_end9-rx_next
	.cfi_endproc
                                        # -- End function
	.p2align	4                               # -- Begin function rx__next
	.type	rx__next,@function
rx__next:                               # @rx__next
	.cfi_startproc
# %bb.0:
	pushq	%rbx
	.cfi_def_cfa_offset 16
	.cfi_offset %rbx, -16
	testq	%rsi, %rsi
	je	.LBB10_24
# %bb.1:
	movl	(%rdi), %ecx
	xorl	%eax, %eax
	cmpl	$1230242562, %ecx               # imm = 0x49540302
	jne	.LBB10_2
.LBB10_6:
	movq	24(%rdi), %rcx
	movq	32(%rdi), %r8
	cmpq	%rcx, %r8
	ja	.LBB10_12
# %bb.7:
	movq	16(%rdi), %r9
	movabsq	$128849019007, %r10             # imm = 0x1E0000007F
	movq	%r8, %rdx
	cmpq	%rcx, %r8
	jae	.LBB10_13
.LBB10_9:
	movq	%r8, %rdx
	.p2align	4
.LBB10_10:                              # =>This Inner Loop Header: Depth=1
	movzbl	(%r9,%rdx), %r11d
	addb	$-48, %r11b
	cmpb	$10, %r11b
	jb	.LBB10_13
# %bb.11:                               #   in Loop: Header=BB10_10 Depth=1
	incq	%rdx
	cmpq	%rdx, %rcx
	jne	.LBB10_10
	jmp	.LBB10_12
	.p2align	4
.LBB10_13:                              # =>This Inner Loop Header: Depth=1
	cmpq	%rcx, %rdx
	jae	.LBB10_21
# %bb.14:                               #   in Loop: Header=BB10_13 Depth=1
	testq	%rdx, %rdx
	je	.LBB10_21
# %bb.15:                               #   in Loop: Header=BB10_13 Depth=1
	movzbl	-1(%r9,%rdx), %r11d
	cmpb	$48, %r11b
	jb	.LBB10_21
# %bb.16:                               #   in Loop: Header=BB10_13 Depth=1
	movzbl	%r11b, %ebx
	addl	$-58, %ebx
	cmpl	$36, %ebx
	ja	.LBB10_18
# %bb.17:                               #   in Loop: Header=BB10_13 Depth=1
	btq	%rbx, %r10
	jb	.LBB10_21
.LBB10_18:                              #   in Loop: Header=BB10_13 Depth=1
	cmpb	$96, %r11b
	je	.LBB10_21
# %bb.19:                               #   in Loop: Header=BB10_13 Depth=1
	cmpb	$122, %r11b
	ja	.LBB10_21
# %bb.20:                               #   in Loop: Header=BB10_13 Depth=1
	incq	%rdx
	movq	%rdx, %r8
	cmpq	%rcx, %r8
	jb	.LBB10_9
	jmp	.LBB10_13
.LBB10_21:
	cmpq	%rcx, %r8
	jae	.LBB10_12
# %bb.22:
	cmpq	%rcx, %rdx
	cmovbq	%rdx, %rcx
	movq	%rcx, (%rsi)
	incq	%rcx
	movq	%rcx, 8(%rsi)
	movq	%rcx, 32(%rdi)
	movl	$1, %eax
.LBB10_23:
	popq	%rbx
	.cfi_def_cfa_offset 8
	retq
.LBB10_12:
	.cfi_def_cfa_offset 16
	movq	$1230242563, (%rdi)             # imm = 0x49540303
	popq	%rbx
	.cfi_def_cfa_offset 8
	retq
.LBB10_24:
	.cfi_def_cfa_offset 16
	popq	%rbx
	.cfi_def_cfa_offset 8
	jmp	rx__one_local                   # TAILCALL
.LBB10_2:
	.cfi_def_cfa_offset 16
	cmpl	$1230242563, %ecx               # imm = 0x49540303
	je	.LBB10_23
# %bb.3:
	andl	$-241, %ecx
	cmpl	$1230242561, %ecx               # imm = 0x49540301
	jne	.LBB10_4
# %bb.5:
	movl	$1230242562, (%rdi)             # imm = 0x49540302
	jmp	.LBB10_6
.LBB10_4:
	movabsq	$-41719430397, %rcx             # imm = 0xFFFFFFF649540303
	movq	%rcx, (%rdi)
	popq	%rbx
	.cfi_def_cfa_offset 8
	retq
.Lfunc_end10:
	.size	rx__next, .Lfunc_end10-rx__next
	.cfi_endproc
                                        # -- End function
	.globl	rx_next_pos                     # -- Begin function rx_next_pos
	.p2align	4
	.type	rx_next_pos,@function
rx_next_pos:                            # @rx_next_pos
	.cfi_startproc
# %bb.0:
	leaq	1(%rdx), %rax
	retq
.Lfunc_end11:
	.size	rx_next_pos, .Lfunc_end11-rx_next_pos
	.cfi_endproc
                                        # -- End function
	.globl	rx_valid_upto                   # -- Begin function rx_valid_upto
	.p2align	4
	.type	rx_valid_upto,@function
rx_valid_upto:                          # @rx_valid_upto
	.cfi_startproc
# %bb.0:
	movq	%rsi, %rax
	retq
.Lfunc_end12:
	.size	rx_valid_upto, .Lfunc_end12-rx_valid_upto
	.cfi_endproc
                                        # -- End function
	.type	.L.str,@object                  # @.str
	.section	.rodata.str1.1,"aMS",@progbits,1
.L.str:
	.asciz	"[a-z]*\\b[0-9]"
	.size	.L.str, 14

	.type	.L.str.1,@object                # @.str.1
.L.str.1:
	.asciz	"cover"
	.size	.L.str.1, 6

	.type	.L.str.2,@object                # @.str.2
.L.str.2:
	.asciz	"none"
	.size	.L.str.2, 5

	.type	.L.str.3,@object                # @.str.3
.L.str.3:
	.asciz	"unwrapped"
	.size	.L.str.3, 10

	.type	.L.str.4,@object                # @.str.4
.L.str.4:
	.asciz	"rx"
	.size	.L.str.4, 3

	.type	.L.str.5,@object                # @.str.5
.L.str.5:
	.asciz	"attempt-start"
	.size	.L.str.5, 14

	.type	.L.str.6,@object                # @.str.6
.L.str.6:
	.asciz	"byte-rate=default:1822fb973b95a4da"
	.size	.L.str.6, 35

	.type	.L.str.7,@object                # @.str.7
.L.str.7:
	.zero	1
	.size	.L.str.7, 1

	.type	rx_info,@object                 # @rx_info
	.section	.data.rel.ro,"aw",@progbits
	.globl	rx_info
	.p2align	3, 0x0
rx_info:
	.long	121                             # 0x79
	.zero	4
	.quad	0                               # 0x0
	.long	0                               # 0x0
	.long	1                               # 0x1
	.long	0                               # 0x0
	.long	0                               # 0x0
	.long	1                               # 0x1
	.zero	4
	.quad	-1                              # 0xffffffffffffffff
	.quad	-1                              # 0xffffffffffffffff
	.quad	-1                              # 0xffffffffffffffff
	.quad	0                               # 0x0
	.quad	0                               # 0x0
	.quad	0                               # 0x0
	.long	0                               # 0x0
	.long	0                               # 0x0
	.quad	.L.str
	.quad	13                              # 0xd
	.quad	0
	.quad	0
	.quad	.L.str.1
	.quad	.L.str.2
	.quad	.L.str.3
	.quad	.L.str.4
	.long	0                               # 0x0
	.zero	4
	.quad	.L.str.5
	.quad	0
	.long	0                               # 0x0
	.zero	4
	.quad	.L.str.6
	.quad	.L.str.7
	.quad	rx_next
	.quad	rx_next_n
	.size	rx_info, 224

	.type	rx__match.rx_anchored_byte_class,@object # @rx__match.rx_anchored_byte_class
	.section	.rodata,"a",@progbits
	.p2align	4, 0x0
rx__match.rx_anchored_byte_class:
	.ascii	"\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\001\001\001\001\001\001\001\001\001\001\000\000\000\000\000\000\000\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\002\000\000\000\000\002\000\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003\003"
	.zero	133
	.size	rx__match.rx_anchored_byte_class, 256

	.type	rx__match.rx_anchored_next_state,@object # @rx__match.rx_anchored_next_state
	.p2align	4, 0x0
rx__match.rx_anchored_next_state:
	.short	65535                           # 0xffff
	.short	4                               # 0x4
	.short	65535                           # 0xffff
	.short	8                               # 0x8
	.short	65535                           # 0xffff
	.short	65535                           # 0xffff
	.short	65535                           # 0xffff
	.short	65535                           # 0xffff
	.short	65535                           # 0xffff
	.short	65535                           # 0xffff
	.short	65535                           # 0xffff
	.short	8                               # 0x8
	.size	rx__match.rx_anchored_next_state, 24

	.type	rx__match.rx_anchored_is_accepting,@object # @rx__match.rx_anchored_is_accepting
rx__match.rx_anchored_is_accepting:
	.asciz	"\000\000\000\000\001\001\001\001\000\000\000"
	.size	rx__match.rx_anchored_is_accepting, 12

	.type	rx__match.rx_anchored_seed_state,@object # @rx__match.rx_anchored_seed_state
	.section	.rodata.cst8,"aM",@progbits,8
	.p2align	1, 0x0
rx__match.rx_anchored_seed_state:
	.short	0                               # 0x0
	.short	8                               # 0x8
	.short	8                               # 0x8
	.short	8                               # 0x8
	.size	rx__match.rx_anchored_seed_state, 8

	.ident	"Apple clang version 21.0.0 (clang-2100.1.1.101)"
	.section	".note.GNU-stack","",@progbits
	.addrsig
	.addrsig_sym rx_next_n
	.addrsig_sym rx_next
