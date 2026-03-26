"""
Arabic translations — property data, amenities, UI strings, areas.

All project/area/amenity names have Arabic counterparts.
Helper function `t(key, language)` provides safe lookup with English fallback.
"""

# ══════════════════════════════════════════════════════════
# Project names
# ══════════════════════════════════════════════════════════

PROJECT_NAMES_AR = {
    "proj-marina": "ريزيدنسز مارينا هايتس",
    "proj-palmview": "ريزيدنسز بالم أواسيس",
    "proj-downtown": "أبراج داون تاون إيدج",
    "proj-jbr": "ريزيدنسز جي بي آر بيتش ووك",
    "proj-hills": "دبي هيلز غروف",
    "proj-creek": "كريك هاربور فيستا",
    "proj-sobha": "صبحا هارتلاند سانكتواري",
    "proj-furjan": "الفرجان أكتيف ليفينغ",
    "proj-difc": "ريزيدنسز مركز دبي المالي",
    "proj-jvc": "واحة قرية جميرا الدائرية",
    "proj-bluewaters": "بلو ووترز ليفينغ",
}

# ══════════════════════════════════════════════════════════
# Project taglines
# ══════════════════════════════════════════════════════════

PROJECT_TAGLINES_AR = {
    "proj-marina": "حيث يلتقي الفخامة بالبحر",
    "proj-palmview": "الحياة الجزيرية بأعلى مستوى",
    "proj-downtown": "عش في قلب كل شيء",
    "proj-jbr": "حيث تلتقي المدينة بالشاطئ",
    "proj-hills": "حيث تزدهر العائلات",
    "proj-creek": "فن، طبيعة، واجهة مائية",
    "proj-sobha": "عش بوعي",
    "proj-furjan": "العب أكثر، وادفع أقل",
    "proj-difc": "اعمل. استثمر. عش.",
    "proj-jvc": "المجتمع أولاً، دائماً",
    "proj-bluewaters": "حياة الجزيرة، كل يوم",
}

# ══════════════════════════════════════════════════════════
# Area/Location names
# ══════════════════════════════════════════════════════════

AREA_NAMES_AR = {
    "Dubai Marina": "مرسى دبي",
    "Palm Jumeirah": "نخلة جميرا",
    "Downtown Dubai": "وسط مدينة دبي",
    "JBR": "شاطئ جميرا",
    "Dubai Hills": "دبي هيلز",
    "Dubai Creek": "خور دبي",
    "Business Bay": "الخليج التجاري",
    "JLT": "أبراج بحيرات جميرا",
    "Al Barsha": "البرشاء",
    "Arabian Ranches": "المرابع العربية",
    "Emaar Beachfront": "إعمار بيتشفرونت",
    "DIFC": "مركز دبي المالي العالمي",
    "JVC": "قرية جميرا الدائرية",
    "Al Furjan": "الفرجان",
    "Bluewaters": "جزيرة بلو ووترز",
    "MBR City": "مدينة محمد بن راشد",
    "Dubai": "دبي",
}

# ══════════════════════════════════════════════════════════
# Unit types
# ══════════════════════════════════════════════════════════

UNIT_TYPES_AR = {
    "Studio": "استوديو",
    "1BR": "غرفة نوم واحدة",
    "2BR": "غرفتين نوم",
    "3BR": "٣ غرف نوم",
    "4BR": "٤ غرف نوم",
    "Penthouse": "بنتهاوس",
}

# ══════════════════════════════════════════════════════════
# Highlight / amenity translations
# ══════════════════════════════════════════════════════════

