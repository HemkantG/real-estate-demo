"""
Graph Node — Lifestyle Analyzer
The magic node: parses casual conversation into structured lifestyle needs
"""

import json
import os
import time as _time
from typing import Dict, Any, List
from langchain_core.messages import HumanMessage, AIMessage
from loguru import logger
from agent.activity_logger import log_node_enter, log_node_exit, log, log_llm_call, log_llm_response


# ── Amenity needs builder (shared by LLM path and fallback) ──

def _build_amenity_needs(profile: dict) -> List[dict]:
    """Map a lifestyle profile to concrete amenity search needs."""
    amenity_needs = []
    category_map = {
        "sports": {"tennis": "tennis_court", "swimming": "swimming_pool", "swim": "swimming_pool",
                   "cricket": "cricket_ground", "badminton": "badminton_court", "gym": "gym",
                   "jogging": "jogging_track", "running": "jogging_track", "padel": "tennis_court",
                   "cycling": "jogging_track", "football": "football_ground", "basketball": "basketball_court",
                   "yoga": "yoga_center", "golf": "golf_course"},
        "spiritual": {"temple": "temple", "meditation": "meditation_center", "yoga": "yoga_center",
                      "church": "church", "mosque": "mosque", "wellness": "wellness_center",
                      "prayer": "mosque", "worship": "mosque"},
        "education": {"school": "school", "coaching": "coaching_center", "college": "college",
                      "playschool": "playschool", "international": "school", "nursery": "playschool"},
        "health": {"hospital": "hospital", "clinic": "clinic", "pharmacy": "pharmacy",
                   "medical": "hospital", "doctor": "clinic"},
        "nature": {"park": "park", "garden": "garden", "lake": "lake",
                   "green": "park", "nature": "park", "walk": "park",
                   "hiking": "park", "trail": "park"},
        "leisure": {"beach": "beach", "seaside": "beach", "waterfront": "beach",
                    "ocean": "beach", "coast": "beach", "shore": "beach",
                    "cinema": "cinema", "movie": "cinema"},
        "club": {"club": "social_club", "yacht": "yacht_club", "polo": "sports_club",
                 "lounge": "social_club", "social": "social_club", "beach club": "beach_club"},
        "hotel": {"hotel": "hotel", "resort": "luxury_hotel", "spa": "luxury_hotel",
                  "fine dining": "luxury_hotel"},
    }

    for cat, sub_map in category_map.items():
        items = profile.get(cat, [])
        if not items or not isinstance(items, list):
            continue
        for item in items:
            if not isinstance(item, str):
                item = str(item)
            item_lower = item.lower()
            sub_cat = None
            for keyword, sc in sub_map.items():
                if keyword in item_lower:
                    sub_cat = sc
                    break
            amenity_needs.append({
                "category": cat,
                "sub_category": sub_cat or item_lower,
                "need": item,
                "priority": "high" if cat in ["education", "sports"] else "medium",
            })

    # ── Cross-category routing ──
    # Some items end up in the wrong profile bucket (e.g. "beach" in nature).
    # Re-route them to the correct DB category so the proximity query works.
    _REROUTE = {
        "beach": ("leisure", "beach"),
        "seaside": ("leisure", "beach"),
        "waterfront": ("leisure", "beach"),
        "ocean": ("leisure", "beach"),
        "coast": ("leisure", "beach"),
    }
    corrected_needs = []
    for need in amenity_needs:
        item_lower = need.get("need", "").lower()
        rerouted = False
        for keyword, (correct_cat, correct_sub) in _REROUTE.items():
            if keyword in item_lower and need["category"] != correct_cat:
                corrected_needs.append({
                    **need,
                    "category": correct_cat,
                    "sub_category": correct_sub,
                })
                rerouted = True
                break
        if not rerouted:
            corrected_needs.append(need)
    amenity_needs = corrected_needs

    # Infer from family members
    family = profile.get("family_members", [])
    if not isinstance(family, list):
        family = []
    for member in family:
        m = str(member).lower()
        # School-age children (skip baby/toddler/infant — they don't need school yet)
        is_young_child = any(w in m for w in ["baby", "toddler", "infant", "newborn", "year old", "month"])
        is_child = any(w in m for w in ["kid", "child", "son", "daughter", "school"])
        if is_child and not is_young_child:
            if not any(n["category"] == "education" for n in amenity_needs):
                amenity_needs.append({"category": "education", "sub_category": "school",
                                      "need": "School for children", "priority": "high",
                                      "inferred": True})
        if any(w in m for w in ["elderly", "parent", "senior", "old", "mother", "father"]):  # noqa: E501
            if not any(n["category"] == "health" and n["sub_category"] == "hospital" for n in amenity_needs):
                amenity_needs.append({
                    "category": "health", "sub_category": "hospital",
                    "need": "Hospital for elderly parents", "priority": "high",
                    "inferred": True,
                })

    # Cross-walk: scan "hobbies" for items that match known amenity categories
    # This catches things like "beach" that end up in hobbies instead of nature/leisure
    hobbies = profile.get("hobbies", [])
    if isinstance(hobbies, list):
        _hobby_crosswalk = {
            "beach": ("leisure", "beach"),
            "seaside": ("leisure", "beach"),
            "waterfront": ("leisure", "beach"),
            "swim": ("sports", "swimming_pool"),
            "tennis": ("sports", "tennis_court"),
            "cricket": ("sports", "cricket_ground"),
            "gym": ("sports", "gym"),
            "yoga": ("spiritual", "yoga_center"),
            "mosque": ("spiritual", "mosque"),
            "temple": ("spiritual", "temple"),
            "church": ("spiritual", "church"),
            "park": ("nature", "park"),
            "garden": ("nature", "garden"),
            "hiking": ("nature", "park"),
            "golf": ("sports", "golf_course"),
        }
        for hobby in hobbies:
            hobby_lower = str(hobby).lower()
            for keyword, (cat, sub) in _hobby_crosswalk.items():
                if keyword in hobby_lower:
                    # Avoid duplicates
                    if not any(n["category"] == cat and n["sub_category"] == sub for n in amenity_needs):
                        amenity_needs.append({
                            "category": cat, "sub_category": sub,
                            "need": hobby, "priority": "medium",
                            "inferred": True,
                        })
                    break

    return amenity_needs


