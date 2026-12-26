# 공유 기체와 멀티플레이

`.craft`는 부품 자체를 포함하지 않고 부품 식별자 및 구성 상태를 참조한다. 기체 페이지의 KSP 버전, 부품 모드와 버전, DLC, 추가 의존성을 확인한다. 파일은 VAB 기체라면 `saves/<save>/Ships/VAB/`, 항공기라면 `Ships/SPH/`에 둔다. 다운로드한 파일이 누락된 모드, DLC 또는 구버전 부품을 요구하면 로드되지 않을 수 있다. 단순히 열리더라도 RO/RealFuels/RSS의 설정으로 엔진·연료·대기·크기가 원래 설계와 달라져 정상 비행은 보장되지 않는다. 로그의 누락 부품 메시지와 실제 기체 파일을 확인하기 전 과거 실패 원인은 특정할 수 없다.

KerbalX는 부품과 모드를 표시하고 CKAN 목록을 이용해 필터링한다: https://kerbalx.com/about . 시험 대상으로 고른 스톡 KSP 1.12.3 기체: https://kerbalx.com/JohnsterSpaceProgram/2-Stage-Minmus-Rocket . 2026-12-26 이 환경에서 다운로드 링크가 로그인 페이지로 이동해 파일 확보와 로딩은 미검증이다.

기존 설치 목록에는 RO, RSS, FAR, RP-1, RSSVE, ReStock, Waterfall, kRPC가 있다. CKAN의 2026-02-17 내보내기 목록이며 현 파일 전체의 무결성이나 작동을 뜻하지 않는다. Breaking Ground와 Making History 디렉터리는 확인되지 않았다. 현재 원본 설치에는 이미 많은 기존 모드와 세이브가 있으므로 덮어쓰지 않는다.

멀티플레이 후보: Luna Multiplayer의 KSP 1.12용 배포 설명은 KSP 1.12를 명시한다: https://github.com/LunaMultiplayer/LunaMultiplayer/releases . DMP도 대안: https://github.com/godarklight/DarkMultiPlayer . LMP 모드 지원 문서는 Procedural Parts의 연결 끊김 사례를 언급하며 현재 설치에도 해당 모드가 있다: https://github.com/LunaMultiplayer/LunaMultiplayer/wiki/Mod-support . 어느 것도 이 Mac, RO/RSS, kRPC, 친구의 환경과 동시에 작동한다고 검증하지 않았다. 두 클라이언트·서버 버전과 물리/부품 모드·DLC를 맞추고 독립 실험용 인스턴스에서 접속, 동시 관측, 기체 소유권과 워프, 재접속 및 텔레메트리의 동기화를 시험해야 한다. 친구와의 접속은 합의된 사설 네트워크를 우선하고 공용 포트를 임의로 열지 않는다. 원격 서버는 사용자가 보류했다.

RSS/RO는 물리 모델을 개선하지만 공학적으로 검증된 고충실도 CFD 또는 인증 비행 모델이 아니다. 그래픽 모드는 물리 정확도를 증명하지 않는다. Principia는 N-body 모델을 제공하지만 현재 설치되지 않았고 멀티플레이 호환성도 미검증이다. 회전익 및 로봇 액추에이터별 API 지원은 실제 부품과 모듈에서 별도 확인이 필요하다.

## 실제 설치에서 발견한 단서

기존 `KSP.log`의 이전 실행 기록에 RP-1의 `HardRemoveNonRP0` 조건부 패치가 스톡 `SmallTank` 등을 제거한 내용이 있다. 기존 `Ships/VAB/Ariane 5.loadmeta`는 `SmallTank`를 필요 부품으로 기록한다. 이전 실행에 해당하는 정황이며 현재 실행에서 재현되었다는 뜻은 아니다. 기체 자체의 원본과 현재 모드 구성에서 로딩 시험을 해야 한다. 친구의 운영체제는 Windows이므로 운영체제별 네이티브 모드 바이너리도 점검한다. 물리 현실성을 그래픽보다 우선한다.

## 외부 기체 표본 (정적 검사)

