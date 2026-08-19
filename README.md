# ConsultBae Candidate Matching & Review Automation

A backend candidate matching and review automation system built with **FastAPI**.

The system processes candidate records from multiple sources, identifies potential duplicate or matching candidates, calculates matching confidence, creates review records for uncertain matches, and provides APIs for reviewing candidate matches.

The project also integrates **n8n** to automatically check for pending reviews and send email notifications when manual review is required.

---

## Features

### Candidate Data Ingestion

- Process candidate records from multiple data sources
- Validate incoming candidate data
- Detect missing or invalid fields
- Normalize candidate information
- Store source-level records for traceability
- Reject invalid records
- Prevent duplicate source records during repeated ingestion

### Candidate Matching

The matching engine compares candidate records against existing people using multiple attributes.

Matching signals include:

- Email
- Phone number
- Name
- City
- Fuzzy name similarity
- Conflicting contact information

The system calculates a confidence score and stores the reason for the matching decision.

Examples of matching reasons:

```text
exact_email
exact_phone
exact_name_and_city
fuzzy_name_and_city
name_city_email_conflict
conflicting_phone
no_reliable_match


## Technology Stack

- Python 3.10+
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- Pytest
- n8n
- Gmail SMTP


## Project Structure

consultbae_assignment/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   │
│   ├── services/
│   │   ├── ingestion.py
│   │   ├── matching.py
│   │   └── ...
│   │
│   └── templates/
│       ├── dashboard.html
│       ├── submissions.html
│       └── upload.html
│
├── data/
│   ├── source1_naukri_applicants.csv
│   ├── source2_gig_workers.csv
│   └── source3_cbnexus.csv
│
├── tests/
│   ├── test_matching.py
│   ├── test_validation.py
│   └── ...
│
├── n8n/
│   └── workflow.json
│
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt




### 3. Installation & Running

This is **very important**.

```markdown
## Installation

Clone the repository:

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd consultbae_assignment



### 4. API Endpoints

Since you verified these APIs, document them:

```markdown
## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/stats` | Get system statistics |
| GET | `/api/reviews` | Get candidate reviews |
| GET | `/api/people` | Get people/candidate records |


## n8n Automation

The project uses n8n to automatically monitor pending candidate reviews.

Workflow:

```text
Schedule Trigger
       ↓
HTTP Request
       ↓
Check pending reviews
       ↓
IF pending_reviews > 0
       ↓
Send Email


### 6. Testing

You already have **31 tests passing**, so definitely show that:

```markdown
## Testing

Run:

```bash
pytest -v



### 7. Environment Variables

Add:

```markdown
## Environment Configuration

Copy the example environment file:

```bash
cp .env.example .env






### 8. Final Verification

You can finish with:

```markdown
## Verification

The application has been verified for:

- Candidate ingestion
- Candidate matching and deduplication
- Review creation
- Review approval/rejection
- Statistics API
- People API
- Reviews API
- FastAPI dashboard
- n8n pending-review automation
- SMTP email notification
- HTML email rendering
- Automated tests
# consultbae
