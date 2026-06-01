#include <stdio.h>
#include <stdlib.h>

#define N 512

// Standard naive matmul (Cache unfriendly)
void matmul(float *a, float *b, float *c, int n) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            float sum = 0.0f;
            for (int k = 0; k < n; k++) {
                sum += a[i * n + k] * b[k * n + j]; // b[k*n + j] has poor spatial locality
            }
            c[i * n + j] = sum;
        }
    }
}

int main() {
    float *a = (float *)malloc(N * N * sizeof(float));
    float *b = (float *)malloc(N * N * sizeof(float));
    float *c = (float *)malloc(N * N * sizeof(float));

    if (!a || !b || !c) return 1;

    for (int i = 0; i < N * N; i++) {
        a[i] = (float)i * 0.001f;
        b[i] = (float)i * 0.002f;
    }

    matmul(a, b, c, N);

    // Verification output to prevent optimization-out
    printf("Result checksum: %f, %f\n", c[0], c[N*N-1]);

    free(a);
    free(b);
    free(c);
    return 0;
}
