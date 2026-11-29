
from sqlalchemy.orm import Session

from app.database.models import Offer, Campaign
from app.schemas.offer import OfferCreate, OfferUpdate
from app.services.keitaro import KeitaroClient


def get_offers(db: Session, campaign_id: int):
    return (
        db.query(Offer)
        .filter(Offer.campaign_id == campaign_id)
        .order_by(Offer.id.desc())
        .all()
    )


def get_offer(db: Session, offer_id: int):
    return db.query(Offer).filter(Offer.id == offer_id).first()


def _get_keitaro_offers_stream(
    keitaro: KeitaroClient,
    campaign: Campaign,
):
    if not campaign.keitaro_offers_stream_id:
        raise ValueError(
            "Keitaro offers stream is not configured for this campaign"
        )

    stream = keitaro.get(
        f"/streams/{campaign.keitaro_offers_stream_id}"
    )

    if not isinstance(stream, dict):
        raise ValueError("Invalid response from Keitaro")

    if int(stream.get("campaign_id", 0)) != campaign.keitaro_campaign_id:
        raise ValueError("Offers stream belongs to another campaign")

    return stream


def _validate_keitaro_offer(
    keitaro: KeitaroClient,
    offer_id: int,
):
    available_offers = keitaro.get("/offers")

    if not isinstance(available_offers, list):
        raise ValueError("Invalid offers catalog response from Keitaro")

    source_offer = next(
        (
            item for item in available_offers
            if int(item["id"]) == offer_id
        ),
        None,
    )

    if not source_offer:
        raise ValueError(f"Offer {offer_id} not found in Keitaro")

    if source_offer.get("state") != "active":
        raise ValueError(f"Offer {offer_id} is not active in Keitaro")

    return source_offer


def _sync_keitaro_offers(
    campaign: Campaign,
    offers: list[Offer],
):
    if not campaign.keitaro_campaign_id:
        return

    if not offers:
        raise ValueError(
            "A Keitaro campaign must have at least one offer"
        )

    if not any(offer.is_active for offer in offers):
        raise ValueError(
            "A Keitaro campaign must have at least one active offer"
        )

    if any(not offer.keitaro_offer_id for offer in offers):
        raise ValueError(
            "Every offer in a Keitaro campaign must have a Keitaro offer ID"
        )

    offer_ids = [offer.keitaro_offer_id for offer in offers]

    if len(offer_ids) != len(set(offer_ids)):
        raise ValueError("Duplicate offers are not allowed")

    keitaro = KeitaroClient()
    stream = _get_keitaro_offers_stream(keitaro, campaign)

    count = len(offers)
    base_share = 100 // count
    remainder = 100 % count

    payload = {
        "campaign_id": stream["campaign_id"],
        "type": stream["type"],
        "name": stream["name"],
        "position": stream["position"],
        "weight": stream.get("weight", 0),
        "action_options": stream.get("action_options") or {},
        "comments": stream.get("comments") or "",
        "state": stream["state"],
        "action_type": stream.get("action_type") or "http",
        "schema": stream["schema"],
        "collect_clicks": stream.get("collect_clicks", True),
        "filter_or": stream.get("filter_or", False),
        "filters": [
            {
                "name": item["name"],
                "mode": item["mode"],
                "payload": item["payload"],
            }
            for item in stream.get("filters", [])
        ],
        "triggers": [
            {
                key: item[key]
                for key in (
                    "condition",
                    "target",
                    "selected_page",
                    "pattern",
                    "action",
                    "interval",
                    "alternative_urls",
                    "grab_from_page",
                    "av_settings",
                    "reverse",
                    "scan_page",
                )
                if key in item
            }
            for item in stream.get("triggers", [])
        ],
        "landings": [
            {
                "landing_id": item["landing_id"],
                "share": item["share"],
                "state": item["state"],
            }
            for item in stream.get("landings", [])
        ],
        "offers": [
            {
                "offer_id": offer.keitaro_offer_id,
                "share": base_share + (1 if index < remainder else 0),
                "state": "active" if offer.is_active else "disabled",
            }
            for index, offer in enumerate(offers)
        ],
    }

    keitaro.put(
        f"/streams/{campaign.keitaro_offers_stream_id}",
        json=payload,
    )


def create_offer(
    db: Session,
    campaign: Campaign,
    offer_data: OfferCreate,
):
    data = offer_data.model_dump()

    try:
        if campaign.keitaro_campaign_id:
            offer_id = data.get("keitaro_offer_id")

            if not offer_id:
                raise ValueError("Keitaro offer ID is required")

            keitaro = KeitaroClient()
            _validate_keitaro_offer(keitaro, offer_id)

            existing = (
                db.query(Offer)
                .filter(
                    Offer.campaign_id == campaign.id,
                    Offer.keitaro_offer_id == offer_id,
                )
                .first()
            )

            if existing:
                raise ValueError(
                    "This offer is already added to the campaign"
                )

        offer = Offer(
            **data,
            campaign_id=campaign.id,
        )

        db.add(offer)
        db.flush()

        current_offers = get_offers(db, campaign.id)

        _sync_keitaro_offers(campaign, current_offers)

        db.commit()
        db.refresh(offer)

        return offer

    except Exception:
        db.rollback()
        raise


def update_offer(
    db: Session,
    offer: Offer,
    offer_data: OfferUpdate,
):
    update_data = offer_data.model_dump(exclude_unset=True)

    try:
        campaign = (
            db.query(Campaign)
            .filter(Campaign.id == offer.campaign_id)
            .first()
        )

        if campaign and campaign.keitaro_campaign_id:
            new_keitaro_id = update_data.get(
                "keitaro_offer_id",
                offer.keitaro_offer_id,
            )

            if new_keitaro_id != offer.keitaro_offer_id:
                if not new_keitaro_id:
                    raise ValueError("Keitaro offer ID is required")

                keitaro = KeitaroClient()
                _validate_keitaro_offer(keitaro, new_keitaro_id)

                duplicate = (
                    db.query(Offer)
                    .filter(
                        Offer.campaign_id == campaign.id,
                        Offer.keitaro_offer_id == new_keitaro_id,
                        Offer.id != offer.id,
                    )
                    .first()
                )

                if duplicate:
                    raise ValueError(
                        "This offer is already added to the campaign"
                    )

        for field, value in update_data.items():
            setattr(offer, field, value)

        db.flush()

        if campaign:
            _sync_keitaro_offers(
                campaign,
                get_offers(db, campaign.id),
            )

        db.commit()
        db.refresh(offer)

        return offer

    except Exception:
        db.rollback()
        raise


def delete_offer(db: Session, offer: Offer):
    campaign = (
        db.query(Campaign)
        .filter(Campaign.id == offer.campaign_id)
        .first()
    )

    try:
        db.delete(offer)
        db.flush()

        if campaign:
            _sync_keitaro_offers(
                campaign,
                get_offers(db, campaign.id),
            )

        db.commit()

    except Exception:
        db.rollback()
        raise
