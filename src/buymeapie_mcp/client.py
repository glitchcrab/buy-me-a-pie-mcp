import os
import requests
from mcp.server.mcpserver.exceptions import ToolError

_BASE_URL = "https://app.buymeapie.com"


class BuyMeAPieError(ToolError):
    pass


class BuyMeAPieClient:
    def __init__(self):
        username = os.environ.get("BUYMEAPIE_USERNAME")
        pin = os.environ.get("BUYMEAPIE_PIN")
        if not username or not pin:
            raise BuyMeAPieError("BUYMEAPIE_USERNAME and BUYMEAPIE_PIN must be set")

        self._session = requests.Session()
        self._session.auth = (username, pin)
        self._session.headers.update(
            {
                "Origin": "https://app.buymeapie.com",
                "Accept": "application/json, text/plain, */*",
                "User-Agent": (
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_6) "
                    "AppleWebKit/605.1.15 (KHTML, like Gecko) "
                    "Version/15.3 Safari/605.1.15"
                ),
            }
        )
        self._login()

    def _url(self, endpoint: str) -> str:
        return f"{_BASE_URL}/{endpoint}"

    def _request(self, method: str, endpoint: str, **kwargs) -> dict | list:
        resp = self._session.request(method, self._url(endpoint), **kwargs)
        if resp.status_code not in (200, 201):
            raise BuyMeAPieError(
                f"{method.upper()} {endpoint} returned {resp.status_code}: {resp.text}"
            )
        if not resp.text:
            return {}
        return resp.json()

    def _login(self):
        self._request("get", "bauth")

    # Lists

    def get_lists(self) -> list[dict]:
        return self._request("get", "lists")

    def create_list(self, name: str) -> dict:
        return self._request(
            "post",
            "lists",
            json={"items_not_purchased": 0, "items_purchased": 0, "name": name},
        )

    def delete_list(self, list_id: str) -> dict:
        return self._request("delete", f"lists/{list_id}")

    def rename_list(self, list_id: str, name: str, emails: list[str] | None = None) -> dict:
        return self._request(
            "put",
            f"lists/{list_id}",
            json={"name": name, "emails": emails or []},
        )

    # Items

    def get_items(self, list_id: str) -> list[dict]:
        return self._request("get", f"lists/{list_id}/items")

    def add_item(self, list_id: str, name: str, amount: str = "") -> dict:
        return self._request(
            "post",
            f"lists/{list_id}/items",
            json={"amount": amount, "is_purchased": False, "title": name},
        )

    def update_item(
        self,
        list_id: str,
        item_id: str,
        *,
        name: str,
        amount: str,
        is_purchased: bool,
    ) -> dict:
        return self._request(
            "put",
            f"lists/{list_id}/items/{item_id}",
            json={"title": name, "amount": amount, "is_purchased": is_purchased},
        )

    def delete_item(self, list_id: str, item_id: str) -> dict:
        return self._request("delete", f"lists/{list_id}/items/{item_id}")
