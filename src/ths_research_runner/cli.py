from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

from ths_research_runner.calibration import CalibrationConfig, load_calibration, save_calibration
from ths_research_runner.controller import FakeTonghuashunController, MacTonghuashunController
from ths_research_runner.input_loader import load_stock_records
from ths_research_runner.runner import run_batch


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ths-research-runner")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("--input", required=True, type=Path)
    run_parser.add_argument("--output", type=Path)
    run_parser.add_argument("--config", type=Path, default=Path(".ths_research_runner/config.json"))
    run_parser.add_argument("--controller", choices=["mac", "fake"], default="mac")

    calibrate_parser = subparsers.add_parser("calibrate")
    calibrate_parser.add_argument("--config", type=Path, default=Path(".ths_research_runner/config.json"))

    args = parser.parse_args(argv)
    if args.command == "calibrate":
        save_calibration(args.config, CalibrationConfig())
        print(f"Calibration config written to {args.config}")
        return 0

    stocks = load_stock_records(args.input)
    output_dir = args.output or Path("outputs") / datetime.now().strftime("%Y-%m-%d_%H%M")
    calibration = load_calibration(args.config)
    controller = (
        FakeTonghuashunController()
        if args.controller == "fake"
        else MacTonghuashunController(calibration=calibration)
    )
    results = run_batch(stocks=stocks, output_dir=output_dir, controller=controller)
    print(f"Processed {len(results)} stocks. Summary: {output_dir / 'summary.xlsx'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
