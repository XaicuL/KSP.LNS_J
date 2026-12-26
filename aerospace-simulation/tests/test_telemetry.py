import csv
import json
from types import SimpleNamespace

import pytest
from aerosim.telemetry import collect


def test_records_units_and_samples(tmp_path):
    frame = object()
    vessel = SimpleNamespace(name="test", orbit=SimpleNamespace(body=SimpleNamespace(name="Earth", reference_frame=frame)), flight=lambda f: SimpleNamespace(mean_altitude=42), position=lambda f: (1, 2, 3), velocity=lambda f: (4, 5, 6), mass=123)
    conn = SimpleNamespace(space_center=SimpleNamespace(active_vessel=vessel, ut=100))
    output = tmp_path / "run"
    assert collect(conn, 0.01, 0.01, output) == 1
    with (output / "telemetry.csv").open() as f:
        row = next(csv.DictReader(f))
    assert row["position_x_m"] == "1"
    assert row["mass_kg"] == "123"
    assert json.loads((output / "metadata.json").read_text())["units"]["position_m"] == "m"


def test_rejects_invalid_sampling(tmp_path):
    with pytest.raises(ValueError):
        collect(None, 1, 0, tmp_path / "run")
