"""KSP .craft compatibility inspection; does not change game or craft files."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
import json
from pathlib import Path
import re
import socket
import sys
from typing import Any


DEFAULT_KSP = Path.home() / "Library/Application Support/Steam/steamapps/common/Kerbal Space Program"


@dataclass
class Node:
    name: str
    values: dict[str, list[str]] = field(default_factory=dict)
    children: list["Node"] = field(default_factory=list)

    def value(self, key: str, default: str = "") -> str:
        values = self.values.get(key, [])
        return values[0] if values else default

    def nodes(self, name: str) -> list["Node"]:
        return [child for child in self.children if child.name == name]


def parse_craft(path: Path) -> Node:
    root = Node("ROOT")
    stack = [root]
    pending = None
    for number, raw in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("//"):
            continue
        if line == "{":
            if not pending:
                raise ValueError(f"{number}번째 줄에 노드 이름 없는 '{{'가 있습니다")
            node = Node(pending)
            stack[-1].children.append(node)
            stack.append(node)
            pending = None
        elif line == "}":
            if len(stack) == 1 or pending:
                raise ValueError(f"{number}번째 줄의 닫는 괄호가 올바르지 않습니다")
            stack.pop()
        elif "=" in line:
            if pending:
                raise ValueError(f"{number}번째 줄 앞에 열린 노드가 없습니다")
            key, value = line.split("=", 1)
            stack[-1].values.setdefault(key.strip(), []).append(value.strip())
        else:
            if pending:
                raise ValueError(f"{number}번째 줄 앞의 노드가 열리지 않았습니다")
            pending = line
    if len(stack) != 1 or pending:
        raise ValueError("기체 파일의 노드가 완전히 닫히지 않았습니다")
    if not root.nodes("PART"):
        raise ValueError("기체 파일에서 PART 노드를 찾지 못했습니다")
    return root


def canonical(name: str) -> str:
    # KSP serializes underscores in part names as periods in craft identifiers.
    return name.replace("_", ".")


def parse_part_id(value: str) -> str:
    match = re.fullmatch(r"(.+)_([0-9]+)", value)
    if not match:
        raise ValueError(f"인식할 수 없는 기체 부품 ID: {value}")
    return match.group(1)


def read_cache(path: Path) -> dict[str, list[dict[str, Any]]]:
    """Stream ModuleManager cache, keeping only top-level PART metadata."""
    result: dict[str, list[dict[str, Any]]] = {}
    stack: list[str] = []
    pending = None
    parent_url = ""
    part: dict[str, Any] | None = None
    module: dict[str, str] | None = None
    with path.open(encoding="utf-8-sig", errors="replace") as handle:
        for raw in handle:
            line = raw.strip()
            if not line or line.startswith("//"):
                continue
            if line == "{":
                stack.append(pending or "")
                pending = None
                if stack == ["UrlConfig", "PART"]:
                    part = {"name": "", "title": "", "source": parent_url, "modules": []}
                elif stack == ["UrlConfig", "PART", "MODULE"]:
                    module = {}
            elif line == "}":
                if stack == ["UrlConfig", "PART", "MODULE"] and part is not None and module:
                    if module.get("name"):
                        part["modules"].append(module["name"])
                    module = None
                elif stack == ["UrlConfig", "PART"] and part is not None:
                    if part["name"]:
                        result.setdefault(canonical(part["name"]), []).append(part)
                    part = None
                if stack:
                    stack.pop()
                pending = None
            elif "=" in line:
                key, value = (x.strip() for x in line.split("=", 1))
                if stack == ["UrlConfig"] and key == "parentUrl":
                    parent_url = value
                elif stack == ["UrlConfig", "PART"] and part is not None and key in ("name", "title"):
                    part[key] = value
                elif stack == ["UrlConfig", "PART", "MODULE"] and module is not None and key == "name":
                    module["name"] = value
            else:
                pending = line
    if not result:
        raise ValueError("ModuleManager 캐시에서 부품을 읽지 못했습니다")
    return result


def number(value: str) -> float | None:
    try:
        value = float(value)
        return value if value >= 0 else None
    except ValueError:
        return None


def error_message(error: Exception) -> str:
    lines = str(error).splitlines()
    return next((line for line in lines if line.strip()), type(error).__name__)


def inspect_file(craft: Path, cache: Path) -> dict[str, Any]:
    root = parse_craft(craft)
    known = read_cache(cache)
    parts = root.nodes("PART")
    ids = Counter(parse_part_id(part.value("part")) for part in parts)
    missing = []
    ambiguous = []
    for name, count in sorted(ids.items()):
        candidates = known.get(canonical(name), [])
        if not candidates:
            missing.append({"id": name, "count": count})
        elif len(candidates) > 1:
            ambiguous.append({"id": name, "count": count, "candidates": [p["name"] for p in candidates]})

    modules = Counter()
    unmatched_modules: Counter[str] = Counter()
    resources: Counter[str] = Counter()
    stages: Counter[str] = Counter()
    for part in parts:
        part_id = parse_part_id(part.value("part"))
        candidates = known.get(canonical(part_id), [])
        available = set(candidates[0]["modules"]) if len(candidates) == 1 else None
        for module in part.nodes("MODULE"):
            name = module.value("name")
            if name:
                modules[name] += 1
                if available is not None and name not in available:
                    unmatched_modules[name] += 1
        for resource in part.nodes("RESOURCE"):
            value = number(resource.value("amount"))
            if resource.value("name") and value is not None:
                resources[resource.value("name")] += value
        stage = part.value("istg")
        if stage:
            stages[stage] += 1
    commands = {"ModuleCommand", "ModuleProceduralAvionics", "ModuleAvionics"}
    command_modules = {name: count for name, count in modules.items() if name in commands}
    sources = {name: known[canonical(name)][0]["source"] for name in ids if len(known.get(canonical(name), [])) == 1}
    return {
        "craft": str(craft.resolve()), "cache": str(cache.resolve()),
        "cache_updated": datetime.fromtimestamp(cache.stat().st_mtime).isoformat(timespec="seconds"),
        "name": root.value("ship", craft.stem), "ksp_version_in_file": root.value("version", "미기록"),
        "part_count": len(parts), "unique_part_count": len(ids),
        "missing_parts": missing, "ambiguous_parts": ambiguous,
        "part_sources": sources, "saved_modules_not_in_prefab": dict(sorted(unmatched_modules.items())),
        "command_modules_in_craft": command_modules,
        "stored_resources": {k: round(v, 5) for k, v in sorted(resources.items()) if v > 0},
        "stages": dict(stages),
        "limitations": [
            "부품 비교는 지정된 ModuleManager 캐시 기준이며 현재 실행 게임의 최종 로딩 성공을 증명하지 않습니다.",
            "저장된 모듈이 캐시에 없어도 실행 중 동적으로 추가될 수 있습니다. 버전 불일치나 실제 고장으로 확정할 수 없습니다.",
            "정적 자원 합계는 실제 엔진까지의 연료 흐름, 탱크 압력, 제어 질량 또는 발사 가능 여부를 보장하지 않습니다.",
            "기체 이름이나 저장 버전만으로 실제 파일과 게임에 적재된 기체의 일치를 증명할 수 없습니다.",
        ],
    }


def inspect_live(host: str, port: int, stream_port: int) -> dict[str, Any]:
    # Check both endpoints first: krpc.connect otherwise can wait indefinitely.
    for endpoint in (port, stream_port):
        with socket.create_connection((host, endpoint), timeout=2):
            pass
    import krpc

    connection = krpc.connect(name="Aerosim craft inspection (read only)", address=host, rpc_port=port, stream_port=stream_port)
    try:
        vessel = connection.space_center.active_vessel
        result: dict[str, Any] = {
            "name": vessel.name, "situation": str(vessel.situation),
            "mass_kg": vessel.mass, "control_state": str(vessel.control.state),
            "engines": [], "avionics": [],
        }
        try:
            if "ElectricCharge" in vessel.resources.names:
                result["electric_charge"] = {
                    "amount": vessel.resources.amount("ElectricCharge"),
                    "capacity": vessel.resources.max("ElectricCharge"),
                }
        except Exception as error:
            result["electric_charge_error"] = error_message(error)
        for engine in vessel.parts.engines:
            row: dict[str, Any] = {"name": engine.part.title, "active": engine.active,
                                   "has_fuel": engine.has_fuel, "thrust_n": engine.thrust,
                                   "propellants": []}
            for propellant in engine.propellants:
                row["propellants"].append({"name": propellant.name, "available": propellant.total_resource_available})
            for module in engine.part.modules:
                if module.name == "ModuleEnginesRF":
                    try:
                        values = module.fields
                        row["status"] = values.get("Status", "")
                        row["cause"] = values.get("Cause", "")
                        row["propellant_status"] = values.get("Propellant", "")
                        row["ignitions_remaining"] = values.get("Ignitions Remaining", "")
                    except Exception as error:
                        row["module_read_error"] = error_message(error)
            result["engines"].append(row)
        for part in vessel.parts.all:
            for module in part.modules:
                if module.name == "ModuleProceduralAvionics":
                    try:
                        result["avionics"].append({"part": part.title, "fields": module.fields})
                    except Exception as error:
                        result["avionics"].append({"part": part.title, "read_error": error_message(error)})
        return result
    finally:
        connection.close()


def render(report: dict[str, Any]) -> str:
    lines = [f"기체: {report['name']}", f"파일: {report['craft']}",
             f"부품: {report['part_count']}개 / 종류 {report['unique_part_count']}개",
             f"기체에 기록된 KSP 버전: {report['ksp_version_in_file']}",
             f"비교 캐시: {report['cache']}",
             f"캐시 수정 시각: {report['cache_updated']} (설치 변경 후 오래된 캐시일 수 있음)", ""]
    if report["missing_parts"]:
        lines.append("[수정 필요] 캐시에 없는 부품 ID:")
        lines.extend(f"  - {x['id']} ({x['count']}개)" for x in report["missing_parts"])
    else:
        lines.append("[확인] 모든 부품 ID가 지정된 캐시에서 발견되었습니다. 게임 내 로딩은 별도 확인이 필요합니다.")
    if report["ambiguous_parts"]:
        lines.append("[확인 필요] 이름 정규화 후 후보가 여러 개인 부품:")
        lines.extend(f"  - {x['id']}: {', '.join(x['candidates'])}" for x in report["ambiguous_parts"])
    if report["saved_modules_not_in_prefab"]:
        lines.append("[확인 필요] 저장된 모듈 중 해당 부품 캐시에 없는 항목 (동적 모듈일 수 있음):")
        lines.extend(f"  - {name}: {count}개" for name, count in report["saved_modules_not_in_prefab"].items())
    lines.append("[참고] 저장된 조종 관련 모듈: " + (", ".join(f"{k} {v}개" for k, v in report["command_modules_in_craft"].items()) or "없음 — 설치 부품 설정 및 게임 내 상태 확인 필요"))
    lines.append("[참고] 저장된 양이 0보다 큰 자원: " + (", ".join(f"{k} {v:g}" for k, v in report["stored_resources"].items()) or "없음 또는 기체 파일에 기록되지 않음"))
    lines.append("[확인 필요] 단 분리 순서·연료 흐름·압력·조종 용량·점화 가능 여부는 정적 분석만으로 판정하지 않습니다.")
    if "live_error" in report:
        lines.append("\n[연결 실패] " + report["live_error"])
    if "live" in report:
        live = report["live"]
        lines.extend(["", f"[게임 실측] 현재 활성 기체: {live['name']} / 상태 {live['situation']} / 질량 {live['mass_kg'] / 1000:.2f} t",
                      f"  조종 상태: {live['control_state']}"])
        if "electric_charge" in live:
            charge = live["electric_charge"]
            lines.append(f"  전력: {charge['amount']:.2f} / {charge['capacity']:.2f} ElectricCharge")
        if live["name"] != report["name"]:
            lines.append("  주의: 기체 이름이 파일과 다릅니다. 실측은 파일이 아닌 현재 활성 기체에 대한 결과입니다.")
        else:
            lines.append("  주의: 이름만 일치합니다. 활성 기체가 이 파일과 동일한지는 별도 확인이 필요합니다.")
        for engine in live["engines"]:
            props = ", ".join(f"{p['name']} {p['available']:.2f}" for p in engine["propellants"]) or "없음/미확인"
            lines.append(f"  엔진 {engine['name']}: fuel={engine['has_fuel']}, active={engine['active']}, 상태={engine.get('status', '미확인')}, 원인={engine.get('cause', '-')}; 자원 {props}")
            unavailable = [p["name"] for p in engine["propellants"] if p["available"] <= 0]
            if unavailable:
                lines.append(f"    확인 필요: 공급 가능량이 0인 자원: {', '.join(unavailable)}")
        for avionics in live["avionics"]:
            lines.append(f"  항전장치 {avionics['part']}: {avionics.get('fields', avionics.get('read_error'))}")
        lines.append("  주의: 비활성 엔진의 fuel 상태나 접근 가능한 자원만으로 점화 또는 비행 성공을 보장할 수 없습니다.")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="KSP .craft 읽기 전용 호환성 점검")
    parser.add_argument("craft", type=Path, help="검사할 .craft 파일")
    parser.add_argument("--ksp", type=Path, default=DEFAULT_KSP, help="KSP 설치 폴더 (기본: Mac Steam 설치)")
    parser.add_argument("--live", action="store_true", help="현재 활성 기체를 kRPC로 추가 점검 (읽기 전용)")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--rpc-port", type=int, default=50000)
    parser.add_argument("--stream-port", type=int, default=50001)
    parser.add_argument("--json", type=Path, help="결과 JSON을 새 파일에 저장 (기존 파일 덮어쓰기 안 함)")
    args = parser.parse_args(argv)
    try:
        report = inspect_file(args.craft, args.ksp / "GameData/ModuleManager.ConfigCache")
        if args.live:
            try:
                report["live"] = inspect_live(args.host, args.rpc_port, args.stream_port)
            except Exception as error:
                report["live_error"] = f"{type(error).__name__}: {error_message(error)}"
        if args.json:
            with args.json.open("x", encoding="utf-8") as handle:
                json.dump(report, handle, ensure_ascii=False, indent=2)
                handle.write("\n")
        print(render(report))
        if report.get("live_error"):
            return 2
        return 1 if report["missing_parts"] else 0
    except (OSError, ValueError) as error:
        print(f"점검 실패: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
