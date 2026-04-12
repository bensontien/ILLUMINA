import os
import textwrap
from llm_client import LLMClient

# ==========================================
# Module 2 Accessory: Semantic Analysis and Lifting to RVV-DSL
# ==========================================
class AnalysisModule:
    def __init__(self):
        self.system_prompt_path = os.getenv("SYSTEM_PROMPT_PATH", "doc/rvv_dsl.md")
        self.llm_client = LLMClient()
        
        try:
            with open(self.system_prompt_path, "r", encoding="utf-8") as f:
                self.system_prompt = f.read()
        except FileNotFoundError:
            raise FileNotFoundError(f"Cannot find RVV-DSL specification file: {self.system_prompt_path}")

    def _build_extraction_prompt(self, c_code: str) -> str:
        """Build the semantic extraction prompt."""
        prompt_template = textwrap.dedent("""
            You are the 'Semantic Extractor' within the ILLUMINA framework.
            Your task is to analyze the legacy C code below and lift the compute-intensive blocks suitable for RISC-V RVV acceleration into RVV-DSL.

            Execution steps and rules:
            1. Scan and Identify: Locate compute-intensive blocks (e.g., nested loops, matrix operations, signal processing).
            2. Noise Filtering: Ignore all system operations unrelated to mathematical computations (e.g., printf, file I/O, malloc).
            3. Semantic Lifting: Rewrite the identified scalar logic into corresponding RVV-DSL kernel primitives, strictly adhering to the 'RVV-DSL Language Specification Whitepaper' provided in the system prompt.
            4. Format Constraints: Output ONLY the RVV-DSL code so the downstream compiler parser can read it directly. Do not include any Markdown formatting, explanations, greetings, or reasoning processes.
            5. Dynamic Shapes: If array dimensions in the source code are unknown constants (e.g., NI, NJ), use the dynamic shape '?' in the Tensor declaration or retain the original variable names. Never guess or hardcode numbers.

            Legacy C Code:
            ```c
            {c_code}
            ```
        """).strip()
        
        return prompt_template.format(c_code=c_code)

    def lift_to_dsl(self, c_code: str) -> str:
        """Call the LLM to lift C code semantics into RVV-DSL."""
        user_prompt = self._build_extraction_prompt(c_code)
        
        try:
            return self.llm_client.generate("", self.system_prompt + "\n\n" + user_prompt)
        except Exception as e:
            return f"Error during inference: {str(e)}"