def _build_fallback_profile(state: dict) -> dict:
    """Build a lifestyle profile from discovery's collected_info when LLM fails."""
    collected = state.get("collected_info", {})
    lifestyle_details = collected.get("lifestyle_details", {})
    family_members = collected.get("family_members", [])

    profile = {
        "sports": lifestyle_details.get("sports", []),
        "spiritual": lifestyle_details.get("spiritual", []),
        "education": [],
        "health": [],
        "nature": lifestyle_details.get("nature", []),
        "family_members": family_members,
        "hobbies": lifestyle_details.get("hobbies", []),
        "budget_min": state.get("budget_min"),
        "budget_max": state.get("budget_max"),
        "preferred_type": state.get("preferred_type"),
        "purpose": state.get("purpose"),
    }

    # Infer education/health from family (only school-age children)
    for member in family_members:
        m = str(member).lower()
        is_young_child = any(w in m for w in ["baby", "toddler", "infant", "newborn", "year old", "month"])
        is_child = any(w in m for w in ["son", "daughter", "children", "child", "kid"])
        if is_child and not is_young_child:
            profile["education"].append("International School")
        if any(w in m for w in ["parent", "parents", "elderly", "senior"]):
            profile["health"].append("Hospital")

    return profile


# ── Main node ──


def _safe_float(val) -> float:
    """Safely convert a value to float; return None if not possible."""
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return float(val)
    if isinstance(val, str):
        # Strip common suffixes the LLM might add
        cleaned = val.strip().lower().replace(',', '').replace('aed', '').replace('k', '').replace('m', '').strip()
        try:
            return float(cleaned)
        except (ValueError, TypeError):
            return None
    return None


