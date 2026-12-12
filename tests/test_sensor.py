"""Tests for the MTR line status sensors."""

from __future__ import annotations

import pytest
from homeassistant.components.sensor import SensorDeviceClass

from custom_components.mtr_line_status.const import STATUS_OPTIONS
from custom_components.mtr_line_status.sensor import MTRLastUpdateSensor, MTRLineSensor


class FakeEntry:
    entry_id = "entry1"


class FakeCoordinator:
    def __init__(self, data: dict) -> None:
        self.data = data


def _sensor(status: str, messages: str | None = None) -> MTRLineSensor:
    line = {
        "status": status,
        "color": "#FF0000",
        "name_en": "Tsuen Wan Line",
    }
    if messages is not None:
        line["messages"] = messages
    coordinator = FakeCoordinator(
        {"last_update": "2026-12-12 09:00:00", "lines": {"TWL": line}}
    )
    return MTRLineSensor(coordinator, FakeEntry(), "TWL", "Tsuen Wan Line", "#00FF00")


def test_status_sensor_is_an_enum_with_all_options() -> None:
    sensor = _sensor("green")

    assert sensor.device_class is SensorDeviceClass.ENUM
    assert sensor.options == STATUS_OPTIONS
    assert STATUS_OPTIONS == ["green", "yellow", "red", "grey", "unknown"]
    assert sensor.native_value == "green"


def test_attributes_keep_existing_keys() -> None:
    attributes = _sensor("yellow").extra_state_attributes

    assert attributes["line_code"] == "TWL"
    assert attributes["name_en"] == "Tsuen Wan Line"
    assert attributes["color"] == "#FF0000"


def test_messages_attribute_only_when_present() -> None:
    assert "messages" not in _sensor("green").extra_state_attributes
    assert (
        _sensor("red", "Signal failure").extra_state_attributes["messages"]
        == "Signal failure"
    )


@pytest.mark.parametrize(
    ("status", "icon"),
    [
        ("green", "mdi:subway-variant"),
        ("yellow", "mdi:alert"),
        ("red", "mdi:close-octagon"),
        ("grey", "mdi:pause-circle"),
        ("unknown", "mdi:subway"),
    ],
)
def test_icon_mapping(status: str, icon: str) -> None:
    assert _sensor(status).icon == icon


def test_missing_line_data_reports_unknown() -> None:
    coordinator = FakeCoordinator({"lines": {}})
    sensor = MTRLineSensor(
        coordinator, FakeEntry(), "TWL", "Tsuen Wan Line", "#FF0000"
    )

    assert sensor.native_value == "unknown"
    assert sensor.extra_state_attributes["color"] == "#FF0000"


def test_last_update_sensor_is_unchanged() -> None:
    coordinator = FakeCoordinator(
        {"last_update": "2026-12-12 09:00:00", "lines": {}}
    )
    sensor = MTRLastUpdateSensor(coordinator, FakeEntry())

    assert sensor.native_value == "2026-12-12 09:00:00"
    assert sensor.unique_id == "entry1_last_update"
    assert sensor.entity_category is not None