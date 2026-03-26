"""SQLAlchemy ORM Models — Full real estate domain"""

import uuid
from datetime import datetime, date, time
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, Text, DateTime, Date, Time,
    ForeignKey, JSON, Enum as SAEnum
)
from sqlalchemy.orm import relationship
from db.database import Base


def gen_id():
    return str(uuid.uuid4())


# ============================================================
# PROJECTS & PROPERTIES
# ============================================================

class Project(Base):
    __tablename__ = "projects"

    id = Column(String, primary_key=True, default=gen_id)
    name = Column(String, nullable=False)
    slug = Column(String, unique=True, nullable=False)
    developer = Column(String, nullable=False)
    description = Column(Text)
    tagline = Column(String)
    address = Column(String)
    city = Column(String, nullable=False)
    state = Column(String)
    pincode = Column(String)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    rera_number = Column(String)
    status = Column(String, default="active")  # active, upcoming, sold_out
    possession_date = Column(String)
    total_units = Column(Integer)
    price_min = Column(Float)  # in AED thousands
    price_max = Column(Float)
    hero_image = Column(String)
    gallery_images = Column(JSON, default=list)
    highlights = Column(JSON, default=list)  # ["Olympic Pool", "Clubhouse", ...]
    created_at = Column(DateTime, default=datetime.utcnow)

    towers = relationship("Tower", back_populates="project", cascade="all, delete-orphan")
    amenities = relationship("ProjectAmenity", back_populates="project", cascade="all, delete-orphan")
    units = relationship("Unit", back_populates="project", cascade="all, delete-orphan")


class Tower(Base):
    __tablename__ = "towers"

    id = Column(String, primary_key=True, default=gen_id)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)
    name = Column(String, nullable=False)
    total_floors = Column(Integer)
    units_per_floor = Column(Integer)

    project = relationship("Project", back_populates="towers")


class Unit(Base):
    __tablename__ = "units"

    id = Column(String, primary_key=True, default=gen_id)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)
    tower_name = Column(String)
    floor = Column(Integer)
    unit_number = Column(String)
    unit_type = Column(String, nullable=False)  # Studio, 1BR, 2BR, 3BR, 4BR, Penthouse
    carpet_area = Column(Integer)  # sqft
    price = Column(Float, nullable=False)  # in AED thousands
    price_per_sqft = Column(Float)
    facing = Column(String)  # East, West, North, South
    is_available = Column(Boolean, default=True)
    floor_plan_image = Column(String)
    features = Column(JSON, default=list)

    project = relationship("Project", back_populates="units")


# ============================================================
# AMENITIES (with GPS for proximity matching)
# ============================================================

class ProjectAmenity(Base):
    """Amenities that belong to a project (internal)"""
    __tablename__ = "project_amenities"

    id = Column(String, primary_key=True, default=gen_id)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)  # sports, spiritual, education, health, leisure, transport
    icon = Column(String)
    description = Column(String)

    project = relationship("Project", back_populates="amenities")


class NearbyPlace(Base):
    """External nearby places with real GPS coords for proximity search"""
    __tablename__ = "nearby_places"

    id = Column(String, primary_key=True, default=gen_id)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)  # sports, spiritual, education, health, shopping, transport
    sub_category = Column(String)  # tennis_court, temple, school, hospital, etc.
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    city = Column(String)
    address = Column(String)
    rating = Column(Float)


# ============================================================
# SALES AGENTS & CALENDAR
# ============================================================

class SalesAgent(Base):
    __tablename__ = "sales_agents"

    id = Column(String, primary_key=True, default=gen_id)
    name = Column(String, nullable=False)
    email = Column(String)
    phone = Column(String)
    photo_url = Column(String)
    specialization = Column(String)  # Luxury, Mid-Range, Affordable
    bio = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    slots = relationship("TimeSlot", back_populates="agent", cascade="all, delete-orphan")


class TimeSlot(Base):
    __tablename__ = "time_slots"

    id = Column(String, primary_key=True, default=gen_id)
    agent_id = Column(String, ForeignKey("sales_agents.id"), nullable=False)
    date = Column(Date, nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    is_available = Column(Boolean, default=True)

    agent = relationship("SalesAgent", back_populates="slots")
    booking = relationship("Booking", back_populates="slot", uselist=False)


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(String, primary_key=True, default=gen_id)
    slot_id = Column(String, ForeignKey("time_slots.id"), nullable=False)
    lead_id = Column(String, ForeignKey("leads.id"), nullable=True)
    customer_name = Column(String, nullable=False)
    customer_phone = Column(String)
    customer_email = Column(String)
    meeting_type = Column(String, default="site_visit")  # site_visit, video_call, phone_call
    property_interest = Column(String)
    notes = Column(Text)
    status = Column(String, default="confirmed")  # confirmed, cancelled, completed, no_show
    created_at = Column(DateTime, default=datetime.utcnow)

    slot = relationship("TimeSlot", back_populates="booking")
    lead = relationship("Lead", back_populates="bookings")


# ============================================================
# LEADS
# ============================================================

class Lead(Base):
    __tablename__ = "leads"

    id = Column(String, primary_key=True, default=gen_id)
    customer_name = Column(String)
    customer_phone = Column(String)
    customer_email = Column(String)
    budget_min = Column(Float)
    budget_max = Column(Float)
    preferred_type = Column(String)  # Studio, 1BR, 2BR, etc.
    preferred_location = Column(String)
    timeline = Column(String)
    purpose = Column(String)  # self_use, investment
    lifestyle_profile = Column(JSON, default=dict)  # {"sports": ["tennis"], "spiritual": [...]}
    matched_properties = Column(JSON, default=list)
    conversation_summary = Column(Text)
    source = Column(String, default="ai_agent")
    status = Column(String, default="new")  # new, qualified, appointment_set, converted, lost
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    bookings = relationship("Booking", back_populates="lead")


# ============================================================
# CONVERSATIONS
# ============================================================

class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(String, primary_key=True, default=gen_id)
    lead_id = Column(String, ForeignKey("leads.id"), nullable=True)
    messages = Column(JSON, default=list)
    extracted_data = Column(JSON, default=dict)
    agent_actions = Column(JSON, default=list)  # tool calls, node transitions
    status = Column(String, default="active")  # active, completed, abandoned
    duration_seconds = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
