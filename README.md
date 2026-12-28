# feature/aerosim

로컬 KSP/Aerosim 작업 파일을 모아 둔 브랜치입니다. `main`의 LNS_J 코드와는 별도로 관리합니다.

## 구성

- 루트의 `launch.py`, `launch_with_diagnostics.py`, `countdown.aiff`: kRPC 발사 시험 스크립트와 카운트다운 음성
- 루트의 `Aerosim Control Test.craft`, `Aerosim Control Test 65t.craft`: Aerosim 시험 기체
- `aerospace-simulation/`: 연구용 시뮬레이션 환경
- `기체 점검.command`: 기체 호환성 점검 도구

같은 작업을 주제별로 나눈 브랜치:

- `feature/aerosim-launch`
- `feature/aerosim-craft`
- `feature/aerosim-simulation`
