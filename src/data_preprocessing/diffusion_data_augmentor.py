# src/data_preprocessing/diffusion_data_augmentor.py
import torch
import torch.nn as nn
import numpy as np
import json
from typing import List, Dict, Any

# Pydantic 모델 임포트
from models.robot_state import RobotState

# --- 1. Diffusion Model 아키텍처 (Mockup) ---
class DiffusionModel(nn.Module):
    """
    Sim2Real Gap을 줄이기 위한 데이터 증강용 Diffusion Model (Mockup).
    시뮬레이션 데이터에 실제 센서 노이즈 특성을 주입합니다.
    """
    def __init__(self, data_dim: int):
        super(DiffusionModel, self).__init__()
        # U-Net 기반 아키텍처 (노이즈 예측)
        self.net = nn.Sequential(
            nn.Linear(data_dim, 128), nn.ReLU(),
            nn.Linear(128, 128), nn.ReLU(),
            nn.Linear(128, data_dim)
        )

    def forward(self, x, t):
        """t 시점의 데이터 x에 노이즈를 예측합니다."""
        # Mockup: 노이즈 예측 로직
        return self.net(x)

# --- 2. 데이터 증강 파이프라인 ---
class DataAugmentor:
    """
    Sim2Real Gap 분석 결과를 바탕으로 데이터 증강을 수행하는 모듈.
    """
    def __init__(self, diffusion_model_path: str):
        self.diffusion_model = DiffusionModel(data_dim=3) # Force data dimension (fx, fy, fz)
        # self.diffusion_model.load_state_dict(torch.load(diffusion_model_path)) # 학습된 모델 로드

    def augment_data(self, sim_state: RobotState) -> RobotState:
        """
        시뮬레이션 상태 데이터에 실제 로봇의 노이즈 특성을 주입합니다.
        :param sim_state: 시뮬레이션에서 생성된 RobotState.
        :return: 노이즈가 추가된 RobotState.
        """
        # 1. 시뮬레이션 힘/토크 데이터 추출
        sim_force = np.array(sim_state.actual_tcp_force[:3])

        # 2. Diffusion Model을 사용하여 노이즈 생성 (Mockup)
        # (실제 구현: Diffusion Model을 사용하여 노이즈를 예측하고 sim_force에 추가)
        noise = np.random.normal(0, 0.5, size=3) # Mockup noise (평균 0, 표준편차 0.5)

        # 3. 노이즈 적용 및 새로운 RobotState 생성
        augmented_force = sim_force + noise
        augmented_state = RobotState(**sim_state.model_dump())
        augmented_state.actual_tcp_force = augmented_force.tolist()

        return augmented_state

# --- 메인 실행 ---
if __name__ == "__main__":
    # 1. 데이터 증강기 인스턴스화
    augmentor = DataAugmentor(diffusion_model_path="models/force_diffusion_model.pth")

    # 2. 시뮬레이션 데이터 (Mockup)
    sim_state = RobotState(
        timestamp=time.time(),
        actual_joint_positions=[0.0, -1.57, 1.57, -1.57, -1.57, 0.0],
        actual_joint_velocities=[0.0] * 6,
        actual_tool_pose=[0.0, -0.817, 0.13, 0.0, 0.0, 0.0],
        actual_tool_speed=[0.0] * 6,
        actual_tcp_force=[0.0, 0.0, 0.0], # 시뮬레이션 초기값 (노이즈 없음)
        safety_status=0
    )

    # 3. 데이터 증강 실행
    augmented_state = augmentor.augment_data(sim_state)
    print("--- Augmented Robot State (with realistic noise) ---")
    print(augmented_state.model_dump_json(indent=2))