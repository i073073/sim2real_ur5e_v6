# src/process_generation/program_generator.py
"""
최적화된 웨이포인트 시퀀스를 실행 가능한 로봇 명령으로 변환하는 모듈.
Tactical Planning Agent의 핵심 기능입니다.
"""
from typing import List, Dict, Any
from src.communication.execution_models import RobotCommand # Pydantic model from context

# Waypoint 클래스 (src/optimization/process_optimizer.py에서 정의)
class Waypoint:
    def __init__(self, point_id: str, command_type: str, coordinates: List[float]):
        self.point_id = point_id
        self.command_type = command_type
        self.coordinates = coordinates

class OptimizedProgramGenerator:
    def __init__(self):
        self.logger = print

    def generate_commands_from_sequence(self, optimized_sequence: List[Waypoint]) -> List[RobotCommand]:
        """
        최적화된 웨이포인트 시퀀스를 Pydantic RobotCommand 목록으로 변환합니다.
        :param optimized_sequence: GA에 의해 최적화된 웨이포인트 순서.
        :return: 실행 제어 에이전트가 사용할 RobotCommand 목록.
        """
        commands: List[RobotCommand] = []
        for i, wp in enumerate(optimized_sequence):
            # 1. 웨이포인트 유형에 따른 RobotCommand 생성
            if wp.command_type == "moveJ":
                command = RobotCommand(
                    command_type="move_to_joint_angles",
                    target_joint_angles=wp.coordinates,
                    speed=0.5, # 기본 속도 설정 (추후 RL/GA로 튜닝 가능)
                    command_id=f"cmd_{wp.point_id}"
                )
            elif wp.command_type == "moveL":
                command = RobotCommand(
                    command_type="move_to_pose",
                    target_pose=wp.coordinates,
                    speed=0.25, # 기본 속도 설정 (추후 RL/GA로 튜닝 가능)
                    command_id=f"cmd_{wp.point_id}"
                )
            else:
                self.logger(f"Unknown command type: {wp.command_type}")
                continue

            commands.append(command)

            # 2. 그리퍼 제어 명령 추가 (픽업/배치 웨이포인트에 따라)
            if wp.point_id == "wp_3": # Pick position
                commands.append(RobotCommand(command_type="gripper_control", gripper_action="close", command_id=f"cmd_{wp.point_id}_grasp"))
            elif wp.point_id == "wp_6": # Place position
                commands.append(RobotCommand(command_type="gripper_control", gripper_action="open", command_id=f"cmd_{wp.point_id}_release"))

        return commands

# --- 테스트 실행 ---
if __name__ == '__main__':
    # 1. GA 최적화 (가상 시나리오)
    # (실제로는 src/optimization/process_optimizer.py를 통해 최적화된 시퀀스를 가져옵니다.)
    # 여기서는 임의의 최적화된 시퀀스를 가정합니다.
    wp_data = [
        Waypoint("wp_1", "moveJ", [0.0, -1.57, 1.57, -1.57, -1.57, 0.0]),
        Waypoint("wp_2", "moveL", [0.3, 0.1, 0.2, 0.0, 0.0, 0.0]),
        Waypoint("wp_3", "moveL", [0.3, 0.1, 0.1, 0.0, 0.0, 0.0]),
        Waypoint("wp_4", "moveL", [0.3, 0.1, 0.2, 0.0, 0.0, 0.0]),
        Waypoint("wp_5", "moveJ", [0.5, -1.0, 1.0, -1.0, -1.0, 0.0]),
        Waypoint("wp_6", "moveL", [0.5, 0.3, 0.1, 0.0, 0.0, 0.0]),
        Waypoint("wp_7", "moveL", [0.5, 0.3, 0.2, 0.0, 0.0, 0.0])
    ]
    # 최적화된 시퀀스 (가정): wp_1 -> wp_2 -> wp_3 -> wp_4 -> wp_5 -> wp_6 -> wp_7 (순서 변경 없음 가정)

    # 2. 프로그램 생성 모듈 실행
    program_generator = OptimizedProgramGenerator()
    optimized_commands = program_generator.generate_commands_from_sequence(wp_data)

    print("\n--- Generated Robot Commands (Pydantic Model) ---")
    for cmd in optimized_commands:
        print(cmd.json(indent=2))