"""Best-effort IP -> approximate location resolution. This is metadata about
where a request originated (for analytics/abuse-signal purposes), never a
citizen-facing "we know where you are" claim, and it never blocks the
request it's attached to — any failure just means no location is recorded.

Uses ip-api.com's free, no-API-key endpoint (fine for low-volume/non-commercial
use — see https://ip-api.com/docs). No key is required or configured; if this
service is ever unreachable, callers still get a clean `None`."""

import ipaddress
import json
import logging
import urllib.request
from dataclasses import dataclass

from fastapi import Request

logger = logging.getLogger("app.geolocation")

IP_API_URL = "http://ip-api.com/json/{ip}?fields=status,country,regionName,city,query"
REQUEST_TIMEOUT_SECONDS = 2.0


@dataclass
class IpLocation:
    ip: str
    city: str | None
    region: str | None
    country: str | None

    @property
    def display(self) -> str:
        parts = [p for p in (self.city, self.region, self.country) if p]
        return ", ".join(parts) if parts else "Unknown"


def get_client_ip(request: Request) -> str:
    """Prefers X-Forwarded-For (set by a reverse proxy in front of the app in
    a real deployment) and falls back to the direct connection address."""
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def _is_private(ip: str) -> bool:
    try:
        addr = ipaddress.ip_address(ip)
        return addr.is_private or addr.is_loopback
    except ValueError:
        return True


def resolve_ip_location(ip: str) -> IpLocation | None:
    if not ip or ip == "unknown" or _is_private(ip):
        return None
    try:
        req = urllib.request.Request(IP_API_URL.format(ip=ip), headers={"User-Agent": "GrievanceLens/1.0"})
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT_SECONDS) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="ignore"))
        if data.get("status") != "success":
            return None
        return IpLocation(
            ip=ip, city=data.get("city") or None, region=data.get("regionName") or None,
            country=data.get("country") or None,
        )
    except Exception:  # noqa: BLE001 - geolocation is best-effort, never fatal
        logger.warning("IP geolocation lookup failed for %s", ip, exc_info=False)
        return None
