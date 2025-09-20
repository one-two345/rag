import requests
import os
import json
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get token and tenant ID from .env
JWT_TOKEN = os.getenv("JWT_TOKEN")
TENANT_ID = os.getenv("TENANT_ID")

# Endpoint URL
url = "https://test-org-emp.ienetworks.co/api/v1/users?branchId=&departmentId=&searchString=&deletedAt=null&gender=&page=1&limit=10"

# Request headers
headers = {
    "Authorization": f"Bearer {JWT_TOKEN}",
    "Content-Type": "application/json",
    "tenantId": TENANT_ID
}

# Send GET request
response = requests.get(url, headers=headers)

# Raise error if failed
response.raise_for_status()

# Save response JSON to file
data = response.json()
with open("plan_tasks.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=4)

print("✅ Data saved to plan_tasks.json")