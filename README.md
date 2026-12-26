# feature/aerosim-launch

kRPC 발사 시험 스크립트입니다.

- `launch.py`: 기본 발사 시험
- `launch_with_diagnostics.py`: 주 엔진 점화 실패를 함께 확인하는 발사 시험
- `countdown.aiff`: 발사 전 카운트다운 음성

KSP에서 기체를 발사대에 올리고 kRPC 서버를 켠 뒤 실행합니다.

```sh
python3 launch.py
python3 launch_with_diagnostics.py
```
