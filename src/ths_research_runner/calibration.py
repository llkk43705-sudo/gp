from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class CalibrationConfig:
    search_box: list[int] = field(default_factory=lambda: [0, 0])
    screenshot_region: list[int] = field(default_factory=lambda: [0, 0, 0, 0])
    page_targets: dict[str, list[int]] = field(default_factory=dict)


def load_calibration(path: Path) -> CalibrationConfig:
    path = Path(path)
    if not path.exists():
        return CalibrationConfig()
    data = json.loads(path.read_text(encoding="utf-8"))
    return CalibrationConfig(
        search_box=list(data.get("search_box", [0, 0])),
        screenshot_region=list(data.get("screenshot_region", [0, 0, 0, 0])),
        page_targets={key: list(value) for key, value in data.get("page_targets", {}).items()},
    )


def save_calibration(path: Path, config: CalibrationConfig) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(config), indent=2), encoding="utf-8")
