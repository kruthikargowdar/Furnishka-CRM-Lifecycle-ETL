from src.cleaning import (
    clean_email,
    clean_phone,
    clean_date,
    clean_amount,
    clean_country,
    clean_status
)


def test_email():
    assert clean_email(" JOHN@GMAIL.COM ") == "john@gmail.com"
    assert clean_email("invalid-email") is None


def test_phone():
    assert clean_phone("(885) 555-6147") == "8855556147"
    assert clean_phone("12345") is None


def test_date():
    assert clean_date("2026-11-16") == "2026-11-16"
    assert clean_date("27/10/2026") == "2026-10-27"
    assert clean_date("03-Jan-2026") == "2026-01-03"


def test_amount():
    assert clean_amount("$60,000") == 60000.0
    assert clean_amount("12000") == 12000.0
    assert clean_amount("-500") is None


def test_country():
    assert clean_country("india") == "India"
    assert clean_country("US") == "United States"


def test_status():
    assert clean_status("NEW") == "New"
    assert clean_status("qualified") == "Qualified"
    assert clean_status("unknown") is None