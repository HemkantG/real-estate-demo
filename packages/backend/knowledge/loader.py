"""
Knowledge Base Loader — Seeds the vector store with Dubai project knowledge
"""

from loguru import logger
from knowledge.vector_store import add_documents, get_chroma_collection


KB_DOCUMENTS = [
    # Marina Heights Residences
    {
        "text": "Marina Heights Residences is an ultra-luxury waterfront residential project in Dubai Marina by Azure Developments (25+ years experience). DLD Registration Number DLD-2024-045678. It features 4 iconic towers: Azure (45 floors), Breeze (45 floors), Coral (38 floors), and Diamond (38 floors) with a total of 480 units. Handover date: December 2026. The project offers 2BR (1200-1350 sqft, AED 1.2M-2M), 3BR (1800-2200 sqft, AED 2.2M-4.2M), 4BR (3200-3800 sqft, AED 4.5M-8M), and Penthouse (6500 sqft, AED 10M-15M) configurations.",
        "metadata": {"project": "marina_heights", "topic": "overview"},
    },
    {
        "text": "Marina Heights Residences Amenities: Infinity pool with Arabian Gulf views, rooftop tennis court, padel court, state-of-the-art gymnasium, 15,000 sqft residents' club, children's play area, meditation & yoga studio, EV charging stations, marina promenade jogging track, cinema room, BBQ terrace, private marina berth access, concierge service, smart home automation, high-speed elevators (4 per tower), full power backup, and 24/7 security with CCTV.",
        "metadata": {"project": "marina_heights", "topic": "amenities"},
    },
    {
        "text": "Marina Heights Residences Payment Plans: 1) Construction Linked Plan — 10% on booking, then payments linked to construction milestones. 2) Down Payment Plan — Pay 50% upfront and get 5% discount on total price. 3) Flexi Plan — Pay 30% upfront, balance at handover, 3% discount. Mortgage available through major UAE banks (Emirates NBD, ADCB, Mashreq, DIB). Monthly installment starts at approximately AED 8,500/month for 2BR with 75% LTV at 4.5% interest. Dubai Land Department (DLD) registration fee of 4% applies. Service charges approximately AED 18/sqft annually.",
        "metadata": {"project": "marina_heights", "topic": "payment"},
    },
    {
        "text": "Marina Heights Residences Location Advantages: Located in Dubai Marina — one of the world's most iconic waterfront communities. 2 minutes walk from JBR Beach and The Walk. 5 minutes from Dubai Marina Mall. 10 minutes from Emirates Golf Club. 15 minutes from Mall of the Emirates. 25 minutes from Dubai International Airport via Sheikh Zayed Road. Adjacent to Dubai Marina Metro Station. Near top schools: GEMS Wellington International (5 min), Dubai British School (8 min). Near hospitals: Mediclinic Parkview (10 min), Saudi German Hospital (7 min). Walking distance to over 200 restaurants and cafes.",
        "metadata": {"project": "marina_heights", "topic": "location"},
    },
    # Palm Oasis Residences
    {
        "text": "Palm Oasis Residences is an exclusive beachfront residential community on Palm Jumeirah by Nakheel Living. DLD Registration DLD-2024-098765. It has 3 towers: Sunrise (22 floors), Sunset (22 floors), and Lagoon (16 floors) with 320 total units. Handover: June 2027. Configurations: 1BR (850 sqft, AED 950K-1.4M), 2BR (1300-1450 sqft, AED 1.5M-2.5M), 3BR (2100-2300 sqft, AED 2.8M-5M), 4BR (3500 sqft, AED 5M-8.5M). USP: Private beach, island lifestyle with the iconic Dubai skyline as your backdrop, spa & wellness center.",
        "metadata": {"project": "palm_oasis", "topic": "overview"},
    },
    {
        "text": "Palm Oasis Residences Amenities: Spa & wellness center (8000 sqft), private beach access, jogging and cycling track (1.5 km), kids adventure zone, senior relaxation garden, tennis court, community garden, library and reading room, amphitheatre for events, covered car parking, temperature-controlled pool, outdoor yoga deck, BBQ areas, pet-friendly zones. The project emphasizes family wellness and beachfront living.",
        "metadata": {"project": "palm_oasis", "topic": "amenities"},
    },
    {
        "text": "Palm Oasis Residences is perfect for families. Located on Palm Jumeirah, it's close to GEMS Wellington Academy (4 km), Kings School Al Barsha (8 km), and Emirates International School (6 km). Nakheel Mall is 3 km away. Aquaventure Waterpark is 2 km away. Mediclinic Parkview Hospital is 8 km away. Palm Jumeirah is known for its exclusive island lifestyle while being just 20 minutes from Dubai Marina and 30 minutes from Downtown Dubai via the monorail and Sheikh Zayed Road.",
        "metadata": {"project": "palm_oasis", "topic": "location"},
    },
    # Downtown Edge Towers
    {
        "text": "Downtown Edge Towers is a modern compact living project at the heart of Downtown Dubai by Emaar Urban. DLD Registration DLD-2024-054321. 3 towers: Boulevard (35 floors), Skyline (35 floors), Vista (28 floors) with 600 units. Handover: March 2026. Configurations: Studio (450 sqft, AED 750K-1.1M), 1BR (700-780 sqft, AED 950K-1.6M), 2BR (1100-1250 sqft, AED 1.5M-2.8M), 3BR (1800 sqft, AED 2.5M-4.5M). Designed for ambitious professionals — steps from Burj Khalifa and Dubai Mall with co-working spaces and rooftop lounge.",
        "metadata": {"project": "downtown_edge", "topic": "overview"},
    },
    {
        "text": "Downtown Edge Towers Amenities: Co-working space (3000 sqft) with high-speed WiFi, rooftop lounge with Burj Khalifa views, padel court, table tennis room, fitness studio, pet-friendly park, gaming lounge with latest consoles, smart lockers, EV charging, bicycle parking. Steps from Dubai Mall, Dubai Fountain, and Burj Khalifa. Walking distance from Dubai Opera and Souk Al Bahar.",
        "metadata": {"project": "downtown_edge", "topic": "amenities"},
    },
    # FAQ
    {
        "text": "Frequently Asked Questions: Q: Is mortgage available? A: Yes, pre-approved by Emirates NBD, ADCB, Mashreq Bank, Dubai Islamic Bank and more. Q: What is DLD registration? A: Dubai Land Department registration is mandatory — 4% of property value as transfer fee. Q: Can I visit the site? A: Yes! Book a free site visit with our expert sales consultants. We offer site visits, video calls, and phone consultations. Q: What about visa benefits? A: Properties above AED 750,000 qualify for a 2-year residence visa; above AED 2M qualifies for a 10-year Golden Visa. Q: Are there any hidden charges? A: No hidden charges. Price includes all development charges. Additional: 4% DLD fee, service charges, and Oqood registration for off-plan. Q: What is the rental yield? A: Dubai Marina averages 6-7% yield, Downtown 5-6%, Palm Jumeirah 5-6%.",
        "metadata": {"project": "general", "topic": "faq"},
    },

    # ─── JBR Beach Walk Residences ───
    {
        "text": "JBR Beach Walk Residences is a vibrant beachfront community in Jumeirah Beach Residence by Meraas Living. It features 3 towers: Surf (30 floors), Sand (30 floors), and Shore (25 floors). Handover: September 2026. Unit configurations: Studio (400 sqft, AED 650K-950K), 1BR (750 sqft, AED 900K-1.4M), 2BR (1150 sqft, AED 1.3M-2.1M). JBR is Dubai's most social beachfront — walk to restaurants, beach clubs, and The Walk.",
        "metadata": {"project": "jbr_beach_walk", "topic": "overview"},
    },
    {
        "text": "JBR Beach Walk Residences Amenities: Direct beach access, infinity pool, outdoor yoga deck, bicycle track, co-working lounge, rooftop BBQ terrace, pet park, smart gym. The Walk at JBR — over 300 restaurants, cafes and shops — is at your doorstep. 5 minutes from Dubai Marina Mall, 10 minutes from Mall of the Emirates, near Dubai Marina Metro.",
        "metadata": {"project": "jbr_beach_walk", "topic": "amenities"},
    },

    # ─── Dubai Hills Grove ───
    {
        "text": "Dubai Hills Grove is a family-focused green community in Dubai Hills Estate by Emaar Living. 2 towers: Elm (20 floors) and Oak (20 floors). Handover: December 2026. Configurations: 2BR (1250 sqft, AED 1.4M-2.2M), 3BR (1900 sqft, AED 2.3M-3.5M), 4BR (3200 sqft, AED 3.8M-6M). Surrounded by parks, international schools, and the Dubai Hills Golf Course.",
        "metadata": {"project": "dubai_hills_grove", "topic": "overview"},
    },
    {
        "text": "Dubai Hills Grove Amenities: Central park with jogging trails, kids adventure playground, Olympic swimming pool, tennis courts, cricket net, community mosque, organic garden, amphitheatre. Near GEMS Wellington Academy (3 min), Kings School (5 min), Dubai Hills Mall (2 min), Mediclinic Parkview Hospital (5 min). Access via Al Khail Road and Umm Suqeim Road.",
        "metadata": {"project": "dubai_hills_grove", "topic": "amenities"},
    },

    # ─── Creek Harbour Vista ───
    {
        "text": "Creek Harbour Vista is a waterfront cultural-living community in Dubai Creek Harbour by Emaar Creek. 3 towers: Heritage (35 floors), Culture (35 floors), and Horizon (28 floors). Handover: March 2027. Configurations: 1BR (780 sqft, AED 1.1M-1.7M), 2BR (1200 sqft, AED 1.6M-2.6M), 3BR (1850 sqft, AED 2.5M-4.2M). Facing Dubai Creek Tower with Old Dubai cultural heritage nearby.",
        "metadata": {"project": "creek_harbour_vista", "topic": "overview"},
    },
    {
        "text": "Creek Harbour Vista Amenities: Creek-facing promenade, cultural art gallery, rooftop observatory, swimming pool, yoga studio, cricket viewing lounge, children's learning center, landscaped gardens. Near Dubai Creek Park (1 km), Gold Souk and Spice Souk (10 min), Al Maktoum International Airport (15 min), Ras Al Khor Wildlife Sanctuary.",
        "metadata": {"project": "creek_harbour_vista", "topic": "amenities"},
    },

    # ─── Sobha Hartland Sanctuary ───
    {
        "text": "Sobha Hartland Sanctuary is a wellness-focused residential community in Sobha Hartland (MBR City) by Sobha Realty. 2 towers: Zen (25 floors) and Lotus (25 floors). Handover: June 2027. Configurations: 1BR (800 sqft, AED 1.2M-1.8M), 2BR (1250 sqft, AED 1.7M-2.8M), 3BR (1900 sqft, AED 2.8M-4.5M). Designed around holistic wellness with Ayurveda spa, meditation gardens, and nature trails.",
        "metadata": {"project": "sobha_hartland_sanctuary", "topic": "overview"},
    },
    {
        "text": "Sobha Hartland Sanctuary Amenities: Ayurveda wellness center, meditation garden, nature walking trail, organic community farm, swimming pool, yoga studio, temple nearby (Hindu temple 2 km, Sikh Gurdwara 3 km), cricket ground (2 km), international school within estate, Meydan Racecourse 5 min drive.",
        "metadata": {"project": "sobha_hartland_sanctuary", "topic": "amenities"},
    },

    # ─── Al Furjan Active Living ───
    {
        "text": "Al Furjan Active Living is an affordable sports-oriented community in Al Furjan by Nakheel Active. 3 towers: Sprint (18 floors), Marathon (18 floors), and Champion (15 floors). Handover: September 2026. Configurations: Studio (380 sqft, AED 400K-600K), 1BR (680 sqft, AED 550K-850K), 2BR (1050 sqft, AED 750K-1.2M), 3BR (1500 sqft, AED 1.0M-1.6M). Best value in Dubai with football pitches, cricket grounds, and cycling tracks at your doorstep.",
        "metadata": {"project": "al_furjan_active", "topic": "overview"},
    },
    {
        "text": "Al Furjan Active Living Amenities: Full-size football pitch, cricket ground with nets, 2 km cycling track, outdoor gym, swimming pool, basketball court, children's play area, community mosque, retail pavilion. Near Ibn Battuta Mall (5 min), Discovery Gardens Metro (3 min), Jebel Ali Free Zone (10 min). Affordable and sport-focused for active lifestyles.",
        "metadata": {"project": "al_furjan_active", "topic": "amenities"},
    },

    # ─── DIFC Living ───
    {
        "text": "DIFC Living is a premium business-district residence in Dubai International Financial Centre by DIFC Investments. 2 towers: Capital (40 floors) and Equity (35 floors). Handover: December 2026. Configurations: 1BR (800 sqft, AED 1.8M-2.8M), 2BR (1300 sqft, AED 2.5M-4.0M), 3BR (2100 sqft, AED 4.0M-7.0M), Penthouse (5000 sqft, AED 12M-18M). Walk to work in the financial district with Gate Avenue luxury retail.",
        "metadata": {"project": "difc_living", "topic": "overview"},
    },
    {
        "text": "DIFC Living Amenities: Business center with meeting rooms, rooftop lounge, cigar lounge, wine cellar, infinity pool, smart gym, valet parking, concierge service. Gate Avenue (100+ restaurants & boutiques) is connected. Near Burj Khalifa (5 min), Dubai Mall (5 min), World Trade Centre Metro (2 min walk), DIFC Courts, Emirates Towers.",
        "metadata": {"project": "difc_living", "topic": "amenities"},
    },

    # ─── JVC Oasis ───
    {
        "text": "JVC Oasis is a budget-friendly family community in Jumeirah Village Circle by JVC Developments. 3 towers: Garden (14 floors), Spring (14 floors), and Bloom (12 floors). Handover: June 2026. Configurations: Studio (350 sqft, AED 350K-500K), 1BR (600 sqft, AED 450K-700K), 2BR (950 sqft, AED 650K-1.0M), 3BR (1350 sqft, AED 850K-1.3M). Unbeatable value for first-time buyers and young families in Dubai.",
        "metadata": {"project": "jvc_oasis", "topic": "overview"},
    },
    {
        "text": "JVC Oasis Amenities: Community park, swimming pool, children's playground, gym, BBQ area, retail shops within complex, mosque within walking distance. JSS International School (2 min), NMC Hospital (5 min), Circle Mall (3 min), Al Khail Road and Hessa Street access. JVC offers 7-8% rental yield — one of the highest in Dubai.",
        "metadata": {"project": "jvc_oasis", "topic": "amenities"},
    },

    # ─── Bluewaters Living ───
    {
        "text": "Bluewaters Living is an ultra-luxury island residence on Bluewaters Island by Meraas Premium. 2 towers: Sapphire (22 floors) and Pearl (22 floors). Handover: March 2027. Configurations: 2BR (1350 sqft, AED 2.8M-4.5M), 3BR (2100 sqft, AED 4.5M-7.5M), 4BR (3500 sqft, AED 7.0M-12M), Penthouse (6000 sqft, AED 14M-22M). Home to Ain Dubai (world's largest Ferris wheel), exclusive island lifestyle with five-star dining and entertainment.",
        "metadata": {"project": "bluewaters_living", "topic": "overview"},
    },
    {
        "text": "Bluewaters Living Amenities: Private beach, Ain Dubai views, resort-style pool, luxury spa, celebrity chef restaurants, outdoor cinema, water sports center, cycling track, concierge, valet. Connected to JBR via pedestrian bridge. 5 minutes from Dubai Marina, 15 min from Mall of the Emirates, 30 min from DXB Airport.",
        "metadata": {"project": "bluewaters_living", "topic": "amenities"},
    },
]


def initialize_knowledge_base():
    """Load all knowledge documents into ChromaDB"""
    collection = get_chroma_collection()
    if collection is None:
        logger.warning("⚠️ ChromaDB not available, skipping KB init")
        return

    if collection.count() > 0:
        logger.info(f"📚 KB already loaded ({collection.count()} docs)")
        return

    texts = [d["text"] for d in KB_DOCUMENTS]
    metadatas = [d["metadata"] for d in KB_DOCUMENTS]
    ids = [f"kb-{i}" for i in range(len(KB_DOCUMENTS))]

    add_documents(texts, metadatas, ids)
    logger.info(f"📚 Knowledge base initialized with {len(texts)} documents")
