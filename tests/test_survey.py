"""AHU 与蒸汽烘干盘管现场测绘校验器自动化测试。"""

import csv
import math
from pathlib import Path

import pytest

from ahu_survey_kit import generate_coil_approval_dxf_r12, inch_to_mm, load_survey_specs, validate_coil_survey
from ahu_survey_kit.cli import main as cli_main

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def test_survey_specs_and_csv_parity():
    specs = load_survey_specs()
    assert specs["moq"] == 1
    assert len(specs["tube_od_presets"]) == 3
    with (DATA_DIR / "ahu_coil_survey_specs.csv").open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert [float(r["od_mm"]) for r in rows] == [9.52, 12.7, 15.88]


def test_valid_ahu_survey_and_inch_conversion():
    assert inch_to_mm(10.0) == 254.0
    res = validate_coil_survey(
        a_finned_length_mm=1500,
        b_finned_height_mm=900,
        c_casing_length_mm=1580,
        d_casing_height_mm=980,
        casing_depth_mm=180,
        rows=4,
        tube_od_mm=12.7,
        fpi=10,
        handing="LH",
        h_supply_x_mm=65,
        i_supply_y_mm=110,
        j_return_x_mm=65,
        k_return_y_mm=870,
        material="316L",
        fin_process="Plate Collar",
    )
    assert res["valid"] is True
    assert res["computed"]["fin_pitch_mm"] == 2.54
    assert res["computed"]["face_area_m2"] == 1.35


def test_lint_warning_and_doorway_split_alert():
    res = validate_coil_survey(
        a_finned_length_mm=2200,
        b_finned_height_mm=1600,
        c_casing_length_mm=2280,
        d_casing_height_mm=1680,
        casing_depth_mm=200,
        rows=4,
        tube_od_mm=15.88,
        fpi=12,
        handing="RH",
        h_supply_x_mm=75,
        i_supply_y_mm=140,
        j_return_x_mm=75,
        k_return_y_mm=1540,
        material="20#",
        fin_process="Tension-Wound",
        service_type="Industrial Laundry Steam Dryer",
        doorway_width_mm=900,
        doorway_height_mm=1200,
    )
    assert res["valid"] is True
    assert res["computed"]["recommended_split_sections"] >= 2
    assert any("6–8 FPI" in w for w in res["warnings"])
    assert any("split coil" in w for w in res["warnings"])


def test_invalid_casing_smaller_than_fin_rejected():
    res = validate_coil_survey(
        a_finned_length_mm=1500,
        b_finned_height_mm=900,
        c_casing_length_mm=1450,
        d_casing_height_mm=980,
        casing_depth_mm=180,
        rows=4,
        tube_od_mm=9.52,
        fpi=12,
        handing="LH",
        h_supply_x_mm=50,
        i_supply_y_mm=100,
        j_return_x_mm=50,
        k_return_y_mm=800,
    )
    assert res["valid"] is False
    assert any("Casing length C" in e for e in res["errors"])


def test_cli_survey_pass(capsys):
    rc = cli_main(["--a", "1500", "--b", "900", "--c", "1580", "--d", "980", "--od", "15.88", "--fpi", "8"])
    assert rc == 0
    out = capsys.readouterr().out
    assert '"valid": true' in out


def test_survey_cli_exports_strict_r12_approval_dxf(tmp_path: Path, capsys):
    out_dxf = tmp_path / "ahu_approval.dxf"
    rc = cli_main(["--a", "1500", "--b", "900", "--c", "1580", "--d", "980", "--od", "15.88", "--fpi", "8", "--dxf", str(out_dxf)])
    assert rc == 0
    _ = capsys.readouterr()
    assert out_dxf.is_file()
    raw = out_dxf.read_text(encoding="ascii")
    assert "AC1009" in raw and "$INSUNITS" not in raw and "TUBESHEET_HOLES" in raw
    assert "AcDb" not in raw and "ENDBLK" not in raw


def test_validator_rejects_tiny_doorway_nonfinite_and_negative_offsets():
    base = dict(
        a_finned_length_mm=1500,
        b_finned_height_mm=900,
        c_casing_length_mm=1580,
        d_casing_height_mm=980,
        casing_depth_mm=180,
        rows=4,
        tube_od_mm=15.88,
        fpi=8,
        handing="LH",
        h_supply_x_mm=0.0,
        i_supply_y_mm=120.0,
        j_return_x_mm=0.0,
        k_return_y_mm=860.0,
    )
    assert validate_coil_survey(**base)["valid"] is True

    # 极小门洞 <= 40mm 绝不引发 ZeroDivisionError / 负除数
    r_tiny = validate_coil_survey(**base, doorway_width_mm=40.0, doorway_height_mm=35.0)
    assert r_tiny["valid"] is False
    assert any("40 mm" in e for e in r_tiny["errors"])

    # 0 或负数门洞拦截
    r_zero = validate_coil_survey(**base, doorway_width_mm=0.0, doorway_height_mm=1000.0)
    assert r_zero["valid"] is False

    # NaN / Inf 拦截
    r_nan = validate_coil_survey(**{**base, "a_finned_length_mm": math.nan})
    assert r_nan["valid"] is False
    r_inf = validate_coil_survey(**base, doorway_width_mm=math.inf, doorway_height_mm=1000.0)
    assert r_inf["valid"] is False


