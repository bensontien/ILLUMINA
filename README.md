# ILLUMINA:

ILLUMINA 是一個專為 RISC-V 向量擴展指令集 (RVV) 設計的實驗性編譯框架。本專案透過大語言模型 (LLM) 進行 C 語言的語意萃取，將運算密集區塊提昇為符合領域特定語言 (RVV-DSL) 規範的中介碼，接著透過 MLIR 基礎架構進行型別推導與後端降級，最終生成 RVV 組合語言並自動重構宿主 (Host) C 程式碼。

## 系統架構 (Core Modules)

ILLUMINA 管線由四個核心模組與一個評估腳本組成：

1. **模組一：語意提昇 (AnalysisModule)**
   - 使用 LLM 將純量 C 語言轉換為符合「RVV-DSL 語言規範白皮書」的無狀態張量運算 (Stateless Tensor Operations)。
2. **模組二：DSL 解析與 IR 生成 (IRTranslationModule)**
   - 將 RVV-DSL 解析為 AST，聯動生成 Tensor MLIR，並精準推導出符合 MLIR MemRef 規範的 C 語言 ABI 契約 (ABI Contract)。
3. **模組三：後端降級與機器碼生成 (RVVCompilerBackend)**
   - 呼叫系統 LLVM/MLIR 工具鏈，將 Tensor MLIR 降級為 LLVM Dialect，最後編譯成 RISC-V Native 的組合語言 (`.s`) 與目標檔 (`.o`)。
4. **模組四：宿主程式碼重構 (RefactorModule)**
   - 根據自動生成的 ABI 契約，透過 LLM 動態重構原始 C 程式碼，完成記憶體扁平化與 `extern` 核心函式的精準呼叫。
5. **效能評估 (Evaluation Script)**
   - 提供 `run_eval.sh` 腳本，透過 Spike 模擬器進行 L1 Data Cache Miss Rate 等硬體效能數據分析。

---

## 環境與工具依賴

要完整運行 ILLUMINA 管線，您的系統需要安裝以下三大類別的工具與套件：

### 1. Python 依賴套件
請確保使用 Python 3.8+，並安裝以下套件：
```bash
pip install numpy python-dotenv anthropic google-genai openai
```
- `openai` 用於支援外部模型與本地端 vLLM 的 API 呼叫。
- 需要安裝 MLIR 的 Python Bindings（通常隨 LLVM/MLIR 源碼編譯或透過特定發行版安裝）。 

### 2. LLVM / MLIR 工具鏈
編譯器後端依賴以下命令列工具，請確保它們位於系統的 `$PATH` 中：
- `mlir-opt` (用於 MLIR Dialect 的 Pass 降級)
- `mlir-translate` (用於將 LLVM MLIR 轉換為 LLVM IR)
- `llc` (LLVM 靜態編譯器，支援 `-mtriple=riscv64` 與 `-mattr=+v,+m,+f,+d` 擴充)

### 3. RISC-V 交叉編譯與模擬環境
用於執行 `run_eval.sh` 效能評估工具：
- **GCC Cross-Compiler**: `riscv64-linux-gnu-gcc`
- **RISC-V Simulator**: `spike` (支援 ISA `rv64gcv` 模擬)
- **Proxy Kernel**: `pk` (預設路徑配置於 `/usr/local/riscv64-linux-gnu/riscv64-linux-gnu/bin/pk`)

---

## 環境變數設定

本專案支援多種 LLM Provider (Claude, Gemini, Grok, vLLM)。請在專案根目錄建立 `.env` 檔案並填寫以下資訊：

```ini
# 目標 LLM 供應商 (可選: claude, gemini, grok, vllm)
TARGET_PROVIDER=claude

# 模型名稱設定
CLAUDE_MODEL_NAME=claude-3-5-sonnet-20241022
GEMINI_MODEL_NAME=gemini-2.5-pro
GROK_MODEL_NAME=grok-2-latest
VLLM_MODEL_NAME=your-local-model-name

# API Keys
ANTHROPIC_API_KEY=your_anthropic_key_here
GEMINI_API_KEY=your_gemini_key_here
XAI_API_KEY=your_grok_key_here

# 本地端 vLLM 設定
VLLM_BASE_URL=http://localhost:8000/v1

# 系統提示詞路徑
SYSTEM_PROMPT_PATH=doc/rvv_dsl.md
```

---

## 📂 目錄結構

結構：

```text
ILLUMINA/
├── main.py                 # 主程式入口
├── analysis_module.py      # Module 1: 語意萃取
├── dsl_parser.py           # Module 2: AST 解析與 MLIR 生成
├── backend_module.py       # Module 3: LLVM/MLIR 後端編譯
├── refactor_module.py      # Module 4: 宿主程式碼重構
├── llm_client.py           # 統一的 LLM API 客戶端
├── run_eval.sh             # Spike 效能評估腳本
├── doc/
│   └── rvv_dsl.md          # RVV-DSL 語言規範白皮書
├── build/                  # 編譯產出目錄
│   └── {lab_name}/         # 每個實驗的資料夾 (包含 .dsl, .mlir, .s, .c 等)
└── Test/
    └── self/               # 測試用原始碼與 Spike 模擬評估報告
```

---

## 執行指南

### 1. 執行完整編譯管線
將您的 C 語言原始碼丟入管線：
```bash
python main.py Test/self/lab1_baseline.c -o ./build
```
執行完成後，所有的中介產物（包含 DSL、MLIR、組合語言、以及重構後的 C 程式碼）都會整齊地存放在 `./build/lab1_baseline/` 目錄下。

### 2. 執行 Spike 效能評估
管線執行完畢後，使用評估腳本比對 Baseline 與 ILLUMINA 加速版本的效能差異（如 Cache Miss Rate）：
```bash
./run_eval.sh lab1_baseline
```
測試結果與詳細報表將會歸檔於 `Test/self/{lab_name}_{timestamp}/summary.txt` 中。
