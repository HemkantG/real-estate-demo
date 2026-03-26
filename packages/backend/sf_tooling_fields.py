"""Query fields from Tooling API perspective."""
import requests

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

# Get object IDs
for dev_name in ["Property_Project", "Property_Unit"]:
    q = f"SELECT Id, DeveloperName FROM CustomObject WHERE DeveloperName = '{dev_name}'"
    r = requests.get(f"{BASE}/services/data/v60.0/tooling/query", headers=HEADERS, params={"q": q})
    recs = r.json().get("records", [])
    if recs:
        obj_id = recs[0]["Id"]
        print(f"\n{dev_name} — Tooling ID: {obj_id}")

        # Query custom fields via Tooling API
        q2 = f"SELECT Id, DeveloperName, NamespacePrefix, TableEnumOrId FROM CustomField WHERE TableEnumOrId = '{obj_id}'"
        r2 = requests.get(f"{BASE}/services/data/v60.0/tooling/query", headers=HEADERS, params={"q": q2})
        if r2.status_code == 200:
            fields = r2.json().get("records", [])
            print(f"  Custom fields: {len(fields)}")
            for f in fields:
                print(f"    {f['DeveloperName']} (Id: {f['Id']}, ns: {f.get('NamespacePrefix')})")
        else:
            print(f"  Query error: {r2.status_code} — {r2.text[:300]}")
    else:
        print(f"\n{dev_name} — NOT FOUND in Tooling API")
