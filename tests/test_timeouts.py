"""A router that stops answering must not freeze the polling."""

from __future__ import annotations

from collections.abc import Iterator
import socket
from unittest.mock import MagicMock

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import UpdateFailed
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry
import requests

from custom_components.synology_srm_plus import coordinator as module
from custom_components.synology_srm_plus.const import DOMAIN

from conftest import ENTRY_DATA

# Taken at import: the autouse fake router replaces it during each test.
REAL_FETCH = module.SrmCoordinator._fetch  # noqa: SLF001


@pytest.fixture
def silent_router(socket_enabled: None) -> Iterator[int]:
    """A port that accepts connections and never answers."""
    with socket.socket() as server:
        server.bind(("127.0.0.1", 0))
        server.listen(16)
        yield server.getsockname()[1]


def _coordinator(hass: HomeAssistant, **data: object) -> module.SrmCoordinator:
    entry = MockConfigEntry(domain=DOMAIN, data={**ENTRY_DATA, **data})
    entry.add_to_hass(hass)
    return module.SrmCoordinator(hass, entry)


async def test_silent_router_fails_the_update(
    hass: HomeAssistant, silent_router: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(module, "REQUEST_TIMEOUT", 0.2)
    coordinator = _coordinator(hass, host="127.0.0.1", port=silent_router, ssl=False)

    with pytest.raises(UpdateFailed, match="does not answer"):
        await hass.async_add_executor_job(REAL_FETCH, coordinator)
    # The API list was not read: it is asked again next time.
    assert not coordinator._apis_loaded  # noqa: SLF001


async def test_router_lost_during_an_update_is_given_up_quickly(
    hass: HomeAssistant,
) -> None:
    coordinator = _coordinator(hass)
    coordinator._apis_loaded = True  # noqa: SLF001
    calls: list[str] = []

    def answer(*args: object, **kwargs: object) -> dict:
        calls.append("call")
        if len(calls) > 1:
            raise requests.ReadTimeout("no answer")
        return {}

    coordinator.client = MagicMock()
    coordinator.client.core.get_system_utilization.side_effect = answer
    coordinator.client.core.get_ngfw_traffic.side_effect = answer
    coordinator.client.core.get_network_nsm_device.side_effect = answer
    coordinator.client.core.list_ddns_extip.side_effect = answer
    coordinator.client.core.list_ddns_record.side_effect = answer
    coordinator.client.mesh.get_system_info.side_effect = answer
    coordinator.client.http.call.side_effect = answer

    with pytest.raises(UpdateFailed, match="stopped answering"):
        await hass.async_add_executor_job(REAL_FETCH, coordinator)
    assert len(calls) <= 1 + 2 * module.PARALLEL_CALLS


def _response(body: dict) -> MagicMock:
    response = MagicMock(status_code=200, headers={})
    response.json.return_value = body
    return response


def test_unknown_session_logs_in_again(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[tuple[str, float]] = []

    def get(url: str, **kwargs: object) -> MagicMock:
        method = kwargs["params"]["method"]
        seen.append((method, kwargs["timeout"]))
        if method == "Login":
            return _response({"success": True, "data": {"sid": "new"}})
        if kwargs["cookies"]["id"] == "old":
            return _response({"success": False, "error": {"code": 119}})
        return _response({"success": True, "data": {"ok": True}})

    monkeypatch.setattr(module.requests, "get", get)
    client = module.build_client(ENTRY_DATA)
    client.http.sid = "old"

    assert client.http.call("entry.cgi", "SYNO.Some.Api", "get") == {"ok": True}
    assert [method for method, _ in seen] == ["get", "Login", "get"]
    assert {timeout for _, timeout in seen} == {module.REQUEST_TIMEOUT}
