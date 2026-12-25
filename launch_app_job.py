import requests
import getpass

AAP_URL = "https://sandbox-aap-jawad-hussain-dev.apps.rm1.0a51.p1.openshiftapps.com/"
TOKEN = getpass.getpass("Enter AAP API token: ")

url = f"{AAP_URL.rstrip('/')}/api/controller/v2/job_templates/11/launch/"

headers = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

response = requests.post(
    url,
    headers=headers,
    json={},
    timeout=30
)

print("HTTP Status:", response.status_code)
print("Response:", response.text)

response.raise_for_status()