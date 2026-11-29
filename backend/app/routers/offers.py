
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.schemas.offer import (
    OfferCreate,
    OfferUpdate,
    OfferResponse,
)
from app.services import offer_service, campaign_service
from app.services.keitaro import KeitaroAPIError


router = APIRouter(
    prefix="/api",
    tags=["Offers"],
)


def handle_service_error(exc: Exception):
    if isinstance(exc, ValueError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    if isinstance(exc, KeitaroAPIError):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc

    if isinstance(exc, IntegrityError):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Database conflict",
        ) from exc

    raise exc


@router.get(
    "/campaigns/{campaign_id}/offers",
    response_model=list[OfferResponse],
)
def list_offers(
    campaign_id: int,
    db: Session = Depends(get_db),
):
    campaign = campaign_service.get_campaign(db, campaign_id)

    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found",
        )

    return offer_service.get_offers(db, campaign_id)


@router.post(
    "/campaigns/{campaign_id}/offers",
    response_model=OfferResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_offer(
    campaign_id: int,
    offer_data: OfferCreate,
    db: Session = Depends(get_db),
):
    campaign = campaign_service.get_campaign(db, campaign_id)

    if not campaign:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Campaign not found",
        )

    try:
        return offer_service.create_offer(db, campaign, offer_data)
    except (ValueError, KeitaroAPIError, IntegrityError) as exc:
        handle_service_error(exc)


@router.patch(
    "/offers/{offer_id}",
    response_model=OfferResponse,
)
def update_offer(
    offer_id: int,
    offer_data: OfferUpdate,
    db: Session = Depends(get_db),
):
    offer = offer_service.get_offer(db, offer_id)

    if not offer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Offer not found",
        )

    try:
        return offer_service.update_offer(db, offer, offer_data)
    except (ValueError, KeitaroAPIError, IntegrityError) as exc:
        handle_service_error(exc)


@router.delete(
    "/offers/{offer_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_offer(
    offer_id: int,
    db: Session = Depends(get_db),
):
    offer = offer_service.get_offer(db, offer_id)

    if not offer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Offer not found",
        )

    try:
        offer_service.delete_offer(db, offer)
    except (ValueError, KeitaroAPIError, IntegrityError) as exc:
        handle_service_error(exc)

    return None
