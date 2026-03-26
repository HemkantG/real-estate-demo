"""API routes for public amenities — browse, search by category, proximity search"""

from math import radians, cos, sin, asin, sqrt
from typing import Optional

from fastapi import APIRouter, Query
from sqlalchemy import select, func
from db.database import async_session
from db.models import NearbyPlace

router = APIRouter()


def _haversine(lat1, lon1, lat2, lon2):
    """Calculate distance in km between two GPS points."""
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 2 * 6371 * asin(sqrt(a))


@router.get("/")
async def list_amenities(
    category: Optional[str] = Query(None, description="Filter by category: sports, spiritual, education, health, shopping, transport, club, hotel, nature, leisure"),
    sub_category: Optional[str] = Query(None, description="Filter by sub-category: mosque, hospital, school, gym, etc."),
):
    """List all public amenities, optionally filtered by category."""
    async with async_session() as db:
        query = select(NearbyPlace)
        if category:
            query = query.where(NearbyPlace.category == category)
        if sub_category:
            query = query.where(NearbyPlace.sub_category == sub_category)
        query = query.order_by(NearbyPlace.category, NearbyPlace.name)
        result = await db.execute(query)
        places = result.scalars().all()
        return [
            {
                "id": p.id,
                "name": p.name,
                "category": p.category,
                "sub_category": p.sub_category,
                "latitude": p.latitude,
                "longitude": p.longitude,
                "city": p.city,
                "address": p.address,
                "rating": p.rating,
            }
            for p in places
        ]


@router.get("/categories")
async def list_categories():
    """Get all amenity categories with counts."""
    async with async_session() as db:
        result = await db.execute(
            select(NearbyPlace.category, func.count(NearbyPlace.id))
            .group_by(NearbyPlace.category)
            .order_by(NearbyPlace.category)
        )
        rows = result.all()
        return [{"category": row[0], "count": row[1]} for row in rows]


@router.get("/nearby")
async def nearby_amenities(
    lat: float = Query(..., description="Latitude"),
    lng: float = Query(..., description="Longitude"),
    radius_km: float = Query(3.0, description="Search radius in km"),
    category: Optional[str] = Query(None, description="Filter by category"),
):
    """Find amenities near a given GPS point."""
    async with async_session() as db:
        query = select(NearbyPlace)
        if category:
            query = query.where(NearbyPlace.category == category)
        result = await db.execute(query)
        places = result.scalars().all()

        nearby = []
        for p in places:
            dist = _haversine(lat, lng, p.latitude, p.longitude)
            if dist <= radius_km:
                nearby.append({
                    "id": p.id,
                    "name": p.name,
                    "category": p.category,
                    "sub_category": p.sub_category,
                    "latitude": p.latitude,
                    "longitude": p.longitude,
                    "distance_km": round(dist, 2),
                    "rating": p.rating,
                })
        nearby.sort(key=lambda x: x["distance_km"])
        return nearby
