"""
Graph Node — Discovery (fixed-sequence info gathering, bilingual EN/AR)

This is the core information gathering node. It:
1. Extracts structured info from every user message (budget, family, lifestyle, etc.)
2. Tracks what info has been collected vs what's still missing
3. Asks the next curated question from a fixed sequence (no LLM call)
4. Transitions to lifestyle analysis once all questions are answered
"""

import re
from typing import Dict, Any, Optional, List, Tuple
from langchain_core.messages import HumanMessage, AIMessage
from loguru import logger
from agent.activity_logger import log_node_enter, log_node_exit, log


# ── Info Extraction (runs EVERY turn) ────────────────────

def _extract_budget(text: str) -> Tuple[Optional[float], Optional[float]]:
    """Extract budget range from user text. Normalises everything to AED thousands.
    DB stores prices in thousands: 1200 = AED 1,200,000 = AED 1.2M.
    
    Key insight: In Dubai property context, no property costs under AED 100K.
    If someone says '1 to 1.5 AED', they mean 1–1.5 million AED — not literal AED.
    Supports Arabic numerals (٠-٩) and Arabic keywords (مليون، درهم).
    """
    # Normalize Arabic-Indic numerals (٠١٢٣٤٥٦٧٨٩) to ASCII (0123456789)
    ar_digits = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
    text = text.translate(ar_digits).lower()
    budget_min, budget_max = None, None
    values: list[float] = []  # all values in AED thousands

    # ── Range with AED at the end (check FIRST) ──
    # "1 to 1.5 AED", "1-2 AED", "between 1 to 1.5 AED"
    aed_range = re.findall(
        r'(\d+(?:\.\d+)?)\s*(?:to|[-–])\s*(\d+(?:\.\d+)?)\s*(?:aed|dirham|dirhams)\b',
        text
    )
    if aed_range:
        v1, v2 = float(aed_range[0][0]), float(aed_range[0][1])
        if v1 < 100 and v2 < 100:
            # Small numbers + AED = millions (nobody buys property for AED 1.5)
            values = [v1 * 1000, v2 * 1000]
        elif v1 >= 10000:
            values = [v1 / 1000, v2 / 1000]  # raw AED amounts
        else:
            values = [v1, v2]  # already in thousands range

    # ── AED explicit formats (single values) ──
    if not values:
        # "AED 2,000,000" or "AED 1.5M" or "200000AED" or "1,500,000 AED"
        aed_before = re.findall(r'aed\s*([\d,]+(?:\.\d+)?)', text)
        aed_after = re.findall(r'([\d,]+(?:\.\d+)?)\s*(?:aed|dirham|dirhams)\b', text)
        aed_full = aed_before + aed_after
        seen_raw = set()
        for a in aed_full:
            raw = a.replace(',', '')
            if raw in seen_raw:
                continue
            seen_raw.add(raw)
            num = float(raw)
            if num >= 10000:  # raw AED like 2,000,000 or 200,000
                values.append(num / 1000)
            elif num < 100:  # small number + AED = millions
                values.append(num * 1000)
            else:
                values.append(num)  # hundreds — treat as thousands (AED 500K etc.)

    # ── Million range: "1 to 2 million", "1-2 million AED", "1.5 to 3 million" ──
    if not values:
        million_range = re.findall(
            r'(\d+(?:\.\d+)?)\s*(?:to|[-–])\s*(\d+(?:\.\d+)?)\s*(?:million|m)\b',
            text
        )
        if million_range:
            v1, v2 = float(million_range[0][0]), float(million_range[0][1])
            values = [v1 * 1000, v2 * 1000]

    # "2 million AED", "1.5 million dirhams"
    if not values:
        million_aed = re.findall(r'(\d+(?:\.\d+)?)\s*(?:million|m)\b\s*(?:aed|dirham|dirhams)?', text)
        values += [float(v) * 1000 for v in million_aed]

    # "1 million", "2.5 million" (no currency — assume AED in Dubai context)
    if not values:
        million_match = re.findall(r'(\d+(?:\.\d+)?)\s*(?:million|m\b)', text)
        values += [float(v) * 1000 for v in million_match]

    # "500k", "800K", "500 thousand"
    if not values:
        k_match = re.findall(r'(\d+(?:\.\d+)?)\s*(?:k\b|thousand)', text)
        values += [float(v) for v in k_match]

    # ── Dollar formats — convert USD→AED (1 USD ≈ 3.67 AED) ──
    if not values:
        dollar_match = re.findall(r'\$\s*([\d,]+(?:\.\d+)?)', text)
        for d in dollar_match:
            num = float(d.replace(',', ''))
            aed = num * 3.67
            values.append(aed / 1000)

    # ── Arabic: مليون (million), درهم (dirham), ألف (thousand) ──
    if not values:
        # "مليون" = million, "٢ مليون", "1.5 مليون درهم"
        ar_million_range = re.findall(r'(\d+(?:\.\d+)?)\s*(?:الى|إلى|ل|[-–])\s*(\d+(?:\.\d+)?)\s*(?:مليون|ملايين)', text)
        if ar_million_range:
            v1, v2 = float(ar_million_range[0][0]), float(ar_million_range[0][1])
            values = [v1 * 1000, v2 * 1000]
    if not values:
        ar_million_single = re.findall(r'(\d+(?:\.\d+)?)\s*(?:مليون|ملايين)\s*(?:درهم)?', text)
        values += [float(v) * 1000 for v in ar_million_single]
    if not values:
        # "٥٠٠ ألف" = 500 thousand
        ar_thousand = re.findall(r'(\d+(?:\.\d+)?)\s*(?:ألف|الف)', text)
        values += [float(v) for v in ar_thousand]
    if not values:
        # "درهم" with a number: "2000000 درهم"
        ar_dirham = re.findall(r'(\d[\d,]*(?:\.\d+)?)\s*(?:درهم)', text)
        for d in ar_dirham:
            num = float(d.replace(',', ''))
            if num >= 10000:
                values.append(num / 1000)
            elif num < 100:
                values.append(num * 1000)
            else:
                values.append(num)

    # ── Range pattern: "budget is 1-2 million", "1.5 to 3" ──
    if not values:
        budget_pattern = re.findall(r'(?:budget|range|between)?[^\d]*(\d+(?:\.\d+)?)[^\d]*(?:to|[-–])[^\d]*(\d+(?:\.\d+)?)', text)
        if budget_pattern:
            v1, v2 = float(budget_pattern[0][0]), float(budget_pattern[0][1])
            if v1 < 20 and v2 < 50:
                values = [v1 * 1000, v2 * 1000]
            else:
                values = [v1, v2]

    # ── Fallback: bare numbers ──
    if not values:
        bare = re.findall(r'(\d+(?:\.\d+)?)', text)
        for b in bare:
            num = float(b)
            if num >= 100:
                if num >= 100000:
                    values.append(num / 1000)
                else:
                    values.append(num)

    # ── Sanity floor: no Dubai property costs under AED 100K ──
    # If all parsed values are under 50 (= AED 50K), user meant millions
    if values and all(v < 50 for v in values):
        values = [v * 1000 for v in values]

    if values:
        values.sort()
        budget_min = values[0]
        budget_max = values[-1] if len(values) > 1 else values[0] * 1.5

    return budget_min, budget_max


