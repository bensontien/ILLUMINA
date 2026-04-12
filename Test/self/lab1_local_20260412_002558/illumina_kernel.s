	.text
	.attribute	4, 16
	.attribute	5, "rv64i2p1_m2p0_f2p2_d2p2_v1p0_zicsr2p0_zve32f1p0_zve32x1p0_zve64d1p0_zve64f1p0_zve64x1p0_zvl128b1p0_zvl32b1p0_zvl64b1p0"
	.file	"LLVMDialectModule"
	.globl	Matrix_Multiply                 # -- Begin function Matrix_Multiply
	.p2align	2
	.type	Matrix_Multiply,@function
Matrix_Multiply:                        # @Matrix_Multiply
	.cfi_startproc
# %bb.0:
	addi	sp, sp, -112
	.cfi_def_cfa_offset 112
	sd	ra, 104(sp)                     # 8-byte Folded Spill
	sd	s0, 96(sp)                      # 8-byte Folded Spill
	sd	s1, 88(sp)                      # 8-byte Folded Spill
	sd	s2, 80(sp)                      # 8-byte Folded Spill
	sd	s3, 72(sp)                      # 8-byte Folded Spill
	sd	s4, 64(sp)                      # 8-byte Folded Spill
	sd	s5, 56(sp)                      # 8-byte Folded Spill
	sd	s6, 48(sp)                      # 8-byte Folded Spill
	sd	s7, 40(sp)                      # 8-byte Folded Spill
	sd	s8, 32(sp)                      # 8-byte Folded Spill
	sd	s9, 24(sp)                      # 8-byte Folded Spill
	sd	s10, 16(sp)                     # 8-byte Folded Spill
	sd	s11, 8(sp)                      # 8-byte Folded Spill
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
	.cfi_offset s9, -88
	.cfi_offset s10, -96
	.cfi_offset s11, -104
	mv	s2, a7
	mv	s3, a6
	mv	s4, a5
	mv	s0, a4
	mv	s5, a3
	mv	s6, a2
	mv	s1, a0
	ld	s8, 160(sp)
	ld	s7, 144(sp)
	ld	s9, 152(sp)
	ld	s10, 128(sp)
	ld	s11, 120(sp)
	mul	a0, s7, a4
	slli	a0, a0, 3
	addi	a0, a0, 64
	call	malloc
	li	a3, 0
	addi	a1, a0, 63
	andi	a2, a1, -64
	slli	s5, s5, 3
	add	s6, s6, s5
	li	a1, 1
	slli	a4, s10, 3
	add	a4, s11, a4
	j	.LBB0_2
.LBB0_1:                                #   in Loop: Header=BB0_2 Depth=1
	addi	a3, a3, 1
.LBB0_2:                                # =>This Loop Header: Depth=1
                                        #     Child Loop BB0_5 Depth 2
                                        #       Child Loop BB0_7 Depth 3
	bge	a3, s0, .LBB0_8
# %bb.3:                                #   in Loop: Header=BB0_2 Depth=1
	li	a5, 0
	mul	a6, a3, s3
	mul	a7, a3, s7
	j	.LBB0_5
.LBB0_4:                                #   in Loop: Header=BB0_5 Depth=2
	addi	a5, a5, 1
.LBB0_5:                                #   Parent Loop BB0_2 Depth=1
                                        # =>  This Loop Header: Depth=2
                                        #       Child Loop BB0_7 Depth 3
	bge	a5, s7, .LBB0_1
# %bb.6:                                #   in Loop: Header=BB0_5 Depth=2
	li	t0, 0
	mul	t1, a5, s8
	add	t2, a7, a5
	slli	t2, t2, 3
	add	t2, a2, t2
	blez	s4, .LBB0_4
.LBB0_7:                                #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_5 Depth=2
                                        # =>    This Inner Loop Header: Depth=3
	mul	t3, t0, s2
	add	t3, a6, t3
	slli	t3, t3, 3
	add	t3, s6, t3
	fld	fa5, 0(t3)
	mul	t3, t0, s9
	add	t3, t3, t1
	slli	t3, t3, 3
	add	t3, a4, t3
	fld	fa4, 0(t3)
	fld	fa3, 0(t2)
	fmul.d	fa5, fa5, fa4
	fadd.d	fa5, fa3, fa5
	fsd	fa5, 0(t2)
	addi	t0, t0, 1
	blt	t0, s4, .LBB0_7
	j	.LBB0_4
.LBB0_8:
	sd	zero, 16(s1)
	sd	a0, 0(s1)
	sd	a2, 8(s1)
	sd	s0, 24(s1)
	sd	s7, 32(s1)
	sd	s7, 40(s1)
	sd	a1, 48(s1)
	ld	ra, 104(sp)                     # 8-byte Folded Reload
	ld	s0, 96(sp)                      # 8-byte Folded Reload
	ld	s1, 88(sp)                      # 8-byte Folded Reload
	ld	s2, 80(sp)                      # 8-byte Folded Reload
	ld	s3, 72(sp)                      # 8-byte Folded Reload
	ld	s4, 64(sp)                      # 8-byte Folded Reload
	ld	s5, 56(sp)                      # 8-byte Folded Reload
	ld	s6, 48(sp)                      # 8-byte Folded Reload
	ld	s7, 40(sp)                      # 8-byte Folded Reload
	ld	s8, 32(sp)                      # 8-byte Folded Reload
	ld	s9, 24(sp)                      # 8-byte Folded Reload
	ld	s10, 16(sp)                     # 8-byte Folded Reload
	ld	s11, 8(sp)                      # 8-byte Folded Reload
	addi	sp, sp, 112
	ret
.Lfunc_end0:
	.size	Matrix_Multiply, .Lfunc_end0-Matrix_Multiply
	.cfi_endproc
                                        # -- End function
	.section	".note.GNU-stack","",@progbits