def test_dxf_approval_boundaries_and_tubesheet_containment():
    valid_kwargs = dict(
        a_finned_length_mm=1500,
        b_finned_height_mm=900,
        c_casing_length_mm=1580,
        d_casing_height_mm=980,
        casing_depth_mm=180,
        rows=4,
        tube_od_mm=15.88,
        fpi=8,
        handing="RH",
        h_supply_x_mm=0.0,
        i_supply_y_mm=120.0,
        j_return_x_mm=65.0,
        k_return_y_mm=860.0,
        nozzle_dn_mm=50.0,
    )
    dxf = generate_coil_approval_dxf_r12(**valid_kwargs)
    dxf.encode("ascii")
    assert "$MEASUREMENT" in dxf and "$LUNITS" in dxf and "$EXTMIN" in dxf and "$EXTMAX" in dxf
    assert "BLOCKS" in dxf and "ENDBLK" not in dxf and "$INSUNITS" not in dxf

    # 检查错列顶孔不越界出翅片窗 B
    lines = dxf.splitlines()
    fy0 = (980.0 - 900.0) / 2.0
    hole_ys = []
    for idx, val in enumerate(lines):
        if val == "CIRCLE" and idx + 8 < len(lines) and lines[idx + 2] == "TUBESHEET_HOLES":
            cy = float(lines[idx + 6])
            r = float(lines[idx + 10])
            hole_ys.append((cy, r))
    assert len(hole_ys) > 0
    for cy, r in hole_ys:
        assert cy + (r - 0.15) <= fy0 + 900.0 + 1e-6

    # handing 严格校验
    with pytest.raises(ValueError, match="Handing"):
        generate_coil_approval_dxf_r12(**{**valid_kwargs, "handing": "UP"})

    # nozzle_dn_mm <= 0 校验
    with pytest.raises(ValueError, match="nozzle_dn_mm"):
        generate_coil_approval_dxf_r12(**{**valid_kwargs, "nozzle_dn_mm": 0.0})

    # 负接管坐标校验
    with pytest.raises(ValueError, match="H, I, J, K"):
        generate_coil_approval_dxf_r12(**{**valid_kwargs, "i_supply_y_mm": -10.0})

    # 深度方向孔阵越界拦截
    with pytest.raises(ValueError, match="too shallow"):
        generate_coil_approval_dxf_r12(**{**valid_kwargs, "rows": 8, "casing_depth_mm": 120.0})

    # +0.15 mm 扩孔边界拦截：深度 39.8 mm (2排 15.88mm 需 >= 40.00mm)、单排窄深度 16.0 mm、窄窗口 b=10.0 mm
    with pytest.raises(ValueError, match="too shallow"):
        generate_coil_approval_dxf_r12(**{**valid_kwargs, "rows": 2, "casing_depth_mm": 39.8})
    with pytest.raises(ValueError, match="too shallow"):
        generate_coil_approval_dxf_r12(**{**valid_kwargs, "rows": 1, "casing_depth_mm": 16.0})
    with pytest.raises(ValueError, match="Finned height B"):
        generate_coil_approval_dxf_r12(**{**valid_kwargs, "b_finned_height_mm": 10.0, "d_casing_height_mm": 80.0})


def _parse_tubesheet_circles(dxf_text: str):
    lines = dxf_text.splitlines()
    circles = []
    i = 0
    while i < len(lines):
        if lines[i] == "CIRCLE" and i + 10 < len(lines) and lines[i + 2] == "TUBESHEET_HOLES":
            cx = float(lines[i + 4])
            cy = float(lines[i + 6])
            r = float(lines[i + 10])
            circles.append((cx, cy, r))
        i += 1
    return circles


def test_tubesheet_holes_strictly_inside_window_and_depth_including_b_92_1():
    # b=92.1 mm 是错列孔 +0.15 mm 扩孔精确临界值：错列第 2 孔必须被拦截而不穿出 FINNED_WINDOW
    c_len = 500.0
    d_h = 160.0
    b_h = 92.1
    depth = 120.0
    side_x0 = c_len + 220.0
    fy0 = (d_h - b_h) / 2.0

    dxf = generate_coil_approval_dxf_r12(
        a_finned_length_mm=420.0,
        b_finned_height_mm=b_h,
        c_casing_length_mm=c_len,
        d_casing_height_mm=d_h,
        casing_depth_mm=depth,
        rows=2,
        tube_od_mm=15.88,
        fpi=8.0,
        handing="LH",
        h_supply_x_mm=40.0,
        i_supply_y_mm=40.0,
        j_return_x_mm=40.0,
        k_return_y_mm=120.0,
    )
    circles = _parse_tubesheet_circles(dxf)
    # 排0有2孔，错列排1第2孔因 +0.15 mm 扩孔越界被拦截后剩1孔，总计3孔
    assert len(circles) == 3
    for cx, cy, r in circles:
        cx_local = cx - side_x0
        assert cx_local - r >= -1e-6
        assert cx_local + r <= depth + 1e-6
        assert cy - r >= fy0 - 1e-6
        assert cy + r <= fy0 + b_h + 1e-6

    # validator 也同步拦截窄窗口 b=10.0 mm 与窄深度 39.8 mm
    v_narrow_b = validate_coil_survey(
        a_finned_length_mm=420.0, b_finned_height_mm=10.0,
        c_casing_length_mm=500.0, d_casing_height_mm=80.0,
        casing_depth_mm=120.0, rows=2, tube_od_mm=15.88, fpi=8.0,
        handing="LH", h_supply_x_mm=40.0, i_supply_y_mm=40.0, j_return_x_mm=40.0, k_return_y_mm=40.0,
    )
    assert v_narrow_b["valid"] is False
    v_shallow = validate_coil_survey(
        a_finned_length_mm=420.0, b_finned_height_mm=92.1,
        c_casing_length_mm=500.0, d_casing_height_mm=160.0,
        casing_depth_mm=39.8, rows=2, tube_od_mm=15.88, fpi=8.0,
        handing="LH", h_supply_x_mm=40.0, i_supply_y_mm=40.0, j_return_x_mm=40.0, k_return_y_mm=120.0,
    )
    assert v_shallow["valid"] is False
