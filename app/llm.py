import os
from typing import List
from dotenv import load_dotenv
from openai import OpenAI
from .schemas import ChatMessage

load_dotenv()

def _client() -> OpenAI | None:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return None
    base_url = os.getenv("OPENAI_BASE_URL", None)
    return OpenAI(api_key=api_key, base_url=base_url)

def generate_reply(messages: List[ChatMessage]) -> str:
    # Minimal policy: limit to two assistant turns per request
    user_last = ""
    for m in reversed(messages):
        if m.role == "user":
            user_last = m.content.strip()
            break

    client = _client()
    if client is None:
        base = (
            "Mock (No LLM key) • Agents: planner→synthesizer\n"
            "Plan: identify infection, suggest first-line, dose, duration, safety note.\n"
        )
        return f"{base}Draft: For uncomplicated UTI in non-pregnant adult without red flags, consider nitrofurantoin 100 mg BID x 5 days. Input: {user_last[:120]}"

    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    # Multi-agent orchestration (max two calls):
    # 1) Planner: produce a compact plan JSON-like outline
    # 2) Synthesizer: generate the final concise guidance using the plan

    planner_prompt = (
        "You are Planner, part of a clinical Antibiotic Stewardship Agent.\n"
        "Given brief outpatient notes, produce a compact plan focusing on: likely_infection, likely_pathogens, first_line, dose, duration, safety_note, caveat.\n"
        "Respond as minimal JSON-ish text (no code fences), with concise strings.\n"
    )

    planner_completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": planner_prompt},
            *[{"role": m.role, "content": m.content} for m in messages[-6:]],
        ],
        temperature=0.0,
    )
    plan_text = planner_completion.choices[0].message.content or "{}"

    synthesizer_prompt = (
        "You are Synthesizer, collaborating with Planner in an Antibiotic Stewardship Agent.\n"
        "Using the provided plan and the clinician's brief notes, draft a concise outpatient antibiotic suggestion.\n"
        "Output sections in this order with short lines: \n"
        "Likely Pathogen(s): ...\nFirst-line: ...\nDose/Duration: ...\nSafety Note: ...\nCaveat: ...\n"
        "Keep it compact and neutral. Do not provide medical advice. Demo/testing only."
    )

    synthesizer_completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": synthesizer_prompt},
            {"role": "user", "content": f"Plan: {plan_text}"},
            {"role": "user", "content": f"Clinician notes: {user_last}"},
        ],
        temperature=0.1,
    )
    return synthesizer_completion.choices[0].message.content or "No response."