def _extract_property_type(text: str) -> Optional[str]:
    """Extract property type preference (Dubai uses BR — bedroom). Supports Arabic.

    Handles Gulf Arabic variations:
    - ة/ه (ta marbuta vs ha) interchange: غرفة ↔ غرفه
    - Common property terms: شقة (apartment), فيلا (villa)
    - Size words: أكبر (bigger), كبير (big)
    """
    text = text.lower()
    # Normalize Arabic-Indic numerals
    ar_digits = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
    text = text.translate(ar_digits)

    # Normalize ة → ه for consistent matching (Gulf Arabic speakers often write ه)
    # Keep original for fallback; search against normalized copy
    text_norm = text.replace('ة', 'ه')

    # Studio / Penthouse — check first (language-independent)
    if "studio" in text or "استوديو" in text or "ستوديو" in text:
        return "Studio"
    if "penthouse" in text or "بنتهاوس" in text or "بنت هاوس" in text:
        return "Penthouse"

    # Arabic property-type words (no bedroom count needed)
    # فيلا (villa) → map to 4BR (typical in Dubai)
    if "فيلا" in text or "فله" in text or "villa" in text:
        return "4BR"
    # تاون هاوس (townhouse) → map to 3BR
    if "تاون هاوس" in text or "تاونهاوس" in text or "townhouse" in text:
        return "3BR"
    # دوبلكس (duplex) → 3BR
    if "دوبلكس" in text or "duplex" in text:
        return "3BR"

    # English: "2BR", "3 BR", "2 bedroom", "3-bedroom"
    br_match = re.search(r'([1-5])\s*(?:br|bed(?:room)?s?)\b', text)
    if br_match:
        return f"{br_match.group(1)}BR"
    # Also accept BHK (international buyers may use it)
    bhk_match = re.search(r'([1-5])\s*bhk', text)
    if bhk_match:
        return f"{bhk_match.group(1)}BR"

    # Arabic number words → digit mapping (includes ه variants of ة endings)
    ar_num_words = {
        'واحد': '1', 'واحدة': '1', 'واحده': '1', 'وحدة': '1', 'وحده': '1',
        'اثنين': '2', 'اثنتين': '2', 'ثنتين': '2',
        'ثلاث': '3', 'ثلاثة': '3', 'ثلاثه': '3',
        'أربع': '4', 'اربع': '4', 'أربعة': '4', 'اربعة': '4', 'اربعه': '4', 'أربعه': '4',
        'خمس': '5', 'خمسة': '5', 'خمسه': '5',
    }

    # Arabic dual form: غرفتين (two rooms) — very common answer
    if re.search(r'غرفتين\s*(?:نوم)?', text):
        return "2BR"

    # Arabic: digit + غرف/غرفة/غرفه  e.g. "٣ غرف نوم", "2 غرفة نوم", "3 غرفه"
    ar_br = re.search(r'([1-5])\s*(?:غرف|غرفه|غرفة)\s*(?:نوم)?', text)
    if ar_br:
        return f"{ar_br.group(1)}BR"

    # Arabic: word-number + غرف/غرفة/غرفه  e.g. "ثلاث غرف نوم", "أربع غرف"
    ar_word_pattern = '|'.join(ar_num_words.keys())
    ar_word_br = re.search(rf'({ar_word_pattern})\s*(?:غرف|غرفه|غرفة)\s*(?:نوم)?', text)
    if ar_word_br:
        return f"{ar_num_words[ar_word_br.group(1)]}BR"

    # Arabic: غرفة/غرفه نوم واحدة/واحده / غرفة/غرفه واحدة/واحده (one bedroom)
    if re.search(r'(?:غرفه|غرفة)\s*(?:نوم\s*)?(?:واحده|واحدة)', text):
        return "1BR"

    # Arabic: bare "غرفة نوم" / "غرفه نوم" without a number → 1BR
    if re.search(r'(?:غرفه|غرفة)\s*نوم', text):
        return "1BR"

    # Arabic: bare "غرفة"/"غرفه" alone (in context of the question, means 1 bedroom)
    # Exclude only standalone غرف (plural without ة/ه suffix) to avoid false matches
    if re.search(r'(?:غرفه|غرفة)', text) and not re.search(r'غرف(?![ةه])', text):
        return "1BR"

    # Arabic: شقة/شقه (apartment) — if combined with a number, use it; else 1BR default
    if re.search(r'(?:شقه|شقة)', text):
        # Check if there's a number in the same text
        apt_br = re.search(r'([1-5])\s*(?:غرف|غرفه|غرفة|نوم)', text)
        if apt_br:
            return f"{apt_br.group(1)}BR"
        if re.search(r'غرفتين', text):
            return "2BR"
        # Check for bare number
        apt_num = re.search(r'([1-5])', text)
        if apt_num and len(text.strip()) <= 20:
            return f"{apt_num.group(1)}BR"
        return "1BR"  # Default apartment → 1BR

    # Arabic: أكبر (bigger) — the question offers this option → 3BR
    if "أكبر" in text or "اكبر" in text:
        return "3BR"

    # Arabic: كبير/كبيره (big/large) → 3BR
    if re.search(r'(?:كبير|كبيره)', text):
        return "3BR"

    # Arabic: صغير/صغيره (small) → Studio
    if re.search(r'(?:صغير|صغيره)', text):
        return "Studio"

    # Arabic: bare word numbers alone as response: "ثلاثة", "اثنين"
    for word, digit in ar_num_words.items():
        if word in text:
            return f"{digit}BR"

    # Bare digit as the primary content (e.g. user just says "2" or "3")
    bare_digit = re.search(r'\b([1-5])\b', text)
    if bare_digit:
        # Only match if the message is short (likely a direct answer to the type question)
        if len(text.strip()) <= 10:
            return f"{bare_digit.group(1)}BR"

    return None


