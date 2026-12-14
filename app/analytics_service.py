from collections import Counter
from statistics import mean

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Calculation


def summarize_calculations(records):
    """Generate statistics for a collection of calculations."""
    records = list(records)

    counts = {
        "add": 0,
        "sub": 0,
        "multiply": 0,
        "divide": 0,
    }

    counts.update(Counter(item.type for item in records))

    return {
        "total_calculations": len(records),
        "average_result": (
            round(mean(item.result for item in records), 2)
            if records else None
        ),
        "average_operand": (
            round(mean(
                value
                for item in records
                for value in (item.a, item.b)
            ), 2)
            if records else None
        ),
        "favorite_operation": (
            max(counts, key=counts.get)
            if records else None
        ),
        "operation_breakdown": counts,
        "recent_calculations": sorted(
            records,
            key=lambda item: item.id,
            reverse=True,
        )[:5],
    }


def get_calculation_analytics(
    db: Session,
    user_id: int,
    operation=None,
):
    """Retrieve analytics for the authenticated user only."""
    query = select(Calculation).where(
        Calculation.user_id == user_id
    )

    if operation is not None:
        query = query.where(
            Calculation.type == operation
        )

    records = db.scalars(query).all()
    return summarize_calculations(records)
