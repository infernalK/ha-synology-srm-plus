"""VPN Plus server: which protocols are on and who is connected."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorStateClass
from homeassistant.const import EntityCategory

from .coordinator import _SECRET_KEY
from .helpers import SrmSensorDescription, _dig, _num

# protocol -> (coordinator key, name shown to the user)
VPN_SERVICES: dict[str, tuple[str, str]] = {
    "sslvpn": ("vpn_sslvpn", "SSL VPN"),
    "openvpn": ("vpn_openvpn", "OpenVPN"),
    "l2tp": ("vpn_l2tp", "L2TP/IPsec"),
    "pptp": ("vpn_pptp", "PPTP"),
    "sstp": ("vpn_sstp", "SSTP"),
}


def vpn_services(data: dict[str, Any]) -> list[tuple[str, str, dict[str, Any]]]:
    """(protocol, label, answer) for each VPN server service the router answered."""
    out = []
    for proto, (key, label) in VPN_SERVICES.items():
        answer = data.get(key)
        if isinstance(answer, dict):
            out.append((proto, label, answer))
    return out


def vpn_service(d: dict[str, Any], proto: str) -> dict[str, Any]:
    """The answer of one VPN server service, or an empty dict."""
    answer = d.get(VPN_SERVICES[proto][0])
    return answer if isinstance(answer, dict) else {}


def vpn_sessions(d: dict[str, Any]) -> list[dict[str, Any]] | None:
    """The connected VPN Plus users, as flat rows without anything secret-looking.

    The fields of a session are not documented: keep every plain value whose key does
    not look like a password, key or token.
    """
    items = _dig(d.get("vpn_connections"), "cnt_list")
    if not isinstance(items, list):
        return None
    return [
        {
            k: v
            for k, v in item.items()
            if isinstance(v, (str, int, float, bool)) and not _SECRET_KEY.search(str(k))
        }
        for item in items
        if isinstance(item, dict)
    ]


def _vpn_count(d: dict[str, Any]) -> int | None:
    total = _num(_dig(d.get("vpn_connections"), "total"))
    if total is not None:
        return int(total)
    sessions = vpn_sessions(d)
    return None if sessions is None else len(sessions)


def _vpn_descriptions(data: dict[str, Any]) -> list[SrmSensorDescription]:
    out: list[SrmSensorDescription] = []
    if isinstance(data.get("vpn_connections"), dict):
        out.append(
            SrmSensorDescription(
                key="vpn_connections",
                translation_key="vpn_connections",
                state_class=SensorStateClass.MEASUREMENT,
                value_fn=_vpn_count,
                attrs_fn=lambda d: {"sessions": vpn_sessions(d)},
            )
        )
    # client_num is the configured limit of simultaneous connections, not who is connected
    # (that is the vpn_connections sensor). The key keeps its old name: it is the unique id.
    for proto, label, _ in vpn_services(data):
        out.append(
            SrmSensorDescription(
                key=f"vpn_clients_{proto}",
                translation_key="vpn_clients",
                placeholders={"protocol": label},
                state_class=SensorStateClass.MEASUREMENT,
                entity_category=EntityCategory.DIAGNOSTIC,
                value_fn=lambda d, p=proto: _num(vpn_service(d, p).get("client_num")),
            )
        )
    return out
