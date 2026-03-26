"""
Graph Node — Property Matcher (Semantic + Budget + Amenity Proximity + Timeline)

Five-phase matching:
1. Budget filter (SQL) — hard gatekeeper, ±20% tolerance
2. Semantic ranking (ChromaDB) — cosine similarity between customer lifestyle and project profiles
3. Amenity proximity scoring — how close are lifestyle-relevant amenities to each project
4. Timeline scoring — how well does the property's possession date match the customer's desired move-in
5. Merge: 40% semantic + 20% budget-fit + 20% amenity-proximity + 20% timeline → final score
6. Enrich top results with nearby amenity details (presentation)
"""

import json
import re
import time as _time
from datetime import date
from typing import Dict, Any, List, Optional
from langchain_core.messages import AIMessage
from loguru import logger
from agent.activity_logger import log_node_enter, log_node_exit, log, log_tool_call, log_tool_result


# ── Month name → number lookup for possession date parsing ──
_MONTH_MAP = {
    "january": 1, "february": 2, "march": 3, "april": 4,
    "may": 5, "june": 6, "july": 7, "august": 8,
    "september": 9, "october": 10, "november": 11, "december": 12,
    "jan": 1, "feb": 2, "mar": 3, "apr": 4,
    "jun": 6, "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}

# Customer timeline category → ideal month range (min, max months from now)
_TIMELINE_RANGES = {
    "immediate":  (0, 3),
    "3_months":   (0, 6),
    "6_months":   (3, 9),
    "1_year":     (6, 18),
    "2_years":    (12, 30),
    "exploring":  None,  # No preference → neutral
}


def _parse_possession_months(possession_str: str) -> Optional[float]:
    """Parse a possession_date string into months-from-now.

    Handles:
      - "Ready to Move In" / "Ready" → 0
      - "Q1 2027", "Q3 2026" → quarter start month
      - "December 2026", "Jun 2027" → calendar month
      - "2027" (year only) → mid-year
    Returns None if unparseable.
    """
    if not possession_str:
        return None
    s = possession_str.strip().lower()
    today = date.today()
    current_months = today.year * 12 + today.month

    # Ready to move in
    if "ready" in s or "move in" in s or "immediate" in s or "now" in s:
        return 0.0

    # Quarter format: Q1 2027
    qm = re.search(r'q([1-4])\s*(\d{4})', s)
    if qm:
        quarter, year = int(qm.group(1)), int(qm.group(2))
        month = (quarter - 1) * 3 + 1  # Q1→Jan, Q2→Apr, Q3→Jul, Q4→Oct
        target_months = year * 12 + month
        return max(0, target_months - current_months)

    # Month + Year: "December 2026", "Jun 2027"
    for month_name, month_num in _MONTH_MAP.items():
        if month_name in s:
            ym = re.search(r'(\d{4})', s)
            if ym:
                year = int(ym.group(1))
                target_months = year * 12 + month_num
                return max(0, target_months - current_months)

    # Year only: "2027"
    ym = re.match(r'^\s*(\d{4})\s*$', s)
    if ym:
        year = int(ym.group(1))
        target_months = year * 12 + 6  # mid-year
        return max(0, target_months - current_months)

    return None


def _compute_timeline_score(possession_str: str, customer_timeline: str) -> float:
    """Score (0-100) how well a property's possession date matches the customer's timeline.

    - 100: possession falls within the customer's ideal range
    - Linearly decreasing as possession drifts outside the range
    - Minimum 10 (never fully zero — the property could still be interesting)
    """
    if not customer_timeline or customer_timeline == "exploring":
        return 80  # No strong preference → slight bonus to ready/near-term

    ideal = _TIMELINE_RANGES.get(customer_timeline)
    if ideal is None:
        return 80

    months = _parse_possession_months(possession_str)
    if months is None:
        return 50  # Can't parse → neutral

    ideal_min, ideal_max = ideal

    if ideal_min <= months <= ideal_max:
        return 100  # Perfect fit

    # How far outside the range?
    if months < ideal_min:
        gap = ideal_min - months
    else:
        gap = months - ideal_max

    # Lose ~15 points per month outside the range, floor at 10
    penalty = gap * 15
    return max(10, round(100 - penalty))


def _safe_float(val) -> float:
    """Safely convert a value to float; return None if not possible."""
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return float(val)
    if isinstance(val, str):
        cleaned = val.strip().lower().replace(',', '').replace('aed', '').replace('k', '').replace('m', '').strip()
        try:
            return float(cleaned)
        except (ValueError, TypeError):
            return None
    return None


def property_matcher_node(state: dict) -> Dict[str, Any]:
    """Match properties using semantic lifestyle search + budget filtering"""
    logger.info("🏠 Matching properties (semantic + budget + amenity + timeline)...")
    log_node_enter("property_matcher", {
        "budget_min": state.get("budget_min"),
        "budget_max": state.get("budget_max"),
        "preferred_type": state.get("preferred_type"),
        "timeline": state.get("timeline"),
        "amenity_needs_count": len(state.get("amenity_needs", [])),
    })

    from agent.tools.inventory_tool import search_properties, check_nearby_amenities
    from knowledge.vector_store import search_property_profiles

    amenity_needs = state.get("amenity_needs", [])
    budget_min = _safe_float(state.get("budget_min"))
    budget_max = _safe_float(state.get("budget_max"))
    preferred_type = state.get("preferred_type")
    customer_timeline = state.get("timeline", "")
    semantic_query = state.get("semantic_query", "")

    # ═══════════════════════════════════════════════════════════
    # Phase 1: Budget filter (SQL) — get all projects within budget
    # ═══════════════════════════════════════════════════════════
    search_args = {"unit_type": preferred_type, "min_budget": budget_min, "max_budget": budget_max}
    log_tool_call("search_properties", search_args, node="property_matcher")
    t0 = _time.time()
    search_result = search_properties.invoke({
        "unit_type": preferred_type,
        "min_budget": budget_min,
        "max_budget": budget_max,
    })
    budget_projects = json.loads(search_result)
    log_tool_result("search_properties", f"{len(budget_projects)} projects found", node="property_matcher", duration_ms=round((_time.time() - t0) * 1000))

    # Relax: try without type filter
    if not budget_projects and preferred_type:
        logger.info("🏠 No matches for type+budget — retrying without type filter")
        log("tool", "relaxing_search", {"reason": "no matches for type+budget", "removing": "unit_type"}, node="property_matcher")
        search_result = search_properties.invoke({
            "min_budget": budget_min,
            "max_budget": budget_max,
        })
        budget_projects = json.loads(search_result)
        log_tool_result("search_properties (relaxed)", f"{len(budget_projects)} projects found", node="property_matcher")

    # Relax: try without budget filter
    if not budget_projects and (budget_min or budget_max):
        logger.info("💰 No matches within budget — retrying without budget filter")
        log("tool", "relaxing_search", {"reason": "no matches within budget", "removing": "budget"}, node="property_matcher")
        search_result = search_properties.invoke({
            "unit_type": preferred_type,
        })
        budget_projects = json.loads(search_result)
        log_tool_result("search_properties (no budget)", f"{len(budget_projects)} projects found", node="property_matcher")

    # Last resort: fully open
    if not budget_projects:
        logger.info("🏠 No matches at all — fully open search")
        log("tool", "relaxing_search", {"reason": "no matches at all", "removing": "all filters"}, node="property_matcher")
        search_result = search_properties.invoke({})
        budget_projects = json.loads(search_result)
        log_tool_result("search_properties (open)", f"{len(budget_projects)} projects found", node="property_matcher")

    if not budget_projects:
        log("node", "no_matches", {}, node="property_matcher")
        log_node_exit("property_matcher", {"matches": 0})
        return {
            "matched_properties": [],
            "stage": "property_presentation",
            "messages": [AIMessage(content="I couldn't find properties matching your criteria right now. Could you tell me more about your budget range or preferred property type?")],
            "agent_actions": [{"node": "property_matcher", "matches": 0}],
        }

    # Build lookup map: project_id → project data from SQL
    budget_project_map = {p["project_id"]: p for p in budget_projects}
    budget_project_ids = set(budget_project_map.keys())

    logger.info(f"📊 Phase 1 (budget): {len(budget_projects)} projects passed filter")

    # ═══════════════════════════════════════════════════════════
    # Phase 2: Semantic ranking (ChromaDB)
    # ═══════════════════════════════════════════════════════════
    semantic_scores = {}  # project_id → cosine similarity (0-1)

    if semantic_query:
        try:
            log("rag", "semantic_search_start", {"query": semantic_query, "top_k": 15}, node="property_matcher")
            t0 = _time.time()
            semantic_results = search_property_profiles(semantic_query, top_k=15)
            for r in semantic_results:
                pid = r.get("project_id", "")
                if pid:
                    semantic_scores[pid] = r["score"]
            logger.info(f"📊 Phase 2 (semantic): scored {len(semantic_scores)} projects")
            log("rag", "semantic_search_results", {
                "scored_count": len(semantic_scores),
                "scores": {pid: round(s, 4) for pid, s in list(semantic_scores.items())[:10]},
                "duration_ms": round((_time.time() - t0) * 1000),
            }, node="property_matcher")
            if semantic_results:
                top3 = sorted(semantic_results, key=lambda x: x["score"], reverse=True)[:3]
                for t in top3:
                    logger.info(f"  🎯 {t['project_name']}: {t['score']:.4f}")
        except Exception as e:
            logger.warning(f"⚠️ Semantic search failed, falling back to budget-only: {e}")

    # ═══════════════════════════════════════════════════════════
    # Phase 3: Amenity proximity scoring
    # ═══════════════════════════════════════════════════════════
    # For each project, check how many lifestyle-relevant amenities are nearby.
    # This makes "near mosque", "near gym", "near school" actually affect ranking.
    amenity_proximity_scores = {}  # project_id → 0-100

    if amenity_needs:
        log("node", "amenity_proximity_start", {
            "needs_count": len(amenity_needs),
            "projects_to_score": len(budget_project_map),
        }, node="property_matcher")

        for project_id, project in budget_project_map.items():
            lat = project["latitude"]
            lng = project["longitude"]
            match_count = 0
            total_needs = 0
            distance_bonus = 0.0

            categories_checked = set()
            for need in amenity_needs:
                cat = need["category"]
                if cat in categories_checked:
                    continue
                categories_checked.add(cat)
                total_needs += 1

                try:
                    nearby_result = check_nearby_amenities.invoke({
                        "latitude": lat,
                        "longitude": lng,
                        "category": cat,
                        "radius_km": 5.0,
                    })
                    places = json.loads(nearby_result)
                    if places:
                        match_count += 1
                        # Closer = higher bonus (max 1.0 for 0km, 0 for 5km)
                        closest_dist = places[0]["distance_km"]
                        distance_bonus += max(0, 1.0 - closest_dist / 5.0)
                except Exception as e:
                    logger.warning(f"Amenity proximity check failed for {cat} at {project_id}: {e}")

            if total_needs > 0:
                # Score: 60% based on fraction of needs met + 40% based on how close they are
                coverage = match_count / total_needs
                closeness = distance_bonus / total_needs
                amenity_proximity_scores[project_id] = round((coverage * 60 + closeness * 40) * 100 / 100)
            else:
                amenity_proximity_scores[project_id] = 50  # neutral

        log("node", "amenity_proximity_complete", {
            "scores": {pid: s for pid, s in list(amenity_proximity_scores.items())[:10]},
        }, node="property_matcher")
    else:
        # No amenity needs → neutral score for all
        for pid in budget_project_map:
            amenity_proximity_scores[pid] = 50

    logger.info(f"📊 Phase 3 (amenity proximity): scored {len(amenity_proximity_scores)} projects")

    # ═══════════════════════════════════════════════════════════
    # Phase 4: Timeline / possession scoring
    # Compare customer's desired move-in timeline with each project's possession date
    # ═══════════════════════════════════════════════════════════
    timeline_scores = {}  # project_id → 0-100

    for project_id, project in budget_project_map.items():
        possession_str = project.get("possession", "")
        timeline_scores[project_id] = _compute_timeline_score(possession_str, customer_timeline)

    logger.info(f"📊 Phase 4 (timeline): scored {len(timeline_scores)} projects (customer wants: {customer_timeline or 'not specified'})")
    log("node", "timeline_scoring_complete", {
        "customer_timeline": customer_timeline or "not specified",
        "scores": {pid: s for pid, s in list(timeline_scores.items())[:10]},
    }, node="property_matcher")

    # ═══════════════════════════════════════════════════════════
    # Phase 5: Merge scores → final ranking
    # 40% semantic + 20% budget + 20% amenity proximity + 20% timeline
    # ═══════════════════════════════════════════════════════════
    scored_properties = []

    for project_id, project in budget_project_map.items():
        # Semantic score (0-100 scale)
        raw_semantic = semantic_scores.get(project_id, 0.3)  # default 0.3 if not in semantic results
        semantic_score = raw_semantic * 100

        # Budget fit score (0-100): how well project price overlaps customer budget
        budget_score = _compute_budget_score(project, budget_min, budget_max)

        # Amenity proximity score (0-100): how close lifestyle amenities are
        amenity_score = amenity_proximity_scores.get(project_id, 50)

        # Timeline score (0-100): how well possession date matches customer timeline
        timeline_score = timeline_scores.get(project_id, 80)

        # Final score: 40% semantic + 20% budget + 20% amenity + 20% timeline
        final_score = round(0.40 * semantic_score + 0.20 * budget_score + 0.20 * amenity_score + 0.20 * timeline_score)
        final_score = min(final_score, 100)

        scored_properties.append({
            "project_id": project_id,
            "project": project,
            "final_score": final_score,
            "semantic_score": round(semantic_score, 1),
            "budget_score": round(budget_score, 1),
            "amenity_score": round(amenity_score, 1),
            "timeline_score": round(timeline_score, 1),
        })

    # Sort by final score descending
    scored_properties.sort(key=lambda x: x["final_score"], reverse=True)

    logger.info(f"📊 Phase 5 (merged): top scores = {[(p['project']['name'], p['final_score']) for p in scored_properties[:3]]}")

    # ═══════════════════════════════════════════════════════════
    # Phase 6: Enrich top 5 with nearby amenity details
    # ═══════════════════════════════════════════════════════════
    top_properties = scored_properties[:5]
    enriched = []

    for entry in top_properties:
        project = entry["project"]
        lat = project["latitude"]
        lng = project["longitude"]
        matching_reasons = []
        nearby_matches = []

        # Check nearby amenities for lifestyle needs (presentation only)
        categories_checked = set()
        for need in amenity_needs:
            cat = need["category"]
            if cat in categories_checked:
                continue
            categories_checked.add(cat)

            try:
                nearby_result = check_nearby_amenities.invoke({
                    "latitude": lat,
                    "longitude": lng,
                    "category": cat,
                    "radius_km": 3.0,
                })
                places = json.loads(nearby_result)

                if places:
                    closest = places[0]
                    dist = closest["distance_km"]
                    nearby_matches.append({
                        "name": closest["name"],
                        "category": cat,
                        "sub_category": closest.get("sub_category", ""),
                        "distance_km": dist,
                        "rating": closest.get("rating"),
                    })
                    matching_reasons.append(f"{closest['name']} is just {dist}km away")
            except Exception as e:
                logger.warning(f"Nearby search failed for {cat}: {e}")

        # Bonus reasons from internal amenities
        for amenity in project.get("amenities", []):
            for need in amenity_needs:
                if need["category"] == amenity["category"]:
                    matching_reasons.append(f"Has {amenity['name']} within the project")
                    break

        # Unit type recommendation
        unit_types = project.get("unit_types", {})
        rec_type = _recommend_unit_type(unit_types, preferred_type, budget_max, state)

        # Price range & over-budget flag
        price_info = unit_types.get(rec_type, {})
        price_range, over_budget = _format_price(price_info, budget_max)

        enriched.append({
            "project_id": project["project_id"],
            "project_name": project["name"],
            "location": project["location"],
            "tagline": project["tagline"],
            "match_score": entry["final_score"],
            "semantic_score": entry["semantic_score"],
            "budget_score": entry["budget_score"],
            "amenity_score": entry.get("amenity_score", 50),
            "timeline_score": entry.get("timeline_score", 80),
            "matching_reasons": matching_reasons[:6],
            "nearby_amenities": nearby_matches,
            "recommended_unit_type": rec_type or "2BR",
            "price_range": price_range,
            "over_budget": over_budget,
            "budget_match": project.get("budget_match", True),
            "available_units": project["available_units"],
            "highlights": project["highlights"],
            "possession": project["possession"],
            "amenities": project.get("amenities", []),
            "latitude": project.get("latitude"),
            "longitude": project.get("longitude"),
        })

    logger.info(f"🏠 Matched {len(enriched)} properties, top: {enriched[0]['project_name']} ({enriched[0]['match_score']}%)")

    log("node", "matching_complete", {
        "matched_count": len(enriched),
        "top_matches": [{"name": e["project_name"], "score": e["match_score"], "price": e["price_range"]} for e in enriched[:3]],
    }, node="property_matcher")
    log_node_exit("property_matcher", {"matches": len(enriched), "top_score": enriched[0]["match_score"]})

    return {
        "matched_properties": enriched,
        "stage": "property_presentation",
        "agent_actions": [{"node": "property_matcher", "matches": len(enriched), "top_score": enriched[0]["match_score"] if enriched else 0}],
    }


def _compute_budget_score(project: dict, budget_min: float, budget_max: float) -> float:
    """Score how well a project's price range overlaps the customer's budget (0-100)."""
    budget_min = _safe_float(budget_min)
    budget_max = _safe_float(budget_max)
    if not budget_min and not budget_max:
        return 50  # No budget info → neutral

    unit_types = project.get("unit_types", {})
    if not unit_types:
        return 50

    # Get the project's overall price range from units
    all_mins = [v["min"] for v in unit_types.values()]
    all_maxs = [v["max"] for v in unit_types.values()]
    proj_min = min(all_mins)
    proj_max = max(all_maxs)

    b_min = budget_min or 0
    b_max = budget_max or b_min * 2

    # Check overlap
    overlap_low = max(b_min * 0.8, proj_min)
    overlap_high = min(b_max * 1.2, proj_max)

    if overlap_low > overlap_high:
        # No overlap — penalize
        return 10

    # Overlap ratio relative to customer's budget range
    budget_range = b_max - b_min if b_max > b_min else b_max * 0.5
    overlap_range = overlap_high - overlap_low
    overlap_ratio = min(overlap_range / budget_range, 1.0) if budget_range > 0 else 0.5

    # Center alignment: how close is the midpoint of project range to customer range?
    proj_mid = (proj_min + proj_max) / 2
    budget_mid = (b_min + b_max) / 2
    center_diff = abs(proj_mid - budget_mid) / (budget_range or 1)
    center_score = max(0, 1 - center_diff * 0.5)

    return min(100, round((overlap_ratio * 60 + center_score * 40)))


def _recommend_unit_type(unit_types: dict, preferred_type: str, budget_max: float, state: dict) -> str:
    """Pick the best unit type for this customer at this project."""
    budget_max = _safe_float(budget_max)
    if not unit_types:
        return preferred_type or "2BR"

    # If preferred type exists in this project, use it
    if preferred_type and preferred_type in unit_types:
        return preferred_type

    # Infer from family
    family_members = state.get("collected_info", {}).get("family_members", [])
    needs_large = len(family_members) >= 3 or any(
        m in family_members for m in ["parents", "elderly parents", "children"]
    )

    type_order = sorted(unit_types.keys(), key=lambda t: (
        {"Studio": 0, "1BR": 1, "2BR": 2, "3BR": 3, "4BR": 4, "Penthouse": 5}.get(t, 2)
    ), reverse=needs_large)

    if budget_max:
        for ut in type_order:
            info = unit_types[ut]
            if info["min"] <= (budget_max * 1.2):
                return ut

    # Fallback: most affordable
    return min(unit_types.keys(), key=lambda t: unit_types[t]["min"])


def _format_price(price_info: dict, budget_max: float):
    """Format price range string and determine over-budget flag."""
    if price_info:
        pmin = price_info.get("min", 0)
        pmax = price_info.get("max", 0)
        fmt = lambda v: f"AED {v/1000:.1f}M" if v >= 1000 else f"AED {v:.0f}K"
        price_range = f"{fmt(pmin)} - {fmt(pmax)}"
        over_budget = bool(budget_max and pmin > budget_max)
    else:
        price_range = "Contact us"
        over_budget = False
    return price_range, over_budget
