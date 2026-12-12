<img src="custom_components/mtr_line_status/icon.png" width="128" alt="MTR Line Status icon">

# MTR Line Status

Monitor the real-time status of Hong Kong MTR lines in Home Assistant.

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![CI](https://github.com/Wereling1992/ha-mtr-line-status/actions/workflows/ci.yml/badge.svg)](https://github.com/Wereling1992/ha-mtr-line-status/actions/workflows/ci.yml)
[![GitHub Release](https://img.shields.io/github/v/release/Wereling1992/ha-mtr-line-status)](https://github.com/Wereling1992/ha-mtr-line-status/releases)
[![License](https://img.shields.io/github/license/Wereling1992/ha-mtr-line-status.svg)](LICENSE)

- **Data source:** official MTR line status feed (mtr.com.hk)
- **Minimum Home Assistant version:** 2024.3

Documentation is also available in [繁體中文](README.zh-HK.md).

## Features

- **All 10 major MTR lines**: one sensor per line.
- **Enum states**: every line sensor is one of `green`, `yellow`, `red`, `grey`, or `unknown`, so automations offer a dropdown instead of free text.
- **Delay messages**: delay details from the MTR feed appear as a `messages` attribute when MTR publishes them.
- **Status icons**: the sensor icon changes with the state (alert while delayed, stop sign while disrupted, pause outside service hours).
- **Last Update sensor**: a diagnostic sensor shows when the feed was last read successfully.
- **UI-based setup**: add it from the Home Assistant UI, no YAML needed.
- **Configurable update interval**: 30–600 seconds (default 60), changeable in the UI at any time.

## Installation

### HACS (Recommended)

1. Open **HACS** → **Integrations**
2. Click the three dots (⋮) → **Custom repositories**
3. Add the following repository and select category **Integration**:
   ```
   https://github.com/Wereling1992/ha-mtr-line-status
   ```
4. Search for **MTR Line Status** and download it
5. Restart Home Assistant
6. Go to **Settings → Devices & Services → Add Integration** and search for **MTR Line Status**

### Manual Installation

1. Download the latest [Release](https://github.com/Wereling1992/ha-mtr-line-status/releases)
2. Copy the `custom_components/mtr_line_status` folder into your Home Assistant `config/custom_components/` directory
3. Restart Home Assistant
4. Add the integration from the UI

## Configuration

During setup you can set the update interval (allowed range 30–600 seconds, default 60). You can change it at any time under **Settings → Devices & Services → MTR Line Status → Configure**. Saving the options reloads the entry, so the new interval applies immediately.

## Status Meanings

Based on the official MTR legend:

| Status    | Meaning                                                                 |
|-----------|-------------------------------------------------------------------------|
| `green`   | Normal Service                                                          |
| `yellow`  | Service Delay – Additional waiting and travelling time, or service gradually resuming |
| `red`     | Service Disruption – consider using other transport                     |
| `grey`    | Non-service hours                                                       |
| `unknown` | The feed could not be read or the line was missing from it              |

## Supported Lines

| Code | Line Name                | Chinese Name |
|------|--------------------------|--------------|
| TWL  | Tsuen Wan Line           | 荃灣綫        |
| KTL  | Kwun Tong Line           | 觀塘綫        |
| ISL  | Island Line              | 港島綫        |
| SIL  | South Island Line        | 南港島綫      |
| TKL  | Tseung Kwan O Line       | 將軍澳綫      |
| TCL  | Tung Chung Line          | 東涌綫        |
| DRL  | Disneyland Resort Line   | 迪士尼綫      |
| AEL  | Airport Express          | 機場快綫      |
| EAL  | East Rail Line           | 東鐵綫        |
| TML  | Tuen Ma Line             | 屯馬綫        |

## Sensors

The integration creates one device, *MTR Line Status* (manufacturer: MTR Corporation), with these entities:

- **Line sensors** (`sensor.mtr_line_status_<line>`, e.g. `sensor.mtr_line_status_tsuen_wan_line`): the state is the line status shown above.
- **Diagnostic sensor** `sensor.mtr_line_status_last_update` — timestamp of the last successful data update.

### Attributes (per line sensor)

| Attribute   | Description                                                   |
|-------------|----------------------------------------------------------------|
| `line_code` | Line code (e.g. `TKL`)                                         |
| `name_en`   | English name of the line                                       |
| `color`     | Official line color                                            |
| `messages`  | Delay details from MTR (only present when MTR publishes them)  |

The `messages` attribute is a single string. If the feed contains several messages they are joined with ` | `. It is omitted entirely when there is nothing to report, so automations can test for its presence.

## Automation Examples

Notify when the Tseung Kwan O Line turns red:

```yaml
automation:
  - alias: "MTR: Tseung Kwan O Line disruption"
    trigger:
      - platform: state
        entity_id: sensor.mtr_line_status_tseung_kwan_o_line
        to: "red"
    action:
      - service: notify.notify
        data:
          title: "MTR Alert"
          message: >-
            Tseung Kwan O Line is disrupted.
            {{ state_attr('sensor.mtr_line_status_tseung_kwan_o_line', 'messages') or '' }}
```

Notify with MTR's message whenever a line leaves green (example uses the Tsuen Wan Line sensor):

```yaml
automation:
  - alias: "MTR: any service message"
    trigger:
      - platform: state
        entity_id: sensor.mtr_line_status_tsuen_wan_line
        not_to: "green"
    condition:
      - condition: template
        value_template: >-
          {{ state_attr('sensor.mtr_line_status_tsuen_wan_line', 'messages') is not none }}
    action:
      - service: notify.notify
        data:
          title: "MTR: {{ state_attr('sensor.mtr_line_status_tsuen_wan_line', 'name_en') }}"
          message: "{{ state_attr('sensor.mtr_line_status_tsuen_wan_line', 'messages') }}"
```

To watch several lines, add more entities under the trigger's `entity_id` or duplicate the automation with a different line sensor.

## Troubleshooting

- **Sensor is `unknown`**: the MTR feed could not be read temporarily (for example a network issue). It recovers on the next successful update; the `last_update` sensor shows when data was last refreshed.
- **Sensor is `grey`**: the line is outside service hours. This is normal.
- **Updates seem slow**: the update frequency also depends on the source feed. The interval is enforced between 30 and 600 seconds.

Enable debug logging for the integration:

```yaml
logger:
  default: info
  logs:
    custom_components.mtr_line_status: debug
```

## License

MIT. See [LICENSE](LICENSE).
