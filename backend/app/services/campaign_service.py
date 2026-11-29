
from sqlalchemy.orm import Session, selectinload

from app.database.models import Campaign, Offer
from app.schemas.campaign import CampaignCreate, CampaignUpdate
from app.services.keitaro import KeitaroClient, KeitaroAPIError


def get_campaigns(db: Session):
    return (
        db.query(Campaign)
        .options(selectinload(Campaign.offers))
        .order_by(Campaign.id.desc())
        .all()
    )


def get_campaign(db: Session, campaign_id: int):
    return (
        db.query(Campaign)
        .options(selectinload(Campaign.offers))
        .filter(Campaign.id == campaign_id)
        .first()
    )


def create_campaign(db: Session, campaign_data: CampaignCreate):
    keitaro = KeitaroClient()

    data = campaign_data.model_dump()
    offer_ids = data.pop("keitaro_offer_ids")

    # Проверяем выбранные офферы в каталоге Keitaro.
    available_offers = keitaro.get("/offers")

    if not isinstance(available_offers, list):
        raise ValueError("Invalid offers catalog response from Keitaro")

    if len(offer_ids) != len(set(offer_ids)):
        raise ValueError("Duplicate offers are not allowed")

    offers_by_id = {
        int(offer["id"]): offer
        for offer in available_offers
    }

    invalid_ids = set(offer_ids) - set(offers_by_id)

    if invalid_ids:
        raise ValueError(
            f"Offers not found in Keitaro: {sorted(invalid_ids)}"
        )

    selected_offers = [
        offers_by_id[offer_id]
        for offer_id in offer_ids
    ]

    for offer in selected_offers:
        if offer.get("state") != "active":
            raise ValueError(
                f"Offer {offer['id']} is not active in Keitaro"
            )

        if data["geo"] not in (offer.get("country") or []):
            raise ValueError(
                f"Offer {offer['id']} does not support GEO {data['geo']}"
            )

    # Формируем уникальный alias.
    alias = data["name"].strip().lower().replace(" ", "_")

    campaign_payload = {
        "alias": alias,
        "name": data["name"],
        "type": "position",
        "state": "active",
        "domain_id": data["domain_id"],
        "group_id": str(data["group_id"]),
        "traffic_source_id": data["traffic_source_id"],
    }

    created_campaign = None
    created_stream_ids = []

    try:
        # Создаём кампанию в Keitaro.
        created_campaign = keitaro.post(
            "/campaigns",
            json=campaign_payload,
        )
        keitaro_campaign_id = int(created_campaign["id"])

        # Создаём GEO-поток.
        geo_stream = keitaro.post(
            "/streams",
            json={
                "campaign_id": keitaro_campaign_id,
                "type": "regular",
                "name": f"Geo {data['geo']}",
                "state": "active",
                "action_type": "http",
                "action_payload": "https://google.com",
                "schema": "redirect",
                "filters": [
                    {
                        "name": "country",
                        "mode": "accept",
                        "payload": [data["geo"]],
                    }
                ],
            },
        )

        geo_stream_id = int(geo_stream["id"])
        created_stream_ids.append(geo_stream_id)

        # Рассчитываем доли офферов.
        base_share = 100 // len(offer_ids)
        remainder = 100 % len(offer_ids)

        # Создаём основной поток с выбранными офферами.
        offers_stream = keitaro.post(
            "/streams",
            json={
                "campaign_id": keitaro_campaign_id,
                "type": "default",
                "name": "Offers",
                "state": "active",
                "schema": "landings",
                "offers": [
                    {
                        "offer_id": offer_id,
                        "share": base_share + (
                            1 if index < remainder else 0
                        ),
                        "state": "active",
                    }
                    for index, offer_id in enumerate(offer_ids)
                ],
            },
        )

        offers_stream_id = int(offers_stream["id"])
        created_stream_ids.append(offers_stream_id)

        # Сохраняем кампанию локально.
        campaign = Campaign(
            name=data["name"],
            alias=alias,
            geo=data["geo"],
            domain=data["domain"],
            domain_id=data["domain_id"],
            group=data.get("group"),
            group_id=data["group_id"],
            traffic_source=data.get("traffic_source"),
            traffic_source_id=data["traffic_source_id"],
            keitaro_campaign_id=keitaro_campaign_id,
            keitaro_geo_stream_id=geo_stream_id,
            keitaro_offers_stream_id=offers_stream_id,
        )

        db.add(campaign)
        db.flush()

        # Сохраняем связи с выбранными офферами.
        for offer_id in offer_ids:
            source_offer = offers_by_id[offer_id]

            db.add(
                Offer(
                    name=source_offer["name"],
                    keitaro_offer_id=offer_id,
                    geo=data["geo"],
                    is_active=True,
                    campaign_id=campaign.id,
                )
            )

        db.commit()
        db.refresh(campaign)

        return campaign

    except Exception:
        db.rollback()

        # Удаляем созданные потоки в обратном порядке.
        for stream_id in reversed(created_stream_ids):
            try:
                keitaro.delete(f"/streams/{stream_id}")
            except KeitaroAPIError:
                pass

        # Удаляем кампанию, если она успела создаться.
        if created_campaign:
            try:
                keitaro.delete(
                    f"/campaigns/{created_campaign['id']}"
                )
            except KeitaroAPIError:
                pass

        raise


def update_campaign(
    db: Session,
    campaign: Campaign,
    campaign_data: CampaignUpdate,
):
    update_data = campaign_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(campaign, field, value)

    db.commit()
    db.refresh(campaign)

    return campaign


def delete_campaign(db: Session, campaign: Campaign):
    db.delete(campaign)
    db.commit()
