"""Appointments API — calendar, availability, booking"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from datetime import date, timedelta
from typing import Optional, List

from db.database import get_db
from db.models import SalesAgent, TimeSlot, Booking
from models.schemas import (
    SalesAgentResponse, TimeSlotResponse, BookingRequest, BookingResponse
)

router = APIRouter()


@router.get("/agents", response_model=List[SalesAgentResponse])
async def list_sales_agents(
    specialization: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """List all sales agents"""
    query = select(SalesAgent).where(SalesAgent.is_active == True)
    if specialization:
        query = query.where(SalesAgent.specialization == specialization)
    result = await db.execute(query)
    return [SalesAgentResponse.model_validate(a) for a in result.scalars().all()]


@router.get("/agents/{agent_id}/availability", response_model=List[TimeSlotResponse])
async def get_availability(
    agent_id: str,
    target_date: Optional[date] = None,
    days_ahead: int = 7,
    db: AsyncSession = Depends(get_db),
):
    """Get available slots for a sales agent"""
    start = target_date or date.today() + timedelta(days=1)
    end = start + timedelta(days=days_ahead)

    result = await db.execute(
        select(TimeSlot).where(
            and_(
                TimeSlot.agent_id == agent_id,
                TimeSlot.date >= start,
                TimeSlot.date <= end,
                TimeSlot.is_available == True,
            )
        ).order_by(TimeSlot.date, TimeSlot.start_time)
    )
    slots = result.scalars().all()

    # Get agent name
    agent = await db.get(SalesAgent, agent_id)
    agent_name = agent.name if agent else None

    return [
        TimeSlotResponse(
            id=s.id, agent_id=s.agent_id, agent_name=agent_name,
            date=s.date, start_time=s.start_time, end_time=s.end_time,
            is_available=s.is_available,
        )
        for s in slots
    ]


@router.get("/slots/available", response_model=List[TimeSlotResponse])
async def get_all_available_slots(
    target_date: Optional[date] = None,
    days_ahead: int = 7,
    db: AsyncSession = Depends(get_db),
):
    """Get all available slots across all agents"""
    start = target_date or date.today() + timedelta(days=1)
    end = start + timedelta(days=days_ahead)

    result = await db.execute(
        select(TimeSlot, SalesAgent.name).join(
            SalesAgent, SalesAgent.id == TimeSlot.agent_id
        ).where(
            and_(
                TimeSlot.date >= start,
                TimeSlot.date <= end,
                TimeSlot.is_available == True,
            )
        ).order_by(TimeSlot.date, TimeSlot.start_time)
    )

    return [
        TimeSlotResponse(
            id=slot.id, agent_id=slot.agent_id, agent_name=name,
            date=slot.date, start_time=slot.start_time, end_time=slot.end_time,
            is_available=True,
        )
        for slot, name in result.all()
    ]


@router.post("/book", response_model=BookingResponse)
async def book_appointment(req: BookingRequest, db: AsyncSession = Depends(get_db)):
    """Book an appointment slot"""
    slot = await db.get(TimeSlot, req.slot_id)
    if not slot:
        raise HTTPException(status_code=404, detail="Slot not found")
    if not slot.is_available:
        raise HTTPException(status_code=409, detail="Slot already booked")

    # Mark slot as taken
    slot.is_available = False

    # Create booking
    import uuid
    booking = Booking(
        id=str(uuid.uuid4()),
        slot_id=req.slot_id,
        lead_id=req.lead_id,
        customer_name=req.customer_name,
        customer_phone=req.customer_phone,
        customer_email=req.customer_email,
        meeting_type=req.meeting_type,
        property_interest=req.property_interest,
        notes=req.notes,
        status="confirmed",
    )
    db.add(booking)
    await db.commit()
    await db.refresh(booking)

    # Get agent info for response
    agent = await db.get(SalesAgent, slot.agent_id)

    return BookingResponse(
        id=booking.id,
        slot_id=booking.slot_id,
        customer_name=booking.customer_name,
        meeting_type=booking.meeting_type,
        status=booking.status,
        agent_name=agent.name if agent else None,
        date=slot.date,
        start_time=slot.start_time,
        end_time=slot.end_time,
        property_interest=booking.property_interest,
        created_at=booking.created_at,
    )


@router.get("/bookings", response_model=List[BookingResponse])
async def list_bookings(
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """List all bookings"""
    query = select(Booking, TimeSlot, SalesAgent).join(
        TimeSlot, TimeSlot.id == Booking.slot_id
    ).join(
        SalesAgent, SalesAgent.id == TimeSlot.agent_id
    ).order_by(TimeSlot.date.desc(), TimeSlot.start_time)

    if status:
        query = query.where(Booking.status == status)

    result = await db.execute(query)

    return [
        BookingResponse(
            id=b.id, slot_id=b.slot_id, customer_name=b.customer_name,
            meeting_type=b.meeting_type, status=b.status,
            agent_name=agent.name, date=slot.date,
            start_time=slot.start_time, end_time=slot.end_time,
            property_interest=b.property_interest, created_at=b.created_at,
        )
        for b, slot, agent in result.all()
    ]


@router.patch("/{booking_id}/cancel")
async def cancel_booking(booking_id: str, db: AsyncSession = Depends(get_db)):
    """Cancel a booking and free the slot"""
    booking = await db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    booking.status = "cancelled"

    # Free the slot
    slot = await db.get(TimeSlot, booking.slot_id)
    if slot:
        slot.is_available = True

    await db.commit()
    return {"success": True, "message": "Booking cancelled"}
