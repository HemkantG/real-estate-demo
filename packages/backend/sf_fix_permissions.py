"""
Fix field visibility: set all custom fields on Property_Project__c
and Property_Unit__c to visible for the current user's profile.
"""
import requests, json, time, io, zipfile, base64

SF_CLIENT_ID = "3MVG9.Houp75EVdYEcDjoGbP_L47SlCf4Vup4JVNI0yyZQFJqMaezrMVMDHhjVCkDeROYvxCs9SL5LpNpblch"
SF_CLIENT_SECRET = "C293438215039F5E739D3832A52B85816565B419EFCBB7EDE957FACD7E88C122"
SF_URL = "https://pocalternativetoagentforce-dev-ed.develop.my.salesforce.com"

resp = requests.post(f"{SF_URL}/services/oauth2/token", data={
    "grant_type": "client_credentials",
    "client_id": SF_CLIENT_ID,
    "client_secret": SF_CLIENT_SECRET,
})
data = resp.json()
TOKEN = data["access_token"]
BASE = data["instance_url"]
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

# Figure out current user's profile
# Use the identity endpoint from the token response
id_url = requests.post(f"{SF_URL}/services/oauth2/token", data={
    "grant_type": "client_credentials",
    "client_id": SF_CLIENT_ID,
    "client_secret": SF_CLIENT_SECRET,
}).json().get("id", "")
# Example: https://login.salesforce.com/id/00Df600000HgfRaEAJ/005f6000003yzwXAAQ
parts = id_url.rstrip("/").split("/")
user_id = parts[-1] if len(parts) >= 2 else "unknown"
print(f"Current user ID: {user_id}")

# Get profile name
user_detail = requests.get(f"{BASE}/services/data/v60.0/sobjects/User/{user_id}", headers=HEADERS).json()
profile_id = user_detail.get("ProfileId", "")
print(f"Profile ID: {profile_id}")

if profile_id:
    profile_detail = requests.get(f"{BASE}/services/data/v60.0/sobjects/Profile/{profile_id}", headers=HEADERS).json()
    profile_name = profile_detail.get("Name", "")
    print(f"Profile Name: {profile_name}")
else:
    profile_name = "System Administrator"
    print(f"Falling back to profile: {profile_name}")

# Build a permission set that grants access to all our custom fields
project_fields = [
    "Developer__c", "Description__c", "Tagline__c", "Address__c", "City__c",
    "Latitude__c", "Longitude__c", "RERA_Number__c", "Status__c",
    "Possession_Date__c", "Total_Units__c", "Price_Min__c", "Price_Max__c",
    "Highlights__c", "Hero_Image__c", "Project_Ext_Id__c",
]

unit_fields = [
    "Project_Name_Ref__c", "Tower_Name__c", "Floor__c", "Unit_Number__c",
    "Unit_Type__c", "Carpet_Area__c", "Price__c", "Price_Per_Sqft__c",
    "Facing__c", "Is_Available__c", "Features__c", "Unit_Ext_Id__c",
]

# Build field permissions XML for admin profile
field_permissions = ""
for f in project_fields:
    field_permissions += f"""
    <fieldPermissions>
        <field>Property_Project__c.{f}</field>
        <readable>true</readable>
        <editable>true</editable>
    </fieldPermissions>"""

for f in unit_fields:
    field_permissions += f"""
    <fieldPermissions>
        <field>Property_Unit__c.{f}</field>
        <readable>true</readable>
        <editable>true</editable>
    </fieldPermissions>"""

# Use a Permission Set instead (more reliable than Admin profile)
PERMSET_XML = f"""<?xml version="1.0" encoding="UTF-8"?>
<PermissionSet xmlns="http://soap.sforce.com/2006/04/metadata">
    <label>Property Inventory Access</label>
    <description>Full access to Property Project and Unit custom fields</description>
    <hasActivationRequired>false</hasActivationRequired>
    <objectPermissions>
        <object>Property_Project__c</object>
        <allowCreate>true</allowCreate>
        <allowDelete>true</allowDelete>
        <allowEdit>true</allowEdit>
        <allowRead>true</allowRead>
        <viewAllRecords>true</viewAllRecords>
        <modifyAllRecords>true</modifyAllRecords>
    </objectPermissions>
    <objectPermissions>
        <object>Property_Unit__c</object>
        <allowCreate>true</allowCreate>
        <allowDelete>true</allowDelete>
        <allowEdit>true</allowEdit>
        <allowRead>true</allowRead>
        <viewAllRecords>true</viewAllRecords>
        <modifyAllRecords>true</modifyAllRecords>
    </objectPermissions>{field_permissions}
</PermissionSet>"""

