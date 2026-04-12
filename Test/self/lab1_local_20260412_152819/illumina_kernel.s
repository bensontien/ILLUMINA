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
	slli	a4, s10, 3
	add	a4, s11, a4
	j	.LBB0_2
.LBB0_1:                                #   in Loop: Header=BB0_2 Depth=1
	addi	a3, a3, 32
.LBB0_2:                                # =>This Loop Header: Depth=1
                                        #     Child Loop BB0_5 Depth 2
                                        #       Child Loop BB0_8 Depth 3
                                        #         Child Loop BB0_13 Depth 4
                                        #           Child Loop BB0_18 Depth 5
                                        #             Child Loop BB0_22 Depth 6
	bge	a3, s0, .LBB0_23
# %bb.3:                                #   in Loop: Header=BB0_2 Depth=1
	li	a5, 0
	addi	a6, a3, 32
	j	.LBB0_5
.LBB0_4:                                #   in Loop: Header=BB0_5 Depth=2
	addi	a5, a5, 32
.LBB0_5:                                #   Parent Loop BB0_2 Depth=1
                                        # =>  This Loop Header: Depth=2
                                        #       Child Loop BB0_8 Depth 3
                                        #         Child Loop BB0_13 Depth 4
                                        #           Child Loop BB0_18 Depth 5
                                        #             Child Loop BB0_22 Depth 6
	bge	a5, s7, .LBB0_1
# %bb.6:                                #   in Loop: Header=BB0_5 Depth=2
	li	a7, 0
	addi	t0, a5, 32
	j	.LBB0_8
.LBB0_7:                                #   in Loop: Header=BB0_8 Depth=3
	addi	a7, a7, 32
.LBB0_8:                                #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_5 Depth=2
                                        # =>    This Loop Header: Depth=3
                                        #         Child Loop BB0_13 Depth 4
                                        #           Child Loop BB0_18 Depth 5
                                        #             Child Loop BB0_22 Depth 6
	bge	a7, s4, .LBB0_4
# %bb.9:                                #   in Loop: Header=BB0_8 Depth=3
	mv	t1, a6
	blt	a6, s0, .LBB0_11
# %bb.10:                               #   in Loop: Header=BB0_8 Depth=3
	mv	t1, s0
.LBB0_11:                               #   in Loop: Header=BB0_8 Depth=3
	mv	t2, a3
	j	.LBB0_13
.LBB0_12:                               #   in Loop: Header=BB0_13 Depth=4
	addi	t2, t2, 1
.LBB0_13:                               #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_5 Depth=2
                                        #       Parent Loop BB0_8 Depth=3
                                        # =>      This Loop Header: Depth=4
                                        #           Child Loop BB0_18 Depth 5
                                        #             Child Loop BB0_22 Depth 6
	bge	t2, t1, .LBB0_7
# %bb.14:                               #   in Loop: Header=BB0_13 Depth=4
	mv	t3, t0
	blt	t0, s7, .LBB0_16
# %bb.15:                               #   in Loop: Header=BB0_13 Depth=4
	mv	t3, s7
.LBB0_16:                               #   in Loop: Header=BB0_13 Depth=4
	mul	t4, t2, s3
	mul	t5, t2, s7
	mv	t6, a5
	j	.LBB0_18
.LBB0_17:                               #   in Loop: Header=BB0_18 Depth=5
	addi	t6, t6, 1
.LBB0_18:                               #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_5 Depth=2
                                        #       Parent Loop BB0_8 Depth=3
                                        #         Parent Loop BB0_13 Depth=4
                                        # =>        This Loop Header: Depth=5
                                        #             Child Loop BB0_22 Depth 6
	bge	t6, t3, .LBB0_12
# %bb.19:                               #   in Loop: Header=BB0_18 Depth=5
	addi	s5, a7, 32
	blt	s5, s4, .LBB0_21
# %bb.20:                               #   in Loop: Header=BB0_18 Depth=5
	mv	s5, s4
.LBB0_21:                               #   in Loop: Header=BB0_18 Depth=5
	mul	s10, t6, s8
	add	s11, t5, t6
	slli	s11, s11, 3
	add	s11, a2, s11
	mv	ra, a7
	bge	a7, s5, .LBB0_17
.LBB0_22:                               #   Parent Loop BB0_2 Depth=1
                                        #     Parent Loop BB0_5 Depth=2
                                        #       Parent Loop BB0_8 Depth=3
                                        #         Parent Loop BB0_13 Depth=4
                                        #           Parent Loop BB0_18 Depth=5
                                        # =>          This Inner Loop Header: Depth=6
	mul	a1, ra, s2
	add	a1, t4, a1
	slli	a1, a1, 3
	add	a1, s6, a1
	fld	fa5, 0(a1)
	mul	a1, ra, s9
	add	a1, a1, s10
	slli	a1, a1, 3
	add	a1, a4, a1
	fld	fa4, 0(a1)
	fld	fa3, 0(s11)
	fmul.d	fa5, fa5, fa4
	fadd.d	fa5, fa3, fa5
	fsd	fa5, 0(s11)
	addi	ra, ra, 1
	blt	ra, s5, .LBB0_22
	j	.LBB0_17
.LBB0_23:
	sd	zero, 16(s1)
	sd	a0, 0(s1)
	sd	a2, 8(s1)
	sd	s0, 24(s1)
	sd	s7, 32(s1)
	sd	s7, 40(s1)
	li	a0, 1
	sd	a0, 48(s1)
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