`examples/craft/Komodo-III.craft`는 [edlund/ksp-craftfiles](https://github.com/edlund/ksp-craftfiles)의 Komodo-III이며 저작자 edlund, CC BY-SA 2.5다. 이 기체는 KSP 1.0.4에서 만들어졌고 저장소 설명상 MechJeb2를 요구한다. 2026-12-26 실행 전 기존 ModuleManager.ConfigCache와 이름을 단순 비교했을 때 34종 중 20종의 이름이 캐시에 없었다. 예: `Mark1-2Pod`, `HeatShield2`, `fuelTank`, `mumech.MJ2.AR202`. 캐시의 생성 시점과 이름 변환·부품 교체에 따라 오탐이 있을 수 있다. 따라서 이것은 부품 결손 가능성의 단서이며, 게임에서 불러오거나 기능을 시험한 결과가 아니다. 기존 로그의 HardRemoveNonRP0 사례와 함께 진단한다.

시험 복사본에는 공식 0.29.2 클라이언트를 수동 설치했다. 공식 배포 ZIP의 Harmony DLL과 기존 설치 DLL의 SHA-256은 동일했다. 아직 로딩과 동기화는 확인하지 못했다.

물리 구성 점검: RSS의 Earth.cfg에는 지구 반지름 6,371,000 m, 중력계수 3.9860043543609598×10^14 m³/s²가 설정되어 있다. 이는 설정 파일의 값이지 게임에서 계측한 값이나 모델 검증 결과가 아니다. 실제 비행 시험으로 궤도·대기·추력·공력 등을 별도로 비교해야 한다. `ckan-full-export.ckan`은 CKAN에서 직접 설치한 항목의 내보내기이며 버전 잠금 및 수동 설치 LMP를 포함하지 않는다. 친구에게 그대로 설치하도록 권장할 완성된 모드팩이 아니다.

2026-12-26 실제 Sandbox 시험: [RO Aerobee 150](https://github.com/KSP-RO/RealismOverhaul/tree/master/Ships/VAB)을 저장에 넣고 kRPC로 발사대 로딩을 요청했다. KSP.log는 `rn.aerobee150.eng`, `.mb2` 등 부품을 찾지 못했다고 보고했다. [US Rockets](https://github.com/KSP-RO/USRockets)에서 해당 부품 계열을 확인했고 CKAN으로 1:v1.5.0을 **별도 시험 복사본에만** 설치했다. 설치 후 게임 로딩은 아직 확인하지 않았다. 원본 KSP에는 이 모드를 설치하지 않았다.

### 현재 물리 모드 오류
원본 설치의 2026-12-26 KSP.log에 FAR의 `Kernel 'CountPixelsMain' not found`와 KSPBurst 1.5.5.2의 `bcl.exe` 실행 실패가 기록됐다. 원인과 실제 공력 계산에 미치는 영향은 아직 확정되지 않았다. [KSPBurst 릴리스](https://github.com/KSPModdingLibs/KSPBurst/releases)는 최신 버전의 macOS 경로 수정 사항을 명시하지만, 이것이 이 오류를 해결한다는 실측은 없다. 따라서 FAR 공력 모델을 이 환경에서 정상 검증된 것으로 보지 않는다.

### Aerobee 표본 전용 시험 패치
US Rockets 1.5.0 추가 후에도 시험본의 ModuleManager 로그에서 RP-1 `HardRemoveNonRP0`가 Aerobee 탱크·노즈·항전장비·분리기를 제거하고, ROEngines `Aerobee_Solids` 패치가 부스터를 제거하는 것이 확인됐다. 현재 시험본에만 네 부품의 `RP0conf`를 지정하는 실험 패치를 추가하고, 기존 중복 제거 패치에서 해당 부스터 한 줄만 제외했다. 원본 파일은 `multiplayer/disabled/Aerobee_Solids.original.cfg`에 보관했다. 이는 부품 유지 실험이며 부품의 실제 성능·RO/RP-1 진행 체계 호환을 증명하지 않는다. 재시작 후 로딩 여부를 확인해야 한다. 현재 싱글플레이 시험을 위해 시험본의 LMP는 `multiplayer/disabled/LunaMultiplayer`에 보관하여 비활성화했다.

재시작 후 ModuleManager 설정 캐시에서 Aerobee 150이 요구하는 부품 이름 9종 모두를 확인했고 패치 적용 로그도 확인했다. 이는 설정 단계의 확인이다. KSP의 실제 기체 로딩과 작동은 아직 시험 전이다.

### SpaceX 공유 기체 후보
[RSS/RO 공유 게시물](https://forum.kerbalspaceprogram.com/topic/228526-my-rssro-craft-files/)에서 Falcon 9 `CRS NG-23` (KSP 1.12.5, 부품 260개)과 Starship IFT 6 (KSP 1.12.5, 부품 730개)을 다운로드했다. 현 시험본 캐시와의 정적 비교에서는 Falcon에 `Grid Fin L Titanium`, `KRE-FalconLegMk2-L`, `IR.Extendatron.Basic`이 미확인이다. 앞의 둘은 Kerbal Reusability Expansion 관련 부품이며 마지막은 구형 Infernal Robotics Model Rework 부품으로, CKAN은 1.12에 호환되지 않는 것으로 표시한다. 이 분석은 실제 로딩 결과가 아니다. IFT 6은 12종 미확인으로 이보다 설치 요구사항이 많다.

### Falcon 9 시험 설치 (2026-12-27)
공유된 `Falcon 9 CRS NG-23.craft`를 시험본 `saves/test/Ships/VAB/`에 복사했다. KRE `SpaceXLegs` 2.9.3 및 `InfernalRoboticsRealismOverhaul` 2.3.1을 CKAN으로 설치했으며, 후자는 필요한 `IR_Extendatron_Basic` 부품과 RO 설정을 자체 포함한다. 게임이 실행 중일 때 설치했으므로 재시작 후 로딩을 확인해야 한다. 파일의 나머지 부품은 이전 캐시에서 이름이 확인됐으나 모듈 호환성, 연료, 물리 성능, 260부품 성능은 미검증이다.

시험 복사본에서만 `RP-1Express.cfg`의 `HardRemoveNonRO`/`HardRemoveNonRP0` 활성화 블록을 제거하고 기존 SoftRemove 블록은 유지했다. 이것은 부품 파일을 통째로 제거하지 않도록 하는 설정이며, 부품을 RO 검증품으로 바꾸지 않는다. 게임 재시작 후 실제 유효 부품 여부를 확인해야 한다. 원본은 `backups/RP-1Express.original.cfg`에 있다. 본 게임과 다른 저장에는 적용하지 않았다.
