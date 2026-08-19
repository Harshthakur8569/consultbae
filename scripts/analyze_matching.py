import pandas as pd
from pathlib import Path
from collections import Counter

from app.services.normalization import (
    normalize_name,
    normalize_email,
    normalize_phone,
    normalize_city,
)
from app.services.matching import calculate_match


DATA_DIR = Path("data")


def load_source1():
    df = pd.read_csv(
        DATA_DIR / "source1_naukri_applicants.csv",
        dtype=str,
    ).fillna("")

    records = []

    for index, row in df.iterrows():
        records.append(
            {
                "source": "source1_naukri",
                "source_row": index + 2,
                "name": row["Full Name"],
                "email": row["Email"],
                "phone": row["Phone"],
                "city": row["City"],
            }
        )

    return records


def load_source2():
    df = pd.read_csv(
        DATA_DIR / "source2_gig_workers.csv",
        dtype=str,
    ).fillna("")

    records = []

    for index, row in df.iterrows():
        records.append(
            {
                "source": "source2_gig_workers",
                "source_row": index + 2,
                "name": row["worker_name"],
                "email": row["email_id"],
                "phone": "",
                "city": row["location"],
            }
        )

    return records


def load_source3():
    df = pd.read_csv(
        DATA_DIR / "source3_cbnexus_contacts.csv",
        dtype=str,
    ).fillna("")

    records = []

    for index, row in df.iterrows():
        records.append(
            {
                "source": "source3_cbnexus",
                "source_row": index + 2,
                "name": row["Name"],
                "email": "",
                "phone": row["Phone Number"],
                "city": row["City"],
            }
        )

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

    source1 = load_source1()
    source2 = load_source2()
    source3 = load_source3()

    all_records = [
        normalize_record(record)
        for record in source1 + source2 + source3
    ]

    print("=" * 80)
    print("CONSULTBAE MATCHING ANALYSIS")
    print("=" * 80)

    print(f"\nTotal records: {len(all_records)}")
    print(f"Source 1: {len(source1)}")
    print(f"Source 2: {len(source2)}")
    print(f"Source 3: {len(source3)}")

    # ---------------------------------------------------------
    # Invalid / malformed records
    # ---------------------------------------------------------

    print("\n" + "-" * 80)
    print("POTENTIALLY INVALID RECORDS")
    print("-" * 80)

    invalid_records = []

    for record in all_records:

        if not record["normalized_name"]:
            invalid_records.append(
                (record, "missing name")
            )

        elif (
            record["source"] == "source2_gig_workers"
            and not record["normalized_email"]
            and not record["normalized_name"]
        ):
            invalid_records.append(
                (record, "missing identity information")
            )

    for record, reason in invalid_records:
        print(
            f"{record['source']} "
            f"row={record['source_row']} "
            f"name={record['name']!r} "
            f"reason={reason}"
        )

    # ---------------------------------------------------------
    # Cross-source matching
    # ---------------------------------------------------------

    print("\n" + "-" * 80)
    print("CROSS-SOURCE MATCHES")
    print("-" * 80)

    match_counts = Counter()

    cross_source_matches = []

    for candidate in all_records:

        best_result = None
        best_existing = None

        for existing in all_records:

            if candidate is existing:
                continue

            # Only compare different source systems.
            if candidate["source"] == existing["source"]:
                continue

            result = calculate_match(candidate, existing)

            if best_result is None or result.confidence > best_result.confidence:
                best_result = result
                best_existing = existing

        if best_result and best_result.matched:

            match_counts[best_result.reason] += 1

            cross_source_matches.append(
                {
                    "candidate": candidate,
                    "existing": best_existing,
                    "result": best_result,
                }
            )

    for item in cross_source_matches:

        candidate = item["candidate"]
        existing = item["existing"]
        result = item["result"]

        print(
            f"\n[{result.reason}] "
            f"confidence={result.confidence:.2f}"
        )

        print(
            f"  {candidate['source']} "
            f"row {candidate['source_row']}: "
            f"{candidate['name']} | "
            f"{candidate['email']} | "
            f"{candidate['phone']}"
        )

        print(
            f"  {existing['source']} "
            f"row {existing['source_row']}: "
            f"{existing['name']} | "
            f"{existing['email']} | "
            f"{existing['phone']}"
        )

    # ---------------------------------------------------------
    # Summary
    # ---------------------------------------------------------

    print("\n" + "=" * 80)
    print("MATCH SUMMARY")
    print("=" * 80)

    for reason, count in match_counts.items():
        print(f"{reason}: {count}")

    print(f"\nTotal cross-source matches: {len(cross_source_matches)}")


if __name__ == "__main__":
    main()
