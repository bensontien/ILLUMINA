#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

typedef struct {
    double* allocated;
    double* aligned;
    int64_t offset;
    int64_t sizes[2];
    int64_t strides[2];
} MemRef_2D_f64;

extern void MatMul(
    MemRef_2D_f64* out_result,
    double* A_alloc,
    double* A_align,
    int64_t A_offset,
    int64_t A_size0,
    int64_t A_size1,
    int64_t A_stride0,
    int64_t A_stride1,
    double* B_alloc,
    double* B_align,
    int64_t B_offset,
    int64_t B_size0,
    int64_t B_size1,
    int64_t B_stride0,
    int64_t B_stride1
);

int main() {
    int n = 300;
    
    double* A_flat = (double*)malloc(n * n * sizeof(double));
    double* B_flat = (double*)malloc(n * n * sizeof(double));

    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            A_flat[i * n + j] = 1.0;
            B_flat[i * n + j] = 2.0;
        }
    }

    MemRef_2D_f64 result;
    MatMul(&result,
           A_flat, A_flat, 0L, (int64_t)n, (int64_t)n, (int64_t)n, 1L,
           B_flat, B_flat, 0L, (int64_t)n, (int64_t)n, (int64_t)n, 1L);

    printf("Result Check: C[0][0] = %f\n", result.aligned[0]);

    free(result.allocated);
    free(A_flat);
    free(B_flat);

    return 0;
}