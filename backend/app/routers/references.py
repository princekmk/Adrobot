from fastapi import APIRouter, HTTPException, status

from app.services.keitaro import KeitaroClient, KeitaroAPIError


router = APIRouter(
    prefix="/api/references",
    tags=["References"],
)


def get_reference_data(path: str):
    try:
        return KeitaroClient().get(path)
    except KeitaroAPIError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc


@router.get("/domains")
def list_domains():
    return get_reference_data("/domains")


@router.get("/groups")
def list_groups():
    return get_reference_data("/groups?type=campaigns")


@router.get("/traffic-sources")
def list_traffic_sources():
    return get_reference_data("/traffic_sources")


@router.get("/offers")
def list_keitaro_offers():
    return get_reference_data("/offers")