HIGHLIGHTS_AR = {
    "Infinity Pool": "مسبح لا متناهي",
    "Rooftop Tennis Court": "ملعب تنس على السطح",
    "Private Marina Berth": "مرسى خاص لليخوت",
    "EV Charging": "شاحن سيارات كهربائية",
    "Smart Home Ready": "جاهز للمنزل الذكي",
    "24/7 Security & Concierge": "أمن وخدمة كونسيرج على مدار الساعة",
    "Private Beach": "شاطئ خاص",
    "Spa & Wellness Center": "مركز سبا وعافية",
    "Jogging Track": "مسار للركض",
    "Kids Adventure Zone": "منطقة مغامرات الأطفال",
    "Senior Relaxation Area": "منطقة استرخاء لكبار السن",
    "Community Garden": "حديقة مجتمعية",
    "Co-working Space": "مساحة عمل مشتركة",
    "Rooftop Lounge": "صالة على السطح",
    "Padel Court": "ملعب بادل",
    "Indoor Games": "ألعاب داخلية",
    "Pet Friendly": "صديق للحيوانات الأليفة",
    "Beach Access": "إطلالة على الشاطئ",
    "Rooftop Infinity Pool": "مسبح لا متناهي على السطح",
    "Party Lounge": "صالة حفلات",
    "Water Sports Hub": "مركز الرياضات المائية",
    "Retail Promenade": "ممشى تجاري",
    "Valet Parking": "خدمة صف السيارات",
    "Central Park": "حديقة مركزية",
    "Cycling Tracks": "مسارات دراجات",
    "Family Clubhouse": "نادي عائلي",
    "Cricket Nets": "شبكات كريكيت",
    "Yoga Lawn": "مساحة يوغا في الهواء الطلق",
    "Near Top Schools": "بالقرب من أفضل المدارس",
    "Kayak Launch": "نقطة انطلاق الكاياك",
    "Art Market": "سوق فني",
    "Bird Sanctuary Views": "إطلالة على محمية الطيور",
    "Waterfront Promenade": "ممشى الواجهة المائية",
    "Cycle Path": "مسار دراجات",
    "Community Library": "مكتبة مجتمعية",
    "Lagoon Gardens": "حدائق البحيرة",
    "Meditation Pavilion": "جناح التأمل",
    "Ayurvedic Center": "مركز أيورفيدا",
    "Yoga Amphitheatre": "مسرح يوغا",
    "Organic Trail": "مسار عضوي",
    "Silent Retreat Zone": "منطقة الخلوة الصامتة",
    "Cricket Ground": "ملعب كريكيت",
    "Football Pitch": "ملعب كرة قدم",
    "Running Track": "مضمار جري",
    "Basketball Court": "ملعب كرة سلة",
    "Community Sports Club": "نادي رياضي مجتمعي",
    "Metro Connected": "متصل بالمترو",
    "Walk to DIFC": "على مسافة قريبة من مركز دبي المالي",
    "Concierge Banking": "خدمات مصرفية كونسيرج",
    "Cigar Lounge": "صالة سيجار",
    "Business Centre": "مركز أعمال",
    "Fine Dining": "مطاعم راقية",
    "Valet Garage": "مرآب مع خدمة صف السيارات",
    "Low Service Charges": "رسوم خدمات منخفضة",
    "Community Mosque": "مسجد مجتمعي",
    "Playground": "ملعب أطفال",
    "Supermarket Nearby": "سوبرماركت قريب",
    "Spacious Layouts": "تصاميم واسعة",
    "Ain Dubai Views": "إطلالة على عين دبي",
    "Beach Club": "نادي شاطئي",
    "Cinema": "سينما",
    "Boutique Shopping": "تسوق بوتيكي",
    "Pedestrian Bridge to JBR": "جسر مشاة إلى جي بي آر",
    "Resort Lifestyle": "نمط حياة المنتجعات",
}

# ══════════════════════════════════════════════════════════
# Project descriptions (Arabic)
# ══════════════════════════════════════════════════════════

