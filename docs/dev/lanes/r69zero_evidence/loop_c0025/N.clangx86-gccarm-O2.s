	.file	"c0025.N.c"
	.text
	.globl	rx_search                       # -- Begin function rx_search
	.p2align	4
	.type	rx_search,@function
rx_search:                              # @rx_search
	.cfi_startproc
# %bb.0:
	xorl	%eax, %eax
	cmpq	%rsi, %rdx
	ja	.LBB0_8
# %bb.1:
	jae	.LBB0_8
# %bb.2:
	leaq	(%rdi,%rsi), %r8
	.p2align	4
.LBB0_3:                                # =>This Inner Loop Header: Depth=1
	movzbl	(%rdi,%rdx), %r9d
	addb	$-123, %r9b
	cmpb	$-27, %r9b
	ja	.LBB0_5
# %bb.4:                                #   in Loop: Header=BB0_3 Depth=1
	leaq	(%rdi,%rdx), %r9
	incq	%r9
	incq	%rdx
	cmpq	%r8, %r9
	jb	.LBB0_3
.LBB0_8:
	retq
.LBB0_5:
	cmpq	%rsi, %rdx
	cmovbq	%rdx, %rsi
	jae	.LBB0_8
# %bb.6:
	movl	$1, %eax
	testq	%rcx, %rcx
	je	.LBB0_8
# %bb.7:
	movq	%rsi, (%rcx)
	incq	%rsi
	movq	%rsi, 8(%rcx)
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
	movq	8(%rdi), %rdx
	movq	16(%rdi), %rcx
	movq	$-1, %rax
	cmpq	%rdx, %rcx
	ja	.LBB1_5
# %bb.1:
	pushq	%rbx
	.cfi_def_cfa_offset 16
	.cfi_offset %rbx, -16
	movq	(%rdi), %rax
	xorl	%edi, %edi
	movq	$-1, %rsi
	leaq	rx__match.rx_anchored_is_accepting(%rip), %r8
	leaq	rx__match.rx_anchored_byte_class(%rip), %r9
	leaq	rx__match.rx_anchored_next_state(%rip), %r10
	movq	%rcx, %r11
	.p2align	4
.LBB1_2:                                # =>This Inner Loop Header: Depth=1
	movl	%edi, %ebx
	cmpb	$0, (%rbx,%r8)
	cmovneq	%r11, %rsi
	cmpq	%r11, %rdx
	je	.LBB1_4
# %bb.3:                                #   in Loop: Header=BB1_2 Depth=1
	movzbl	(%rax,%r11), %ebx
	incq	%r11
	movzbl	(%rbx,%r9), %ebx
	addl	%ebx, %edi
	movzwl	(%r10,%rdi,2), %edi
	cmpl	$65535, %edi                    # imm = 0xFFFF
	jne	.LBB1_2
.LBB1_4:
	movq	%rsi, %rax
	subq	%rcx, %rax
	cmpq	$-1, %rsi
	cmoveq	%rsi, %rax
	popq	%rbx
	.cfi_def_cfa_offset 8
	.cfi_restore %rbx
.LBB1_5:
	retq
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
	movq	8(%rdi), %r8
	movq	16(%rdi), %rcx
	movq	$-1, %rax
	cmpq	%r8, %rcx
	ja	.LBB2_10
# %bb.1:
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
	movq	(%rdi), %rax
	xorl	%r9d, %r9d
	movq	$-1, %rdx
	leaq	rx__match.rx_anchored_is_accepting(%rip), %r10
	leaq	rx__match.rx_anchored_byte_class(%rip), %r11
	leaq	rx__match.rx_anchored_next_state(%rip), %rbx
	movq	%rcx, %r14
	.p2align	4
.LBB2_2:                                # =>This Inner Loop Header: Depth=1
	movl	%r9d, %r15d
	cmpb	$0, (%r15,%r10)
	cmovneq	%r14, %rdx
	cmpq	%r14, %r8
	je	.LBB2_4
# %bb.3:                                #   in Loop: Header=BB2_2 Depth=1
	movzbl	(%rax,%r14), %r15d
	incq	%r14
	movzbl	(%r15,%r11), %ebp
	addl	%ebp, %r9d
	movzwl	(%rbx,%r9,2), %r9d
	cmpl	$65535, %r9d                    # imm = 0xFFFF
	jne	.LBB2_2
