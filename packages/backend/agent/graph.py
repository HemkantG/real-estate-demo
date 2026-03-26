"""
LangGraph Agent — The Brain
Compiles the state graph and orchestrates conversation turns
"""

import os
import json
import asyncio
from typing import Dict, Any, List, Tuple, Optional

from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_community.llms import Ollama
from loguru import logger

from agent.state import AgentState, ConversationStage, create_initial_state
from agent.prompts.system import SYSTEM_PROMPT, get_system_prompt
from agent.activity_logger import set_session, flush, log as alog

# Import all nodes
from agent.nodes.greet import greet_node
from agent.nodes.classify_intent import classify_intent_node
from agent.nodes.discovery import discovery_node
from agent.nodes.lifestyle_analyzer import lifestyle_analyzer_node
from agent.nodes.property_matcher import property_matcher_node
from agent.nodes.present_properties import present_properties_node
from agent.nodes.appointment import offer_appointment_node, book_appointment_node
from agent.nodes.qa import qa_node
from agent.nodes.lead_capture import lead_capture_node, closing_node
from agent.nodes.guardrail import guardrail_redirect_node


# ============================================================
# State Merge Helper
# ============================================================

def _merge_result(state: dict, result: dict) -> dict:
    """Merge a node result into state, APPENDING list-type fields (messages, agent_actions).
    
    Nodes return `messages: [AIMessage(...)]` (just their new message).
    Plain dict-spread `{**state, **result}` would REPLACE the full message history.
    This helper properly appends them instead.
    """
    merged = {**state, **result}
    if "messages" in result:
        merged["messages"] = state.get("messages", []) + result["messages"]
    if "agent_actions" in result:
        merged["agent_actions"] = state.get("agent_actions", []) + result["agent_actions"]
    return merged


def _emit_messages(result: dict, events: list):
    """Emit AI messages + agent actions from a node result as frontend events."""
    if not result:
        return
    for m in result.get("messages", []):
        if isinstance(m, AIMessage):
            events.append({"type": "message", "data": {"role": "assistant", "content": m.content}})
    for action in result.get("agent_actions", []):
        events.append({"type": "agent_action", "data": action})


# ============================================================
# LLM Provider
# ============================================================

def get_llm(language: str = "en"):
    """Get LLM instance — Ollama Llama 3.2 for English, command-r7b-arabic for Arabic"""
    provider = os.getenv("LLM_PROVIDER", "ollama")

    if provider == "openai":
        try:
            from langchain_openai import ChatOpenAI
            api_key = os.getenv("OPENAI_API_KEY")
            if api_key:
                return ChatOpenAI(api_key=api_key, model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), temperature=0.7)
        except ImportError:
            pass

    # Arabic model
    if language == "ar":
        return Ollama(
            model=os.getenv("OLLAMA_MODEL_AR", "command-r7b-arabic:latest"),
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
            temperature=0.7,
            num_predict=200,
            num_ctx=4096,
        )

    # Default: English — Ollama
    return Ollama(
        model=os.getenv("OLLAMA_MODEL", "llama3.2:latest"),
        base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        temperature=0.7,
        num_predict=150,
        num_ctx=4096,
    )


# ============================================================
# Routing Logic
# ============================================================

def route_after_classify(state: dict) -> str:
    """Route to the right node after intent classification"""
    intent = state.get("intent", "unclear")
    stage = state.get("stage", "discovery")

    logger.info(f"🔀 Routing: intent={intent}, stage={stage}")

    # Off-topic / irrelevant → redirect (handled by a guardrail response)
    if intent == "off_topic":
        return "guardrail_redirect"

    # Ending intent → close
    if intent == "ending":
        if state.get("matched_properties") and not state.get("lead_id"):
            return "lead_capture"
        return "closing"

    # Asking questions → Q&A (can happen at any stage)
    if intent == "asking_question":
        return "qa"

    # Wants appointment → offer appointment
    if intent == "wants_appointment":
        return "offer_appointment"

    # Providing contact info during lead capture
    if intent == "providing_contact" and stage == "lead_capture":
        return "lead_capture"

    # Confirming during slot selection → book it
    if intent == "confirming" and stage == "slot_selection":
        return "book_appointment"

    # Confirming during property presentation → offer appointment
    if intent == "confirming" and stage == "property_presentation":
        return "offer_appointment"

    # Denying during property presentation → back to discovery
    if intent == "denying" and stage == "property_presentation":
        return "discovery"

    # Stage-based routing
    stage_routes = {
        "discovery": "discovery",
        "lifestyle_analysis": "lifestyle_analyzer",
        "property_matching": "property_matcher",
        "property_presentation": "discovery",  # More conversation about preferences
        "appointment_offer": "offer_appointment",
        "slot_selection": "offer_appointment",
        "booking_confirmation": "book_appointment",
        "lead_capture": "lead_capture",
        "closing": "closing",
    }

    return stage_routes.get(stage, "discovery")


