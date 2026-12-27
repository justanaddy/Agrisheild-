from fastapi import APIRouter, HTTPException, Query
from ..database import query, save
from .fields import field

router = APIRouter(prefix="/alerts")


@router.get("/{field_id}")
def alerts(
    field_id: int,
    limit: int = Query(50, ge=1, le=500),
    unacknowledged_only: bool = False,
):
    field(field_id)
    return query(
        "SELECT * FROM alerts WHERE field_id=? AND (?=0 OR acknowledged=0) ORDER BY id DESC LIMIT ?",
        field_id,
        unacknowledged_only,
        limit,
    )


@router.post("/{alert_id}/acknowledge")
def acknowledge(alert_id: int):
    save("UPDATE alerts SET acknowledged=1 WHERE id=?", alert_id)
    rows = query("SELECT * FROM alerts WHERE id=?", alert_id)
    if not rows:
        raise HTTPException(404, "Alert not found")
    return rows[0]
