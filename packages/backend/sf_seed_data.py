"""
Seed property data into Salesforce and verify read-back.
Objects + fields must already exist (run sf_create_fields.py first).
"""
import requests
from simple_salesforce import Salesforce
from simple_salesforce.exceptions import SalesforceMalformedRequest

SF_CLIENT_ID = "3MVG9.Houp75EVdYEcDjoGbP_L47SlCf4Vup4JVNI0yyZQFJqMaezrMVMDHhjVCkDeROYvxCs9SL5LpNpblch"
SF_CLIENT_SECRET = "C293438215039F5E739D3832A52B85816565B419EFCBB7EDE957FACD7E88C122"
SF_URL = "https://pocalternativetoagentforce-dev-ed.develop.my.salesforce.com"

resp = requests.post(f"{SF_URL}/services/oauth2/token", data={
    "grant_type": "client_credentials",
    "client_id": SF_CLIENT_ID,
    "client_secret": SF_CLIENT_SECRET,
})
data = resp.json()
sf = Salesforce(instance_url=data["instance_url"], session_id=data["access_token"], version="60.0")
print("✅ Authenticated\n")

# ── Project data ──
PROJECTS = [
    {
        "Name": "Marina Heights Residences",
        "Project_Ext_Id__c": "proj-marina",
        "Developer__c": "Azure Developments",
        "Description__c": "Ultra-luxury waterfront living in Dubai Marina with breathtaking views of the Arabian Gulf. 4 iconic towers featuring infinity pools, world-class amenities including a private marina berth, rooftop tennis courts, and a 15,000 sqft residents' club.",
        "Tagline__c": "Where Luxury Meets the Sea",
        "Address__c": "Al Marsa Street, Dubai Marina",
        "City__c": "Dubai",
        "Latitude__c": 25.0805,
        "Longitude__c": 55.1403,
        "RERA_Number__c": "DLD-2024-045678",
        "Status__c": "active",
        "Possession_Date__c": "December 2026",
        "Total_Units__c": 480,
        "Price_Min__c": 1200.0,
        "Price_Max__c": 15000.0,
        "Highlights__c": "Infinity Pool, Rooftop Tennis Court, Private Marina Berth, EV Charging, Smart Home Ready, 24/7 Security & Concierge",
    },
    {
        "Name": "Palm Oasis Residences",
        "Project_Ext_Id__c": "proj-palmview",
        "Developer__c": "Nakheel Living",
        "Description__c": "An exclusive beachfront community on Palm Jumeirah, perfect for families who value serenity, wellness, and world-class education nearby.",
        "Tagline__c": "Island Living, Elevated",
        "Address__c": "Frond D, Palm Jumeirah",
        "City__c": "Dubai",
        "Latitude__c": 25.1124,
        "Longitude__c": 55.1390,
        "RERA_Number__c": "DLD-2024-098765",
        "Status__c": "active",
        "Possession_Date__c": "June 2027",
        "Total_Units__c": 320,
        "Price_Min__c": 950.0,
        "Price_Max__c": 8500.0,
        "Highlights__c": "Private Beach, Spa & Wellness Center, Jogging Track, Kids Adventure Zone, Senior Relaxation Area, Community Garden",
    },
    {
        "Name": "Downtown Edge Towers",
        "Project_Ext_Id__c": "proj-downtown",
        "Developer__c": "Emaar Urban",
        "Description__c": "Modern compact living at the heart of Downtown Dubai, steps from Burj Khalifa and Dubai Mall. Designed for ambitious young professionals.",
        "Tagline__c": "Live at the Center of Everything",
        "Address__c": "Mohammed Bin Rashid Boulevard, Downtown Dubai",
        "City__c": "Dubai",
        "Latitude__c": 25.1972,
        "Longitude__c": 55.2744,
        "RERA_Number__c": "DLD-2024-054321",
        "Status__c": "active",
        "Possession_Date__c": "March 2026",
        "Total_Units__c": 600,
        "Price_Min__c": 750.0,
        "Price_Max__c": 4500.0,
        "Highlights__c": "Co-working Space, Rooftop Lounge, Padel Court, Indoor Games, EV Charging, Pet Friendly",
    },
    {
        "Name": "JBR Beach Walk Residences",
        "Project_Ext_Id__c": "proj-jbr",
        "Developer__c": "Meraas Living",
        "Description__c": "Vibrant beachfront living on JBR — Dubai's most social address. Beach clubs, rooftop infinity pool, party lounge, and direct beach access.",
        "Tagline__c": "Where the City Meets the Shore",
        "Address__c": "The Walk, Jumeirah Beach Residence",
        "City__c": "Dubai",
        "Latitude__c": 25.0780,
        "Longitude__c": 55.1340,
        "RERA_Number__c": "DLD-2024-067890",
        "Status__c": "active",
        "Possession_Date__c": "September 2026",
        "Total_Units__c": 320,
        "Price_Min__c": 850.0,
        "Price_Max__c": 5000.0,
        "Highlights__c": "Beach Access, Rooftop Infinity Pool, Party Lounge, Water Sports Hub, Retail Promenade, Valet Parking",
    },
    {
        "Name": "Dubai Hills Grove",
        "Project_Ext_Id__c": "proj-hills",
        "Developer__c": "Emaar Properties",
        "Description__c": "Serene family-focused community in Dubai Hills Estate with lush green parks, cycling paths, and close proximity to top international schools.",
        "Tagline__c": "Where Families Thrive",
        "Address__c": "Dubai Hills Estate, Al Khail Road",
        "City__c": "Dubai",
        "Latitude__c": 25.1000,
        "Longitude__c": 55.2430,
        "RERA_Number__c": "DLD-2024-078901",
        "Status__c": "active",
        "Possession_Date__c": "December 2026",
        "Total_Units__c": 440,
        "Price_Min__c": 900.0,
        "Price_Max__c": 6000.0,
        "Highlights__c": "Central Park, Cycling Tracks, Family Clubhouse, Cricket Nets, Yoga Lawn, Near Top Schools",
    },
    {
        "Name": "Creek Harbour Vista",
        "Project_Ext_Id__c": "proj-creek",
        "Developer__c": "Emaar Waterfront",
        "Description__c": "Culturally rich waterfront living at Dubai Creek Harbour with views of the iconic Creek Tower. A haven for creatives and nature lovers.",
        "Tagline__c": "Art, Nature, Waterfront",
        "Address__c": "Dubai Creek Harbour, Ras Al Khor",
        "City__c": "Dubai",
        "Latitude__c": 25.1850,
        "Longitude__c": 55.3450,
        "RERA_Number__c": "DLD-2024-089012",
        "Status__c": "active",
        "Possession_Date__c": "March 2027",
        "Total_Units__c": 360,
        "Price_Min__c": 800.0,
        "Price_Max__c": 5500.0,
        "Highlights__c": "Kayak Launch, Art Market, Bird Sanctuary Views, Waterfront Promenade, Cycle Path, Community Library",
    },
    {
        "Name": "Sobha Hartland Sanctuary",
        "Project_Ext_Id__c": "proj-sobha",
        "Developer__c": "Sobha Realty",
        "Description__c": "Wellness-first community in MBR City surrounded by lagoon gardens, meditation pavilions, and organic walking trails.",
        "Tagline__c": "Live Mindfully",
        "Address__c": "Sobha Hartland, Mohammed Bin Rashid City",
        "City__c": "Dubai",
        "Latitude__c": 25.1750,
        "Longitude__c": 55.3100,
        "RERA_Number__c": "DLD-2024-090123",
        "Status__c": "active",
        "Possession_Date__c": "June 2027",
        "Total_Units__c": 280,
        "Price_Min__c": 950.0,
        "Price_Max__c": 7000.0,
        "Highlights__c": "Lagoon Gardens, Meditation Pavilion, Ayurvedic Center, Yoga Amphitheatre, Organic Trail, Silent Retreat Zone",
    },
    {
        "Name": "Al Furjan Active Living",
        "Project_Ext_Id__c": "proj-furjan",
        "Developer__c": "Nakheel Communities",
        "Description__c": "Affordable sports-first community in Al Furjan packed with facilities for active families. Great value for money.",
        "Tagline__c": "Play More, Pay Less",
        "Address__c": "Al Furjan, Jebel Ali",
        "City__c": "Dubai",
        "Latitude__c": 25.0200,
        "Longitude__c": 55.1500,
        "RERA_Number__c": "DLD-2024-101234",
        "Status__c": "active",
        "Possession_Date__c": "September 2026",
        "Total_Units__c": 500,
        "Price_Min__c": 550.0,
        "Price_Max__c": 3000.0,
        "Highlights__c": "Cricket Ground, Football Pitch, Running Track, Basketball Court, Community Sports Club, Metro Connected",
    },
    {
        "Name": "DIFC Living Residences",
        "Project_Ext_Id__c": "proj-difc",
        "Developer__c": "Brookfield DIFC",
        "Description__c": "Ultra-premium residences in the financial heart of Dubai. Walk to work, dine at Michelin-starred restaurants.",
        "Tagline__c": "Work. Invest. Live.",
        "Address__c": "Gate Avenue, DIFC",
        "City__c": "Dubai",
        "Latitude__c": 25.2100,
        "Longitude__c": 55.2800,
        "RERA_Number__c": "DLD-2024-112345",
        "Status__c": "active",
        "Possession_Date__c": "March 2026",
        "Total_Units__c": 200,
        "Price_Min__c": 1500.0,
        "Price_Max__c": 12000.0,
        "Highlights__c": "Walk to DIFC, Concierge Banking, Cigar Lounge, Business Centre, Fine Dining, Valet Garage",
    },
    {
        "Name": "Jumeirah Village Oasis",
        "Project_Ext_Id__c": "proj-jvc",
        "Developer__c": "Nakheel Communities",
        "Description__c": "Budget-friendly family community in JVC with playgrounds, gardens, and everyday conveniences. Ideal for first-time buyers.",
        "Tagline__c": "Community First, Always",
        "Address__c": "District 12, Jumeirah Village Circle",
        "City__c": "Dubai",
        "Latitude__c": 25.0650,
        "Longitude__c": 55.2100,
        "RERA_Number__c": "DLD-2024-123456",
        "Status__c": "active",
        "Possession_Date__c": "June 2026",
        "Total_Units__c": 380,
        "Price_Min__c": 450.0,
        "Price_Max__c": 2200.0,
        "Highlights__c": "Low Service Charges, Community Mosque, Playground, Supermarket Nearby, Spacious Layouts, Pet Friendly",
    },
    {
        "Name": "Bluewaters Living",
        "Project_Ext_Id__c": "proj-bluewaters",
        "Developer__c": "Meraas Island",
        "Description__c": "Exclusive island living on Bluewaters with Ain Dubai as your neighbour. Luxury entertainment with upscale dining.",
        "Tagline__c": "Island Life, Every Day",
        "Address__c": "Bluewaters Island",
        "City__c": "Dubai",
        "Latitude__c": 25.0790,
        "Longitude__c": 55.1220,
        "RERA_Number__c": "DLD-2024-134567",
        "Status__c": "active",
        "Possession_Date__c": "Ready to Move In",
        "Total_Units__c": 220,
        "Price_Min__c": 1800.0,
        "Price_Max__c": 10000.0,
        "Highlights__c": "Ain Dubai Views, Beach Club, Cinema, Boutique Shopping, Pedestrian Bridge to JBR, Resort Lifestyle",
    },
]

