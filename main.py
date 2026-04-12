import argparse
from pathlib import Path
from analysis_module import AnalysisModule
from dsl_parser import IRTranslationModule
from backend_module import RVVCompilerBackend, HeuristicPredictor
from refactor_module import RefactorModule

def clean_llm_markdown(text: str) -> str:
    lines = text.strip().split("\n")
    if lines and lines[0].startswith("```"): 
        lines = lines[1:]
    if lines and lines[-1].startswith("```"): 
        lines = lines[:-1]
    return "\n".join(lines).strip()

def main():
    parser = argparse.ArgumentParser(description="ILLUMINA Automated Co-Compilation Pipeline")
    parser.add_argument("input", help="Path to the input C source code file (.c)")
    parser.add_argument("-o", "--output", help="Root directory for compilation output", default="./build")
    args = parser.parse_args()

    input_path = Path(args.input)
    stem = input_path.stem

    # Create a dedicated experiment directory
    exp_dir = Path(args.output) / stem
    exp_dir.mkdir(parents=True, exist_ok=True)

    if not input_path.exists():
        print(f"Error: Input file not found: {input_path}")
        return

    print(f"[ILLUMINA] Starting to process project: {input_path.name}")
    print(f"Output directory: {exp_dir}")

    try:
        c_code = input_path.read_text(encoding="utf-8")

        # ==========================================
        # 1. Module 1: C -> RVV-DSL
        # ==========================================
        print("\n[Stage 1/4] Executing Semantic Lifting (LLM)...")
        analyzer = AnalysisModule()
        dsl_code = clean_llm_markdown(analyzer.lift_to_dsl(c_code))
        
        dsl_file = exp_dir / f"{stem}.dsl"
        dsl_file.write_text(dsl_code, encoding="utf-8")

        # ==========================================
        # 2. Module 2: RVV-DSL -> Tensor MLIR and ABI Contract
        # ==========================================
        print("\n[Stage 2/4] Executing DSL Parsing and Type Inference...")
        translator = IRTranslationModule()
        tensor_mlir, abi_contract = translator.translate(dsl_code)
        
        mlir_file = exp_dir / f"{stem}.mlir"
        mlir_file.write_text(tensor_mlir, encoding="utf-8")
        
        # Save ABI contract for reference
        abi_file = exp_dir / f"{stem}_abi.txt"
        abi_file.write_text(
            f"Signature:\n{abi_contract['signature']}\n\nRules:\n{abi_contract['abi_rules']}", 
            encoding="utf-8"
        )

        # ==========================================
        # 3. Module 3: Backend Lowering and Machine Code Generation
        # ==========================================
        print("\n[Stage 3/4] Executing Backend Lowering and Native Compilation...")
        predictor = HeuristicPredictor()
        backend = RVVCompilerBackend(predictor=predictor)
        
        llvm_mlir_code = backend.lower_to_llvm_dialect(tensor_mlir)
        
        llvm_file = exp_dir / f"{stem}_llvm.mlir"
        llvm_file.write_text(llvm_mlir_code, encoding="utf-8")
        
        asm_file = exp_dir / f"{stem}.s"
        obj_file = exp_dir / f"{stem}.o"
        backend.compile_to_native(llvm_mlir_code, asm_path=asm_file, obj_path=obj_file)

        # ==========================================
        # 4. Module 4: Host Code Refactoring
        # ==========================================
        print("\n[Stage 4/4] Executing Host Code Refactoring (LLM Extern Injection)...")
        
        refactorer = RefactorModule() 
        refactored_c_code = refactorer.refactor_c_code(
            original_c=c_code, 
            abi_contract=abi_contract
        )
        
        refactored_file = exp_dir / f"{stem}_rvv.c"
        refactored_file.write_text(refactored_c_code, encoding="utf-8")

        print("\nILLUMINA compilation pipeline fully completed! Output files are saved in:", exp_dir)

    except Exception as e:
        print(f"\nSystem crash: {str(e)}")

if __name__ == "__main__":
    main()