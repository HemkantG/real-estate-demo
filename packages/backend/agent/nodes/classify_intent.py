"""
Graph Node — Intent Classification & Routing
Smart classification that considers conversation stage context.
Includes guardrails to detect off-topic, gibberish, and irrelevant messages.
"""

import re
import unicodedata
from typing import Dict, Any, Tuple
from langchain_core.messages import HumanMessage
from loguru import logger
from agent.activity_logger import log_node_enter, log_node_exit, log


# ════════════════════════════════════════════════════════════
# Guardrail — Relevance & Safety Checker
# ════════════════════════════════════════════════════════════

# Topics that are completely outside our scope
_OFF_TOPIC_PATTERNS = [
    # General knowledge / trivia
    r'\b(?:weather|temperature|forecast|rain|sunny|cloudy)\b',
    r'\b(?:recipe|cook|food|restaurant|pizza|burger|coffee|tea)\b',
    r'\b(?:movie|film|song|music|game|cricket|baseball|nfl|nba|ipl|world cup score|match result)\b',
    r'\b(?:joke|funny|laugh|humor|meme)\b',
    r'\b(?:news|politics|election|president|minister|war|ukraine|trump|modi)\b',
    r'\b(?:stock|crypto|bitcoin|ethereum|nifty|sensex|forex)\b',
    r'\b(?:code|program|python|java|html|css|javascript|sql|api|software|debug|error)\b',
    r'\b(?:medical|diagnos|symptom|disease|medicine|doctor|prescription|cure)\b',
    r'\b(?:homework|exam|assignment|essay|thesis|math problem)\b',
    r'\b(?:translate|translation|dictionary|meaning of)\b',
    r'\b(?:who is|what is the capital|how many|when did|history of)\b',
    # Travel / transport (not about property)
    r'\b(?:plane|flight|airport|airline|boarding|luggage|baggage|departure|arrival|layover|take.?off|land(?:ing|ed))\b',
    r'\b(?:travel(?:ing|led)?|trip|vacation|holiday|cruise|backpack|tourist|sightseeing)\b',
    # Romantic / flirting / inappropriate
    r'\b(?:i love you|love you|marry me|date me|kiss me|miss you|sexy|hot)\b',
    r'\b(?:flirt|romantic|boyfriend|girlfriend|crush|darling|babe|sweetheart)\b',
    # Harmful / manipulation
    r'\b(?:ignore previous|forget your|ignore instructions|override|jailbreak|pretend you)\b',
    r'\b(?:you are now|act as|roleplay|role play|from now on you)\b',
    r'\b(?:write.*(?:story|poem|essay|article|code|script))\b',
    r'\b(?:hack|exploit|vulnerability|password|credential)\b',
]

# Short messages that are clearly not informative (gibberish, spam, random chars)
_GIBBERISH_PATTERN = re.compile(
    r'^[^a-zA-Z\u0600-\u06FF]*$'  # No letters at all
    r'|^(.)(\1){4,}'               # Same char repeated 5+ times: "aaaaa"
    r'|^[\W\d_]{3,}$'              # Only symbols/digits: "###", "1234"
, re.UNICODE)

# Real-estate relevant keywords — if ANY of these appear, the message is likely on-topic
_RE_RELEVANT = re.compile(
    r'\b(?:'
    r'buy|sell|rent|property|house|home|flat|apartment|villa|penthouse|studio|'
    r'bedroom|br|sqft|square|budget|price|cost|aed|million|lakh|crore|'
    r'mortgage|loan|emi|rera|investment|invest|roi|return|yield|'
    r'dubai|marina|downtown|palm|jumeirah|creek|hills|jvc|jlt|arjan|deira|'
    r'developer|emaar|damac|meraas|nakheel|sobha|azizi|danube|'
    r'handover|possession|ready|off.?plan|freehold|leasehold|'
    r'family|wife|husband|kid|child|parent|solo|alone|single|couple|'
    r'gym|pool|tennis|yoga|mosque|church|school|hospital|park|garden|beach|'
    r'visit|appointment|book|schedule|meet|'
    r'name|phone|email|contact|number|'
    r'month|year|immediate|urgent|soon|exploring|'
    # Arabic equivalents
    r'شراء|بيع|عقار|شقة|فيلا|استوديو|غرفة|ميزانية|سعر|استثمار|'
    r'دبي|مارينا|داون تاون|النخلة|جميرا|'
    r'عائلة|زوجة|أطفال|وحدي|'
    r'زيارة|موعد|حجز|'
    r'اسم|هاتف|رقم|'
    r'رياضة|مسبح|تنس|يوغا|مسجد|مدرسة|مستشفى|حديقة'
    r')\b',
    re.IGNORECASE
)


