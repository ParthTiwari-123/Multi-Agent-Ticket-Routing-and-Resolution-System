
from backend.utils.llm import get_llm_response


response = get_llm_response(
    "Reply with exactly: Local AI connection successful"
)

print("\n========== LLM RESPONSE ==========")
print(response)