def _extract_location(text: str) -> Optional[str]:
    """Extract location preference — Dubai areas (EN + AR)"""
    text = text.lower()
    locations = {
        "marina": "Dubai Marina", "dubai marina": "Dubai Marina",
        "مرسى دبي": "Dubai Marina", "مارينا": "Dubai Marina",
        "palm": "Palm Jumeirah", "palm jumeirah": "Palm Jumeirah",
        "نخلة جميرا": "Palm Jumeirah", "النخلة": "Palm Jumeirah",
        "downtown": "Downtown Dubai", "burj khalifa": "Downtown Dubai",
        "وسط دبي": "Downtown Dubai", "وسط المدينة": "Downtown Dubai", "داون تاون": "Downtown Dubai",
        "jbr": "JBR", "jumeirah beach": "JBR",
        "شاطئ جميرا": "JBR", "جي بي آر": "JBR",
        "business bay": "Business Bay", "الخليج التجاري": "Business Bay",
        "creek": "Dubai Creek", "خور دبي": "Dubai Creek",
        "jlt": "JLT", "jumeirah lake": "JLT",
        "أبراج بحيرات جميرا": "JLT",
        "al barsha": "Al Barsha", "barsha": "Al Barsha", "البرشاء": "Al Barsha",
        "arabian ranches": "Arabian Ranches", "المرابع العربية": "Arabian Ranches",
        "dubai hills": "Dubai Hills", "hills estate": "Dubai Hills",
        "دبي هيلز": "Dubai Hills",
        "emaar beachfront": "Emaar Beachfront",
        "الفرجان": "Al Furjan", "furjan": "Al Furjan",
        "مركز دبي المالي": "DIFC", "difc": "DIFC",
        "قرية جميرا الدائرية": "JVC", "jvc": "JVC",
        "بلو ووترز": "Bluewaters", "bluewaters": "Bluewaters",
    }
    for key, val in locations.items():
        if key in text:
            return val
    return None


def _extract_family(text: str) -> List[str]:
    """Extract family members mentioned (EN + AR).
    Also detects 'solo/alone/just me' — returns ["solo"] so we know the household.
    """
    text = text.lower()
    members = []
    family_patterns = [
        (r'\b(?:wife|spouse|partner)\b', "wife/partner"),
        (r'(?:زوجة|زوجتي|شريكة)', "wife/partner"),
        (r'\b(?:husband)\b', "husband"),
        (r'(?:زوج|زوجي)', "husband"),
        (r'\b(?:son|boy)\b', "son"),
        (r'(?:ابن|ولد)', "son"),
        (r'\b(?:daughter|girl)\b', "daughter"),
        (r'(?:ابنة|بنت)', "daughter"),
        (r'\b(?:kid|child|children|kids|baby|toddler|infant|little one)\b', "children"),
        (r'(?:أطفال|طفل|أولاد|رضيع)', "children"),
        (r'\b(?:parent|parents|mother|father|mom|dad)\b', "parents"),
        (r'(?:والدي|والدتي|أم|أب|والدين)', "parents"),
        (r'\b(?:elderly|senior|old parent|grandparent)\b', "elderly parents"),
        (r'(?:كبار السن|جد|جدة)', "elderly parents"),
        # General "family" — user hasn't named specifics yet but confirmed family
        (r'\b(?:family|immediate family|my family|with family)\b', "family"),
        (r'(?:عائلة|عائلتي|أسرة|أسرتي)', "family"),
    ]
    for pattern, label in family_patterns:
        if re.search(pattern, text):
            if label not in members:
                members.append(label)
    # Solo / living alone detection (EN + AR)
    if not members and re.search(r'\b(?:just me|only me|alone|single|myself|bachelor|no family|by myself|on my own|solo|just myself)\b', text):
        members.append("solo")
    if not members and re.search(r'(?:وحدي|أعزب|بمفردي|لوحدي)', text):
        members.append("solo")
    return members


def _extract_lifestyle(text: str) -> Dict[str, List[str]]:
    """Extract lifestyle signals from text (EN + AR)"""
    text = text.lower()
    signals = {"sports": [], "spiritual": [], "hobbies": [], "nature": []}

    sports_map = {
        "tennis": "tennis", "swim": "swimming", "cricket": "cricket",
        "badminton": "badminton", "gym": "gym", "jog": "jogging",
        "run": "running", "football": "football", "basketball": "basketball",
        "cycling": "cycling", "yoga": "yoga",
        # Arabic
        "تنس": "tennis", "سباحة": "swimming", "كريكيت": "cricket",
        "كرة القدم": "football", "كرة السلة": "basketball",
        "دراجة": "cycling", "ركض": "running", "جري": "running",
        "يوغا": "yoga", "رياضة": "gym", "نادي رياضي": "gym",
    }
    spiritual_map = {
        "mosque": "mosque", "masjid": "mosque", "church": "church",
        "temple": "temple", "meditation": "meditation",
        "spiritual": "spiritual practice", "yoga": "yoga",
        "pray": "prayer", "worship": "worship",
        "mindfulness": "meditation", "wellness": "wellness",
        # Arabic
        "مسجد": "mosque", "جامع": "mosque", "كنيسة": "church",
        "معبد": "temple", "تأمل": "meditation",
        "صلاة": "prayer", "عبادة": "worship", "روحاني": "spiritual practice",
    }
    nature_map = {
        "garden": "garden", "park": "park", "nature": "nature",
        "green": "greenery", "lake": "lake", "walk": "walking",
        "beach": "beach", "seaside": "beach", "waterfront": "beach",
        "shore": "beach", "coast": "beach", "ocean": "beach",
        "hik": "hiking", "trail": "hiking",
        # Arabic
        "حديقة": "garden", "منتزه": "park", "طبيعة": "nature",
        "بحيرة": "lake", "مشي": "walking", "خضراء": "greenery",
        "شاطئ": "beach", "بحر": "beach", "ساحل": "beach",
    }

    for keyword, label in sports_map.items():
        if keyword in text and label not in signals["sports"]:
            signals["sports"].append(label)
    for keyword, label in spiritual_map.items():
        if keyword in text and label not in signals["spiritual"]:
            signals["spiritual"].append(label)
    for keyword, label in nature_map.items():
        if keyword in text and label not in signals["nature"]:
            signals["nature"].append(label)

    # General hobbies — skip filler words like "to", "do", "go", "doing", "going"
    _FILLER = {"to", "do", "go", "doing", "going", "some", "the", "a", "an", "my", "our", "just", "really", "very", "so"}
    # Words that are NEVER hobbies (countries, adjectives, generic nouns)
    _HOBBY_BLACKLIST = {
        # Countries / nationalities
        "india", "pakistan", "dubai", "uae", "usa", "uk", "canada", "australia",
        "china", "japan", "egypt", "saudi", "europe", "america", "england",
        "indian", "pakistani", "emirati", "british", "american",
        # Pronouns — "I love you" should NOT extract "you" as a hobby
        "you", "me", "him", "her", "us", "them", "myself", "yourself",
        "he", "she", "they", "we", "i",
        # Generic words that aren't activities
        "life", "world", "people", "things", "place", "city", "country",
        "everything", "anything", "nothing", "something",
        "it", "that", "this", "here", "there",
        "good", "great", "nice", "best", "beautiful", "awesome", "amazing",
        "much", "lot", "lots", "all", "more",
        "family", "wife", "husband", "kids", "children", "parents",  # These are captured by family extractor
        "money", "work", "job",  # Not hobbies
    }
    hobby_patterns = [
        r'(?:love|enjoy|like|into|passionate about|hobby is)\s+((?:\w+\s+){0,3}\w+)',
    ]
    for pattern in hobby_patterns:
        matches = re.findall(pattern, text)
        for m in matches:
            # Strip leading filler words
            words = m.split()
            while words and words[0] in _FILLER:
                words.pop(0)
            # Strip blacklisted words
            words = [w for w in words if w.lower() not in _HOBBY_BLACKLIST]
            cleaned = " ".join(words).strip()
            if cleaned and len(cleaned) > 1 and cleaned not in signals["hobbies"]:
                signals["hobbies"].append(cleaned)

    return signals


