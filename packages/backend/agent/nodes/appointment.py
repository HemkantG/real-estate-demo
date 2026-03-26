"""
Graph Node — Appointment handling (offer, slot selection, booking)
"""

import json
import time as _time
from typing import Dict, Any
from langchain_core.messages import AIMessage
from loguru import logger
from agent.activity_logger import log_node_enter, log_node_exit, log, log_tool_call, log_tool_result


def offer_appointment_node(state: dict) -> Dict[str, Any]:
    """Offer to book an appointment"""
    logger.info("📅 Offering appointment...")
    log_node_enter("offer_appointment")

    from agent.tools.calendar_tool import check_agent_availability

    # Check availability
    log_tool_call("check_agent_availability", {"days_ahead": 7}, node="offer_appointment")
    t0 = _time.time()
    result = check_agent_availability.invoke({"days_ahead": 7})
    availability = json.loads(result)
    log_tool_result("check_agent_availability", f"{len(availability)} agents with slots", node="offer_appointment", duration_ms=round((_time.time() - t0) * 1000))

    if not availability:
        log("node", "no_availability", {}, node="offer_appointment")
        log_node_exit("offer_appointment", {"slots": 0})
        language = state.get("language", "en")
        no_slots_msg = (
            "أود ترتيب زيارة لك، لكن جدولنا ممتلئ هذا الأسبوع. هل يمكنني أخذ رقمك ليتواصل معك فريقنا لتحديد موعد؟"
            if language == "ar" else
            "I'd love to set up a site visit for you, but our calendar is currently full this week. Can I take your number and have our team call you to schedule?"
        )
        return {
            "messages": [AIMessage(content=no_slots_msg)],
            "stage": "lead_capture",
            "available_slots": [],
        }

    # Flatten slots for state
    all_slots = []
    for agent in availability:
        for slot in agent["slots"][:3]:  # Top 3 per agent
            all_slots.append({
                **slot,
                "agent_id": agent["agent_id"],
                "agent_name": agent["agent_name"],
                "specialization": agent["specialization"],
            })

    # Generate a short companion message (slots are shown visually via AppointmentPicker)
    # Static companion message — no LLM call needed for this
    language = state.get("language", "en")
    text = (
        "رتبت لك بعض مواعيد الزيارة مع فريق المبيعات — اختر الوقت اللي يناسبك!"
        if language == "ar" else
        "I've lined up a few visit slots with our sales team — pick whichever time works for you!"
    )

    log("node", "slots_prepared", {"total_slots": len(all_slots), "agents": len(availability)}, node="offer_appointment")
    log_node_exit("offer_appointment", {"slots": len(all_slots)})

    return {
        "messages": [AIMessage(content=text)],
        "stage": "slot_selection",
        "available_slots": all_slots,
        "agent_actions": [{"node": "offer_appointment", "slots_available": len(all_slots)}],
    }


