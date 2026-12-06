# Monthly Household Reminder Service

A lightweight **FastAPI-based monthly reminder system** for managing household salaries and recurring bills.

Users can create payees, configure monthly obligations, generate upcoming reminders, track payment status, and automatically cancel pending reminders when an occurrence is marked as paid.

The project is implemented as a locally runnable MVP using **Python, FastAPI, SQLAlchemy, and SQLite**.

- No Docker required.
- No cloud deployment required.
- No external notification service required.

## Features

- **User management:** Create and manage users.
- **Payee management:** Add household service providers such as cooks, cleaners, drivers, and dog walkers.
- **Recurring obligations:** Create monthly salary and bill reminders.
- **Flexible reminder schedules:** Configure reminders 3 days before, 1 day before, and on the due date.
- **Monthly occurrence generation:** Generate upcoming monthly payment occurrences.
- **Payment tracking:** Mark an occurrence as paid.
- **Automatic cancellation:** Cancel pending reminders when an occurrence is marked as paid.
- **Background worker:** Poll due reminders and print notifications to the console.
- **Input validation:** Validate incoming requests using Pydantic schemas.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API development |
| SQLAlchemy | ORM and database operations |
| SQLite | Local database |
| Pydantic | Request validation |
| Uvicorn | ASGI server |
| Pytest | Testing |

## Project Structure

```text
monthly-reminder-local/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── services.py
│   └── worker.py
│
├── tests/
│   └── test_services.py
│
├── requirements.txt
├── .gitignore
└── README.md
```

### Responsibilities

| File | Responsibility |
|---|---|
| `main.py` | FastAPI application and API endpoints |
| `database.py` | SQLAlchemy database configuration and sessions |
| `models.py` | Database models and relationships |
| `schemas.py` | Pydantic request and response schemas |
| `services.py` | Business logic, occurrence generation, and reminder handling |
| `worker.py` | Background reminder processing |
| `test_services.py` | Service-level tests |

## Implemented Architecture

The following diagram represents the actual local MVP implementation.

```mermaid
flowchart TD
    USER["User / Client"] --> API["FastAPI Application"]

    API --> USERS["User APIs"]
    API --> PAYEES["Payee APIs"]
    API --> OBL["Obligation APIs"]
    API --> SCHED["Scheduler API"]
    API --> PAID["Mark Occurrence Paid"]

    USERS --> DB[("SQLite Database")]
    PAYEES --> DB
    OBL --> DB

    SCHED --> SERVICE["Scheduler Service"]
    SERVICE --> OCC["Generate Monthly Occurrences"]
    OCC --> REM["Create Reminder Records"]
    REM --> DB

    PAID --> STATUS["Update Occurrence Status"]
    STATUS --> CANCEL["Cancel Pending Reminders"]
    CANCEL --> DB

    WORKER["Background Worker"] --> DB
    DB --> DUE["Fetch Due Reminders"]
    DUE --> CHECK{"Obligation Active and Occurrence Pending?"}

    CHECK -->|Yes| NOTIFY["Print Notification to Console"]
    CHECK -->|No| SKIP["Skip Reminder"]

    NOTIFY --> SENT["Mark Reminder as Sent"]
    SENT --> DB
```

## Requirements

- Python 3.10 or higher
- Windows PowerShell
- Git (optional)

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/arun2544/Doppel_assignment.git
cd Doppel_assignment
```

### 2. Create a virtual environment

```powershell
py -m venv .venv
```

### 3. Activate the environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 5. Start the FastAPI application

```powershell
python -m uvicorn app.main:app --reload
```

The API will be available at:

- Application: http://127.0.0.1:8000
- Swagger documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

SQLite is used by default, so PostgreSQL installation is not required.

## API Documentation

All endpoints are available through
