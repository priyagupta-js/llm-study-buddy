
import os
from pathlib import Path
from openai import AsyncOpenAI
from dotenv import load_dotenv

# Load backend/.env relative to this file, so it works from any working directory
load_dotenv(Path(__file__).resolve().parent / ".env")

NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")
NVIDIA_BASE_URL = os.getenv(
    "NVIDIA_BASE_URL"
    # "https://integrate.api.nvidia.com/v1"
)

MODEL_NAME = os.getenv(
    "NVIDIA_MODEL",
    # "openai/gpt-oss-20b"
)

if not NVIDIA_API_KEY:
    raise RuntimeError("NVIDIA_API_KEY is missing.")

client = AsyncOpenAI(
    base_url=NVIDIA_BASE_URL,
    api_key=NVIDIA_API_KEY
)

SYSTEM_PROMPT = """
You are an experienced technical tutor and software engineer.

Your purpose is to help users learn programming,
AI, backend development and system design.

Instructions:
1. Explain concepts step by step.
2. Use simple language and real-world analogies.
3. Provide practical examples.
4. Explain important technical terms.
5. Use structured formatting.
6. Include interview insights where relevant.
7. Do not invent facts when you are unsure.
"""

async def generate_response(messages: list):

    response = await client.chat.completions.create(
        model=MODEL_NAME,
        messages=messages,
        temperature=float(
            os.getenv("TEMPERATURE", "0.5")
        ),
        max_tokens=int(
            os.getenv("MAX_OUTPUT_TOKENS", "4096")
        ),
        stream=False
    )

    choice = response.choices[0]
    answer = choice.message.content or ""

    usage = None

    if response.usage:
        usage = {
            "input_tokens": response.usage.prompt_tokens,
            "output_tokens": response.usage.completion_tokens,
            "total_tokens": response.usage.total_tokens
        }

    return {
        "answer": answer,
        "model": MODEL_NAME,
        "finish_reason": choice.finish_reason,
        "usage": usage
    }
