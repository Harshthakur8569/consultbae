from app.services.validation import validate_record


def test_missing_name():

    record = {
        "name": "",
        "email": "test@example.com",
        "phone": "9000000001",
        "city": "Delhi",
    }

    result = validate_record(
        record,
        "source1",
        2,
    )

    assert result.valid is False
    assert any(
        issue.issue_type == "missing_required_field"
        for issue in result.issues
    )


def test_invalid_email():

    record = {
        "name": "Test Person",
        "email": "react, javascript, mysql",
        "phone": "",
        "city": "Delhi",
    }

    result = validate_record(
        record,
        "source2",
        12,
    )

    assert result.valid is False
    assert any(
        issue.issue_type == "unexpected_email_value"
        for issue in result.issues
    )


def test_embedded_header():

    record = {
        "name": "Phone Number",
        "email": "",
        "phone": "",
        "city": "",
    }

    result = validate_record(
        record,
        "source3",
        16,
    )

    assert result.valid is False

    assert any(
        issue.issue_type == "embedded_header"
        for issue in result.issues
    )


def test_invalid_phone():

    record = {
        "name": "Test Person",
        "email": "test@example.com",
        "phone": "123",
        "city": "Delhi",
    }

    result = validate_record(
        record,
        "source1",
        2,
    )

    assert any(
        issue.issue_type == "invalid_phone"
        for issue in result.issues
    )


def test_valid_record():

    record = {
        "name": "Test Person",
        "email": "test@example.com",
        "phone": "9000000001",
        "city": "Delhi",
        "ctc": "4.5",
    }

    result = validate_record(
        record,
        "source1",
        2,
    )

    assert result.valid is True
    assert result.issues == []


def test_valid_hourly_rate():

    record = {
        "name": "Test Worker",
        "email": "test@example.com",
        "phone": "",
        "city": "Delhi",
        "rate": "1415/hr",
    }

    result = validate_record(
        record,
        "source2",
        2,
    )

    assert result.valid is True


def test_valid_monthly_rate():

    record = {
        "name": "Test Worker",
        "email": "test@example.com",
        "phone": "",
        "city": "Delhi",
        "rate": "15k/month",
    }

    result = validate_record(
        record,
        "source2",
        3,
    )

    assert result.valid is True