def _extract_purpose(text: str) -> Optional[str]:
    """Extract purchase purpose — this app is ONLY for buying, never renting.
    
    Two valid purposes:
    - self_use: buying to live in
    - investment: buying as an investment (rental income, appreciation)
    Supports Arabic keywords.
    """
    text = text.lower()
    if any(w in text for w in ["invest", "investment", "rental income", "appreciation", "roi", "return",
                                "استثمار", "عائد", "دخل إيجاري"]):
        return "investment"
    # Everything else is self_use — including mentions of "rent" (they're renting NOW and want to BUY)
    if re.search(r'\b(?:self|own use|live|move|moving|shifting|stay|settle|new home|buy|purchase|looking for.+home|rent|renting|family|relocat)\b', text):
        return "self_use"
    if re.search(r'(?:للسكن|سكن|معيشة|انتقال|منزل جديد|شراء|عائلتي)', text):
        return "self_use"
    return None


def _extract_timeline(text: str) -> Optional[str]:
    """Extract timeline from user text. Handles casual phrasing (EN + AR)."""
    # Normalize Arabic-Indic numerals
    ar_digits = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
    text = text.translate(ar_digits).lower()

    # Immediate (EN + AR)
    if any(w in text for w in ["urgent", "asap", "immediately", "this month", "right away", "right now", "as soon as",
                                "فوري", "حالاً", "فوراً", "هذا الشهر", "في أقرب وقت"]):
        return "immediate"

    # ~3 months
    if re.search(r'\b(?:3|three)\s*months?\b', text) or "quarter" in text:
        return "3_months"

    # ~6 months
    if re.search(r'\b(?:6|six)\s*months?\b', text) or "half a year" in text or "half year" in text:
        return "6_months"

    # ~1 year  — covers "a year", "an year", "1 year", "one year", "within year", "next year", "12 months"
    if re.search(r'\b(?:a|an|1|one|within|next)\s*year\b', text) or re.search(r'\b12\s*months?\b', text):
        return "1_year"

    # ~2 years
    if re.search(r'\b(?:2|two|couple\s*(?:of)?)\s*years?\b', text):
        return "2_years"

    # General future / exploring
    if any(w in text for w in ["no rush", "no hurry", "just exploring", "just looking", "not sure", "someday", "eventually", "flexible",
                                "لا استعجال", "أتصفح فقط", "غير متأكد", "مرن"]):
        return "exploring"

    # Catch-all: any mention of "month(s)" or "year(s)" with a number
    m = re.search(r'(\d+)\s*(month|year|أشهر|شهر|سنة|سنوات)s?', text)
    if m:
        num, unit = int(m.group(1)), m.group(2)
        if unit in ("month", "شهر", "أشهر"):
            if num <= 1:
                return "immediate"
            elif num <= 6:
                return "6_months"
            else:
                return "1_year"
        else:  # year / سنة / سنوات
            if num <= 1:
                return "1_year"
            else:
                return "2_years"

    return None


def _extract_name(text: str) -> Optional[str]:
    """Extract customer name from introductions (EN + AR).

    Handles:
      - "My name is Sachin", "I'm Sachin", "Call me Sachin"
      - Arabic: "اسمي أحمد", "أنا محمد"
      - Bare name: "Sachin" or "sachin" (short reply to "what's your name?")
    """
    # ── Explicit patterns first ──
    patterns = [
        r"(?:i'm|i am|my name is|this is|call me|hey[,!]?\s*(?:i'm|i am)?)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)",
        # Arabic: اسمي أحمد, أنا محمد
        r"(?:اسمي|أنا)\s+([\u0600-\u06FF]+(?:\s+[\u0600-\u06FF]+)?)",
    ]
    for p in patterns:
        match = re.search(p, text, re.IGNORECASE)
        if match:
            name = match.group(1).strip()
            if name.lower() not in _NAME_BLACKLIST:
                return name

    # ── Bare name fallback — short reply that looks like a name ──
    # Covers: "Sachin", "sachin", "Ali", "محمد", "Sachin Kumar"
    stripped = text.strip().strip("!.,?").strip()
    words = stripped.split()
    if 1 <= len(words) <= 3:
        # Check none of the words are common non-name words
        if not any(w.lower() in _NAME_BLACKLIST for w in words):
            # At least one word should start with a letter (Latin or Arabic)
            if re.match(r'^[A-Za-z\u0600-\u06FF]', stripped):
                # Avoid matching if it looks like a sentence (has articles, verbs, etc.)
                if not re.search(r'\b(?:i|we|you|the|a|an|is|am|are|my|yes|no|hi|hello|ok|okay)\b', stripped, re.IGNORECASE):
                    # Reject gibberish: single words >8 chars must have reasonable vowel ratio
                    if len(words) == 1 and len(words[0]) > 8 and words[0].isalpha():
                        vowels = sum(1 for c in words[0].lower() if c in 'aeiou')
                        if vowels / len(words[0]) < 0.2 or re.search(r'[^aeiou]{4,}', words[0].lower()):
                            return None  # Gibberish, not a name
                    # Title-case each word
                    return " ".join(w.capitalize() if w.isascii() else w for w in words)

    return None


# Common false-positive words that are NOT names
_NAME_BLACKLIST = {
    # Conversational
    "looking", "interested", "searching", "living", "working",
    "buying", "renting", "investing", "moving", "planning",
    "yes", "no", "hi", "hello", "hey", "ok", "okay", "sure", "thanks",
    "good", "fine", "great", "nice", "please", "help",
    # Real-estate
    "studio", "apartment", "villa", "house", "flat", "penthouse",
    "dubai", "marina", "downtown", "palm", "creek", "jumeirah",
    "budget", "investment", "family", "alone", "single", "married",
    "immediate", "urgent", "asap", "soon", "later", "exploring",
    # Food & fruits
    "mango", "mangoes", "apple", "banana", "orange", "grapes", "grape",
    "pizza", "burger", "chicken", "rice", "bread", "cake", "ice",
    "coffee", "tea", "water", "juice", "milk", "chocolate", "cheese",
    "biryani", "pasta", "sushi", "curry", "steak", "salmon", "cookie",
    # Animals
    "cat", "dog", "fish", "bird", "lion", "tiger", "elephant",
    "horse", "monkey", "bear", "wolf", "rabbit", "snake", "eagle",
    # Colors
    "red", "blue", "green", "yellow", "black", "white", "pink",
    "purple", "brown", "grey", "gray", "golden", "silver",
    # Common nouns / adjectives
    "nothing", "something", "anything", "everything",
    "money", "phone", "car", "book", "computer", "laptop",
    "weather", "morning", "evening", "night", "today", "tomorrow",
    "happy", "sad", "angry", "beautiful", "amazing", "awesome",
    "love", "hate", "maybe", "never", "always", "just", "stop",
    # Countries / generic places (not Dubai areas)
    "india", "pakistan", "china", "london", "america", "europe",
}


