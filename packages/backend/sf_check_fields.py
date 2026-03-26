"""Check what fields exist on deployed objects."""
import requests
from simple_salesforce import Salesforce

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

for obj in ["Property_Project__c", "Property_Unit__c"]:
    try:
        desc = sf.restful(f"sobjects/{obj}/describe")
        custom_fields = [f["name"] for f in desc["fields"] if f["custom"]]
        print(f"\n{obj} — {len(custom_fields)} custom fields:")
        for f in sorted(custom_fields):
            print(f"  {f}")
    except Exception as e:
        print(f"\n{obj} — ERROR: {e}")

# Also check existing project records
try:
    result = sf.query("SELECT Id, Name FROM Property_Project__c LIMIT 3")
    print(f"\nExisting projects: {len(result['records'])}")
    for r in result["records"]:
        print(f"  {r['Id']}: {r['Name']}")
except Exception as e:
    print(f"\nProject query error: {e}")
