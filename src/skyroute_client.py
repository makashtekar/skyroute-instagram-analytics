"""
Sky Route Instagram Analytics Client.

Supports both:
1. Sky Route Direct Edge Gateway (https://api.skyrouteapi.com) via SKYROUTE_API_KEY
2. RapidAPI Hub Proxy via RAPIDAPI_KEY
"""

import os
from typing import Any, Dict, Optional
import requests
from dotenv import load_dotenv

load_dotenv()

DIRECT_BASE_URL = "https://api.skyrouteapi.com"
RAPIDAPI_HOST = "instagram-scraper-data-api-no-login-mcp-ai-ready.p.rapidapi.com"
RAPIDAPI_BASE_URL = f"https://{RAPIDAPI_HOST}"


class SkyRouteAnalyticsClient:
    """Thin, zero-login client for Instagram Data Analytics endpoints."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        rapidapi_key: Optional[str] = None,
        timeout: int = 25,
    ) -> None:
        self.api_key = (api_key or os.getenv("SKYROUTE_API_KEY") or "").strip()
        self.rapidapi_key = (rapidapi_key or os.getenv("RAPIDAPI_KEY") or "").strip()
        self.timeout = timeout

        if self.api_key:
            self.base_url = DIRECT_BASE_URL
            self.headers = {
                "X-API-Key": self.api_key,
                "Accept": "application/json",
            }
        elif self.rapidapi_key:
            self.base_url = RAPIDAPI_BASE_URL
            self.headers = {
                "x-rapidapi-key": self.rapidapi_key,
                "x-rapidapi-host": RAPIDAPI_HOST,
                "Accept": "application/json",
            }
        else:
            raise ValueError(
                "Missing credentials. Set SKYROUTE_API_KEY or RAPIDAPI_KEY in your environment or .env file."
            )

    def _get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        response = requests.get(url, headers=self.headers, params=params or {}, timeout=self.timeout)
        payload = response.json()
        if not payload.get("success"):
            err = payload.get("error") or {}
            raise RuntimeError(f"Sky Route API error on {path}: {err.get('message') or response.text}")
        return payload.get("data") or {}

    def get_user_id(self, username: str) -> str:
        data = self._get("/v1/get_ig_user_id.php", {"username": username.lstrip("@")})
        return str(data["user_id"])

    def get_profile_hover(self, user_id: str) -> Dict[str, Any]:
        return self._get("/v1/ig_get_fb_profile_hover.php", {"user_id": user_id})

    def get_user_about(self, username: str) -> Dict[str, Any]:
        return self._get("/v1/get_ig_user_about.php", {"username": username.lstrip("@")})

    def get_user_posts(self, username: str, pagination_token: Optional[str] = None) -> Dict[str, Any]:
        params: Dict[str, Any] = {"username": username.lstrip("@")}
        if pagination_token:
            params["pagination_token"] = pagination_token
        return self._get("/v1/get_ig_user_posts.php", params)

    def get_user_reels(self, user_id: str, pagination_token: Optional[str] = None) -> Dict[str, Any]:
        params: Dict[str, Any] = {"user_id": user_id}
        if pagination_token:
            params["pagination_token"] = pagination_token
        return self._get("/v1/get_ig_user_reels.php", params)

    def get_media_comments(self, media_code: str, pagination_token: Optional[str] = None) -> Dict[str, Any]:
        params: Dict[str, Any] = {"media_code": media_code}
        if pagination_token:
            params["pagination_token"] = pagination_token
        return self._get("/v1/get_media_comments.php", params)

    def search_hashtag(self, hashtag: str, pagination_token: Optional[str] = None) -> Dict[str, Any]:
        params: Dict[str, Any] = {"hashtag": hashtag.lstrip("#")}
        if pagination_token:
            params["pagination_token"] = pagination_token
        return self._get("/v1/search_hashtag.php", params)
