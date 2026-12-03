"""app/llm.py: the only place LoanAssist talks to a model."""

import os 
import time 

from dotenv import load_dotenv 
from groq import Groq 

load_dotenv() 
client = Groq(api_key=os.environ["GROQ_API_KEY"]) 
MODEL = os.getenv("LLM_MODEL", "llama-3.1-8b-instant")

SYSTEM_PROMPT = ( 
    "You are LoanAssist, an assistant for a retail bank's personal loans. " 
    "Answer in at most 4 sentences. If you are not sure, say so. " 
    "Never promise approval: final decisions are made by a loan officer." 
)

def ask(question: str, temperature: float = 1, max_tokens: int = 120) -> dict:

        start = time.perf_counter()    
        resp = client.chat.completions.create(        
          model=MODEL,        
          messages=[            
               {"role": "system", "content": SYSTEM_PROMPT},            
               {"role": "user", "content": question},        
            ],        
            temperature=temperature,        
            max_tokens=max_tokens,    
        )

        choice = resp.choices[0]    
        return {        
            "answer": choice.message.content,        
            "finish_reason": choice.finish_reason,        
            "prompt_tokens": resp.usage.prompt_tokens,        
            "completion_tokens": resp.usage.completion_tokens,        
            "latency_s": round(time.perf_counter() - start, 2),    
        }

if __name__ == "__main__":    
    print(ask("मुझे पर्सनल लोन लेने के लिए कौन-कौन से दस्तावेज़ों की आवश्यकता होगी?"))

def call_cost_usd(prompt_tokens, completion_tokens, in_per_million, out_per_million):    
     return prompt_tokens / 1e6 * in_per_million + completion_tokens / 1e6 * out_per_million 

# Illustrative prices only: look up your model's current prices 
per_call = call_cost_usd(71, 64, in_per_million=0.05, out_per_million=0.08) 
print(f"per call: ${per_call:.7f}   per 1M calls: ${per_call * 1e6:,.2f}")
