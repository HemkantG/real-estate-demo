"""Debug: try creating ONE field and show full response."""
import requests, json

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
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}

# Try creating a simple Text field on Property_Project__c
payload = {
    "FullName": "Property_Project__c.Developer__c",
    "Metadata": {
        "label": "Developer",
        "type": "Text",
        "length": 100,
    },
}

print("Attempting to create field...")
print(f"Payload: {json.dumps(payload, indent=2)}")

r = requests.post(f"{BASE}/services/data/v60.0/tooling/sobjects/CustomField",
                   headers=HEADERS, json=payload)
print(f"\nHTTP {r.status_code}")
print(f"Response: {r.text}")

# Also try via the CustomField describe to see what we're working with
print("\n\nDescribing existing custom fields on Property_Project__c:")
q = "SELECT Id, DeveloperName, TableEnumOrId FROM CustomFieldDefinition WHERE TableEnumOrId = 'Property_Project__c'"
r2 = requests.get(f"{BASE}/services/data/v60.0/tooling/query",
                   headers=HEADERS, params={"q": q})
print(f"HTTP {r2.status_code}")
if r2.status_code == 200:
    recs = r2.json().get("records", [])
    print(f"Found {len(recs)} custom fields")
    for rec in recs:
        print(f"  {rec.get('DeveloperName')} (Id: {rec.get('Id')})")
else:
    print(r2.text[:500])
