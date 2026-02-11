import krpc
from Vehicles import N1SJ, N2SJ
from Missions.launch_to_orbit import run_launch

def main():
    try:
        # 1. kRPC 서버 연결
        print("kRPC 서버에 연결 중...")
        conn = krpc.connect(name='LNS_J_Automation')
        
        # 2. 로켓 선택 (N1S-J 또는 N2S-J)
        # 상황에 맞게 로켓 객체 생성
        rocket = N1SJ(conn)
        print(f"선택된 로켓: {rocket.name}")
        
        # 3. 미션 실행
        run_launch(rocket, target_altitude=100000)
        
    except ConnectionRefusedError:
        print("오류: kRPC 서버가 실행 중이지 않습니다. KSP에서 서버를 켜주세요.")
    except Exception as e:
        print(f"오류 발생: {e}")

if __name__ == "__main__":
    main()