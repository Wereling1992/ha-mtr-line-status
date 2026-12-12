"""Tests for the MTR status XML parser."""

from __future__ import annotations

from custom_components.mtr_line_status.const import LINES
from custom_components.mtr_line_status.coordinator import MTRDataUpdateCoordinator


def _coordinator() -> MTRDataUpdateCoordinator:
    """Build a coordinator without touching Home Assistant."""
    return object.__new__(MTRDataUpdateCoordinator)


XML_HEAD = """<?xml version="1.0" encoding="UTF-8"?>
<root>
  <lastBuildDate>2026-12-12 09:00:00</lastBuildDate>
"""


def _xml(lines: str) -> str:
    return XML_HEAD + lines + "</root>"


GREEN = """
  <line>
    <line_code>TWL</line_code>
    <line_name>Tsuen Wan Line</line_name>
    <line_name_tc>荃灣綫</line_name_tc>
    <line_color>#FF0000</line_color>
    <status>GREEN</status>
    <messages/>
  </line>
"""


def test_parses_all_lines_and_missing_ones_fall_back_to_unknown() -> None:
    data = _coordinator()._parse_status(_xml(GREEN))

    assert data["last_update"] == "2026-12-12 09:00:00"
    assert data["lines"]["TWL"] == {
        "status": "green",
        "color": "#FF0000",
        "name_en": "Tsuen Wan Line",
        "name_zh": "荃灣綫",
    }
    assert set(data["lines"]) == set(LINES)
    assert data["lines"]["TML"]["status"] == "unknown"
    assert data["lines"]["TML"]["name_en"] == "Tuen Ma Line"


def test_parse_error_returns_unknown_for_every_line() -> None:
    data = _coordinator()._parse_status("<not xml")

    assert data["last_update"] is None
    assert set(data["lines"]) == set(LINES)
    assert {line["status"] for line in data["lines"].values()} == {"unknown"}
    assert all("messages" not in line for line in data["lines"].values())


def test_missing_optional_fields_use_const_defaults() -> None:
    data = _coordinator()._parse_status(
        _xml(
            """
  <line>
    <line_code>ISL</line_code>
    <status>RED</status>
  </line>
"""
        )
    )

    assert data["lines"]["ISL"]["status"] == "red"
    assert data["lines"]["ISL"]["color"] == LINES["ISL"][2]
    assert data["lines"]["ISL"]["name_en"] == LINES["ISL"][0]
    assert data["lines"]["ISL"]["name_zh"] == LINES["ISL"][1]


def test_unknown_line_codes_are_ignored() -> None:
    data = _coordinator()._parse_status(
        _xml(
            """
  <line>
    <line_code>XYZ</line_code>
    <status>GREEN</status>
  </line>
"""
        )
    )

    assert "XYZ" not in data["lines"]


def test_empty_messages_element_adds_no_attribute() -> None:
    data = _coordinator()._parse_status(_xml(GREEN))

    assert "messages" not in data["lines"]["TWL"]


def test_message_as_direct_text_is_stripped() -> None:
    data = _coordinator()._parse_status(
        _xml(
            """
  <line>
    <line_code>TWL</line_code>
    <status>RED</status>
    <messages>  Signal failure at Central  </messages>
  </line>
"""
        )
    )

    assert data["lines"]["TWL"]["messages"] == "Signal failure at Central"


def test_message_children_are_joined_with_pipe() -> None:
    data = _coordinator()._parse_status(
        _xml(
            """
  <line>
    <line_code>TWL</line_code>
    <status>YELLOW</status>
    <messages>
      <message>Additional travelling time of 10 minutes</message>
      <message>Service gradually resuming</message>
    </messages>
  </line>
"""
        )
    )

    assert (
        data["lines"]["TWL"]["messages"]
        == "Additional travelling time of 10 minutes | Service gradually resuming"
    )


def test_message_with_nested_child_text_is_flattened() -> None:
    data = _coordinator()._parse_status(
        _xml(
            """
  <line>
    <line_code>TKL</line_code>
    <status>RED</status>
    <messages><message><text>Platform closed</text></message></messages>
  </line>
"""
        )
    )

    assert data["lines"]["TKL"]["messages"] == "Platform closed"


def test_mixed_text_and_children_keep_both() -> None:
    data = _coordinator()._parse_status(
        _xml(
            """
  <line>
    <line_code>KTL</line_code>
    <status>YELLOW</status>
    <messages>
      Notice:
      <message>Minor delay</message>
    </messages>
  </line>
"""
        )
    )

    assert data["lines"]["KTL"]["messages"] == "Notice: | Minor delay"


def test_whitespace_only_message_is_treated_as_empty() -> None:
    data = _coordinator()._parse_status(
        _xml(
            """
  <line>
    <line_code>TWL</line_code>
    <status>GREEN</status>
    <messages>   </messages>
  </line>
"""
        )
    )

    assert "messages" not in data["lines"]["TWL"]


def test_parser_without_messages_element() -> None:
    data = _coordinator()._parse_status(
        _xml(
            """
  <line>
    <line_code>TWL</line_code>
    <status>GREEN</status>
  </line>
"""
        )
    )

    assert "messages" not in data["lines"]["TWL"]
