"""
LangChain Tools — Calendar availability and appointment booking
"""

import time as _time
from typing import Optional
from langchain_core.tools import tool
from loguru import logger
from agent.activity_logger import log as alog


@tool
def check_agent_availability(
    days_ahead: int = 7,
    specialization: Optional[str] = None,
) -> str:
    """Check available appointment slots with our sales agents.
    
    Args:
        days_ahead: How many days ahead to check (default 7)
        specialization: Filter by agent specialization — Luxury, Mid-Range, Affordable
    
    Returns:
        JSON of available slots grouped by agent and date
    """
    import asyncio
    from datetime import date, timedelta
    from sqlalchemy import select, and_
    from db.database import async_session
    from db.models import SalesAgent, TimeSlot

    async def _check():
        async with async_session() as db:
            start = date.today() + timedelta(days=1)
            end = start + timedelta(days=days_ahead)

            # ── Query 1: Fetch active agents ──
            agent_filters = ["is_active = True"]
            agent_query = select(SalesAgent).where(SalesAgent.is_active == True)
            if specialization:
                agent_query = agent_query.where(SalesAgent.specialization == specialization)
                agent_filters.append(f"specialization = '{specialization}'")

            alog("db", "query_execute", {
                "table": "sales_agents",
                "operation": "SELECT",
                "filters": agent_filters,
                "sql_hint": f"SELECT * FROM sales_agents WHERE {' AND '.join(agent_filters)}",
            }, node="check_agent_availability")

            t0 = _time.time()
            agents_result = await db.execute(agent_query)
            agents = agents_result.scalars().all()
            alog("db", "query_result", {
                "table": "sales_agents",
                "rows_returned": len(agents),
                "agent_names": [a.name for a in agents],
                "duration_ms": round((_time.time() - t0) * 1000, 1),
            }, node="check_agent_availability")

            availability = []
            for agent in agents:
                # ── Query 2: Fetch available slots per agent ──
                slot_filters = [
                    f"agent_id = '{agent.id}'",
                    f"date >= '{start}'",
                    f"date <= '{end}'",
                    "is_available = True",
                ]
                alog("db", "query_execute", {
                    "table": "time_slots",
                    "operation": "SELECT",
                    "filters": slot_filters,
                    "sql_hint": f"SELECT * FROM time_slots WHERE {' AND '.join(slot_filters)} ORDER BY date, start_time LIMIT 10",
                    "for_agent": agent.name,
                    "date_range": f"{start} to {end}",
                }, node="check_agent_availability")

                t1 = _time.time()
                slots_result = await db.execute(
                    select(TimeSlot).where(
                        and_(
                            TimeSlot.agent_id == agent.id,
                            TimeSlot.date >= start,
                            TimeSlot.date <= end,
                            TimeSlot.is_available == True,
                        )
                    ).order_by(TimeSlot.date, TimeSlot.start_time).limit(10)
                )
                slots = slots_result.scalars().all()

                alog("db", "query_result", {
                    "table": "time_slots",
                    "for_agent": agent.name,
                    "rows_returned": len(slots),
                    "slots_preview": [
                        f"{s.date.strftime('%a %b %d')} {s.start_time.strftime('%I:%M %p')}-{s.end_time.strftime('%I:%M %p')}"
                        for s in slots[:5]
                    ],
                    "duration_ms": round((_time.time() - t1) * 1000, 1),
                }, node="check_agent_availability")

                if slots:
                    availability.append({
                        "agent_id": agent.id,
                        "agent_name": agent.name,
                        "specialization": agent.specialization,
                        "bio": agent.bio,
                        "slots": [
                            {
                                "slot_id": s.id,
                                "date": str(s.date),
                                "day": s.date.strftime("%A"),
                                "start_time": s.start_time.strftime("%I:%M %p"),
                                "end_time": s.end_time.strftime("%I:%M %p"),
                            }
                            for s in slots
                        ]
                    })

            alog("db", "availability_summary", {
                "agents_with_slots": len(availability),
                "total_slots": sum(len(a["slots"]) for a in availability),
                "agents_without_slots": len(agents) - len(availability),
            }, node="check_agent_availability")

            return availability

    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                result = pool.submit(asyncio.run, _check()).result()
        else:
            result = asyncio.run(_check())
    except RuntimeError:
        result = asyncio.run(_check())

    import json
    total_slots = sum(len(a["slots"]) for a in result)
    logger.info(f"📅 Calendar check: {len(result)} agents, {total_slots} slots available")
    return json.dumps(result, indent=2)


