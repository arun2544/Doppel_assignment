# Monthly Household Reminder Service

A lightweight **FastAPI-based monthly reminder system** for managing household salaries and recurring bills.

Users can create payees, configure monthly obligations, generate upcoming reminders, track payment status, and automatically cancel pending reminders when an occurrence is marked as paid.

The project is implemented as a locally runnable MVP using **Python, FastAPI, SQLAlchemy, and SQLite**.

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

## Future Scalability Architecture

For a larger deployment handling high request volumes and many users, the application can evolve with a few infrastructure improvements.

```mermaid
flowchart TD
    USER["Users"] --> LB["Load Balancer"]
    LB --> API["Multiple FastAPI Instances"]

    API --> CACHE[("Redis Cache")]
    API --> DB[("Primary PostgreSQL")]
    DB --> REPLICA[("Read Replica")]

    API --> SCH["Scheduler Service"]
    SCH --> OCC["Generate Occurrences and Reminders"]
    OCC --> DB

    API --> PAID["Mark Occurrence Paid"]
    PAID --> DB

    DB --> W["Multiple Background Workers"]
    W --> CHECK{"Occurrence Pending?"}
    CHECK -->|Yes| N["Send Notification"]
    CHECK -->|No| SKIP["Skip"]
    N --> DB
```

### Potential improvements

| Component | Purpose |
|---|---|
| Load Balancer | Distributes incoming requests across multiple FastAPI instances |
| PostgreSQL | Provides a more suitable database for concurrent application workloads |
| Redis Cache | Reduces repeated database reads for frequently accessed data |
| Database Replication | Uses read replicas to distribute read traffic |
| Multiple Workers | Processes reminders concurrently |
| Message Queue (Amazon SQS) | Decouples reminder generation from background processing |

These are proposed improvements, not part of the current implementation. They can be introduced incrementally based on actual traffic and performance requirements.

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

All endpoints can be explored and tested through the interactive Swagger UI:

http://127.0.0.1:8000/docs

The API supports the following operations:

| Module | Operations |
|---|---|
| Users | Create and retrieve users |
| Payees | Create and manage payees |
| Obligations | Create and manage recurring obligations |
| Scheduler | Generate monthly occurrences and reminders |
| Payments | Mark an occurrence as paid |
| Health | Check application health |

Refer to the Swagger documentation for the exact endpoint paths, request parameters, and response formats.

## Background Worker

The background worker processes reminders whose scheduled time has arrived.

Its workflow:

1. Fetch due reminders from the database.
2. Check whether the associated obligation is active.
3. Check whether the occurrence is still pending.
4. Print a notification to the console if both conditions are satisfied.
5. Mark the reminder as sent.
6. Skip reminders associated with paid or inactive occurrences.

## Testing

Run the test suite using:

```powershell
python -m pytest -v
```

The tests cover the service-level business logic, including occurrence generation, reminder handling, and payment-related operations.

## Future Enhancements

- PostgreSQL database migration.
- Redis caching for frequently accessed records.
- Load balancing and multiple API instances.
- Message queues for asynchronous reminder processing.
- Multiple background workers.
- Email and push notification integrations.
- Database read replicas for read-heavy workloads.

## Author

**Arun Kumar**

GitHub: https://github.com/arun2544
