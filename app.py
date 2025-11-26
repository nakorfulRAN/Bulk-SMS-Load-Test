import pandas as pd
import random, string, zipfile


def random_name():
    first = ''.join(random.choices(string.ascii_lowercase, k=6)).capitalize()
    last = ''.join(random.choices(string.ascii_lowercase, k=7)).capitalize()
    return first, last


def random_ghana_number():
    prefixes = ['024', '054', '055', '059', '020', '050', '026', '056', '027']
    prefix = random.choice(prefixes)
    suffix = ''.join(random.choices("0123456789", k=7))
    return prefix + suffix


def random_email(first, last):
    return f"{first.lower()}.{last.lower()}@example.com"


total_contacts = 1000000
batch_size = 12000
total_batches = total_contacts // batch_size

zip_path = "ghana_contacts_1M.zip"

with zipfile.ZipFile(zip_path, 'w') as z:
    for batch in range(1, total_batches + 1):
        rows = []
        for _ in range(batch_size):
            first, last = random_name()
            num = random_ghana_number()
            email = random_email(first, last)
            rows.append(["", first, last, num, "Ghana", email])

        df = pd.DataFrame(rows, columns=["title", "firstname", "lastname", "number", "country", "email"])
        csv_name = f"ghana_contacts_batch_{batch}.csv"
        df.to_csv(csv_name, index=False)
        z.write(csv_name, arcname=csv_name)