.LBB2_4:
	movq	%rdx, %rax
	subq	%rcx, %rax
	cmpq	$-1, %rdx
	cmovneq	%rax, %rdx
	testq	%rsi, %rsi
	je	.LBB2_8
# %bb.5:
	testq	%rdx, %rdx
	js	.LBB2_8
# %bb.6:
	movq	%rcx, (%rsi)
	addq	16(%rdi), %rdx
	movq	%rdx, 8(%rsi)
	jmp	.LBB2_9
.LBB2_8:
	movq	%rdx, %rax
.LBB2_9:
	popq	%rbx
	.cfi_def_cfa_offset 32
	popq	%r14
	.cfi_def_cfa_offset 24
	popq	%r15
	.cfi_def_cfa_offset 16
	popq	%rbp
	.cfi_def_cfa_offset 8
	.cfi_restore %rbx
	.cfi_restore %r14
	.cfi_restore %r15
	.cfi_restore %rbp
.LBB2_10:
	retq
.Lfunc_end2:
	.size	rx_match_caps, .Lfunc_end2-rx_match_caps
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
	ja	.LBB3_8
# %bb.1:
	jae	.LBB3_8
# %bb.2:
	leaq	(%rdi,%rsi), %r8
	.p2align	4
.LBB3_3:                                # =>This Inner Loop Header: Depth=1
	movzbl	(%rdi,%rdx), %r9d
	addb	$-123, %r9b
	cmpb	$-27, %r9b
	ja	.LBB3_5
# %bb.4:                                #   in Loop: Header=BB3_3 Depth=1
	leaq	(%rdi,%rdx), %r9
	incq	%r9
	incq	%rdx
	cmpq	%r8, %r9
	jb	.LBB3_3
.LBB3_8:
	retq
.LBB3_5:
	cmpq	%rsi, %rdx
	cmovbq	%rdx, %rsi
	jae	.LBB3_8
# %bb.6:
	movl	$1, %eax
	testq	%rcx, %rcx
	je	.LBB3_8
# %bb.7:
	movq	%rsi, (%rcx)
	incq	%rsi
	movq	%rsi, 8(%rcx)
	retq
.Lfunc_end3:
	.size	rx_search_in, .Lfunc_end3-rx_search_in
	.cfi_endproc
                                        # -- End function
	.globl	rx_match_in                     # -- Begin function rx_match_in
	.p2align	4
	.type	rx_match_in,@function
rx_match_in:                            # @rx_match_in
	.cfi_startproc
# %bb.0:
	movq	8(%rdi), %rdx
	movq	16(%rdi), %rcx
	movq	$-1, %rax
	cmpq	%rdx, %rcx
	ja	.LBB4_5
# %bb.1:
	pushq	%rbx
	.cfi_def_cfa_offset 16
	.cfi_offset %rbx, -16
	movq	(%rdi), %rax
	xorl	%edi, %edi
	movq	$-1, %rsi
	leaq	rx__match.rx_anchored_is_accepting(%rip), %r8
	leaq	rx__match.rx_anchored_byte_class(%rip), %r9
	leaq	rx__match.rx_anchored_next_state(%rip), %r10
	movq	%rcx, %r11
	.p2align	4
.LBB4_2:                                # =>This Inner Loop Header: Depth=1
	movl	%edi, %ebx
	cmpb	$0, (%rbx,%r8)
	cmovneq	%r11, %rsi
	cmpq	%r11, %rdx
	je	.LBB4_4
# %bb.3:                                #   in Loop: Header=BB4_2 Depth=1
	movzbl	(%rax,%r11), %ebx
	incq	%r11
	movzbl	(%rbx,%r9), %ebx
	addl	%ebx, %edi
	movzwl	(%r10,%rdi,2), %edi
	cmpl	$65535, %edi                    # imm = 0xFFFF
	jne	.LBB4_2
.LBB4_4:
	movq	%rsi, %rax
	subq	%rcx, %rax
	cmpq	$-1, %rsi
	cmoveq	%rsi, %rax
	popq	%rbx
	.cfi_def_cfa_offset 8
	.cfi_restore %rbx
.LBB4_5:
	retq
