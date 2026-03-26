"""
LangChain Tools — Inventory search with lifestyle-aware matching
"""

import time as _time
from typing import Optional
from langchain_core.tools import tool
from loguru import logger
from agent.activity_logger import log as alog


@tool
def search_properties(
    unit_type: Optional[str] = None,
    min_budget: Optional[float] = None,
    max_budget: Optional[float] = None,
    city: str = "Dubai",
) -> str:
    """Search available properties/projects in our inventory.
    
    Args:
        unit_type: Type like Studio, 1BR, 2BR, 3BR, 4BR, Penthouse
        min_budget: Minimum budget in AED thousands
        max_budget: Maximum budget in AED thousands
        city: City name (default Dubai)
    
    Returns:
        JSON string of matching projects with available units
    """
    import asyncio
    from sqlalchemy import select, func, and_
    from db.database import async_session
    from db.models import Project, Unit, ProjectAmenity

    async def _search():
        async with async_session() as db:
            # ── Query 1: Fetch active projects ──
            filters_desc = ["status = 'active'"]
            query = select(Project).where(Project.status == "active")
            if city:
                query = query.where(Project.city == city)
                filters_desc.append(f"city = '{city}'")

            alog("db", "query_execute", {
                "table": "projects",
                "operation": "SELECT",
                "filters": filters_desc,
                "sql_hint": f"SELECT * FROM projects WHERE {' AND '.join(filters_desc)}",
            }, node="search_properties")

            t0 = _time.time()
            result = await db.execute(query)
            projects = result.scalars().all()
            alog("db", "query_result", {
                "table": "projects",
                "rows_returned": len(projects),
                "project_names": [p.name for p in projects],
                "duration_ms": round((_time.time() - t0) * 1000, 1),
            }, node="search_properties")

            matches = []
            for p in projects:
                # ── Query 2: Fetch available units per project ──
                unit_filters = [f"project_id = '{p.id}'", "is_available = True"]
                unit_query = select(Unit).where(
                    and_(Unit.project_id == p.id, Unit.is_available == True)
                )
                if unit_type:
                    unit_query = unit_query.where(Unit.unit_type == unit_type)
                    unit_filters.append(f"unit_type = '{unit_type}'")

                alog("db", "query_execute", {
                    "table": "units",
                    "operation": "SELECT",
                    "filters": unit_filters,
                    "sql_hint": f"SELECT * FROM units WHERE {' AND '.join(unit_filters)}",
                    "for_project": p.name,
                }, node="search_properties")

                t1 = _time.time()
                units_result = await db.execute(unit_query)
                available = units_result.scalars().all()
                alog("db", "query_result", {
                    "table": "units",
                    "for_project": p.name,
                    "rows_returned": len(available),
                    "unit_types_found": list(set(u.unit_type for u in available)),
                    "price_range": f"AED {min(u.price for u in available):.0f}k - {max(u.price for u in available):.0f}k" if available else "N/A",
                    "duration_ms": round((_time.time() - t1) * 1000, 1),
                }, node="search_properties")

                if not available:
                    continue

                # ── Unit-level budget filtering ──
                budget_filtered = available
                if min_budget or max_budget:
                    budget_filtered = []
                    for u in available:
                        if min_budget and u.price < min_budget * 0.8:
                            continue
                        if max_budget and u.price > max_budget * 1.2:
                            continue
                        budget_filtered.append(u)

                    alog("db", "budget_filter_applied", {
                        "for_project": p.name,
                        "min_budget": min_budget,
                        "max_budget": max_budget,
                        "tolerance": "±20%",
                        "effective_range": f"AED {(min_budget or 0) * 0.8:.0f}k - {(max_budget or 999999) * 1.2:.0f}k",
                        "units_before_filter": len(available),
                        "units_after_filter": len(budget_filtered),
                    }, node="search_properties")

                # ── Query 3: Fetch project amenities ──
                alog("db", "query_execute", {
                    "table": "project_amenities",
                    "operation": "SELECT",
                    "filters": [f"project_id = '{p.id}'"],
                    "sql_hint": f"SELECT * FROM project_amenities WHERE project_id = '{p.id}'",
                    "for_project": p.name,
                }, node="search_properties")

                t2 = _time.time()
                am_result = await db.execute(
                    select(ProjectAmenity).where(ProjectAmenity.project_id == p.id)
                )
                amenities = am_result.scalars().all()
                alog("db", "query_result", {
                    "table": "project_amenities",
                    "for_project": p.name,
                    "rows_returned": len(amenities),
                    "amenity_names": [a.name for a in amenities],
                    "duration_ms": round((_time.time() - t2) * 1000, 1),
                }, node="search_properties")

                # Summarize unit types from BUDGET-FILTERED units
                units_for_summary = budget_filtered if budget_filtered else available
                type_prices = {}
                for u in units_for_summary:
                    if u.unit_type not in type_prices:
                        type_prices[u.unit_type] = {"min": u.price, "max": u.price, "count": 0}
                    tp = type_prices[u.unit_type]
                    tp["min"] = min(tp["min"], u.price)
                    tp["max"] = max(tp["max"], u.price)
                    tp["count"] += 1

                if not type_prices:
                    continue

                matches.append({
                    "project_id": p.id,
                    "name": p.name,
                    "location": f"{p.address}, {p.city}",
                    "latitude": p.latitude,
                    "longitude": p.longitude,
                    "tagline": p.tagline,
                    "possession": p.possession_date,
                    "rera": p.rera_number,
                    "available_units": len(units_for_summary),
                    "unit_types": type_prices,
                    "budget_match": len(budget_filtered) > 0,
                    "highlights": p.highlights or [],
                    "amenities": [{"name": a.name, "category": a.category, "icon": a.icon} for a in amenities],
                })

            alog("db", "search_complete", {
                "total_projects_scanned": len(projects),
                "matching_projects": len(matches),
                "matched_names": [m["name"] for m in matches],
            }, node="search_properties")

            return matches

    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                result = pool.submit(asyncio.run, _search()).result()
        else:
            result = asyncio.run(_search())
    except RuntimeError:
        result = asyncio.run(_search())

    import json
    logger.info(f"🏠 Property search: found {len(result)} projects")
    return json.dumps(result, indent=2)


