"""Sensor platform for MTR Line Status."""

from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, LINES, STATUS_OPTIONS
from .coordinator import MTRDataUpdateCoordinator

GITHUB_URL = "https://github.com/Wereling1992/ha-mtr-line-status"


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up MTR Line Status sensors based on a config entry."""
    coordinator: MTRDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]

    entities: list[SensorEntity] = [
        MTRLineSensor(coordinator, entry, code, name_en, color)
        for code, (name_en, _name_zh, color) in LINES.items()
    ]

    entities.append(MTRLastUpdateSensor(coordinator, entry))
    async_add_entities(entities)


def _device_info(entry: ConfigEntry) -> DeviceInfo:
    """Return the device info for the MTR integration."""
    return DeviceInfo(
        identifiers={(DOMAIN, entry.entry_id)},
        name="MTR Line Status",
        manufacturer="MTR Corporation",
        model="Line Status Feed",
        configuration_url=GITHUB_URL,
    )


class MTRLineSensor(CoordinatorEntity[MTRDataUpdateCoordinator], SensorEntity):
    """Representation of a single MTR line status sensor."""

    _attr_has_entity_name = True
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = STATUS_OPTIONS

    def __init__(
        self,
        coordinator: MTRDataUpdateCoordinator,
        entry: ConfigEntry,
        code: str,
        name_en: str,
        color: str,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._code = code
        self._attr_unique_id = f"{entry.entry_id}_line_{code.lower()}"
        self._attr_name = name_en
        self._attr_icon = "mdi:subway"
        self._default_color = color
        self._attr_device_info = _device_info(entry)

    @property
    def native_value(self) -> str | None:
        """Return the status of the line."""
        line_data = self.coordinator.data.get("lines", {}).get(self._code)
        if line_data:
            return line_data.get("status", "unknown")
        return "unknown"

    @property
    def extra_state_attributes(self) -> dict:
        """Return extra attributes."""
        line_data = self.coordinator.data.get("lines", {}).get(self._code, {})
        attributes = {
            "line_code": self._code,
            "name_en": line_data.get("name_en"),
            "color": line_data.get("color", self._default_color),
        }
        # Only surface the key when MTR actually published a message.
        if messages := line_data.get("messages"):
            attributes["messages"] = messages
        return attributes

    @property
    def icon(self) -> str:
        """Return icon based on status."""
        status = self.native_value
        if status == "green":
            return "mdi:subway-variant"
        if status == "yellow":
            return "mdi:alert"
        if status == "red":
            return "mdi:close-octagon"
        if status == "grey":
            # Non-service hours: paused, not a problem.
            return "mdi:pause-circle"
        return "mdi:subway"


class MTRLastUpdateSensor(CoordinatorEntity[MTRDataUpdateCoordinator], SensorEntity):
    """Sensor for the lastBuildDate from MTR feed."""

    _attr_has_entity_name = True
    _attr_name = "Last Update"
    _attr_icon = "mdi:clock-outline"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(
        self,
        coordinator: MTRDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_last_update"
        self._attr_device_info = _device_info(entry)

    @property
    def native_value(self) -> str | None:
        """Return the last update timestamp from the feed."""
        return self.coordinator.data.get("last_update")
