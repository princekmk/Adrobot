
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class CampaignBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    geo: str = Field(min_length=2, max_length=100)

    domain: str = Field(min_length=1, max_length=255)
    domain_id: int | None = None

    group: str | None = None
    group_id: int | None = None

    traffic_source: str | None = None
    traffic_source_id: int | None = None


class CampaignCreate(CampaignBase):
    domain_id: int
    group_id: int
    traffic_source_id: int
    keitaro_offer_ids: list[int] = Field(min_length=1)


class CampaignUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    geo: str | None = Field(default=None, min_length=2, max_length=100)

    domain: str | None = Field(default=None, min_length=1, max_length=255)
    domain_id: int | None = None

    group: str | None = None
    group_id: int | None = None

    traffic_source: str | None = None
    traffic_source_id: int | None = None


class CampaignResponse(CampaignBase):
    id: int
    alias: str | None = None

    keitaro_campaign_id: int | None = None
    keitaro_geo_stream_id: int | None = None
    keitaro_offers_stream_id: int | None = None

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