# ── Build info status summary for the LLM ────────────────

def _format_aed(val) -> str:
    """Format AED thousands into human-readable form: 1000 → 'AED 1M', 750 → 'AED 750K'"""
    try:
        v = float(val)
    except (TypeError, ValueError):
        return "AED ?"
    if v >= 1000:
        m = v / 1000
        return f"AED {m:g}M" if m != int(m) else f"AED {int(m)}M"
    return f"AED {int(v)}K" if v == int(v) else f"AED {v:g}K"


def _build_info_summary(state: dict) -> str:
    """Build a summary of what we know and what we're missing"""
    collected = state.get("collected_info", {})

    known = []
    missing = []

    # Budget
    if state.get("budget_min") or state.get("budget_max"):
        bmin = state.get("budget_min", 0)
        bmax = state.get("budget_max", 0)
        known.append(f"Budget: {_format_aed(bmin)} - {_format_aed(bmax)}")
    else:
        missing.append("budget range (in AED)")

    # Property type
    if state.get("preferred_type"):
        known.append(f"Property type: {state['preferred_type']}")
    else:
        missing.append("preferred type (Studio/1BR/2BR/3BR/4BR/Penthouse)")

    # Location
    if state.get("preferred_location"):
        known.append(f"Location: {state['preferred_location']}")
    else:
        missing.append("preferred area/location")

    # Family
    if collected.get("family"):
        members = collected.get("family_members", [])
        known.append(f"Family: {', '.join(members)}")
    else:
        missing.append("family details (who will live there)")

    # Lifestyle
    if collected.get("lifestyle"):
        lifestyle = collected.get("lifestyle_details", {})
        parts = []
        for cat, items in lifestyle.items():
            if items:
                parts.append(f"{cat}: {', '.join(items)}")
        if parts:
            known.append(f"Lifestyle: {'; '.join(parts)}")
    else:
        missing.append("hobbies/interests/lifestyle (THIS IS THE MOST IMPORTANT — sports, spiritual, activities)")

    # Purpose (this app is ONLY for buying new homes)
    purpose = state.get("purpose")
    if purpose:
        # Normalize: if somehow "rental" slipped through, treat as self_use
        if purpose == "rental":
            purpose = "self_use"
        purpose_labels = {
            "self_use": "Buying to live in",
            "investment": "Buying as investment",
        }
        known.append(f"Purpose: {purpose_labels.get(purpose, purpose)}")

    # Timeline
    if state.get("timeline"):
        known.append(f"Timeline: {state['timeline']}")

    # Name
    if state.get("customer_name"):
        known.append(f"Name: {state['customer_name']}")

    known_str = "\n  ".join(known) if known else "Nothing yet"
    missing_str = "\n  ".join(missing) if missing else "Nothing — we have everything!"

    return f"✅ ALREADY COLLECTED:\n  {known_str}\n\n❌ STILL MISSING:\n  {missing_str}"


# ══════════════════════════════════════════════════════════
# Fixed Question Sequence — 7 curated questions (Q1 = name is in greeting)
# ══════════════════════════════════════════════════════════
#
# The greeting node asks Q1 (name). Discovery asks Q2-Q8 in order,
# skipping any question whose answer was already volunteered.
# No LLM call in discovery — responses are deterministic and instant.
#
# Total: 8 questions (1 greeting + 7 discovery)
# ══════════════════════════════════════════════════════════

QUESTION_SEQUENCE = [
    {
        "key": "family",
        "field_check": None,
        "collected_check": "family",
        "question": "So tell me — who's going to be enjoying this new home with you? Is it just yourself, or are you moving in with family? 🏠",
    },
    {
        "key": "purpose",
        "field_check": "purpose",
        "collected_check": "purpose",
        "question": "And are you looking for a forever home to live in, or is this more of a smart investment move? Either way, Dubai's got incredible options right now.",
    },
    {
        "key": "budget",
        "field_check": "budget_min",
        "collected_check": "budget",
        "question": "Now let's talk numbers — what kind of budget are you comfortable with? Even a rough range in AED works. I want to make sure I show you the best value, not just the cheapest option! 💰",
    },
    {
        "key": "type",
        "field_check": "preferred_type",
        "collected_check": "property_type",
        "question": "What size are you picturing? A sleek studio, a cozy 1BR, a spacious 2BR, a family-sized 3BR — or are you thinking even bigger? Dream big! ✨",
    },
    {
        "key": "location",
        "field_check": "preferred_location",
        "collected_check": "location",
        "question": "Here's the fun part — do you have a dream area in Dubai? Marina's got the yachts, Downtown's got the Burj views, Palm's got the beach life... or I can surprise you with some hidden gems! 📍",
    },
    {
        "key": "lifestyle",
        "field_check": None,
        "collected_check": "lifestyle",
        "question": "OK this is my favourite question — and it's the secret sauce to finding you the *perfect* match. What does a great weekend look like for you? Gym in the morning, brunch by the pool, tennis with friends? Whatever your vibe, I want to know! 🎯",
    },
    {
        "key": "timeline",
        "field_check": "timeline",
        "collected_check": "timeline",
        "question": "Last question, I promise! When are you looking to make the move? Ready to go now, within the next few months, or just getting a feel for what's out there? No pressure at all! 🗓️",
    },
]

# Arabic question sequence — mirrors QUESTION_SEQUENCE exactly
QUESTION_SEQUENCE_AR = [
    {
        "key": "family",
        "field_check": None,
        "collected_check": "family",
        "question": "قولي — مين راح يستمتع معك بالبيت الجديد؟ بمفردك أو مع العائلة؟ 🏠",
    },
    {
        "key": "purpose",
        "field_check": "purpose",
        "collected_check": "purpose",
        "question": "وهل تبحث عن بيت تسكن فيه للأبد، أو استثمار ذكي؟ في كلا الحالتين، دبي عندها خيارات مذهلة حالياً!",
    },
    {
        "key": "budget",
        "field_check": "budget_min",
        "collected_check": "budget",
        "question": "خلنا نتكلم عن الأرقام — كم ميزانيتك التقريبية بالدرهم؟ حتى لو مبلغ تقريبي يكفي. أبغى أعطيك أفضل قيمة مو بس أرخص سعر! 💰",
    },
    {
        "key": "type",
        "field_check": "preferred_type",
        "collected_check": "property_type",
        "question": "شو الحجم اللي في بالك؟ استوديو أنيق، غرفة نوم مريحة، غرفتين واسعة، أو شي أكبر للعائلة؟ احلم على كيفك! ✨",
    },
    {
        "key": "location",
        "field_check": "preferred_location",
        "collected_check": "location",
        "question": "هنا الجزء الممتع — عندك منطقة أحلام في دبي؟ المارينا فيها اليخوت، داون تاون فيها إطلالة البرج، والنخلة فيها حياة الشاطئ... أو خلني أفاجئك بجواهر مخفية! 📍",
    },
    {
        "key": "lifestyle",
        "field_check": None,
        "collected_check": "lifestyle",
        "question": "هذا سؤالي المفضل — وهو السر في إني ألاقيلك المكان المثالي! كيف تقضي عطلة نهاية الأسبوع عادةً؟ رياضة، سباحة، مشي، يوغا؟ أبغى أعرف كل شي! 🎯",
    },
    {
        "key": "timeline",
        "field_check": "timeline",
        "collected_check": "timeline",
        "question": "آخر سؤال وعد! متى تبغى تنتقل؟ جاهز الحين، خلال كم شهر، أو بس تتصفح وتشوف شو عندنا؟ بدون أي ضغط! 🗓️",
    },
]