def book_appointment_node(state: dict) -> Dict[str, Any]:
    """Book the selected appointment slot"""
    logger.info("✅ Booking appointment...")
    log_node_enter("book_appointment", {"selected_slot_id": state.get("selected_slot_id")})

    from agent.tools.calendar_tool import book_appointment

    slots = state.get("available_slots", [])
    selected_id = state.get("selected_slot_id")

    # If no specific selection, use first available
    if not selected_id and slots:
        selected_id = slots[0]["slot_id"]

    if not selected_id:
        language = state.get("language", "en")
        no_slot_msg = (
            "عذراً، لم أتمكن من إيجاد الموعد المناسب. ممكن تخبرني أي يوم ووقت يناسبك؟"
            if language == "ar" else
            "I'm sorry, I couldn't find the right slot. Could you tell me which day and time works for you?"
        )
        return {
            "messages": [AIMessage(content=no_slot_msg)],
            "stage": "slot_selection",
        }

    # Find slot info
    slot_info = next((s for s in slots if s["slot_id"] == selected_id), slots[0] if slots else None)

    customer_name = state.get("customer_name") or "Customer"
    property_interest = ""
    matched = state.get("matched_properties", [])
    if matched:
        property_interest = matched[0]["project_name"]

    meeting_type = state.get("preferred_meeting_type") or "site_visit"

    try:
        booking_args = {
            "slot_id": selected_id,
            "customer_name": customer_name,
            "meeting_type": meeting_type,
            "customer_phone": state.get("customer_phone") or "",
            "customer_email": state.get("customer_email") or "",
            "property_interest": property_interest,
        }
        log_tool_call("book_appointment", booking_args, node="book_appointment")
        t0 = _time.time()
        result = book_appointment.invoke(booking_args)
        booking = json.loads(result)
        log_tool_result("book_appointment", f"booking_id={booking.get('booking_id', 'N/A')}", node="book_appointment", duration_ms=round((_time.time() - t0) * 1000))
    except Exception as e:
        logger.error(f"Booking tool error: {e}")
        log("error", "booking_failed", {"error": str(e)}, node="book_appointment")
        log_node_exit("book_appointment", {"error": str(e)})
        language = state.get("language", "en")
        error_msg = (
            "حصلت مشكلة بسيطة في حجز الموعد. خلني أحاول مرة ثانية — أي وقت يناسبك؟"
            if language == "ar" else
            "I had a small hiccup booking that slot. Let me try again — which time works best for you?"
        )
        return {
            "messages": [AIMessage(content=error_msg)],
            "stage": "slot_selection",
            "agent_actions": [{"node": "book_appointment", "error": str(e)}],
        }

    if "error" in booking:
        log("error", "slot_taken", {"error": booking["error"]}, node="book_appointment")
        log_node_exit("book_appointment", {"error": booking["error"]})
        language = state.get("language", "en")
        slot_taken_msg = (
            "للأسف، هذا الموعد انحجز للتو! خلني ألاقي لك موعد ثاني."
            if language == "ar" else
            "Oh, that slot just got taken! Let me find another one for you."
        )
        return {
            "messages": [AIMessage(content=slot_taken_msg)],
            "stage": "appointment_offer",
            "agent_actions": [{"node": "book_appointment", "error": booking["error"]}],
        }

    language = state.get("language", "en")
    if language == "ar":
        text = (
            f"🎉 رائع! تم تأكيد موعدك!\n\n"
            f"📅 {booking['day']}، {booking['date']} الساعة {booking['start_time']}\n"
            f"👤 مع {booking['agent_name']}\n"
            f"📍 نوع اللقاء: {booking['meeting_type'].replace('_', ' ').title()}\n\n"
            f"ممكن تعطيني رقم هاتفك حتى يرسل لك {booking['agent_name']} تفاصيل الموقع؟"
        )
    else:
        text = (
            f"🎉 Wonderful! Your appointment is confirmed!\n\n"
            f"📅 {booking['day']}, {booking['date']} at {booking['start_time']}\n"
            f"👤 With {booking['agent_name']}\n"
            f"📍 Meeting type: {booking['meeting_type'].replace('_', ' ').title()}\n\n"
            f"Could I get your phone number so {booking['agent_name']} can send you the location details?"
        )

    log("node", "booking_confirmed", {"booking_id": booking["booking_id"], "agent": booking["agent_name"], "date": booking["date"]}, node="book_appointment")
    log("state", "stage_change", {"from": "slot_selection", "to": "lead_capture"}, node="book_appointment")
    log_node_exit("book_appointment", {"booking_id": booking["booking_id"]})

    return {
        "messages": [AIMessage(content=text)],
        "booking_id": booking["booking_id"],
        "stage": "lead_capture",
        "agent_actions": [{"node": "book_appointment", "booking_id": booking["booking_id"], "agent": booking["agent_name"]}],
    }
