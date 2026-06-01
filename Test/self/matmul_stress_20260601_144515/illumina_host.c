#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

typedef struct {
    float* allocated;
    float* aligned;
    int64_t offset;
    int64_t sizes[2];
    int64_t strides[2];
} MemRef_2D_f32;

extern void matmul(
    MemRef_2D_f32* out_result,
    float* a_alloc,
    float* a_align,
    int64_t a_offset,
    int64_t a_size0,
    int64_t a_size1,
    int64_t a_stride0,
    int64_t a_stride1,
    float* b_alloc,
    float* b_align,
    int64_t b_offset,
    int64_t b_size0,
    int64_t b_size1,
    int64_t b_stride0,
    int64_t b_stride1
);

#define N 512

int main() {
    float *a = (float *)malloc(N * N * sizeof(float));
    float *b = (float *)malloc(N * N * sizeof(float));

    if (!a || !b) return 1;

    for (int i = 0; i < N * N; i++) {
        a[i] = (float)i * 0.001f;
        b[i] = (float)i * 0.002f;
    }

    MemRef_2D_f32 result;
    matmul(
        &result,
        a, a, 0L, (int64_t)N, (int64_t)N, (int64_t)N, 1L,
        b, b, 0L, (int64_t)N, (int64_t)N, (int64_t)N, 1L
    );

    printf("Result checksum: %f, %f\n", result.aligned[0], result.aligned[N * N - 1]);

    free(a);
    free(b);
    free(result.allocated);
    return 0;
}