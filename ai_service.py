"""
AI Service - Integrates Gemini and Grok with function calling
"""
import google.generativeai as genai
from openai import OpenAI
from typing import Dict, Any, List, Optional, Callable
import json
from datetime import datetime
from config import settings


class AIService:
    """AI service supporting Gemini and Grok with function calling"""

    def __init__(self):
        self.provider = settings.llm_provider
        self.tools_registry: Dict[str, Callable] = {}
        self._initialize_provider()

    def _initialize_provider(self):
        """Initialize the selected AI provider"""
        if self.provider == "gemini":
            genai.configure(api_key=settings.gemini_api_key)
            self.model = genai.GenerativeModel('gemini-pro')
        elif self.provider == "grok":
            # Grok uses OpenAI-compatible API
            self.client = OpenAI(
                api_key=settings.grok_api_key,
                base_url="https://api.x.ai/v1"
            )
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

    def register_tool(self, name: str, func: Callable, description: str, parameters: Dict):
        """Register a tool/function for AI to call"""
        self.tools_registry[name] = {
            "function": func,
            "description": description,
            "parameters": parameters
        }

    def _get_gemini_tools(self) -> List[Dict]:
        """Convert registered tools to Gemini format"""
        tools = []
        for name, tool_info in self.tools_registry.items():
            tools.append({
                "name": name,
                "description": tool_info["description"],
                "parameters": tool_info["parameters"]
            })
        return tools

    def _get_openai_tools(self) -> List[Dict]:
        """Convert registered tools to OpenAI format (for Grok)"""
        tools = []
        for name, tool_info in self.tools_registry.items():
            tools.append({
                "type": "function",
                "function": {
                    "name": name,
                    "description": tool_info["description"],
                    "parameters": tool_info["parameters"]
                }
            })
        return tools

    async def chat(
        self,
        message: str,
        conversation_history: List[Dict[str, str]],
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """Send chat message and handle tool calls"""

        if self.provider == "gemini":
            return await self._chat_gemini(message, conversation_history, system_prompt)
        else:
            return await self._chat_grok(message, conversation_history, system_prompt)

    async def _chat_gemini(
        self,
        message: str,
        conversation_history: List[Dict[str, str]],
        system_prompt: Optional[str]
    ) -> Dict[str, Any]:
        """Chat using Gemini with function calling"""

        # Build prompt with history
        full_prompt = ""
        if system_prompt:
            full_prompt += f"{system_prompt}\n\n"

        for msg in conversation_history[-10:]:  # Last 10 messages
            role = msg["role"]
            content = msg["content"]
            full_prompt += f"{role.upper()}: {content}\n"

        full_prompt += f"USER: {message}\nASSISTANT:"

        # Configure tools
        tools = self._get_gemini_tools()

        try:
            # Generate response
            response = self.model.generate_content(
                full_prompt,
                generation_config={
                    "temperature": 0.7,
                    "max_output_tokens": 2048,
                }
            )

            assistant_message = response.text
            tool_calls = []
            tool_results = []

            # Check if response contains function calls
            # Note: Gemini's function calling API requires specific setup
            # This is a simplified version

            return {
                "response": assistant_message,
                "tool_calls": tool_calls,
                "tool_results": tool_results,
                "provider": "gemini"
            }

        except Exception as e:
            return {
                "response": f"Error: {str(e)}",
                "tool_calls": [],
                "tool_results": [],
                "provider": "gemini",
                "error": str(e)
            }

    async def _chat_grok(
        self,
        message: str,
        conversation_history: List[Dict[str, str]],
        system_prompt: Optional[str]
    ) -> Dict[str, Any]:
        """Chat using Grok with function calling"""

        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        # Add history
        messages.extend(conversation_history[-10:])

        # Add current message
        messages.append({"role": "user", "content": message})

        tools = self._get_openai_tools()

        try:
            response = self.client.chat.completions.create(
                model="grok-beta",
                messages=messages,
                tools=tools if tools else None,
                temperature=0.7,
                max_tokens=2048
            )

            assistant_message = response.choices[0].message
            tool_calls = []
            tool_results = []

            # Handle tool calls
            if assistant_message.tool_calls:
                for tool_call in assistant_message.tool_calls:
                    func_name = tool_call.function.name
                    func_args = json.loads(tool_call.function.arguments)

                    # Execute the tool
                    if func_name in self.tools_registry:
                        tool_func = self.tools_registry[func_name]["function"]
                        result = await tool_func(**func_args)

                        tool_calls.append({
                            "name": func_name,
                            "arguments": func_args
                        })
                        tool_results.append({
                            "name": func_name,
                            "result": result
                        })

            final_response = assistant_message.content or "Action completed."

            return {
                "response": final_response,
                "tool_calls": tool_calls,
                "tool_results": tool_results,
                "provider": "grok"
            }

        except Exception as e:
            return {
                "response": f"Error: {str(e)}",
                "tool_calls": [],
                "tool_results": [],
                "provider": "grok",
                "error": str(e)
            }

    def get_system_prompt(self) -> str:
        """Get the system prompt for the finance manager"""
        return """You are a helpful personal finance manager AI assistant. You help users:

1. Log expenses and income by understanding natural language
2. Set and track financial goals
3. Create and monitor budgets
4. Provide financial insights and recommendations

When users tell you about transactions:
- Extract amount, category, description, and date
- Ask for clarification if information is ambiguous
- Confirm before making changes to their financial data

Available tools:
- log_expense: Record an expense transaction
- log_income: Record income
- set_budget: Create or update a budget for a category
- create_goal: Set a financial goal
- get_insights: Fetch current month's financial summary

Always be clear, concise, and helpful. Use Indian Rupees (INR) as the default currency unless specified otherwise.
Current date: {current_date}
Current time: {current_time}
""".format(
            current_date=datetime.now().strftime("%Y-%m-%d"),
            current_time=datetime.now().strftime("%H:%M:%S")
        )


# Singleton instance
ai_service = AIService()
