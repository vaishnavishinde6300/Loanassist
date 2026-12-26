"""app/llm.py: the only place LoanAssist talks to a model."""
"""app/llm.py: One ask(), any OpenAI-compatible provider."""


import os 
import time 

from functools import lru_cache

from dotenv import load_dotenv
from openai import OpenAI

# app/llm: Day 3 change. Split the transport (chat) from the use case (ask).
from pathlib import Path
from app.prompts import build_faq_messages

load_dotenv() 

PROVIDERS = {
    "groq": {"base_url": "https://api.groq.com/openai/v1", "key_env": "GROQ_API_KEY",
            "model": "llama-3.1-8b-instant"},
    "ollama": {"base_url": "http://localhost:11434/v1", "key_env": None,               
               "model": "llama3.2:3b"},
}

SYSTEM_PROMPT = ( 
    "You are LoanAssist, an assistant for a retail bank's personal loans. " 
    "Answer in at most 4 sentences. If you are not sure, say so. " 
    "Never promise approval: final decisions are made by a loan officer." 
)

@lru_cache                         # build each client once, reuse its connection pool
def get_client(provider: str) -> OpenAI:
      cfg = PROVIDERS[provider]
      api_key = os.environ[cfg["key_env"]] if cfg["key_env"] else "ollama" # Ollama ignore the key
      return OpenAI(base_url=cfg["base_url"], api_key=api_key, timeout=60)

def chat(messages: list[dict], provider: str | None = None,
         temperature: float = 0.2, max_tokens: int = 300) -> dict:
    provider = provider or os.getenv("LLM_PROVIDER", "groq")
    model = os.getenv(f"{provider.upper()}_MODEL", PROVIDERS[provider]["model"])
    start = time.perf_counter()
    resp = get_client(provider).chat.completions.create(
         model=model, messages=messages, temperature=temperature, max_tokens=max_tokens
    )
    choice = resp.choices[0]
    return {"provider": provider, "model": model, "answer": choice.message.content,
            "finish_reason": choice.finish_reason,
            "prompt_tokens": resp.usage.completion_tokens,
            "latency_s": round(time.perf_counter() - start, 2)
    }

def ask(question: str, provider: str | None = None, version: str = "v3") -> dict:
     policy = Path("data/faq.md").read_text(encoding="utf-8")
     result = chat(build_faq_messages(question, policy, version), provider, temperature=0)
     return result | {"prompt_version": version}    # log which prompt produced this


if __name__ == "__main__":    
    print(ask("मुझे पर्सनल लोन लेने के लिए कौन-कौन से दस्तावेज़ों की आवश्यकता होगी?"))

def call_cost_usd(prompt_tokens, completion_tokens, in_per_million, out_per_million):    
     return prompt_tokens / 1e6 * in_per_million + completion_tokens / 1e6 * out_per_million 

# Illustrative prices only: look up your model's current prices 
per_call = call_cost_usd(71, 64, in_per_million=0.05, out_per_million=0.08) 
print(f"per call: ${per_call:.7f}   per 1M calls: ${per_call * 1e6:,.2f}")
