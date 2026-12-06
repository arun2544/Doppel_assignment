from fastapi import FastAPI, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from sqlalchemy import select
from datetime import date
from .database import Base, engine, get_db
from . import models, schemas
from .services import generate_schedule, mark_paid

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Monthly Household Reminder API", version="1.0.0",
              description="Local runnable MVP. Production scale-out architecture is documented in README.")

def current_user(x_user_id: int = Header(..., alias="X-User-ID"), db: Session = Depends(get_db)):
    user = db.get(models.User, x_user_id)
    if user is None:
        raise HTTPException(401, "Unknown user. Create a user first.")
    return user

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/v1/users", response_model=schemas.UserOut, status_code=201)
def create_user(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    if db.scalar(select(models.User).where(models.User.email == payload.email)):
        raise HTTPException(409, "Email already registered")
    user = models.User(**payload.model_dump())
    db.add(user); db.commit(); db.refresh(user)
    return user

@app.post("/v1/payees", response_model=schemas.PayeeOut, status_code=201)
def create_payee(payload: schemas.PayeeCreate, user=Depends(current_user), db: Session = Depends(get_db)):
    item = models.Payee(user_id=user.id, **payload.model_dump())
    db.add(item); db.commit(); db.refresh(item)
    return item

@app.get("/v1/payees", response_model=list[schemas.PayeeOut])
def list_payees(user=Depends(current_user), db: Session = Depends(get_db)):
    return db.scalars(select(models.Payee).where(models.Payee.user_id == user.id)).all()

@app.delete("/v1/payees/{payee_id}", status_code=204)
def delete_payee(payee_id: int, user=Depends(current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(models.Payee).where(models.Payee.id == payee_id, models.Payee.user_id == user.id))
    if not item: raise HTTPException(404, "Payee not found")
    db.delete(item); db.commit()

@app.post("/v1/obligations", response_model=schemas.ObligationOut, status_code=201)
def create_obligation(payload: schemas.ObligationCreate, user=Depends(current_user), db: Session = Depends(get_db)):
    if payload.payee_id is not None:
        payee = db.scalar(select(models.Payee).where(models.Payee.id == payload.payee_id, models.Payee.user_id == user.id))
        if not payee: raise HTTPException(404, "Payee not found")
    if any(d < 0 or d > 31 for d in payload.remind_days_before):
        raise HTTPException(422, "Reminder offsets must be between 0 and 31 days")
    item = models.Obligation(user_id=user.id, **payload.model_dump())
    db.add(item); db.commit(); db.refresh(item)
    return item

@app.get("/v1/obligations", response_model=list[schemas.ObligationOut])
def list_obligations(user=Depends(current_user), db: Session = Depends(get_db)):
    return db.scalars(select(models.Obligation).where(models.Obligation.user_id == user.id)).all()

@app.patch("/v1/obligations/{obligation_id}")
def update_obligation(obligation_id: int, payload: dict, user=Depends(current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(models.Obligation).where(models.Obligation.id == obligation_id, models.Obligation.user_id == user.id))
    if not item: raise HTTPException(404, "Obligation not found")
    allowed = {"title", "amount", "currency", "due_day", "remind_days_before", "active", "payee_id"}
    if set(payload) - allowed: raise HTTPException(422, "Unsupported fields")
    if "amount" in payload and float(payload["amount"]) <= 0: raise HTTPException(422, "Amount must be positive")
    if "due_day" in payload and not 1 <= int(payload["due_day"]) <= 31: raise HTTPException(422, "due_day must be 1..31")
    for key, value in payload.items(): setattr(item, key, value)
    db.commit()
    return {"id": item.id, "updated": True}

@app.delete("/v1/obligations/{obligation_id}", status_code=204)
def delete_obligation(obligation_id: int, user=Depends(current_user), db: Session = Depends(get_db)):
    item = db.scalar(select(models.Obligation).where(models.Obligation.id == obligation_id, models.Obligation.user_id == user.id))
    if not item: raise HTTPException(404, "Obligation not found")
    item.active = False
    db.commit()

@app.post("/v1/scheduler/run")
def run_scheduler(user=Depends(current_user), db: Session = Depends(get_db)):
    # Demo endpoint: production scheduler runs independently, not from a user request.
    return {"reminders_created": generate_schedule(db)}

@app.get("/v1/occurrences")
def list_occurrences(user=Depends(current_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(models.Occurrence).where(models.Occurrence.user_id == user.id).order_by(models.Occurrence.due_date)).all()
    return [{"id": r.id, "obligation_id": r.obligation_id, "due_date": r.due_date, "status": r.status} for r in rows]

@app.post("/v1/occurrences/{occurrence_id}/pay")
def pay_occurrence(occurrence_id: int, user=Depends(current_user), db: Session = Depends(get_db)):
    occurrence = db.scalar(select(models.Occurrence).where(models.Occurrence.id == occurrence_id, models.Occurrence.user_id == user.id))
    if not occurrence: raise HTTPException(404, "Occurrence not found")
    mark_paid(db, occurrence)
    return {"id": occurrence.id, "status": "paid", "pending_reminders_cancelled": True}

@app.get("/v1/reminders")
def list_reminders(user=Depends(current_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(models.Reminder).join(models.Occurrence).where(models.Occurrence.user_id == user.id).order_by(models.Reminder.scheduled_date)).all()
    return [{"id": r.id, "occurrence_id": r.occurrence_id, "scheduled_date": r.scheduled_date, "status": r.status, "attempts": r.attempts} for r in rows]

@app.get("/v1/summary")
def summary(user=Depends(current_user), db: Session = Depends(get_db)):
    obligations = db.scalars(select(models.Obligation).where(models.Obligation.user_id == user.id, models.Obligation.active.is_(True))).all()
    return {"active_obligations": len(obligations), "monthly_total": sum(o.amount for o in obligations)}
