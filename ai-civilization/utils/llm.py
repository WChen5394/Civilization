# utils/llm.py
import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

# try import openai if installed
try:
    import openai
except Exception:
    openai = None

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai").lower()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
LLM_TIMEOUT = int(os.getenv("LLM_TIMEOUT", "15"))

if openai and OPENAI_API_KEY:
    openai.api_key = OPENAI_API_KEY

def call_openai(prompt: str, max_tokens: int = 200, temperature: float = 0.6):
    if not openai or not OPENAI_API_KEY:
        return None
    try:
        resp = openai.ChatCompletion.create(
            model=OPENAI_MODEL,
            messages=[{"role":"system","content":"You are a concise assistant that outputs valid JSON when requested."},
                      {"role":"user","content": prompt}],
            max_tokens=max_tokens,
            temperature=temperature,
            timeout=LLM_TIMEOUT
        )
        text = resp.choices[0].message.content.strip()
        return text
    except Exception:
        return None

def call_deepseek(prompt: str, max_tokens: int = 200, temperature: float = 0.6):
    if not DEEPSEEK_API_KEY:
        return None
    try:
        url = f"{DEEPSEEK_BASE_URL}/completions"
        headers = {"Authorization": f"Bearer {DEEPSEEK_API_KEY}", "Content-Type":"application/json"}
        data = {
            "model": "gpt-4o",
            "prompt": prompt,
            "max_tokens": max_tokens,
            "temperature": temperature
        }
        r = requests.post(url, headers=headers, json=data, timeout=LLM_TIMEOUT)
        if r.status_code == 200:
            j = r.json()
            if "choices" in j and len(j["choices"])>0:
                return j["choices"][0].get("text") or j["choices"][0].get("message", {}).get("content")
            if "text" in j:
                return j["text"]
        return None
    except Exception:
        return None

def call_llm(prompt: str, max_tokens: int = 200, temperature: float = 0.6):
    provider = LLM_PROVIDER
    if provider == "openai":
        r = call_openai(prompt, max_tokens=max_tokens, temperature=temperature)
        if r is not None:
            return r
        return call_deepseek(prompt, max_tokens=max_tokens, temperature=temperature)
    elif provider == "deepseek":
        r = call_deepseek(prompt, max_tokens=max_tokens, temperature=temperature)
        if r is not None:
            return r
        return call_openai(prompt, max_tokens=max_tokens, temperature=temperature)
    else:
        # try both
        r = call_openai(prompt, max_tokens=max_tokens, temperature=temperature)
        if r:
            return r
        return call_deepseek(prompt, max_tokens=max_tokens, temperature=temperature)