# ── Unit data (representative sample) ──
SAMPLE_UNITS = [
    {"Name": "M-A-1201", "Project_Name_Ref__c": "Marina Heights Residences", "Unit_Ext_Id__c": "unit-m-1", "Tower_Name__c": "Azure", "Floor__c": 12, "Unit_Number__c": "A-1201", "Unit_Type__c": "2BR", "Carpet_Area__c": 1200, "Price__c": 1520.0, "Price_Per_Sqft__c": 1267, "Facing__c": "Sea View", "Is_Available__c": True, "Features__c": "Bosch Appliances, Porcelain Tiles"},
    {"Name": "M-D-3501", "Project_Name_Ref__c": "Marina Heights Residences", "Unit_Ext_Id__c": "unit-m-2", "Tower_Name__c": "Diamond", "Floor__c": 35, "Unit_Number__c": "D-3501", "Unit_Type__c": "Penthouse", "Carpet_Area__c": 6500, "Price__c": 12800.0, "Price_Per_Sqft__c": 1969, "Facing__c": "Marina View", "Is_Available__c": True, "Features__c": "Miele Kitchen, Italian Marble, Smart Locks, Floor-to-Ceiling Windows"},
    {"Name": "M-C-2001", "Project_Name_Ref__c": "Marina Heights Residences", "Unit_Ext_Id__c": "unit-m-3", "Tower_Name__c": "Coral", "Floor__c": 20, "Unit_Number__c": "C-2001", "Unit_Type__c": "3BR", "Carpet_Area__c": 2200, "Price__c": 3100.0, "Price_Per_Sqft__c": 1409, "Facing__c": "City View", "Is_Available__c": True, "Features__c": "Bosch Appliances, Porcelain Tiles"},
    {"Name": "P-S-0801", "Project_Name_Ref__c": "Palm Oasis Residences", "Unit_Ext_Id__c": "unit-p-1", "Tower_Name__c": "Sunrise", "Floor__c": 8, "Unit_Number__c": "S-0801", "Unit_Type__c": "2BR", "Carpet_Area__c": 1300, "Price__c": 1755.0, "Price_Per_Sqft__c": 1350, "Facing__c": "Beach View", "Is_Available__c": True, "Features__c": "Porcelain Tiles"},
    {"Name": "P-L-1201", "Project_Name_Ref__c": "Palm Oasis Residences", "Unit_Ext_Id__c": "unit-p-2", "Tower_Name__c": "Lagoon", "Floor__c": 12, "Unit_Number__c": "L-1201", "Unit_Type__c": "4BR", "Carpet_Area__c": 3500, "Price__c": 6800.0, "Price_Per_Sqft__c": 1943, "Facing__c": "Sea View", "Is_Available__c": True, "Features__c": "Hardwood Flooring, Beach Access"},
    {"Name": "P-S-0501", "Project_Name_Ref__c": "Palm Oasis Residences", "Unit_Ext_Id__c": "unit-p-3", "Tower_Name__c": "Sunset", "Floor__c": 5, "Unit_Number__c": "S-0501", "Unit_Type__c": "3BR", "Carpet_Area__c": 2100, "Price__c": 3200.0, "Price_Per_Sqft__c": 1524, "Facing__c": "Garden View", "Is_Available__c": True, "Features__c": "Hardwood Flooring, Beach Access"},
    {"Name": "D-B-1001", "Project_Name_Ref__c": "Downtown Edge Towers", "Unit_Ext_Id__c": "unit-d-1", "Tower_Name__c": "Boulevard", "Floor__c": 10, "Unit_Number__c": "B-1001", "Unit_Type__c": "Studio", "Carpet_Area__c": 450, "Price__c": 850.0, "Price_Per_Sqft__c": 1889, "Facing__c": "Burj Khalifa View", "Is_Available__c": True, "Features__c": "Smart Home Kit"},
    {"Name": "D-V-2001", "Project_Name_Ref__c": "Downtown Edge Towers", "Unit_Ext_Id__c": "unit-d-2", "Tower_Name__c": "Vista", "Floor__c": 20, "Unit_Number__c": "V-2001", "Unit_Type__c": "2BR", "Carpet_Area__c": 1250, "Price__c": 2100.0, "Price_Per_Sqft__c": 1680, "Facing__c": "City View", "Is_Available__c": True, "Features__c": "Smart Home Kit, Burj Khalifa View"},
    {"Name": "D-S-1501", "Project_Name_Ref__c": "Downtown Edge Towers", "Unit_Ext_Id__c": "unit-d-3", "Tower_Name__c": "Skyline", "Floor__c": 15, "Unit_Number__c": "S-1501", "Unit_Type__c": "1BR", "Carpet_Area__c": 780, "Price__c": 1230.0, "Price_Per_Sqft__c": 1577, "Facing__c": "Burj Khalifa View", "Is_Available__c": True, "Features__c": ""},
    {"Name": "J-Sh-1001", "Project_Name_Ref__c": "JBR Beach Walk Residences", "Unit_Ext_Id__c": "unit-j-1", "Tower_Name__c": "Shore", "Floor__c": 10, "Unit_Number__c": "Sh-1001", "Unit_Type__c": "1BR", "Carpet_Area__c": 750, "Price__c": 1400.0, "Price_Per_Sqft__c": 1867, "Facing__c": "Beach View", "Is_Available__c": True, "Features__c": ""},
    {"Name": "J-W-1801", "Project_Name_Ref__c": "JBR Beach Walk Residences", "Unit_Ext_Id__c": "unit-j-2", "Tower_Name__c": "Wave", "Floor__c": 18, "Unit_Number__c": "W-1801", "Unit_Type__c": "3BR", "Carpet_Area__c": 2000, "Price__c": 4200.0, "Price_Per_Sqft__c": 2100, "Facing__c": "Marina View", "Is_Available__c": True, "Features__c": "Beach Access, Smart Lock"},
    {"Name": "H-E-0801", "Project_Name_Ref__c": "Dubai Hills Grove", "Unit_Ext_Id__c": "unit-h-1", "Tower_Name__c": "Elm", "Floor__c": 8, "Unit_Number__c": "E-0801", "Unit_Type__c": "2BR", "Carpet_Area__c": 1250, "Price__c": 1720.0, "Price_Per_Sqft__c": 1376, "Facing__c": "Park View", "Is_Available__c": True, "Features__c": ""},
    {"Name": "H-M-1001", "Project_Name_Ref__c": "Dubai Hills Grove", "Unit_Ext_Id__c": "unit-h-2", "Tower_Name__c": "Maple", "Floor__c": 10, "Unit_Number__c": "M-1001", "Unit_Type__c": "4BR", "Carpet_Area__c": 3200, "Price__c": 4900.0, "Price_Per_Sqft__c": 1531, "Facing__c": "Golf View", "Is_Available__c": True, "Features__c": "Park View, Balcony Garden"},
    {"Name": "C-H-1201", "Project_Name_Ref__c": "Creek Harbour Vista", "Unit_Ext_Id__c": "unit-c-1", "Tower_Name__c": "Heron", "Floor__c": 12, "Unit_Number__c": "H-1201", "Unit_Type__c": "2BR", "Carpet_Area__c": 1150, "Price__c": 2220.0, "Price_Per_Sqft__c": 1930, "Facing__c": "Creek View", "Is_Available__c": True, "Features__c": ""},
    {"Name": "C-F-0801", "Project_Name_Ref__c": "Creek Harbour Vista", "Unit_Ext_Id__c": "unit-c-2", "Tower_Name__c": "Flamingo", "Floor__c": 8, "Unit_Number__c": "F-0801", "Unit_Type__c": "3BR", "Carpet_Area__c": 2200, "Price__c": 3960.0, "Price_Per_Sqft__c": 1800, "Facing__c": "Sanctuary View", "Is_Available__c": True, "Features__c": "Creek View, Art-Deco Interiors"},
    {"Name": "S-L-0601", "Project_Name_Ref__c": "Sobha Hartland Sanctuary", "Unit_Ext_Id__c": "unit-s-1", "Tower_Name__c": "Lotus", "Floor__c": 6, "Unit_Number__c": "L-0601", "Unit_Type__c": "2BR", "Carpet_Area__c": 1300, "Price__c": 1927.0, "Price_Per_Sqft__c": 1482, "Facing__c": "Lagoon View", "Is_Available__c": True, "Features__c": ""},
    {"Name": "S-Se-1001", "Project_Name_Ref__c": "Sobha Hartland Sanctuary", "Unit_Ext_Id__c": "unit-s-2", "Tower_Name__c": "Serenity", "Floor__c": 10, "Unit_Number__c": "Se-1001", "Unit_Type__c": "4BR", "Carpet_Area__c": 3500, "Price__c": 5636.0, "Price_Per_Sqft__c": 1610, "Facing__c": "Garden View", "Is_Available__c": True, "Features__c": ""},
    {"Name": "F-Sp-0801", "Project_Name_Ref__c": "Al Furjan Active Living", "Unit_Ext_Id__c": "unit-f-1", "Tower_Name__c": "Sprint", "Floor__c": 8, "Unit_Number__c": "Sp-0801", "Unit_Type__c": "2BR", "Carpet_Area__c": 1100, "Price__c": 1200.0, "Price_Per_Sqft__c": 1091, "Facing__c": "Park View", "Is_Available__c": True, "Features__c": ""},
    {"Name": "F-R-1001", "Project_Name_Ref__c": "Al Furjan Active Living", "Unit_Ext_Id__c": "unit-f-2", "Tower_Name__c": "Rally", "Floor__c": 10, "Unit_Number__c": "R-1001", "Unit_Type__c": "3BR", "Carpet_Area__c": 1750, "Price__c": 2100.0, "Price_Per_Sqft__c": 1200, "Facing__c": "City View", "Is_Available__c": True, "Features__c": ""},
    {"Name": "DI-G-2001", "Project_Name_Ref__c": "DIFC Living Residences", "Unit_Ext_Id__c": "unit-di-1", "Tower_Name__c": "The Gate", "Floor__c": 20, "Unit_Number__c": "G-2001", "Unit_Type__c": "2BR", "Carpet_Area__c": 1400, "Price__c": 3500.0, "Price_Per_Sqft__c": 2500, "Facing__c": "DIFC View", "Is_Available__c": True, "Features__c": "Smart Home Kit, Italian Marble"},
    {"Name": "DI-V-3001", "Project_Name_Ref__c": "DIFC Living Residences", "Unit_Ext_Id__c": "unit-di-2", "Tower_Name__c": "The Vault", "Floor__c": 30, "Unit_Number__c": "V-3001", "Unit_Type__c": "3BR", "Carpet_Area__c": 2400, "Price__c": 7200.0, "Price_Per_Sqft__c": 3000, "Facing__c": "Skyline View", "Is_Available__c": True, "Features__c": "Miele Kitchen, Italian Marble"},
    {"Name": "JV-G-0501", "Project_Name_Ref__c": "Jumeirah Village Oasis", "Unit_Ext_Id__c": "unit-jv-1", "Tower_Name__c": "Garden", "Floor__c": 5, "Unit_Number__c": "G-0501", "Unit_Type__c": "1BR", "Carpet_Area__c": 700, "Price__c": 580.0, "Price_Per_Sqft__c": 829, "Facing__c": "Garden View", "Is_Available__c": True, "Features__c": ""},
    {"Name": "JV-B-0801", "Project_Name_Ref__c": "Jumeirah Village Oasis", "Unit_Ext_Id__c": "unit-jv-2", "Tower_Name__c": "Bloom", "Floor__c": 8, "Unit_Number__c": "B-0801", "Unit_Type__c": "2BR", "Carpet_Area__c": 1100, "Price__c": 1050.0, "Price_Per_Sqft__c": 955, "Facing__c": "Community View", "Is_Available__c": True, "Features__c": ""},
    {"Name": "BW-A-2001", "Project_Name_Ref__c": "Bluewaters Living", "Unit_Ext_Id__c": "unit-bw-1", "Tower_Name__c": "Azure", "Floor__c": 20, "Unit_Number__c": "A-2001", "Unit_Type__c": "2BR", "Carpet_Area__c": 1400, "Price__c": 4200.0, "Price_Per_Sqft__c": 3000, "Facing__c": "Ain Dubai View", "Is_Available__c": True, "Features__c": "Premium Interiors, Smart Home"},
    {"Name": "BW-S-2501", "Project_Name_Ref__c": "Bluewaters Living", "Unit_Ext_Id__c": "unit-bw-2", "Tower_Name__c": "Sapphire", "Floor__c": 25, "Unit_Number__c": "S-2501", "Unit_Type__c": "3BR", "Carpet_Area__c": 2200, "Price__c": 7500.0, "Price_Per_Sqft__c": 3409, "Facing__c": "Sea View", "Is_Available__c": True, "Features__c": "Premium Interiors, Beach Club Access"},
]


