"""Tests for the config flow and the options reload listener."""

from __future__ import annotations

from typing import Any

import pytest

from custom_components.mtr_line_status import _async_update_listener, async_setup_entry
from custom_components.mtr_line_status.config_flow import (
    MTRConfigFlow,
    MTROptionsFlowHandler,
)
from custom_components.mtr_line_status.const import DEFAULT_SCAN_INTERVAL


def _make_flow() -> MTRConfigFlow:
    flow = MTRConfigFlow()

    async def _set_unique_id(unique_id: str | None = None) -> None:
        flow._test_unique_id = unique_id

    flow.async_set_unique_id = _set_unique_id
    flow._abort_if_unique_id_configured = lambda **kwargs: None
    return flow


class FakeEntry:
    entry_id = "entry1"

    def __init__(self, options: dict[str, Any] | None = None) -> None:
        self.options = options or {}
        self.data: dict[str, Any] = {}
        self._listeners: list[Any] = []
        self._unload: list[Any] = []

    def add_update_listener(self, listener: Any) -> Any:
        self._listeners.append(listener)
        return lambda: self._listeners.remove(listener)

    def async_on_unload(self, callback: Any) -> None:
        self._unload.append(callback)


class FakeConfigEntries:
    def __init__(self) -> None:
        self.reloads: list[str] = []

    async def async_forward_entry_setups(self, entry: Any, platforms: Any) -> None:
        return None

    async def async_reload(self, entry_id: str) -> None:
        self.reloads.append(entry_id)

    def async_get_known_entry(self, entry_id: str) -> FakeEntry:
        return FakeEntry()


class FakeHass:
    def __init__(self) -> None:
        self.data: dict[str, Any] = {}
        self.config_entries = FakeConfigEntries()


@pytest.mark.asyncio
async def test_user_flow_creates_entry_with_default_interval() -> None:
    flow = _make_flow()

    form = await flow.async_step_user()
    schema = form["data_schema"]
    assert form["step_id"] == "user"
    assert schema({"scan_interval": 60}) == {"scan_interval": 60}

    result = await flow.async_step_user({"scan_interval": 120})
    assert result["type"] == "create_entry"
    assert result["title"] == "MTR Line Status"
    assert result["data"] == {}
    assert result["options"] == {"scan_interval": 120}
    assert flow._test_unique_id == "mtr_line_status"


@pytest.mark.asyncio
async def test_user_flow_rejects_out_of_range_interval() -> None:
    from voluptuous import Invalid

    flow = _make_flow()
    form = await flow.async_step_user()
    with pytest.raises(Invalid):
        form["data_schema"]({"scan_interval": 10})


def _make_options_flow(options: dict[str, Any]) -> MTROptionsFlowHandler:
    entry = FakeEntry(options)
    flow = MTROptionsFlowHandler(entry)
    flow.handler = "entry1"
    hass = FakeHass()
    hass.config_entries.async_get_known_entry = lambda _entry_id: entry
    flow.hass = hass
    return flow


@pytest.mark.asyncio
async def test_options_flow_is_plain_options_flow_and_saves_interval() -> None:
    from homeassistant import config_entries

    # OptionsFlowWithReload only exists on newer Home Assistant releases, so
    # guard the check to keep the oldest supported HA job green.
    with_reload = getattr(config_entries, "OptionsFlowWithReload", None)
    assert with_reload is None or not issubclass(MTROptionsFlowHandler, with_reload)
    assert issubclass(MTROptionsFlowHandler, config_entries.OptionsFlow)

    flow = _make_options_flow({"scan_interval": 120})
    form = await flow.async_step_init()
    assert form["step_id"] == "init"

    result = await flow.async_step_init({"scan_interval": 45})
    assert result["type"] == "create_entry"
    assert result["data"] == {"scan_interval": 45}


@pytest.mark.asyncio
async def test_setup_registers_listener_that_reloads_entry(monkeypatch) -> None:
    from custom_components.mtr_line_status import MTRDataUpdateCoordinator as real

    class FakeCoordinator:
        def __init__(self, hass: Any, scan_interval: int) -> None:
            self.scan_interval = scan_interval

        async def async_config_entry_first_refresh(self) -> None:
            return None

    monkeypatch.setattr(
        "custom_components.mtr_line_status.MTRDataUpdateCoordinator", FakeCoordinator
    )
    assert real is not None

    hass = FakeHass()
    entry = FakeEntry()
    entry.options = {"scan_interval": 90}

    assert await async_setup_entry(hass, entry) is True
    assert hass.data["mtr_line_status"]["entry1"].scan_interval == 90
    assert len(entry._listeners) == 1

    await _async_update_listener(hass, entry)
    assert hass.config_entries.reloads == ["entry1"]


@pytest.mark.asyncio
async def test_scan_interval_falls_back_to_default(monkeypatch) -> None:
    class FakeCoordinator:
        def __init__(self, hass: Any, scan_interval: int) -> None:
            self.scan_interval = scan_interval

        async def async_config_entry_first_refresh(self) -> None:
            return None

    monkeypatch.setattr(
        "custom_components.mtr_line_status.MTRDataUpdateCoordinator", FakeCoordinator
    )
    hass = FakeHass()
    entry = FakeEntry()
    entry.options = {}

    assert await async_setup_entry(hass, entry) is True
    assert (
        hass.data["mtr_line_status"]["entry1"].scan_interval
        == DEFAULT_SCAN_INTERVAL
    )