@tool
def book_appointment(
    slot_id: str,
    customer_name: str,
    meeting_type: str = "site_visit",
    customer_phone: Optional[str] = None,
    customer_email: Optional[str] = None,
    property_interest: Optional[str] = None,
    notes: Optional[str] = None,
) -> str:
    """Book an appointment with a sales agent.
    
    Args:
        slot_id: The time slot ID to book
        customer_name: Customer's name
        meeting_type: Type of meeting — site_visit, video_call, phone_call
        customer_phone: Customer phone number
        customer_email: Customer email
        property_interest: Which property they're interested in
        notes: Additional notes
    
    Returns:
        JSON with booking confirmation details
    """
    import asyncio
    import uuid
    from db.database import async_session
    from db.models import TimeSlot, Booking, SalesAgent

    async def _book():
        async with async_session() as db:
            # ── Query 1: Fetch the slot by ID ──
            alog("db", "query_execute", {
                "table": "time_slots",
                "operation": "SELECT (GET by PK)",
                "filters": [f"id = '{slot_id}'"],
                "sql_hint": f"SELECT * FROM time_slots WHERE id = '{slot_id}'",
            }, node="book_appointment")

            t0 = _time.time()
            slot = await db.get(TimeSlot, slot_id)
            alog("db", "query_result", {
                "table": "time_slots",
                "found": slot is not None,
                "slot_details": {
                    "date": str(slot.date) if slot else None,
                    "time": f"{slot.start_time.strftime('%I:%M %p')}-{slot.end_time.strftime('%I:%M %p')}" if slot else None,
                    "is_available": slot.is_available if slot else None,
                } if slot else "NOT FOUND",
                "duration_ms": round((_time.time() - t0) * 1000, 1),
            }, node="book_appointment")

            if not slot:
                alog("db", "booking_error", {"reason": "Slot not found", "slot_id": slot_id}, node="book_appointment")
                return {"error": "Slot not found"}
            if not slot.is_available:
                alog("db", "booking_error", {"reason": "Slot already booked", "slot_id": slot_id}, node="book_appointment")
                return {"error": "Slot already booked"}

            # ── UPDATE: Mark slot unavailable ──
            slot.is_available = False
            alog("db", "query_execute", {
                "table": "time_slots",
                "operation": "UPDATE",
                "set": {"is_available": False},
                "sql_hint": f"UPDATE time_slots SET is_available = False WHERE id = '{slot_id}'",
            }, node="book_appointment")

            # ── INSERT: Create booking ──
            booking_id = str(uuid.uuid4())
            booking = Booking(
                id=booking_id,
                slot_id=slot_id,
                customer_name=customer_name,
                customer_phone=customer_phone,
                customer_email=customer_email,
                meeting_type=meeting_type,
                property_interest=property_interest,
                notes=notes,
                status="confirmed",
            )
            db.add(booking)

            alog("db", "query_execute", {
                "table": "bookings",
                "operation": "INSERT",
                "data": {
                    "booking_id": booking_id,
                    "slot_id": slot_id,
                    "customer_name": customer_name,
                    "customer_phone": customer_phone or "N/A",
                    "customer_email": customer_email or "N/A",
                    "meeting_type": meeting_type,
                    "property_interest": property_interest or "N/A",
                },
                "sql_hint": f"INSERT INTO bookings (id, slot_id, customer_name, ...) VALUES ('{booking_id}', '{slot_id}', '{customer_name}', ...)",
            }, node="book_appointment")

            t1 = _time.time()
            await db.commit()
            alog("db", "commit_success", {
                "tables_affected": ["time_slots", "bookings"],
                "operations": ["UPDATE time_slots", "INSERT bookings"],
                "duration_ms": round((_time.time() - t1) * 1000, 1),
            }, node="book_appointment")

            # ── Query 3: Fetch agent details ──
            alog("db", "query_execute", {
                "table": "sales_agents",
                "operation": "SELECT (GET by PK)",
                "filters": [f"id = '{slot.agent_id}'"],
                "sql_hint": f"SELECT * FROM sales_agents WHERE id = '{slot.agent_id}'",
            }, node="book_appointment")

            agent = await db.get(SalesAgent, slot.agent_id)
            alog("db", "query_result", {
                "table": "sales_agents",
                "agent_name": agent.name if agent else "Unknown",
                "agent_phone": agent.phone if agent else None,
            }, node="book_appointment")

            return {
                "booking_id": booking.id,
                "agent_name": agent.name if agent else "Our agent",
                "agent_phone": agent.phone if agent else None,
                "date": str(slot.date),
                "day": slot.date.strftime("%A"),
                "start_time": slot.start_time.strftime("%I:%M %p"),
                "end_time": slot.end_time.strftime("%I:%M %p"),
                "meeting_type": meeting_type,
                "status": "confirmed",
            }

    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                result = pool.submit(asyncio.run, _book()).result()
        else:
            result = asyncio.run(_book())
    except RuntimeError:
        result = asyncio.run(_book())

    import json
    logger.info(f"✅ Appointment booked: {result.get('booking_id', 'error')}")
    return json.dumps(result, indent=2)