def lifestyle_analyzer_node(state: dict) -> Dict[str, Any]:
    """Analyze conversation for lifestyle cues and map to amenity needs.
    
    Always returns a lifestyle_profile and amenity_needs — uses LLM when possible,
    falls back to discovery's collected_info when LLM fails or returns empty.
    """
    logger.info("🧠 Analyzing lifestyle...")
    log_node_enter("lifestyle_analyzer")

    from agent.prompts.system import LIFESTYLE_ANALYSIS_PROMPT

    # Gather conversation text (skip SystemMessage)
    messages = state.get("messages", [])
    conv_text = ""
    for m in messages:
        if isinstance(m, HumanMessage):
            conv_text += f"Customer: {m.content}\n"
        elif isinstance(m, AIMessage):
            conv_text += f"Nadia: {m.content}\n"

    profile = {}

    # Try LLM analysis
    try:
        from agent.graph import get_llm
        language = state.get("language", "en")
        llm = get_llm(language)
        if language == "ar":
            from agent.prompts.system import LIFESTYLE_ANALYSIS_PROMPT_AR
            prompt = LIFESTYLE_ANALYSIS_PROMPT_AR.format(conversation_text=conv_text)
        else:
            prompt = LIFESTYLE_ANALYSIS_PROMPT.format(conversation_text=conv_text)
        log_llm_call(prompt, node="lifestyle_analyzer", model=str(getattr(llm, 'model', 'unknown')))
        t0 = _time.time()
        response = llm.invoke(prompt)
        response_text = response if isinstance(response, str) else response.content
        log_llm_response(response_text, node="lifestyle_analyzer", duration_ms=round((_time.time() - t0) * 1000))

        json_start = response_text.find("{")
        json_end = response_text.rfind("}") + 1
        if json_start >= 0 and json_end > json_start:
            profile = json.loads(response_text[json_start:json_end])
            # Sanitize: ensure all list fields contain plain strings, not dicts
            for key in ["sports", "spiritual", "education", "health", "nature", "family_members", "hobbies"]:
                val = profile.get(key)
                if isinstance(val, list):
                    profile[key] = [str(item) if not isinstance(item, str) else item for item in val]
                elif isinstance(val, str):
                    profile[key] = [val] if val else []
                elif val is not None:
                    profile[key] = [str(val)]
            logger.info(f"🧠 LLM lifestyle profile: {json.dumps(profile, indent=2)[:200]}")
            log("node", "llm_profile_parsed", {"profile_keys": list(profile.keys()), "profile": {k: v for k, v in profile.items() if v}}, node="lifestyle_analyzer")
        else:
            logger.warning("⚠️ LLM returned no JSON — using fallback")
            log("error", "llm_no_json", {"raw_response": response_text[:500]}, node="lifestyle_analyzer")
    except Exception as e:
        logger.error(f"❌ Lifestyle LLM failed: {e}")
        log("error", "llm_error", {"error": str(e)}, node="lifestyle_analyzer")

    # Check if LLM profile has substance
    has_substance = any(profile.get(k) for k in ["sports", "spiritual", "education", "health", "nature"])

    if not has_substance:
        logger.info("🔄 LLM profile empty/thin — merging with fallback from collected_info")
        log("node", "using_fallback_profile", {"reason": "LLM profile empty/thin"}, node="lifestyle_analyzer")
        fallback = _build_fallback_profile(state)
        # Merge: LLM values win where they exist, fallback fills gaps
        for key in ["sports", "spiritual", "education", "health", "nature", "family_members", "hobbies"]:
            if not profile.get(key) and fallback.get(key):
                profile[key] = fallback[key]
        for key in ["budget_min", "budget_max", "preferred_type", "purpose"]:
            if not profile.get(key) and fallback.get(key):
                profile[key] = fallback[key]

    # Build amenity needs from final profile
    amenity_needs = _build_amenity_needs(profile)
    logger.info(f"📍 Amenity needs: {len(amenity_needs)} items")
    log("node", "amenity_needs_built", {"count": len(amenity_needs), "needs": amenity_needs}, node="lifestyle_analyzer")

    # Build semantic query for ChromaDB property matching
    semantic_query = _build_semantic_query(profile, state)
    logger.info(f"🔍 Semantic query: {semantic_query[:120]}...")
    log("rag", "semantic_query_built", {"query": semantic_query}, node="lifestyle_analyzer")

    log("state", "stage_change", {"from": "lifestyle_analysis", "to": "property_matching"}, node="lifestyle_analyzer")
    log_node_exit("lifestyle_analyzer", {"amenity_needs_count": len(amenity_needs), "profile_keys": list(profile.keys())})

    return {
        "lifestyle_profile": profile,
        "amenity_needs": amenity_needs,
        "semantic_query": semantic_query,
        "budget_min": _safe_float(profile.get("budget_min")) or _safe_float(state.get("budget_min")),
        "budget_max": _safe_float(profile.get("budget_max")) or _safe_float(state.get("budget_max")),
        "preferred_type": profile.get("preferred_type") or state.get("preferred_type"),
        "timeline": profile.get("timeline") or state.get("timeline"),
        "purpose": profile.get("purpose") or state.get("purpose"),
        "customer_name": _extract_name(profile, state),
        "stage": "property_matching",
        "agent_actions": [{"node": "lifestyle_analyzer", "amenity_needs": len(amenity_needs), "profile_keys": list(profile.keys())}],
    }


