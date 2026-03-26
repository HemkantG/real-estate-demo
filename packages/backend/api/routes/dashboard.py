"""Dashboard API — analytics and stats"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from datetime import date, timedelta

from db.database import get_db
from db.models import Lead, Booking, TimeSlot, Unit, Project, Conversation
from models.schemas import DashboardStats

router = APIRouter()


@router.get("/stats", response_model=DashboardStats)
async def get_stats(db: AsyncSession = Depends(get_db)):
    """Get dashboard statistics"""
    total_leads = await db.scalar(select(func.count()).select_from(Lead)) or 0
    new_leads = await db.scalar(select(func.count()).select_from(Lead).where(Lead.status == "new")) or 0
    qualified = await db.scalar(select(func.count()).select_from(Lead).where(Lead.status == "qualified")) or 0
    converted = await db.scalar(select(func.count()).select_from(Lead).where(Lead.status == "converted")) or 0

    today = date.today()
    week_end = today + timedelta(days=7)

    appointments_today = await db.scalar(
        select(func.count()).select_from(Booking).join(TimeSlot).where(
            and_(TimeSlot.date == today, Booking.status == "confirmed")
        )
    ) or 0

    appointments_week = await db.scalar(
        select(func.count()).select_from(Booking).join(TimeSlot).where(
            and_(TimeSlot.date >= today, TimeSlot.date <= week_end, Booking.status == "confirmed")
        )
    ) or 0

    total_properties = await db.scalar(select(func.count()).select_from(Project)) or 0
    available_units = await db.scalar(
        select(func.count()).select_from(Unit).where(Unit.is_available == True)
    ) or 0

    total_bookings = await db.scalar(select(func.count()).select_from(Booking)) or 0
    total_conversations = await db.scalar(select(func.count()).select_from(Conversation)) or 0

    conversion_rate = (converted / total_leads * 100) if total_leads > 0 else 0.0

    return DashboardStats(
        total_leads=total_leads,
        new_leads=new_leads,
        qualified_leads=qualified,
        total_bookings=total_bookings,
        total_conversations=total_conversations,
        appointments_today=appointments_today,
        appointments_week=appointments_week,
        total_properties=total_properties,
        available_units=available_units,
        conversion_rate=round(conversion_rate, 1),
    )


@router.get("/recent-leads")
async def recent_leads(limit: int = 10, db: AsyncSession = Depends(get_db)):
    """Get recent leads for dashboard"""
    result = await db.execute(
        select(Lead).order_by(Lead.created_at.desc()).limit(limit)
    )
    leads = result.scalars().all()
    return {"leads": [
        {
            "id": l.id,
            "name": l.customer_name or "Unknown",
            "status": l.status,
            "type": l.preferred_type,
            "budget": f"AED {l.budget_min or 0}K-{l.budget_max or 0}K",
            "created": str(l.created_at) if l.created_at else None,
        }
        for l in leads
    ]}


@router.get("/recent-bookings")
async def recent_bookings(limit: int = 10, db: AsyncSession = Depends(get_db)):
    """Get recent bookings"""
    from db.models import SalesAgent
    result = await db.execute(
        select(Booking, TimeSlot, SalesAgent).join(
            TimeSlot, TimeSlot.id == Booking.slot_id
        ).join(
            SalesAgent, SalesAgent.id == TimeSlot.agent_id
        ).order_by(Booking.created_at.desc()).limit(limit)
    )
    return {"bookings": [
        {
            "id": b.id,
            "customer": b.customer_name,
            "agent": agent.name,
            "date": str(slot.date),
            "time": f"{slot.start_time.strftime('%H:%M')}-{slot.end_time.strftime('%H:%M')}",
            "type": b.meeting_type,
            "status": b.status,
        }
        for b, slot, agent in result.all()
    ]}
