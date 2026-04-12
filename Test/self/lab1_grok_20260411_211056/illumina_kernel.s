	.text
	.attribute	4, 16
	.attribute	5, "rv64i2p1_m2p0_f2p2_d2p2_v1p0_zicsr2p0_zve32f1p0_zve32x1p0_zve64d1p0_zve64f1p0_zve64x1p0_zvl128b1p0_zvl32b1p0_zvl64b1p0"
	.file	"LLVMDialectModule"
	.globl	MatMul                          # -- Begin function MatMul
	.p2align	2
	.type	MatMul,@function
MatMul:                                 # @MatMul
	.cfi_startproc
# %bb.0:
	addi	sp, sp, -80
	.cfi_def_cfa_offset 80
	sd	ra, 72(sp)                      # 8-byte Folded Spill
	sd	s0, 64(sp)                      # 8-byte Folded Spill
	sd	s1, 56(sp)                      # 8-byte Folded Spill
	sd	s2, 48(sp)                      # 8-byte Folded Spill
	sd	s3, 40(sp)                      # 8-byte Folded Spill
	sd	s4, 32(sp)                      # 8-byte Folded Spill
	sd	s5, 24(sp)                      # 8-byte Folded Spill
	sd	s6, 16(sp)                      # 8-byte Folded Spill
	sd	s7, 8(sp)                       # 8-byte Folded Spill
	sd	s8, 0(sp)                       # 8-byte Folded Spill
	.cfi_offset ra, -8
	.cfi_offset s0, -16
	.cfi_offset s1, -24
	.cfi_offset s2, -32
	.cfi_offset s3, -40
	.cfi_offset s4, -48
	.cfi_offset s5, -56
	.cfi_offset s6, -64
	.cfi_offset s7, -72
	.cfi_offset s8, -80
	ld	s5, 128(sp)
	ld	s6, 120(sp)
	ld	s7, 96(sp)
	ld	s8, 88(sp)
	mv	s1, a7
	mv	s2, a6
	mv	s3, a3
	mv	s4, a2
	mv	s0, a0
	lui	a0, 488
	addiw	a0, a0, 1216
	call	malloc
	li	a4, 0
	addi	a1, a0, 63
	andi	a3, a1, -64
	li	a1, 1
	li	a2, 500
	slli	s3, s3, 3
	add	s4, s4, s3
	li	a5, 499
	slli	a6, s7, 3
	add	a6, s8, a6
	j	.LBB0_2
.LBB0_1:                                #   in Loop: Header=BB0_2 Depth=1
	addi	a4, a4, 1
.LBB0_2:                                # =>This Loop Header: Depth=1
                                        #     Child Loop BB0_5 Depth 2
                                        #       Child Loop BB0_7 Depth 3
	blt	a5, a4, .LBB0_8
# %bb.3:                                #   in Loop: Header=BB0_2 Depth=1
	li	a7, 0
	mul	t0, a4, s2
	mul	t1, a4, a2
	j	.LBB0_5
.LBB0_4:                                #   in Loop: Header=BB0_5 Depth=2
	addi	a7, a7, 1
.LBB0_5:                                #   Parent Loop BB0_2 Depth=1
                                        # =>  This Loop Header: Depth=2
                                        #       Child Loop BB0_7 Depth 3
	blt	a5, a7, .LBB0_1
# %bb.6:                                #   in Loop: Header=BB0_5 Depth=2
	li	t2, 0
	mul	t3, a7, s5
	add	t4, t1, a7
	slli	t4, t4, 3
	add	t4, a3, t4
	bltz	a5, .LBB0_4
.LBB0_7:                                #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_5 Depth=2
                                        # =>    This Inner Loop Header: Depth=3
	mul	t5, t2, s1
	add	t5, t0, t5
	slli	t5, t5, 3
	add	t5, s4, t5
	fld	fa5, 0(t5)
	mul	t5, t2, s6
	add	t5, t5, t3
	slli	t5, t5, 3
	add	t5, a6, t5
	fld	fa4, 0(t5)
	fld	fa3, 0(t4)
	fmul.d	fa5, fa5, fa4
	fadd.d	fa5, fa3, fa5
	fsd	fa5, 0(t4)
	addi	t2, t2, 1
	bge	a5, t2, .LBB0_7
	j	.LBB0_4
.LBB0_8:
	sd	zero, 16(s0)
	sd	a0, 0(s0)
	sd	a3, 8(s0)
	sd	a2, 24(s0)
	sd	a2, 32(s0)
	sd	a2, 40(s0)
	sd	a1, 48(s0)
	ld	ra, 72(sp)                      # 8-byte Folded Reload
	ld	s0, 64(sp)                      # 8-byte Folded Reload
	ld	s1, 56(sp)                      # 8-byte Folded Reload
	ld	s2, 48(sp)                      # 8-byte Folded Reload
	ld	s3, 40(sp)                      # 8-byte Folded Reload
	ld	s4, 32(sp)                      # 8-byte Folded Reload
	ld	s5, 24(sp)                      # 8-byte Folded Reload
	ld	s6, 16(sp)                      # 8-byte Folded Reload
	ld	s7, 8(sp)                       # 8-byte Folded Reload
	ld	s8, 0(sp)                       # 8-byte Folded Reload
	addi	sp, sp, 80
	ret
.Lfunc_end0:
	.size	MatMul, .Lfunc_end0-MatMul
	.cfi_endproc
                                        # -- End function
	.section	".note.GNU-stack","",@progbits
