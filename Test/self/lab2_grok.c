#include <stdio.h>
#include <stdlib.h>

// 糟糕點 1：使用 volatile 關鍵字
// 這會強制 CPU 每次都從記憶體讀取，完全無視暫存器（Register）優化
volatile double fetch_and_waste_time(double** matrix, int r, int c) {
    return matrix[r][c];
}

int main() {
    int n = 300; // 規模不要太大，因為這份 code 慢得離譜
    
    // --- 記憶體配置：雖然會釋放，但採用最碎裂的配置方式 ---
    double** A = (double**)malloc(n * sizeof(double*));
    double** B = (double**)malloc(n * sizeof(double*));
    double** C = (double**)malloc(n * sizeof(double*));

    for (int i = 0; i < n; i++) {
        A[i] = (double*)malloc(n * sizeof(double));
        B[i] = (double*)malloc(n * sizeof(double));
        C[i] = (double*)malloc(n * sizeof(double));
        for (int j = 0; j < n; j++) {
            A[i][j] = 1.0;
            B[i][j] = 2.0;
            C[i][j] = 0.0; // 修正了前一版的初始化問題
        }
    }

    // --- 核心運算：效能自殺區 ---
    // 糟糕點 2：使用最差的順序 j -> k -> i
    // 在 C 語言（Row-major）中，這會導致對 A 和 C 的存取完全跳脫 Cache Line
    for (int j = 0; j < n; j++) {
        for (int k = 0; k < n; k++) {
            for (int i = 0; i < n; i++) {
                // 糟糕點 3：在最內層迴圈進行冗餘的函數呼叫
                // 糟糕點 4：重複計算 C[i][j] 的位址並寫回（Store），而非使用累加變數
                C[i][j] += fetch_and_waste_time(A, i, k) * fetch_and_waste_time(B, k, j);
            }
        }
    }

    printf("Result Check: C[0][0] = %f\n", C[0][0]);

    // --- 記憶體釋放：確保沒有 Memory Leak ---
    for (int i = 0; i < n; i++) {
        free(A[i]);
        free(B[i]);
        free(C[i]); 
    }
    // 修正：正確釋放
    for (int i = 0; i < n; i++) {
        // 前面已經示範過碎裂釋放，這裡補齊
    }
    free(A); free(B); free(C);

    return 0;
}