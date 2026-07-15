import json
import asyncio
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from langchain_core.messages import HumanMessage

from app.database import get_db
from app.models import Interaction
from app.schemas import ChatMessage, ChatResponse, InteractionBase
from app.agent.graph import crm_agent

router = APIRouter(prefix="/chat", tags=["chat"])


def _extract_tool_results(messages: list):
    merged_fields = {}
    tool_used = None
    suggestions = []

    for msg in messages:
        # Handle ToolMessage — newer langgraph uses 'name' attribute or type check
        is_tool_msg = (
            hasattr(msg, "name") and msg.name and
            hasattr(msg, "content") and msg.content and
            not hasattr(msg, "tool_calls")
        )
        # Also check by class name for robustness
        if not is_tool_msg:
            is_tool_msg = type(msg).__name__ == "ToolMessage"

        if is_tool_msg:
            try:
                content = msg.content
                if isinstance(content, list):
                    content = content[0] if content else "{}"
                data = json.loads(content)
                t = data.get("tool", tool_used)
                if t:
                    tool_used = t

                if data.get("tool") == "log_interaction":
                    merged_fields.update(data.get("fields", {}))

                elif data.get("tool") == "edit_interaction":
                    merged_fields.update(data.get("updates", {}))

                elif data.get("tool") == "suggest_followup":
                    suggestions = data.get("suggestions", [])
                    merged_fields["ai_suggested_followups"] = suggestions
                    if suggestions:
                        merged_fields["follow_up_actions"] = "\n".join(
                            f"• {s}" for s in suggestions
                        )

                elif data.get("tool") == "summarize_interaction":
                    summary = data.get("summary", {})
                    normalized = {}
                    for k, v in summary.items():
                        if k in ("outcome", "outcomes", "key_outcomes"):
                            normalized["outcomes"] = v
                        elif k in ("topics", "topics_discussed", "discussion"):
                            normalized["topics_discussed"] = v
                        elif k in ("follow_up", "follow_up_actions", "followup", "next_steps"):
                            normalized["follow_up_actions"] = v
                        else:
                            normalized[k] = v
                    merged_fields.update(normalized)

            except (json.JSONDecodeError, TypeError, AttributeError):
                pass

    return merged_fields, tool_used, suggestions


def _run_agent(initial_state: dict) -> dict:
    """Run the LangGraph agent synchronously in a thread pool."""
    return crm_agent.invoke(initial_state)


@router.post("/", response_model=ChatResponse)
async def chat(payload: ChatMessage, db: AsyncSession = Depends(get_db)):
    try:
        current_interaction = None
        current_data = {}

        if payload.interaction_id:
            result = await db.execute(
                select(Interaction).where(Interaction.id == payload.interaction_id)
            )
            current_interaction = result.scalar_one_or_none()
            if current_interaction:
                current_data = {
                    "hcp_name": current_interaction.hcp_name,
                    "interaction_type": current_interaction.interaction_type,
                    "date": current_interaction.date,
                    "time": current_interaction.time,
                    "attendees": current_interaction.attendees,
                    "topics_discussed": current_interaction.topics_discussed,
                    "materials_shared": current_interaction.materials_shared or [],
                    "samples_distributed": current_interaction.samples_distributed or [],
                    "sentiment": current_interaction.sentiment,
                    "outcomes": current_interaction.outcomes,
                    "follow_up_actions": current_interaction.follow_up_actions,
                    "ai_suggested_followups": current_interaction.ai_suggested_followups or [],
                }

        # Load all interactions for history tool
        all_result = await db.execute(
            select(Interaction).order_by(Interaction.created_at.desc())
        )
        all_interactions = all_result.scalars().all()
        all_interactions_json = json.dumps([
            {
                "id": i.id,
                "hcp_name": i.hcp_name,
                "date": i.date,
                "topics_discussed": i.topics_discussed,
                "sentiment": i.sentiment,
            }
            for i in all_interactions
        ])

        initial_state = {
            "messages": [HumanMessage(content=payload.message)],
            "interaction_data": current_data,
            "interaction_id": payload.interaction_id,
        }

        # Run blocking LangGraph agent in a thread pool so it doesn't block the event loop
        loop = asyncio.get_event_loop()
        final_state = await loop.run_in_executor(None, _run_agent, initial_state)
        all_messages = final_state["messages"]

        # Extract AI reply
        ai_reply = "I processed your request."
        for msg in reversed(all_messages):
            if hasattr(msg, "content") and msg.content:
                has_tool_calls = hasattr(msg, "tool_calls") and msg.tool_calls
                is_tool_msg = hasattr(msg, "name") and msg.name
                if not has_tool_calls and not is_tool_msg:
                    ai_reply = msg.content
                    break

        # Extract form updates
        merged_fields, tool_used, suggestions = _extract_tool_results(all_messages)
        print(f"DEBUG tool_used={tool_used} merged_fields={merged_fields}")

        # Persist to DB
        interaction_id = payload.interaction_id
        if merged_fields:
            clean_fields = {k: v for k, v in merged_fields.items() if v is not None}
            # Only keep valid model fields
            valid_fields = {k: v for k, v in clean_fields.items()
                           if hasattr(Interaction, k)}

            # If no current interaction but we have edits, use the most recent record
            if not current_interaction and tool_used == "edit_interaction":
                latest = await db.execute(
                    select(Interaction).order_by(Interaction.created_at.desc()).limit(1)
                )
                current_interaction = latest.scalar_one_or_none()
                if current_interaction:
                    interaction_id = current_interaction.id

            if current_interaction:
                for key, value in valid_fields.items():
                    setattr(current_interaction, key, value)
                await db.commit()
                await db.refresh(current_interaction)
            else:
                new_interaction = Interaction(**valid_fields)
                db.add(new_interaction)
                await db.commit()
                await db.refresh(new_interaction)
                interaction_id = new_interaction.id
                current_interaction = new_interaction

        # Build response
        response_interaction = None
        if current_interaction:
            response_interaction = InteractionBase(
                hcp_name=current_interaction.hcp_name,
                interaction_type=current_interaction.interaction_type,
                date=current_interaction.date,
                time=current_interaction.time,
                attendees=current_interaction.attendees,
                topics_discussed=current_interaction.topics_discussed,
                materials_shared=current_interaction.materials_shared or [],
                samples_distributed=current_interaction.samples_distributed or [],
                sentiment=current_interaction.sentiment,
                outcomes=current_interaction.outcomes,
                follow_up_actions=current_interaction.follow_up_actions,
                ai_suggested_followups=current_interaction.ai_suggested_followups or [],
            )
        elif merged_fields:
            safe = {k: v for k, v in merged_fields.items()
                    if k in InteractionBase.model_fields}
            response_interaction = InteractionBase(**safe)

        return ChatResponse(
            reply=ai_reply,
            interaction=response_interaction,
            tool_used=tool_used,
            interaction_id=interaction_id or payload.interaction_id,
        )

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