def route_after_discovery(state: dict) -> str:
    """Route after discovery node"""
    stage = state.get("stage", "discovery")
    if stage == "lifestyle_analysis":
        return "lifestyle_analyzer"
    return END


def route_after_qa(state: dict) -> str:
    """After Q&A, stay in current flow"""
    return END


def route_after_lifestyle(state: dict) -> str:
    """After lifestyle analysis → property matching"""
    return "property_matcher"


def route_after_matching(state: dict) -> str:
    """After matching → present properties"""
    return "present_properties"


# ============================================================
# Build the Graph
# ============================================================

def create_agent_graph():
    """Build and compile the LangGraph state machine"""
    logger.info("🧠 Building LangGraph agent...")

    graph = StateGraph(AgentState)

    # Add all nodes
    graph.add_node("greet", greet_node)
    graph.add_node("classify", classify_intent_node)
    graph.add_node("discovery", discovery_node)
    graph.add_node("lifestyle_analyzer", lifestyle_analyzer_node)
    graph.add_node("property_matcher", property_matcher_node)
    graph.add_node("present_properties", present_properties_node)
    graph.add_node("offer_appointment", offer_appointment_node)
    graph.add_node("book_appointment", book_appointment_node)
    graph.add_node("qa", qa_node)
    graph.add_node("lead_capture", lead_capture_node)
    graph.add_node("closing", closing_node)
    graph.add_node("guardrail_redirect", guardrail_redirect_node)

    # Set entry point
    graph.set_entry_point("greet")

    # Edges from greet → END (wait for user input)
    graph.add_edge("greet", END)

    # Classify is the main router after user input
    graph.add_conditional_edges("classify", route_after_classify, {
        "guardrail_redirect": "guardrail_redirect",
        "discovery": "discovery",
        "lifestyle_analyzer": "lifestyle_analyzer",
        "property_matcher": "property_matcher",
        "offer_appointment": "offer_appointment",
        "book_appointment": "book_appointment",
        "qa": "qa",
        "lead_capture": "lead_capture",
        "closing": "closing",
    })

    # Discovery can lead to lifestyle analysis or END
    graph.add_conditional_edges("discovery", route_after_discovery, {
        "lifestyle_analyzer": "lifestyle_analyzer",
        END: END,
    })

    # Lifestyle → Property Matcher → Present
    graph.add_edge("lifestyle_analyzer", "property_matcher")
    graph.add_edge("property_matcher", "present_properties")
    graph.add_edge("present_properties", END)

    # Appointment flow
    graph.add_edge("offer_appointment", END)
    graph.add_edge("book_appointment", END)

    # Q&A → END (wait for next user input)
    graph.add_edge("qa", END)

    # Guardrail redirect → END (wait for user to try again)
    graph.add_edge("guardrail_redirect", END)

    # Lead capture → END
    graph.add_edge("lead_capture", END)

    # Closing → END
    graph.add_edge("closing", END)

    compiled = graph.compile()
    logger.info("✅ LangGraph agent compiled successfully")
    return compiled


# ============================================================
# Conversation Turn Runner
# ============================================================

# Store states per session
_session_states: Dict[str, dict] = {}


