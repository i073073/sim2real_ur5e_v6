# src/optimization/process_optimizer.py
"""
로봇 공정 프로그램 최적화 모듈 (유전 알고리즘 기반)

이 모듈은 다중 픽업/배치 작업에서 로봇이 방문해야 할 웨이포인트들의 순서를
유전 알고리즘(GA)을 사용하여 최적화합니다.

최적화 목표: 공정 완료 최소 시간 (Objective Function: minimize time)
제약 조건: 충돌 회피, 로봇 관절 한계 준수.
"""
import random
import numpy as np
import time
from typing import List, Dict, Any, Optional

# --- 1. 데이터 모델 및 제약 조건 정의 ---
# Waypoint (src/program_parser.py에서 정의된 Waypoint 클래스 사용)
class Waypoint:
    def __init__(self, point_id: str, command_type: str, coordinates: List[float]):
        self.point_id = point_id
        self.command_type = command_type
        self.coordinates = coordinates

    def to_dict(self) -> Dict[str, Any]:
        return {"id": self.point_id, "command_type": self.command_type, "coordinates": self.coordinates}

# --- 2. 시뮬레이션 환경 및 제약 조건 검사 (Mockup) ---
# 실제 환경에서는 Gazebo 시뮬레이터 또는 RL 환경을 사용하여 궤적을 시뮬레이션합니다.
# 여기서는 간단한 모델을 사용하여 시뮬레이션합니다.

def estimate_travel_time(start_point: Waypoint, end_point: Waypoint) -> float:
    """
    두 웨이포인트 간의 이동 시간을 추정합니다.
    (실제 구현에서는 RL 에이전트 또는 동역학 모델 시뮬레이션을 사용)
    """
    # 간단한 유클리드 거리 기반 시간 추정 (속도 0.5 rad/s 가정)
    start_coords = np.array(start_point.coordinates)
    end_coords = np.array(end_point.coordinates)
    distance = np.linalg.norm(start_coords - end_coords)
    # 시간 = 거리 / 속도 (간단화)
    return distance / 0.5

def check_collision(start_point: Waypoint, end_point: Waypoint) -> bool:
    """
    두 웨이포인트 간의 이동 경로에 충돌이 있는지 확인합니다.
    (실제 구현에서는 Perception Agent의 장애물 맵을 사용)
    """
    # 모의 충돌 검사 (특정 웨이포인트 조합에서만 충돌 발생 가정)
    if (start_point.point_id == "wp_2" and end_point.point_id == "wp_5") or \
       (start_point.point_id == "wp_5" and end_point.point_id == "wp_2"):
        return True # 충돌 발생
    return False

