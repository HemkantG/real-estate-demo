"""
LangGraph Agent State Definition
The complete state machine for the conversational real estate AI agent
"""

from typing import TypedDict, Optional, List, Dict, Any, Sequence, Annotated
from langchain_core.messages import BaseMessage
import operator
from enum import Enum


class ConversationStage(str, Enum):
    """Conversation flow stages"""
    LANGUAGE_SELECT = "language_select"
    GREETING = "greeting"
    DISCOVERY = "discovery"                # Open-ended: understand what customer wants
    LIFESTYLE_ANALYSIS = "lifestyle_analysis"  # Parse lifestyle → amenity needs
    PROPERTY_MATCHING = "property_matching"    # Search inventory + proximity
    PROPERTY_PRESENTATION = "property_presentation"  # Show matched properties
    QA = "qa"                              # Answer questions about properties/projects
    APPOINTMENT_OFFER = "appointment_offer"  # Suggest booking a visit
    SLOT_SELECTION = "slot_selection"        # Show available slots
    BOOKING_CONFIRMATION = "booking_confirmation"  # Confirm the booking
    LEAD_CAPTURE = "lead_capture"           # Collect contact details
    CLOSING = "closing"
    ENDED = "ended"


class IntentType(str, Enum):
    """Classified user intents"""
    GREETING = "greeting"
    PROVIDING_INFO = "providing_info"
    ASKING_QUESTION = "asking_question"
    INTERESTED = "interested"
    NOT_INTERESTED = "not_interested"
    WANTS_APPOINTMENT = "wants_appointment"
    CONFIRMING = "confirming"
    DENYING = "denying"
    REQUESTING_CHANGE = "requesting_change"
    PROVIDING_CONTACT = "providing_contact"
    ENDING = "ending"
    UNCLEAR = "unclear"


class LifestyleProfile(TypedDict, total=False):
    """Extracted lifestyle preferences"""
    sports: List[str]        # ["tennis", "swimming", "cricket"]
    spiritual: List[str]     # ["temple", "meditation", "yoga"]
    education: List[str]     # ["school", "coaching", "college"]
    health: List[str]        # ["hospital", "gym"]
    shopping: List[str]      # ["mall", "market"]
    transport: List[str]     # ["metro", "airport"]
    nature: List[str]        # ["park", "garden", "lake"]
    family_members: List[str]  # ["wife", "son (school-age)", "elderly parents"]
    hobbies: List[str]       # Raw hobby list
    work_location: Optional[str]


class PropertyMatch(TypedDict, total=False):
    """A matched property with scoring"""
    project_id: str
    project_name: str
    match_score: float  # 0-100
    matching_reasons: List[str]  # ["Tennis court 0.8km away", "Temple 1.2km"]
    recommended_unit_type: str
    price_range: str
    nearby_amenities: List[Dict[str, Any]]


class AgentState(TypedDict, total=False):
    """Complete state for the real estate AI agent"""
    # Session
    session_id: str
    language: Optional[str]  # "en" or "ar" — set during language selection
    
    # Messages (LangChain message history — append-only)
    messages: Annotated[Sequence[BaseMessage], operator.add]
    
    # Conversation control
    stage: ConversationStage
    intent: Optional[IntentType]
    turn_count: int
    
    # Customer discovery
    customer_name: Optional[str]
    budget_min: Optional[float]
    budget_max: Optional[float]
    preferred_type: Optional[str]  # Studio, 1BR, 2BR, etc.
    preferred_location: Optional[str]
    timeline: Optional[str]
    purpose: Optional[str]  # self_use, investment
    
    # Lifestyle intelligence
    lifestyle_profile: LifestyleProfile
    lifestyle_raw_text: str  # Raw text about their lifestyle
    amenity_needs: List[Dict[str, Any]]  # [{category, sub_category, priority}]
    semantic_query: Optional[str]  # Natural-language query for ChromaDB semantic matching
    
    # Discovery tracking — what info has been collected so far
    collected_info: Dict[str, Any]  # {"budget": True, "family": True, ...}
    
    # Property matching
    matched_properties: List[PropertyMatch]
    selected_property_id: Optional[str]
    
    # Appointment
    available_slots: List[Dict[str, Any]]
    selected_slot_id: Optional[str]
    booking_id: Optional[str]
    preferred_meeting_type: Optional[str]
    
    # Lead capture
    customer_phone: Optional[str]
    customer_email: Optional[str]
    lead_id: Optional[str]
    
    # RAG context
    rag_context: Optional[str]
    
    # Agent actions log (for live workflow panel)
    agent_actions: List[Dict[str, Any]]
    
    # Error handling
    error: Optional[str]


def create_initial_state(session_id: str) -> AgentState:
    """Create fresh state for a new conversation"""
    return AgentState(
        session_id=session_id,
        language=None,
        messages=[],
        stage=ConversationStage.LANGUAGE_SELECT,
        intent=None,
        turn_count=0,
        customer_name=None,
        budget_min=None,
        budget_max=None,
        preferred_type=None,
        preferred_location=None,
        timeline=None,
        purpose=None,
        lifestyle_profile={},
        lifestyle_raw_text="",
        amenity_needs=[],
        semantic_query=None,
        collected_info={"budget": False, "property_type": False, "location": False, "family": False, "lifestyle": False, "purpose": False, "timeline": False},
        matched_properties=[],
        selected_property_id=None,
        available_slots=[],
        selected_slot_id=None,
        booking_id=None,
        preferred_meeting_type=None,
        customer_phone=None,
        customer_email=None,
        lead_id=None,
        rag_context=None,
        agent_actions=[],
        error=None,
    )
