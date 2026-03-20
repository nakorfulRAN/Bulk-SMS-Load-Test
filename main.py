"""
SMS Bulk Blast Sender
Reads Ghanaian contacts from zip archive and sends bulk SMS messages via API.
Supports configurable batch sizes for incremental contact loading.
"""

import requests
import pandas as pd
import zipfile
import json
import urllib3

# Disable SSL warnings for self-signed certificates (testing only)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ============================================================================
# API CONFIGURATION
# ============================================================================

# Production API endpoint for sending bulk SMS messages
API_URL = "https://unify_test.rancardmobility.com/api/v2/sms/sendMessage"

# Alternative local testing endpoint (commented out)
# API_URL = "http://localhost:9100/api/v2/sms/sendMessage"

# JWT bearer token for API authentication (expires: 2026-01-31)
AUTH_TOKEN = (
    "eyJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJodHRwczovL3VuaWZ5X3Rlc3QucmFuY2FyZG1vYmlsaXR5LmNvbSIs"
    "InN1YiI6Im5pY2hvbGFzLmFrb3JmdWw2OEBnbWFpbC5jb20iLCJmdWxsX25hbWUiOiJGcmFueiBXYWduZXIi"
    "LCJwaG9uZV9udW1iZXIiOiIrMjMzNTUzNDUyNzcyIiwiZW1haWwiOiJuaWNob2xhcy5ha29yZnVsNjhAZ21h"
    "aWwuY29tIiwiaWF0IjoxNzYzNTUxOTk5LCJleHAiOjE3NjYxNDM5OTl9.P6RdSmMYOcr3kPwxEH432kdKrlA0"
    "RecwRp1IsL-wh65VksX84nl748978WwBo25DpbCCM7Iq16Brm2R0faxlgg"
)

# ============================================================================
# CONTACT BATCH CONFIGURATION
# ============================================================================

# Path to zip file containing all contact batches
ZIP_FILE_PATH = "ghana_contacts_2M.zip"

# Number of contacts to load and send per request
# Adjust based on API limits and testing needs:
#   - 1_600_000: Send 1.6 million contacts per request
#   - 100_000: Send 100k contacts per request
#   - 10_000: Send 10k contacts per request  
#   - 1_000: Send 1k contacts per request (current)
#   - 10: Send 10 contacts per request (minimal for testing)
TARGET_CONTACT_COUNT = 1_000

# ============================================================================
# SMS CAMPAIGN CONFIGURATION
# ============================================================================

# Sender ID displayed to recipients (max 11 characters typically)
SMS_SENDER_ID = "Wagner"

# SMS message content to send in bulk campaign
# Examples: "BulkPush-100k", "BulkPush-1M", "Test Message"
SMS_MESSAGE_CONTENT = "BulkPush-1M"

# Scheduled campaign start date (format: YYYY-MM-DD HH:MM:SS)
CAMPAIGN_START_DATE = "2025-11-01 13:50:00"

# Scheduled campaign end date (format: YYYY-MM-DD HH:MM:SS)
CAMPAIGN_END_DATE = "2025-11-26 17:21:30"

# Unique bundle identifier for tracking this campaign
BUNDLE_ID = "demo-bulk-100k"

# HTTP request timeout in seconds (prevents indefinite hanging)
REQUEST_TIMEOUT_SECONDS = 30

# Response text preview length to avoid dumping gigabytes of data
RESPONSE_PREVIEW_LENGTH = 500


def load_contacts_from_zip(zip_file_path, contact_limit):
    """
    Load phone contacts from batched CSV files within a zip archive.
    
    Efficiently loads contacts sequentially until reaching the specified limit,
    minimizing memory usage by processing files one at a time.
    
    Args:
        zip_file_path (str): Path to the zip file containing CSV batches
        contact_limit (int): Maximum number of contacts to load
        
    Returns:
        list: Phone numbers extracted from the contacts up to the limit
    """
    contacts = []

    with zipfile.ZipFile(zip_file_path, "r") as zip_archive:
        # Get sorted list of CSV files in the zip (ensures consistent order)
        csv_files = sorted(zip_archive.namelist())

        for csv_file in csv_files:
            # Open and read CSV file from zip (no disk I/O needed)
            with zip_archive.open(csv_file) as file_handle:
                dataframe = pd.read_csv(file_handle)
                phone_numbers = dataframe["number"].tolist()

                # Add phone numbers until we reach the target count
                for phone_number in phone_numbers:
                    contacts.append(phone_number)
                    if len(contacts) >= contact_limit:
                        return contacts

    return contacts


def send_bulk_sms(contacts):
    """
    Send bulk SMS to a list of phone numbers via the SMS API.
    
    Constructs the API payload with campaign details and sends the request
    to the configured SMS gateway endpoint.
    
    Args:
        contacts (list): List of phone numbers to send SMS to
        
    Returns:
        requests.Response: API response object containing status and response text
    """
    # Construct the SMS campaign payload for the API
    payload = {
        "senderId": SMS_SENDER_ID,
        "contacts": contacts,
        "campaignName": "",
        "message": SMS_MESSAGE_CONTENT,
        "scheduled": False,
        "bundleId": BUNDLE_ID,
        "smsBundleCount": 0,  # 0 = SMS bundle disabled
        "startDate": CAMPAIGN_START_DATE,
        "endDate": CAMPAIGN_END_DATE,
        "scheduleType": "one",
        "hasPlaceholders": False
    }

    # Set up HTTP headers with content type and bearer token authentication
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {AUTH_TOKEN}"
    }

    print(f"\nSending SMS to {len(contacts):,} contacts...")
    print(f"Message: '{SMS_MESSAGE_CONTENT}'")
    print(f"Sender ID: {SMS_SENDER_ID}")
    
    # Send POST request to SMS API endpoint
    response = requests.post(
        API_URL,
        headers=headers,
        data=json.dumps(payload),
        verify=False,
        timeout=REQUEST_TIMEOUT_SECONDS
    )

    # Display response details
    print(f"\n--- API Response ---")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text[:RESPONSE_PREVIEW_LENGTH]}")
    
    if len(response.text) > RESPONSE_PREVIEW_LENGTH:
        print(f"... (truncated)")

    return response


if __name__ == "__main__":
    print("=== SMS Bulk Blast Campaign ===\n")
    
    # Load contacts from zip archive
    print(f"Loading contacts from: {ZIP_FILE_PATH}")
    print(f"Target count: {TARGET_CONTACT_COUNT:,} contacts\n")
    
    contacts = load_contacts_from_zip(ZIP_FILE_PATH, TARGET_CONTACT_COUNT)
    print(f"✓ Successfully loaded {len(contacts):,} contacts")
    
    # Send bulk SMS campaign
    send_bulk_sms(contacts)
    
    print("\n✓ Campaign submission complete")
