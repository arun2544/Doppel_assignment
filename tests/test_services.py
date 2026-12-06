from datetime import date
from app.services import due_date_for_month

def test_due_day_clamps_to_month_end():
    assert due_date_for_month(2025, 2, 31) == date(2025, 2, 28)
    assert due_date_for_month(2024, 2, 31) == date(2024, 2, 29)
