"""
Graph Node — Guardrail Redirect
Politely redirects the customer back to the conversation when they go off-topic,
send gibberish, or attempt prompt injection.

Messages are varied so the customer never sees the same redirect twice in a row.
"""

import random
from typing import Dict, Any, List
from langchain_core.messages import AIMessage
from loguru import logger
from agent.activity_logger import log_node_enter, log_node_exit, log

# ── Varied redirect pools per conversation stage ──
# Each stage has a list of messages; one is picked at random each time.
# Discovery messages use {question_hint} and {name} placeholders.

_POOL_EN: dict[str, List[str]] = {
    "greeting": [
        "I appreciate the curiosity! 😊 I'm Nadia, your Dubai property specialist — real estate is my world. Let's start with the basics — what's your name?",
        "Ha, interesting! 😄 But I'm all about Dubai property. Let's kick things off properly — may I know your name?",
        "That's a fun one! But my superpower is finding dream homes in Dubai 🏠. First things first — who am I speaking with?",
    ],
    "discovery": [
        "Ha, sounds interesting{name_comma} but my specialty is Dubai real estate — and I'm *really* good at it 😄. So, {question_hint}",
        "I can tell you've got great taste{name_comma} but let's channel that into finding you a stunning property! {question_hint}",
        "Love the energy! 😄 But I'll serve you best by sticking to what I know — Dubai's finest properties. So tell me, {question_hint}",
        "Haha, noted! 😊 But back to business — I've got some incredible options waiting. Just need a bit more from you: {question_hint}",
        "That's fun{name_comma} but my brain is wired for property! 🏠 Let me get back to finding you the perfect home — {question_hint}",
    ],
    "lifestyle_analysis": [
        "Interesting thought! But let me stay focused on finding you the perfect property. I'm crunching the numbers on your lifestyle match right now... 🏠",
        "Haha, hang tight! I'm deep into matching your lifestyle with the best developments in Dubai right now — this is the exciting part! ✨",
    ],
    "property_presentation": [
        "I'd love to chat about that, but I'm all about Dubai real estate! 😊 What do you think about the properties I showed you? Any of them catch your eye?",
        "Ha, good one! But let's not lose momentum — which of these properties spoke to you? I want to make sure we pick a winner 🏆",
    ],
    "slot_selection": [
        "Love the detour, but let's lock in your viewing first! 😄 Which time slot works best for you?",
        "Ha! Let's save that for after your site visit 😊. Which slot catches your eye?",
    ],
    "lead_capture": [
        "Ha, that's a bit outside my expertise! I'm all about properties 🏠. Could you share your contact details so our team can reach out?",
        "Haha, interesting! But let me stay on track — just need your contact info and we're all set 📱",
    ],
}

_POOL_AR: dict[str, List[str]] = {
    "greeting": [
        "أقدر فضولك! 😊 أنا نادية، متخصصة بالعقارات في دبي — العقارات هي عالمي. خلينا نبدأ — شو اسمك؟",
        "ههه حلو! 😄 بس تخصصي عقارات دبي. خلينا نبدأ صح — شو اسمك الكريم؟",
    ],
    "discovery": [
        "ههه يبدو ممتع{name_comma} بس تخصصي عقارات دبي — وأنا *فعلاً* بارعة فيها 😄. فـ {question_hint}",
        "حلو الكلام! 😊 بس خلينا نرجع للعقارات — عندي خيارات خرافية. بس أحتاج أعرف: {question_hint}",
        "أحب الحماس! 😄 بس خلني أركز على اللي أعرفه — أفخم عقارات دبي. قولي، {question_hint}",
    ],
    "lifestyle_analysis": [
        "فكرة حلوة! بس خليني أركز على إيجاد العقار المثالي لك. أنا أشتغل على مطابقة نمط حياتك الحين... 🏠",
    ],
    "property_presentation": [
        "أحب أسولف عن هالموضوع، بس تخصصي عقارات دبي! 😊 شو رأيك في العقارات اللي عرضتها؟ أي واحد عجبك؟",
    ],
    "slot_selection": [
        "أنا بنت العقارات من الأول للآخر! 😄 خلينا نحجزلك الزيارة — أي وقت يناسبك؟",
    ],
    "lead_capture": [
        "هذا شوي برا تخصصي! أنا كلي عقارات 🏠. ممكن تعطيني بيانات التواصل حتى يتواصل معك فريقنا؟",
    ],
}

