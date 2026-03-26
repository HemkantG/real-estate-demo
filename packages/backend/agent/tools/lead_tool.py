"""
LangChain Tool — Save lead information
"""

import time as _time
from typing import Optional, Dict, Any, List
from langchain_core.tools import tool
from loguru import logger
from agent.activity_logger import log as alog


@tool
def save_lead_info(
    customer_name: Optional[str] = None,
    customer_phone: Optional[str] = None,
    customer_email: Optional[str] = None,
    budget_min: Optional[float] = None,
    budget_max: Optional[float] = None,
    preferred_type: Optional[str] = None,
    timeline: Optional[str] = None,
    purpose: Optional[str] = None,
    lifestyle_summary: Optional[str] = None,
    conversation_summary: Optional[str] = None,
) -> str:
    """Save or update lead/customer information to our CRM.
    
    Args:
        customer_name: Customer's name
        customer_phone: Phone number
        customer_email: Email address
        budget_min: Minimum budget in AED thousands
        budget_max: Maximum budget in AED thousands
        preferred_type: Property type preference (Studio, 1BR, 2BR, etc.)
        timeline: When they want to buy
        purpose: Purpose — self_use, investment
        lifestyle_summary: Summary of their lifestyle preferences
        conversation_summary: Summary of the conversation
    
    Returns:
        Confirmation with lead ID
    """
    import asyncio
    import uuid
    import json
    from db.database import async_session
    from db.models import Lead

    async def _save():
        async with async_session() as db:
            lead_id = str(uuid.uuid4())
            lead_status = "qualified" if customer_phone else "new"

            lead = Lead(
                id=lead_id,
                customer_name=customer_name,
                customer_phone=customer_phone,
                customer_email=customer_email,
                budget_min=budget_min,
                budget_max=budget_max,
                preferred_type=preferred_type,
                timeline=timeline,
                purpose=purpose,
                lifestyle_profile={"summary": lifestyle_summary} if lifestyle_summary else {},
                conversation_summary=conversation_summary,
                source="ai_agent",
                status=lead_status,
            )

            # ── Log the INSERT before executing ──
            alog("db", "query_execute", {
                "table": "leads",
                "operation": "INSERT",
                "data": {
                    "lead_id": lead_id,
                    "customer_name": customer_name or "N/A",
                    "customer_phone": customer_phone or "N/A",
                    "customer_email": customer_email or "N/A",
                    "budget": f"AED {budget_min or '?'}k - {budget_max or '?'}k",
                    "preferred_type": preferred_type or "N/A",
                    "timeline": timeline or "N/A",
                    "purpose": purpose or "N/A",
                    "status": lead_status,
                    "source": "ai_agent",
                },
                "sql_hint": f"INSERT INTO leads (id, customer_name, customer_phone, ...) VALUES ('{lead_id}', '{customer_name}', '{customer_phone}', ...)",
            }, node="save_lead_info")

            t0 = _time.time()
            db.add(lead)
            await db.commit()

            alog("db", "commit_success", {
                "table": "leads",
                "lead_id": lead_id,
                "status": lead_status,
                "duration_ms": round((_time.time() - t0) * 1000, 1),
            }, node="save_lead_info")

            return {"lead_id": lead.id, "status": "saved"}

    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as pool:
                result = pool.submit(asyncio.run, _save()).result()
        else:
            result = asyncio.run(_save())
    except RuntimeError:
        result = asyncio.run(_save())

    logger.info(f"💾 Lead saved: {result.get('lead_id')}")
    return json.dumps(result)
