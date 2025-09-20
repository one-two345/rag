# import os
# import json
# import re
# import requests
# from fastapi import FastAPI
# from pydantic import BaseModel
# from typing import Dict, Any
# from langchain.memory import ConversationBufferMemory
# from app.retriever.retriever import HybridRetriever

# app = FastAPI()
# retriever = HybridRetriever()
# memory = ConversationBufferMemory(memory_key="chat_history")

# # ----------------------------
# # Config
# # ----------------------------
# API_TOKEN = os.getenv("API_TOKEN")
# if not API_TOKEN:
#     raise RuntimeError("❌ API token not found. Set API_TOKEN in your environment.")

# headers = {
#     "Content-Type": "application/json",
#     "Authorization": f"Bearer {API_TOKEN}"
# }
# url = "https://api.deepinfra.com/v1/openai/chat/completions"

# # ----------------------------
# # Request Models
# # ----------------------------
# class QueryRequest(BaseModel):
#     query: str
#     top_k: int = 10

# class WeeklyPlanRequest(BaseModel):
#     key_result: str
#     top_k: int = 10

# class DailyPlanRequest(BaseModel):
#     annual_key_result: str
#     top_k: int = 10

# # ----------------------------
# # Utility
# # ----------------------------
# def call_deepinfra(prompt: str, max_tokens: int = 2048) -> str:
#     payload = {
#         "model": "mistralai/Mistral-7B-Instruct-v0.2",
#         "messages": [
#             {"role": "system", "content": "You are a JSON-only OKR copilot."},
#             {"role": "user", "content": prompt}
#         ],
#         "max_tokens": max_tokens,
#         "temperature": 0.3
#     }

#     response = requests.post(url, headers=headers, json=payload)
#     response.raise_for_status()
#     result = response.json()
#     return result["choices"][0]["message"]["content"]

# def clean_json_output(answer_raw: str) -> dict:
#     answer_clean = re.sub(r"^```json\s*|```$", "", answer_raw, flags=re.DOTALL).strip()
#     return json.loads(answer_clean)

# # ----------------------------
# # Endpoints
# # ----------------------------
# @app.post("/weekly-plan")
# def weekly_plan(req: WeeklyPlanRequest):
#     chunks = retriever.retrieve(req.key_result, req.top_k)
#     context = "\n\n".join(c["text"] for c in chunks)

#     prompt = (
#         f"You are an AI assistant generating a weekly plan for the Key Result.\n\n"
#         f"Key Result: {req.key_result}\n\n"
#         f"Relevant context:\n{context}\n\n"
#         f"Rules:\n"
#         f"- Return JSON only.\n"
#         f"- Generate a maximum of 4 tasks.\n"
#         f"- Output format:\n"
#         f'{{ "WeeklyTasks": [ {{ "title": "...", "target": <number>, "weight": <number>, "priority": "high|medium|low" }} ] }}\n'
#         f"- Target MUST always be numeric.\n"
#         f"- Weight shows importance (sum can be ≤ 100)."
#     )

#     raw = call_deepinfra(prompt)
#     try:
#         answer_json = clean_json_output(raw)
#     except json.JSONDecodeError:
#         return {"error": "Invalid JSON", "raw_answer": raw}

#     return {"weekly_plan": answer_json}

# @app.post("/daily-plan")
# def daily_plan(req: DailyPlanRequest):
#     # Retrieve context based on the weekly task / key result
#     chunks = retriever.retrieve(req.annual_key_result, req.top_k)
#     context = "\n\n".join(c["text"] for c in chunks)

#     # Construct prompt with strict rules
#     prompt = (
#         f"You are an AI assistant generating a daily plan for a given weekly task / Key Result.\n\n"
#         f"Weekly Task / Key Result: {req.annual_key_result}\n\n"
#         f"Relevant context:\n{context}\n\n"
#         f"Rules:\n"
#         f"- Return JSON only.\n"
#         f"- Generate a maximum of 3 tasks.\n"
#         f"- Each task must have:\n"
#         f'  - "title": string\n'
#         f'  - "weight": number\n'
#         f'  - "priority": "high", "medium", or "low"\n'
#         f"- Do NOT include any numeric target or metric.\n"
#         f"- Output format exactly like:\n"
#         f'{{ "DailyTasks": [ {{ "title": "...", "weight": 10, "priority": "high" }}, ... ] }}'
#         f"- Weight shows importance (sum can be ≤ 100)."
#     )

#     # Call the model
#     raw = call_deepinfra(prompt, max_tokens=1024)  # smaller max_tokens since tasks are short

#     # Clean JSON output
#     try:
#         answer_json = clean_json_output(raw)
#     except json.JSONDecodeError:
#         return {"error": "Invalid JSON from model", "raw_answer": raw}

#     return {"daily_plan": answer_json}


import os
import json
import re
import requests
from fastapi import FastAPI
from pydantic import BaseModel
from langchain.memory import ConversationBufferMemory
# ✅ Import retrievers from correct files
from app.retriever.retriever import HybridRetriever as OKRRetriever
from app.retriever.retriever_planning import HybridRetriever as PlanningRetriever


# ----------------------------
# Setup
# ----------------------------
app = FastAPI()
okr_retriever = OKRRetriever()
planning_retriever = PlanningRetriever()
memory = ConversationBufferMemory(memory_key="chat_history")

