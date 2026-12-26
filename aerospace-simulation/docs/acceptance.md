# 검증 상태 (2026-12-26)

PASS는 실제 실행해 확인한 항목에만 부여한다. Mock 단위 테스트 통과는 KSP 통합 통과가 아니다.

| ID | 상태 | 근거 |
|---|---|---|
| A01 | NOT TESTED | KSP 1.12.5 메인 메뉴 표시 확인; 저장과 비행 장면은 미확인 |
| A02 | NOT TESTED | x86_64 실행파일이 M1 Pro에서 메인 메뉴까지 실행됨; 비행 기능 검증 전 |
| A03 | PASS | CKAN 1.36.4 Apple Silicon 명령줄 버전 출력과 복사본 모드 목록 조회 |
| A04–A05 | PASS | 실제 Sandbox에서 로컬 kRPC 0.5.4 서버와 Python 연결 |
| A06 | PASS | 공식 C++ 클라이언트 연결 및 스로틀 값 쓰기/복원; C는 C++ 브리지 사용 |
| A07 | PASS | 실제 발사대 기체에서 고도·질량 등 수신 및 기록 |
| A08–A12 | NOT TESTED | RSS 지구 반지름 API 확인; FAR 셰이더 및 KSPBurst 오류 발견, 물리 영향·충돌 종합 검증 전 |
| A13 | PASS | 비점화 엔진 상태에서 스로틀 0 → 0.1 → 0, 추력 0 확인; 비행 제어 미검증 |
| A14 | PASS | 실제 기체 텔레메트리 CSV 6행 저장 및 요약 분석 |
| A15–A19 | BLOCKED | 사용자가 원격 작업 보류; Tailscale 중지 |
| A20 | NOT TESTED | 원격 실행 설정 미구현 |
| A21 | NOT TESTED | 네트워크 장애 복구 테스트 전 |
| A22–A24 | NOT TESTED | 실험 성능, 재현성, 문서 절차 검증 전 |
| 멀티플레이 | NOT TESTED | LMP 서버를 루프백에 실행하고 UDP 바인딩 확인; 클라이언트·친구 연결 미시험 |
| 공유 기체 | FAIL | GitHub RO Aerobee 150을 실제 로딩 시 필요한 rn.aerobee150 부품이 없어 실패. 시험 복사본에 US Rockets와 전용 패치 적용 후 9종 모두 캐시에 존재; 실제 재로딩 전 |

Mac 조사: macOS 26.5.2, M1 Pro 14코어 GPU, RAM 16GB, 가용 약 50GiB, Python 3.14.6, Apple clang 21; Steam KSP 1.12.5 x86_64, 설치 폴더 약 13GiB. 기존 CKAN 내보내기에는 kRPC v0.5.4, RSS 텍스처 8192 v18.6.1, FAR 0.16.1.2, RP-1 v4.2.0.0, RSSVE-LR v2.2.1 명시. 실제 활성 버전과 동작은 추가 확인 필요.

추가 실측: 0.29.2 서버를 localhost UDP 8800에서 시작한 뒤 소켓과 설정을 확인하고 정상 종료했다. 클라이언트 핸드셰이크는 미검증이다. RSS 지구 설정 파일의 반지름은 6,371,000 m이며, 게임 내 실제 물리 값은 미측정이다.

Sandbox 실험: Python, C++ 및 C(C++ 브리지)에서 kRPC 서버 연결 성공. 엔진 미점화에서 세 언어 모두 스로틀 명령 0.1, 복원 0을 확인했다. 기체는 First Orbit Tutorial Rocket이며 항전장비 허용 50t 대비 약 51.863t이라 제어 잠금 경고가 떴다. 엔진 가동, 이륙, 궤도 비행 및 자체 제어기 성능은 확인하지 않았다.
