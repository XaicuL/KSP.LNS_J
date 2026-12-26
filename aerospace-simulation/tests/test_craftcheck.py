import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from aerosim.craftcheck import inspect_file, main, parse_craft, render


@pytest.fixture
def sample(tmp_path):
    craft = tmp_path / "rocket.craft"
    craft.write_text("""ship = Demo
version = 1.12.5
PART
{
 part = demo.part_123
 istg = 1
 MODULE
 {
  name = ModuleCommand
 }
 MODULE
 {
  name = RuntimeExtra
 }
 RESOURCE
 {
  name = ElectricCharge
  amount = 3.5
 }
}
PART
{
 part = unknown_999
 istg = 0
 RESOURCE
 {
  name = LiquidFuel
  amount = 10
 }
}
""")
    ksp = tmp_path / "KSP"
    cache = ksp / "GameData" / "ModuleManager.ConfigCache"
    cache.parent.mkdir(parents=True)
    cache.write_text("""UrlConfig
{
 parentUrl = MyMod/part.cfg
 PART
 {
  name = demo_part
  title = Demo part
  MODULE
  {
   name = ModuleCommand
  }
 }
}
""")
    return craft, ksp, cache


def test_missing_parts_and_serialized_name_matching(sample):
    craft, _, cache = sample
    result = inspect_file(craft, cache)
    assert result["part_count"] == 2
    assert result["missing_parts"] == [{"id": "unknown", "count": 1}]
    assert result["part_sources"]["demo.part"] == "MyMod/part.cfg"
    assert result["command_modules_in_craft"] == {"ModuleCommand": 1}
    assert result["saved_modules_not_in_prefab"] == {"RuntimeExtra": 1}
    assert result["stored_resources"] == {"ElectricCharge": 3.5, "LiquidFuel": 10}
    assert "동적 모듈일 수 있음" in render(result)


def test_invalid_craft_does_not_silently_pass(tmp_path):
    craft = tmp_path / "broken.craft"
    craft.write_text("PART\n{\n part = foo_1\n")
    with pytest.raises(ValueError, match="닫히지"):
        parse_craft(craft)


def test_ambiguous_part_names_are_not_treated_as_proven(sample):
    craft, _, cache = sample
    cache.write_text(cache.read_text() + """UrlConfig
{
 parentUrl = Other/part.cfg
 PART
 {
  name = demo.part
 }
}
""")
    result = inspect_file(craft, cache)
    assert result["ambiguous_parts"][0]["id"] == "demo.part"
    assert "demo.part" not in result["part_sources"]


def test_cli_json_output_and_no_overwrite(sample, tmp_path, capsys):
    craft, ksp, _ = sample
    output = tmp_path / "result.json"
    assert main([str(craft), "--ksp", str(ksp), "--json", str(output)]) == 1
    assert json.loads(output.read_text())["missing_parts"][0]["id"] == "unknown"
    output.write_text("preserve")
    assert main([str(craft), "--ksp", str(ksp), "--json", str(output)]) == 2
    assert output.read_text() == "preserve"


def test_live_connection_failure_is_visible(sample, monkeypatch, capsys):
    craft, ksp, _ = sample
    def fail(*args):
        raise ConnectionRefusedError("server offline")
    monkeypatch.setattr("aerosim.craftcheck.inspect_live", fail)
    assert main([str(craft), "--ksp", str(ksp), "--live"]) == 2
    assert "server offline" in capsys.readouterr().out


def test_live_name_match_does_not_claim_file_identity(sample):
    craft, _, cache = sample
    report = inspect_file(craft, cache)
    report["live"] = {"name": "Demo", "situation": "pre_launch", "mass_kg": 1000,
                      "control_state": "full", "engines": [], "avionics": []}
    assert "이름만 일치" in render(report)


def test_live_reads_engine_without_changing_controls(monkeypatch):
    from aerosim.craftcheck import inspect_live
    import krpc

    class Socket:
        def __enter__(self): return self
        def __exit__(self, *args): return False

    monkeypatch.setattr("aerosim.craftcheck.socket.create_connection", lambda *args, **kwargs: Socket())
    engine_module = SimpleNamespace(name="ModuleEnginesRF", fields={"Status": "Nominal", "Ignitions Remaining": "1"})
    part = SimpleNamespace(title="Test engine", modules=[engine_module])
    engine = SimpleNamespace(part=part, active=False, has_fuel=True, thrust=0,
                             propellants=[SimpleNamespace(name="RP-1", total_resource_available=20)])
    vessel = SimpleNamespace(name="Demo", situation="pre_launch", mass=2000,
        control=SimpleNamespace(state="full"),
        parts=SimpleNamespace(engines=[engine], all=[part]))
    state = {"closed": False}
    connection = SimpleNamespace(space_center=SimpleNamespace(active_vessel=vessel),
                                 close=lambda: state.update(closed=True))
    monkeypatch.setattr(krpc, "connect", lambda **kwargs: connection)
    result = inspect_live("127.0.0.1", 50000, 50001)
    assert result["engines"][0]["propellants"] == [{"name": "RP-1", "available": 20}]
    assert result["engines"][0]["status"] == "Nominal"
    assert not engine.active
    assert state["closed"]
