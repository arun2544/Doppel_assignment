# Monthly Household Reminder Service (local MVP)

A small, runnable FastAPI project for monthly salary and bill reminders. **No Docker or cloud deployment required.**

## Requirements
- Python 3.10+
- PowerShell (Windows)

## Run locally
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000/docs

The app uses SQLite by default so it runs without installing PostgreSQL. To use PostgreSQL later, set `DATABASE_URL` to a SQLAlchemy PostgreSQL URL before starting the app.

## Quick demo in Swagger
1. `POST /v1/users`:
```json
{"name":"Arun","email":"arun@example.com"}
```
2. Copy returned `id`. In Swagger, click **Authorize** is not needed; for endpoints requiring a user, use the `X-User-ID` header. Swagger exposes it as a parameter.
3. `POST /v1/payees`:
```json
{"name":"Cook","category":"cook"}
```
4. `POST /v1/obligations`:
```json
{"title":"Cook monthly salary","amount":5000,"currency":"INR","due_day":28,"payee_id":1,"remind_days_before":[3,1,0]}
```
5. `POST /v1/scheduler/run` materializes future monthly occurrences and reminders.
6. `GET /v1/occurrences` and `GET /v1/reminders` to inspect them.
7. To demonstrate delivery immediately, temporarily set `due_day` to today's day and `remind_days_before` to `[0]`, create a new obligation, run scheduler, then start worker:
```powershell
python -m app.worker
```
8. Mark an occurrence paid with `POST /v1/occurrences/{id}/pay`; pending reminders are cancelled.

## Run worker
Keep API running in one terminal. Open a second terminal in the same folder, activate `.venv`, then:
```powershell
python -m app.worker
```
Worker polls every 10 seconds and prints notifications to the terminal.

## API overview
- `POST /v1/users`
- `POST/GET/DELETE /v1/payees`
- `POST/GET/PATCH/DELETE /v1/obligations`
- `POST /v1/scheduler/run` (demo trigger; production scheduler is a separate process)
- `GET /v1/occurrences`
- `POST /v1/occurrences/{id}/pay`
- `GET /v1/reminders`
- `GET /v1/summary`
- `GET /health`

## How to explain 1M+ users
This local app demonstrates the business flow, not a million-user load test. In production:
- Run multiple stateless FastAPI instances behind a load balancer.
- Use managed PostgreSQL, indexes, connection pooling, and read replicas for read-heavy endpoints.
- Run a separate scheduler that claims due jobs in batches. With PostgreSQL, multiple schedulers can coordinate using `FOR UPDATE SKIP LOCKED`.
- Publish notification jobs to SQS; run horizontally scaled workers that consume messages.
- Use retries with exponential backoff, a dead-letter queue, and idempotency keys to prevent duplicate notifications.
- Use SES for email and Firebase Cloud Messaging for push notifications.
- Monitor API latency, database connections, queue depth, worker lag, and delivery failures.

The local console worker is deliberately simple. SQS, SES, FCM, load balancing and high-availability configuration are production integration points, not active local services.
