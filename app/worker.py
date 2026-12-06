"""Local console worker. Run separately: python -m app.worker"""
import time
from datetime import date, datetime
from sqlalchemy import select
from .database import SessionLocal, Base, engine
from .models import Reminder, Occurrence, Obligation

Base.metadata.create_all(bind=engine)

def dispatch_once(limit: int = 100) -> int:
    db = SessionLocal()
    sent = 0
    try:
        today = date.today()
        jobs = db.scalars(select(Reminder).where(
            Reminder.status == "pending", Reminder.scheduled_date <= today
        ).order_by(Reminder.scheduled_date).limit(limit)).all()
        for job in jobs:
            occurrence = db.get(Occurrence, job.occurrence_id)
            obligation = db.get(Obligation, occurrence.obligation_id) if occurrence else None
            if not occurrence or occurrence.status != "pending" or not obligation or not obligation.active:
                job.status = "cancelled"
                continue
            # Console notifier stands in for SES/FCM. Mark sent only after successful send.
            print(f"[NOTIFICATION] user_id={occurrence.user_id} "
                  f"obligation='{obligation.title}' amount={obligation.currency} {obligation.amount:.2f} "
                  f"due={occurrence.due_date}")
            job.status = "sent"
            job.sent_at = datetime.utcnow()
            job.attempts += 1
            sent += 1
        db.commit()
        return sent
    finally:
        db.close()

def main():
    print("Local reminder worker started. Ctrl+C to stop.")
    while True:
        count = dispatch_once()
        if count == 0:
            time.sleep(10)

if __name__ == "__main__":
    main()
