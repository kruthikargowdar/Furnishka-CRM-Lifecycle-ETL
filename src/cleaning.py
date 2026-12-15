import re
from datetime import datetime
from dateutil import parser


# -------------------------------
# 1. EMAIL CLEANING
# -------------------------------

def clean_email(value):
    if not value or not str(value).strip():
        return None

    email = str(value).strip().lower()

    # Basic email format validation
    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    if not re.match(pattern, email):
        return None

    return email


# -------------------------------
# 2. PHONE CLEANING
# -------------------------------

def clean_phone(value):
    if not value or not str(value).strip():
        return None

    phone = str(value).strip()

    # Keep digits and an optional leading +
    digits = re.sub(r"\D", "", phone)

    # Accept numbers containing 10 to 15 digits
    if not 10 <= len(digits) <= 15:
        return None

    if phone.startswith("+"):
        return "+" + digits

    return digits


# -------------------------------
# 3. DATE CLEANING
# -------------------------------

def clean_date(value):
    if not value or not str(value).strip():
        return None

    value = str(value).strip()

    supported_formats = [
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d-%b-%Y"
    ]

    for date_format in supported_formats:
        try:
            return datetime.strptime(
                value, date_format
            ).date().isoformat()
        except ValueError:
            continue

    return None


# -------------------------------
# 4. AMOUNT CLEANING
# -------------------------------

def clean_amount(value):
    if not value or not str(value).strip():
        return None

    amount = str(value).strip()

    # Remove currency symbols and commas
    amount = amount.replace("$", "").replace(",", "")

    try:
        result = float(amount)

        if result < 0:
            return None

        return result

    except ValueError:
        return None


# -------------------------------
# 5. COUNTRY NORMALIZATION
# -------------------------------

COUNTRY_MAP = {
    "india": "India",
    "in": "India",

    "usa": "United States",
    "us": "United States",
    "united states": "United States",

    "uk": "United Kingdom",
    "united kingdom": "United Kingdom",

    "germany": "Germany",
    "uae": "UAE"
}


def clean_country(value):
    if not value or not str(value).strip():
        return None

    country = str(value).strip().lower()

    return COUNTRY_MAP.get(country)


# -------------------------------
# 6. STATUS NORMALIZATION
# -------------------------------

VALID_STATUSES = {
    "new": "New",
    "working": "Working",
    "qualified": "Qualified",
    "converted": "Converted",
    "lost": "Lost",
    "disqualified": "Disqualified"
}


def clean_status(value):
    if not value or not str(value).strip():
        return None

    status = str(value).strip().lower()

    return VALID_STATUSES.get(status)
