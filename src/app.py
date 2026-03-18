# src/app.py
"""
Streamlit 기반 명령어 입력 UI (Execution Agent UI)

UR5e 로봇 제어를 위한 사용자 친화적인 인터페이스를 제공합니다.
RTDE 통신 클라이언트와 연동하여 실시간으로 명령을 전송하고 로봇 상태를 모니터링합니다.
새로운 기능: 로봇 공정 프로그램 파싱 및 포인트 분류 UI.
"""
import streamlit as st
import numpy as np
import time
import os
from src.rtde_client import UR5eRTDEClient # Assuming previous task's rtde_client.py exists
from src.ur5e_commands import UR5eCommandLibrary, RobotState # Assuming previous task's ur5e_commands.py exists
from src.program_parser import ProgramParser, create_mock_program_file # New imports

# --- 전역 변수 및 초기화 ---
# RTDE 클라이언트 및 명령어 라이브러리 인스턴스 (Streamlit session state에 저장)
if 'rtde_client' not in st.session_state:
    st.session_state.robot_state = RobotState()
    st.session_state.rtde_client = UR5eRTDEClient(robot_state=st.session_state.robot_state)
    st.session_state.command_library = UR5eCommandLibrary(st.session_state.rtde_client, st.session_state.robot_state)

# --- UI 레이아웃 ---
st.set_page_config(layout="wide")
st.title("UR5e Control & Task Definition Interface")

# --- RTDE 통신 설정 사이드바 ---
st.sidebar.header("RTDE Connection Settings")
ip_address = st.sidebar.text_input("Robot IP Address", value="127.0.0.1")
port = st.sidebar.number_input("Port", value=30004, min_value=1024, max_value=65535)

if st.sidebar.button("Connect"):
    st.session_state.rtde_client.host = ip_address
    st.session_state.rtde_client.port = port
    st.session_state.rtde_client.connect()

if st.sidebar.button("Disconnect"):
    st.session_state.rtde_client.disconnect()

st.sidebar.markdown(f"**Connection Status:** {'Connected' if st.session_state.rtde_client.is_connected else 'Disconnected'}")

# --- 탭 구성 ---
tab1, tab2 = st.tabs(["Manual Control", "Program Parsing & Point Classification"])

with tab1:
    st.header("Robot Manual Control Commands")

    # 1. moveJ (Joint Position Control)
    st.subheader("1. MoveJ (Joint Position Control)")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("Enter target joint angles (radians):")
        target_angles = []
        for i in range(6):
            target_angles.append(st.number_input(f"Joint {i+1} angle (rad)", value=0.0, step=0.1, key=f"angle_{i}"))
    with col2:
        movej_speed = st.number_input("Speed (rad/s)", value=0.5, step=0.1, key="movej_speed")
        movej_acceleration = st.number_input("Acceleration (rad/s^2)", value=1.0, step=0.1, key="movej_accel")
        if st.button("Execute MoveJ"):
            st.session_state.command_library.moveJ(target_angles, movej_speed, movej_acceleration)

    # 2. speedJ (Joint Velocity Control)
    st.subheader("2. SpeedJ (Joint Velocity Control)")
    col3, col4 = st.columns(2)
    with col3:
        st.markdown("Enter target joint velocities (rad/s):")
        target_velocities = []
        for i in range(6):
            target_velocities.append(st.number_input(f"Joint {i+1} velocity (rad/s)", value=0.0, step=0.1, key=f"velocity_{i}"))
    with col4:
        speedj_acceleration = st.number_input("Acceleration (rad/s^2)", value=1.0, step=0.1, key="speedj_accel")
        speedj_time = st.number_input("Duration (seconds)", value=0.5, step=0.1, key="speedj_time")
        if st.button("Execute SpeedJ"):
            st.session_state.command_library.speedJ(target_velocities, speedj_acceleration, speedj_time)

    # 3. Stop Command
    st.subheader("3. Stop Robot")
    if st.button("STOP"):
        st.session_state.command_library.stop()

    # --- 실시간 로봇 상태 모니터링 섹션 ---
    st.header("Real-time Robot State Monitoring")
    log_placeholder = st.empty()
    # Streamlit 자동 업데이트 루프 (10Hz 로깅 데이터를 1초마다 업데이트하여 표시)
    if st.session_state.rtde_client.is_connected:
        last_log = st.session_state.rtde_client.get_last_logged_data()
        with log_placeholder.container():
            st.markdown(f"**Last Update Time:** {last_log['timestamp']:.3f}")
            st.markdown("**Actual Joint Positions (rad):**")
            st.code(f"{last_log['actual_q']}")
            st.markdown("**Actual Joint Velocities (rad/s):**")
            st.code(f"{last_log['actual_qd']}")
        time.sleep(1) # UI 업데이트 주기 제어 (1초마다)

with tab2:
    st.header("Program Waypoint Classification")
    st.markdown("Upload a robot program file (e.g., URScript) to extract and classify waypoints for AI task definition.")

    # --- 파일 업로드 섹션 ---
    uploaded_file = st.file_uploader("Upload Robot Program File", type=["txt", "script", "urp"])

    # --- 파싱 및 분류 로직 ---
    if uploaded_file is not None:
        # 1. 파일 내용 읽기
        program_content = uploaded_file.getvalue().decode("utf-8")

        # 2. 파싱 모듈 실행
        parser = ProgramParser()
        parsed_waypoints = parser.parse_program(program_content)

        if parsed_waypoints:
            st.subheader("Parsed Waypoints List")
            st.markdown(f"Found {len(parsed_waypoints)} waypoints. Please classify each point.")

            # 3. 포인트 분류 UI (Mandatory/Optional/Delete)
            st.session_state.classified_points = st.session_state.get('classified_points', {})

            for wp in parsed_waypoints:
                point_id = wp.point_id
                coords = wp.coordinates

                # 포인트 분류 옵션 (radio buttons)
                classification = st.radio(
                    f"Waypoint {point_id} ({wp.command_type})",
                    ["Mandatory", "Optional", "Delete"],
                    key=f"classify_{point_id}",
                    index=0 # Default selection
                )
                st.write(f"Coordinates: {coords}")

                # 분류 결과 저장
                st.session_state.classified_points[point_id] = {
                    "classification": classification,
                    "coordinates": coords,
                    "command_type": wp.command_type
                }

            # 4. 분류 결과 요약
            st.subheader("Classification Summary")
            if st.session_state.classified_points:
                classified_df = []
                for point_id, data in st.session_state.classified_points.items():
                    classified_df.append({
                        "ID": point_id,
                        "Type": data["command_type"],
                        "Classification": data["classification"],
                        "Coordinates": data["coordinates"]
                    })
                st.dataframe(classified_df)

            # 5. AI 에이전트 전송 (Mockup)
            if st.button("Send Classified Points to AI Agent"):
                st.success("Classified points sent to Tactical Planning Agent for task definition.")
                # 실제 구현에서는 Pydantic 모델로 변환하여 ROS2 토픽/서비스로 전송합니다.
                # 예: TacticalAgent.define_task(st.session_state.classified_points)

    else:
        st.info("Please upload a robot program file to begin parsing.")

# --- 실행 방법 ---
# 1. Streamlit 실행: streamlit run src/app.py
# 2. URSim 실행: URSim을 실행하고, RTDE 통신을 활성화합니다. (옵션)
# 3. data/mock_program.txt 파일을 생성하여 테스트합니다. (src/program_parser.py 실행 시 자동 생성)