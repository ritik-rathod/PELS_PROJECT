from backend.config import should_use_api
from backend.fallback_engine import evaluate_prompt_fallback
from backend.llm_client import evaluate_with_llm


async def evaluate_prompt(prompt: str) -> dict:
    if should_use_api():
        try:
            print("\n========== USING API MODE ==========\n")

            result = await evaluate_with_llm(prompt)

            print("\n========== API SUCCESS ==========\n")

            result["mode"] = "API"
            return result

        except Exception as e:
            import traceback

            print("\n========== API ERROR ==========")
            traceback.print_exc()
            print("================================\n")

            result = evaluate_prompt_fallback(prompt)
            result["mode"] = "FALLBACK (API error)"
            return result

    else:
        print("\n========== USING FALLBACK MODE ==========\n")
        return evaluate_prompt_fallback(prompt)