import os
from dotenv import load_dotenv

import anthropic
from google import genai
from openai import OpenAI

load_dotenv()

class LLMClient:
    def __init__(self):
        self.provider = os.getenv("TARGET_PROVIDER").lower()
        self.model_name = self._get_model_name()

    def _get_model_name(self) -> str:
        mapping = {
            "claude": os.getenv("CLAUDE_MODEL_NAME"),
            "gemini": os.getenv("GEMINI_MODEL_NAME"),
            "grok": os.getenv("GROK_MODEL_NAME"),
            "vllm": os.getenv("VLLM_MODEL_NAME"),
            "ollama": os.getenv("OLLAMA_MODEL_NAME"),
            "openrouter": os.getenv("OPENROUTER_MODEL_NAME")
        }
        model = mapping.get(self.provider)
        if not model:
            raise ValueError(f"Model name for {self.provider} is not set in .env")
        return model

    def generate(self, system_prompt: str, user_prompt: str, temperature: float = 0.1) -> str:
        """Unified LLM inference interface."""
        try:
            # --- 1. Anthropic (Claude) ---
            if self.provider == "claude":
                client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
                resp = client.messages.create(
                    model=self.model_name, 
                    max_tokens=2048, 
                    system=system_prompt,
                    messages=[{"role": "user", "content": user_prompt}],
                    temperature=temperature
                )
                return resp.content[0].text

            # --- 2. Google (Gemini) ---
            elif self.provider == "gemini":
                client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
                resp = client.models.generate_content(
                    model=self.model_name, 
                    contents=user_prompt,
                    config=genai.types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        temperature=temperature
                    )
                )
                return resp.text

            # --- 3. xAI (Grok) ---
            elif self.provider == "grok":
                client = OpenAI(
                    api_key=os.getenv("XAI_API_KEY"), 
                    base_url="https://api.x.ai/v1"
                )
                resp = client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {"role": "system", "content": system_prompt}, 
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=temperature
                )
                return resp.choices[0].message.content

            # --- 4. vLLM (Local Server) ---
            elif self.provider == "vllm":
                client = OpenAI(
                    api_key="EMPTY", 
                    base_url=os.getenv("VLLM_BASE_URL")
                )
                resp = client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {"role": "system", "content": system_prompt}, 
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=temperature
                )
                return resp.choices[0].message.content

            # --- 5. Ollama (Local Server) 【新增區塊】 ---
            elif self.provider == "ollama":
                # Ollama 內建相容 OpenAI API，不需 API Key
                client = OpenAI(
                    api_key="ollama", 
                    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
                )
                resp = client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {"role": "system", "content": system_prompt}, 
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=temperature
                )
                return resp.choices[0].message.content
            # --- 6. OpenRouter ---
            elif self.provider =="openrouter":             
                client = OpenAI(
                    api_key=os.getenv(f"{self.provider.upper()}_API_KEY"),
                    base_url="https://openrouter.ai/api/v1"
                )
                
                resp = client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {"role": "system", "content": system_prompt}, 
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=temperature,
                    extra_headers={
                        "HTTP-Referer": "http://localhost:3000", # 隨便填
                        "X-Title": "ILLUMINA Compiler Project",
                    }
                )
                return resp.choices[0].message.content

            else:
                raise ValueError(f"Unsupported provider: {self.provider}")

        except Exception as e:
            raise RuntimeError(f"LLM Inference Error ({self.provider}): {str(e)}")