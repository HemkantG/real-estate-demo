"""Properties API — inventory, search, proximity matching"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from typing import Optional, List
from math import radians, cos, sin, asin, sqrt

from db.database import get_db
from db.models import Project, Unit, ProjectAmenity, NearbyPlace
from models.schemas import (
    ProjectResponse, ProjectDetailResponse, UnitResponse,
    AmenityResponse, NearbyPlaceResponse, PropertyMatchResult
)

router = APIRouter()


def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance in km between two GPS points"""
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 2 * 6371 * asin(sqrt(a))


@router.get("", response_model=List[ProjectResponse])
async def list_projects(
    city: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    unit_type: Optional[str] = None,
    status: Optional[str] = "active",
    db: AsyncSession = Depends(get_db),
):
    """List all projects with optional filters"""
    query = select(Project)
    if city:
        query = query.where(Project.city == city)
    if status:
        query = query.where(Project.status == status)
    if min_price:
        query = query.where(Project.price_max >= min_price)
    if max_price:
        query = query.where(Project.price_min <= max_price)

    result = await db.execute(query)
    projects = result.scalars().all()

    responses = []
    for p in projects:
        # Count available units
        avail_count = await db.scalar(
            select(func.count()).select_from(Unit).where(
                and_(Unit.project_id == p.id, Unit.is_available == True)
            )
        )
        # Get amenities
        amenity_result = await db.execute(
            select(ProjectAmenity).where(ProjectAmenity.project_id == p.id)
        )
        amenities = amenity_result.scalars().all()

        # Filter by unit type if specified
        if unit_type:
            has_type = await db.scalar(
                select(func.count()).select_from(Unit).where(
                    and_(Unit.project_id == p.id, Unit.unit_type == unit_type, Unit.is_available == True)
                )
            )
            if not has_type:
                continue

        resp = ProjectResponse(
            id=p.id, name=p.name, slug=p.slug, developer=p.developer,
            description=p.description, tagline=p.tagline, address=p.address,
            city=p.city, latitude=p.latitude, longitude=p.longitude,
            rera_number=p.rera_number, status=p.status,
            possession_date=p.possession_date, total_units=p.total_units,
            price_min=p.price_min, price_max=p.price_max,
            hero_image=p.hero_image, gallery_images=p.gallery_images or [],
            highlights=p.highlights or [],
            amenities=[AmenityResponse(name=a.name, category=a.category, icon=a.icon) for a in amenities],
            available_units=avail_count,
        )
        responses.append(resp)

    return responses


@router.get("/{project_id}", response_model=ProjectDetailResponse)
async def get_project(project_id: str, db: AsyncSession = Depends(get_db)):
    """Get project detail with all units"""
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if not project:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Project not found")

    # Units
    units_result = await db.execute(
        select(Unit).where(Unit.project_id == project_id).order_by(Unit.unit_type, Unit.floor)
    )
    units = units_result.scalars().all()

    # Amenities
    amenity_result = await db.execute(
        select(ProjectAmenity).where(ProjectAmenity.project_id == project_id)
    )
    amenities = amenity_result.scalars().all()

    # Unit type summary
    type_summary = {}
    for u in units:
        if u.unit_type not in type_summary:
            type_summary[u.unit_type] = {"count": 0, "available": 0, "price_min": u.price, "price_max": u.price, "area_min": u.carpet_area, "area_max": u.carpet_area}
        s = type_summary[u.unit_type]
        s["count"] += 1
        if u.is_available:
            s["available"] += 1
        s["price_min"] = min(s["price_min"], u.price)
        s["price_max"] = max(s["price_max"], u.price)
        if u.carpet_area:
            s["area_min"] = min(s["area_min"] or u.carpet_area, u.carpet_area)
            s["area_max"] = max(s["area_max"] or u.carpet_area, u.carpet_area)

    avail_count = sum(1 for u in units if u.is_available)

    return ProjectDetailResponse(
        id=project.id, name=project.name, slug=project.slug, developer=project.developer,
        description=project.description, tagline=project.tagline, address=project.address,
        city=project.city, latitude=project.latitude, longitude=project.longitude,
        rera_number=project.rera_number, status=project.status,
        possession_date=project.possession_date, total_units=project.total_units,
        price_min=project.price_min, price_max=project.price_max,
        hero_image=project.hero_image, gallery_images=project.gallery_images or [],
        highlights=project.highlights or [],
        amenities=[AmenityResponse(name=a.name, category=a.category, icon=a.icon) for a in amenities],
        available_units=avail_count,
        units=[UnitResponse.model_validate(u) for u in units],
        unit_type_summary=type_summary,
    )


@router.get("/{project_id}/units", response_model=List[UnitResponse])
async def get_units(
    project_id: str,
    unit_type: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    available_only: bool = True,
    db: AsyncSession = Depends(get_db),
):
    """Get units for a project with filters"""
    query = select(Unit).where(Unit.project_id == project_id)
    if unit_type:
        query = query.where(Unit.unit_type == unit_type)
    if min_price:
        query = query.where(Unit.price >= min_price)
    if max_price:
        query = query.where(Unit.price <= max_price)
    if available_only:
        query = query.where(Unit.is_available == True)
    query = query.order_by(Unit.price)

    result = await db.execute(query)
    return [UnitResponse.model_validate(u) for u in result.scalars().all()]


@router.get("/nearby/places", response_model=List[NearbyPlaceResponse])
async def get_nearby_places(
    lat: float = Query(...),
    lng: float = Query(...),
    category: Optional[str] = None,
    sub_category: Optional[str] = None,
    radius_km: float = 5.0,
    db: AsyncSession = Depends(get_db),
):
    """Find nearby places within radius of a GPS point"""
    query = select(NearbyPlace)
    if category:
        query = query.where(NearbyPlace.category == category)
    if sub_category:
        query = query.where(NearbyPlace.sub_category == sub_category)

    result = await db.execute(query)
    places = result.scalars().all()

    nearby = []
    for p in places:
        dist = haversine(lat, lng, p.latitude, p.longitude)
        if dist <= radius_km:
            resp = NearbyPlaceResponse(
                id=p.id, name=p.name, category=p.category,
                sub_category=p.sub_category, latitude=p.latitude,
                longitude=p.longitude, distance_km=round(dist, 2),
                rating=p.rating,
            )
            nearby.append(resp)

    nearby.sort(key=lambda x: x.distance_km)
    return nearby
