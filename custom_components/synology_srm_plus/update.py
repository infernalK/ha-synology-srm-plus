"""Update entity: is a newer SRM available? Read only, nothing is downloaded or installed."""

from __future__ import annotations

from homeassistant.components.update import UpdateDeviceClass, UpdateEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import SrmConfigEntry
from .const import DOMAIN
from .coordinator import SrmCoordinator
from .helpers import _node

# Shown when SRM says an update exists without naming its version.
UNNAMED_VERSION = "newer version"


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SrmConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the update entity if the router can be asked."""
    coordinator = entry.runtime_data
    # Created even if the first check failed: it then stays unknown until one works.
    offered = "SYNO.Mesh.Upgrade.Patch" in (coordinator.available_apis or ())
    if offered or isinstance(coordinator.data.get("firmware_check"), dict):
        async_add_entities([SrmFirmwareUpdate(coordinator)])


class SrmFirmwareUpdate(CoordinatorEntity[SrmCoordinator], UpdateEntity):
    """The router's firmware. No install feature: updating stays in SRM."""

    _attr_has_entity_name = True
    _attr_translation_key = "firmware_update"
    _attr_device_class = UpdateDeviceClass.FIRMWARE

    def __init__(self, coordinator: SrmCoordinator) -> None:
        """Initialize."""
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.entry_id}_firmware_update"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.entry_id)})

    @property
    def installed_version(self) -> str | None:
        """Return the firmware of the main router."""
        return _node(self.coordinator.data, "system_info", 0).get("firmware_ver")

    @property
    def latest_version(self) -> str | None:
        """Return the installed version, or the one SRM offers."""
        check = self.coordinator.data.get("firmware_check")
        if not isinstance(check, dict) or "available" not in check:
            return None
        if not check["available"]:
            return self.installed_version
        version = check.get("version")
        return version if isinstance(version, str) and version else UNNAMED_VERSION

    def version_is_newer(self, latest_version: str, installed_version: str) -> bool:
        """Trust SRM: its version strings ("SRM 1.3.2-9366 Update 3") do not sort."""
        return latest_version != installed_version