async def run_conversation_turn(
    graph,
    state: Optional[dict],
    user_message: Optional[str],
    session_id: str,
    language: Optional[str] = None,
) -> Tuple[dict, List[dict]]:
    """
    Run a single conversation turn through the graph.
    
    Returns (updated_state, list_of_events_to_send_to_frontend)
    """
    events = []

    # Set up activity logging for this session
    set_session(session_id)

    if state is None:
        # First turn — create state with chosen language and run greeting
        lang = language or "en"
        alog("ws", "new_session", {"session_id": session_id, "language": lang}, node="graph")
        state = create_initial_state(session_id)
        state["language"] = lang
        state["messages"] = [SystemMessage(content=get_system_prompt(lang))]
        alog("state", "initial_state_created", {"stage": "greeting", "language": lang}, node="graph")

        result = await asyncio.to_thread(graph.invoke, state)
        state = {**state, **result}

        _session_states[session_id] = state

        # Extract assistant messages to send
        for m in result.get("messages", []):
            if isinstance(m, AIMessage):
                events.append({"type": "message", "data": {"role": "assistant", "content": m.content}})

        # Send any agent actions
        for action in result.get("agent_actions", []):
            events.append({"type": "agent_action", "data": action})

        # Flush activity logs and add as events
        logs = flush(session_id)
        if logs:
            events.append({"type": "debug_logs", "data": logs})

        return state, events

    # Subsequent turns — add user message, run through classify → route
    alog("ws", "user_message", {"message": user_message, "turn": state.get("turn_count", 0)}, node="graph")
    state["messages"] = state.get("messages", []) + [HumanMessage(content=user_message)]

    # Run classification first
    classify_result = classify_intent_node(state)
    state = _merge_result(state, classify_result)

    # Parse slot ID from "Book slot <id>" messages
    import re as _re
    slot_match = _re.search(r'book slot\s+(\S+)', str(user_message).lower())
    if slot_match:
        state["selected_slot_id"] = slot_match.group(1)
        logger.info(f"📅 Parsed slot selection: {state['selected_slot_id']}")

    # Determine which node to run
    target = route_after_classify(state)
    logger.info(f"🎯 Target node: {target}")
    alog("routing", "target_node_selected", {"intent": state.get("intent"), "target": target, "stage": state.get("stage")}, node="graph")

    # Track the final node result (the one whose messages get sent to frontend)
    result = None
    chain_handled = False  # True when a multi-node chain already merged into state

    if target == "closing":
        result = closing_node(state)
    elif target == "discovery":
        result = discovery_node(state)
        state = _merge_result(state, result)
        # Check if discovery triggered lifestyle analysis
        if state.get("stage") == "lifestyle_analysis":
            chain_handled = True
            _emit_messages(result, events)  # Emit discovery transition message
            events.append({"type": "agent_action", "data": {"node": "auto_transition", "to": "lifestyle_analysis"}})
            result2 = await asyncio.to_thread(lifestyle_analyzer_node, state)
            state = _merge_result(state, result2)
            
            # Send lifestyle insight to frontend
            if state.get("lifestyle_profile"):
                events.append({
                    "type": "lifestyle_insight",
                    "data": {
                        "profile": state["lifestyle_profile"],
                        "amenity_needs": state.get("amenity_needs", []),
                    }
                })

            result3 = await asyncio.to_thread(property_matcher_node, state)
            state = _merge_result(state, result3)

            # Send matched properties to frontend
            if state.get("matched_properties"):
                events.append({
                    "type": "properties",
                    "data": state["matched_properties"]
                })

            result = present_properties_node(state)
            state = _merge_result(state, result)
            _emit_messages(result, events)  # Emit property presentation message

            # Auto-offer appointment slots alongside properties
            appt_result = await asyncio.to_thread(offer_appointment_node, state)
            state = _merge_result(state, appt_result)
            _emit_messages(appt_result, events)
            if state.get("available_slots"):
                events.append({"type": "appointment_slots", "data": state["available_slots"]})
    elif target == "lifestyle_analyzer":
        chain_handled = True
        result = await asyncio.to_thread(lifestyle_analyzer_node, state)
        state = _merge_result(state, result)
        if state.get("lifestyle_profile"):
            events.append({"type": "lifestyle_insight", "data": {"profile": state["lifestyle_profile"], "amenity_needs": state.get("amenity_needs", [])}})
        result2 = await asyncio.to_thread(property_matcher_node, state)
        state = _merge_result(state, result2)
        if state.get("matched_properties"):
            events.append({"type": "properties", "data": state["matched_properties"]})
        result = present_properties_node(state)
        state = _merge_result(state, result)
        _emit_messages(result, events)  # Emit property presentation message

        # Auto-offer appointment slots alongside properties
        appt_result = await asyncio.to_thread(offer_appointment_node, state)
        state = _merge_result(state, appt_result)
        _emit_messages(appt_result, events)
        if state.get("available_slots"):
            events.append({"type": "appointment_slots", "data": state["available_slots"]})
    elif target == "property_matcher":
        chain_handled = True
        result = await asyncio.to_thread(property_matcher_node, state)
        state = _merge_result(state, result)
        if state.get("matched_properties"):
            events.append({"type": "properties", "data": state["matched_properties"]})
        result = present_properties_node(state)
        state = _merge_result(state, result)
        _emit_messages(result, events)  # Emit property presentation message

        # Auto-offer appointment slots alongside properties
        appt_result = await asyncio.to_thread(offer_appointment_node, state)
        state = _merge_result(state, appt_result)
        _emit_messages(appt_result, events)
        if state.get("available_slots"):
            events.append({"type": "appointment_slots", "data": state["available_slots"]})
    elif target == "offer_appointment":
        result = await asyncio.to_thread(offer_appointment_node, state)
        state = _merge_result(state, result)
        chain_handled = True
        _emit_messages(result, events)  # Emit appointment offer message
        if state.get("available_slots"):
            events.append({"type": "appointment_slots", "data": state["available_slots"]})
    elif target == "book_appointment":
        result = await asyncio.to_thread(book_appointment_node, state)
    elif target == "qa":
        result = await asyncio.to_thread(qa_node, state)
    elif target == "guardrail_redirect":
        result = guardrail_redirect_node(state)
    elif target == "lead_capture":
        result = lead_capture_node(state)
    else:
        result = discovery_node(state)

    # Merge result into state (skip if chain already handled it)
    if not chain_handled:
        state = _merge_result(state, result)
    _session_states[session_id] = state

    # Extract events from the final result (only for non-chain paths;
    # chain paths already emitted messages inline via _emit_messages)
    if not chain_handled and result:
        for m in result.get("messages", []):
            if isinstance(m, AIMessage):
                events.append({"type": "message", "data": {"role": "assistant", "content": m.content}})

        for action in result.get("agent_actions", []):
            events.append({"type": "agent_action", "data": action})

    # Flush activity logs and add as events
    logs = flush(session_id)
    if logs:
        events.append({"type": "debug_logs", "data": logs})

    return state, events


async def save_conversation(session_id: str, state: Optional[dict]):
    """Save conversation to database"""
    if not state:
        return

    try:
        from db.database import async_session
        from db.models import Conversation
        import uuid

        messages = []
        for m in state.get("messages", []):
            if isinstance(m, (HumanMessage, AIMessage)):
                messages.append({
                    "role": "user" if isinstance(m, HumanMessage) else "assistant",
                    "content": m.content,
                })

        async with async_session() as db:
            conv = Conversation(
                id=str(uuid.uuid4()),
                lead_id=state.get("lead_id"),
                messages=messages,
                extracted_data={
                    "customer_name": state.get("customer_name"),
                    "lifestyle_profile": state.get("lifestyle_profile"),
                    "matched_properties": [p.get("project_name") for p in state.get("matched_properties", [])],
                    "booking_id": state.get("booking_id"),
                },
                agent_actions=state.get("agent_actions", []),
                status="completed" if state.get("stage") == "ended" else "abandoned",
            )
            db.add(conv)
            await db.commit()
            logger.info(f"💾 Conversation saved: {conv.id}")
    except Exception as e:
        logger.error(f"Failed to save conversation: {e}")
