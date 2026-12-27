from pydantic import BaseModel, Field, ConfigDict


class FieldInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, allow_inf_nan=False)
    name: str = Field(min_length=1, max_length=150)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    owner_name: str | None = None
    crop: str = "Rice/Paddy"
    area_hectares: float = Field(default=1, gt=0)


class PredictionInput(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False, extra="forbid")
    field_id: int = Field(gt=0)
    rainfall: float | None = Field(None, ge=0)
    temperature: float | None = None
    humidity: float | None = Field(None, ge=0, le=100)
    soil_moisture: float | None = Field(None, ge=0, le=100)
