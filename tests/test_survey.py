"""AHU 与蒸汽烘干盘管现场测绘校验器自动化测试。"""

import csv
from pathlib import Path

from ahu_survey_kit import inch_to_mm, load_survey_specs, validate_coil_survey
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
