"""Quick check: what fields does the Tooling API CustomObject accept?"""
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
token = data["access_token"]
base = data["instance_url"]
headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

# Describe CustomObject in Tooling API
r = requests.get(f"{base}/services/data/v60.0/tooling/sobjects/CustomObject/describe", headers=headers)
fields = r.json()["fields"]
print("=== Createable fields on Tooling CustomObject ===")
for f in sorted(fields, key=lambda x: x["name"]):
    if f["createable"]:
        print(f"  {f['name']:<30} type={f['type']:<15} required={not f['nillable']}")

# Also describe CustomField
print("\n=== Createable fields on Tooling CustomField ===")
r2 = requests.get(f"{base}/services/data/v60.0/tooling/sobjects/CustomField/describe", headers=headers)
fields2 = r2.json()["fields"]
for f in sorted(fields2, key=lambda x: x["name"]):
    if f["createable"]:
        print(f"  {f['name']:<30} type={f['type']:<15} required={not f['nillable']}")
