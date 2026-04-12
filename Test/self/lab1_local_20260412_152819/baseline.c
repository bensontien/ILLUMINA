#include <stdio.h>
#include <stdlib.h>

// 全域變數是混亂的開始
int i, j, k; 

// 糟糕點 1：使用遞迴來處理應有的迴圈，且完全沒考慮 Stack Overflow
// 糟糕點 2：每次遞迴都傳遞大量重複參數
double get_val(double** m, int r, int c) {
    return m[r][c];
}

int main() {
    int n = 500; // 假設矩陣大小
    
    // 糟糕點 3：使用「指標的指標」導致記憶體不連續，快取命中率（Cache Hit）慘不忍睹
    double** A = (double**)malloc(n * sizeof(double*));
    for(i=0; i<n; i++) A[i] = (double*)malloc(n * sizeof(double));
    
    double** B = (double**)malloc(n * sizeof(double*));
    for(i=0; i<n; i++) B[i] = (double*)malloc(n * sizeof(double));
    
    double** C = (double**)malloc(n * sizeof(double*));
    for(i=0; i<n; i++) C[i] = (double*)malloc(n * sizeof(double));

    // 糟糕點 4：使用最差的 i-j-k 順序（對 B 矩陣進行跳躍式存取）
    // 加上無意義的函數呼叫增加 Overhead
    for (i = 0; i < n; i++) {
        for (j = 0; j < n; j++) {
            // 糟糕點 5：忘記初始化 C[i][j]，直接累加 (依賴運氣或特定編譯器)
            for (k = 0; k < n; k++) {
                C[i][j] += get_val(A, i, k) * get_val(B, k, j);
            }
        }
    }

    // 糟糕點 6：完全沒有 free()，記憶體洩漏 (Memory Leak) 做好做滿
    printf("計算完成（如果沒當掉的話）\n");
    return 0;
}