from app.services.matching import calculate_match, find_best_match


def test_exact_email_match():

    candidate = {
        "name": "Isha Chopra",
        "email": "ISHA.CHOPRA95@MAILTEST.EXAMPLE.ORG",
        "phone": "",
        "city": "Pune",
    }

    existing = {
        "id": 1,
        "name": "Isha Chopra",
        "email": "isha.chopra95@mailtest.example.org",
        "phone": "9000000001",
        "city": "Pune",
    }

    result = calculate_match(candidate, existing)

    assert result.matched is True
    assert result.confidence == 1.0
    assert result.reason == "exact_email"
    assert result.person_id == 1


def test_exact_phone_match():

    candidate = {
        "name": "Some Person",
        "email": "",
        "phone": "+91-9000000131",
        "city": "Delhi",
    }

    existing = {
        "id": 2,
        "name": "Another Person",
        "email": "",
        "phone": "9000000131",
        "city": "Mumbai",
    }

    result = calculate_match(candidate, existing)

    assert result.matched is True
    assert result.confidence == 0.98
    assert result.reason == "exact_phone"
    assert result.person_id == 2


def test_name_and_city_match():

    candidate = {
        "name": "Rohit Verma",
        "email": "",
        "phone": "",
        "city": "Bengaluru",
    }

    existing = {
        "id": 3,
        "name": "ROHIT VERMA",
        "email": "",
        "phone": "",
        "city": "Bangalore",
    }

    result = calculate_match(candidate, existing)

    assert result.matched is True
    assert result.reason == "exact_name_and_city"
    assert result.person_id == 3


def test_same_name_different_city_is_not_automatic_match():

    candidate = {
        "name": "Arjun Mehta",
        "email": "different@example.com",
        "phone": "9000000001",
        "city": "Delhi",
    }

    existing = {
        "id": 4,
        "name": "Arjun Mehta",
        "email": "another@example.com",
        "phone": "9000000002",
        "city": "Mumbai",
    }

    result = calculate_match(candidate, existing)

    assert result.matched is False


def test_no_match():

    candidate = {
        "name": "Completely New Person",
        "email": "new@example.com",
        "phone": "9000000999",
        "city": "Delhi",
    }

    existing = {
        "id": 5,
        "name": "Someone Else",
        "email": "old@example.com",
        "phone": "9000000888",
        "city": "Mumbai",
    }

    result = calculate_match(candidate, existing)

    assert result.matched is False


def test_find_best_match():

    candidate = {
        "name": "Isha Chopra",
        "email": "isha.chopra95@mailtest.example.org",
        "phone": "",
        "city": "Pune",
    }

    existing_people = [
        {
            "id": 10,
            "name": "Rahul Sharma",
            "email": "rahul@example.com",
            "phone": "9000000002",
            "city": "Delhi",
        },
        {
            "id": 11,
            "name": "Isha Chopra",
            "email": "isha.chopra95@mailtest.example.org",
            "phone": "9000000003",
            "city": "Pune",
        },
    ]

    result = find_best_match(candidate, existing_people)

    assert result.matched is True
    assert result.person_id == 11
    assert result.confidence == 1.0


def test_conflicting_phone_numbers_are_not_merged():

    candidate = {
        "name": "Arjun Mehta",
        "email": "",
        "phone": "9000000272",
        "city": "Noida",
    }

    existing = {
        "id": 20,
        "name": "Arjun Mehta",
        "email": "arjun.mehta9@example.in",
        "phone": "9000000131",
        "city": "NOIDA",
    }

    result = calculate_match(candidate, existing)

    assert result.matched is False
    assert result.reason == "conflicting_phone"
    assert result.review_required is True


def test_name_city_with_different_email_requires_review():

    candidate = {
        "name": "Arjun Mehta",
        "email": "arjun.mehta77@mailtest.example.org",
        "phone": "",
        "city": "Noida",
    }

    existing = {
        "id": 20,
        "name": "Arjun Mehta",
        "email": "arjun.mehta9@example.in",
        "phone": "9000000131",
        "city": "NOIDA",
    }

    result = calculate_match(candidate, existing)

    assert result.matched is False
    assert result.reason == "name_city_email_conflict"
    assert result.review_required is True

def test_exact_phone_with_different_email_requires_review():

    candidate = {
        "name": "Nikhil Chopra",
        "email": "nikhil.chopra70@example.com",
        "phone": "09000000103",
        "city": "NOIDA",
    }

    existing = {
        "id": 26,
        "name": "Nikhil Chopra",
        "email": "alt.nikhil.chopra70@example.com",
        "phone": "9000000103",
        "city": "noida",
    }

    result = calculate_match(candidate, existing)

    assert result.matched is True
    assert result.confidence == 0.98
    assert result.reason == "exact_phone_email_conflict"
    assert result.review_required is True
    assert result.person_id == 26