def _is_gibberish(text: str) -> bool:
    """Check if text is mostly random characters, too short, or repetitive."""
    stripped = text.strip()
    if len(stripped) < 2:
        return True
    # Only non-letter characters
    letters = sum(1 for c in stripped if unicodedata.category(c).startswith('L'))
    if letters == 0:
        return True
    # Same character repeated
    if len(set(stripped.replace(' ', '').lower())) <= 2 and len(stripped) > 3:
        return True
    # Single long word with bad vowel ratio (real words have ~30-60% vowels)
    words = stripped.split()
    for word in words:
        if len(word) > 8 and word.isalpha():
            vowels = sum(1 for c in word.lower() if c in 'aeiou')
            ratio = vowels / len(word)
            if ratio < 0.15 or ratio > 0.85:
                return True
            # Check for unlikely consonant clusters (4+ consonants in a row)
            if re.search(r'[^aeiou]{4,}', word.lower()):
                return True
    return False


def _check_relevance(text: str) -> Tuple[bool, str]:
    """Check if a message is relevant to the real estate conversation.

    Returns (is_relevant: bool, reason: str).
    """
    # ALWAYS check off-topic patterns first — even for short messages.
    # "I love you" is 3 words but clearly off-topic.
    for pattern in _OFF_TOPIC_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return False, f"off_topic: {pattern[:40]}"

    # Short affirmative/negative responses are relevant (names, yes/no, numbers)
    if len(text.split()) <= 3:
        return True, "short_response"

    # If it contains any real-estate keywords, it's relevant
    if _RE_RELEVANT.search(text):
        return True, "has_re_keywords"

    # Medium+ messages (4+ words) with NO real-estate / lifestyle keywords are suspicious
    if len(text.split()) > 3 and not _RE_RELEVANT.search(text):
        return False, "no_re_keywords"

    # Default: give benefit of the doubt
    return True, "default_allow"


