
from app.services.normalization import (
    normalize_email,
    normalize_phone,
    normalize_name,
    normalize_city,
    normalize_boolean,
    normalize_skills,
    normalize_date,
    normalize_ctc,
    normalize_rate,
)

def test_normalize_email():
    assert (
        normalize_email(" ISHA.CHOPRA95@MAILTEST.EXAMPLE.ORG ")
        == "isha.chopra95@mailtest.example.org"
    )


def test_normalize_phone_country_code():
    assert normalize_phone("+91-9000000131") == "9000000131"


def test_normalize_phone_91_prefix():
    assert normalize_phone("919000000231") == "9000000231"


def test_normalize_phone_leading_zero():
    assert normalize_phone("09000000131") == "9000000131"


def test_normalize_phone_normal():
    assert normalize_phone("9000000131") == "9000000131"


def test_invalid_phone():
    assert normalize_phone("Phone Number") == ""


def test_normalize_name():
    assert normalize_name("  ROHIT   VERMA ") == "rohit verma"


def test_normalize_city():
    assert normalize_city("Bengaluru") == "bangalore"
    assert normalize_city("GURGAON") == "gurugram"
    assert normalize_city("New Delhi") == "delhi"


def test_normalize_boolean():
    assert normalize_boolean("Y") is True
    assert normalize_boolean("Yes") is True
    assert normalize_boolean("N") is False
    assert normalize_boolean("No") is False


def test_normalize_skills():
    assert normalize_skills("React, JavaScript, react") == [
        "react",
        "javascript",
    ]


def test_normalize_date():
    assert normalize_date("24-07-2026") == "2026-07-24"
    assert normalize_date("7 Jul 2026") == "2026-07-07"


def test_normalize_ctc():
    assert normalize_ctc("4.2") == 4.2
    assert normalize_ctc("417964") == 4.1796
    

def test_normalize_hourly_rate():

    result = normalize_rate("1415/hr")

    assert result["value"] == 1415.0
    assert result["unit"] == "hourly"


def test_normalize_monthly_rate():

    result = normalize_rate("15k/month")

    assert result["value"] == 15000.0
    assert result["unit"] == "monthly"


def test_normalize_decimal_hourly_rate():

    result = normalize_rate("500.50/hr")

    assert result["value"] == 500.50
    assert result["unit"] == "hourly"