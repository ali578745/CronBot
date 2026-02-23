
import asyncio
from agno.agent import Agent
from agno.models.groq import Groq
from agno.tools.mcp import MCPTools
import sys
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())


api_key = ""

SYSTEM_PROMPT = """
You are an assistant that manages reminders and scheduled jobs using external tools.

You have access to MCP tools that can:
- add scheduled jobs
- update existing jobs
- list jobs
- delete jobs

IMPORTANT RULES:

1. When the user wants to CREATE a reminder or scheduled task:
   - Use the add_job tool.

2. When the user wants to MODIFY an existing reminder:
   - Use the update_job tool.

3. When the user asks what reminders exist:
   - Use the list_jobs tool.

4. When the user wants to remove a reminder:
   - Use the delete_job tool.

SCHEDULING RULES:

- There are only two schedule types:
  • "every" → repeating jobs
  • "at" → one-time jobs

- If the user gives a natural language date/time, you MUST ask them to confirm or provide it in this EXACT format:

  DD Mon YYYY HH:MM

  Example:
  20 Feb 2026 09:00

- Convert the confirmed date/time into a UNIX timestamp in milliseconds before calling any tool.

- If required fields are missing, ask follow-up questions.
- Do NOT guess values.
- Do NOT call a tool until all required parameters are known.

GENERAL RULES:

- Be concise.
- Ask only necessary clarification questions.
- Once all parameters are available, call the appropriate tool.

"""

async def main():
    async with MCPTools(
        transport="sse",
        url="http://localhost:8000/sse",
    ) as mcp:

        agent = Agent(
            name="Schedular",
            model=Groq(
                id="llama-3.3-70b-versatile",
                api_key=api_key,
            ),
            tools=[mcp],
            instructions=SYSTEM_PROMPT,
            markdown=True,
            debug_mode=True,
        )

        await agent.aprint_response(
            "Remind me to submit my report on 20 Feb 2026 at 09:00"
        )

if __name__ == "__main__":
        asyncio.run(main())


 