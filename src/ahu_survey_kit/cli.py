"""命令行入口：`ahu-survey`。"""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from pathlib import Path
from .dxf_approval import generate_coil_approval_dxf_r12
from .validator import validate_coil_survey


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ahu-survey",
        description="MAZELU Heat Exchange MOQ-1 AHU/Steam Coil A x B x C x D + H/I/J/K Survey Validator",
    )
    parser.add_argument("--a", type=float, required=True, help="Finned length A (mm)")
    parser.add_argument("--b", type=float, required=True, help="Finned height B (mm)")
    parser.add_argument("--c", type=float, required=True, help="Casing overall length C (mm)")
    parser.add_argument("--d", type=float, required=True, help="Casing overall height D (mm)")
    parser.add_argument("--depth", type=float, default=160.0, help="Casing depth (mm)")
    parser.add_argument("--rows", type=int, default=4, help="Tube rows")
    parser.add_argument("--od", type=float, default=15.88, choices=[9.52, 12.7, 15.88], help="Tube OD (mm)")
    parser.add_argument("--fpi", type=float, default=8.0, help="Fins per inch (6..14)")
    parser.add_argument("--handing", default="LH", choices=["LH", "RH", "lh", "rh"], help="Header handing")
    parser.add_argument("--h", type=float, default=65.0, help="Supply X offset H (mm)")
    parser.add_argument("--i", type=float, default=120.0, help="Supply Y elevation I (mm)")
    parser.add_argument("--j", type=float, default=65.0, help="Return X offset J (mm)")
    parser.add_argument("--k", type=float, default=780.0, help="Return Y elevation K (mm)")
    parser.add_argument("--material", default="316L", help="Material (Copper/304/316L/20#/09CrCuSb)")
    parser.add_argument("--fin", default="Plate Collar", help="Fin process")
    parser.add_argument("--service", default="AHU Chilled Water", help="Service type")
    parser.add_argument("--door-w", type=float, default=None, help="Access doorway width (mm)")
    parser.add_argument("--door-h", type=float, default=None, help="Access doorway height (mm)")
    parser.add_argument("--dxf", default=None, help="Optional output path for 1:1 mm AutoCAD R12 approval .dxf blueprint")
    args = parser.parse_args(argv)

    result = validate_coil_survey(
        a_finned_length_mm=args.a,
        b_finned_height_mm=args.b,
        c_casing_length_mm=args.c,
        d_casing_height_mm=args.d,
        casing_depth_mm=args.depth,
        rows=args.rows,
        tube_od_mm=args.od,
        fpi=args.fpi,
        handing=args.handing,
        h_supply_x_mm=args.h,
        i_supply_y_mm=args.i,
        j_return_x_mm=args.j,
        k_return_y_mm=args.k,
        material=args.material,
        fin_process=args.fin,
        service_type=args.service,
        doorway_width_mm=args.door_w,
        doorway_height_mm=args.door_h,
    )
    if args.dxf and result['valid']:
        dxf_str = generate_coil_approval_dxf_r12(
            a_finned_length_mm=args.a, b_finned_height_mm=args.b, c_casing_length_mm=args.c, d_casing_height_mm=args.d,
            casing_depth_mm=args.depth, rows=args.rows, tube_od_mm=args.od, fpi=args.fpi, handing=args.handing,
            h_supply_x_mm=args.h, i_supply_y_mm=args.i, j_return_x_mm=args.j, k_return_y_mm=args.k, material=args.material,
        )
        Path(args.dxf).write_text(dxf_str, encoding='ascii')
        result['dxf_exported'] = str(args.dxf)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["valid"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
