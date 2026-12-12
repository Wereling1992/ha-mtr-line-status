<img src="custom_components/mtr_line_status/icon.png" width="128" alt="MTR Line Status icon">

# MTR Line Status for Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![CI](https://github.com/Wereling1992/ha-mtr-line-status/actions/workflows/ci.yml/badge.svg)](https://github.com/Wereling1992/ha-mtr-line-status/actions/workflows/ci.yml)
[![GitHub release](https://img.shields.io/github/release/Wereling1992/ha-mtr-line-status.svg)](https://github.com/Wereling1992/ha-mtr-line-status/releases)
[![License](https://img.shields.io/github/license/Wereling1992/ha-mtr-line-status.svg)](LICENSE)

Monitor the real-time status of Hong Kong MTR lines in Home Assistant.

## Features

- Supports all 10 major MTR lines
- One sensor per line, with an enum state (`green` / `yellow` / `red` / `grey` / `unknown`)
- Delay messages from the MTR feed as a `messages` attribute when published
- Provides English and Chinese line names
- Last Update diagnostic sensor
- UI-based setup (Config Flow)
- Configurable update interval (default: 60 seconds)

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

| Code | Line Name                 |
|------|---------------------------|
| TWL  | Tsuen Wan Line            |
| KTL  | Kwun Tong Line            |
| ISL  | Island Line               |
| SIL  | South Island Line         |
| TKL  | Tseung Kwan O Line        |
| TCL  | Tung Chung Line           |
| DRL  | Disneyland Resort Line    |
| AEL  | Airport Express           |
| EAL  | East Rail Line            |
| TML  | Tuen Ma Line              |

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
6. Go to **Settings → Devices & services → Add Integration** and search for **MTR Line Status**

### Manual Installation

1. Download the latest [Release](https://github.com/Wereling1992/ha-mtr-line-status/releases)
2. Copy the `custom_components/mtr_line_status` folder into your Home Assistant `config/custom_components/` directory
3. Restart Home Assistant
4. Add the integration from the UI

## Configuration

After installation, you can change the update interval via the integration's **Configure** option (default is 60 seconds). Saving the options reloads the integration, so the new interval applies immediately.

## Sensors

The integration creates a device named **MTR Line Status** with these entities:

- **Line sensors** (`sensor.mtr_line_status_<line_name>`, e.g. `sensor.mtr_line_status_tsuen_wan_line`)
  - State: one of `green`, `yellow`, `red`, `grey`, `unknown`
  - The state is an enum, so automations offer a dropdown instead of free text.
- **Diagnostic sensor** `sensor.mtr_line_status_last_update` — timestamp of the last successful data update

### Attributes (per line sensor)

| Attribute   | Description                                                |
|-------------|------------------------------------------------------------|
| `line_code` | Line code (e.g. `TKL`)                                     |
| `name_en`   | English name of the line                                   |
| `color`     | Official line color                                        |
| `messages`  | Delay details from MTR (only present when MTR publishes them) |

The `messages` attribute is a single string. If the feed contains several
messages they are joined with ` | `. It is omitted entirely when there is
nothing to report, so automations can test for its presence.

## Automation Examples

### Notify when one line turns red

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

### Notify with MTR's message whenever a line leaves green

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

To watch several lines, add more entities under the trigger's `entity_id` or
duplicate the automation with a different line sensor.

## Notes

- Update frequency depends on the source.
- It is recommended not to set the update interval lower than 30 seconds.
- If a sensor shows `unknown`, the data could not be retrieved temporarily.

## License

MIT