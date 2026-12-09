
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Literal

from backend.llm_service import (
    generate_response,
    SYSTEM_PROMPT
)

app = FastAPI(
    title="LLM Study Buddy API",
    version="1.0.0"
)


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=10000)


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=5000)
    history: list[ChatMessage] = Field(default_factory=list)


@app.get("/")
async def home():
    return {
        "message": "LLM Study Buddy API is running"
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy"
    }


@app.post("/chat")
async def chat(request: ChatRequest):

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    # A production improvement: We'll eventually replace the fixed six-message limit with a token-based context budget, 
    # and handle provider rate limits, timeouts, retries and structured error logging.
    # Keep only the last 6 messages for now.
    recent_history = request.history[-6:]

    for message in recent_history:
        messages.append({
            "role": message.role,
            "content": message.content
        })

    messages.append({
        "role": "user",
        "content": request.question
    })

    try:
        result = await generate_response(messages)

        return {
            "question": request.question,
            "answer": result["answer"],
            "model": result["model"],
            "finish_reason": result["finish_reason"],
            "usage": result["usage"]
        }

    except Exception as error:
        # Log the exception type too — a bare KeyError prints only the key name
        print(f"LLM request failed: {type(error).__name__}: {error!r}")

        raise HTTPException(
            status_code=502,
            detail="Unable to generate a response from the LLM."
        )