PACKAGE_XML = """<?xml version="1.0" encoding="UTF-8"?>
<Package xmlns="http://soap.sforce.com/2006/04/metadata">
    <types>
        <members>Property_Inventory_Access</members>
        <name>PermissionSet</name>
    </types>
    <version>60.0</version>
</Package>"""

# Build zip
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
    zf.writestr("package.xml", PACKAGE_XML)
    zf.writestr("permissionsets/Property_Inventory_Access.permissionset", PERMSET_XML)
buf.seek(0)
zip_bytes = buf.read()

# Deploy via REST Metadata API
deploy_options = {
    "deployOptions": {
        "singlePackage": True,
        "rollbackOnError": True,
    }
}
files = {
    "file": ("deploy.zip", zip_bytes, "application/zip"),
    "json": (None, json.dumps(deploy_options), "application/json"),
}

print("\n📤 Deploying Permission Set...")
r = requests.post(f"{BASE}/services/data/v60.0/metadata/deployRequest",
                   headers=HEADERS, files=files)

if r.status_code in (200, 201):
    deploy_id = r.json().get("id")
    print(f"Deploy ID: {deploy_id}")

    # Poll status
    for attempt in range(20):
        time.sleep(3)
        r2 = requests.get(
            f"{BASE}/services/data/v60.0/metadata/deployRequest/{deploy_id}?includeDetails=true",
            headers=HEADERS)
        if r2.status_code == 200:
            d = r2.json().get("deployResult", r2.json())
            done = d.get("done", False)
            status = d.get("status", "?")
            success = d.get("success", False)
            print(f"  Poll {attempt+1}: status={status}, done={done}, success={success}")
            if done:
                if success:
                    print("✅ Permission Set deployed!")
                else:
                    failures = d.get("details", {}).get("componentFailures", [])
                    if isinstance(failures, dict):
                        failures = [failures]
                    for cf in failures:
                        print(f"  ❌ {cf.get('fullName','?')}: {cf.get('problem','?')}")
                break
        else:
            print(f"  ❌ Poll error: {r2.status_code}")
            break
else:
    print(f"❌ Deploy failed: {r.status_code} — {r.text[:500]}")
    exit(1)

# Now assign the permission set to the current user
print(f"\n📋 Assigning Permission Set to user {user_id}...")

# Find the permission set ID
perm_query = requests.get(
    f"{BASE}/services/data/v60.0/query",
    headers={**HEADERS, "Content-Type": "application/json"},
    params={"q": "SELECT Id FROM PermissionSet WHERE Name = 'Property_Inventory_Access'"}
)
if perm_query.status_code == 200:
    perm_recs = perm_query.json().get("records", [])
    if perm_recs:
        perm_set_id = perm_recs[0]["Id"]
        print(f"Permission Set ID: {perm_set_id}")

        # Check if already assigned
        check = requests.get(
            f"{BASE}/services/data/v60.0/query",
            headers={**HEADERS, "Content-Type": "application/json"},
            params={"q": f"SELECT Id FROM PermissionSetAssignment WHERE PermissionSetId = '{perm_set_id}' AND AssigneeId = '{user_id}'"}
        )
        if check.status_code == 200 and check.json().get("totalSize", 0) > 0:
            print("  ⏭️  Already assigned")
        else:
            # Assign
            assign = requests.post(
                f"{BASE}/services/data/v60.0/sobjects/PermissionSetAssignment",
                headers={**HEADERS, "Content-Type": "application/json"},
                json={"PermissionSetId": perm_set_id, "AssigneeId": user_id}
            )
            if assign.status_code in (200, 201):
                print("  ✅ Permission Set assigned!")
            else:
                print(f"  ❌ Assignment failed: {assign.status_code} — {assign.text[:300]}")
    else:
        print("  ❌ Permission Set not found after deploy")
else:
    print(f"  ❌ Query failed: {perm_query.status_code}")

# Verify fields are now visible
print("\n🔍 Verifying field visibility...")
from simple_salesforce import Salesforce
sf = Salesforce(instance_url=BASE, session_id=TOKEN, version="60.0")
for obj in ["Property_Project__c", "Property_Unit__c"]:
    desc = sf.restful(f"sobjects/{obj}/describe")
    custom = [f["name"] for f in desc["fields"] if f["custom"]]
    print(f"  {obj}: {len(custom)} custom fields visible")
    for f in custom:
        print(f"    {f}")
