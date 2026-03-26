"""Check actual API names of all fields on Property_Project__c."""
import requests, json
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
    desc = sf.restful(f"sobjects/{obj}/describe")
    print(f"\n{'='*60}")
    print(f"  {obj} — ALL fields:")
    print(f"{'='*60}")
    for f in desc["fields"]:
        marker = "  ★" if f["custom"] else "   "
        print(f"{marker} {f['name']:<40} label='{f['label']}' type={f['type']}")