def _is_question_answered(q: dict, state: dict, collected: dict) -> bool:
    """Check if a question has already been answered."""
    if q["field_check"] and state.get(q["field_check"]):
        return True
    if q["collected_check"] and collected.get(q["collected_check"]):
        return True
    return False


def _find_next_question(state: dict, collected: dict) -> Optional[dict]:
    """Return the next unanswered question in the sequence, or None if all done.

    For the 'type' question, dynamically adjusts the text based on
    known family composition — e.g. a large family shouldn't be offered a studio.
    """
    language = state.get("language", "en")
    seq = QUESTION_SEQUENCE_AR if language == "ar" else QUESTION_SEQUENCE
    for q in seq:
        if not _is_question_answered(q, state, collected):
            # Contextualise the property-type question based on family
            if q["key"] == "type":
                q = {**q, "question": _smart_type_question(state, collected, language)}
            return q
    return None


def _smart_type_question(state: dict, collected: dict, language: str) -> str:
    """Build a family-aware property-type question.

    Rules:
    - Solo / couple → offer Studio, 1BR, 2BR
    - Small family (1-2 kids) → offer 2BR, 3BR
    - Large family (3+ members incl. parents) → offer 3BR, 4BR+, villa
    - No family info yet → generic question (shouldn't normally happen since
      family comes before type in the sequence)
    """
    members = collected.get("family_members", [])

    # Count household size
    is_solo = "solo" in members
    has_parents = any(m in ("parents", "elderly parents") for m in members)
    has_kids = any(m in ("children", "son", "daughter") for m in members)
    has_partner = any(m in ("wife/partner", "husband") for m in members)
    member_count = len([m for m in members if m not in ("solo", "family")])
    # "family" is generic — treat as medium household
    has_generic_family = "family" in members

    if language == "ar":
        if is_solo:
            return "شو الحجم اللي في بالك؟ استوديو أنيق، غرفة نوم مريحة، أو غرفتين واسعة؟ احلم على كيفك! ✨"
        if has_parents or (has_kids and has_partner) or member_count >= 3 or has_generic_family:
            return "مع العائلة الكبيرة، أتوقع تحتاج مساحة! شو رأيك — غرفتين نوم واسعة، ثلاث غرف نوم للعائلة، أو شي أكبر مثل فيلا؟ لا تبخل على نفسك! ✨"
        if has_partner or has_kids:
            return "مع شريكك حياتك، شو الحجم المناسب؟ غرفتين نوم مريحة، أو ثلاث غرف نوم أوسع؟ أو حتى أكبر — احلم على كيفك! ✨"
        return "شو الحجم اللي في بالك؟ استوديو أنيق، غرفة نوم مريحة، غرفتين واسعة، أو شي أكبر للعائلة؟ احلم على كيفك! ✨"
    else:
        if is_solo:
            return "What size are you picturing? A sleek studio, a cozy 1BR, or maybe a spacious 2BR for some extra room? Dream big! ✨"
        if has_parents or (has_kids and has_partner) or member_count >= 3 or has_generic_family:
            return "With the whole family, I'm thinking you'll want some serious space! How about a spacious 2BR, a family-sized 3BR, or even a 4BR+ / villa? Don't hold back! ✨"
        if has_partner or has_kids:
            return "With your little family, how about a comfortable 2BR, a spacious 3BR, or thinking even bigger? Dream big! ✨"
        return "What size are you picturing? A sleek studio, a cozy 1BR, a spacious 2BR, a family-sized 3BR — or are you thinking even bigger? Dream big! ✨"


def _build_ack(extracted_keys: set, state: dict) -> str:
    """Build a brief, context-aware acknowledgment (EN or AR)."""
    language = state.get("language", "en")
    if language == "ar":
        return _build_ack_ar(extracted_keys, state)
    name = state.get("customer_name", "")

    if "customer_name" in extracted_keys:
        return f"Lovely to meet you, {state['customer_name']}! You've come to the right place 😊"
    if "family" in extracted_keys:
        members = state.get("collected_info", {}).get("family_members", [])
        if "solo" in members:
            return f"{'Love it, ' + name + '!' if name else 'Love it!'} A space that's all yours — I know exactly what to look for."
        return f"{'Wonderful, ' + name + '!' if name else 'Wonderful!'} Finding the right home for the whole family — that's what I do best."
    if "purpose" in extracted_keys:
        purpose = state.get("purpose", "")
        if purpose == "investment":
            return f"{'Smart move, ' + name + '!' if name else 'Smart move!'} Dubai's rental yields are some of the best in the world right now."
        return f"{'I love that, ' + name + '!' if name else 'I love that!'} There's nothing like finding a home that truly feels like yours."
    if "budget" in extracted_keys:
        return f"{'Perfect, ' + name + '!' if name else 'Perfect!'} That gives me a great range to work with — I'm already thinking of some amazing options for you."
    if "property_type" in extracted_keys:
        ptype = state.get('preferred_type', '')
        return f"A {ptype} — excellent taste! I've got some stunning options in mind already."
    if "location" in extracted_keys:
        loc = state.get('preferred_location', '')
        return f"{loc} — you clearly know your Dubai! That's one of my favourite areas to show."
    if "lifestyle" in extracted_keys:
        return f"{'Oh I love this, ' + name + '!' if name else 'Oh I love this!'} This is exactly the kind of detail that helps me find you something truly special."
    if "timeline" in extracted_keys:
        return "Perfect, that's really helpful!"

    # Nothing specific extracted
    return f"{'Thanks, ' + name + '!' if name else 'Thanks!'} Let me keep going —"


