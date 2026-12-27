from ..config import settings, center
from ..database import query, insert


def seed():
    name = settings["FIELD_NAME"]
    if not query("SELECT id FROM fields WHERE name=?", name):
        insert(
            "fields",
            dict(
                name=name,
                owner_name="Demo Farmer",
                latitude=center[0],
                longitude=center[1],
                area_hectares=1,
                crop="Rice/Paddy",
            ),
        )
