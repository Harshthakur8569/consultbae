import json
from collections import Counter

from app.database import SessionLocal
from app.models import Person, PersonSource, MatchReview


def main():
    db = SessionLocal()

    try:
        people = db.query(Person).order_by(Person.id).all()

        print("=" * 80)
        print("CANONICAL PERSON AUDIT")
        print("=" * 80)

        print(f"\nCanonical persons: {len(people)}")

        source_count_distribution = Counter()

        for person in people:
            source_count_distribution[len(person.sources)] += 1

        print("\nSource-record distribution:")

        for count in sorted(source_count_distribution):
            print(
                f"  {count} source record(s): "
                f"{source_count_distribution[count]} people"
            )

        # -----------------------------------------------------
        # People with multiple source records
        # -----------------------------------------------------

        print("\n" + "=" * 80)
        print("PEOPLE WITH MULTIPLE SOURCE RECORDS")
        print("=" * 80)

        for person in people:

            if len(person.sources) <= 1:
                continue

            print(
                f"\nPerson #{person.id}: "
                f"{person.name}"
            )

            print(
                f"  Canonical email: {person.email}"
            )
            print(
                f"  Canonical phone: {person.phone}"
            )
            print(
                f"  Canonical city: {person.city}"
            )

            for source in person.sources:

                raw = json.loads(source.raw_data)

                print(
                    f"    - {source.source_name} "
                    f"row {source.source_row}"
                )

                print(
                    f"      name={raw.get('name')!r}"
                )

                print(
                    f"      email={raw.get('email')!r}"
                )

                print(
                    f"      phone={raw.get('phone')!r}"
                )

                print(
                    f"      city={raw.get('city')!r}"
                )

        # -----------------------------------------------------
        # Duplicate canonical emails
        # -----------------------------------------------------

        print("\n" + "=" * 80)
        print("DUPLICATE CANONICAL EMAILS")
        print("=" * 80)

        email_map = {}

        for person in people:

            if not person.email:
                continue

            email_map.setdefault(
                person.email,
                [],
            ).append(person)

        email_conflicts = 0

        for email, matches in email_map.items():

            if len(matches) <= 1:
                continue

            email_conflicts += 1

            print(f"\n{email}")

            for person in matches:
                print(
                    f"  Person #{person.id}: "
                    f"{person.name}"
                )

        if email_conflicts == 0:
            print("\nNone")

        # -----------------------------------------------------
        # Duplicate canonical phones
        # -----------------------------------------------------

        print("\n" + "=" * 80)
        print("DUPLICATE CANONICAL PHONES")
        print("=" * 80)

        phone_map = {}

        for person in people:

            if not person.phone:
                continue

            phone_map.setdefault(
                person.phone,
                [],
            ).append(person)

        phone_conflicts = 0

        for phone, matches in phone_map.items():

            if len(matches) <= 1:
                continue

            phone_conflicts += 1

            print(f"\n{phone}")

            for person in matches:
                print(
                    f"  Person #{person.id}: "
                    f"{person.name}"
                )

        if phone_conflicts == 0:
            print("\nNone")

        # -----------------------------------------------------
        # Pending reviews
        # -----------------------------------------------------

        print("\n" + "=" * 80)
        print("PENDING MATCH REVIEWS")
        print("=" * 80)

        reviews = (
            db.query(MatchReview)
            .filter(MatchReview.status == "pending")
            .all()
        )

        print(f"\nPending reviews: {len(reviews)}")

        for review in reviews:

            print(
                f"\nReview #{review.id}"
            )

            print(
                f"  Source: "
                f"{review.source_name} "
                f"row {review.source_row}"
            )

            print(
                f"  Candidate: "
                f"{review.candidate_name}"
            )

            print(
                f"  Possible person ID: "
                f"{review.matched_person_id}"
            )

            print(
                f"  Confidence: "
                f"{review.confidence}"
            )

            print(
                f"  Reason: "
                f"{review.reason}"
            )

    finally:
        db.close()


if __name__ == "__main__":
    main()