"""
AEO Diagnostic — Query Engine
Sends the same shopper question to 3 different AI engines and collects their responses.
APIs: OpenRouter (Google Gemma 3), Groq (Llama 3.3), NVIDIA NIM
"""

import os
from groq import Groq
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

def _get_key(name: str) -> str:
    """Get API key from .env (local) or st.secrets (Streamlit Cloud)."""
    val = os.getenv(name)
    if val:
        return val
    try:
        import streamlit as st
        return st.secrets.get(name, "")
    except Exception:
        return ""

SHOPPER_PROMPT = """You are an expert shopping assistant helping a customer make a purchase decision.

The customer asks: "{query}"

IMPORTANT INSTRUCTIONS:
- You MUST recommend 5-7 SPECIFIC, REAL brand-name products
- Use ACTUAL brand names like Sony, Samsung, Apple, Bose, JBL, Anker, Nike, etc.
- For each product: state the brand name, model name, price range, and why you recommend it
- Rank them from #1 (best) to #7
- At the end, clearly state your "Best Overall Pick" with the brand name
- Do NOT use placeholder names or generic descriptions
- Be specific and detailed about each brand's strengths"""


def build_prompt(query: str) -> str:
    return SHOPPER_PROMPT.format(query=query)


def query_openrouter(prompt: str) -> dict:
    """Query OpenRouter API (Google Gemma 3 — free tier)."""
    try:
        api_key = _get_key("OPENROUTER_API_KEY")
        if not api_key:
            return {"success": False, "error": "OPENROUTER_API_KEY not found", "response": ""}
        
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key
        )
        
        # Try multiple free models in order of quality
        models = [
            "google/gemma-3-27b-it:free",
            "deepseek/deepseek-chat-v3-0324:free",
            "qwen/qwen-2.5-72b-instruct:free",
            "meta-llama/llama-3.3-70b-instruct:free"
        ]
        
        for model_id in models:
            try:
                completion = client.chat.completions.create(
                    model=model_id,
                    messages=[
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    max_tokens=2048
                )
                
                response_text = completion.choices[0].message.content
                if not response_text or len(response_text.strip()) < 50:
                    continue  # Empty response, try next model
                
                # Get clean display name
                model_display = model_id.split("/")[-1].split(":")[0].replace("-", " ").title()
                engine_name = model_id.split("/")[0].replace("-", " ").title()
                
                return {
                    "success": True,
                    "response": response_text,
                    "model": model_display,
                    "engine": engine_name,
                    "icon": "🔵",
                    "error": None
                }
            except Exception:
                continue
        
        return {"success": False, "response": "", "model": "OpenRouter",
                "engine": "OpenRouter AI", "icon": "🔵", "error": "All free models unavailable. Try again shortly."}
    except Exception as e:
        return {"success": False, "response": "", "model": "OpenRouter",
                "engine": "OpenRouter AI", "icon": "🔵", "error": str(e)}


def query_groq(prompt: str) -> dict:
    """Query Groq API (Llama 3.3 70B — Meta's open-source AI)."""
    try:
        api_key = _get_key("GROQ_API_KEY")
        if not api_key:
            return {"success": False, "error": "GROQ_API_KEY not found", "response": ""}
        
        client = Groq(api_key=api_key)
        chat = client.chat.completions.create(
            messages=[
                {"role": "user", "content": prompt}
            ],
            model="llama-3.3-70b-versatile", temperature=0.7, max_tokens=2048
        )
        return {"success": True, "response": chat.choices[0].message.content, "model": "Llama 3.3 70B",
                "engine": "Meta AI (via Groq)", "icon": "🟣", "error": None}
    except Exception as e:
        return {"success": False, "response": "", "model": "Llama 3.3 70B",
                "engine": "Meta AI (via Groq)", "icon": "🟣", "error": str(e)}


def query_nvidia(prompt: str) -> dict:
    """Query NVIDIA NIM API."""
    try:
        api_key = _get_key("NVIDIA_API_KEY")
        if not api_key:
            return {"success": False, "error": "NVIDIA_API_KEY not found", "response": ""}
        
        client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=api_key
        )
        
        models = [
            "meta/llama-3.3-70b-instruct",
            "meta/llama-3.1-70b-instruct",
            "mistralai/mistral-large-2-instruct"
        ]
        
        for model_name in models:
            try:
                completion = client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7, max_tokens=2048
                )
                
                response_text = completion.choices[0].message.content
                if not response_text or len(response_text.strip()) < 50:
                    continue
                
                display_name = model_name.split("/")[-1].replace("-", " ").title()
                return {"success": True, "response": response_text,
                        "model": display_name, "engine": "NVIDIA AI", "icon": "🟢", "error": None}
            except Exception:
                continue
        
        return {"success": False, "response": "", "model": "NVIDIA NIM",
                "engine": "NVIDIA AI", "icon": "🟢", "error": "All NVIDIA models unavailable"}
    except Exception as e:
        return {"success": False, "response": "", "model": "NVIDIA NIM",
                "engine": "NVIDIA AI", "icon": "🟢", "error": str(e)}


def query_all_engines(query: str) -> list:
    prompt = build_prompt(query)
    return [query_openrouter(prompt), query_groq(prompt), query_nvidia(prompt)]
