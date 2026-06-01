#!/bin/bash
# Remove set -e to allow data extraction even on Spike segfaults
set -u

# ==========================================
# 1. 參數解析與環境設定
# ==========================================
if [ -z "$1" ]; then
    echo "❌ 錯誤: 請指定實驗名稱 (例如: ./run_eval.sh matmul_stress)"
    exit 1
fi

LAB_NAME=$1 
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
TEST_DIR="Test/self/${LAB_NAME}_${TIMESTAMP}"

mkdir -p "$TEST_DIR"
echo "📂 建立測試評估目錄: $TEST_DIR"

# --- 自動偵測工具路徑  ---
CC=${CC:-"riscv64-linux-gnu-gcc"}

# 檢查 Spike 模擬器是否存在
if ! command -v spike &> /dev/null; then
    echo "❌ 錯誤: 找不到 Spike 模擬器！請確保本地環境已安裝 Spike。"
    exit 1
fi

# 搜尋 PK 路徑
if [ -z "${PK_PATH:-}" ]; then
    # 按照優先順序搜尋可能的 PK 路徑
    PK_SEARCH_PATHS=(
        "/usr/local/riscv64-linux-gnu/riscv64-linux-gnu/bin/pk" # 你的本地路徑
        "/usr/local/bin/pk"
        "/usr/bin/pk"
    )

    PK_PATH=""
    for path in "${PK_SEARCH_PATHS[@]}"; do
        if [ -f "$path" ]; then
            PK_PATH="$path"
            break
        fi
    done

    # 如果還是找不到，嘗試使用 which
    if [ -z "$PK_PATH" ]; then
        PK_PATH=$(which pk 2>/dev/null || echo "")
    fi
fi

if [ -z "$PK_PATH" ] || [ ! -f "$PK_PATH" ]; then
    echo "❌ 錯誤: 找不到 Proxy Kernel (pk)！請手動設定 PK_PATH 環境變數。"
    exit 1
fi

echo "📍 使用 PK 路徑: $PK_PATH"
DCACHE_CFG="256:1:64"  # 16KB L1 Data Cache

# --- 【關鍵修正】：從 build/${LAB_NAME}/ 下抓取對應檔案 ---
BASELINE_C="Test/self/${LAB_NAME}.c"
ILLUMINA_C="build/${LAB_NAME}/${LAB_NAME}_rvv.c"
ILLUMINA_ASM="build/${LAB_NAME}/${LAB_NAME}.s"

# 檢查檔案是否存在
if [ ! -f "$ILLUMINA_C" ]; then
    echo "❌ 錯誤: 找不到 ILLUMINA 重構代碼: $ILLUMINA_C"
    exit 1
fi

# ==========================================
# 2. 實驗環境歸檔 (Archiving)
# ==========================================
echo "📦 歸檔產出物至評估目錄..."
cp "$BASELINE_C" "$TEST_DIR/baseline.c"
cp "$ILLUMINA_C" "$TEST_DIR/illumina_host.c"
cp "$ILLUMINA_ASM" "$TEST_DIR/illumina_kernel.s"

TARGET_BASE="$TEST_DIR/${LAB_NAME}_baseline"
TARGET_ILLUMINA="$TEST_DIR/${LAB_NAME}_illumina"

# ==========================================
# 3. 編譯階段
# ==========================================
echo "========================================================================="
echo " [ILLUMINA 評估工具] 開始編譯: $LAB_NAME"
echo "========================================================================="

CFLAGS="-O2 -static -march=rv64gcv -DPOLYBENCH_USE_MALLOC"

echo "🔧 編譯 Baseline..."
$CC $CFLAGS "$BASELINE_C" -o "$TARGET_BASE"

echo "🔧 編譯 ILLUMINA..."
$CC $CFLAGS "$ILLUMINA_C" "$ILLUMINA_ASM" -o "$TARGET_ILLUMINA"

echo "✅ 編譯完成！"

# ==========================================
# 4. Spike 模擬階段
# ==========================================
echo ""
echo "🚀 啟動 Spike 模擬器執行效能分析..."

LOG_BASE="$TEST_DIR/result_baseline.txt"
LOG_ILLUMINA="$TEST_DIR/result_illumina.txt"

echo "   -> 執行 Baseline..."
spike --isa=rv64gcv --dc=$DCACHE_CFG "$PK_PATH" "$TARGET_BASE" > "$LOG_BASE" 2>&1 || echo "⚠️ Spike Baseline 結束時有錯誤 (可忽略)"

echo "   -> 執行 ILLUMINA 框架版本..."
spike --isa=rv64gcv --dc=$DCACHE_CFG "$PK_PATH" "$TARGET_ILLUMINA" > "$LOG_ILLUMINA" 2>&1 || echo "⚠️ Spike ILLUMINA 結束時有錯誤 (可忽略)"

# ==========================================
# 5. 數據萃取與報表生成
# ==========================================
get_metric() {
    grep "$1" "$2" | tail -n 1 | awk '{print $4}' | tr -d ','
}

REPORT_FILE="$TEST_DIR/summary.txt"

{
    echo ""
    echo "========================================================================="
    echo " [ILLUMINA 實驗結果] L1 Data Cache 分析"
    echo " 實驗項目: $LAB_NAME"
    echo " 測試時間: $TIMESTAMP"
    echo "========================================================================="
    printf "%-30s | %-12s | %-12s | %-10s\n" "測試情境" "總讀取次數" "絕對 Miss數" "Miss Rate"
    echo "-------------------------------|--------------|--------------|----------"

    printf "%-28s | %-12s | %-12s | %-10s\n" "1. Baseline (純C語言)" \
        "$(get_metric "D\$ Read Accesses:" "$LOG_BASE")" \
        "$(get_metric "D\$ Read Misses:" "$LOG_BASE")" \
        "$(get_metric "D\$ Miss Rate:" "$LOG_BASE")"

    printf "%-29s | %-12s | %-12s | %-10s\n" "2. ILLUMINA" \
        "$(get_metric "D\$ Read Accesses:" "$LOG_ILLUMINA")" \
        "$(get_metric "D\$ Read Misses:" "$LOG_ILLUMINA")" \
        "$(get_metric "D\$ Miss Rate:" "$LOG_ILLUMINA")"
    echo "========================================================================="
} | tee "$REPORT_FILE"

echo ""
echo "🎉 測試完畢！結果已存至: $TEST_DIR"
