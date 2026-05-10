import requests
import json
import time

def test_call_end_webhook():
    url = "http://127.0.0.1:8000/webhook"
    
    payload = {
        "event_type": "call_end",
        "data": {
            "call_id": "call_abc_123",
            "agent_id": "agent_xyz_789",
            "customer_number": "+15550123456",
            "start_timestamp": int(time.time() - 300) * 1000,
            "end_timestamp": int(time.time()) * 1000,
            "duration": 300,
            "transcript_url": "https://api.retellai.com/v1/get-transcript/call_abc_123",
            "audio_url": "https://api.retellai.com/v1/get-audio/call_abc_123",
            "metadata": {
                "campaign": "summer_sale",
                "source": "facebook_ads"
            }
        }
    }

    print(f"Sending mock 'call_end' payload to {url}...")
    try:
        response = requests.post(url, json=payload)
        print(f"Response Status Code: {response.status_code}")
        print(f"Response Body: {response.json()}")
    except Exception as e:
        print(f"Error sending webhook: {e}")

if __name__ == "__main__":
    # Note: Ensure main.py is running before executing this script
    test_call_end_webhook()
