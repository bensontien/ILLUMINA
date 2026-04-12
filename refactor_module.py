import re
import textwrap
from llm_client import LLMClient

class RefactorModule:
    def __init__(self):
        """Initialize the refactoring module and establish a shared LLM client connection."""
        self.llm_client = LLMClient()

    def refactor_c_code(self, original_c: str, abi_contract: dict) -> str:
        c_signature = abi_contract.get("signature", "")
        abi_rules = abi_contract.get("abi_rules", "")
        out_struct_name = abi_contract.get("out_struct_name", "No Return Value")

        system_prompt = textwrap.dedent("""
            You are a professional C language refactoring engineer and RISC-V low-level integration expert.
            Task: Delete the core computation loops in the original C code and accurately replace them with the specified extern RVV accelerated function calls.
        """).strip()

        if out_struct_name != "No Return Value":
            output_instruction = textwrap.dedent(f"""
                3. [No Output Allocation]: You **absolutely do not need** to declare `malloc` for the computation result.
                   Directly declare a local structure variable `{out_struct_name} result;` and pass its address `&result` as the first parameter.
                   After the call completes, the actual result data will be stored in `result.aligned`. Use this to replace the original result printing logic, and remember to call `free(result.allocated)` at the end.
            """).strip()
        else:
            output_instruction = "3. [No Return Value Handling]: This operator does not return a tensor structure. Pass the parameters directly according to the `extern` signature sequence."

        user_prompt_template = textwrap.dedent("""
            I have a piece of original C source code. The compiler has generated the corresponding RVV accelerated function declarations and necessary structures based on the RVV-DSL specification.

            [Confirmed Core Function Declaration and Structures]
            {c_signature}

            [Strict MLIR Calling Convention (ABI) Rules]
            MLIR expands each Tensor into multiple parameters. Strictly adhere to the following mapping:
            {abi_rules}

            Task Objectives:
            1. Place the specified structure definitions and `extern` declarations at the top of the file (must include `#include <stdint.h>` and `#include <stdlib.h>`).
            2. [Input Memory Flattening]: If the original code uses multi-dimensional array pointers (e.g., `double**`, `float***`), thoroughly refactor them into a single continuous 1D allocation (e.g., `malloc(n * m * sizeof(Type))`), and correct the corresponding array initialization and assignment logic.
            {output_instruction}
            4. [Precise Invocation]: Correctly call the `extern` function. For each input tensor, sequentially pass its "flattened 1D pointer" for both alloc and align, `0L` for offset, dimensional lengths for sizes, and step distances for strides (follow Row-major format, usually the innermost stride is 1).
            5. Absolutely retain the `main` function, timing logic, and result printing behavior (adjust print indices to match the 1D array or `result.aligned`).
            6. [Output ONLY pure C code], prohibiting any explanations or Markdown formatting.

            [Original C Code]
            {original_c}
        """).strip()

        user_prompt = user_prompt_template.format(
            c_signature=c_signature,
            abi_rules=abi_rules,
            output_instruction=output_instruction,
            original_c=original_c
        )

        provider_name = self.llm_client.provider.upper()
        print(f"  [LLM] Dynamically refactoring based on generalized ABI contract ({provider_name})...")
        
        try:
            raw_response = self.llm_client.generate(system_prompt, user_prompt, temperature=0.0)
        except Exception as e:
            raise RuntimeError(f"LLM refactoring failed: {str(e)}")
            
        return self._clean_markdown(raw_response)

    def _clean_markdown(self, text: str) -> str:
        text = text.strip()
        text = re.sub(r'^```[a-zA-Z]*\n', '', text)
        text = re.sub(r'\n```$', '', text)
        
        start_keywords = ["#include", "extern", "static", "void", "int", "/*"]
        first_idx = len(text)
        found = False
        
        for kw in start_keywords:
            idx = text.find(kw)
            if idx != -1 and idx < first_idx:
                first_idx = idx
                found = True
        
        return text[first_idx:].strip() if found else text.strip()