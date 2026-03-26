"""
Property Profile Embedder — Builds rich text descriptions of each project
and embeds them into ChromaDB for semantic lifestyle-based matching.

Called once at startup after DB seed.
"""

import asyncio
from loguru import logger


def embed_property_profiles():
    """Build and embed one rich-text profile per project into ChromaDB.
    
    Skips if collection already has the correct number of profiles.
    Resets and re-embeds if project count changed (handles re-seeding).
    Forces re-embed if FORCE_REEMBED env var is set.
    """
    import os
    from knowledge.vector_store import (
        get_property_collection,
        add_property_profiles,
        reset_property_profiles,
    )

    # Get project data from DB
    profiles = _load_project_profiles()
    if not profiles:
        logger.warning("⚠️ No projects found in DB — skipping property embedding")
        return

    collection = get_property_collection()
    if collection is None:
        logger.warning("⚠️ ChromaDB not available — skipping property embedding")
        return

    # Check if we need to re-embed
    existing_count = collection.count()
    force_reembed = os.getenv("FORCE_REEMBED", "").lower() in ("1", "true", "yes")
    if existing_count == len(profiles) and not force_reembed:
        logger.info(f"🏠 Property profiles already embedded ({existing_count} docs)")
        return

    # Reset and re-embed
    if existing_count > 0:
        logger.info(f"🔄 Project count changed ({existing_count} → {len(profiles)}), re-embedding...")
        reset_property_profiles()
        # Re-get collection after reset
        collection = get_property_collection()
        if collection is None:
            return

    texts = []
    metadatas = []
    ids = []

    for p in profiles:
        text = _build_profile_text(p)
        texts.append(text)
        metadatas.append({
            "project_id": p["project_id"],
            "project_name": p["name"],
            "price_min": p["price_min"],
            "price_max": p["price_max"],
            "location": p["location"],
        })
        ids.append(f"prop-{p['project_id']}")

    add_property_profiles(texts, metadatas, ids)
    logger.info(f"🏠 Embedded {len(texts)} property profiles into ChromaDB")


def _build_profile_text(project: dict) -> str:
    """Build a rich, natural-language profile text for embedding.
    
    This text is what the semantic search matches against.
    It should contain lifestyle keywords, amenities, nearby places,
    and persona descriptions that align with how customers describe themselves.
    Includes both English AND Arabic text for multilingual matching.
    """
    name = project["name"]
    location = project["location"]
    description = project["description"]
    tagline = project["tagline"]
    highlights = ", ".join(project.get("highlights", []))

    # Amenities as a natural-sounding list
    amenities = project.get("amenities", [])
    amenity_text = ", ".join(a["name"] for a in amenities) if amenities else "premium facilities"

    # Nearby places grouped by category
    nearby = project.get("nearby_places", [])
    nearby_parts = []
    for place in nearby:
        nearby_parts.append(f"{place['name']} ({place['category']})")
    nearby_text = ", ".join(nearby_parts) if nearby_parts else ""

    # Price range
    pmin = project["price_min"]
    pmax = project["price_max"]
    fmt = lambda v: f"AED {v/1000:.1f}M" if v >= 1000 else f"AED {v:.0f}K"
    price_text = f"Price range: {fmt(pmin)} to {fmt(pmax)}"

    # Unit types available
    unit_types = project.get("unit_types", [])
    types_text = ", ".join(unit_types) if unit_types else ""

    # Build the full profile (English)
    parts = [
        f"{name} in {location}.",
        f"{description}",
        f"Tagline: {tagline}.",
        f"Key features: {highlights}.",
        f"Amenities: {amenity_text}.",
    ]

    if nearby_text:
        parts.append(f"Nearby: {nearby_text}.")

    if types_text:
        parts.append(f"Available unit types: {types_text}.")

    parts.append(f"{price_text}.")

    # Add persona description for better semantic matching
    persona = project.get("persona", "")
    if persona:
        parts.append(f"Best suited for: {persona}.")

    # ── Arabic section for multilingual matching ──
    try:
        from translations.ar import (
            PROJECT_NAMES_AR, PROJECT_DESCRIPTIONS_AR, AREA_NAMES_AR,
            HIGHLIGHTS_AR, t_highlights_list,
        )
        project_id = project.get("project_id", "")
        ar_name = PROJECT_NAMES_AR.get(project_id, "")
        ar_desc = PROJECT_DESCRIPTIONS_AR.get(project_id, "")
        ar_highlights = t_highlights_list(project.get("highlights", []), "ar")

        if ar_name:
            parts.append(f"الاسم: {ar_name}.")
        if ar_desc:
            parts.append(ar_desc)
        if ar_highlights:
            parts.append(f"المميزات: {', '.join(ar_highlights)}.")
        # Arabic location
        location_base = location.split(",")[0].strip()
        ar_loc = AREA_NAMES_AR.get(location_base, "")
        if ar_loc:
            parts.append(f"الموقع: {ar_loc}.")
        # Arabic lifestyle keywords for matching
        parts.append("عائلة، أطفال، رياضة، تنس، سباحة، يوغا، مسجد، مدرسة، حديقة، شاطئ، استثمار، سكن")
    except Exception:
        pass  # Gracefully skip if translations not available

    return " ".join(parts)