PROJECT_DESCRIPTIONS_AR = {
    "proj-marina": (
        "سكن فاخر على الواجهة المائية في مرسى دبي مع إطلالات خلابة على الخليج العربي. "
        "٤ أبراج أيقونية تتميز بمسابح لا متناهية ومرافق عالمية المستوى تشمل مرسى خاص لليخوت "
        "وملاعب تنس على السطح ونادٍ للسكان بمساحة ١٥,٠٠٠ قدم مربع. مسجل لدى دائرة الأراضي، جاهز للتسليم بحلول ديسمبر ٢٠٢٦."
    ),
    "proj-palmview": (
        "مجتمع شاطئي حصري على نخلة جميرا، مثالي للعائلات التي تقدر الهدوء والعافية والتعليم الراقي. "
        "يتميز بحديقة سبا ومسارات للركض وقرب من أفضل المدارس الدولية."
    ),
    "proj-downtown": (
        "حياة عصرية مدمجة في قلب وسط مدينة دبي، على بُعد خطوات من برج خليفة ودبي مول. "
        "خيارات استوديو وغرفة واحدة وغرفتين مع مساحات عمل مشتركة وصالة على السطح."
    ),
    "proj-jbr": (
        "حياة شاطئية نابضة بالحيوية في جي بي آر — العنوان الأكثر حيوية في دبي. "
        "محلات تجارية ونوادي شاطئية ومسبح لا متناهي على السطح وإمكانية الوصول المباشر للشاطئ."
    ),
    "proj-hills": (
        "مجتمع عائلي هادئ في دبي هيلز مع حدائق خضراء ومسارات دراجات "
        "وقرب من أفضل المدارس الدولية. يتميز بحديقة مركزية ونادٍ عائلي."
    ),
    "proj-creek": (
        "حياة ثقافية غنية على الواجهة المائية في خور دبي مع إطلالات على برج خور دبي الأيقوني. "
        "ملاذ للمبدعين ومحبي الطبيعة."
    ),
    "proj-sobha": (
        "مجتمع صحي في مدينة محمد بن راشد محاط بحدائق البحيرة وأجنحة التأمل ومسارات المشي العضوية. "
        "يتميز بمركز أيورفيدا ومسرح يوغا. مثالي للباحثين عن نمط حياة صحي."
    ),
    "proj-furjan": (
        "مجتمع رياضي ميسور التكلفة في الفرجان مليء بالمرافق للعائلات النشطة. "
        "ملعب كريكيت وملاعب كرة قدم ومضمار جري ومتصل بالمترو."
    ),
    "proj-difc": (
        "مساكن فاخرة في قلب مركز دبي المالي العالمي. "
        "امشِ إلى العمل، وتناول العشاء في مطاعم حائزة على نجمة ميشلان واسترخِ في صالة السيجار الخاصة."
    ),
    "proj-jvc": (
        "مجتمع عائلي ميسور التكلفة في قرية جميرا الدائرية مع ملاعب أطفال وحدائق مجتمعية "
        "ومسجد ومتاجر قريبة. رسوم خدمات منخفضة وعوائد إيجارية ممتازة."
    ),
    "proj-bluewaters": (
        "حياة جزيرية حصرية في بلو ووترز مع عين دبي كجار لك. "
        "وجهة ترفيهية فاخرة مع مطاعم راقية وسينما ونادي شاطئي خاص."
    ),
}


# ══════════════════════════════════════════════════════════
# Helper function
# ══════════════════════════════════════════════════════════

def t_project_name(project_id: str, language: str = "en", fallback: str = "") -> str:
    """Get project name in the requested language."""
    if language == "ar":
        return PROJECT_NAMES_AR.get(project_id, fallback)
    return fallback  # English — use original DB name


def t_area(area: str, language: str = "en") -> str:
    """Get area name in the requested language."""
    if language == "ar":
        return AREA_NAMES_AR.get(area, area)
    return area


def t_unit_type(unit_type: str, language: str = "en") -> str:
    """Get unit type in the requested language."""
    if language == "ar":
        return UNIT_TYPES_AR.get(unit_type, unit_type)
    return unit_type


def t_highlight(highlight: str, language: str = "en") -> str:
    """Get highlight/amenity text in the requested language."""
    if language == "ar":
        return HIGHLIGHTS_AR.get(highlight, highlight)
    return highlight


def t_highlights_list(highlights: list, language: str = "en") -> list:
    """Translate a list of highlights."""
    if language == "ar":
        return [HIGHLIGHTS_AR.get(h, h) for h in highlights]
    return highlights


def t_project_description(project_id: str, language: str = "en", fallback: str = "") -> str:
    """Get project description in the requested language."""
    if language == "ar":
        return PROJECT_DESCRIPTIONS_AR.get(project_id, fallback)
    return fallback


def t_project_tagline(project_id: str, language: str = "en", fallback: str = "") -> str:
    """Get project tagline in the requested language."""
    if language == "ar":
        return PROJECT_TAGLINES_AR.get(project_id, fallback)
    return fallback
