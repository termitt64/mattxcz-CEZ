"""Diagnostika config entry ČEZ (bez tajných a osobních údajů)."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import (
    CONF_ANLAGE,
    CONF_BROWSER_LOGIN_AT,
    CONF_EAN,
    CONF_PARTNER,
    CONF_PASSWORD,
    CONF_PORTAL_PARTNER,
    CONF_REFRESH_TOKEN,
    CONF_REFRESH_TOKEN_ISSUED_AT,
    CONF_USERNAME,
    DOMAIN,
)

TO_REDACT = {
    CONF_USERNAME,
    CONF_PASSWORD,
    CONF_REFRESH_TOKEN,
    CONF_EAN,
    CONF_PARTNER,
    CONF_PORTAL_PARTNER,
    CONF_ANLAGE,
    "uid",
}


def _iso(timestamp: float | None) -> str | None:
    if timestamp is None:
        return None
    return datetime.fromtimestamp(timestamp, tz=timezone.utc).isoformat()


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    coordinator = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    client = getattr(coordinator, "_client", None)
    data: dict[str, Any] = {
        "entry_data": async_redact_data(dict(entry.data), TO_REDACT),
        "auth": {
            "has_refresh_token": bool(entry.data.get(CONF_REFRESH_TOKEN)),
            "stored_refresh_token_issued_at": _iso(entry.data.get(CONF_REFRESH_TOKEN_ISSUED_AT)),
            "stored_browser_login_at": _iso(entry.data.get(CONF_BROWSER_LOGIN_AT)),
        },
    }
    if client is not None:
        data["auth"].update(
            {
                "client_refresh_token_issued_at": _iso(client.refresh_token_issued_at),
                "client_browser_login_at": _iso(client.browser_login_at),
                "refresh_token_rotations_since_start": client.refresh_token_rotations,
                "last_refresh_at": _iso(client.last_refresh_at),
            }
        )
    if coordinator is not None:
        data["coordinator"] = {
            "last_successful_update": coordinator.last_successful_update,
            "last_pnd_timestamp": coordinator.last_pnd_timestamp,
            "pnd_periods": coordinator.pnd_periods,
        }
    return data
