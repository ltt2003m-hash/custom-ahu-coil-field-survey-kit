# Custom AHU & Steam Dryer Coil Field Survey Kit (`MOQ 1` · No-Drawing `A×B×C×D + H/I/J/K`)

> Maintained by **MAZELU Heat Exchange** (Wuxi Hudai Workshop, China · Open Supply Hub `CN2026350XWG1S6`)  
> Live Browser Survey Validator: [https://ltt2003m-hash.github.io/custom-ahu-coil-field-survey-kit/](https://ltt2003m-hash.github.io/custom-ahu-coil-field-survey-kit/) · Open Thermal Hub: [https://ltt2003m-hash.github.io/](https://ltt2003m-hash.github.io/) · MCP Server: [thermal-engineering-mcp](https://ltt2003m-hash.github.io/thermal-engineering-mcp/) · Official Site: [https://www.wxjnhr.com/en/](https://www.wxjnhr.com/en/)  
> Direct Engineering Desk: `sales@wxjnhr.com` · Tel / WhatsApp: `+86 187 9561 3962`

Zero-dependency Python validator, CLI (`ahu-survey`), and interactive browser survey tool for custom **`MOQ 1`** replacement AHU cooling coils and steam dryer coils when OEM blueprints are missing.

## Supported Field Survey Standards
- **Geometry Datum**: Entering-air face bottom-left origin **`O(0,0)`**, `A×B` (finned core), `C×D` (outer casing), and `H/I/J/K` supply & return header offsets.
- **Standard Tube ODs**: `9.52 mm (3/8")`, `12.7 mm (1/2")`, `15.88 mm (5/8")`.
- **Fin Density**: `6–14 FPI` (`6–8 FPI` anti-lint spacing for laundry/textile steam dryers; `10–14 FPI` for clean AHU chilled-water coils).
- **Handing & Split-Coil Check**: `LH` vs `RH` header orientation and doorway clearance check for multi-section split coils.
- **Non-OEM Notice**: All legacy casing replacement tables are **Independent Aftermarket / Non-OEM Field-Survey Dimensional References** only.

## Frozen Workshop Download Assets
- [All Workshop CAD, Excel & PDF Downloads Hub](https://ltt2003m-hash.github.io/downloads/index.html)
- [Printable A4 5-Step Coil Field Survey Form (PDF)](https://ltt2003m-hash.github.io/downloads/pdf/mazelu-ahu-no-drawing-5step-survey-form-a4.pdf)
- [Excel Engineering Sizing & Survey Suite (EN `.xlsx`)](https://ltt2003m-hash.github.io/downloads/xlsx/mazelu-hx-engineering-suite-en.xlsx)

## Quick Start

```bash
pip install -e .
ahu-survey --a 1500 --b 900 --c 1580 --d 980 --od 15.88 --fpi 8 --handing LH --material 316L
```

## Factory & Equipment Links
- **Export Entity**: `Wuxi Mazelu Heat Exchange Technology Co., Ltd.` (`91320211MAE9BLQ11B`)
- **Domestic Entity**: `Kunshan Mazelu Machinery Technology Co., Ltd.` (`91320583MA1MKWGX7C`, `苏ICP备17044078号-1`)
- **Workshop**: No. 18 Dingxiang East Road, Hudai Town, Binhu District, Wuxi, Jiangsu, China ([Factory Video](https://www.wxjnhr.com/en/factory.html) · [Trust Ledger](https://www.wxjnhr.com/en/trust.html))
- **Equipment**: [SAC AHU Coils](https://www.wxjnhr.com/en/equipment/sac.html) · [SRH Steam Dryer Coils](https://www.wxjnhr.com/en/equipment/srh.html) · [ACC Air Coolers](https://www.wxjnhr.com/en/equipment/acc.html)

---

## 中文工程说明 · 玛泽路换热（表冷器 / 蒸汽盘管 / 工业空冷器 `finned tube heat exchanger` 测绘）

针对**表冷器**（`AHU replacement coil`）、**烘干机蒸汽盘管**（`6–8 FPI` 防绒毛堵塞、`15.88 mm` 加厚基管）与**工业空冷器**单换管束的现场无图替换：迎风面左下角定原点 `O(0,0)`，依次量取 `A×B×C×D`、总厚 `E`、排数与 `H/I/J/K` 接管中心，并在二维确认图上双签 `LH/RH` 流向防镜像装反；接口法兰同步兼容 `GOST 33259-2015`（`DN100 OD=215.0 mm`）、`EN 1092-1`（`OD=220.0 mm`）、`HG/T 20592`、`ANSI B16.5` 与 `JIS B2220`（另支援 `09CrCuSb` ND 钢 `GB/T 41999` / `GB 150.2-2011` 常压烟气预热芯体）。
- 中文主站（昆山玛泽路机械科技有限公司）：[https://www.wxjnhr.com/](https://www.wxjnhr.com/) · 邮箱：`sales@wxjnhr.com` · 电话：`+86 187 9561 3962`