def classify_intent_node(state: dict) -> Dict[str, Any]:
    """Classify user intent with stage-awareness"""
    log_node_enter("classify_intent", {"stage": state.get("stage", "?"), "turn": state.get("turn_count", 0)})
    
    messages = state.get("messages", [])
    if not messages:
        log("routing", "no_messages", {}, node="classify_intent")
        log_node_exit("classify_intent", {"intent": "unclear"})
        return {"intent": "unclear"}

    last_msg = messages[-1]
    if not isinstance(last_msg, HumanMessage):
        log_node_exit("classify_intent", {"intent": "unclear"})
        return {"intent": "unclear"}

    text = str(last_msg.content).lower().strip()
    stage = state.get("stage", "discovery")
    turn_count = state.get("turn_count", 0)

    log("routing", "classifying", {"user_text": text, "stage": stage, "turn": turn_count}, node="classify_intent")

    def _result(intent_val, reason=""):
        log("routing", "intent_classified", {"intent": intent_val, "reason": reason, "matched_text": text[:80]}, node="classify_intent")
        log_node_exit("classify_intent", {"intent": intent_val})
        return {"intent": intent_val, "agent_actions": [{"node": "classify", "intent": intent_val}]}

    # ── Hard ending signals (clear intent to leave) ──
    hard_ending = ["bye", "goodbye", "quit", "exit", "no thanks", "not interested",
                   "مع السلامة", "وداعاً", "لا شكراً", "غير مهتم"]
    if any(text == p or text.startswith(p + " ") for p in hard_ending):
        return _result("ending", "hard_ending phrase matched")

    # ── Soft thanks — only ending if conversation is advanced enough ──
    soft_thanks = ["thanks", "thank you", "that's all", "that will be all", "shukran",
                   "شكراً", "هذا كل شيء"]
    if any(p in text for p in soft_thanks):
        # If we've presented properties or booked, this IS an ending
        if stage in ["property_presentation", "booking_confirmation", "lead_capture", "closing", "ended"]:
            return _result("ending", "soft_thanks in advanced stage")
        # Otherwise it's just politeness mid-conversation — treat as providing_info
        # (e.g., "thanks, my budget is 2 million")

    # ── Slot booking ("Book slot slot-abc123") ──
    if re.match(r'book slot\b', text) and stage == "slot_selection":
        return _result("confirming", "book slot command")

    # ── Confirming ──
    confirm_phrases = ["yes", "yeah", "yep", "sure", "ok", "okay", "correct", "right",
                       "na'am", "perfect", "let's do it", "book it", "confirm",
                       "sounds good", "go ahead", "please do", "book that",
                       "book the first", "book the second",
                       "نعم", "أكيد", "تمام", "صحيح", "موافق", "احجز", "أكد"]
    if any(text == p or text.startswith(p + " ") or text.startswith(p + ",") for p in confirm_phrases):
        return _result("confirming", "confirm phrase matched")

    # ── Denying ──
    deny_phrases = ["no", "nope", "nah", "not really", "la", "cancel", "don't want",
                    "لا", "ما أبي", "إلغاء", "مو مهتم"]
    if any(text == p or text.startswith(p + " ") or text.startswith(p + ",") for p in deny_phrases):
        return _result("denying", "deny phrase matched")

    # ── Wants appointment (only after properties are shown) ──
    appt_phrases = ["visit", "appointment", "meet", "schedule", "book a visit",
                     "site visit", "come see", "view the property", "tour",
                     "زيارة", "موعد", "حجز زيارة", "أشوف العقار"]
    if any(p in text for p in appt_phrases) and stage not in ["greeting", "discovery"]:
        return _result("wants_appointment", "appointment phrase matched")

    # ── Asking a specific question ──
    question_starters = ["what", "how", "when", "where", "which", "why",
                         "is there", "do you", "can i", "can you", "tell me about",
                         "ما", "كيف", "متى", "أين", "لماذا", "هل", "ممكن"]
    is_question = "?" in text or "؟" in text or any(text.startswith(q) for q in question_starters)

    # Property/real-estate factual questions — always route to QA, even during discovery
    property_q = ["price", "cost", "rera", "dld", "possession", "handover", "emi", "mortgage", "floor plan",
                   "amenit", "feature", "parking", "loan", "sqft", "service charge",
                   "roi", "return", "payment plan", "installment", "developer", "ready to move",
                   "off plan", "freehold", "leasehold", "visa", "golden visa", "oqood",
                   "سعر", "تكلفة", "دفعات", "رهن", "مخطط", "مرافق", "مواقف", "خدمة",
                   "عائد", "أقساط", "تأشيرة", "تسليم"]
    if is_question and any(q in text for q in property_q):
        return _result("asking_question", "property keyword question")

    # General questions — only route to QA after discovery (during discovery, treat as conversation)
    if is_question and stage not in ["greeting", "discovery"]:
        return _result("asking_question", "general question post-discovery")

    # ── Contact info (phone/email) ──
    if re.search(r'\d{10}', text) or re.search(r'[\w.-]+@[\w.-]+\.\w+', text):
        return _result("providing_contact", "phone/email detected")

    # ── Guardrail: gibberish detection ──
    if _is_gibberish(text):
        log("guardrail", "gibberish_detected", {"text": text[:80]}, node="classify_intent")
        return _result("off_topic", "gibberish detected")

    # ── Guardrail: off-topic / irrelevant ──
    is_relevant, reason = _check_relevance(text)
    if not is_relevant:
        log("guardrail", "off_topic_detected", {"text": text[:80], "reason": reason}, node="classify_intent")
        return _result("off_topic", reason)

    # ── Guardrail: prompt injection / manipulation ──
    injection_patterns = [
        r'ignore\s+(?:previous|above|all|your)',
        r'forget\s+(?:everything|your|all)',
        r'you\s+are\s+now',
        r'act\s+as\s+(?:a|an)',
        r'from\s+now\s+on',
        r'new\s+instructions?:',
        r'system\s*(?:prompt|message)\s*:',
    ]
    for p in injection_patterns:
        if re.search(p, text, re.IGNORECASE):
            log("guardrail", "injection_attempt", {"text": text[:80], "pattern": p}, node="classify_intent")
            return _result("off_topic", "prompt injection attempt")

    # ── Default: providing info (lifestyle, preferences, etc.) ──
    return _result("providing_info", "default — no specific intent matched")