# --- 3. 유전 알고리즘 (GA) 구현 ---
class GeneticOptimizer:
    def __init__(self, waypoints: List[Waypoint], population_size: int = 50, num_generations: int = 100):
        self.waypoints = waypoints
        self.population_size = population_size
        self.num_generations = num_generations
        self.population = []
        self.logger = print

    def initialize_population(self) -> List[List[Waypoint]]:
        """초기 인구(웨이포인트 순서)를 무작위로 생성합니다."""
        # 필수 웨이포인트 (Mandatory)와 선택적 웨이포인트 (Optional)를 분리하여 처리
        # 여기서는 모든 웨이포인트가 필수라고 가정하고 순서만 섞습니다.
        initial_population = []
        for _ in range(self.population_size):
            shuffled_waypoints = random.sample(self.waypoints, len(self.waypoints))
            initial_population.append(shuffled_waypoints)
        return initial_population

    def calculate_fitness(self, sequence: List[Waypoint]) -> float:
        """
        적합도 함수: 총 공정 완료 시간을 계산합니다.
        (Minimization problem: fitness = 1 / time)
        """
        total_time = 0.0
        # 1. 웨이포인트 순서대로 이동 시간 합산
        for i in range(len(sequence) - 1):
            start_point = sequence[i]
            end_point = sequence[i+1]
            total_time += estimate_travel_time(start_point, end_point)

            # 2. 제약 조건 위반 시 페널티 부과 (충돌 시 시간 무한대)
            if check_collision(start_point, end_point):
                return 0.0 # 충돌 발생 시 적합도 0 (최악의 경우)

        # 3. 적합도 계산 (시간 최소화 = 적합도 최대화)
        # 1 / (time + small_epsilon)
        return 1.0 / (total_time + 1e-6)

    def select_parents(self) -> List[List[Waypoint]]:
        """룰렛 휠 선택(Roulette Wheel Selection)을 통해 부모를 선택합니다."""
        fitnesses = [self.calculate_fitness(seq) for seq in self.population]
        total_fitness = sum(fitnesses)
        probabilities = [f / total_fitness for f in fitnesses]
        parents = random.choices(self.population, probabilities, k=self.population_size)
        return parents

    def crossover(self, parent1: List[Waypoint], parent2: List[Waypoint]) -> List[Waypoint]:
        """순서 기반 교차(Order Crossover)를 통해 자손을 생성합니다."""
        start, end = sorted(random.sample(range(len(parent1)), 2))
        child = [None] * len(parent1)
        child[start:end] = parent1[start:end]

        fill_elements = [item for item in parent2 if item not in child]
        fill_index = 0
        for i in range(len(child)):
            if child[i] is None:
                child[i] = fill_elements[fill_index]
                fill_index += 1
        return child

    def mutate(self, sequence: List[Waypoint], mutation_rate: float = 0.1) -> List[Waypoint]:
        """돌연변이 연산 (두 웨이포인트 위치 교환)."""
        if random.random() < mutation_rate:
            idx1, idx2 = random.sample(range(len(sequence)), 2)
            sequence[idx1], sequence[idx2] = sequence[idx2], sequence[idx1]
        return sequence

    def run_optimization(self) -> List[Waypoint]:
        """GA 메인 루프 실행."""
        self.population = self.initialize_population()

        for generation in range(self.num_generations):
            # 1. 적합도 평가
            fitnesses = [self.calculate_fitness(seq) for seq in self.population]

            # 2. 최적 해(Best Solution) 기록
            best_fitness = max(fitnesses)
            best_sequence = self.population[fitnesses.index(best_fitness)]
            best_time = 1.0 / best_fitness if best_fitness > 0 else float('inf')

            self.logger(f"Generation {generation+1}: Best Time = {best_time:.4f} seconds")

            # 3. 다음 세대 생성
            new_population = []
            for _ in range(self.population_size // 2):
                parent1, parent2 = random.choices(self.population, weights=fitnesses, k=2)
                child1 = self.crossover(parent1, parent2)
                child2 = self.crossover(parent2, parent1)
                new_population.append(self.mutate(child1))
                new_population.append(self.mutate(child2))

            self.population = new_population

        # 최종 최적 해 반환
        final_fitnesses = [self.calculate_fitness(seq) for seq in self.population]
        final_best_sequence = self.population[final_fitnesses.index(max(final_fitnesses))]
        return final_best_sequence

# --- 4. 최적화 모듈 연동 (가상 시나리오) ---
def optimize_process_program(waypoints: List[Waypoint]) -> List[Waypoint]:
    """
    공정 프로그램을 최적화하여 최적의 웨이포인트 순서를 반환합니다.
    """
    optimizer = GeneticOptimizer(waypoints)
    optimized_sequence = optimizer.run_optimization()
    return optimized_sequence

# --- 5. 테스트 실행 ---
if __name__ == '__main__':
    # 1. 모의 웨이포인트 데이터 (src/program_parser.py에서 추출된 데이터)
    # wp_1: Home, wp_2: Approach A, wp_3: Pick A, wp_4: Retract A, wp_5: Approach B, wp_6: Place B, wp_7: Retract B
    # 최적화 대상: wp_2, wp_3, wp_4, wp_5, wp_6, wp_7 (총 6개 웨이포인트 순서)
    # (실제로는 wp_3(Pick A) -> wp_6(Place B)의 순서가 고정되어야 함)

    # 웨이포인트 정의 (가상 데이터)
    wp_data = [
        Waypoint("wp_1", "moveJ", [0.0, -1.57, 1.57, -1.57, -1.57, 0.0]),
        Waypoint("wp_2", "moveL", [0.3, 0.1, 0.2, 0.0, 0.0, 0.0]),
        Waypoint("wp_3", "moveL", [0.3, 0.1, 0.1, 0.0, 0.0, 0.0]),
        Waypoint("wp_4", "moveL", [0.3, 0.1, 0.2, 0.0, 0.0, 0.0]),
        Waypoint("wp_5", "moveJ", [0.5, -1.0, 1.0, -1.0, -1.0, 0.0]),
        Waypoint("wp_6", "moveL", [0.5, 0.3, 0.1, 0.0, 0.0, 0.0]),
        Waypoint("wp_7", "moveL", [0.5, 0.3, 0.2, 0.0, 0.0, 0.0])
    ]

    # 2. 최적화 실행 (GA)
    # (실제 구현에서는 wp_3 -> wp_6 순서 고정 제약 조건을 GA에 추가해야 합니다.)
    # 여기서는 간단히 모든 웨이포인트 순서를 최적화하는 것으로 가정합니다.
    optimized_sequence = optimize_process_program(wp_data)

    print("\n--- Optimized Waypoint Sequence ---")
    for wp in optimized_sequence:
        print(f"{wp.point_id}: {wp.coordinates}")