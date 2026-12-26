# KSP 항공우주 연구 환경 — 초기 구성

현재 상태: 개발환경과 읽기 전용 기록기만 준비되었다. KSP·kRPC 연결, 멀티플레이 및 모드 조합은 아직 실동작 검증이 필요하다. 기존 모드와 저장 파일은 수동으로 변경하지 않았다. KSP 실행 과정에서 게임 자체의 로그와 캐시는 갱신될 수 있다.


## 기체 호환성 점검 도구

Finder에서 `~/DEV/KSP/기체 점검.command`를 열어 `.craft` 파일을 선택한다. 설치된 부품 캐시와 비교하고 원하면 kRPC로 현재 기체를 읽는다. 사용법과 결과의 한계는 [기체 점검 도구](docs/craft-inspector.md)를 참고한다.

## 시작

이 폴더를 VS Code 또는 Cursor에서 열고 터미널에서 실행한다.

```sh
source .venv/bin/activate
PYTHONPATH=src python -m aerosim.telemetry --seconds 10 --output data/run-001
```

KSP에서 실험용 저장을 열고 기체의 비행 화면과 kRPC TCP 서버를 실행해야 한다. 기본 주소는 `127.0.0.1`, RPC 포트 50000, 스트림 포트 50001이다. 기록기는 기체를 조작하지 않는다. 새로운 출력 폴더를 지정하며 기존 기록을 덮어쓰지 않는다. Python과 kRPC 서버 버전의 연결은 실측 전이다.

CSV는 천체 고정 좌표계 위치(m)·속도(m/s), 평균 해수면 고도(m), 질량(kg), 시뮬레이션 UT(s) 및 UTC 벽시각을 기록한다. 각 값은 순차 호출이므로 완전히 동시 샘플이 아니고 `sample_duration_s`는 네트워크 RTT가 아닌 전체 샘플 호출 시간이다. `metadata.json`의 미기록 값은 실험자가 보완해야 한다. 오류나 중단 시 표준 오류에 남기고 부분 CSV는 보존한다. 자동 재연결은 구현하지 않았다.

환경 재구성: Python 3.14 환경에서 `python3 -m venv .venv` 후 `.venv/bin/pip install -r requirements-lock.txt`; 사용한 버전은 잠겨 있으나 다른 OS/버전은 검증되지 않았다. 테스트: `.venv/bin/python -m pytest -q`. 의존성은 kRPC와 테스트 도구만 포함한다. C++ 클라이언트, 그래픽, AI 및 원격 배포는 미구축이다.

## 기체 호환성과 공동 연구

[진단 및 멀티플레이](docs/compatibility.md), [검증 상태](docs/acceptance.md)를 먼저 읽는다. 현 설치는 RO/RSS/RP-1 기반이며 대중적인 기본 KSP 기체와 설계 성능이 다를 수 있다. 원본 설치와 세이브를 보존하고, 향후 스톡 기체용과 현실성 연구용을 별도 인스턴스로 시험한다. 멀티플레이 서버와 두 클라이언트, 동일 부품 및 모드 버전의 동기화는 필수 검증 항목이다.

## 현재 멀티플레이 시험 구성

별도 `../KSP-Multiplayer-Test`는 기존 KSP의 APFS 복사본이며 Luna Multiplayer 0.29.2를 수동 추가한 뒤 싱글플레이 시험을 위해 비활성화했다. 기존 세이브도 복사본에 들어 있으므로 실험은 신규 저장에서 한다. 원본과 독립된 데이터지만 두 인스턴스를 동시에 실행하지 않는 편이 좋다. CKAN 레지스트리는 복사 시점의 상태이며 수동으로 추가한 LMP는 여기에 등록되지 않았다. `tools/CKAN.app/Contents/MacOS/arm64/CKAN-CmdLine`에서 CKAN 1.36.4의 버전과 복사본 모드 목록 조회를 확인했다. 목록은 `docs/ckan-inventory.txt`에 있다.

로컬 시험 서버 실행: `./scripts/start-local-lmp.sh` (Ctrl+C로 종료). 현재 설정은 UDP 127.0.0.1:8800, UPnP·공개 서버 목록 등록·웹 상태 서버 꺼짐이다. 실제 소켓을 확인했으나 LMP는 루프백 주소에 경고를 표시하고 게임 클라이언트 연결은 아직 검증하지 않았다. 친구가 이 주소로는 접속할 수 없다. 친구 접속은 합의된 사설 네트워크와 제한된 바인딩이 준비되고 LMP에서 검증된 뒤 별도로 설정해야 한다. 기본 공개 설정을 사용하지 않는다. 서버의 .NET 6 런타임은 이 프로젝트 안에만 설치했으며 현재 지원 종료된 버전이므로 외부 공개 서버로 사용하는 구성은 별도 보안 검토가 필요하다.

## C와 C++ 연결 시험

공식 kRPC 0.5.4 C++ 클라이언트와 전용 Protobuf 3.19.6 및 ASIO 1.24.0을 프로젝트 내에 설치했다. Mac에서 `./scripts/build-native-examples.sh`로 예제를 빌드하고 kRPC가 켜져 있을 때 `./examples/cpp/status`를 실행한다. `./examples/c/status`는 C로 작성된 프로그램이 작은 C++ 브리지를 통해 동일한 공식 클라이언트를 호출한다. 별도의 공식 C-nano 클라이언트는 빌드했지만 이 버전의 기본 통신은 TCP가 아닌 시리얼이므로 현재 TCP 서버와 연결 시험하지 않았다. 빌드는 통과했으며 실제 게임 연결 결과는 검증 상태 문서에서 확인한다.

`examples/control/throttle_check.py`, `examples/cpp/control_test`, `examples/c/control_test`는 발사 전·엔진 비점화·스로틀 0 조건에서 스로틀을 0.1로 썼다가 0으로 복원한다. 이 실험은 점화나 스테이징을 하지 않는다. 로켓의 항전장비 제한이나 다른 모드의 입력 차단 때문에 스로틀 명령값의 변화가 실제 추력 또는 비행 제어를 보장하지는 않는다.

실제 기록 요약은 `python examples/analysis/summary.py data/live-pad-001/telemetry.csv`로 볼 수 있다. 시험이 연결 오류나 프로세스 종료로 중단되면 복원 명령이 전달되지 않을 수 있으므로, 실행 후 KSP의 스로틀과 엔진 상태를 직접 확인한다. 시간 기반 제어·발사·자세 제어기는 아직 구현하거나 검증하지 않았다.

Falcon 9 시험 기체는 시험본의 `test` 저장 VAB 목록에 `Falcon 9 CRS NG-23`로 준비했다. 새 부품 모드와 실험용 필터 설정을 적용하려면 현재 편집 작업을 저장하고 시험본을 종료 후 재시작해야 한다. 기존 숨김 설정은 남고 강제 삭제만 껐으며, 호환성과 실제 공력·비행은 아직 검증되지 않았다. 세부 내용은 `docs/compatibility.md`를 참조한다.
