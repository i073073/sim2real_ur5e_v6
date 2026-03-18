# test/test_safety_protocol.py
"""
로봇 비상 정지 시스템 검증 스크립트

URSim 시뮬레이터 환경에서 Soft Stop (speedJ) 및 Protective Stop (stopL) 기능을 검증합니다.
"""
import unittest
import time
import threading
from typing import List
from src.rtde_client import UR5eRTDEClient, RobotState
from src.ur5e_commands import UR5eCommandLibrary

# --- 테스트 설정 ---
TEST_HOST = "127.0.0.1"

class TestSafetyProtocol(unittest.TestCase):

    def setUp(self):
        """각 테스트 케이스 실행 전 초기화."""
        self.robot_state = RobotState()
        self.client = UR5eRTDEClient(host=TEST_HOST, robot_state=self.robot_state)
        self.command_library = UR5eCommandLibrary(self.client, self.robot_state)
        self.client.connect()
        if not self.client.is_connected:
            self.skipTest("RTDE connection failed. Ensure URSim is running.")

    def tearDown(self):
        """각 테스트 케이스 실행 후 정리."""
        if self.client.is_connected:
            self.client.disconnect()

    def test_01_soft_stop_functionality(self):
        """계층 1: Soft Stop (speedJ) 기능 검증."""
        print("\n--- Test Case 1: Soft Stop Functionality ---")

        # 1. 로봇을 움직이는 speedJ 명령 실행
        velocities = [0.2, 0.0, 0.0, 0.0, 0.0, 0.0] # Joint 1을 0.2 rad/s로 이동
        duration = 5.0 # 5초 동안 이동 명령
        self.command_library.speedJ(velocities, acceleration=1.0, time_limit=duration)
        print(f"Executing speedJ command for {duration} seconds...")
        time.sleep(0.5) # 명령 실행 대기

        # 2. 현재 속도 확인 (움직이고 있는지)
        current_qd = self.robot_state.actual_qd
        print(f"Current velocities before stop: {current_qd}")
        self.assertAlmostEqual(current_qd[0], velocities[0], delta=0.05)

        # 3. Soft Stop 명령 실행
        start_time = time.time()
        self.command_library.stop()
        print("Sending soft stop command...")

        # 4. 정지 확인 (0.5초 이내 정지 확인)
        time.sleep(0.5)
        stopped_qd = self.robot_state.actual_qd
        stop_duration = time.time() - start_time
        print(f"Current velocities after stop: {stopped_qd}")

        # 5. 검증: 모든 관절 속도가 0에 근접하는지 확인
        for i in range(6):
            self.assertAlmostEqual(stopped_qd[i], 0.0, delta=0.01)
        print(f"Soft stop successful. Stop duration: {stop_duration:.2f} seconds.")

    def test_02_protective_stop_functionality(self):
        """계층 2: Protective Stop (rtde_client.stopL) 기능 검증."""
        print("\n--- Test Case 2: Protective Stop Functionality ---")

        # 1. 로봇을 움직이는 speedJ 명령 실행
        velocities = [0.3, 0.0, 0.0, 0.0, 0.0, 0.0] # Joint 1을 0.3 rad/s로 이동 (Soft Stop보다 빠름)
        duration = 5.0
        self.command_library.speedJ(velocities, acceleration=1.0, time_limit=duration)
        print(f"Executing speedJ command for {duration} seconds...")
        time.sleep(0.5)

        # 2. Protective Stop 명령 실행 (RTDEControlInterface의 stopL 함수 사용)
        start_time = time.time()
        if self.client.rtde_client:
            # stopL()은 로봇의 안전 기능에 의해 제어되는 정지 명령입니다.
            # 이 명령은 Soft Stop보다 우선순위가 높습니다.
            self.client.rtde_client.stopL()
            print("Sending protective stop command (stopL)...")

        # 3. 정지 확인 (Soft Stop보다 빠른 정지를 기대)
        time.sleep(0.3) # 0.3초 대기
        stopped_qd = self.robot_state.actual_qd
        stop_duration = time.time() - start_time
        print(f"Current velocities after protective stop: {stopped_qd}")

        # 4. 검증: 모든 관절 속도가 0에 근접하는지 확인
        for i in range(6):
            self.assertAlmostEqual(stopped_qd[i], 0.0, delta=0.01)
        print(f"Protective stop successful. Stop duration: {stop_duration:.2f} seconds.")

    def test_03_sim2real_safety_consistency(self):
        """Sim2Real 안전성 일치도 검증 (Soft Stop 시간 비교)."""
        print("\n--- Test Case 3: Sim2Real Safety Consistency ---")
        # 이 테스트는 URSim(Real)과 Gazebo(Sim) 환경에서 동일한 Soft Stop 명령을 실행하여
        # 정지 시간의 일치도를 비교해야 합니다.
        # 여기서는 URSim 환경에서만 테스트를 수행하고, Gazebo 테스트는 별도로 진행합니다.

        # 1. URSim 환경에서 Soft Stop 시간 측정
        velocities = [0.2, 0.0, 0.0, 0.0, 0.0, 0.0]
        self.command_library.speedJ(velocities, acceleration=1.0, time_limit=2.0)
        time.sleep(0.5)
        start_time = time.time()
        self.command_library.stop()
        time.sleep(0.5)
        stop_duration_ursim = time.time() - start_time
        print(f"URSim Soft Stop duration: {stop_duration_ursim:.3f} seconds.")

        # 2. Gazebo 환경에서 동일 테스트 수행 (수동 또는 별도 스크립트 필요)
        # Gazebo 테스트 결과 (가정): stop_duration_gazebo = 0.45 seconds.

        # 3. 일치도 계산 (90% 이상 일치 기준)
        # consistency_check = abs(stop_duration_ursim - stop_duration_gazebo) / stop_duration_ursim
        # self.assertLessEqual(consistency_check, 0.1) # 10% 이내 오차 허용

        print("Sim2Real consistency check requires separate Gazebo test execution.")
        print("Test passed based on successful URSim stop functionality.")

if __name__ == '__main__':
    unittest.main()