# Gibberish / incomprehensible messages — also varied
_GIBBERISH_POOL_EN = [
    "Hmm, I didn't quite catch that! 😅 I'm Nadia, your property consultant. Could you rephrase that? I'm here to help you find the perfect home in Dubai 🏠",
    "Oops, that went over my head! 😄 Try again — I'm all ears when it comes to Dubai property.",
    "I think something got lost in translation! 😅 No worries — just tell me what you're looking for in your new home.",
]
_GIBBERISH_POOL_AR = [
    "هممم، ما فهمت هالرسالة! 😅 أنا نادية، مستشارتك العقارية. ممكن تعيد صياغتها؟ أنا هنا أساعدك تلاقي بيت الأحلام في دبي 🏠",
    "أووبس، ما لقطتها! 😄 جرب مرة ثانية — أنا كلي آذان صاغية لما يخص عقارات دبي.",
]

# Track last used index per stage to avoid consecutive repeats
_last_used: dict[str, int] = {}


def _pick_varied(key: str, options: List[str]) -> str:
    """Pick a message from the pool, avoiding the one used last time for this key."""
    if not options:
        return "Let's get back to finding you the perfect property! 🏠"
    if len(options) == 1:
        return options[0]
    last_idx = _last_used.get(key, -1)
    choices = [i for i in range(len(options)) if i != last_idx]
    idx = random.choice(choices)
    _last_used[key] = idx
    return options[idx]


def guardrail_redirect_node(state: dict) -> Dict[str, Any]:
    """Generate a polite off-topic redirect that brings the customer back on track."""
    log_node_enter("guardrail_redirect", {
        "stage": state.get("stage"),
        "intent": state.get("intent"),
    })

    language = state.get("language", "en")
    stage = state.get("stage", "discovery")
    pool = _POOL_AR if language == "ar" else _POOL_EN
    name = state.get("customer_name", "")

    # Was it gibberish or off-topic?
    intent = state.get("intent", "off_topic")

    # Pick the right redirect message
    if intent == "off_topic":
        # Get the pool for the current stage (fallback to discovery)
        options = pool.get(stage, pool.get("discovery", []))
        msg = _pick_varied(stage, options)

        # Fill placeholders
        name_comma = f", {name}," if name else ""
        question_hint = _get_current_question_hint(state, language)
        msg = msg.replace("{name_comma}", name_comma)
        msg = msg.replace("{question_hint}", question_hint)
    else:
        gibberish_pool = _GIBBERISH_POOL_AR if language == "ar" else _GIBBERISH_POOL_EN
        msg = _pick_varied("gibberish", gibberish_pool)

    logger.info(f"🛡️ Guardrail redirect — stage: {stage}, language: {language}")
    log("guardrail", "redirect_sent", {
        "stage": stage,
        "message": msg[:80],
    }, node="guardrail_redirect")
    log_node_exit("guardrail_redirect", {"stage": stage})

    return {
        "messages": [AIMessage(content=msg)],
        "agent_actions": [{"node": "guardrail_redirect", "stage": stage, "reason": "off_topic"}],
    }


def _get_current_question_hint(state: dict, language: str) -> str:
    """Get a short hint about what question is currently being asked.

    Priority: if customer_name is missing → ask for name first.
    Otherwise, use _last_asked_key to determine the pending question.
    """
    last_key = state.get("_last_asked_key", "")

    # If we still don't have the customer's name, that's always the priority
    if not state.get("customer_name"):
        if language == "ar":
            return "شو اسمك؟"
        return "what's your name?"

    hints_en = {
        "name":      "what's your name?",
        "family":    "who's going to be living with you?",
        "purpose":   "are you looking to live in it or as an investment?",
        "budget":    "what's your budget range?",
        "type":      "what size property are you thinking?",
        "location":  "do you have a dream area in Dubai?",
        "lifestyle": "what do your weekends look like?",
        "timeline":  "when are you looking to move in?",
    }
    hints_ar = {
        "name":      "شو اسمك؟",
        "family":    "مين راح يسكن معك؟",
        "purpose":   "تبحث عن سكن أو استثمار؟",
        "budget":    "كم ميزانيتك التقريبية؟",
        "type":      "شو حجم العقار اللي تبحث عنه؟",
        "location":  "عندك منطقة مفضلة في دبي؟",
        "lifestyle": "كيف تقضي عطلة نهاية الأسبوع؟",
        "timeline":  "متى تبغى تنتقل؟",
    }

    hints = hints_ar if language == "ar" else hints_en
    return hints.get(last_key, hints.get("family", "what's your name?"))