def seed_projects():
    print("📦 Seeding projects...")
    # Check what already exists
    existing = {}
    try:
        result = sf.query("SELECT Id, Project_Ext_Id__c FROM Property_Project__c")
        existing = {r["Project_Ext_Id__c"]: r["Id"] for r in result["records"] if r.get("Project_Ext_Id__c")}
    except Exception:
        pass

    success = 0
    for proj in PROJECTS:
        ext_id = proj["Project_Ext_Id__c"]
        if ext_id in existing:
            print(f"  ⏭️  {proj['Name']} (already exists)")
            success += 1
            continue
        try:
            result = sf.Property_Project__c.create(proj)
            print(f"  ✅ {proj['Name']} → {result['id']}")
            success += 1
        except Exception as e:
            print(f"  ❌ {proj['Name']}: {str(e)[:200]}")
    print(f"\n  Projects: {success}/{len(PROJECTS)}")
    return success


def seed_units():
    print("\n🏠 Seeding units...")
    # Check what already exists
    existing = {}
    try:
        result = sf.query("SELECT Id, Unit_Ext_Id__c FROM Property_Unit__c")
        existing = {r["Unit_Ext_Id__c"]: r["Id"] for r in result["records"] if r.get("Unit_Ext_Id__c")}
    except Exception:
        pass

    success = 0
    for unit in SAMPLE_UNITS:
        ext_id = unit["Unit_Ext_Id__c"]
        if ext_id in existing:
            print(f"  ⏭️  {unit['Name']} (already exists)")
            success += 1
            continue
        try:
            result = sf.Property_Unit__c.create(unit)
            print(f"  ✅ {unit['Name']} ({unit['Unit_Type__c']}) → {result['id']}")
            success += 1
        except Exception as e:
            print(f"  ❌ {unit['Name']}: {str(e)[:200]}")
    print(f"\n  Units: {success}/{len(SAMPLE_UNITS)}")
    return success


