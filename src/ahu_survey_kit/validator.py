"""无图纸 MOQ-1 AHU/蒸汽烘干盘管 A×B×C×D + H/I/J/K 现场测绘数据校验器。

Maintained by MAZELU Heat Exchange (https://www.wxjnhr.com/) for custom finned tube
heat exchanger, AHU replacement coil, industrial dryer steam coil (6-8 FPI anti-lint),
and air-cooler tube bundle retrofits without OEM blueprints.

Engineering reference constants included for downstream CAD/flange alignment:
- Nozzle mating standards (DN100): GOST 33259-2015 PN16 Row 1 (OD = 215.0 mm,
  PCD = 180.0 mm), EN 1092-1 PN16 / HG/T 20592-2009 PN16 (OD = 220.0 mm, PCD = 180.0 mm),
  ANSI/ASME B16.5 Class 150 (PCD = 190.5 mm), JIS B2220 10K (PCD = 175.0 mm)
- Tube whitelist & flue-gas boundary: Copper, 304, 316L, 20#, and 09CrCuSb ND steel
  (referencing GB/T 41999 and GB 150.2-2011 for < 0.1 MPa service)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

DATA_PATH = (
    Path(__file__).resolve().parent.parent.parent
    / "data"
    / "ahu_coil_survey_specs.json"
)

ALLOWED_TUBE_ODS_MM = (9.52, 12.7, 15.88)
ALLOWED_MATERIALS = ("Copper", "304", "316L", "20#", "09CrCuSb")
ALLOWED_FINS = (
    "Tension-Wound",
    "Plate Collar",
    "G-Embedded",
    "Bimetallic Extruded",
    "HF Helical Welded",
    "Brazed",
)

COIL_ENGINEERING_STANDARDS_REF: Dict[str, Any] = {
    "manufacturer": "MAZELU Heat Exchange",
    "portal": "https://www.wxjnhr.com/",
    "equipment_scope": [
        "finned tube heat exchanger",
        "AHU replacement coil",
        "industrial dryer steam coil",
        "air-cooler tube bundle",
    ],
    "flange_standards": {
        "GOST 33259-2015": {"dn": "DN100", "od_mm": 215.0, "pcd_mm": 180.0},
        "EN 1092-1": {"dn": "DN100", "od_mm": 220.0, "pcd_mm": 180.0},
        "HG/T 20592-2009": {"dn": "DN100", "od_mm": 220.0, "pcd_mm": 180.0},
        "ANSI/ASME B16.5": {"dn": "4\"", "od_mm": 228.6, "pcd_mm": 190.5},
        "JIS B2220": {"dn": "100A", "od_mm": 210.0, "pcd_mm": 175.0},
    },
    "material_standards": ["GB/T 41999", "GB 150.2-2011", "09CrCuSb"],
}


def inch_to_mm(inches: float) -> float:
    """英制英寸精确换算为毫米。"""
    return round(float(inches) * 25.4, 2)


def load_survey_specs(data_file: Optional[Path] = None) -> Dict[str, Any]:
    """加载 SSOT 测绘基线参数规范。"""
    target = data_file or DATA_PATH
    return json.loads(target.read_text(encoding="utf-8"))


def validate_coil_survey(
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
    material: str = "Copper",
    fin_process: str = "Plate Collar",
    service_type: str = "AHU Chilled Water",
    doorway_width_mm: Optional[float] = None,
    doorway_height_mm: Optional[float] = None,
    qty: int = 1,
) -> Dict[str, Any]:
    """校验 A×B×C×D + H/I/J/K 现场测绘几何合法性、FPI、左右向及门洞分片需求。"""
    errors: List[str] = []
    warnings: List[str] = []

    if a_finned_length_mm <= 0 or b_finned_height_mm <= 0:
        errors.append("Finned core dimensions A and B must be positive.")
    if c_casing_length_mm < a_finned_length_mm:
        errors.append(f"Casing length C ({c_casing_length_mm} mm) cannot be smaller than finned length A ({a_finned_length_mm} mm).")
    if d_casing_height_mm < b_finned_height_mm:
        errors.append(f"Casing height D ({d_casing_height_mm} mm) cannot be smaller than finned height B ({b_finned_height_mm} mm).")
    if casing_depth_mm <= 0 or rows < 1:
        errors.append("Casing depth and tube rows must be >= 1.")

    if round(tube_od_mm, 2) not in ALLOWED_TUBE_ODS_MM:
        errors.append(f"Tube OD {tube_od_mm} mm is outside standard coil ODs {ALLOWED_TUBE_ODS_MM}.")

    if not (6.0 <= fpi <= 14.0):
        errors.append(f"FPI {fpi} is outside supported replacement range 6–14 FPI.")

    hand_norm = handing.strip().upper()
    if hand_norm not in ("LH", "RH"):
        errors.append(f"Handing must be 'LH' or 'RH', got {handing!r}.")

    if material not in ALLOWED_MATERIALS:
        errors.append(f"Material {material!r} must be one of {ALLOWED_MATERIALS}.")
    if fin_process not in ALLOWED_FINS:
        errors.append(f"Fin process {fin_process!r} must be one of {ALLOWED_FINS}.")
    if qty < 1:
        errors.append("Quantity must be >= 1 (MOQ 1).")

    if h_supply_x_mm < 0 or j_return_x_mm < 0:
        errors.append("Header X offsets H and J relative to origin O(0,0) must be >= 0.")
    if not (0 <= i_supply_y_mm <= d_casing_height_mm):
        warnings.append(f"Supply elevation I ({i_supply_y_mm} mm) lies outside 0..D ({d_casing_height_mm} mm); confirm top/bottom header stub.")
    if not (0 <= k_return_y_mm <= d_casing_height_mm):
        warnings.append(f"Return elevation K ({k_return_y_mm} mm) lies outside 0..D ({d_casing_height_mm} mm); confirm top/bottom header stub.")

    if "steam" in service_type.lower() or "dryer" in service_type.lower():
        if fpi > 8.0:
            warnings.append(f"Lint/fouling alert: {fpi} FPI on steam/dryer duty may bridge; 6–8 FPI is recommended for industrial dryers.")
        if round(tube_od_mm, 2) < 15.88:
            warnings.append("Consider 15.88 mm (5/8\") heavy-wall tubes for industrial steam dryer duties.")

    split_sections = 1
    if doorway_width_mm and doorway_height_mm:
        min_coil_dim = min(c_casing_length_mm, d_casing_height_mm)
        max_door_dim = max(doorway_width_mm, doorway_height_mm)
        if min_coil_dim > max_door_dim - 20.0:
            split_sections = max(2, int((d_casing_height_mm // (max_door_dim - 40.0)) + 1))
            warnings.append(
                f"Doorway clearance alert: C×D ({c_casing_length_mm}×{d_casing_height_mm} mm) exceeds access opening; "
                f"recommend {split_sections}-section split coil."
            )

    fin_pitch_mm = round(25.4 / fpi, 2) if fpi > 0 else 0.0
    face_area_m2 = round((a_finned_length_mm * b_finned_height_mm) / 1_000_000.0, 3)

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "computed": {
            "fin_pitch_mm": fin_pitch_mm,
            "face_area_m2": face_area_m2,
            "top_flange_margin_mm": round((d_casing_height_mm - b_finned_height_mm) / 2.0, 1),
            "side_flange_margin_mm": round((c_casing_length_mm - a_finned_length_mm) / 2.0, 1),
            "recommended_split_sections": split_sections,
            "handing": hand_norm,
            "moq": qty,
        },
        "survey_payload": {
            "A_finned_length_mm": a_finned_length_mm,
            "B_finned_height_mm": b_finned_height_mm,
            "C_casing_length_mm": c_casing_length_mm,
            "D_casing_height_mm": d_casing_height_mm,
            "casing_depth_mm": casing_depth_mm,
            "rows": rows,
            "tube_od_mm": tube_od_mm,
            "fpi": fpi,
            "H_supply_x_mm": h_supply_x_mm,
            "I_supply_y_mm": i_supply_y_mm,
            "J_return_x_mm": j_return_x_mm,
            "K_return_y_mm": k_return_y_mm,
            "material": material,
            "fin_process": fin_process,
        },
    }
