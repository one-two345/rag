import requests

BASE_URL = "http://localhost:8000"  # adjust if deployed


def request_chat():
    payload = {"query": "Finalize AI MVP", "top_k": 3}
    response = requests.post(f"{BASE_URL}/chat", json=payload)
    print("\n💬 Chat Response:")
    print(response.status_code)
    try:
        print(response.json())
    except Exception:
        print(response.text)


def request_weekly_plan():
    payload = {
        "key_result": "Increase user engagement by 20% this quarter",
        "top_k": 5
    }
    response = requests.post(f"{BASE_URL}/weekly-plan", json=payload)
    print("\n📅 Weekly Plan Response:")
    print(response.status_code)
    try:
        print(response.json())
    except Exception:
        print(response.text)


def request_daily_plan():
    payload = {
        "annual_key_result": "Expand market share in East Africa by 2025",
        "top_k": 5
    }
    response = requests.post(f"{BASE_URL}/daily-plan", json=payload)
    print("\n🗓️ Daily Plan Response:")
    print(response.status_code)
    try:
        print(response.json())
    except Exception:
        print(response.text)


if __name__ == "__main__":
    request_chat()
    request_weekly_plan()
    request_daily_plan()
