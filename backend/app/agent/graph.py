"""
LangGraph agent graph for the HCP CRM AI assistant.

The graph follows a ReAct-style loop:
  user_message → agent (LLM with bound tools) → tool_node → agent → ...
  until the agent produces a final answer with no more tool calls.
"""

from typing import TypedDict, Annotated, Sequence
import operator
import json

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, AIMessage, ToolMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode

from app.config import settings
from app.agent.tools import ALL_TOOLS

# ---------------------------------------------------------------------------
# State definition
# ---------------------------------------------------------------------------

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    interaction_data: dict       # Current form state, passed as context
    interaction_id: int | None   # DB record id if exists


# ---------------------------------------------------------------------------
# Build the graph
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """You are an AI assistant for a pharma CRM system helping field sales representatives log HCP (Healthcare Professional) interactions.

You have access to these tools:
1. log_interaction – Extract and populate all form fields from a natural language description.
2. edit_interaction – Update only specific fields mentioned in a correction, keeping all other fields unchanged.
3. suggest_followup – Generate follow-up action suggestions after an interaction is logged.
4. summarize_interaction – Condense verbose notes into concise CRM-ready summaries.
5. get_interaction_history – Retrieve and summarize past interactions for an HCP.

IMPORTANT RULES:
- ALWAYS use a tool for any action that modifies or retrieves form data.
- Never hard-code data — always pass user input through the LLM tools.
- After using log_interaction or edit_interaction, automatically call suggest_followup with a brief summary of what was logged.
- Be conversational, helpful, and concise in your final responses.
- If the user asks to log or describe an interaction, use log_interaction.
- If the user says "sorry", "actually", "correction", "update", or similar, use edit_interaction.
- If asked for history or previous meetings with an HCP, use get_interaction_history.
- If the notes are very long and need summarizing before logging, use summarize_interaction first.
"""


def create_agent():
    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        api_key=settings.groq_api_key,
        temperature=0,
    )
    llm_with_tools = llm.bind_tools(ALL_TOOLS)

    tool_node = ToolNode(ALL_TOOLS)

    def agent_node(state: AgentState) -> dict:
        """Call the LLM with the current message history."""
        messages = list(state["messages"])

        # Prepend system prompt if not already present
        if not messages or not isinstance(messages[0], SystemMessage):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages

        # Inject current form state as context into the last human message
        current_data = state.get("interaction_data", {})
        if current_data:
            context_note = f"\n\n[Current form state: {json.dumps(current_data)}]"
            # Append to last human message if it exists
            for i in range(len(messages) - 1, -1, -1):
                if isinstance(messages[i], HumanMessage):
                    messages[i] = HumanMessage(
                        content=messages[i].content + context_note
                    )
                    break

        response = llm_with_tools.invoke(messages)
        return {"messages": [response]}

    def should_continue(state: AgentState) -> str:
        """Route to tool_node if there are tool calls, else end."""
        last_message = state["messages"][-1]
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools"
        return END

    # Build graph
    graph = StateGraph(AgentState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tool_node)

    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")

    return graph.compile()


# Compiled graph singleton
crm_agent = create_agent()
