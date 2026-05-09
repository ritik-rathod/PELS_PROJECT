import httpx
import json
import re

from backend.config import OPENAI_API_KEY, GROQ_API_KEY, MODEL_NAME

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
OPENAI_BASE_URL = "https://api.openai.com/v1"

SYSTEM_PROMPT = """
You are a prompt engineering evaluator.

You must return ONLY valid JSON.

Return this exact structure:

{
  "scores": {
    "clarity": 0,
    "specificity": 0,
    "context_depth": 0,
    "task_definition": 0,
    "constraints_quality": 0,
    "structure": 0
  },
  "feedback": "",
  "improved_prompt": "",
  "reasoning": {
    "clarity": "",
    "specificity": "",
    "context_depth": "",
    "task_definition": "",
    "constraints_quality": "",
    "structure": ""
  }
}
"""


def _get_api_config():
    if GROQ_API_KEY:
        return GROQ_API_KEY, GROQ_BASE_URL, MODEL_NAME or "llama3-70b-8192"

    if OPENAI_API_KEY:
        return OPENAI_API_KEY, OPENAI_BASE_URL, MODEL_NAME or "gpt-4o-mini"

    return None, None, None


async def evaluate_with_llm(prompt: str) -> dict:
    api_key, base_url, model = _get_api_config()

    if not api_key:
        raise Exception("No API key found")

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": f"Evaluate this prompt:\n\n{prompt}"
            }
        ],
        "temperature": 0.2,
        "max_tokens": 1200
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            f"{base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json=payload
        )

    print("STATUS:", response.status_code)
    print("RAW RESPONSE:", response.text)

    response.raise_for_status()

    data = response.json()

    content = data["choices"][0]["message"]["content"]

    print("CONTENT:\n", content)

    # Remove markdown blocks
    content = content.replace("```json", "")
    content = content.replace("```", "")
    content = content.strip()

    # Extract JSON safely
    match = re.search(r"\{.*\}", content, re.DOTALL)

    if not match:
        raise Exception("No valid JSON found in response")

    json_text = match.group(0)

    result = json.loads(json_text)

    scores = result["scores"]

    weights = {
        "clarity": 0.20,
        "specificity": 0.20,
        "context_depth": 0.15,
        "task_definition": 0.20,
        "constraints_quality": 0.15,
        "structure": 0.10,
    }

    final_score = round(
        sum(scores[k] * weights[k] for k in weights),
        2
    )

    return {
        "mode": "API",
        "scores": scores,
        "final_score": final_score,
        "feedback": result.get("feedback", ""),
        "improved_prompt": result.get("improved_prompt", ""),
        "reasoning": result.get("reasoning", {})
    }