# Ensure API token is set
API_TOKEN = os.getenv("API_TOKEN")
if not API_TOKEN:
    raise RuntimeError("❌ API token not found. Set API_TOKEN in your environment.")

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_TOKEN}"
}
url = "https://api.deepinfra.com/v1/openai/chat/completions"

# ----------------------------
# Request Models
# ----------------------------
class QueryRequest(BaseModel):
    query: str
    top_k: int = 10

class WeeklyPlanRequest(BaseModel):
    key_result: str
    top_k: int = 10

class DailyPlanRequest(BaseModel):
    annual_key_result: str
    top_k: int = 10

# ----------------------------
# Utilities
# ----------------------------
def call_deepinfra(prompt: str, max_tokens: int = 2048) -> str:
    payload = {
        "model": "mistralai/Mistral-7B-Instruct-v0.2",
        "messages": [
            {"role": "system", "content": "You are a JSON-only OKR copilot."},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": max_tokens,
        "temperature": 0.3
    }

    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()
    result = response.json()
    return result["choices"][0]["message"]["content"]

def clean_json_output(answer_raw: str) -> dict:
    answer_clean = re.sub(r"^```json\s*|```$", "", answer_raw, flags=re.DOTALL).strip()
    return json.loads(answer_clean)

# ----------------------------
# Endpoints
# ----------------------------
@app.post("/chat")
def chat(req: QueryRequest):
    # Retrieve relevant chunks
    chunks = okr_retriever.retrieve(req.query, req.top_k)
    context = "\n\n".join(c["text"] for c in chunks)

    # Load memory
    past_memory = memory.load_memory_variables({}).get("chat_history", "")

    # Build prompt
    prompt = (
        f"You are a JSON-only AI assistant generating Key Results (KRs) for OKRs.\n\n"
        f"Objective: {req.query}\n\n"
        f"Relevant context (optional inspiration):\n{context}\n\n"
        f"Rules:\n"
        f"- Suggest exactly 3 Key Results for the objective.\n"
        f"- Each KR must have a 'metric_type' field (achieved, milestone, numeric, percentage, currency).\n"
        f"- For 'milestone': include a 'milestones' list with sub-milestones (title + weight). "
        f"Do NOT include initial_value/target_value for milestones.\n"
        f"- For 'achieved': do NOT include initial_value, target_value, milestones, or status.\n"
        f"- For numeric/percentage/currency: include initial_value and target_value.\n"
        f"- Parent KR weight should equal sum of sub-milestones weights.\n"
        f"- Return ONLY valid JSON:\n"
        f'{{ "Key Results": [ {{...}}, {{...}}, {{...}} ] }}'
    )

    raw = call_deepinfra(prompt, max_tokens=4096)

    try:
        answer_json = clean_json_output(raw)
    except json.JSONDecodeError:
        return {"error": "Invalid JSON", "raw_answer": raw}

    memory.save_context({"input": req.query}, {"output": json.dumps(answer_json)})

    return {"answer": answer_json, "context": context}

@app.post("/weekly-plan")
def weekly_plan(req: WeeklyPlanRequest):
    chunks = planning_retriever.retrieve(req.key_result, req.top_k)
    context = "\n\n".join(c["text"] for c in chunks)

    prompt = (
        f"You are an AI assistant generating a weekly plan for the Key Result.\n\n"
        f"Key Result: {req.key_result}\n\n"
        f"Relevant context:\n{context}\n\n"
        f"Rules:\n"
        f"- Return JSON only.\n"
        f"- Generate a maximum of 4 tasks.\n"
        f"- Each task must have:\n"
        f'  - "title"\n'
        f'  - "target" (numeric)\n'
        f'  - "weight"\n'
        f'  - "priority" (high/medium/low)\n'
        f"- Output format:\n"
        f'{{ "WeeklyTasks": [ {{ "title": "...", "target": 10, "weight": 20, "priority": "high" }} ] }}'
    )

    raw = call_deepinfra(prompt)
    try:
        answer_json = clean_json_output(raw)
    except json.JSONDecodeError:
        return {"error": "Invalid JSON", "raw_answer": raw}

    return {"weekly_plan": answer_json}

@app.post("/daily-plan")
def daily_plan(req: DailyPlanRequest):
    chunks = planning_retriever.retrieve(req.annual_key_result, req.top_k)
    context = "\n\n".join(c["text"] for c in chunks)

    prompt = (
        f"You are an AI assistant generating a daily plan for a weekly task / annual Key Result.\n\n"
        f"Input: {req.annual_key_result}\n\n"
        f"Relevant context:\n{context}\n\n"
        f"Rules:\n"
        f"- Return JSON only.\n"
        f"- Generate a maximum of 3 tasks.\n"
        f"- Each task must have:\n"
        f'  - "title": string\n'
        f'  - "weight": number\n'
        f'  - "priority": "high" | "medium" | "low"\n'
        f"- Do NOT include targets or metrics.\n"
        f"- Output format:\n"
        f'{{ "DailyTasks": [ {{ "title": "...", "weight": 10, "priority": "high" }}, ... ] }}'
    )

    raw = call_deepinfra(prompt, max_tokens=1024)
    try:
        answer_json = clean_json_output(raw)
    except json.JSONDecodeError:
        return {"error": "Invalid JSON", "raw_answer": raw}

    return {"daily_plan": answer_json, "context": context}
