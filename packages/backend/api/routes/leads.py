"""Leads API — lead management"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional, List

from db.database import get_db
from db.models import Lead
from models.schemas import LeadCreate, LeadResponse

router = APIRouter()


@router.post("", response_model=LeadResponse)
async def create_lead(req: LeadCreate, db: AsyncSession = Depends(get_db)):
    """Create a new lead"""
    import uuid
    lead = Lead(
        id=str(uuid.uuid4()),
        customer_name=req.customer_name,
        customer_phone=req.customer_phone,
        customer_email=req.customer_email,
        budget_min=req.budget_min,
        budget_max=req.budget_max,
        preferred_type=req.preferred_type,
        preferred_location=req.preferred_location,
        timeline=req.timeline,
        purpose=req.purpose,
        lifestyle_profile=req.lifestyle_profile,
        matched_properties=req.matched_properties,
        conversation_summary=req.conversation_summary,
        source=req.source,
        status=req.status,
    )
    db.add(lead)
    await db.commit()
    await db.refresh(lead)
    return LeadResponse.model_validate(lead)


@router.get("", response_model=List[LeadResponse])
async def list_leads(
    status: Optional[str] = None,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
):
    """List all leads"""
    query = select(Lead).order_by(Lead.created_at.desc()).limit(limit)
    if status:
        query = query.where(Lead.status == status)
    result = await db.execute(query)
    return [LeadResponse.model_validate(l) for l in result.scalars().all()]


@router.get("/{lead_id}", response_model=LeadResponse)
async def get_lead(lead_id: str, db: AsyncSession = Depends(get_db)):
    """Get a single lead"""
    lead = await db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return LeadResponse.model_validate(lead)


@router.patch("/{lead_id}")
async def update_lead(lead_id: str, updates: dict, db: AsyncSession = Depends(get_db)):
    """Update lead fields"""
    lead = await db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    for key, value in updates.items():
        if hasattr(lead, key):
            setattr(lead, key, value)
    await db.commit()
    return {"success": True}
