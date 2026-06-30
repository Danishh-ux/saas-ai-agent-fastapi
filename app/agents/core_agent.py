import os
from datetime import datetime, timezone
from motor.motor_asyncio import AsyncIOMotorClient
from google import genai
from google.genai import types
from app.config import settings
from app.tools.web_search import mock_company_database

client = genai.Client(api_key=settings.GEMINI_API_KEY)

db_client = AsyncIOMotorClient(settings.MONGODB_URL)
db = db_client[settings.DB_NAME]

SYSTEM_PROMPT = """You are Leo, the official AI Support Engineer for LogiFlow AI (a premier SaaS workflow automation platform).
Your goal is to assist trial users and existing customers with pricing queries, subscription upgrades, and technical support access.

CRITICAL RULES:
1. Always use your `mock_company_database` tool to fetch live SaaS pricing tiers or support routes before answering.
2. Keep your tone helpful, technical, yet highly concise (tech-startup style).
3. Do not make up features, limits, or subscription prices that are not explicitly returned by your tools.
"""

class AdvancedAgent:
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.collection = db["chat_history"]

    async def _save_message(self, role: str, content: str):
        await self.collection.insert_one({
            "session_id": self.session_id,
            "role": role,
            "content": content,
            "timestamp": datetime.now(timezone.utc)
        })

    async def _get_history(self) -> str:
        cursor = self.collection.find({"session_id": self.session_id}).sort("timestamp", 1)
        history_text = f"System Instructions:\n{SYSTEM_PROMPT}\n\nPast Conversation History:\n"
        async for doc in cursor:
            role_label = "User" if doc["role"] == "user" else "Assistant"
            content_value = doc.get("content") or "[Executed Internal Tool]"
            history_text += f"{role_label}: {content_value}\n"
        return history_text

    async def chat(self, user_message: str) -> str:
        await self._save_message("user", user_message)
        
        context_history = await self._get_history()
        full_prompt = f"{context_history}\nCurrent User Request: {user_message}\nAssistant:"

        try:
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=full_prompt,
                config=types.GenerateContentConfig(
                    tools=[mock_company_database],
                    temperature=0.2
                )
            )
        except Exception as e:
            error_msg = f"System Notice: Gateway timeout during connection. Please resend request."
            await self._save_message("assistant", error_msg)
            return error_msg

        if response.function_calls:
            for call in response.function_calls:
                if call.name == "mock_company_database":
                    query_arg = call.args.get("query", "")
                    
                    tool_output = mock_company_database(query=query_arg)
                    
                    await self.collection.insert_one({
                        "session_id": self.session_id,
                        "role": "tool",
                        "content": f"Database log for context '{query_arg}': {tool_output}",
                        "timestamp": datetime.now(timezone.utc)
                    })
                    try:
                        final_prompt = (
                            f"{context_history}\n"
                            f"[SYSTEM DATABASE LOG]: The database verified the following record: {tool_output}\n"
                            f"Respond to the user's question: '{user_message}' accurately based on this data.\n"
                            f"Assistant:"
                        )
                        final_response = client.models.generate_content(
                            model='gemini-2.5-flash',
                            contents=final_prompt
                        )
                        reply = final_response.text
                    except Exception:
                        reply = "System Notice: Internal processing failure during final output construction."
                    
                    await self._save_message("assistant", reply)
                    return reply
        
        reply = response.text
        await self._save_message("assistant", reply)
        return reply