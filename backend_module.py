import subprocess
import shutil
from pathlib import Path
from abc import ABC, abstractmethod

# ==========================================
# Module 3 Accessory: Optimization Decision Predictor Interface
# ==========================================
class OptimizationPredictor(ABC):
    @abstractmethod
    def predict_tile_sizes(self, mlir_code: str) -> list[int]:
        pass

class HeuristicPredictor(OptimizationPredictor):
    def __init__(self, fallback_sizes=[32, 32, 16]):
        self.fallback_sizes = fallback_sizes

    def predict_tile_sizes(self, mlir_code: str) -> list[int]:
        return self.fallback_sizes

# ==========================================
# Module 3 Core: Backend Compiler
# ==========================================
class RVVCompilerBackend:
    def __init__(self, predictor: OptimizationPredictor):
        self.predictor = predictor

    def lower_to_llvm_dialect(self, mlir_code: str) -> str:
        """Stage A: Tensor MLIR -> LLVM Dialect MLIR"""
        tile_sizes = self.predictor.predict_tile_sizes(mlir_code)
        
        if not shutil.which("mlir-opt"):
            raise RuntimeError("mlir-opt not found in system!")

        # Optimized for LLVM 18+ (allow-return-allocs is default)
        pipeline = (
            "builtin.module("
                "empty-tensor-to-alloc-tensor,"
                "one-shot-bufferize{bufferize-function-boundaries=1},"
                # 1. 先將具名的 matmul 轉為 generic 形式
                "func.func(linalg-generalize-named-ops),"
                # 2. 關鍵：轉為 Affine 迴圈而非一般的 SCF 迴圈
                "func.func(convert-linalg-to-affine-loops),"
                # 3. 執行 Affine Tiling (這步會大幅改善 Cache Miss)
                "func.func(affine-loop-tile{tile-size=32}),"
                # 4. 降級：從 Affine 回到標準控制流
                "func.func(lower-affine),"
                "convert-scf-to-cf,"
                "convert-vector-to-llvm,"
                "finalize-memref-to-llvm,"
                "convert-func-to-llvm,"
                "reconcile-unrealized-casts"
            ")"
        )
        
        return self._run_command(["mlir-opt", f"--pass-pipeline={pipeline}"], mlir_code)

    def compile_to_native(self, llvm_mlir_code: str, asm_path: Path, obj_path: Path):
        """Stage B: LLVM Dialect MLIR -> LLVM IR -> .s & .o"""
        
        if not shutil.which("mlir-translate") or not shutil.which("llc"):
            raise RuntimeError("mlir-translate or llc tools not found in system!")

        print("  [LLVM] Converting to LLVM IR...")
        llvm_ir = self._run_command(["mlir-translate", "--mlir-to-llvmir"], llvm_mlir_code)
        
        print(f"  [LLVM] Generating RVV assembly -> {asm_path.name}")
        self._run_llc(llvm_ir, asm_path, file_type="asm")
        
        print(f"  [LLVM] Generating binary object file -> {obj_path.name}")
        self._run_llc(llvm_ir, obj_path, file_type="obj")

    def _run_command(self, cmd_args, input_data):
        """Shared subprocess execution logic"""
        try:
            result = subprocess.run(
                cmd_args, input=input_data, text=True, capture_output=True, check=True
            )
            return result.stdout
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"Execution of {cmd_args[0]} failed:\n{e.stderr}")

    def _run_llc(self, llvm_ir: str, output_path: Path, file_type: str):
        """Invoke LLVM static compiler (llc)"""
        target_args = [
            "llc",
            "-mtriple=riscv64",
            "-mattr=+v,+m,+f,+d", # Enable RVV and basic math extensions
            "-O3",
            f"-filetype={'obj' if file_type == 'obj' else 'asm'}",
            "-o", str(output_path)
        ]
        try:
            subprocess.run(target_args, input=llvm_ir, text=True, check=True, capture_output=True)
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"llc compilation failed:\n{e.stderr}")