def verify():
    print("\n" + "=" * 70)
    print("  🔍 VERIFICATION — Reading data back from Salesforce")
    print("=" * 70)

    # Projects
    result = sf.query(
        "SELECT Id, Name, Developer__c, City__c, Price_Min__c, Price_Max__c, "
        "Status__c, Possession_Date__c, Total_Units__c "
        "FROM Property_Project__c ORDER BY Name"
    )
    records = result["records"]
    print(f"\n  📋 Property_Project__c — {len(records)} records:\n")
    print(f"  {'Name':<35} {'Developer':<22} {'Price(K)':<18} {'Possession':<16} {'Units':>6}")
    print(f"  {'─'*35} {'─'*22} {'─'*18} {'─'*16} {'─'*6}")
    for r in records:
        pmin = r.get("Price_Min__c") or 0
        pmax = r.get("Price_Max__c") or 0
        units = r.get("Total_Units__c") or 0
        print(f"  {r['Name']:<35} {(r.get('Developer__c') or ''):<22} {pmin:>7.0f}-{pmax:<8.0f} {(r.get('Possession_Date__c') or ''):<16} {units:>6.0f}")

    # Units
    result2 = sf.query(
        "SELECT Id, Name, Project_Name_Ref__c, Unit_Type__c, Price__c, "
        "Carpet_Area__c, Tower_Name__c, Floor__c, Facing__c, Is_Available__c "
        "FROM Property_Unit__c ORDER BY Project_Name_Ref__c, Unit_Type__c"
    )
    records2 = result2["records"]
    print(f"\n  📋 Property_Unit__c — {len(records2)} records:\n")
    print(f"  {'Unit':<13} {'Project':<32} {'Type':<10} {'Tower':<12} {'Floor':>5} {'Price(K)':>9} {'Area':>6} {'Facing':<18} {'Avail'}")
    print(f"  {'─'*13} {'─'*32} {'─'*10} {'─'*12} {'─'*5} {'─'*9} {'─'*6} {'─'*18} {'─'*5}")
    for r in records2:
        avail = "✓" if r.get("Is_Available__c") else "✗"
        print(f"  {r['Name']:<13} {(r.get('Project_Name_Ref__c') or ''):<32} {(r.get('Unit_Type__c') or ''):<10} {(r.get('Tower_Name__c') or ''):<12} {(r.get('Floor__c') or 0):>5.0f} {(r.get('Price__c') or 0):>9.0f} {(r.get('Carpet_Area__c') or 0):>6.0f} {(r.get('Facing__c') or ''):<18} {avail}")

    print(f"\n  ✅ Total: {len(records)} projects, {len(records2)} units in Salesforce")


if __name__ == "__main__":
    seed_projects()
    seed_units()
    verify()
    print("\n🎉 Done!")
