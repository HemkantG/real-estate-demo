"""
Graph Node — Lead capture and closing
"""

import json
import re
from typing import Dict, Any
from langchain_core.messages import HumanMessage, AIMessage
from loguru import logger
from agent.activity_logger import log_node_enter, log_node_exit, log, log_tool_call, log_tool_result


def lead_capture_node(state: dict) -> Dict[str, Any]:
    """Capture contact details from conversation"""
    logger.info("📋 Lead capture...")
    log_node_enter("lead_capture")

    messages = state.get("messages", [])
    last_user_msg = ""
    for m in reversed(messages):
        if isinstance(m, HumanMessage):
            last_user_msg = m.content
            break

    phone = state.get("customer_phone")
    email = state.get("customer_email")
    name = state.get("customer_name")

    # Extract from latest message
    phone_match = re.search(r'[\+]?\d[\d\s-]{8,14}\d', last_user_msg)
    if phone_match:
        phone = phone_match.group().strip()

    email_match = re.search(r'[\w.-]+@[\w.-]+\.\w+', last_user_msg)
    if email_match:
        email = email_match.group().strip()

    # Check if we have enough
    updates = {
        "customer_phone": phone or state.get("customer_phone"),
        "customer_email": email or state.get("customer_email"),
    }

    if phone or email:
        log("extract", "contact_captured", {"phone": bool(phone), "email": bool(email)}, node="lead_capture")
        # Save lead
        from agent.tools.lead_tool import save_lead_info
        matched = state.get("matched_properties", [])

        lead_result = save_lead_info.invoke({
            "customer_name": name or "Customer",
            "customer_phone": phone,
            "customer_email": email,
            "budget_min": state.get("budget_min"),
            "budget_max": state.get("budget_max"),
            "preferred_type": state.get("preferred_type"),
            "timeline": state.get("timeline"),
            "purpose": state.get("purpose"),
            "lifestyle_summary": json.dumps(state.get("lifestyle_profile", {})),
            "conversation_summary": f"Interested in {matched[0]['project_name'] if matched else 'properties'}",
        })
        lead_data = json.loads(lead_result)
        log_tool_call("save_lead_info", {"name": name, "phone": phone, "email": email}, node="lead_capture")
        log_tool_result("save_lead_info", f"lead_id={lead_data.get('lead_id')}", node="lead_capture")

        booking_summary = ""
        if state.get("booking_id"):
            booking_summary = "Appointment confirmed ✅"

        top_match = matched[0]['project_name'] if matched else None
        phone_line = f"We'll reach you at {phone}" if phone else ""

        language = state.get("language", "en")
        if language == "ar":
            lines = [f"ممتاز، شكراً لك{' يا ' + name if name else ''}! 🙏", "", "ملخص:"]
            if top_match:
                lines.append(f"🏠 أفضل خيار: {top_match}")
            if booking_summary:
                lines.append(f"📅 {booking_summary}")
            if phone:
                lines.append(f"📞 سنتواصل معك على {phone}")
            lines.append("")
            lines.append("وكيلنا سيتواصل معك قريباً بكل التفاصيل.")
            lines.append("سعدت بالتحدث معك! لا تتردد بالعودة في أي وقت. 😊")
        else:
            lines = [f"Perfect, thank you{' ' + name if name else ''}! 🙏", "", "Here's a summary:"]
            if top_match:
                lines.append(f"🏠 Top match: {top_match}")
            if booking_summary:
                lines.append(f"📅 {booking_summary}")
            if phone_line:
                lines.append(f"📞 {phone_line}")
            lines.append("")
            lines.append("Our agent will contact you shortly with all the details. ")
            lines.append("It was lovely chatting with you! Feel free to come back anytime. 😊")
        text = "\n".join(lines)

        log("state", "stage_change", {"from": "lead_capture", "to": "ended"}, node="lead_capture")
        log_node_exit("lead_capture", {"lead_id": lead_data.get("lead_id"), "has_phone": bool(phone)})

        return {
            **updates,
            "lead_id": lead_data.get("lead_id"),
            "messages": [AIMessage(content=text)],
            "stage": "ended",
            "agent_actions": [{"node": "lead_capture", "lead_id": lead_data.get("lead_id"), "has_phone": bool(phone)}],
        }
    else:
        log("node", "waiting_for_contact", {}, node="lead_capture")
        # Ask for contact
        agent_name = ""
        if state.get("booking_id") and state.get("available_slots"):
            slot = state["available_slots"][0] if state["available_slots"] else {}
            agent_name = slot.get("agent_name", "our agent")

        language = state.get("language", "en")
        if language == "ar":
            text = f"ممكن تعطيني رقم هاتفك حتى يتواصل معك {agent_name or 'فريقنا'} بكل التفاصيل؟"
        else:
            text = f"Could you share your phone number so {agent_name or 'our team'} can reach out to you with all the details?"

        return {
            **updates,
            "messages": [AIMessage(content=text)],
            "stage": "lead_capture",
            "agent_actions": [{"node": "lead_capture", "waiting_for": "contact_info"}],
        }


def closing_node(state: dict) -> Dict[str, Any]:
    """Close the conversation gracefully (EN/AR)"""
    logger.info("👋 Closing conversation...")
    log_node_enter("closing")

    name = state.get("customer_name", "")
    language = state.get("language", "en")
    if language == "ar":
        text = (
            f"شكراً على الدردشة معي{' يا ' + name if name else ''}! "
            f"أتمنى أنني ساعدتك. أتمنى لك كل التوفيق في بحثك عن منزلك! 🏡✨"
        )
    else:
        text = (
            f"Thank you for chatting with me{', ' + name if name else ''}! "
            f"I hope I was able to help. Wishing you the very best in your home search! 🏡✨"
        )

    log("state", "stage_change", {"from": state.get("stage"), "to": "ended"}, node="closing")
    log_node_exit("closing")

    return {
        "messages": [AIMessage(content=text)],
        "stage": "ended",
        "agent_actions": [{"node": "closing"}],
    }