.Lfunc_end4:
	.size	rx_match_in, .Lfunc_end4-rx_match_in
	.cfi_endproc
                                        # -- End function
	.globl	rx_match_caps_in                # -- Begin function rx_match_caps_in
	.p2align	4
	.type	rx_match_caps_in,@function
rx_match_caps_in:                       # @rx_match_caps_in
	.cfi_startproc
# %bb.0:
	movq	8(%rdi), %r8
	movq	16(%rdi), %rcx
	movq	$-1, %rax
	cmpq	%r8, %rcx
	ja	.LBB5_10
# %bb.1:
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
	movq	(%rdi), %rax
	xorl	%r9d, %r9d
	movq	$-1, %rdx
	leaq	rx__match.rx_anchored_is_accepting(%rip), %r10
	leaq	rx__match.rx_anchored_byte_class(%rip), %r11
	leaq	rx__match.rx_anchored_next_state(%rip), %rbx
	movq	%rcx, %r14
	.p2align	4
.LBB5_2:                                # =>This Inner Loop Header: Depth=1
	movl	%r9d, %r15d
	cmpb	$0, (%r15,%r10)
	cmovneq	%r14, %rdx
	cmpq	%r14, %r8
	je	.LBB5_4
# %bb.3:                                #   in Loop: Header=BB5_2 Depth=1
	movzbl	(%rax,%r14), %r15d
	incq	%r14
	movzbl	(%r15,%r11), %ebp
	addl	%ebp, %r9d
	movzwl	(%rbx,%r9,2), %r9d
	cmpl	$65535, %r9d                    # imm = 0xFFFF
	jne	.LBB5_2
.LBB5_4:
	movq	%rdx, %rax
	subq	%rcx, %rax
	cmpq	$-1, %rdx
	cmovneq	%rax, %rdx
	testq	%rsi, %rsi
	je	.LBB5_8
# %bb.5:
	testq	%rdx, %rdx
	js	.LBB5_8
# %bb.6:
	movq	%rcx, (%rsi)
	addq	16(%rdi), %rdx
	movq	%rdx, 8(%rsi)
	jmp	.LBB5_9
.LBB5_8:
	movq	%rdx, %rax
.LBB5_9:
	popq	%rbx
	.cfi_def_cfa_offset 32
	popq	%r14
	.cfi_def_cfa_offset 24
	popq	%r15
	.cfi_def_cfa_offset 16
	popq	%rbp
	.cfi_def_cfa_offset 8
	.cfi_restore %rbx
	.cfi_restore %r14
	.cfi_restore %r15
	.cfi_restore %rbp
.LBB5_10:
	retq
.Lfunc_end5:
	.size	rx_match_caps_in, .Lfunc_end5-rx_match_caps_in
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
	je	.LBB6_15
# %bb.1:
	testq	%rdx, %rdx
	je	.LBB6_13
# %bb.2:
	movl	(%rdi), %eax
	cmpl	$1230242562, %eax               # imm = 0x49540302
	jne	.LBB6_20
.LBB6_3:
	movq	16(%rdi), %r8
	movq	24(%rdi), %r9
	movq	32(%rdi), %rcx
	leaq	(%r8,%r9), %r10
	xorl	%eax, %eax
.LBB6_4:                                # =>This Loop Header: Depth=1
                                        #     Child Loop BB6_6 Depth 2
	cmpq	%r9, %rcx
	jae	.LBB6_11
# %bb.5:                                #   in Loop: Header=BB6_4 Depth=1
	movq	%rax, %rbx
	shlq	$4, %rbx
	addq	%rsi, %rbx
	movq	%rcx, %r11
	.p2align	4
.LBB6_6:                                #   Parent Loop BB6_4 Depth=1
                                        # =>  This Inner Loop Header: Depth=2
	movzbl	(%r8,%r11), %ebp
	addb	$-123, %bpl
	cmpb	$-27, %bpl
	ja	.LBB6_8
# %bb.7:                                #   in Loop: Header=BB6_6 Depth=2
	leaq	(%r8,%r11), %r14
	incq	%r14
	incq	%r11
	cmpq	%r10, %r14
	jb	.LBB6_6
	jmp	.LBB6_11
.LBB6_8:                                #   in Loop: Header=BB6_4 Depth=1
	cmpq	%r11, %r9
	jbe	.LBB6_11
