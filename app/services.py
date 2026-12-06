from datetime import date, timedelta, datetime
import calendar
from sqlalchemy.orm import Session
from sqlalchemy import select
from .models import Obligation, Occurrence, Reminder

def due_date_for_month(year: int, month: int, due_day: int) -> date:
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, min(due_day, last_day))

def next_month(year: int, month: int):
    return (year + (month == 12), 1 if month == 12 else month + 1)

def generate_schedule(db: Session, today: date | None = None, months_ahead: int = 2) -> int:
    """Materialize upcoming monthly occurrences/reminders. Safe to rerun due to unique constraints."""
    today = today or date.today()
    created = 0
    obligations = db.scalars(select(Obligation).where(Obligation.active.is_(True))).all()
    for ob in obligations:
        year, month = today.year, today.month
        for _ in range(months_ahead + 1):
            due = due_date_for_month(year, month, ob.due_day)
            if due >= today:
                occurrence = db.scalar(select(Occurrence).where(
                    Occurrence.obligation_id == ob.id, Occurrence.due_date == due))
                if occurrence is None:
                    occurrence = Occurrence(obligation_id=ob.id, user_id=ob.user_id, due_date=due)
                    db.add(occurrence)
                    db.flush()
                for days_before in ob.remind_days_before:
                    scheduled = due - timedelta(days=int(days_before))
                    existing = db.scalar(select(Reminder).where(
                        Reminder.occurrence_id == occurrence.id,
                        Reminder.scheduled_date == scheduled))
                    if existing is None:
                        db.add(Reminder(occurrence_id=occurrence.id, scheduled_date=scheduled))
                        created += 1
            year, month = next_month(year, month)
    db.commit()
    return created

def mark_paid(db: Session, occurrence: Occurrence):
    occurrence.status = "paid"
    reminders = db.scalars(select(Reminder).where(
        Reminder.occurrence_id == occurrence.id, Reminder.status == "pending")).all()
    for reminder in reminders:
        reminder.status = "cancelled"
    db.commit()
