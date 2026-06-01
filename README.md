# ILLUMINA: An Automated Co-Compilation Framework for RISC-V Vector Extensions (RVV)

ILLUMINA is an experimental compilation framework designed to automate the translation of standard C code into high-performance RISC-V Vector (RVV) instructions. By leveraging Large Language Models (LLMs) and the MLIR infrastructure, the framework identifies compute-intensive kernels and optimizes them through a semantic lifting and lowering pipeline.

## Core Concepts

Traditional vectorization often struggles with complex semantic blocks due to the limitations of heuristic-based compiler analysis. ILLUMINA addresses this by employing a multi-stage approach:
1. **Semantic Lifting**: Utilizing LLMs to extract high-level tensor operations from scalar C code.
2. **Intermediate Representation**: Representing kernels in RVV-DSL, a stateless domain-specific language designed to prevent LLM hallucinations and ensure deterministic lowering.
3. **MLIR Transformation**: Applying type inference and hardware-specific lowering via the MLIR framework.
4. **Host Integration**: Automatically refactoring the original C source to invoke the generated vector kernels through a defined ABI contract.

## System Architecture

The ILLUMINA pipeline is composed of four primary modules:

| Stage | Module | Functionality | Artifacts |
| :--- | :--- | :--- | :--- |
| 1 | **AnalysisModule** | Extracts semantics from scalar C to produce RVV-DSL. | `.dsl` |
| 2 | **IRTranslationModule** | Parses DSL into Tensor MLIR and generates the ABI contract. | `.mlir`, `_abi.txt` |
| 3 | **RVVCompilerBackend** | Lowers MLIR to LLVM Dialect and compiles to native machine code. | `.s`, `.o` |
| 4 | **RefactorModule** | Re-injects optimized kernels into the original host C code. | `_rvv.c` |

## Installation and Setup

### Option 1: Using Docker (Recommended)
The easiest way to run ILLUMINA is via Docker, which comes pre-configured with all RISC-V toolchains and simulators.

1. **Prerequisites**: Install [Docker](https://docs.docker.com/get-docker/) and [Docker Compose](https://docs.docker.com/compose/install/).
2. **Setup Environment**: Create a `.env` file in the root directory:
   ```ini
   TARGET_PROVIDER=claude
   ANTHROPIC_API_KEY=your_api_key_here
   ```
3. **Build and Run**:
   ```bash
   docker-compose build
   docker-compose run illumina python3 main.py Test/self/matmul_stress.c
   ```

### Option 2: Local Installation
If you prefer to install dependencies manually:

#### Prerequisites
- **Python**: version 3.8 or higher.
- **Toolchain**: LLVM/MLIR with RISC-V support, `riscv64-linux-gnu-gcc`.
- **Simulator**: Spike RISC-V ISA Simulator.
- **Proxy Kernel**: RISC-V Proxy Kernel (pk).

#### Python Dependencies
Install the required packages using pip:
```bash
pip install -r requirements.txt
```

## Usage

### Compilation Pipeline
To optimize a C source file through the full ILLUMINA pipeline:
```bash
python main.py path/to/input.c -o ./build
```
All intermediate artifacts and the final refactored source code will be stored in the designated subdirectory within `build/`.

### Performance Evaluation
Analyze the L1 Data Cache performance of the generated kernels using the Spike simulator:
```bash
./run_eval.sh <experiment_name>
```
Evaluation reports are generated at `Test/self/<experiment_name>_<timestamp>/summary.txt`.

## Project Structure

- `main.py`: Main entry point for the compilation pipeline.
- `dsl_parser.py`: Parser for RVV-DSL and generator for Tensor MLIR.
- `analysis_module.py`: LLM-driven semantic lifting logic.
- `backend_module.py`: LLVM/MLIR-based compiler backend.
- `refactor_module.py`: Host code refactoring and kernel injection engine.
- `doc/rvv_dsl.md`: Technical specification for the RVV-DSL language.
- `run_eval.sh`: Automation script for performance analysis and Spike simulation.

## License
This project is licensed under the MIT License.
