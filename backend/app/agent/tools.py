"""
LangGraph tools for the HCP CRM AI assistant.

Tools:
  1. log_interaction       – Extract entities from natural language and populate form fields.
  2. edit_interaction      – Update specific fields without overwriting others.
  3. suggest_followup      – Generate AI-driven follow-up suggestions based on context.
  4. summarize_interaction – Compress a verbose description into concise structured notes.
  5. get_interaction_history – Retrieve past logged interactions for an HCP.
"""

import json
from datetime import date
from typing import Optional

from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

from app.config import settings

# Shared LLM instance used inside tools for entity extraction / generation
_llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=settings.groq_api_key,
    temperature=0,
)


# ---------------------------------------------------------------------------
# Helper: call LLM and parse JSON response
# ---------------------------------------------------------------------------

def _extract_json(prompt: str, system: str) -> dict:
    messages = [
        SystemMessage(content=system),
        HumanMessage(content=prompt),
    ]
    response = _llm.invoke(messages)
    text = response.content.strip()
    # Strip markdown code fences if present
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    return json.loads(text.strip())


# ---------------------------------------------------------------------------
# Tool 1: Log Interaction
# ---------------------------------------------------------------------------

@tool
def log_interaction(description: str) -> dict:
    """
    Extract HCP interaction details from a natural language description and
    return a structured form payload.

    Use this when the user describes a meeting or interaction with an HCP.

    Args:
        description: Free-text description of the interaction (e.g. "Today I met
                     Dr. Smith and discussed product X efficacy. Sentiment was
                     positive and I shared the brochures.")

    Returns:
        A dict with extracted fields: hcp_name, interaction_type, date, time,
        attendees, topics_discussed, materials_shared, samples_distributed,
        sentiment, outcomes, follow_up_actions.
    """
    today = date.today().strftime("%Y-%m-%d")
    system = (
        "You are an AI assistant for a pharma CRM system. "
        "Extract structured interaction data from the user's description. "
        f"Today's date is {today}. "
        "Return ONLY valid JSON with these keys (use null if not mentioned): "
        "hcp_name, interaction_type (Meeting/Call/Email/Conference), date (YYYY-MM-DD), "
        "time (HH:MM), attendees, topics_discussed, "
        "materials_shared (array of strings), samples_distributed (array of strings), "
        "sentiment (Positive/Neutral/Negative), outcomes, follow_up_actions. "
        "If the user says 'today', use today's date. "
        "Do not add any explanation, only JSON."
    )
    data = _extract_json(description, system)
    return {"tool": "log_interaction", "fields": data}


# ---------------------------------------------------------------------------
# Tool 2: Edit Interaction
# ---------------------------------------------------------------------------

@tool
def edit_interaction(description: str, current_data: str) -> dict:
    """
    Update only the specific fields mentioned in the user's correction/edit request,
    leaving all other fields unchanged.

    Use this when the user wants to correct or update previously logged information.

    Args:
        description: The correction request (e.g. "Sorry, the name was Dr. John
                     and sentiment was negative").
        current_data: JSON string of the current form state so unchanged fields
                      are preserved.

    Returns:
        A dict with the merged, updated fields.
    """
    system = (
        "You are an AI assistant for a pharma CRM system. "
        "The user wants to correct some fields in a previously logged interaction. "
        "You will receive the current form data as JSON and the user's correction request. "
        "Return ONLY valid JSON with ONLY the fields that need to change. "
        "Do NOT include fields that are unchanged. "
        "Field names: hcp_name, interaction_type, date, time, attendees, "
        "topics_discussed, materials_shared (array), samples_distributed (array), "
        "sentiment (Positive/Neutral/Negative), outcomes, follow_up_actions. "
        "Do not add any explanation, only JSON."
    )
    prompt = (
        f"Current form data:\n{current_data}\n\n"
        f"User correction request:\n{description}"
    )
    updates = _extract_json(prompt, system)
    return {"tool": "edit_interaction", "updates": updates}


# ---------------------------------------------------------------------------
# Tool 3: Suggest Follow-up
# ---------------------------------------------------------------------------

@tool
def suggest_followup(interaction_summary: str) -> dict:
    """
    Generate intelligent follow-up action suggestions for a sales representative
    based on the interaction that just occurred.

    Use this after logging or editing an interaction to proactively recommend
    next steps.

    Args:
        interaction_summary: A summary or JSON string of the interaction details.

    Returns:
        A dict with a list of suggested follow-up actions.
    """
    system = (
        "You are an expert pharma sales coach AI. "
        "Based on the HCP interaction described, suggest 3–5 concise, actionable "
        "follow-up tasks for the field sales representative. "
        "Each suggestion should be specific and realistic for a pharma sales context. "
        "Return ONLY valid JSON: {\"suggestions\": [\"...\", \"...\", ...]}. "
        "Do not add any explanation, only JSON."
    )
    data = _extract_json(interaction_summary, system)
    suggestions = data.get("suggestions", [])
    return {"tool": "suggest_followup", "suggestions": suggestions}


# ---------------------------------------------------------------------------
# Tool 4: Summarize Interaction
# ---------------------------------------------------------------------------

@tool
def summarize_interaction(verbose_notes: str) -> dict:
    """
    Condense long, verbose interaction notes into concise structured summaries
    suitable for the CRM form fields.

    Use this when a user provides a very lengthy meeting description that needs
    to be cleaned up before logging.

    Args:
        verbose_notes: Lengthy, unstructured notes about the interaction.

    Returns:
        A dict with summarized fields: topics_discussed, outcomes, follow_up_actions.
    """
    system = (
        "You are an AI that summarizes pharma sales meeting notes. "
        "Given verbose notes, produce concise CRM-ready summaries. "
        "Return ONLY valid JSON with exactly these keys: "
        "\"topics_discussed\" (2-3 sentence summary), "
        "\"outcomes\" (key results or agreements, 1-2 sentences), "
        "\"follow_up_actions\" (next steps as a single string, comma separated). "
        "Do not add any explanation, only JSON."
    )
    data = _extract_json(verbose_notes, system)
    return {"tool": "summarize_interaction", "summary": data}


# ---------------------------------------------------------------------------
# Tool 5: Get Interaction History
# ---------------------------------------------------------------------------

@tool
def get_interaction_history(hcp_name: str, interactions_json: str) -> dict:
    """
    Retrieve and summarize past logged interactions for a specific HCP from
    the provided history data.

    Use this when the user asks about previous meetings, history, or wants
    context about an HCP before a new interaction.

    Args:
        hcp_name: The name of the HCP to look up.
        interactions_json: JSON string of all stored interactions from the database.

    Returns:
        A dict with matching interactions and a narrative summary.
    """
    system = (
        "You are an AI assistant for a pharma CRM. "
        "Given a list of past interactions and an HCP name, find all interactions "
        "with that HCP and provide a brief narrative summary of the relationship history. "
        "Return ONLY valid JSON: "
        "{\"matches\": [...], \"summary\": \"narrative text...\"}. "
        "Do not add any explanation, only JSON."
    )
    prompt = (
        f"HCP Name to search: {hcp_name}\n\n"
        f"All interactions:\n{interactions_json}"
    )
    data = _extract_json(prompt, system)
    return {"tool": "get_interaction_history", **data}


# Export all tools as a list
ALL_TOOLS = [
    log_interaction,
    edit_interaction,
    suggest_followup,
    summarize_interaction,
    get_interaction_history,
]