def _build_semantic_query(profile: dict, state: dict) -> str:
    """Build a natural-language query from the customer's lifestyle profile.
    
    This query is matched against project profile embeddings in ChromaDB.
    It should read like a description of the ideal customer for a project.
    """
    parts = []

    # Family composition
    family = profile.get("family_members", [])
    if isinstance(family, list) and family:
        family_str = ", ".join(str(m) for m in family)
        parts.append(f"Family: {family_str}")
    else:
        collected = state.get("collected_info", {})
        family_from_disc = collected.get("family_members", [])
        if family_from_disc:
            parts.append(f"Family: {', '.join(str(m) for m in family_from_disc)}")

    # Sports & activities
    sports = profile.get("sports", [])
    if isinstance(sports, list) and sports:
        parts.append(f"Enjoys {', '.join(str(s) for s in sports)}")

    # Spiritual needs
    spiritual = profile.get("spiritual", [])
    if isinstance(spiritual, list) and spiritual:
        parts.append(f"Spiritual needs: {', '.join(str(s) for s in spiritual)}")

    # Education needs
    education = profile.get("education", [])
    if isinstance(education, list) and education:
        parts.append(f"Education: {', '.join(str(e) for e in education)}")

    # Health needs
    health = profile.get("health", [])
    if isinstance(health, list) and health:
        parts.append(f"Health: {', '.join(str(h) for h in health)}")

    # Nature preferences
    nature = profile.get("nature", [])
    if isinstance(nature, list) and nature:
        parts.append(f"Nature: {', '.join(str(n) for n in nature)}")

    # Hobbies
    hobbies = profile.get("hobbies", [])
    if isinstance(hobbies, list) and hobbies:
        parts.append(f"Hobbies: {', '.join(str(h) for h in hobbies)}")

    # Purpose
    purpose = profile.get("purpose") or state.get("purpose")
    if purpose:
        purpose_text = {"self_use": "buying to live in", "investment": "investment purchase"}
        parts.append(purpose_text.get(purpose, purpose))

    # Preferred type
    ptype = profile.get("preferred_type") or state.get("preferred_type")
    if ptype:
        parts.append(f"Looking for {ptype}")

    # Preferred location
    loc = state.get("preferred_location")
    if loc:
        parts.append(f"Preferred area: {loc}")

    if not parts:
        return "Family looking for a home in Dubai with good amenities and schools nearby"

    return ". ".join(parts)


def _extract_name(profile: dict, state: dict) -> str:
    """Try to get customer name from various sources"""
    if state.get("customer_name"):
        return state["customer_name"]

    messages = state.get("messages", [])
    import re
    for m in messages:
        if isinstance(m, HumanMessage):
            text = m.content
            patterns = [
                r"(?:i'm|i am|my name is|this is|call me)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)",
            ]
            for p in patterns:
                match = re.search(p, text, re.IGNORECASE)
                if match:
                    return match.group(1).strip()

    return state.get("customer_name")