# %bb.9:                                #   in Loop: Header=BB6_4 Depth=1
	movq	%r11, (%rbx)
	leaq	1(%r11), %rcx
	movq	%rcx, 8(%rbx)
	incq	%rax
	cmpq	%rdx, %rax
	jne	.LBB6_4
# %bb.10:
	incq	%r11
	movq	%r11, %rcx
	movq	%rdx, %rax
	jmp	.LBB6_12
.LBB6_11:
	movq	$1230242563, (%rdi)             # imm = 0x49540303
.LBB6_12:
	movq	%rcx, 32(%rdi)
	jmp	.LBB6_14
.LBB6_15:
	testq	%rdx, %rdx
	je	.LBB6_13
# %bb.16:
	xorl	%ebx, %ebx
.LBB6_17:                               # =>This Inner Loop Header: Depth=1
	movq	%rdx, %r15
	movq	%rdi, %r14
	callq	rx__one_local
	testl	%eax, %eax
	je	.LBB6_23
# %bb.18:                               #   in Loop: Header=BB6_17 Depth=1
	incq	%rbx
	movq	%r15, %rdx
	cmpq	%rbx, %r15
	movq	%r14, %rdi
	jne	.LBB6_17
# %bb.19:
	movq	%rdx, %rax
	jmp	.LBB6_14
.LBB6_20:
	cmpl	$1230242563, %eax               # imm = 0x49540303
	je	.LBB6_13
# %bb.24:
	andl	$-241, %eax
	cmpl	$1230242561, %eax               # imm = 0x49540301
	jne	.LBB6_26
# %bb.25:
	movl	$1230242562, (%rdi)             # imm = 0x49540302
	jmp	.LBB6_3
.LBB6_23:
	movq	%rbx, %rax
	jmp	.LBB6_14
.LBB6_26:
	movabsq	$-41719430397, %rax             # imm = 0xFFFFFFF649540303
	movq	%rax, (%rdi)
.LBB6_13:
	xorl	%eax, %eax
.LBB6_14:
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
.Lfunc_end6:
	.size	rx_next_n, .Lfunc_end6-rx_next_n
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
.Lfunc_end7:
	.size	rx__one_local, .Lfunc_end7-rx__one_local
	.cfi_endproc
                                        # -- End function
	.globl	rx_next                         # -- Begin function rx_next
	.p2align	4
	.type	rx_next,@function
rx_next:                                # @rx_next
	.cfi_startproc
# %bb.0:
	testq	%rsi, %rsi
	je	rx__one_local                   # TAILCALL
# %bb.1:
	movl	(%rdi), %ecx
	xorl	%eax, %eax
	cmpl	$1230242562, %ecx               # imm = 0x49540302
	jne	.LBB8_2
.LBB8_6:
	movq	24(%rdi), %rdx
	movq	32(%rdi), %rcx
	cmpq	%rdx, %rcx
	ja	.LBB8_11
# %bb.7:
	jae	.LBB8_11
# %bb.8:
	movq	16(%rdi), %r8
	leaq	(%r8,%rdx), %r9
	.p2align	4
.LBB8_9:                                # =>This Inner Loop Header: Depth=1
	movzbl	(%r8,%rcx), %r10d
	addb	$-123, %r10b
	cmpb	$-27, %r10b
	ja	.LBB8_12
# %bb.10:                               #   in Loop: Header=BB8_9 Depth=1
	leaq	(%r8,%rcx), %r10
	incq	%r10
	incq	%rcx
	cmpq	%r9, %r10
	jb	.LBB8_9
.LBB8_11:
	movq	$1230242563, (%rdi)             # imm = 0x49540303
	retq
.LBB8_12:
	cmpq	%rcx, %rdx
	jbe	.LBB8_11
# %bb.13:
	movq	%rcx, (%rsi)
	incq	%rcx
	movq	%rcx, 8(%rsi)
	movq	%rcx, 32(%rdi)
	movl	$1, %eax
.LBB8_14:
	retq
.LBB8_2:
	cmpl	$1230242563, %ecx               # imm = 0x49540303
	je	.LBB8_14
# %bb.3:
	andl	$-241, %ecx
	cmpl	$1230242561, %ecx               # imm = 0x49540301
	jne	.LBB8_4
# %bb.5:
	movl	$1230242562, (%rdi)             # imm = 0x49540302
	jmp	.LBB8_6
