import pandas as pd
from pathlib import Path
from collections import Counter

from app.services.normalization import (
    normalize_email,
    normalize_phone,
    normalize_name,
    normalize_city,
)

from app.services.validation import validate_record


DATA_DIR = Path("data")


def load_source1():
    df = pd.read_csv(
        DATA_DIR / "source1_naukri_applicants.csv",
        dtype=str,
    ).fillna("")

    records = []

    for index, row in df.iterrows():
        records.append({
            "source": "source1_naukri",
            "row_number": index + 2,
            "name": row["Full Name"],
            "email": row["Email"],
            "phone": row["Phone"],
            "city": row["City"],
            "ctc": row["Current CTC"],
        })

    return records


def load_source2():
    df = pd.read_csv(
        DATA_DIR / "source2_gig_workers.csv",
        dtype=str,
    ).fillna("")

    records = []

    for index, row in df.iterrows():
        records.append({
            "source": "source2_gig_workers",
            "row_number": index + 2,
            "name": row["worker_name"],
            "email": row["email_id"],
            "phone": "",
            "city": row["location"],
            "rate": row["rate"],
        })

    return records


def load_source3():
    df = pd.read_csv(
        DATA_DIR / "source3_cbnexus_contacts.csv",
        dtype=str,
    ).fillna("")

    records = []

    for index, row in df.iterrows():
        records.append({
            "source": "source3_cbnexus",
            "row_number": index + 2,
            "name": row["Name"],
            "email": "",
            "phone": row["Phone Number"],
            "city": row["City"],
        })

    return records


def normalize_record(record):
    return {
        **record,
        "normalized_name": normalize_name(record["name"]),
        "normalized_email": normalize_email(record["email"]),
        "normalized_phone": normalize_phone(record["phone"]),
        "normalized_city": normalize_city(record["city"]),
    }


def main():

    records = (
        load_source1()
        + load_source2()
        + load_source3()
    )

    records = [
        normalize_record(record)
        for record in records
    ]

    print("=" * 80)
    print("CONSULTBAE DATA QUALITY PROFILE")
    print("=" * 80)

    print(f"\nTotal records: {len(records)}")

    source_counts = Counter(
        record["source"]
        for record in records
    )

    print("\nRecords by source:")

    for source, count in source_counts.items():
        print(f"  {source}: {count}")

    # ---------------------------------------------------------
    # Validation
    # ---------------------------------------------------------

    all_issues = []

    for record in records:

        result = validate_record(
            record,
            record["source"],
            record["row_number"],
        )

        all_issues.extend(result.issues)

    print("\n" + "-" * 80)
    print("DATA QUALITY ISSUES")
    print("-" * 80)

    if not all_issues:
        print("No issues found.")

    for issue in all_issues:

        print(
            f"\n[{issue.severity.upper()}] "
            f"{issue.source} "
            f"row {issue.row_number}"
        )

        print(f"  Field: {issue.field}")
        print(f"  Value: {issue.value!r}")
        print(f"  Type: {issue.issue_type}")
        print(f"  Message: {issue.message}")

    # ---------------------------------------------------------
    # Issue summary
    # ---------------------------------------------------------

    issue_counts = Counter(
        issue.issue_type
        for issue in all_issues
    )

    print("\n" + "-" * 80)
    print("ISSUE SUMMARY")
    print("-" * 80)

    for issue_type, count in issue_counts.items():
        print(f"{issue_type}: {count}")

    # ---------------------------------------------------------
    # Invalid records
    # ---------------------------------------------------------

    invalid_records = {
        (issue.source, issue.row_number)
        for issue in all_issues
        if issue.severity == "error"
    }

    print("\n" + "-" * 80)
    print("INVALID RECORD SUMMARY")
    print("-" * 80)

    print(
        f"Records containing errors: "
        f"{len(invalid_records)}"
    )

    # ---------------------------------------------------------
    # Normalized identity duplicates
    # ---------------------------------------------------------

    print("\n" + "-" * 80)
    print("NORMALIZED EMAIL DUPLICATES")
    print("-" * 80)

    email_map = {}

    for record in records:

        email = record["normalized_email"]

        if not email:
            continue

        email_map.setdefault(email, []).append(record)

    for email, matching_records in email_map.items():

        if len(matching_records) > 1:

            print(f"\nEmail: {email}")

            for record in matching_records:
                print(
                    f"  {record['source']} "
                    f"row {record['row_number']} "
                    f"{record['name']}"
                )

    print("\n" + "-" * 80)
    print("NORMALIZED PHONE DUPLICATES")
    print("-" * 80)

    phone_map = {}

    for record in records:

        phone = record["normalized_phone"]

        if not phone:
            continue

        phone_map.setdefault(phone, []).append(record)

    for phone, matching_records in phone_map.items():

        if len(matching_records) > 1:

            print(f"\nPhone: {phone}")

            for record in matching_records:
                print(
                    f"  {record['source']} "
                    f"row {record['row_number']} "
                    f"{record['name']}"
                )


if __name__ == "__main__":
    main()