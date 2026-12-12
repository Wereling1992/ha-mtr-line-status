<img src="custom_components/mtr_line_status/icon.png" width="128" alt="MTR Line Status icon">

# MTR Line Status

Home Assistant 自定義整合，實時監察港鐵各綫嘅服務狀態。

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![CI](https://github.com/Wereling1992/ha-mtr-line-status/actions/workflows/ci.yml/badge.svg)](https://github.com/Wereling1992/ha-mtr-line-status/actions/workflows/ci.yml)
[![GitHub Release](https://img.shields.io/github/v/release/Wereling1992/ha-mtr-line-status)](https://github.com/Wereling1992/ha-mtr-line-status/releases)
[![License](https://img.shields.io/github/license/Wereling1992/ha-mtr-line-status.svg)](LICENSE)

- **數據源**：官方港鐵路綫狀態 feed（mtr.com.hk）
- **最低 Home Assistant 版本**：2024.3

English documentation: [README.md](README.md).

## 功能

- **10 條主要港鐵綫**：每條綫一個 sensor。
- **Enum 狀態**：每個路綫 sensor 都係 `green`、`yellow`、`red`、`grey` 或 `unknown`，自動化揀狀態嗰陣有下拉選單，唔使自己打字。
- **延誤訊息**：港鐵公佈延誤詳情時，會以 `messages` attribute 顯示。
- **狀態圖示**：sensor 圖示會跟狀態轉（延誤時係警告、受阻時係停止符號、非服務時間係暫停）。
- **Last Update sensor**：診斷 sensor 顯示最近一次成功讀取 feed 嘅時間。
- **UI 設定**：喺 Home Assistant UI 加入就得，唔使寫 YAML。
- **可調更新間隔**：30–600 秒（預設 60），隨時喺 UI 度改。

## 安裝

### HACS（推薦）

1. 開 **HACS** → **Integrations**
2. 撳右上面三點（⋮）→ **Custom repositories**
3. 加入以下 repo，類別揀 **Integration**：
   ```
   https://github.com/Wereling1992/ha-mtr-line-status
   ```
4. 搜尋 **MTR Line Status** 下載
5. 重啟 Home Assistant
6. 去 **設定 → 裝置與服務 → 新增整合** 搜尋 **MTR Line Status**

### 手動安裝

1. 下載最新 [Release](https://github.com/Wereling1992/ha-mtr-line-status/releases)
2. 將 `custom_components/mtr_line_status` 資料夾複製到 Home Assistant 嘅 `config/custom_components/` 目錄
3. 重啟 Home Assistant
4. 喺 UI 加入整合

## 設定

設定嗰陣可以揀更新間隔（允許範圍 30–600 秒，預設 60）。之後隨時可以去 **設定 → 裝置與服務 → MTR Line Status → 設定（Configure）** 度改。儲存後會重新載入項目，新間隔即時生效。

## 狀態意思

根據港鐵官方圖例：

| 狀態      | 意思                                                                     |
|-----------|--------------------------------------------------------------------------|
| `green`   | 正常服務                                                                  |
| `yellow`  | 服務延誤 — 行車及候車時間延長，或者服務逐漸恢復                             |
| `red`     | 服務受阻 — 請考慮改用其他交通工具                                          |
| `grey`    | 非服務時間                                                                |
| `unknown` | 讀唔到 feed，或者條綫唔喺 feed 入面                                        |

## 路綫一覽

| 代碼 | 路綫                     | 中文名       |
|------|--------------------------|--------------|
| TWL  | Tsuen Wan Line           | 荃灣綫       |
| KTL  | Kwun Tong Line           | 觀塘綫       |
| ISL  | Island Line              | 港島綫       |
| SIL  | South Island Line        | 南港島綫     |
| TKL  | Tseung Kwan O Line       | 將軍澳綫     |
| TCL  | Tung Chung Line          | 東涌綫       |
| DRL  | Disneyland Resort Line   | 迪士尼綫     |
| AEL  | Airport Express          | 機場快綫     |
| EAL  | East Rail Line           | 東鐵綫       |
| TML  | Tuen Ma Line             | 屯馬綫       |

## 感測器

整合會建立一個 device *MTR Line Status*（manufacturer: MTR Corporation），入面有呢啲 entity：

- **路綫 sensor**（`sensor.mtr_line_status_<line>`，例如 `sensor.mtr_line_status_tsuen_wan_line`）：狀態就係上面嘅路綫狀態。
- **診斷 sensor** `sensor.mtr_line_status_last_update` — 最近一次成功更新數據嘅時間。

### 屬性（每個路綫 sensor）

| 屬性        | 描述                                                            |
|-------------|------------------------------------------------------------------|
| `line_code` | 路綫代碼（例如 `TKL`）                                            |
| `name_en`   | 路綫英文名                                                       |
| `color`     | 官方路綫顏色                                                     |
| `messages`  | 港鐵嘅延誤詳情（港鐵有公佈先會出現）                               |

`messages` attribute 係一條字串。如果 feed 入面有多過一條訊息，會用 ` | ` 連住。冇嘢公佈嘅時候成個 attribute 會完全唔出現，所以自動化可以直接測試佢存在與否。

## 自動化範例

將軍澳綫變 `red` 時通知：

```yaml
automation:
  - alias: "港鐵：將軍澳綫服務受阻"
    trigger:
      - platform: state
        entity_id: sensor.mtr_line_status_tseung_kwan_o_line
        to: "red"
    action:
      - service: notify.notify
        data:
          title: "港鐵提示"
          message: >-
            將軍澳綫服務受阻。
            {{ state_attr('sensor.mtr_line_status_tseung_kwan_o_line', 'messages') or '' }}
```

任何一條綫離開 `green` 狀態就用港鐵嘅訊息通知（範例用荃灣綫 sensor）：

```yaml
automation:
  - alias: "港鐵：任何服務訊息"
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
          title: "港鐵：{{ state_attr('sensor.mtr_line_status_tsuen_wan_line', 'name_en') }}"
          message: "{{ state_attr('sensor.mtr_line_status_tsuen_wan_line', 'messages') }}"
```

想監察多過一條綫，喺 trigger 嘅 `entity_id` 加多幾個 entity，或者複製成個自動化轉用另一條綫嘅 sensor。

## 故障排除

- **Sensor 係 `unknown`**：暫時讀唔到港鐵 feed（例如網絡問題）。下次成功更新會自動恢復；`last_update` sensor 顯示最近一次讀到數據嘅時間。
- **Sensor 係 `grey`**：嗰條綫唔喺服務時間內，屬正常。
- **更新好似好慢**：更新頻率都視乎來源 feed。更新間隔強制喺 30 至 600 秒之間。

啟用整合 debug logging：

```yaml
logger:
  default: info
  logs:
    custom_components.mtr_line_status: debug
```

## 授權

MIT，見 [LICENSE](LICENSE)。