@tool
def check_nearby_amenities(
    latitude: float,
    longitude: float,
    category: str,
    radius_km: float = 3.0,
) -> str:
    """Check nearby amenities/places around a property location.
    
    Args:
        latitude: Property latitude
        longitude: Property longitude  
        category: Category to search — sports, spiritual, education, health, shopping, transport, club, hotel, nature, leisure
        radius_km: Search radius in km (default 3km)
    
    Returns:
        JSON list of nearby places with distances
    """
    import asyncio
    from math import radians, cos, sin, asin, sqrt
    from sqlalchemy import select
    from db.database import async_session
    from db.models import NearbyPlace

    def haversine(lat1, lon1, lat2, lon2):
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
        return 2 * 6371 * asin(sqrt(a))

    async def _search():
        async with async_session() as db:
            alog("db", "query_execute", {
                "table": "nearby_places",
                "operation": "SELECT",
                "filters": [f"category = '{category}'"],
                "sql_hint": f"SELECT * FROM nearby_places WHERE category = '{category}'",
                "search_origin": f"({latitude}, {longitude})",
                "radius_km": radius_km,
            }, node="check_nearby_amenities")

            t0 = _time.time()
            result = await db.execute(
                select(NearbyPlace).where(NearbyPlace.category == category)
            )
            places = result.scalars().all()
            alog("db", "query_result", {
                "table": "nearby_places",
                "category": category,
                "rows_returned": len(places),
                "duration_ms": round((_time.time() - t0) * 1000, 1),
            }, node="check_nearby_amenities")

            nearby = []
            for p in places:
                dist = haversine(latitude, longitude, p.latitude, p.longitude)
                if dist <= radius_km:
                    nearby.append({
                        "name": p.name,
                        "category": p.category,
                        "sub_category": p.sub_category,
                        "distance_km": round(dist, 2),
                        "rating": p.rating,
                    })
            nearby.sort(key=lambda x: x["distance_km"])

            alog("db", "proximity_filter_result", {
                "total_places_in_category": len(places),
                "within_radius": len(nearby),
                "radius_km": radius_km,
                "nearby_names": [n["name"] for n in nearby[:10]],
            }, node="check_nearby_amenities")

            return nearby

    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                result = pool.submit(asyncio.run, _search()).result()
        else:
            result = asyncio.run(_search())
    except RuntimeError:
        result = asyncio.run(_search())

    import json
    logger.info(f"📍 Nearby {category}: found {len(result)} places")
    return json.dumps(result, indent=2)
