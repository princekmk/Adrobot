
from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    DateTime,
    Boolean,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database.database import Base


class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(255), nullable=False, unique=True)
    alias = Column(String(255), nullable=True, unique=True)

    keitaro_campaign_id = Column(Integer, nullable=True, unique=True)
    keitaro_geo_stream_id = Column(Integer, nullable=True)
    keitaro_offers_stream_id = Column(Integer, nullable=True)

    geo = Column(String(100), nullable=False)

    domain = Column(String(255), nullable=False)
    domain_id = Column(Integer, nullable=True)

    group = Column(String(255), nullable=True)
    group_id = Column(Integer, nullable=True)

    traffic_source = Column(String(255), nullable=True)
    traffic_source_id = Column(Integer, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    offers = relationship(
        "Offer",
        back_populates="campaign",
        cascade="all, delete-orphan",
    )


class Offer(Base):
    __tablename__ = "offers"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(255), nullable=False)
    url = Column(String(2048), nullable=True)

    keitaro_offer_id = Column(Integer, nullable=True)

    geo = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    campaign_id = Column(
        Integer,
        ForeignKey("campaigns.id", ondelete="CASCADE"),
        nullable=False,
    )

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    campaign = relationship("Campaign", back_populates="offers")
