from collections import Counter
from statistics import mean, median

from sqlalchemy import select

from .database import events


def record(db, result, category):
    row = {
        k: result[k]
        for k in ("normalized_query", "corrected_query", "execution_time_ms")
    }
    with db.begin() as conn:
        conn.execute(
            events.insert().values(
                **row,
                query=result["original_query"],
                category=category,
                result_count=result["total_results"],
            )
        )


def summary(db, engine):
    with db.connect() as conn:
        rows = conn.execute(select(events).order_by(events.c.id)).all()
    latency = [r.execution_time_ms for r in rows]

    def counts(values):
        return [dict(name=k, count=v) for k, v in Counter(values).most_common(10)]

    volume = Counter(str(r.created_at.date()) for r in rows)
    return dict(
        **engine.stats,
        searches=len(rows),
        average_ms=mean(latency) if rows else None,
        median_ms=median(latency) if rows else None,
        corrected=sum(bool(r.corrected_query) for r in rows),
        popular=counts(r.normalized_query for r in rows),
        empty=counts(r.normalized_query for r in rows if not r.result_count),
        categories=counts(r.category for r in rows if r.category),
        volume=[dict(name=k, count=v) for k, v in volume.items()],
        distribution=counts(p["category"] for p in engine.products.values()),
    )
