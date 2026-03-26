"""Pydantic response/request models for API serialization"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import date, time, datetime


# ============ Properties ============

class UnitResponse(BaseModel):
    id: str
    tower_name: Optional[str] = None
    floor: Optional[int] = None
    unit_number: Optional[str] = None
    unit_type: str
    carpet_area: Optional[int] = None
    price: float
    price_per_sqft: Optional[float] = None
    facing: Optional[str] = None
    is_available: bool = True
    features: List[str] = []

    class Config:
        from_attributes = True


class AmenityResponse(BaseModel):
    name: str
    category: str
    icon: Optional[str] = None

    class Config:
        from_attributes = True


class ProjectResponse(BaseModel):
    id: str
    name: str
    slug: str
    developer: str
    description: Optional[str] = None
    tagline: Optional[str] = None
    address: Optional[str] = None
    city: str
    latitude: float
    longitude: float
    rera_number: Optional[str] = None
    status: str = "active"
    possession_date: Optional[str] = None
    total_units: Optional[int] = None
    price_min: Optional[float] = None
    price_max: Optional[float] = None
    hero_image: Optional[str] = None
    gallery_images: List[str] = []
    highlights: List[str] = []
    amenities: List[AmenityResponse] = []
    available_units: Optional[int] = None

    class Config:
        from_attributes = True


class ProjectDetailResponse(ProjectResponse):
    units: List[UnitResponse] = []
    unit_type_summary: Dict[str, Any] = {}


class PropertyMatchResult(BaseModel):
    """Result from lifestyle-aware property matching"""
    project: ProjectResponse
    match_score: float = Field(description="0-100 lifestyle match percentage")
    matching_amenities: List[Dict[str, Any]] = []
    nearby_matches: List[Dict[str, Any]] = []  # [{name, category, distance_km}]
    recommended_units: List[UnitResponse] = []


# ============ Nearby Places ============

class NearbyPlaceResponse(BaseModel):
    id: str
    name: str
    category: str
    sub_category: Optional[str] = None
    latitude: float
    longitude: float
    distance_km: Optional[float] = None
    rating: Optional[float] = None

    class Config:
        from_attributes = True


# ============ Appointments ============

class SalesAgentResponse(BaseModel):
    id: str
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    photo_url: Optional[str] = None
    specialization: Optional[str] = None
    bio: Optional[str] = None

    class Config:
        from_attributes = True


class TimeSlotResponse(BaseModel):
    id: str
    agent_id: str
    agent_name: Optional[str] = None
    date: date
    start_time: time
    end_time: time
    is_available: bool = True

    class Config:
        from_attributes = True


class BookingRequest(BaseModel):
    slot_id: str
    customer_name: str
    customer_phone: Optional[str] = None
    customer_email: Optional[str] = None
    meeting_type: str = "site_visit"
    property_interest: Optional[str] = None
    notes: Optional[str] = None
    lead_id: Optional[str] = None


class BookingResponse(BaseModel):
    id: str
    slot_id: str
    customer_name: str
    meeting_type: str
    status: str
    agent_name: Optional[str] = None
    date: Optional[date] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    property_interest: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ============ Leads ============

class LeadCreate(BaseModel):
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    customer_email: Optional[str] = None
    budget_min: Optional[float] = None
    budget_max: Optional[float] = None
    preferred_type: Optional[str] = None
    preferred_location: Optional[str] = None
    timeline: Optional[str] = None
    purpose: Optional[str] = None
    lifestyle_profile: Dict[str, Any] = {}
    matched_properties: List[str] = []
    conversation_summary: Optional[str] = None
    source: str = "ai_agent"
    status: str = "new"


class LeadResponse(BaseModel):
    id: str
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    customer_email: Optional[str] = None
    budget_min: Optional[float] = None
    budget_max: Optional[float] = None
    preferred_type: Optional[str] = None
    preferred_location: Optional[str] = None
    timeline: Optional[str] = None
    purpose: Optional[str] = None
    lifestyle_profile: Dict[str, Any] = {}
    matched_properties: List[str] = []
    status: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ============ Dashboard ============

class DashboardStats(BaseModel):
    total_leads: int = 0
    new_leads: int = 0
    qualified_leads: int = 0
    total_bookings: int = 0
    total_conversations: int = 0
    appointments_today: int = 0
    appointments_week: int = 0
    total_properties: int = 0
    available_units: int = 0
    conversion_rate: float = 0.0


# ============ Conversation ============

class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    timestamp: Optional[str] = None
    metadata: Dict[str, Any] = {}  # tool calls, property cards, etc.


class ConversationEvent(BaseModel):
    """WebSocket event sent to frontend"""
    type: str  # "message", "typing", "properties", "appointment_slots", "lifestyle_insight", "agent_action", "error"
    data: Any
