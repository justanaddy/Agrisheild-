from fastapi import APIRouter, HTTPException
from ..database import query, insert, save
from ..schemas import FieldInput

router = APIRouter(prefix="/fields")


@router.get("")
def fields():
    return query("SELECT * FROM fields ORDER BY id")


@router.get("/{field_id}")
def field(field_id: int):
    rows = query("SELECT * FROM fields WHERE id=?", field_id)
    if not rows:
        raise HTTPException(404, "Field not found")
    return rows[0]


@router.post("", status_code=201)
def register(body: FieldInput):
    return field(insert("fields", body.model_dump()))


@router.delete("/{field_id}", status_code=204)
def delete(field_id: int):
    field(field_id)
    save("DELETE FROM fields WHERE id=?", field_id)
