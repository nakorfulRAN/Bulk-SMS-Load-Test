"""
Ghanaian Contact Data Generator
Generates dummy Ghanaian contacts for SMS bulk blast testing.
Creates batched CSV files and stores them in a zip archive.
"""

import pandas as pd
import random
import string
import zipfile
from io import StringIO

# ============================================================================
# CONFIGURATION CONSTANTS
# ============================================================================

# Total number of contacts to generate (2 million for comprehensive testing)
TOTAL_CONTACTS = 2_000_000

# Number of contacts per batch CSV file (12,000 contacts per file)
BATCH_SIZE = 12_000

# Output zip file path containing all contact batches
ZIP_OUTPUT_PATH = "ghana_contacts_2M.zip"

# ============================================================================
# GHANA-SPECIFIC PHONE PREFIXES
# ============================================================================

# Valid Ghanaian mobile network operator prefixes
GHANA_PHONE_PREFIXES = ['024', '054', '055', '059', '020', '050', '026', '056', '027']

# Length of random digit suffix for phone numbers (7 digits)
PHONE_SUFFIX_LENGTH = 7

# ============================================================================
# NAME GENERATION CONSTANTS
# ============================================================================

# Length of randomly generated first names (6 characters)
FIRST_NAME_LENGTH = 6

# Length of randomly generated last names (7 characters)
LAST_NAME_LENGTH = 7

# ============================================================================
# CSV COLUMN CONFIGURATION
# ============================================================================

CSV_COLUMNS = ["title", "firstname", "lastname", "number", "country", "email"]
DEFAULT_COUNTRY = "Ghana"
DEFAULT_EMAIL_DOMAIN = "example.com"
DEFAULT_TITLE = ""  # Empty title field for all contacts


def random_name():
    """
    Generate random first and last names.
    
    Returns:
        tuple: (first_name, last_name) with capitalized formatting
    """
    first = ''.join(random.choices(string.ascii_lowercase, k=FIRST_NAME_LENGTH)).capitalize()
    last = ''.join(random.choices(string.ascii_lowercase, k=LAST_NAME_LENGTH)).capitalize()
    return first, last


def random_ghana_number():
    """
    Generate a valid Ghanaian phone number with appropriate prefix and random suffix.
    
    Returns:
        str: Valid Ghanaian phone number (10 digits: prefix + suffix)
    """
    prefix = random.choice(GHANA_PHONE_PREFIXES)
    suffix = ''.join(random.choices("0123456789", k=PHONE_SUFFIX_LENGTH))
    return prefix + suffix


def random_email(first, last):
    """
    Generate a simple email address from first and last names.
    
    Args:
        first (str): First name
        last (str): Last name
        
    Returns:
        str: Email address in format firstname.lastname@example.com
    """
    return f"{first.lower()}.{last.lower()}@{DEFAULT_EMAIL_DOMAIN}"


def generate_and_zip_contacts():
    """
    Generate dummy contact data in batches and store in a zip file.
    
    This function:
    1. Calculates total batches needed
    2. Generates contacts batch by batch
    3. Creates CSV dataframes in memory (more efficient than disk I/O)
    4. Directly writes CSVs to zip without intermediate file storage
    """
    # Calculate number of batches needed to reach total contacts
    total_batches = TOTAL_CONTACTS // BATCH_SIZE
    
    print(f"Generating {TOTAL_CONTACTS:,} contacts in {total_batches} batches...")
    print(f"Batch size: {BATCH_SIZE:,} contacts per file")
    print(f"Output: {ZIP_OUTPUT_PATH}\n")
    
    with zipfile.ZipFile(ZIP_OUTPUT_PATH, 'w', compression=zipfile.ZIP_DEFLATED) as zip_file:
        for batch_num in range(1, total_batches + 1):
            # Generate contact rows for this batch
            contact_rows = []
            
            for _ in range(BATCH_SIZE):
                first, last = random_name()
                phone_number = random_ghana_number()
                email = random_email(first, last)
                
                # Create contact record: [title, firstname, lastname, number, country, email]
                contact_rows.append([DEFAULT_TITLE, first, last, phone_number, DEFAULT_COUNTRY, email])
            
            # Create DataFrame from batch data
            dataframe = pd.DataFrame(contact_rows, columns=CSV_COLUMNS)
            
            # Write DataFrame to CSV string buffer (in-memory) instead of disk
            csv_buffer = StringIO()
            dataframe.to_csv(csv_buffer, index=False)
            
            # Add CSV string to zip archive without writing to disk first
            csv_filename = f"ghana_contacts_batch_{batch_num}.csv"
            zip_file.writestr(csv_filename, csv_buffer.getvalue())
            
            # Progress indicator
            if batch_num % 10 == 0:
                print(f"  ✓ Batch {batch_num:,}/{total_batches} completed")
    
    print(f"\n✓ Successfully generated {TOTAL_CONTACTS:,} contacts")
    print(f"✓ Zip file created: {ZIP_OUTPUT_PATH}")


if __name__ == "__main__":
    generate_and_zip_contacts()

