import httpx

from app.core.config import settings


class KeitaroAPIError(Exception):
    """Error returned by the Keitaro API."""


class KeitaroClient:
    def __init__(self):
        self.base_url = settings.KEITARO_BASE_URL.rstrip("/")
        self.api_key = settings.KEITARO_API_KEY

        if not self.base_url:
            raise ValueError("KEITARO_BASE_URL is not configured")

        if not self.api_key:
            raise ValueError("KEITARO_API_KEY is not configured")

        self.headers = {
            "Api-Key": self.api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    def request(self, method: str, path: str, **kwargs):
        url = f"{self.base_url}/{path.lstrip('/')}"

        try:
            response = httpx.request(
                method=method,
                url=url,
                headers=self.headers,
                timeout=30.0,
                **kwargs,
            )
            response.raise_for_status()

            if response.status_code == 204 or not response.content:
                return None

            try:
                return response.json()
            except ValueError:
                return response.text

        except httpx.HTTPStatusError as exc:
            raise KeitaroAPIError(
                f"Keitaro API returned HTTP {exc.response.status_code}: "
                f"{exc.response.text}"
            ) from exc

        except httpx.RequestError as exc:
            raise KeitaroAPIError(
                f"Could not connect to Keitaro API: {exc}"
            ) from exc

    def get(self, path: str, **kwargs):
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs):
        return self.request("POST", path, **kwargs)

    def put(self, path: str, **kwargs):
        return self.request("PUT", path, **kwargs)

    def delete(self, path: str, **kwargs):
        return self.request("DELETE", path, **kwargs)