def _build_ack_ar(extracted_keys: set, state: dict) -> str:
    """Build a brief Arabic acknowledgment."""
    name = state.get("customer_name", "")

    if "customer_name" in extracted_keys:
        return f"تشرفنا يا {state['customer_name']}! وصلت المكان الصح 😊"
    if "family" in extracted_keys:
        members = state.get("collected_info", {}).get("family_members", [])
        if "solo" in members:
            return f"{'ممتاز يا ' + name + '!' if name else 'ممتاز!'} مكان خاص فيك — أعرف بالضبط شو أبحثلك."
        return f"{'رائع يا ' + name + '!' if name else 'رائع!'} إيجاد البيت المثالي للعائلة كلها — هذا تخصصي."
    if "purpose" in extracted_keys:
        purpose = state.get("purpose", "")
        if purpose == "investment":
            return f"{'خطوة ذكية يا ' + name + '!' if name else 'خطوة ذكية!'} عوائد الإيجار في دبي من الأفضل عالمياً حالياً."
        return f"{'أحب هالشي يا ' + name + '!' if name else 'أحب هالشي!'} ما في أحلى من بيت يحسسك إنه بيتك فعلاً."
    if "budget" in extracted_keys:
        return f"{'ممتاز يا ' + name + '!' if name else 'ممتاز!'} هذا يعطيني نطاق حلو — أنا بالفعل أفكر في خيارات مذهلة لك."
    if "property_type" in extracted_keys:
        ptype = state.get('preferred_type', '')
        return f"{ptype} — ذوق راقي! عندي خيارات خرافية في بالي."
    if "location" in extracted_keys:
        loc = state.get('preferred_location', '')
        return f"{loc} — واضح إنك تعرف دبي! هذي من المناطق المفضلة عندي."
    if "lifestyle" in extracted_keys:
        return f"{'يا سلام يا ' + name + '!' if name else 'يا سلام!'} هذا بالضبط اللي يساعدني ألاقيلك شي مميز فعلاً."
    if "timeline" in extracted_keys:
        return "ممتاز، هذا يساعدني كثير!"

    return f"{'شكراً يا ' + name + '!' if name else 'شكراً!'} خلني أكمل —"


def _build_nudge(question_key: str, state: dict) -> str:
    """Build a polite nudge when the user's answer didn't match the current question.

    This is NOT the off-topic guardrail (that's in classify_intent) — this is for
    when the answer came through to discovery but couldn't be extracted (e.g. user
    gave a vague or partial answer). We nudge them to try again with more clarity.
    """
    language = state.get("language", "en")
    name = state.get("customer_name", "")

    if language == "ar":
        nudges = {
            "family":    ("ما قدرت أفهم يا " + name + "! 😅 لا تشيل هم — خلني أسأل بطريقة ثانية:") if name else "ما قدرت أفهم! 😅 لا تشيل هم — خلني أسأل بطريقة ثانية:",
            "purpose":   "ما لقطت الإجابة ذي! 😅 خلني أوضح —",
            "budget":    ("عذراً يا " + name + "! 😅 ما قدرت أحدد الميزانية — ممكن تعطيني رقم تقريبي بالدرهم؟") if name else "عذراً! 😅 ما قدرت أحدد الميزانية — ممكن تعطيني رقم تقريبي بالدرهم؟",
            "type":      "ما فهمت الحجم المطلوب! 😅 خلني أسألك بشكل أوضح —",
            "location":  "ما لقطت المنطقة! 😅 خلني أسأل مرة ثانية —",
            "lifestyle": "ما قدرت أحدد الهوايات! 😅 خلني أعيد السؤال —",
            "timeline":  "ما فهمت التوقيت! 😅 خلني أسألك بشكل أوضح —",
        }
    else:
        sorry_name = "Sorry " + name + "," if name else "Sorry,"
        hmm_name = "Hmm, I didn't quite catch that, " + name + "!" if name else "Hmm, I didn't quite catch that!"
        nudges = {
            "family":    hmm_name + " 😅 No worries — let me rephrase:",
            "purpose":   "I didn't quite get that one! 😅 Let me ask differently —",
            "budget":    sorry_name + " I couldn't pin down the budget there! 😅 Could you give me a rough number in AED?",
            "type":      "Hmm, I missed the property size! 😅 Let me ask again more clearly —",
            "location":  "I didn't catch the area! 😅 Let me try again —",
            "lifestyle": "I couldn't quite pick up the hobbies there! 😅 Let me rephrase —",
            "timeline":  "I missed the timeline! 😅 Let me ask again —",
        }

    return nudges.get(question_key, nudges.get("family", "I didn't quite catch that! 😅 Let me ask again —"))


def _build_transition_message(state: dict) -> str:
    """Build the transition message when all questions are answered (EN or AR)."""
    language = state.get("language", "en")
    name = state.get("customer_name", "")
    if language == "ar":
        if name:
            return f"يا سلام يا {name}! 🔥 الحين عندي صورة واضحة عن اللي تحتاجه بالضبط. خلني أشتغل على سحري وألاقيلك عقارات تناسب نمط حياتك — أتوقع راح تنبهر!"
        return "يا سلام! 🔥 الحين عندي صورة واضحة عن اللي تحتاجه. خلني أشتغل على سحري وألاقيلك أفضل الخيارات — أتوقع راح تنبهر!"
    if name:
        return f"OK {name}, this is the exciting part! 🔥 I've got a crystal-clear picture of exactly what you need. Let me work my magic and find you some properties that aren't just in budget — they're going to fit your life perfectly. Give me just a moment..."
    return "This is the exciting part! 🔥 I've got a crystal-clear picture of what you need. Let me work my magic — I think you're going to love what I find. Give me just a moment..."


# ── Main Discovery Node ──────────────────────────────────

