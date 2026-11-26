"""Nova support agent: Gemini function calling + RAG tool + MongoDB conversation memory."""
import asyncio
import logging
from datetime import datetime, timezone

from google import genai
from google.genai import types
from motor.motor_asyncio import AsyncIOMotorClient

from app.agents.prompts import SYSTEM_PROMPT
from app.config import settings
from app.tools.rag_search import search_knowledge_base

logger = logging.getLogger("uvicorn.error")

MODEL_NAME = "gemini-2.5-flash"
MAX_TOOL_ROUNDS = 3  # stops the model from looping on tool calls forever

# Tools the model may call, by name. We run them ourselves, never the SDK.
TOOLS = {"search_knowledge_base": search_knowledge_base}

client = genai.Client(api_key=settings.GEMINI_API_KEY)
db = AsyncIOMotorClient(settings.MONGODB_URL)[settings.DB_NAME]

GENERATION_CONFIG = types.GenerateContentConfig(
    system_instruction=SYSTEM_PROMPT,
    tools=list(TOOLS.values()),
    temperature=0.2,
    # We run tools ourselves so every call and result is saved to the chat history.
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)


class AdvancedAgent:
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.collection = db["chat_history"]

    async def _save_message(self, role: str, content: str, name: str | None = None) -> None:
        doc = {
            "session_id": self.session_id,
            "role": role,
            "content": content,
            "timestamp": datetime.now(timezone.utc),
        }
        if name:
            doc["name"] = name
        await self.collection.insert_one(doc)

    async def get_history(self) -> list[dict]:
        """User and assistant messages only, for displaying in a client."""
        cursor = self.collection.find(
            {"session_id": self.session_id, "role": {"$in": ["user", "assistant"]}}
        ).sort("timestamp", 1)
        return [{"role": doc["role"], "content": doc["content"]} async for doc in cursor]

    async def _get_history_contents(self) -> list[types.Content]:
        """Rebuild the full Gemini conversation, including earlier tool calls and results."""
        cursor = self.collection.find({"session_id": self.session_id}).sort("timestamp", 1)
        contents = []

        async for doc in cursor:
            role, content = doc["role"], doc["content"]
            name = doc.get("name", "search_knowledge_base")

            if role == "tool":
                part = types.Part.from_function_response(name=name, response={"result": content})
                contents.append(types.Content(role="user", parts=[part]))
            elif role == "assistant_tool_call":
                part = types.Part.from_function_call(name=name, args={"query": content})
                contents.append(types.Content(role="model", parts=[part]))
            else:
                api_role = "user" if role == "user" else "model"
                contents.append(types.Content(role=api_role, parts=[types.Part.from_text(text=content)]))

        return contents

    async def _generate(self) -> types.GenerateContentResponse:
        return await client.aio.models.generate_content(
            model=MODEL_NAME,
            contents=await self._get_history_contents(),
            config=GENERATION_CONFIG,
        )

    async def chat(self, user_message: str) -> str:
        await self._save_message("user", user_message)

        try:
            response = await self._generate()

            # Agent loop: run any tools the model asks for, then let it answer with the results.
            for _ in range(MAX_TOOL_ROUNDS):
                if not response.function_calls:
                    break
                for call in response.function_calls:
                    tool = TOOLS.get(call.name)
                    query = (call.args or {}).get("query", "")
                    await self._save_message("assistant_tool_call", query, name=call.name)

                    if tool is None:
                        result = f"Unknown tool '{call.name}'."
                    else:
                        # Embedding + vector search is blocking work; keep the event loop free.
                        result = await asyncio.to_thread(tool, query=query)
                    await self._save_message("tool", str(result), name=call.name)

                response = await self._generate()

            reply = (response.text or "").strip() or (
                "Sorry, I couldn't generate an answer. Could you rephrase your question?"
            )
            await self._save_message("assistant", reply)
            return reply

        except Exception as e:
            error_details = str(e)
            friendly_reason = "Connection timeout or network failure."

            lowered = error_details.lower()
            if "api_key_invalid" in lowered or "api key not valid" in lowered or "401" in error_details:
                friendly_reason = "Invalid Gemini API key. Please check your .env configuration."
            elif "RESOURCE_EXHAUSTED" in error_details or "429" in error_details:
                friendly_reason = "API rate limit or quota exceeded. Please wait a moment before retrying."
            elif "403" in error_details:
                friendly_reason = "Permission denied for this model."

            logger.error("Agent failure for session %s: %s", self.session_id, error_details)
            error_msg = f"System Notice: Backend connection dropped ({friendly_reason})"
            await self._save_message("assistant", error_msg)
            return error_msg