def _load_project_profiles() -> list:
    """Load all projects with their amenities, nearby places, and unit types from DB."""

    async def _fetch():
        from sqlalchemy import select, func, distinct
        from db.database import async_session
        from db.models import Project, ProjectAmenity, NearbyPlace, Unit
        from math import radians, cos, sin, asin, sqrt

        def haversine(lat1, lon1, lat2, lon2):
            lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
            dlat = lat2 - lat1
            dlon = lon2 - lon1
            a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
            return 2 * 6371 * asin(sqrt(a))

        async with async_session() as db:
            # Get all active projects
            result = await db.execute(select(Project).where(Project.status == "active"))
            projects = result.scalars().all()

            profiles = []
            for p in projects:
                # Get amenities
                am_result = await db.execute(
                    select(ProjectAmenity).where(ProjectAmenity.project_id == p.id)
                )
                amenities = am_result.scalars().all()

                # Get nearby places within 5km
                np_result = await db.execute(select(NearbyPlace))
                all_places = np_result.scalars().all()
                nearby = []
                for place in all_places:
                    dist = haversine(p.latitude, p.longitude, place.latitude, place.longitude)
                    if dist <= 5.0:
                        nearby.append({
                            "name": place.name,
                            "category": place.category,
                            "sub_category": place.sub_category,
                            "distance_km": round(dist, 2),
                        })
                nearby.sort(key=lambda x: x["distance_km"])

                # Get available unit types
                ut_result = await db.execute(
                    select(distinct(Unit.unit_type)).where(
                        Unit.project_id == p.id,
                        Unit.is_available == True,
                    )
                )
                unit_types = [row[0] for row in ut_result.fetchall()]

                # Build persona description from project characteristics
                persona = _infer_persona(p, amenities, nearby)

                profiles.append({
                    "project_id": p.id,
                    "name": p.name,
                    "location": f"{p.address}, {p.city}",
                    "description": p.description,
                    "tagline": p.tagline,
                    "highlights": p.highlights or [],
                    "price_min": p.price_min,
                    "price_max": p.price_max,
                    "amenities": [{"name": a.name, "category": a.category} for a in amenities],
                    "nearby_places": nearby[:15],  # Top 15 closest
                    "unit_types": unit_types,
                    "persona": persona,
                })

            return profiles

    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                return pool.submit(asyncio.run, _fetch()).result()
        else:
            return asyncio.run(_fetch())
    except RuntimeError:
        return asyncio.run(_fetch())


def _infer_persona(project, amenities, nearby) -> str:
    """Infer a natural-language persona description from project data.
    
    This helps the embedding capture WHO the project is best for,
    matching natural language queries like 'family with kids who love tennis'.
    """
    amenity_names = " ".join(a.name.lower() for a in amenities)
    nearby_cats = set(n["category"] for n in nearby)
    nearby_subs = set(n.get("sub_category", "") for n in nearby)
    highlights = " ".join(h.lower() for h in (project.highlights or []))
    desc = (project.description or "").lower()

    persona_parts = []

    # Family signals
    if any(w in amenity_names + desc for w in ["children", "kids", "family", "playground", "school", "adventure zone"]):
        persona_parts.append("families with children")
    if any(w in amenity_names + desc for w in ["senior", "elderly", "relaxation garden"]):
        persona_parts.append("multi-generational families with elderly parents")

    # Sports signals
    sports_found = []
    sport_map = {"tennis": "tennis", "cricket": "cricket", "football": "football",
                 "padel": "padel", "swimming": "swimming", "basketball": "basketball",
                 "cycling": "cycling", "jogging": "jogging and running", "running": "running",
                 "yoga": "yoga", "gym": "fitness", "kayak": "kayaking"}
    for keyword, sport in sport_map.items():
        if keyword in amenity_names + desc + highlights:
            sports_found.append(sport)
    if sports_found:
        persona_parts.append(f"people who enjoy {', '.join(sports_found[:4])}")

    # Spiritual signals
    if any(w in amenity_names + desc for w in ["meditation", "spiritual", "wellness", "ayurve", "temple", "mosque", "yoga"]):
        persona_parts.append("spiritual seekers and wellness enthusiasts")

    # Nature signals
    if any(w in amenity_names + desc + highlights for w in ["park", "garden", "nature", "green", "lagoon", "bird", "organic"]):
        persona_parts.append("nature lovers who value green spaces")

    # Professional signals
    if any(w in amenity_names + desc for w in ["co-working", "business", "finance", "banking", "difc", "professional"]):
        persona_parts.append("business professionals and investors")

    # Social/entertainment signals
    if any(w in amenity_names + desc for w in ["nightlife", "party", "lounge", "beach club", "cinema", "dining", "entertainment"]):
        persona_parts.append("social couples and entertainment seekers")

    # Budget signals
    if project.price_min and project.price_min < 700:
        persona_parts.append("budget-conscious first-time buyers")
    elif project.price_min and project.price_min > 1500:
        persona_parts.append("luxury buyers and high-net-worth individuals")

    # Education nearby
    if "education" in nearby_cats or "school" in nearby_subs:
        persona_parts.append("families prioritizing school proximity")

    # Health nearby
    if "health" in nearby_cats:
        persona_parts.append("health-conscious residents needing hospital access")

    return ", ".join(persona_parts) if persona_parts else "discerning Dubai property buyers"