def discovery_node(state: dict) -> Dict[str, Any]:
    """
    Fixed-sequence discovery: extract info → ask next curated question → transition.

    No LLM call — questions are pre-written for consistency and speed.
    Extraction still runs on every user message to catch volunteered info.
    """
    logger.info("🔍 Discovery conversation...")
    log_node_enter("discovery", {"turn": state.get("turn_count", 0), "stage": state.get("stage")})

    messages = state.get("messages", [])
    last_user_msg = ""
    for m in reversed(messages):
        if isinstance(m, HumanMessage):
            last_user_msg = str(m.content) if not isinstance(m.content, str) else m.content
            break

    # ── Step 1: Extract structured info from latest message ──
    log("extract", "start_extraction", {"user_message": last_user_msg}, node="discovery")

    collected = dict(state.get("collected_info", {
        "budget": False, "property_type": False, "location": False,
        "family": False, "lifestyle": False, "purpose": False, "timeline": False,
    }))

    state_updates = {}
    extracted_keys = set()  # Track WHAT was extracted this turn

    # Budget
    bmin, bmax = _extract_budget(last_user_msg)
    if bmin is not None:
        state_updates["budget_min"] = bmin
        state_updates["budget_max"] = bmax
        collected["budget"] = True
        extracted_keys.add("budget")
        logger.info(f"  💰 Budget extracted: AED {bmin}K - AED {bmax}K")
        log("extract", "budget_extracted", {"min": bmin, "max": bmax, "raw_text": last_user_msg[:100]}, node="discovery")

    # Property type
    ptype = _extract_property_type(last_user_msg)
    if ptype:
        state_updates["preferred_type"] = ptype
        collected["property_type"] = True
        extracted_keys.add("property_type")
        logger.info(f"  🏠 Type extracted: {ptype}")
        log("extract", "property_type_extracted", {"type": ptype}, node="discovery")

    # Location
    loc = _extract_location(last_user_msg)
    if loc:
        state_updates["preferred_location"] = loc
        collected["location"] = True
        extracted_keys.add("location")
        logger.info(f"  📍 Location extracted: {loc}")
        log("extract", "location_extracted", {"location": loc}, node="discovery")

    # Family members
    family = _extract_family(last_user_msg)
    if family:
        existing = collected.get("family_members", [])
        merged = list(set(existing + family))
        collected["family"] = True
        collected["family_members"] = merged
        extracted_keys.add("family")
        logger.info(f"  👨‍👩‍👧‍👦 Family: {merged}")
        log("extract", "family_extracted", {"members": merged}, node="discovery")

    # Lifestyle signals
    lifestyle = _extract_lifestyle(last_user_msg)
    has_lifestyle_signals = any(v for v in lifestyle.values())
    if has_lifestyle_signals:
        existing = collected.get("lifestyle_details", {})
        for cat, items in lifestyle.items():
            if items:
                old = existing.get(cat, [])
                existing[cat] = list(set(old + items))
        collected["lifestyle"] = True
        collected["lifestyle_details"] = existing
        extracted_keys.add("lifestyle")
        logger.info(f"  🎯 Lifestyle: {existing}")
        log("extract", "lifestyle_extracted", {"signals": existing}, node="discovery")

    # Purpose — explicit extraction first, then infer from family context
    purpose = _extract_purpose(last_user_msg)
    if not purpose and not state.get("purpose") and not collected.get("purpose"):
        # Infer: if user mentions family members living with them → self_use
        all_family = collected.get("family_members", [])
        non_solo_family = [m for m in all_family if m != "solo"]
        if non_solo_family:
            purpose = "self_use"
            logger.info(f"  🎯 Purpose inferred as self_use from family: {non_solo_family}")
            log("extract", "purpose_inferred", {"purpose": "self_use", "reason": f"family members: {non_solo_family}"}, node="discovery")
    if purpose:
        state_updates["purpose"] = purpose
        collected["purpose"] = True
        extracted_keys.add("purpose")
        logger.info(f"  🎯 Purpose: {purpose}")
        log("extract", "purpose_extracted", {"purpose": purpose}, node="discovery")

    # Timeline
    timeline = _extract_timeline(last_user_msg)
    if timeline:
        state_updates["timeline"] = timeline
        collected["timeline"] = True
        extracted_keys.add("timeline")
        log("extract", "timeline_extracted", {"timeline": timeline}, node="discovery")

    # Name — only extract if we don't already have one
    if not state.get("customer_name"):
        name = _extract_name(last_user_msg)
        if name:
            state_updates["customer_name"] = name
            extracted_keys.add("customer_name")
            logger.info(f"  👤 Name: {name}")
            log("extract", "name_extracted", {"name": name}, node="discovery")

    collected_keys_list = [k for k, v in collected.items() if v is True]
    log("extract", "extraction_complete", {
        "collected_fields": collected_keys_list,
        "extracted_this_turn": list(extracted_keys),
        "total_extracted_this_turn": len(extracted_keys),
    }, node="discovery")

    # ── Step 2: Build merged state for question selection ──
    merged_state = {**state, **state_updates, "collected_info": collected}
    info_summary = _build_info_summary(merged_state)
    log("node", "info_summary", {"summary": info_summary}, node="discovery")

    turn_count = state.get("turn_count", 0) + 1

    # ── Step 3: Find next question or transition ──
    next_q = _find_next_question(merged_state, collected)

    # Check if NOTHING was extracted this turn (possible irrelevant answer)
    nothing_extracted = len(extracted_keys) == 0

    # Loop-break: if the same question was asked and still no extraction,
    # give one polite nudge, then skip on the third attempt.
    last_asked_key = state.get("_last_asked_key")
    ask_repeat_count = state.get("_ask_repeat_count", 0)
    if next_q and next_q["key"] == last_asked_key and nothing_extracted:
        ask_repeat_count += 1
        if ask_repeat_count >= 2:
            # Force-skip this question — user can't/won't answer it
            collected[next_q["collected_check"]] = True
            logger.warning(f"⚠️ Skipping question '{next_q['key']}' after {ask_repeat_count} failed extractions")
            log("node", "question_skipped", {"key": next_q["key"], "reason": "extraction_failed_twice"}, node="discovery")
            merged_state["collected_info"] = collected
            next_q = _find_next_question(merged_state, collected)
            ask_repeat_count = 0
    else:
        if next_q and next_q["key"] != last_asked_key:
            ask_repeat_count = 0

    if next_q is None or turn_count >= 10:
        # All questions answered OR max turns reached → transition
        text = _build_transition_message(merged_state)
        next_stage = "lifestyle_analysis"
        reason = "all questions answered" if next_q is None else "max turns reached"
        logger.info(f"✅ Transitioning to lifestyle analysis — {reason}")
        log("state", "stage_change", {"from": "discovery", "to": "lifestyle_analysis", "reason": reason}, node="discovery")
    else:
        # Build response: acknowledgment + next question
        # If nothing was extracted and we're repeating, use a polite nudge instead of normal ack
        if nothing_extracted and ask_repeat_count > 0:
            ack = _build_nudge(next_q["key"], merged_state)
            log("guardrail", "nudge_sent", {"question_key": next_q["key"], "repeat": ask_repeat_count}, node="discovery")
        else:
            ack = _build_ack(extracted_keys, merged_state)
        text = f"{ack} {next_q['question']}"
        next_stage = "discovery"
        log("node", "next_question", {
            "question_key": next_q["key"],
            "question_text": next_q["question"],
            "acknowledgment": ack,
            "questions_remaining": sum(1 for q in QUESTION_SEQUENCE if not _is_question_answered(q, merged_state, collected)),
        }, node="discovery")

    logger.info(f"📊 Turn {turn_count} | Collected: {collected_keys_list} | Next: {next_stage}")
    log_node_exit("discovery", {"turn": turn_count, "next_stage": next_stage, "response": text[:200]})

    return {
        **state_updates,
        "messages": [AIMessage(content=text)],
        "stage": next_stage,
        "turn_count": turn_count,
        "collected_info": collected,
        "_last_asked_key": next_q["key"] if next_q else None,
        "_ask_repeat_count": ask_repeat_count,
        "agent_actions": [{
            "node": "discovery",
            "turn": turn_count,
            "collected": collected_keys_list,
            "next_stage": next_stage,
        }],
    }
