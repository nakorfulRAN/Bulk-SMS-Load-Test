import requests
import pandas as pd
import zipfile
import json
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

API_URL = "https://unify_test.rancardmobility.com/api/v2/sms/sendMessage"
# API_URL = "http://localhost:9100/api/v2/sms/sendMessage"
AUTH_TOKEN = "eyJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJodHRwczovL3VuaWZ5X3Rlc3QucmFuY2FyZG1vYmlsaXR5LmNvbSIsInN1YiI6Im5pY2hvbGFzLmFrb3JmdWw2OEBnbWFpbC5jb20iLCJmdWxsX25hbWUiOiJGcmFueiBXYWduZXIiLCJwaG9uZV9udW1iZXIiOiIrMjMzNTUzNDUyNzcyIiwiZW1haWwiOiJuaWNob2xhcy5ha29yZnVsNjhAZ21haWwuY29tIiwiaWF0IjoxNzYzNTUxOTk5LCJleHAiOjE3NjYxNDM5OTl9.P6RdSmMYOcr3kPwxEH432kdKrlA0RecwRp1IsL-wh65VksX84nl748978WwBo25DpbCCM7Iq16Brm2R0faxlgg"
# AUTH_TOKEN = "eyJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJodHRwOi8vbG9jYWxob3N0OjgwODYiLCJzdWIiOiJuaWNob2xhcy5ha29yZnVsNjhAZ21haWwuY29tIiwiZnVsbF9uYW1lIjoiRnJhbnogV2FnbmVyIiwicGhvbmVfbnVtYmVyIjoiKzIzMzU1MzQ1Mjc3MiIsImVtYWlsIjoibmljaG9sYXMuYWtvcmZ1bDY4QGdtYWlsLmNvbSIsImlhdCI6MTc2MzU1NDcyMywiZXhwIjoxNzY2MTQ2NzIzfQ.wXexq-cvRUAPhuJqdMXtVmFU2c4rHkKMXF5nUrzqWAmSf9ayCtlSgXwPXzi3YM5Al6G_RfG2BdvkPk0cqYgbmQ"

ZIP_FILE = "ghana_contacts_1M.zip"
TARGET_COUNT = 100_000  # how many contacts to send in one request
# TARGET_COUNT = 10_000  # how many contacts to send in one request
# TARGET_COUNT = 1000  # how many contacts to send in one request

SENDER_ID = "Wagner"
# MESSAGE = "BulkPush-100k"
MESSAGE = "BulkPush-10k"


def load_first_100k_contacts(zip_path, limit):
    contacts = []

    with zipfile.ZipFile(zip_path, "r") as z:
        csv_files = sorted(z.namelist())

        for csv_file in csv_files:
            with z.open(csv_file) as f:
                df = pd.read_csv(f)
                numbers = df["number"].tolist()

                for num in numbers:
                    contacts.append(num)
                    if len(contacts) >= limit:
                        return contacts

    return contacts


def send_bulk(contacts):
    payload = {
        "senderId": SENDER_ID,
        "contacts": contacts,
        "campaignName": "",
        "message": MESSAGE,
        "scheduled": False,
        "bundleId": "demo-bulk-100k",
        "smsBundleCount": 0,
        "startDate": "2025-11-01 13:50:00",
        "endDate": "2025-11-26 17:21:30",
        "scheduleType": "one",
        "hasPlaceholders": False
    }

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {AUTH_TOKEN}"
    }

    print(f"Sending {len(contacts)} contacts...")
    response = requests.post(
        API_URL,
        headers=headers,
        data=json.dumps(payload),
        verify=False
    )

    print("Status:", response.status_code)
    print("Response:", response.text[:500])  # avoid dumping megabytes

    return response


if __name__ == "__main__":
    contacts = load_first_100k_contacts(ZIP_FILE, TARGET_COUNT)
    print(f"Loaded {len(contacts)} contacts.")
    send_bulk(contacts)