"""
Create all custom fields on Property_Project__c and Property_Unit__c
via the Tooling API.
"""
import requests, json, time

SF_CLIENT_ID = "3MVG9.Houp75EVdYEcDjoGbP_L47SlCf4Vup4JVNI0yyZQFJqMaezrMVMDHhjVCkDeROYvxCs9SL5LpNpblch"
SF_CLIENT_SECRET = "C293438215039F5E739D3832A52B85816565B419EFCBB7EDE957FACD7E88C122"
SF_URL = "https://pocalternativetoagentforce-dev-ed.develop.my.salesforce.com"

# Auth
resp = requests.post(f"{SF_URL}/services/oauth2/token", data={
    "grant_type": "client_credentials",
    "client_id": SF_CLIENT_ID,
    "client_secret": SF_CLIENT_SECRET,
})
data = resp.json()
TOKEN = data["access_token"]
BASE = data["instance_url"]
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}
print(f"✅ Authenticated")


def get_object_id(dev_name):
    """Get the Tooling API Id for a custom object."""
    q = f"SELECT Id, DeveloperName FROM CustomObject WHERE DeveloperName = '{dev_name}'"
    r = requests.get(f"{BASE}/services/data/v60.0/tooling/query", headers=HEADERS,
                     params={"q": q})
    recs = r.json().get("records", [])
    return recs[0]["Id"] if recs else None


def create_field(object_api_name, field_name, metadata):
    """Create a single custom field via Tooling API."""
    payload = {
        "FullName": f"{object_api_name}.{field_name}",
        "Metadata": metadata,
    }
    r = requests.post(f"{BASE}/services/data/v60.0/tooling/sobjects/CustomField",
                      headers=HEADERS, json=payload)
    if r.status_code in (200, 201):
        print(f"  ✅ {field_name}")
        return True
    else:
        txt = r.text[:300]
        if "DUPLICATE" in txt.upper() or "duplicate" in txt.lower():
            print(f"  ⏭️  {field_name} (already exists)")
            return True
        print(f"  ❌ {field_name}: {r.status_code} — {txt}")
        return False


# Get object IDs
proj_id = get_object_id("Property_Project")
unit_id = get_object_id("Property_Unit")
print(f"Property_Project ID: {proj_id}")
print(f"Property_Unit ID: {unit_id}")

if not proj_id or not unit_id:
    print("❌ Could not find custom objects — run sf_setup.py first")
    exit(1)

# ── Property_Project__c fields ──
print(f"\n📐 Adding fields to Property_Project__c...")
proj_fields = [
    ("Developer__c",       {"label": "Developer", "type": "Text", "length": 100}),
    ("Description__c",     {"label": "Description", "type": "LongTextArea", "length": 32000, "visibleLines": 5}),
    ("Tagline__c",         {"label": "Tagline", "type": "Text", "length": 255}),
    ("Address__c",         {"label": "Address", "type": "Text", "length": 255}),
    ("City__c",            {"label": "City", "type": "Text", "length": 100}),
    ("Latitude__c",        {"label": "Latitude", "type": "Number", "precision": 10, "scale": 6}),
    ("Longitude__c",       {"label": "Longitude", "type": "Number", "precision": 10, "scale": 6}),
    ("RERA_Number__c",     {"label": "RERA Number", "type": "Text", "length": 50}),
    ("Status__c",          {"label": "Status", "type": "Text", "length": 20}),
    ("Possession_Date__c", {"label": "Possession Date", "type": "Text", "length": 50}),
    ("Total_Units__c",     {"label": "Total Units", "type": "Number", "precision": 6, "scale": 0}),
    ("Price_Min__c",       {"label": "Price Min AED K", "type": "Currency", "precision": 12, "scale": 1}),
    ("Price_Max__c",       {"label": "Price Max AED K", "type": "Currency", "precision": 12, "scale": 1}),
    ("Highlights__c",      {"label": "Highlights", "type": "LongTextArea", "length": 5000, "visibleLines": 3}),
    ("Hero_Image__c",      {"label": "Hero Image URL", "type": "Url"}),
    ("Project_Ext_Id__c",  {"label": "External Project ID", "type": "Text", "length": 50}),
]

for fname, meta in proj_fields:
    create_field("Property_Project__c", fname, meta)
    time.sleep(1)  # rate limit

# ── Property_Unit__c fields ──
print(f"\n📐 Adding fields to Property_Unit__c...")
unit_fields = [
    ("Project_Name_Ref__c", {"label": "Project Name", "type": "Text", "length": 255}),
    ("Tower_Name__c",       {"label": "Tower Name", "type": "Text", "length": 100}),
    ("Floor__c",            {"label": "Floor", "type": "Number", "precision": 4, "scale": 0}),
    ("Unit_Number__c",      {"label": "Unit Number", "type": "Text", "length": 20}),
    ("Unit_Type__c",        {"label": "Unit Type", "type": "Text", "length": 20}),
    ("Carpet_Area__c",      {"label": "Carpet Area sqft", "type": "Number", "precision": 8, "scale": 0}),
    ("Price__c",            {"label": "Price AED K", "type": "Currency", "precision": 12, "scale": 1}),
    ("Price_Per_Sqft__c",   {"label": "Price Per Sqft", "type": "Currency", "precision": 10, "scale": 0}),
    ("Facing__c",           {"label": "Facing", "type": "Text", "length": 50}),
    ("Is_Available__c",     {"label": "Is Available", "type": "Checkbox", "defaultValue": "true"}),
    ("Features__c",         {"label": "Features", "type": "LongTextArea", "length": 5000, "visibleLines": 3}),
    ("Unit_Ext_Id__c",      {"label": "External Unit ID", "type": "Text", "length": 50}),
]

for fname, meta in unit_fields:
    create_field("Property_Unit__c", fname, meta)
    time.sleep(1)

print("\n✅ All fields created!")
