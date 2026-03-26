"""Seed database with exhibition-quality demo data — Dubai Real Estate"""

import asyncio
from datetime import date, time, timedelta, datetime
from db.database import async_session
from db.models import (
    Project, Tower, Unit, ProjectAmenity, NearbyPlace,
    SalesAgent, TimeSlot, Lead
)
from sqlalchemy import select, func
from loguru import logger


async def seed_database():
    """Seed all tables if empty"""
    async with async_session() as db:
        count = await db.scalar(select(func.count()).select_from(Project))
        if count and count > 0:
            logger.info("📦 Database already seeded, skipping")
            return

        logger.info("🌱 Seeding database with Dubai demo data...")

        # ========== PROJECTS ==========
        projects = [
            Project(
                id="proj-marina",
                name="Marina Heights Residences",
                slug="marina-heights-residences",
                developer="Azure Developments",
                description="Ultra-luxury waterfront living in Dubai Marina with breathtaking views of the Arabian Gulf. 4 iconic towers featuring infinity pools, world-class amenities including a private marina berth, rooftop tennis courts, and a 15,000 sqft residents' club. DLD registered, handover ready by December 2026.",
                tagline="Where Luxury Meets the Sea",
                address="Al Marsa Street, Dubai Marina",
                city="Dubai",
                state="Dubai",
                pincode="00000",
                latitude=25.0805,
                longitude=55.1403,
                rera_number="DLD-2024-045678",
                status="active",
                possession_date="December 2026",
                total_units=480,
                price_min=1200.0,
                price_max=15000.0,
                hero_image="/images/marina-hero.jpg",
                gallery_images=["/images/marina-1.jpg", "/images/marina-2.jpg", "/images/marina-3.jpg", "/images/marina-pool.jpg"],
                highlights=["Infinity Pool", "Rooftop Tennis Court", "Private Marina Berth", "EV Charging", "Smart Home Ready", "24/7 Security & Concierge"],
            ),
            Project(
                id="proj-palmview",
                name="Palm Oasis Residences",
                slug="palm-oasis-residences",
                developer="Nakheel Living",
                description="An exclusive beachfront community on Palm Jumeirah, perfect for families who value serenity, wellness, and world-class education nearby. Features a dedicated spa garden, jogging tracks through landscaped gardens, and proximity to top international schools.",
                tagline="Island Living, Elevated",
                address="Frond D, Palm Jumeirah",
                city="Dubai",
                state="Dubai",
                pincode="00000",
                latitude=25.1124,
                longitude=55.1390,
                rera_number="DLD-2024-098765",
                status="active",
                possession_date="June 2027",
                total_units=320,
                price_min=950.0,
                price_max=8500.0,
                hero_image="/images/palmview-hero.jpg",
                gallery_images=["/images/palmview-1.jpg", "/images/palmview-2.jpg", "/images/palmview-garden.jpg"],
                highlights=["Private Beach", "Spa & Wellness Center", "Jogging Track", "Kids Adventure Zone", "Senior Relaxation Area", "Community Garden"],
            ),
            Project(
                id="proj-downtown",
                name="Downtown Edge Towers",
                slug="downtown-edge-towers",
                developer="Emaar Urban",
                description="Modern compact living at the heart of Downtown Dubai, steps from Burj Khalifa and Dubai Mall. Studio, 1BR, and 2BR options with co-working spaces, rooftop lounge, and premium sports facilities. Designed for ambitious young professionals.",
                tagline="Live at the Center of Everything",
                address="Mohammed Bin Rashid Boulevard, Downtown Dubai",
                city="Dubai",
                state="Dubai",
                pincode="00000",
                latitude=25.1972,
                longitude=55.2744,
                rera_number="DLD-2024-054321",
                status="active",
                possession_date="March 2026",
                total_units=600,
                price_min=750.0,
                price_max=4500.0,
                hero_image="/images/downtown-hero.jpg",
                gallery_images=["/images/downtown-1.jpg", "/images/downtown-2.jpg"],
                highlights=["Co-working Space", "Rooftop Lounge", "Padel Court", "Indoor Games", "EV Charging", "Pet Friendly"],
            ),
            # ── New Projects ──
            Project(
                id="proj-jbr",
                name="JBR Beach Walk Residences",
                slug="jbr-beach-walk-residences",
                developer="Meraas Living",
                description="Vibrant beachfront living on JBR — Dubai's most social address. Ground-floor retail, beach clubs, rooftop infinity pool, party lounge, and direct beach access. Steps from nightlife, dining, and water sports. Perfect for young professionals and social couples who want energy and the beach at their doorstep.",
                tagline="Where the City Meets the Shore",
                address="The Walk, Jumeirah Beach Residence",
                city="Dubai",
                state="Dubai",
                pincode="00000",
                latitude=25.0780,
                longitude=55.1340,
                rera_number="DLD-2024-067890",
                status="active",
                possession_date="September 2026",
                total_units=320,
                price_min=850.0,
                price_max=5000.0,
                hero_image="/images/jbr-hero.jpg",
                gallery_images=["/images/jbr-1.jpg", "/images/jbr-2.jpg"],
                highlights=["Beach Access", "Rooftop Infinity Pool", "Party Lounge", "Water Sports Hub", "Retail Promenade", "Valet Parking"],
            ),
            Project(
                id="proj-hills",
                name="Dubai Hills Grove",
                slug="dubai-hills-grove",
                developer="Emaar Properties",
                description="Serene family-focused community in Dubai Hills Estate with lush green parks, cycling paths, and close proximity to top international schools. Features a central park with jogging trails, a family clubhouse, cricket nets, and outdoor yoga lawns. Designed for families who value nature, education, and a quiet neighbourhood with excellent connectivity.",
                tagline="Where Families Thrive",
                address="Dubai Hills Estate, Al Khail Road",
                city="Dubai",
                state="Dubai",
                pincode="00000",
                latitude=25.1000,
                longitude=55.2430,
                rera_number="DLD-2024-078901",
                status="active",
                possession_date="December 2026",
                total_units=440,
                price_min=900.0,
                price_max=6000.0,
                hero_image="/images/hills-hero.jpg",
                gallery_images=["/images/hills-1.jpg", "/images/hills-2.jpg"],
                highlights=["Central Park", "Cycling Tracks", "Family Clubhouse", "Cricket Nets", "Yoga Lawn", "Near Top Schools"],
            ),
            Project(
                id="proj-creek",
                name="Creek Harbour Vista",
                slug="creek-harbour-vista",
                developer="Emaar Waterfront",
                description="Culturally rich waterfront living at Dubai Creek Harbour with views of the iconic Creek Tower. Kayak straight from your doorstep, visit the weekend art market, or stroll through the Ras Al Khor bird sanctuary nearby. A haven for creatives, nature lovers, and couples who enjoy a quieter, cultured lifestyle away from the downtown buzz.",
                tagline="Art, Nature, Waterfront",
                address="Dubai Creek Harbour, Ras Al Khor",
                city="Dubai",
                state="Dubai",
                pincode="00000",
                latitude=25.1850,
                longitude=55.3450,
                rera_number="DLD-2024-089012",
                status="active",
                possession_date="March 2027",
                total_units=360,
                price_min=800.0,
                price_max=5500.0,
                hero_image="/images/creek-hero.jpg",
                gallery_images=["/images/creek-1.jpg", "/images/creek-2.jpg"],
                highlights=["Kayak Launch", "Art Market", "Bird Sanctuary Views", "Waterfront Promenade", "Cycle Path", "Community Library"],
            ),
            Project(
                id="proj-sobha",
                name="Sobha Hartland Sanctuary",
                slug="sobha-hartland-sanctuary",
                developer="Sobha Realty",
                description="Wellness-first community in MBR City surrounded by lagoon gardens, meditation pavilions, and organic walking trails. Features a world-class spa, silent retreat zones, ayurvedic wellness center, and yoga amphitheatre. Ideal for spiritual seekers, wellness enthusiasts, and health-conscious families who want to live mindfully — with temples, mosques, and meditation centers within easy reach.",
                tagline="Live Mindfully",
                address="Sobha Hartland, Mohammed Bin Rashid City",
                city="Dubai",
                state="Dubai",
                pincode="00000",
                latitude=25.1750,
                longitude=55.3100,
                rera_number="DLD-2024-090123",
                status="active",
                possession_date="June 2027",
                total_units=280,
                price_min=950.0,
                price_max=7000.0,
                hero_image="/images/sobha-hero.jpg",
                gallery_images=["/images/sobha-1.jpg", "/images/sobha-2.jpg"],
                highlights=["Lagoon Gardens", "Meditation Pavilion", "Ayurvedic Center", "Yoga Amphitheatre", "Organic Trail", "Silent Retreat Zone"],
            ),
            Project(
                id="proj-furjan",
                name="Al Furjan Active Living",
                slug="al-furjan-active-living",
                developer="Nakheel Communities",
                description="Affordable sports-first community in Al Furjan packed with facilities for active families. Full-size cricket ground, football pitches, dedicated running track, basketball courts, and a community sports club. Close to Ibn Battuta Mall and well-connected by metro. Great value for money for large families who play sports and want space without the luxury premium.",
                tagline="Play More, Pay Less",
                address="Al Furjan, Jebel Ali",
                city="Dubai",
                state="Dubai",
                pincode="00000",
                latitude=25.0200,
                longitude=55.1500,
                rera_number="DLD-2024-101234",
                status="active",
                possession_date="September 2026",
                total_units=500,
                price_min=550.0,
                price_max=3000.0,
                hero_image="/images/furjan-hero.jpg",
                gallery_images=["/images/furjan-1.jpg", "/images/furjan-2.jpg"],
                highlights=["Cricket Ground", "Football Pitch", "Running Track", "Basketball Court", "Community Sports Club", "Metro Connected"],
            ),
            Project(
                id="proj-difc",
                name="DIFC Living Residences",
                slug="difc-living-residences",
                developer="Brookfield DIFC",
                description="Ultra-premium residences in the financial heart of Dubai — DIFC. Walk to work, dine at Gate Avenue's Michelin-starred restaurants, and unwind at a private rooftop cigar lounge. Co-working suites, concierge banking, and a business centre within the building. Designed exclusively for finance professionals, investors, and executives who value prestige and proximity to the business district.",
                tagline="Work. Invest. Live.",
                address="Gate Avenue, DIFC",
                city="Dubai",
                state="Dubai",
                pincode="00000",
                latitude=25.2100,
                longitude=55.2800,
                rera_number="DLD-2024-112345",
                status="active",
                possession_date="March 2026",
                total_units=200,
                price_min=1500.0,
                price_max=12000.0,
                hero_image="/images/difc-hero.jpg",
                gallery_images=["/images/difc-1.jpg", "/images/difc-2.jpg"],
                highlights=["Walk to DIFC", "Concierge Banking", "Cigar Lounge", "Business Centre", "Fine Dining", "Valet Garage"],
            ),
            Project(
                id="proj-jvc",
                name="Jumeirah Village Oasis",
                slug="jumeirah-village-oasis",
                developer="Nakheel Communities",
                description="Budget-friendly family community in JVC with playgrounds, community gardens, a mosque, and everyday conveniences like supermarkets and clinics within walking distance. Low service charges, spacious layouts, and a strong community feel. Ideal for first-time buyers, young families on a budget, and expats looking for affordable comfort with easy access to schools and grocery stores.",
                tagline="Community First, Always",
                address="District 12, Jumeirah Village Circle",
                city="Dubai",
                state="Dubai",
                pincode="00000",
                latitude=25.0650,
                longitude=55.2100,
                rera_number="DLD-2024-123456",
                status="active",
                possession_date="June 2026",
                total_units=380,
                price_min=450.0,
                price_max=2200.0,
                hero_image="/images/jvc-hero.jpg",
                gallery_images=["/images/jvc-1.jpg", "/images/jvc-2.jpg"],
                highlights=["Low Service Charges", "Community Mosque", "Playground", "Supermarket Nearby", "Spacious Layouts", "Pet Friendly"],
            ),
            Project(
                id="proj-bluewaters",
                name="Bluewaters Living",
                slug="bluewaters-living",
                developer="Meraas Island",
                description="Exclusive island living on Bluewaters with Ain Dubai as your neighbour. Luxury entertainment destination with upscale dining, cinema, boutique shopping, and a private residents-only beach club. Connected to JBR by a pedestrian bridge. For affluent couples and entertainers who want a resort lifestyle year-round — not a home, a permanent vacation.",
                tagline="Island Life, Every Day",
                address="Bluewaters Island",
                city="Dubai",
                state="Dubai",
                pincode="00000",
                latitude=25.0790,
                longitude=55.1220,
                rera_number="DLD-2024-134567",
                status="active",
                possession_date="Ready to Move In",
                total_units=220,
                price_min=1800.0,
                price_max=10000.0,
                hero_image="/images/bluewaters-hero.jpg",
                gallery_images=["/images/bluewaters-1.jpg", "/images/bluewaters-2.jpg"],
                highlights=["Ain Dubai Views", "Beach Club", "Cinema", "Boutique Shopping", "Pedestrian Bridge to JBR", "Resort Lifestyle"],
            ),
        ]
        db.add_all(projects)

        # ========== TOWERS ==========
        towers = [
            Tower(id="twr-m-a", project_id="proj-marina", name="Azure", total_floors=45, units_per_floor=4),
            Tower(id="twr-m-b", project_id="proj-marina", name="Breeze", total_floors=45, units_per_floor=4),
            Tower(id="twr-m-c", project_id="proj-marina", name="Coral", total_floors=38, units_per_floor=4),
            Tower(id="twr-m-d", project_id="proj-marina", name="Diamond", total_floors=38, units_per_floor=2),
            Tower(id="twr-p-a", project_id="proj-palmview", name="Sunrise", total_floors=22, units_per_floor=4),
            Tower(id="twr-p-b", project_id="proj-palmview", name="Sunset", total_floors=22, units_per_floor=4),
            Tower(id="twr-p-c", project_id="proj-palmview", name="Lagoon", total_floors=16, units_per_floor=6),
            Tower(id="twr-d-a", project_id="proj-downtown", name="Boulevard", total_floors=35, units_per_floor=8),
            Tower(id="twr-d-b", project_id="proj-downtown", name="Skyline", total_floors=35, units_per_floor=8),
            Tower(id="twr-d-c", project_id="proj-downtown", name="Vista", total_floors=28, units_per_floor=6),
            # JBR Beach Walk
            Tower(id="twr-j-a", project_id="proj-jbr", name="Shore", total_floors=30, units_per_floor=6),
            Tower(id="twr-j-b", project_id="proj-jbr", name="Surf", total_floors=30, units_per_floor=6),
            Tower(id="twr-j-c", project_id="proj-jbr", name="Wave", total_floors=25, units_per_floor=4),
            # Dubai Hills Grove
            Tower(id="twr-h-a", project_id="proj-hills", name="Elm", total_floors=20, units_per_floor=6),
            Tower(id="twr-h-b", project_id="proj-hills", name="Oak", total_floors=20, units_per_floor=6),
            Tower(id="twr-h-c", project_id="proj-hills", name="Maple", total_floors=16, units_per_floor=4),
            # Creek Harbour Vista
            Tower(id="twr-c-a", project_id="proj-creek", name="Heron", total_floors=25, units_per_floor=6),
            Tower(id="twr-c-b", project_id="proj-creek", name="Flamingo", total_floors=25, units_per_floor=6),
            # Sobha Hartland Sanctuary
            Tower(id="twr-s-a", project_id="proj-sobha", name="Lotus", total_floors=22, units_per_floor=4),
            Tower(id="twr-s-b", project_id="proj-sobha", name="Serenity", total_floors=22, units_per_floor=4),
            # Al Furjan Active Living
            Tower(id="twr-f-a", project_id="proj-furjan", name="Sprint", total_floors=18, units_per_floor=8),
            Tower(id="twr-f-b", project_id="proj-furjan", name="Stride", total_floors=18, units_per_floor=8),
            Tower(id="twr-f-c", project_id="proj-furjan", name="Rally", total_floors=14, units_per_floor=6),
            # DIFC Living
            Tower(id="twr-di-a", project_id="proj-difc", name="The Gate", total_floors=40, units_per_floor=4),
            Tower(id="twr-di-b", project_id="proj-difc", name="The Vault", total_floors=35, units_per_floor=4),
            # JVC Oasis
            Tower(id="twr-jv-a", project_id="proj-jvc", name="Garden", total_floors=12, units_per_floor=8),
            Tower(id="twr-jv-b", project_id="proj-jvc", name="Bloom", total_floors=12, units_per_floor=8),
            Tower(id="twr-jv-c", project_id="proj-jvc", name="Meadow", total_floors=10, units_per_floor=6),
            # Bluewaters Living
            Tower(id="twr-bw-a", project_id="proj-bluewaters", name="Azure", total_floors=30, units_per_floor=4),
            Tower(id="twr-bw-b", project_id="proj-bluewaters", name="Sapphire", total_floors=28, units_per_floor=4),
        ]
        db.add_all(towers)

        # ========== UNITS (prices in thousands AED, e.g., 1200 = AED 1,200,000) ==========
        units = []
        # Marina Heights — ultra-luxury (AED 1.2M - 15M)
        marina_configs = [
            ("2BR", 1200, 1200, 1800, "Azure"),
            ("2BR", 1350, 1350, 2000, "Breeze"),
            ("3BR", 1800, 2200, 3500, "Azure"),
            ("3BR", 2000, 2500, 3800, "Breeze"),
            ("3BR", 2200, 2800, 4200, "Coral"),
            ("4BR", 3200, 4500, 6500, "Coral"),
            ("4BR", 3800, 5500, 8000, "Diamond"),
            ("Penthouse", 6500, 10000, 15000, "Diamond"),
        ]
        unit_id = 1
        for utype, area, pmin, pmax, tower in marina_configs:
            for floor in range(5, 25):
                import random
                price = round(pmin + (pmax - pmin) * (floor / 45), 1)
                facing = ["Sea View", "Marina View", "City View", "Garden View"][floor % 4]
                units.append(Unit(
                    id=f"unit-m-{unit_id}",
                    project_id="proj-marina",
                    tower_name=tower,
                    floor=floor,
                    unit_number=f"{tower[0]}-{floor:02d}{unit_id % 4 + 1:02d}",
                    unit_type=utype,
                    carpet_area=area,
                    price=price,
                    price_per_sqft=round(price * 1000 / area),
                    facing=facing,
                    is_available=unit_id % 5 != 0,
                    features=["Miele Kitchen", "Italian Marble", "Smart Locks", "Floor-to-Ceiling Windows"] if "4BR" in utype or "Pent" in utype else ["Bosch Appliances", "Porcelain Tiles"],
                ))
                unit_id += 1

        # Palm Oasis — premium family (AED 950K - 8.5M)
        palm_configs = [
            ("1BR", 850, 950, 1400, "Sunrise"),
            ("2BR", 1300, 1500, 2200, "Sunrise"),
            ("2BR", 1450, 1600, 2500, "Sunset"),
            ("3BR", 2100, 2800, 4200, "Sunset"),
            ("3BR", 2300, 3200, 5000, "Lagoon"),
            ("4BR", 3500, 5000, 8500, "Lagoon"),
        ]
        for utype, area, pmin, pmax, tower in palm_configs:
            for floor in range(2, 14):
                price = round(pmin + (pmax - pmin) * (floor / 22), 1)
                facing = ["Beach View", "Garden View", "Sea View", "Lagoon View"][floor % 4]
                units.append(Unit(
                    id=f"unit-p-{unit_id}",
                    project_id="proj-palmview",
                    tower_name=tower,
                    floor=floor,
                    unit_number=f"{tower[0]}-{floor:02d}{unit_id % 4 + 1:02d}",
                    unit_type=utype,
                    carpet_area=area,
                    price=price,
                    price_per_sqft=round(price * 1000 / area),
                    facing=facing,
                    is_available=unit_id % 4 != 0,
                    features=["Hardwood Flooring", "Beach Access"] if "3BR" in utype or "4BR" in utype else ["Porcelain Tiles"],
                ))
                unit_id += 1

        # Downtown Edge — smart urban (AED 750K - 4.5M)
        dt_configs = [
            ("Studio", 450, 750, 1100, "Boulevard"),
            ("1BR", 700, 950, 1400, "Boulevard"),
            ("1BR", 780, 1000, 1600, "Skyline"),
            ("2BR", 1100, 1500, 2200, "Skyline"),
            ("2BR", 1250, 1700, 2800, "Vista"),
            ("3BR", 1800, 2500, 4500, "Vista"),
        ]
        for utype, area, pmin, pmax, tower in dt_configs:
            for floor in range(3, 20):
                price = round(pmin + (pmax - pmin) * (floor / 35), 1)
                facing = ["Burj Khalifa View", "City View"][floor % 2]
                units.append(Unit(
                    id=f"unit-d-{unit_id}",
                    project_id="proj-downtown",
                    tower_name=tower,
                    floor=floor,
                    unit_number=f"{tower[0]}-{floor:02d}{unit_id % 8 + 1:02d}",
                    unit_type=utype,
                    carpet_area=area,
                    price=price,
                    price_per_sqft=round(price * 1000 / area),
                    facing=facing,
                    is_available=unit_id % 3 != 0,
                    features=["Smart Home Kit", "Burj Khalifa View"] if "2BR" in utype else [],
                ))
                unit_id += 1

        # JBR Beach Walk — social beachfront (AED 850K - 5M)
        jbr_configs = [
            ("Studio", 500, 850, 1200, "Shore"),
            ("1BR", 750, 1100, 1800, "Shore"),
            ("1BR", 800, 1200, 1900, "Surf"),
            ("2BR", 1200, 1700, 2800, "Surf"),
            ("2BR", 1350, 1900, 3200, "Wave"),
            ("3BR", 2000, 3000, 5000, "Wave"),
        ]
        for utype, area, pmin, pmax, tower in jbr_configs:
            for floor in range(3, 18):
                price = round(pmin + (pmax - pmin) * (floor / 30), 1)
                facing = ["Beach View", "Marina View", "City View"][floor % 3]
                units.append(Unit(
                    id=f"unit-j-{unit_id}", project_id="proj-jbr", tower_name=tower,
                    floor=floor, unit_number=f"{tower[0]}-{floor:02d}{unit_id % 6 + 1:02d}",
                    unit_type=utype, carpet_area=area, price=price,
                    price_per_sqft=round(price * 1000 / area), facing=facing,
                    is_available=unit_id % 4 != 0,
                    features=["Beach Access", "Smart Lock"] if "2BR" in utype else [],
                ))
                unit_id += 1

        # Dubai Hills Grove — family nature (AED 900K - 6M)
        hills_configs = [
            ("1BR", 800, 900, 1300, "Elm"),
            ("2BR", 1250, 1400, 2200, "Elm"),
            ("2BR", 1350, 1500, 2500, "Oak"),
            ("3BR", 1900, 2200, 3800, "Oak"),
            ("3BR", 2100, 2500, 4200, "Maple"),
            ("4BR", 3200, 3800, 6000, "Maple"),
        ]
        for utype, area, pmin, pmax, tower in hills_configs:
            for floor in range(2, 14):
                price = round(pmin + (pmax - pmin) * (floor / 20), 1)
                facing = ["Park View", "Garden View", "Golf View", "City View"][floor % 4]
                units.append(Unit(
                    id=f"unit-h-{unit_id}", project_id="proj-hills", tower_name=tower,
                    floor=floor, unit_number=f"{tower[0]}-{floor:02d}{unit_id % 6 + 1:02d}",
                    unit_type=utype, carpet_area=area, price=price,
                    price_per_sqft=round(price * 1000 / area), facing=facing,
                    is_available=unit_id % 5 != 0,
                    features=["Park View", "Balcony Garden"] if "3BR" in utype or "4BR" in utype else [],
                ))
                unit_id += 1

        # Creek Harbour Vista — culture + waterfront (AED 800K - 5.5M)
        creek_configs = [
            ("Studio", 480, 800, 1100, "Heron"),
            ("1BR", 720, 1000, 1600, "Heron"),
            ("2BR", 1150, 1500, 2600, "Flamingo"),
            ("2BR", 1300, 1700, 3000, "Flamingo"),
            ("3BR", 1900, 2400, 4200, "Heron"),
            ("3BR", 2200, 3000, 5500, "Flamingo"),
        ]
        for utype, area, pmin, pmax, tower in creek_configs:
            for floor in range(3, 16):
                price = round(pmin + (pmax - pmin) * (floor / 25), 1)
                facing = ["Creek View", "Sanctuary View", "City View"][floor % 3]
                units.append(Unit(
                    id=f"unit-c-{unit_id}", project_id="proj-creek", tower_name=tower,
                    floor=floor, unit_number=f"{tower[0]}-{floor:02d}{unit_id % 6 + 1:02d}",
                    unit_type=utype, carpet_area=area, price=price,
                    price_per_sqft=round(price * 1000 / area), facing=facing,
                    is_available=unit_id % 4 != 0,
                    features=["Creek View", "Art-Deco Interiors"] if "3BR" in utype else [],
                ))
                unit_id += 1

        # Sobha Hartland Sanctuary — wellness (AED 950K - 7M)
        sobha_configs = [
            ("1BR", 850, 950, 1500, "Lotus"),
            ("2BR", 1300, 1600, 2800, "Lotus"),
            ("2BR", 1400, 1700, 3000, "Serenity"),
            ("3BR", 2000, 2500, 4500, "Serenity"),
            ("3BR", 2300, 3000, 5200, "Lotus"),
            ("4BR", 3500, 4500, 7000, "Serenity"),
        ]
        for utype, area, pmin, pmax, tower in sobha_configs:
            for floor in range(2, 14):
                price = round(pmin + (pmax - pmin) * (floor / 22), 1)
                facing = ["Lagoon View", "Garden View", "City View"][floor % 3]
                units.append(Unit(
                    id=f"unit-s-{unit_id}", project_id="proj-sobha", tower_name=tower,
                    floor=floor, unit_number=f"{tower[0]}-{floor:02d}{unit_id % 4 + 1:02d}",
                    unit_type=utype, carpet_area=area, price=price,
                    price_per_sqft=round(price * 1000 / area), facing=facing,
                    is_available=unit_id % 5 != 0,
                    features=["Lagoon Garden Access", "Wellness Amenities"] if "3BR" in utype or "4BR" in utype else [],
                ))
                unit_id += 1

        # Al Furjan Active Living — affordable sports (AED 550K - 3M)
        furjan_configs = [
            ("Studio", 400, 550, 800, "Sprint"),
            ("1BR", 650, 700, 1100, "Sprint"),
            ("1BR", 700, 750, 1200, "Stride"),
            ("2BR", 1050, 1000, 1800, "Stride"),
            ("3BR", 1700, 1600, 2500, "Rally"),
            ("3BR", 1900, 1800, 3000, "Rally"),
        ]
        for utype, area, pmin, pmax, tower in furjan_configs:
            for floor in range(2, 12):
                price = round(pmin + (pmax - pmin) * (floor / 18), 1)
                facing = ["Sports Ground View", "Community View", "Road View"][floor % 3]
                units.append(Unit(
                    id=f"unit-f-{unit_id}", project_id="proj-furjan", tower_name=tower,
                    floor=floor, unit_number=f"{tower[0]}-{floor:02d}{unit_id % 8 + 1:02d}",
                    unit_type=utype, carpet_area=area, price=price,
                    price_per_sqft=round(price * 1000 / area), facing=facing,
                    is_available=unit_id % 3 != 0,
                    features=["Sports Club Access"] if "2BR" in utype or "3BR" in utype else [],
                ))
                unit_id += 1

        # DIFC Living — premium finance (AED 1.5M - 12M)
        difc_configs = [
            ("1BR", 800, 1500, 2500, "The Gate"),
            ("2BR", 1250, 2200, 3800, "The Gate"),
            ("2BR", 1400, 2500, 4200, "The Vault"),
            ("3BR", 2100, 3500, 6500, "The Vault"),
            ("4BR", 3500, 6000, 9500, "The Gate"),
            ("Penthouse", 5500, 8000, 12000, "The Vault"),
        ]
        for utype, area, pmin, pmax, tower in difc_configs:
            for floor in range(5, 20):
                price = round(pmin + (pmax - pmin) * (floor / 40), 1)
                facing = ["DIFC View", "Zabeel View", "City View"][floor % 3]
                units.append(Unit(
                    id=f"unit-di-{unit_id}", project_id="proj-difc", tower_name=tower,
                    floor=floor, unit_number=f"{tower[0]}-{floor:02d}{unit_id % 4 + 1:02d}",
                    unit_type=utype, carpet_area=area, price=price,
                    price_per_sqft=round(price * 1000 / area), facing=facing,
                    is_available=unit_id % 4 != 0,
                    features=["Concierge Banking", "Business Lounge"] if "Pent" in utype or "4BR" in utype else ["Smart Home"],
                ))
                unit_id += 1

        # JVC Oasis — budget-friendly (AED 450K - 2.2M)
        jvc_configs = [
            ("Studio", 380, 450, 650, "Garden"),
            ("1BR", 600, 600, 950, "Garden"),
            ("1BR", 650, 650, 1000, "Bloom"),
            ("2BR", 950, 900, 1500, "Bloom"),
            ("2BR", 1050, 1000, 1700, "Meadow"),
            ("3BR", 1600, 1400, 2200, "Meadow"),
        ]
        for utype, area, pmin, pmax, tower in jvc_configs:
            for floor in range(1, 9):
                price = round(pmin + (pmax - pmin) * (floor / 12), 1)
                facing = ["Garden View", "Community View", "Pool View"][floor % 3]
                units.append(Unit(
                    id=f"unit-jv-{unit_id}", project_id="proj-jvc", tower_name=tower,
                    floor=floor, unit_number=f"{tower[0]}-{floor:02d}{unit_id % 8 + 1:02d}",
                    unit_type=utype, carpet_area=area, price=price,
                    price_per_sqft=round(price * 1000 / area), facing=facing,
                    is_available=unit_id % 3 != 0,
                    features=["Community Pool"] if "2BR" in utype else [],
                ))
                unit_id += 1

        # Bluewaters Living — luxury island (AED 1.8M - 10M)
        bw_configs = [
            ("1BR", 850, 1800, 2800, "Azure"),
            ("2BR", 1400, 2500, 4200, "Azure"),
            ("2BR", 1500, 2800, 4500, "Sapphire"),
            ("3BR", 2200, 3800, 6500, "Sapphire"),
            ("3BR", 2500, 4200, 7500, "Azure"),
            ("Penthouse", 5000, 7000, 10000, "Sapphire"),
        ]
        for utype, area, pmin, pmax, tower in bw_configs:
            for floor in range(5, 18):
                price = round(pmin + (pmax - pmin) * (floor / 30), 1)
                facing = ["Ain Dubai View", "Sea View", "JBR View"][floor % 3]
                units.append(Unit(
                    id=f"unit-bw-{unit_id}", project_id="proj-bluewaters", tower_name=tower,
                    floor=floor, unit_number=f"{tower[0]}-{floor:02d}{unit_id % 4 + 1:02d}",
                    unit_type=utype, carpet_area=area, price=price,
                    price_per_sqft=round(price * 1000 / area), facing=facing,
                    is_available=unit_id % 5 != 0,
                    features=["Ain Dubai Views", "Beach Club Access", "Designer Finishes"] if "Pent" in utype else ["Beach Club Access"],
                ))
                unit_id += 1

        db.add_all(units)

        # ========== PROJECT AMENITIES (internal) ==========
        project_amenities = [
            # Marina Heights
            ProjectAmenity(project_id="proj-marina", name="Infinity Pool with Gulf Views", category="sports", icon="🏊"),
            ProjectAmenity(project_id="proj-marina", name="Rooftop Tennis Court", category="sports", icon="🎾"),
            ProjectAmenity(project_id="proj-marina", name="Padel Court", category="sports", icon="🏓"),
            ProjectAmenity(project_id="proj-marina", name="State-of-the-Art Gymnasium", category="sports", icon="🏋️"),
            ProjectAmenity(project_id="proj-marina", name="15,000 sqft Residents' Club", category="leisure", icon="🏛️"),
            ProjectAmenity(project_id="proj-marina", name="Children's Play Area", category="education", icon="🎪"),
            ProjectAmenity(project_id="proj-marina", name="Meditation & Yoga Studio", category="spiritual", icon="🧘"),
            ProjectAmenity(project_id="proj-marina", name="EV Charging Stations", category="transport", icon="⚡"),
            ProjectAmenity(project_id="proj-marina", name="Marina Promenade Jogging Track", category="sports", icon="🏃"),
            ProjectAmenity(project_id="proj-marina", name="Cinema Room", category="leisure", icon="🎬"),
            # Palm Oasis
            ProjectAmenity(project_id="proj-palmview", name="Spa & Wellness Center", category="spiritual", icon="🧖"),
            ProjectAmenity(project_id="proj-palmview", name="Private Beach Access", category="leisure", icon="🏖️"),
            ProjectAmenity(project_id="proj-palmview", name="Jogging & Cycling Track", category="sports", icon="🚴"),
            ProjectAmenity(project_id="proj-palmview", name="Kids Adventure Zone", category="education", icon="🎢"),
            ProjectAmenity(project_id="proj-palmview", name="Senior Relaxation Garden", category="leisure", icon="🌺"),
            ProjectAmenity(project_id="proj-palmview", name="Tennis Court", category="sports", icon="🎾"),
            ProjectAmenity(project_id="proj-palmview", name="Community Garden", category="leisure", icon="🌿"),
            ProjectAmenity(project_id="proj-palmview", name="Library & Reading Room", category="education", icon="📚"),
            ProjectAmenity(project_id="proj-palmview", name="Amphitheatre", category="leisure", icon="🎭"),
            # Downtown Edge
            ProjectAmenity(project_id="proj-downtown", name="Co-Working Space", category="leisure", icon="💻"),
            ProjectAmenity(project_id="proj-downtown", name="Rooftop Lounge", category="leisure", icon="🍸"),
            ProjectAmenity(project_id="proj-downtown", name="Padel Court", category="sports", icon="🏓"),
            ProjectAmenity(project_id="proj-downtown", name="Table Tennis Room", category="sports", icon="🏓"),
            ProjectAmenity(project_id="proj-downtown", name="Fitness Studio", category="sports", icon="🏋️"),
            ProjectAmenity(project_id="proj-downtown", name="Pet Park", category="leisure", icon="🐕"),
            ProjectAmenity(project_id="proj-downtown", name="Gaming Lounge", category="leisure", icon="🎮"),
            # JBR Beach Walk
            ProjectAmenity(project_id="proj-jbr", name="Beach Access", category="leisure", icon="🏖️"),
            ProjectAmenity(project_id="proj-jbr", name="Rooftop Infinity Pool", category="sports", icon="🏊"),
            ProjectAmenity(project_id="proj-jbr", name="Party Lounge", category="leisure", icon="🎉"),
            ProjectAmenity(project_id="proj-jbr", name="Water Sports Desk", category="sports", icon="🏄"),
            ProjectAmenity(project_id="proj-jbr", name="Outdoor Gym", category="sports", icon="🏋️"),
            ProjectAmenity(project_id="proj-jbr", name="Retail Promenade", category="shopping", icon="🛍️"),
            # Dubai Hills Grove
            ProjectAmenity(project_id="proj-hills", name="Central Park & Jogging Trails", category="nature", icon="🌳"),
            ProjectAmenity(project_id="proj-hills", name="Cycling Tracks", category="sports", icon="🚴"),
            ProjectAmenity(project_id="proj-hills", name="Family Clubhouse", category="leisure", icon="🏠"),
            ProjectAmenity(project_id="proj-hills", name="Cricket Practice Nets", category="sports", icon="🏏"),
            ProjectAmenity(project_id="proj-hills", name="Outdoor Yoga Lawn", category="spiritual", icon="🧘"),
            ProjectAmenity(project_id="proj-hills", name="Children's Adventure Playground", category="education", icon="🎪"),
            ProjectAmenity(project_id="proj-hills", name="Community Swimming Pool", category="sports", icon="🏊"),
            # Creek Harbour Vista
            ProjectAmenity(project_id="proj-creek", name="Kayak Launch Point", category="sports", icon="🛶"),
            ProjectAmenity(project_id="proj-creek", name="Art Gallery Space", category="leisure", icon="🎨"),
            ProjectAmenity(project_id="proj-creek", name="Waterfront Promenade", category="nature", icon="🌊"),
            ProjectAmenity(project_id="proj-creek", name="Community Library", category="education", icon="📚"),
            ProjectAmenity(project_id="proj-creek", name="Cycle Path", category="sports", icon="🚴"),
            ProjectAmenity(project_id="proj-creek", name="Rooftop Terrace", category="leisure", icon="🌅"),
            # Sobha Hartland Sanctuary
            ProjectAmenity(project_id="proj-sobha", name="Lagoon Gardens", category="nature", icon="🌿"),
            ProjectAmenity(project_id="proj-sobha", name="Meditation Pavilion", category="spiritual", icon="🧘"),
            ProjectAmenity(project_id="proj-sobha", name="Ayurvedic Wellness Center", category="spiritual", icon="🌸"),
            ProjectAmenity(project_id="proj-sobha", name="Yoga Amphitheatre", category="spiritual", icon="🧘"),
            ProjectAmenity(project_id="proj-sobha", name="Organic Walking Trails", category="nature", icon="🚶"),
            ProjectAmenity(project_id="proj-sobha", name="Spa & Sauna", category="health", icon="🧖"),
            ProjectAmenity(project_id="proj-sobha", name="Silent Retreat Zone", category="spiritual", icon="🤫"),
            # Al Furjan Active Living
            ProjectAmenity(project_id="proj-furjan", name="Cricket Ground", category="sports", icon="🏏"),
            ProjectAmenity(project_id="proj-furjan", name="Football Pitch", category="sports", icon="⚽"),
            ProjectAmenity(project_id="proj-furjan", name="Running Track (400m)", category="sports", icon="🏃"),
            ProjectAmenity(project_id="proj-furjan", name="Basketball Court", category="sports", icon="🏀"),
            ProjectAmenity(project_id="proj-furjan", name="Community Sports Club", category="sports", icon="🏆"),
            ProjectAmenity(project_id="proj-furjan", name="Children's Play Area", category="education", icon="🎪"),
            # DIFC Living
            ProjectAmenity(project_id="proj-difc", name="Co-Working Business Suite", category="leisure", icon="💼"),
            ProjectAmenity(project_id="proj-difc", name="Concierge Banking Desk", category="leisure", icon="🏦"),
            ProjectAmenity(project_id="proj-difc", name="Cigar Lounge", category="leisure", icon="🪩"),
            ProjectAmenity(project_id="proj-difc", name="Rooftop Fine Dining Terrace", category="leisure", icon="🍷"),
            ProjectAmenity(project_id="proj-difc", name="Premium Fitness Center", category="sports", icon="🏋️"),
            ProjectAmenity(project_id="proj-difc", name="Valet Garage", category="transport", icon="🚗"),
            # JVC Oasis
            ProjectAmenity(project_id="proj-jvc", name="Community Playground", category="education", icon="🎪"),
            ProjectAmenity(project_id="proj-jvc", name="Community Garden", category="nature", icon="🌿"),
            ProjectAmenity(project_id="proj-jvc", name="Community Mosque", category="spiritual", icon="🕌"),
            ProjectAmenity(project_id="proj-jvc", name="Outdoor Swimming Pool", category="sports", icon="🏊"),
            ProjectAmenity(project_id="proj-jvc", name="Walking Paths", category="nature", icon="🚶"),
            ProjectAmenity(project_id="proj-jvc", name="BBQ & Picnic Area", category="leisure", icon="🍖"),
            # Bluewaters Living
            ProjectAmenity(project_id="proj-bluewaters", name="Private Beach Club", category="leisure", icon="🏖️"),
            ProjectAmenity(project_id="proj-bluewaters", name="Ain Dubai Experience Deck", category="leisure", icon="🎡"),
            ProjectAmenity(project_id="proj-bluewaters", name="Boutique Cinema", category="leisure", icon="🎬"),
            ProjectAmenity(project_id="proj-bluewaters", name="Rooftop Infinity Pool", category="sports", icon="🏊"),
            ProjectAmenity(project_id="proj-bluewaters", name="Spa Suite", category="health", icon="🧖"),
            ProjectAmenity(project_id="proj-bluewaters", name="Fine Dining Row", category="leisure", icon="🍽️"),
        ]
        db.add_all(project_amenities)

        # ========== NEARBY PLACES (external, with Dubai GPS) ==========
        nearby_places = [
            # Tennis & Padel
            NearbyPlace(name="Dubai Marina Tennis Academy", category="sports", sub_category="tennis_court", latitude=25.0780, longitude=55.1350, city="Dubai", rating=4.5),
            NearbyPlace(name="The Padel Club JBR", category="sports", sub_category="tennis_court", latitude=25.0820, longitude=55.1420, city="Dubai", rating=4.6),
            NearbyPlace(name="Al Habtoor Tennis Academy", category="sports", sub_category="tennis_court", latitude=25.0750, longitude=55.1500, city="Dubai", rating=4.7),

            # Swimming & Water Sports
            NearbyPlace(name="Aquaventure Waterpark", category="sports", sub_category="swimming_pool", latitude=25.1310, longitude=55.1170, city="Dubai", rating=4.8),

            # Mosques & Spiritual
            NearbyPlace(name="Jumeirah Mosque", category="spiritual", sub_category="mosque", latitude=25.2336, longitude=55.2630, city="Dubai", rating=4.8),
            NearbyPlace(name="Al Rahim Mosque Marina", category="spiritual", sub_category="mosque", latitude=25.0790, longitude=55.1380, city="Dubai", rating=4.5),
            NearbyPlace(name="Masjid Al Khair", category="spiritual", sub_category="mosque", latitude=25.1060, longitude=55.1450, city="Dubai", rating=4.4),
            NearbyPlace(name="Art of Living UAE Center", category="spiritual", sub_category="meditation_center", latitude=25.1180, longitude=55.2000, city="Dubai", rating=4.5),
            NearbyPlace(name="Illuminations Wellness Center", category="spiritual", sub_category="meditation_center", latitude=25.0950, longitude=55.1520, city="Dubai", rating=4.6),

            # International Schools
            NearbyPlace(name="GEMS Wellington International School", category="education", sub_category="school", latitude=25.0850, longitude=55.1530, city="Dubai", rating=4.7),
            NearbyPlace(name="Dubai British School", category="education", sub_category="school", latitude=25.0680, longitude=55.1400, city="Dubai", rating=4.5),
            NearbyPlace(name="Emirates International School", category="education", sub_category="school", latitude=25.0960, longitude=55.1580, city="Dubai", rating=4.4),
            NearbyPlace(name="Kings School Al Barsha", category="education", sub_category="school", latitude=25.1050, longitude=55.2000, city="Dubai", rating=4.6),
            NearbyPlace(name="Raffles International School", category="education", sub_category="school", latitude=25.2100, longitude=55.2650, city="Dubai", rating=4.3),

            # Hospitals
            NearbyPlace(name="Mediclinic Parkview Hospital", category="health", sub_category="hospital", latitude=25.0580, longitude=55.1550, city="Dubai", rating=4.5),
            NearbyPlace(name="Saudi German Hospital", category="health", sub_category="hospital", latitude=25.0750, longitude=55.1700, city="Dubai", rating=4.3),
            NearbyPlace(name="American Hospital Dubai", category="health", sub_category="hospital", latitude=25.2350, longitude=55.3090, city="Dubai", rating=4.7),

            # Shopping
            NearbyPlace(name="The Walk JBR", category="shopping", sub_category="mall", latitude=25.0780, longitude=55.1340, city="Dubai", rating=4.6),
            NearbyPlace(name="Dubai Marina Mall", category="shopping", sub_category="mall", latitude=25.0770, longitude=55.1410, city="Dubai", rating=4.5),
            NearbyPlace(name="Dubai Mall", category="shopping", sub_category="mall", latitude=25.1985, longitude=55.2796, city="Dubai", rating=4.9),

            # Metro & Transport
            NearbyPlace(name="DMCC Metro Station", category="transport", sub_category="metro", latitude=25.0680, longitude=55.1420, city="Dubai", rating=4.2),
            NearbyPlace(name="Dubai Marina Metro Station", category="transport", sub_category="metro", latitude=25.0770, longitude=55.1380, city="Dubai", rating=4.1),
            NearbyPlace(name="Dubai International Airport", category="transport", sub_category="airport", latitude=25.2532, longitude=55.3657, city="Dubai", rating=4.5),

            # Golf
            NearbyPlace(name="Emirates Golf Club", category="sports", sub_category="golf_course", latitude=25.0620, longitude=55.1720, city="Dubai", rating=4.8),
            NearbyPlace(name="The Address Montgomerie", category="sports", sub_category="golf_course", latitude=25.0530, longitude=55.1650, city="Dubai", rating=4.7),

            # Beaches
            NearbyPlace(name="JBR Beach", category="leisure", sub_category="beach", latitude=25.0800, longitude=55.1300, city="Dubai", rating=4.6),
            NearbyPlace(name="Kite Beach", category="leisure", sub_category="beach", latitude=25.1420, longitude=55.1870, city="Dubai", rating=4.5),

            # ── New nearby places for expanded projects ──
            # Sports — Cricket & Football (Al Furjan / Dubai Hills area)
            NearbyPlace(name="ICC Academy Cricket Ground", category="sports", sub_category="cricket_ground", latitude=25.0350, longitude=55.1550, city="Dubai", rating=4.7),
            NearbyPlace(name="Dubai Sports City Cricket Stadium", category="sports", sub_category="cricket_ground", latitude=25.0420, longitude=55.2100, city="Dubai", rating=4.8),
            NearbyPlace(name="Al Furjan Community Football Pitch", category="sports", sub_category="football_ground", latitude=25.0230, longitude=55.1480, city="Dubai", rating=4.3),
            NearbyPlace(name="Dubai Hills Football Academy", category="sports", sub_category="football_ground", latitude=25.1020, longitude=55.2380, city="Dubai", rating=4.5),
            NearbyPlace(name="Dubai Hills Running Track", category="sports", sub_category="jogging_track", latitude=25.0980, longitude=55.2450, city="Dubai", rating=4.6),
            NearbyPlace(name="Dubai Hills Cycling Path", category="sports", sub_category="jogging_track", latitude=25.1050, longitude=55.2400, city="Dubai", rating=4.4),

            # Sports — Water sports (JBR / Bluewaters)
            NearbyPlace(name="SeaYou Watersports JBR", category="sports", sub_category="swimming_pool", latitude=25.0785, longitude=55.1310, city="Dubai", rating=4.5),
            NearbyPlace(name="Bluewaters Kayak Club", category="sports", sub_category="swimming_pool", latitude=25.0795, longitude=55.1240, city="Dubai", rating=4.4),

            # Sports — Gyms
            NearbyPlace(name="Fitness First DIFC", category="sports", sub_category="gym", latitude=25.2110, longitude=55.2790, city="Dubai", rating=4.5),
            NearbyPlace(name="GymNation Al Furjan", category="sports", sub_category="gym", latitude=25.0180, longitude=55.1460, city="Dubai", rating=4.3),

            # Spiritual — Temples & Meditation (MBR City / Sobha area)
            NearbyPlace(name="Hindu Temple Bur Dubai", category="spiritual", sub_category="temple", latitude=25.2620, longitude=55.2940, city="Dubai", rating=4.4),
            NearbyPlace(name="Gurunanak Darbar Sikh Temple", category="spiritual", sub_category="temple", latitude=25.2580, longitude=55.3050, city="Dubai", rating=4.6),
            NearbyPlace(name="Dubai Yoga & Meditation Center", category="spiritual", sub_category="meditation_center", latitude=25.1780, longitude=55.3050, city="Dubai", rating=4.7),
            NearbyPlace(name="The Zen Yoga Studio", category="spiritual", sub_category="yoga_center", latitude=25.1720, longitude=55.3150, city="Dubai", rating=4.5),

            # Spiritual — Mosques (new areas)
            NearbyPlace(name="Grand Mosque JVC", category="spiritual", sub_category="mosque", latitude=25.0640, longitude=55.2080, city="Dubai", rating=4.3),
            NearbyPlace(name="Al Furjan Community Mosque", category="spiritual", sub_category="mosque", latitude=25.0210, longitude=55.1520, city="Dubai", rating=4.4),

            # Education — Schools (Dubai Hills / JVC / Creek)
            NearbyPlace(name="GEMS New Millennium School", category="education", sub_category="school", latitude=25.0670, longitude=55.2050, city="Dubai", rating=4.5),
            NearbyPlace(name="JSS International School", category="education", sub_category="school", latitude=25.0950, longitude=55.2350, city="Dubai", rating=4.4),
            NearbyPlace(name="GEMS Wellington Academy Al Khail", category="education", sub_category="school", latitude=25.1020, longitude=55.2500, city="Dubai", rating=4.7),
            NearbyPlace(name="North London Collegiate School", category="education", sub_category="school", latitude=25.1100, longitude=55.2600, city="Dubai", rating=4.8),
            NearbyPlace(name="Hartland International School", category="education", sub_category="school", latitude=25.1780, longitude=55.3120, city="Dubai", rating=4.6),
            NearbyPlace(name="Creek Harbour Nursery", category="education", sub_category="school", latitude=25.1830, longitude=55.3400, city="Dubai", rating=4.3),

            # Health — Hospitals & Clinics (new areas)
            NearbyPlace(name="Aster Hospital Al Furjan", category="health", sub_category="hospital", latitude=25.0250, longitude=55.1550, city="Dubai", rating=4.2),
            NearbyPlace(name="Mediclinic Parkview MBR City", category="health", sub_category="hospital", latitude=25.1700, longitude=55.3000, city="Dubai", rating=4.5),
            NearbyPlace(name="King's College Hospital Dubai Hills", category="health", sub_category="hospital", latitude=25.0970, longitude=55.2420, city="Dubai", rating=4.6),
            NearbyPlace(name="Emirates Hospital DIFC", category="health", sub_category="hospital", latitude=25.2120, longitude=55.2830, city="Dubai", rating=4.7),

            # Shopping (new areas)
            NearbyPlace(name="Ibn Battuta Mall", category="shopping", sub_category="mall", latitude=25.0440, longitude=55.1190, city="Dubai", rating=4.6),
            NearbyPlace(name="Dubai Hills Mall", category="shopping", sub_category="mall", latitude=25.1010, longitude=55.2470, city="Dubai", rating=4.8),
            NearbyPlace(name="Circle Mall JVC", category="shopping", sub_category="mall", latitude=25.0620, longitude=55.2060, city="Dubai", rating=4.3),
            NearbyPlace(name="Gate Avenue DIFC", category="shopping", sub_category="mall", latitude=25.2100, longitude=55.2810, city="Dubai", rating=4.7),
            NearbyPlace(name="Nakheel Mall Palm", category="shopping", sub_category="mall", latitude=25.1130, longitude=55.1380, city="Dubai", rating=4.5),

            # Transport (new areas)
            NearbyPlace(name="Ibn Battuta Metro Station", category="transport", sub_category="metro", latitude=25.0440, longitude=55.1200, city="Dubai", rating=4.2),
            NearbyPlace(name="DIFC Metro Station", category="transport", sub_category="metro", latitude=25.2110, longitude=55.2780, city="Dubai", rating=4.4),
            NearbyPlace(name="JVC Bus Stop Hub", category="transport", sub_category="metro", latitude=25.0660, longitude=55.2100, city="Dubai", rating=3.8),

            # Nature — Parks & Gardens (new areas)
            NearbyPlace(name="Dubai Hills Park", category="nature", sub_category="park", latitude=25.0990, longitude=55.2440, city="Dubai", rating=4.7),
            NearbyPlace(name="Al Furjan Community Park", category="nature", sub_category="park", latitude=25.0220, longitude=55.1490, city="Dubai", rating=4.2),
            NearbyPlace(name="Ras Al Khor Bird Sanctuary", category="nature", sub_category="park", latitude=25.1850, longitude=55.3350, city="Dubai", rating=4.8),
            NearbyPlace(name="MBR City Lagoon Park", category="nature", sub_category="park", latitude=25.1740, longitude=55.3080, city="Dubai", rating=4.5),
            NearbyPlace(name="Creek Harbour Promenade", category="nature", sub_category="park", latitude=25.1860, longitude=55.3430, city="Dubai", rating=4.4),

            # ── Hotels & Resorts ──
            NearbyPlace(name="Atlantis The Royal", category="hotel", sub_category="luxury_hotel", latitude=25.1305, longitude=55.1171, city="Dubai", rating=4.9),
            NearbyPlace(name="Burj Al Arab Jumeirah", category="hotel", sub_category="luxury_hotel", latitude=25.1412, longitude=55.1853, city="Dubai", rating=4.9),
            NearbyPlace(name="Address Downtown", category="hotel", sub_category="luxury_hotel", latitude=25.1935, longitude=55.2782, city="Dubai", rating=4.7),
            NearbyPlace(name="Address Beach Resort JBR", category="hotel", sub_category="luxury_hotel", latitude=25.0810, longitude=55.1335, city="Dubai", rating=4.8),
            NearbyPlace(name="JW Marriott Marquis", category="hotel", sub_category="luxury_hotel", latitude=25.1870, longitude=55.2630, city="Dubai", rating=4.6),
            NearbyPlace(name="Waldorf Astoria Palm", category="hotel", sub_category="luxury_hotel", latitude=25.1180, longitude=55.1330, city="Dubai", rating=4.8),
            NearbyPlace(name="Hilton Dubai Creek", category="hotel", sub_category="hotel", latitude=25.2530, longitude=55.3250, city="Dubai", rating=4.4),
            NearbyPlace(name="Rove Downtown", category="hotel", sub_category="hotel", latitude=25.1920, longitude=55.2720, city="Dubai", rating=4.3),

            # ── Social Clubs & Lounges ──
            NearbyPlace(name="Dubai Marina Yacht Club", category="club", sub_category="yacht_club", latitude=25.0760, longitude=55.1390, city="Dubai", rating=4.7),
            NearbyPlace(name="The Dubai Creek Golf & Yacht Club", category="club", sub_category="yacht_club", latitude=25.2290, longitude=55.3310, city="Dubai", rating=4.6),
            NearbyPlace(name="Capital Club DIFC", category="club", sub_category="business_club", latitude=25.2130, longitude=55.2800, city="Dubai", rating=4.5),
            NearbyPlace(name="The Arts Club Dubai", category="club", sub_category="social_club", latitude=25.2140, longitude=55.2790, city="Dubai", rating=4.6),
            NearbyPlace(name="Jumeirah Beach Club", category="club", sub_category="beach_club", latitude=25.1500, longitude=55.1920, city="Dubai", rating=4.5),
            NearbyPlace(name="Soho Garden Palm", category="club", sub_category="social_club", latitude=25.1145, longitude=55.1365, city="Dubai", rating=4.4),
            NearbyPlace(name="Zero Gravity Beach Club", category="club", sub_category="beach_club", latitude=25.0760, longitude=55.1280, city="Dubai", rating=4.5),
            NearbyPlace(name="Dubai Polo & Equestrian Club", category="club", sub_category="sports_club", latitude=25.0320, longitude=55.2290, city="Dubai", rating=4.6),

            # ── Additional Mosques ──
            NearbyPlace(name="Masjid Al Noor Downtown", category="spiritual", sub_category="mosque", latitude=25.1965, longitude=55.2760, city="Dubai", rating=4.6),
            NearbyPlace(name="Al Farooq Omar Bin Al Khattab Mosque", category="spiritual", sub_category="mosque", latitude=25.2230, longitude=55.2550, city="Dubai", rating=4.9),
            NearbyPlace(name="Palm Jumeirah Mosque", category="spiritual", sub_category="mosque", latitude=25.1180, longitude=55.1400, city="Dubai", rating=4.4),
            NearbyPlace(name="Dubai Hills Mosque", category="spiritual", sub_category="mosque", latitude=25.1020, longitude=55.2460, city="Dubai", rating=4.5),

            # ── Additional Hospitals ──
            NearbyPlace(name="Rashid Hospital", category="health", sub_category="hospital", latitude=25.2420, longitude=55.3150, city="Dubai", rating=4.4),
            NearbyPlace(name="Al Zahra Hospital", category="health", sub_category="hospital", latitude=25.2380, longitude=55.2620, city="Dubai", rating=4.3),
            NearbyPlace(name="NMC Royal Hospital DIP", category="health", sub_category="hospital", latitude=25.0380, longitude=55.1520, city="Dubai", rating=4.2),
            NearbyPlace(name="Mediclinic City Hospital DIFC", category="health", sub_category="hospital", latitude=25.2170, longitude=55.2920, city="Dubai", rating=4.7),

            # ── Additional Sports Facilities ──
            NearbyPlace(name="Hamdan Sports Complex", category="sports", sub_category="swimming_pool", latitude=25.2250, longitude=55.3050, city="Dubai", rating=4.6),
            NearbyPlace(name="NAS Sports Complex", category="sports", sub_category="football_ground", latitude=25.0480, longitude=55.2170, city="Dubai", rating=4.5),
            NearbyPlace(name="Dubai Autodrome Kartdrome", category="sports", sub_category="sports_club", latitude=25.0490, longitude=55.2220, city="Dubai", rating=4.4),
            NearbyPlace(name="Warehouse Gym DFC", category="sports", sub_category="gym", latitude=25.2290, longitude=55.3000, city="Dubai", rating=4.7),
            NearbyPlace(name="Padel Dubai Hills", category="sports", sub_category="tennis_court", latitude=25.1030, longitude=55.2420, city="Dubai", rating=4.5),

            # ── Additional Schools ──
            NearbyPlace(name="Dubai College", category="education", sub_category="school", latitude=25.0600, longitude=55.1680, city="Dubai", rating=4.8),
            NearbyPlace(name="GEMS Modern Academy", category="education", sub_category="school", latitude=25.2190, longitude=55.2630, city="Dubai", rating=4.6),
            NearbyPlace(name="Dubai International Academy", category="education", sub_category="school", latitude=25.0730, longitude=55.1580, city="Dubai", rating=4.5),
        ]
        db.add_all(nearby_places)

        # ========== SALES AGENTS ==========
        agents = [
            SalesAgent(
                id="agent-ahmed",
                name="Ahmed Al Rashid",
                email="ahmed@azuredevelopments.ae",
                phone="+971 50 123 4567",
                photo_url="/images/agents/ahmed.jpg",
                specialization="Luxury",
                bio="10+ years in Dubai luxury real estate. Expert in waterfront premium properties and investment advisory.",
            ),
            SalesAgent(
                id="agent-sarah",
                name="Sarah Williams",
                email="sarah@azuredevelopments.ae",
                phone="+971 50 234 5678",
                photo_url="/images/agents/sarah.jpg",
                specialization="Mid-Range",
                bio="Specializes in family homes. Great at understanding family lifestyle needs and international relocations.",
            ),
            SalesAgent(
                id="agent-fatima",
                name="Fatima Al Maktoum",
                email="fatima@azuredevelopments.ae",
                phone="+971 50 345 6789",
                photo_url="/images/agents/fatima.jpg",
                specialization="Affordable",
                bio="Helps first-time home buyers find their dream within budget. Fluent in Arabic and English.",
            ),
            SalesAgent(
                id="agent-james",
                name="James Anderson",
                email="james@azuredevelopments.ae",
                phone="+971 50 456 7890",
                photo_url="/images/agents/james.jpg",
                specialization="Luxury",
                bio="Former architect with deep knowledge of premium Dubai developments. Provides technical construction insights.",
            ),
        ]
        db.add_all(agents)

        # ========== TIME SLOTS (next 14 days) ==========
        slots = []
        today = date.today()
        slot_times = [
            (time(10, 0), time(10, 30)),
            (time(10, 30), time(11, 0)),
            (time(11, 0), time(11, 30)),
            (time(11, 30), time(12, 0)),
            (time(14, 0), time(14, 30)),
            (time(14, 30), time(15, 0)),
            (time(15, 0), time(15, 30)),
            (time(15, 30), time(16, 0)),
            (time(16, 0), time(16, 30)),
            (time(16, 30), time(17, 0)),
        ]

        for agent in agents:
            for day_offset in range(1, 15):
                d = today + timedelta(days=day_offset)
                if d.weekday() == 4:  # Skip Friday (UAE weekend)
                    continue
                for i, (st, et) in enumerate(slot_times):
                    slot_id = f"slot-{agent.id}-{day_offset}-{i}"
                    is_avail = not (day_offset % 3 == 0 and i in [1, 4, 7])
                    slots.append(TimeSlot(
                        id=slot_id,
                        agent_id=agent.id,
                        date=d,
                        start_time=st,
                        end_time=et,
                        is_available=is_avail,
                    ))
        db.add_all(slots)

        await db.commit()
        logger.info(f"✅ Seeded {len(projects)} projects, {len(units)} units, {len(nearby_places)} nearby places, {len(agents)} agents, {len(slots)} time slots")
