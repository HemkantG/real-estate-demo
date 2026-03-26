"""
Graph Node — Property Presentation
Generates lifestyle-aware property recommendations
"""

import json
import time as _time
from typing import Dict, Any
from langchain_core.messages import AIMessage
from loguru import logger
from agent.activity_logger import log_node_enter, log_node_exit, log, log_llm_call, log_llm_response


def present_properties_node(state: dict) -> Dict[str, Any]:
    """Present matched properties with lifestyle context"""
    logger.info("🎤 Presenting properties...")
    log_node_enter("present_properties", {"matched_count": len(state.get("matched_properties", []))})

    matched = state.get("matched_properties", [])
    if not matched:
        language = state.get("language", "en")
        no_match_msg = (
            "أواجه صعوبة في إيجاد المطابقة المثالية. ممكن تخبرني أكثر عن ميزانيتك ونوع المنزل اللي تبحث عنه؟"
            if language == "ar" else
            "I'm having trouble finding the perfect match. Could you tell me more about your budget and what type of home you're looking for?"
        )
        return {
            "messages": [AIMessage(content=no_match_msg)],
            "stage": "discovery",
        }

    lifestyle = state.get("lifestyle_profile", {})
    from agent.prompts.system import PROPERTY_PRESENTATION_PROMPT, get_prompt
    from agent.graph import get_llm

    language = state.get("language", "en")

    # Build lifestyle summary
    lifestyle_parts = []
    if lifestyle.get("sports"):
        lifestyle_parts.append(f"Enjoys: {', '.join(str(s) for s in lifestyle['sports'])}")
    if lifestyle.get("spiritual"):
        lifestyle_parts.append(f"Spiritual interests: {', '.join(str(s) for s in lifestyle['spiritual'])}")
    if lifestyle.get("nature"):
        lifestyle_parts.append(f"Nature / outdoors: {', '.join(str(n) for n in lifestyle['nature'])}")
    if lifestyle.get("hobbies"):
        lifestyle_parts.append(f"Hobbies: {', '.join(str(h) for h in lifestyle['hobbies'])}")
    if lifestyle.get("education"):
        lifestyle_parts.append(f"Education needs: {', '.join(str(e) for e in lifestyle['education'])}")
    if lifestyle.get("family_members"):
        lifestyle_parts.append(f"Family: {', '.join(str(m) for m in lifestyle['family_members'])}")
    lifestyle_summary = "\n".join(lifestyle_parts) or "General home buyer"

    # Prepare properties for prompt
    properties_for_prompt = []
    for p in matched[:3]:  # Top 3
        properties_for_prompt.append({
            "name": p["project_name"],
            "location": p["location"],
            "match_score": p["match_score"],
            "reasons": p["matching_reasons"],
            "price_range": p["price_range"],
            "unit_type": p["recommended_unit_type"],
            "nearby": [f"{n['name']} ({n['distance_km']}km)" for n in p.get("nearby_amenities", [])],
            "highlights": p["highlights"][:4],
        })

    prompt = get_prompt("PROPERTY_PRESENTATION_PROMPT", language).format(
        lifestyle_summary=lifestyle_summary,
        properties_json=json.dumps(properties_for_prompt, indent=2),
    )

    llm = get_llm(language)
    log_llm_call(prompt, node="present_properties", model=str(getattr(llm, 'model', 'unknown')))
    t0 = _time.time()
    try:
        response = llm.invoke(prompt)
        text = response if isinstance(response, str) else response.content
        log_llm_response(text, node="present_properties", duration_ms=round((_time.time() - t0) * 1000))
    except Exception as e:
        logger.error(f"LLM error in presentation: {e}")
        log("error", "llm_error", {"error": str(e)}, node="present_properties")
        # Fallback presentation
        top = matched[0]
        text = (
            f"Great news! Based on your lifestyle, I found {len(matched)} matching properties. "
            f"The best match is {top['project_name']} with a {top['match_score']}% lifestyle match! "
            f"{', '.join(str(r) for r in top['matching_reasons'][:2])}. "
            f"Available {top['recommended_unit_type']} units starting at {top['price_range']}. "
            f"Would you like to visit this project?"
        )

    log_node_exit("present_properties", {"response_length": len(text)})

    return {
        "messages": [AIMessage(content=text)],
        "stage": "property_presentation",
        "agent_actions": [{"node": "present_properties", "properties_shown": len(matched[:3])}],
    }
