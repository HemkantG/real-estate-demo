"""
Graph Node — Greeting (bilingual EN/AR)
"""

from typing import Dict, Any
from langchain_core.messages import AIMessage
from loguru import logger
from agent.activity_logger import log_node_enter, log_node_exit, log


GREETING_EN = (
    "Hey there! 👋 Welcome to LuxeEstates Dubai — I'm Nadia, your personal property concierge. "
    "I don't just search listings — I match you with a home that fits *your* lifestyle. "
    "Think of me as your insider in Dubai's best developments. "
    "Let's get started — what's your name?"
)

GREETING_AR = (
    "أهلاً وسهلاً! 👋 حياك الله في لوكس إستيتس دبي — أنا نادية، مستشارتك العقارية الشخصية. "
    "ما أبحث لك بس عن شقة — أبحث لك عن بيت يناسب حياتك بالضبط. "
    "اعتبرني صديقتك اللي تعرف أفضل المشاريع في دبي. "
    "خلنا نبدأ — شو اسمك؟"
)


def greet_node(state: dict) -> Dict[str, Any]:
    """Generate the initial greeting — includes Q1 (name) to kick off discovery."""
    logger.info("👋 Greeting node")
    log_node_enter("greet")

    language = state.get("language", "en")
    greeting = GREETING_AR if language == "ar" else GREETING_EN
    
    log("node", "greeting_generated", {"greeting": greeting, "language": language}, node="greet")
    log("state", "stage_change", {"from": "greeting", "to": "discovery"}, node="greet")
    log_node_exit("greet")
    
    return {
        "messages": [AIMessage(content=greeting)],
        "stage": "discovery",
        "turn_count": 0,
        "_last_asked_key": "name",
        "agent_actions": [{"node": "greet", "action": "greeting_sent", "language": language}],
    }
