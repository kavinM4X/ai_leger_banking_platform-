import json
import re
import requests
from config import OLLAMA_BASE_URL, OLLAMA_MODEL
from prompts import COLLECTION_SYSTEM_PROMPT, SPEND_BRIEF_SYSTEM_PROMPT, MORNING_BRIEF_SYSTEM_PROMPT

def call_ollama(system_text: str, user_text: str, json_format: bool = False) -> str:
    url = f"{OLLAMA_BASE_URL}/api/chat"
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {"role": "system", "content": system_text},
            {"role": "user", "content": user_text}
        ],
        "stream": False
    }
    if json_format:
        payload["format"] = "json"

    response = requests.post(url, json=payload, timeout=90).json()
    
    if "message" in response and "content" in response["message"]:
        return response["message"]["content"].strip()
    elif "response" in response:
        return response["response"].strip()
    else:
        raise Exception(f"Ollama response error: {response}")

async def generate_call_script(context: dict) -> dict:
    user_prompt = f"Context:\n{json.dumps(context, indent=2)}"
    try:
        raw_response = call_ollama(COLLECTION_SYSTEM_PROMPT, user_prompt, json_format=True)
        clean_text = raw_response.replace("```json", "").replace("```", "").strip()
        match = re.search(r'\{[\s\S]*\}', clean_text)
        if match:
            clean_text = match.group(0)
        parsed = json.loads(clean_text)

        if "priority" not in parsed or parsed["priority"] not in ["HIGH", "MEDIUM", "LOW"]:
            parsed["priority"] = "MEDIUM"
        if "reason" not in parsed:
            parsed["reason"] = "Overdue loan balance settlement required."
        if "recommended_action" not in parsed:
            parsed["recommended_action"] = "Contact customer to agree on payment plan."
        if "call_script" not in parsed or not isinstance(parsed["call_script"], dict):
            parsed["call_script"] = {
                "greeting": "Hello, this is Ledger Bank calling.",
                "reason_for_call": "We are reaching out regarding your account payment.",
                "current_status": "Your account has an overdue balance.",
                "request": "Could you please clear the outstanding amount?",
                "next_step": "We will update your account once payment is processed."
            }
        return parsed
    except Exception as e:
        print("Call script LLM error:", e)
        raise Exception("Unable to generate a valid collection response.")

async def generate_spend_brief(context: dict) -> dict:
    user_prompt = f"Context:\n{json.dumps(context, indent=2)}"
    try:
        raw_response = call_ollama(SPEND_BRIEF_SYSTEM_PROMPT, user_prompt, json_format=True)
        clean_text = raw_response.replace("```json", "").replace("```", "").strip()
        match = re.search(r'\{[\s\S]*\}', clean_text)
        if match:
            clean_text = match.group(0)
        parsed = json.loads(clean_text)

        if "greeting" not in parsed:
            parsed["greeting"] = "Hello! Here is your monthly spend summary."
        if "spending_analysis" not in parsed:
            parsed["spending_analysis"] = "Your spending is tracked across categories."
        if "anomaly_warning" not in parsed:
            parsed["anomaly_warning"] = "No significant spending anomalies were detected."
        return parsed
    except Exception as e:
        print("Spend brief LLM error:", e)
        raise Exception("Unable to generate a valid spend brief response.")

async def generate_morning_brief(top5_customers: list) -> str:
    lines = []
    for c in top5_customers:
        line = f"Name: {c.get('account_title', 'Customer')}\nPriority: {c.get('priority', 'MEDIUM')}\nOverdue Days: {c.get('overdueDays', 0)}\nOutstanding Amount: ₹{c.get('loanAmount', 0)}\nIssues: {'; '.join(c.get('issues', []))}\nAnomaly: {'Yes' if c.get('suspicious') else 'No'}"
        lines.append(line)
    
    user_prompt = "TOP 5 CUSTOMERS:\n\n" + "\n\n".join(lines)
    try:
        return call_ollama(MORNING_BRIEF_SYSTEM_PROMPT, user_prompt, json_format=False)
    except Exception as e:
        print("Morning brief LLM error:", e)
        return "AI morning brief is currently unavailable."
