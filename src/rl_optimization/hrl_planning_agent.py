# src/rl_optimization/hrl_planning_agent.py
import numpy as np
import gym
from gym import spaces
from typing import List, Dict, Any

# Pydantic 모델 및 RL 환경 임포트
from models.robot_state import RobotState
from rl_optimization.ur5e_rl_environment import UR5eRLEnvironment

# --- 1. HRL 환경 정의 (고수준 목표 포함) ---
class HRLPlanningEnvironment(UR5eRLEnvironment):
    """
    고수준 목표(subgoal)를 입력받아 저수준 행동을 학습하는 HRL 환경.
    """
    def __init__(self, simulator_config_path: str):
        super(HRLPlanningEnvironment, self).__init__(simulator_config_path, target_pose=[0.0]*6) # 초기 목표는 무의미한 값으로 설정
        # 상태 공간 확장: 고수준 목표(subgoal)를 포함
        # [joint_pos_1..6, joint_vel_1..6, tcp_pose_x..z, tcp_force_x..z, subgoal_pose_x..z] = 21 + 6 = 27 dim
        self.observation_space = spaces.Box(low=-np.inf, high=np.inf, shape=(27,), dtype=np.float32)
        self.subgoal_pose = np.array([0.0] * 6)

    def set_subgoal(self, subgoal_pose: List[float]):
        """Orchestrator Agent로부터 고수준 목표를 수신합니다."""
        self.subgoal_pose = np.array(subgoal_pose)
        self.target_pose = self.subgoal_pose # 저수준 정책의 목표를 고수준 목표로 설정

    def _get_observation(self, state: RobotState) -> np.ndarray:
        """Pydantic RobotState와 고수준 목표를 RL 관측 벡터로 변환합니다."""
        obs = np.concatenate([
            state.actual_joint_positions,
            state.actual_joint_velocities,
            state.actual_tool_pose,
            state.actual_tcp_force[:3],
            self.subgoal_pose # 고수준 목표 추가
        ])
        return obs

    def _calculate_reward(self, state: RobotState) -> float:
        """
        저수준 정책 보상 함수: 목표 도달 + 안전성.
        고수준 정책 보상 함수: 저수준 정책의 목표 도달 여부 + 전체 임무 완료.
        """
        # 저수준 정책 보상: 목표 위치 도달 보상 + 안전성 페널티
        tcp_position = np.array(state.actual_tool_pose[:3])
        distance_error = np.linalg.norm(tcp_position - self.subgoal_pose[:3])
        reward_position = -distance_error * 10.0

        tcp_force = np.array(state.actual_tcp_force[:3])
        force_magnitude = np.linalg.norm(tcp_force)
        force_penalty = 0.0
        if force_magnitude > 5.0:
            force_penalty = -100.0

        return reward_position + force_penalty

# --- 2. HRL 기반 Planning Agent 워크플로우 ---
def run_hrl_workflow(orchestrator_goals: List[Dict[str, Any]]):
    """Orchestrator Agent와 Planning Agent의 HRL 기반 협업 워크플로우."""
    env = HRLPlanningEnvironment("config/ur5e_settings.yaml")
    # low_level_policy = PPO.load("models/hrl_low_level_policy.pth") # 학습된 저수준 정책 로드

    for goal in orchestrator_goals:
        print(f"\n[Orchestrator] Setting high-level goal: {goal['name']}")
        # 1. Orchestrator Agent가 Pydantic RobotCommand를 생성 (subgoal)
        subgoal_pose = goal['end_pose']
        env.set_subgoal(subgoal_pose)

        # 2. Planning Agent (low-level policy) 실행
        obs = env.reset()
        done = False
        while not done:
            # action = low_level_policy.predict(obs, deterministic=True)[0] # 저수준 정책으로 행동 선택
            action = np.random.uniform(-0.5, 0.5, size=6) # Mockup action
            obs, reward, done, info = env.step(action)

        print(f"[Planning Agent] Subgoal '{goal['name']}' reached.")

# --- 메인 실행 ---
if __name__ == "__main__":
    # Orchestrator Agent가 정의한 Pick and Place 임무 목표
    process_goals = [
        {"name": "Move to Pick Position", "end_pose": [0.5, 0.5, 0.2, 0.0, 0.0, 0.0]},
        {"name": "Move to Place Position", "end_pose": [-0.5, 0.5, 0.2, 0.0, 0.0, 0.0]}
    ]
    run_hrl_workflow(process_goals)