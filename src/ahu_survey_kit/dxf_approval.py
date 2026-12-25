"""Zero-dependency 1:1 mm AutoCAD R12 (AC1009) 2D Coil Approval & Tubesheet Drilling Blueprint Generator."""

from __future__ import annotations

import math


def generate_coil_approval_dxf_r12(
    *,
    a_finned_length_mm: float,
    b_finned_height_mm: float,
    c_casing_length_mm: float,
    d_casing_height_mm: float,
    casing_depth_mm: float,
    rows: int,
    tube_od_mm: float,
    fpi: float,
    handing: str,
    h_supply_x_mm: float,
    i_supply_y_mm: float,
    j_return_x_mm: float,
    k_return_y_mm: float,
    nozzle_dn_mm: float = 50.0,
    material: str = "316L",
) -> str:
    """
    生成 100% 符合 AutoCAD R12 (AC1009) 严格语法规范的 1:1 毫米比例《非标盘管三视图+管板排孔确认图 (.dxf)》。
    零外部依赖、纯 ASCII、含完整 TABLES / 空 BLOCKS / $MEASUREMENT=1，可直接导入 AutoCAD / 中望 / SolidWorks / FreeCAD。
    """
    for name, val in (
        ("a_finned_length_mm", a_finned_length_mm),
        ("b_finned_height_mm", b_finned_height_mm),
        ("c_casing_length_mm", c_casing_length_mm),
        ("d_casing_height_mm", d_casing_height_mm),
        ("casing_depth_mm", casing_depth_mm),
        ("tube_od_mm", tube_od_mm),
        ("fpi", fpi),
        ("h_supply_x_mm", h_supply_x_mm),
        ("i_supply_y_mm", i_supply_y_mm),
        ("j_return_x_mm", j_return_x_mm),
        ("k_return_y_mm", k_return_y_mm),
        ("nozzle_dn_mm", nozzle_dn_mm),
    ):
        if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(float(val)):
            raise ValueError(f"{name} must be a finite number.")

    if isinstance(rows, bool) or not isinstance(rows, int) or rows < 1:
        raise ValueError("rows must be an integer >= 1.")
    if a_finned_length_mm <= 0 or b_finned_height_mm <= 0 or c_casing_length_mm < a_finned_length_mm or d_casing_height_mm < b_finned_height_mm:
        raise ValueError("Invalid A/B/C/D coil dimensions.")
    if casing_depth_mm <= 0 or tube_od_mm <= 0 or fpi <= 0 or nozzle_dn_mm <= 0:
        raise ValueError("Depth, tube_od_mm, fpi, and nozzle_dn_mm must be > 0.")
    if h_supply_x_mm < 0 or i_supply_y_mm < 0 or j_return_x_mm < 0 or k_return_y_mm < 0:
        raise ValueError("Header nozzle coordinates H, I, J, K must be >= 0.")
    if not isinstance(handing, str):
        raise ValueError("Handing must be 'LH' or 'RH'.")

    hand = handing.strip().upper()
    if hand not in ("LH", "RH"):
        raise ValueError(f"Handing must be 'LH' or 'RH', got {handing!r}.")

    pt_y = max(tube_od_mm * 2.1, 31.75 if tube_od_mm <= 13.0 else 38.1)
    hole_r = tube_od_mm / 2.0 + 0.15
    hole_d = tube_od_mm + 0.30
    if b_finned_height_mm < hole_d:
        raise ValueError(
            f"Finned height B ({b_finned_height_mm} mm) must be >= tubesheet hole diameter "
            f"({hole_d:.2f} mm = tube_od + 0.30 mm)."
        )
    tpr = max(1, int(math.floor((b_finned_height_mm + 1e-6) / pt_y)))
    pl_x = (casing_depth_mm - 60.0) / max(1, rows - 1) if rows > 1 else 0.0
    pl_x = max(tube_od_mm * 1.5, min(pl_x, pt_y * 1.15)) if rows > 1 else 0.0
    if hole_d > casing_depth_mm or (rows - 1) * pl_x + hole_d > casing_depth_mm:
        req_depth = max(hole_d, (rows - 1) * pl_x + hole_d)
        raise ValueError(
            f"Casing depth ({casing_depth_mm} mm) is too shallow for {rows} rows of {tube_od_mm} mm tubes "
            f"(with +0.30 mm hole clearance requires >= {req_depth:.2f} mm)."
        )
    side_x0 = c_casing_length_mm + 220.0
    ext_max_x = side_x0 + casing_depth_mm + 160.0
    ext_max_y = d_casing_height_mm + 120.0

    layers = [
        ("0", 7, "CONTINUOUS"),
        ("CASING", 7, "CONTINUOUS"),
        ("FINNED_WINDOW", 5, "CONTINUOUS"),
        ("NOZZLES", 3, "CONTINUOUS"),
        ("TUBESHEET_HOLES", 1, "CONTINUOUS"),
        ("CENTER", 2, "DASHDOT"),
        ("TEXT", 7, "CONTINUOUS"),
    ]
    out: list[str] = [
        "0", "SECTION", "2", "HEADER",
        "9", "$ACADVER", "1", "AC1009",
        "9", "$MEASUREMENT", "70", "1",
        "9", "$LUNITS", "70", "2",
        "9", "$EXTMIN", "10", "-140.000", "20", "-140.000", "30", "0.0",
        "9", "$EXTMAX", "10", f"{ext_max_x:.3f}", "20", f"{ext_max_y:.3f}", "30", "0.0",
        "0", "ENDSEC",
        "0", "SECTION", "2", "TABLES",
        "0", "TABLE", "2", "LTYPE", "70", "2",
        "0", "LTYPE", "2", "CONTINUOUS", "70", "0", "3", "Solid line", "72", "65", "73", "0", "40", "0.0",
        "0", "LTYPE", "2", "DASHDOT", "70", "0", "3", "Center line", "72", "65", "73", "4", "40", "18.0",
        "49", "10.0", "49", "-3.0", "49", "2.0", "49", "-3.0",
        "0", "ENDTAB",
        "0", "TABLE", "2", "LAYER", "70", str(len(layers)),
    ]
    for lname, lcol, ltype in layers:
        out.extend(["0", "LAYER", "2", lname, "70", "0", "62", str(lcol), "6", ltype])
    out.extend(["0", "ENDTAB", "0", "ENDSEC"])
    out.extend(["0", "SECTION", "2", "BLOCKS", "0", "ENDSEC"])
    out.extend(["0", "SECTION", "2", "ENTITIES"])

    def _ln(lay: str, x1: float, y1: float, x2: float, y2: float) -> None:
        out.extend(["0", "LINE", "8", lay, "10", f"{x1:.3f}", "20", f"{y1:.3f}", "30", "0.0", "11", f"{x2:.3f}", "21", f"{y2:.3f}", "31", "0.0"])

    def _rect(lay: str, x0: float, y0: float, w: float, h: float) -> None:
        _ln(lay, x0, y0, x0 + w, y0)
        _ln(lay, x0 + w, y0, x0 + w, y0 + h)
        _ln(lay, x0 + w, y0 + h, x0, y0 + h)
        _ln(lay, x0, y0 + h, x0, y0)

    def _circ(lay: str, cx: float, cy: float, r: float) -> None:
        out.extend(["0", "CIRCLE", "8", lay, "10", f"{cx:.3f}", "20", f"{cy:.3f}", "30", "0.0", "40", f"{r:.3f}"])

    def _txt(lay: str, x: float, y: float, h: float, s: str) -> None:
        clean = s.encode("ascii", errors="replace").decode("ascii")
        out.extend(["0", "TEXT", "8", lay, "10", f"{x:.3f}", "20", f"{y:.3f}", "30", "0.0", "40", f"{h:.2f}", "1", clean])

    # 1. 迎风面主视图: 外框 C x D (原点 O(0,0) 在左下角) + 有效翅片窗 A x B
    _rect("CASING", 0.0, 0.0, c_casing_length_mm, d_casing_height_mm)
    fx0 = (c_casing_length_mm - a_finned_length_mm) / 2.0
    fy0 = (d_casing_height_mm - b_finned_height_mm) / 2.0
    _rect("FINNED_WINDOW", fx0, fy0, a_finned_length_mm, b_finned_height_mm)
    _circ("CENTER", 0.0, 0.0, 12.0)
    _txt("TEXT", -15.0, -28.0, 14.0, "DATUM O(0,0) FACING AIRFLOW")

    # 进出接管坐标（按 LH 左侧或 RH 右侧自动镜像至原点基准）
    noz_r = max(12.0, nozzle_dn_mm / 2.0)
    sx = h_supply_x_mm if hand == "LH" else (c_casing_length_mm - h_supply_x_mm)
    rx = j_return_x_mm if hand == "LH" else (c_casing_length_mm - j_return_x_mm)
    _circ("NOZZLES", sx, i_supply_y_mm, noz_r)
    _circ("NOZZLES", rx, k_return_y_mm, noz_r)
    _ln("CENTER", sx - noz_r * 1.3, i_supply_y_mm, sx + noz_r * 1.3, i_supply_y_mm)
    _ln("CENTER", rx - noz_r * 1.3, k_return_y_mm, rx + noz_r * 1.3, k_return_y_mm)
    _txt("TEXT", sx + noz_r + 8.0, i_supply_y_mm - 5.0, 12.0, f"SUPPLY ({sx:.0f},{i_supply_y_mm:.0f})")
    _txt("TEXT", rx + noz_r + 8.0, k_return_y_mm - 5.0, 12.0, f"RETURN ({rx:.0f},{k_return_y_mm:.0f})")

    # 2. 侧视管板冲孔排布图 (Depth x D_height，带真实错列 Staggered 孔阵)
    _rect("CASING", side_x0, 0.0, casing_depth_mm, d_casing_height_mm)
    usable_h = max(0.0, b_finned_height_mm - hole_d)
    start_x = side_x0 + (casing_depth_mm - (rows - 1) * pl_x) / 2.0
    start_y = fy0 + (b_finned_height_mm - (tpr - 1) * pt_y) / 2.0
    if start_y - hole_r < fy0:
        tpr = max(1, int(math.floor((usable_h + 1e-6) / pt_y)) + 1)
        start_y = fy0 + (b_finned_height_mm - (tpr - 1) * pt_y) / 2.0
    for r_i in range(rows):
        cx = start_x + r_i * pl_x
        stagger = (pt_y / 2.0) if (r_i % 2 == 1 and tpr > 1) else 0.0
        n_this_row = (
            max(1, tpr - 1)
            if (stagger > 0 and start_y + (tpr - 1) * pt_y + stagger + hole_r > fy0 + b_finned_height_mm)
            else tpr
        )
        for t_i in range(n_this_row):
            cy = start_y + t_i * pt_y + stagger
            if cy - hole_r < fy0 - 1e-9 or cy + hole_r > fy0 + b_finned_height_mm + 1e-9:
                continue
            _circ("TUBESHEET_HOLES", cx, cy, hole_r)

    # 3. 车间工程标题栏
    mat_ascii = material.encode("ascii", errors="ignore").decode("ascii") or "ALLOY"
    _txt("TEXT", 0.0, -60.0, 16.0, f"MAZELU Heat Exchange | 1:1 mm Approval GA | Fin A={a_finned_length_mm:g}xB={b_finned_height_mm:g} | Frame C={c_casing_length_mm:g}xD={d_casing_height_mm:g}x{casing_depth_mm:g} mm")
    _txt("TEXT", 0.0, -86.0, 13.5, f"Handing: {hand} | {rows} Rows | OD {tube_od_mm:g} mm | {fpi:g} FPI ({25.4/fpi:.2f} mm) | Alloy: {mat_ascii} | <0.1 MPa SEP Scope")
    _txt("TEXT", 0.0, -110.0, 12.0, "Wuxi Hudai Workshop (CN2026350XWG1S6) | Verify before cutting steel | sales@wxjnhr.com | +86 187 9561 3962")

    out.extend(["0", "ENDSEC", "0", "EOF"])
    return "\n".join(out) + "\n"
