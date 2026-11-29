
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class OfferBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    url: str | None = Field(default=None, max_length=2048)
    keitaro_offer_id: int | None = None
    geo: str | None = None


class OfferCreate(OfferBase):
    pass


class OfferUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    url: str | None = Field(default=None, max_length=2048)
    keitaro_offer_id: int | None = None
    geo: str | None = None
    is_active: bool | None = None


class OfferResponse(OfferBase):
    id: int
    campaign_id: int
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
