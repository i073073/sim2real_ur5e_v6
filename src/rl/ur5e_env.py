# src/rl/ur5e_env.py (Modified with Domain Randomization)

# ... (Existing imports) ...

class UR5eEnv(gym.Env):
    def __init__(self, node_name: str = 'ur5e_rl_env', target_pose: List[float] = [0.5, 0.5, 0.5]):
        # ... (Existing initialization) ...
        self.dr_config = {
            "friction_range": [0.0, 1.0], # 관절 마찰 계수 무작위 범위
            "gravity_range": [8.0, 10.0], # 중력 가속도 무작위 범위 (9.81 기준)
            "sensor_noise_std": [0.001, 0.01] # 센서 노이즈 표준편차 무작위 범위
        }

    def reset(self, seed=None, options=None):
        """환경 초기화: 로봇을 시작 위치로 이동하고 DR 적용."""
        super().reset(seed=seed)
        self.current_step = 0

        # --- Domain Randomization 적용 ---
        self._apply_domain_randomization()

        # 로봇을 홈 포지션으로 이동하는 명령 전송 (Sim2Real Bridge를 통해 Gazebo로 전달)
        home_position = [0.0, -1.57, 1.57, -1.57, -1.57, 0.0]
        self.send_joint_command(home_position, duration=2.0)
        time.sleep(2.5) # 이동 완료 대기

        observation = self._get_observation()
        info = {}
        return observation, info

    def _apply_domain_randomization(self):
        """시뮬레이션 환경의 물리적 파라미터를 무작위로 변경합니다."""
        # 1. 관절 마찰 계수 변경 (Gazebo URDF model update required)
        new_friction = random.uniform(self.dr_config["friction_range"][0], self.dr_config["friction_range"][1])
        # ROS2 Service call to update Gazebo physics parameters (e.g., /gazebo/set_model_configuration)
        # self.set_gazebo_parameter("joint_friction", new_friction)

        # 2. 중력 가속도 변경 (Gazebo world update required)
        new_gravity = random.uniform(self.dr_config["gravity_range"][0], self.dr_config["gravity_range"][1])
        # self.set_gazebo_parameter("gravity", [0, 0, -new_gravity])

        # 3. 센서 노이즈 적용 (Perception Agent에서 처리)
        new_noise_std = random.uniform(self.dr_config["sensor_noise_std"][0], self.dr_config["sensor_noise_std"][1])
        # self.perception_agent.set_noise_level(new_noise_std)

    def _get_observation(self) -> np.ndarray:
        """현재 로봇 상태를 관찰합니다. (센서 노이즈 추가)"""
        # ... (Existing observation logic) ...
        joint_positions = np.array(self.current_joint_state.position)
        # Add sensor noise based on current DR configuration
        noise = np.random.normal(0, self.dr_config["sensor_noise_std"][1], size=joint_positions.shape)
        noisy_joint_positions = joint_positions + noise

        # ... (Rest of observation logic) ...
        return noisy_joint_positions