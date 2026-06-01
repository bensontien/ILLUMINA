# ILLUMINA: Automated Co-Compilation for RISC-V Vector Extensions (RVV)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)

**ILLUMINA** is a high-level automated compilation framework that bridges the gap between scalar C code and high-performance **RISC-V Vector (RVV)** instructions. By combining the semantic reasoning of **Large Language Models (LLMs)** with the rigorous lowering of the **MLIR infrastructure**, ILLUMINA automates the "Lifting-and-Lowering" process for performance-critical kernels.

---

## 🚀 Quick Start (Dockerized)

The easiest way to experience ILLUMINA is through Docker. This environment comes pre-packaged with **LLVM 18**, **MLIR**, and the **RISC-V GCC** toolchain. 

> [!IMPORTANT]
> **Performance Evaluation (Spike Simulator)** must be run on your **local host machine** to ensure consistent architectural results. Please follow the instructions in the [Prerequisites](#1-prerequisites) section.

### 1. Prerequisites
- [Docker](https://docs.docker.com/get-docker/) & [Docker Compose](https://docs.docker.com/compose/install/)
- An API Key from an LLM provider (Anthropic, OpenAI, or OpenRouter)
- **Local Host Simulation Tools**:
  - [Spike ISA Simulator](https://github.com/riscv-software-src/riscv-isa-sim)
  - [RISC-V Proxy Kernel (pk)](https://github.com/riscv-software-src/riscv-pk)
  - *Note: Ensure `spike` and `pk` are in your `$PATH`.*

### 2. Configuration
Copy the template file to create your own \`.env\` and fill in your API keys:
\`\`\`bash
cp .env.example .env
\`\`\`

Example configuration in \`.env\`:
\`\`\`ini
# Supported: claude, gemini, grok, vllm, openrouter
TARGET_PROVIDER=claude
ANTHROPIC_API_KEY=your_api_key_here
\`\`\`

### 3. Build and Run

#### Step A: Code Generation (via Docker)
Run the compilation pipeline to transform your scalar C code into optimized RVV assembly:
```bash
# Build the research environment
docker-compose build

# Run the compilation pipeline on matmul
docker-compose run illumina python3 main.py Test/self/matmul_stress.c
```

#### Step B: Performance Evaluation (Local Host)
Run the evaluation script locally to measure cache performance using the Spike simulator:
```bash
# Run the evaluation script locally
./run_eval.sh matmul_stress
```

---

## 🏗️ Framework Architecture

ILLUMINA operates in four distinct stages to transform standard C into optimized vector code:

| Stage | Module | Key Transformation |
| :--- | :--- | :--- |
| **1. Analysis** | `AnalysisModule` | Scalar C $\rightarrow$ **RVV-DSL** (Semantic Lifting) |
| **2. Parsing** | `IRTranslationModule` | RVV-DSL $\rightarrow$ **Tensor MLIR** |
| **3. Backend** | `RVVCompilerBackend` | Tensor MLIR $\rightarrow$ **LLVM Dialect** $\rightarrow$ **RVV Assembly** |
| **4. Refactor** | `RefactorModule` | Original C $\hookleftarrow$ **Vector Kernel** (Host Injection) |

---

## 📊 Performance Evaluation

ILLUMINA includes a built-in evaluation suite that uses the **Spike ISA Simulator** on your local machine to measure architectural metrics:
- **L1 Data Cache Miss Rate**
- **Read/Write Accesses**
- **ABI Compliance Verification**

Results are automatically summarized in `Test/self/<experiment_name>_<timestamp>/summary.txt`.

---

## 🛠️ Manual Installation (Development Mode)

If you wish to run ILLUMINA natively without Docker:

1. **System Requirements**: 
   - LLVM/MLIR 18+
   - `riscv64-linux-gnu-gcc` toolchain
   - Spike Simulator (with `pk` support)
2. **Python Environment**:
   ```bash
   pip install -r requirements.txt
   ```
   *Note: MLIR Python bindings are required (see Inria GitLab for pre-built wheels).*

---

## 📂 Project Roadmap
- [x] Dockerization of core toolchain (LLVM 18 + MLIR).
- [x] Support for Matrix Multiplication (GEMM) kernels.
- [ ] Integration of TPP (Tensor Processing Primitives) for higher performance.
- [ ] Support for Convolutional (Conv2D) lifting.
- [ ] Multi-kernel fusion optimization.

## 📄 License
This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for details.

---
*ILLUMINA is an experimental research tool. Contributions and feedback are welcome!*
