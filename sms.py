import requests

API_KEY = "LTAtFN0U6VoUa8qlzhadkI8AEyMPURaWp3uks7wjwrbKcyexjhITPer6yDQIBwXH5zB63iQSWseF7Srj"

def send_sms(mobile, message):
    response = requests.post(
        "https://www.fast2sms.com/dev/bulkV2",
        headers={"authorization": API_KEY},
        json={
            "route": "q",
            "message": message,
            "numbers": str(mobile)
        },
        timeout=20
    )

    data = response.json()
    print("Fast2SMS:", data)

    if data.get("return") is True:
        return True

    print("SMS failed:", data.get("message"))
    return False