.LBB8_4:
	movabsq	$-41719430397, %rcx             # imm = 0xFFFFFFF649540303
	movq	%rcx, (%rdi)
	retq
.Lfunc_end8:
	.size	rx_next, .Lfunc_end8-rx_next
	.cfi_endproc
                                        # -- End function
	.p2align	4                               # -- Begin function rx__next
	.type	rx__next,@function
rx__next:                               # @rx__next
	.cfi_startproc
# %bb.0:
	testq	%rsi, %rsi
	je	rx__one_local                   # TAILCALL
# %bb.1:
	movl	(%rdi), %ecx
	xorl	%eax, %eax
	cmpl	$1230242562, %ecx               # imm = 0x49540302
	jne	.LBB9_2
.LBB9_6:
	movq	24(%rdi), %rdx
	movq	32(%rdi), %rcx
	cmpq	%rdx, %rcx
	ja	.LBB9_11
# %bb.7:
	jae	.LBB9_11
# %bb.8:
	movq	16(%rdi), %r8
	leaq	(%r8,%rdx), %r9
	.p2align	4
.LBB9_9:                                # =>This Inner Loop Header: Depth=1
	movzbl	(%r8,%rcx), %r10d
	addb	$-123, %r10b
	cmpb	$-27, %r10b
	ja	.LBB9_12
# %bb.10:                               #   in Loop: Header=BB9_9 Depth=1
	leaq	(%r8,%rcx), %r10
	incq	%r10
	incq	%rcx
	cmpq	%r9, %r10
	jb	.LBB9_9
.LBB9_11:
	movq	$1230242563, (%rdi)             # imm = 0x49540303
	retq
.LBB9_12:
	cmpq	%rcx, %rdx
	jbe	.LBB9_11
# %bb.13:
	movq	%rcx, (%rsi)
	incq	%rcx
	movq	%rcx, 8(%rsi)
	movq	%rcx, 32(%rdi)
	movl	$1, %eax
.LBB9_14:
	retq
.LBB9_2:
	cmpl	$1230242563, %ecx               # imm = 0x49540303
	je	.LBB9_14
# %bb.3:
	andl	$-241, %ecx
	cmpl	$1230242561, %ecx               # imm = 0x49540301
	jne	.LBB9_4
# %bb.5:
	movl	$1230242562, (%rdi)             # imm = 0x49540302
	jmp	.LBB9_6
.LBB9_4:
	movabsq	$-41719430397, %rcx             # imm = 0xFFFFFFF649540303
	movq	%rcx, (%rdi)
	retq
.Lfunc_end9:
	.size	rx__next, .Lfunc_end9-rx__next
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
.Lfunc_end10:
	.size	rx_next_pos, .Lfunc_end10-rx_next_pos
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
.Lfunc_end11:
	.size	rx_valid_upto, .Lfunc_end11-rx_valid_upto
	.cfi_endproc
                                        # -- End function
	.type	.L.str,@object                  # @.str
	.section	.rodata.str1.1,"aMS",@progbits,1
.L.str:
	.asciz	"[a-z]"
	.size	.L.str, 6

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
	.long	126                             # 0x7e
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
	.quad	5                               # 0x5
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
	.ascii	"\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\000\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001\001"
	.zero	133
	.size	rx__match.rx_anchored_byte_class, 256

	.type	rx__match.rx_anchored_next_state,@object # @rx__match.rx_anchored_next_state
	.section	.rodata.cst8,"aM",@progbits,8
	.p2align	1, 0x0
rx__match.rx_anchored_next_state:
	.short	65535                           # 0xffff
	.short	2                               # 0x2
	.short	65535                           # 0xffff
	.short	65535                           # 0xffff
	.size	rx__match.rx_anchored_next_state, 8

	.type	rx__match.rx_anchored_is_accepting,@object # @rx__match.rx_anchored_is_accepting
	.section	.rodata.cst4,"aM",@progbits,4
rx__match.rx_anchored_is_accepting:
	.ascii	"\000\000\001\001"
	.size	rx__match.rx_anchored_is_accepting, 4

	.ident	"Apple clang version 21.0.0 (clang-2100.1.1.101)"
	.section	".note.GNU-stack","",@progbits
	.addrsig
	.addrsig_sym rx_next_n
	.addrsig_sym rx_next
