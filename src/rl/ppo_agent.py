# src/rl/ppo_agent.py 실행 로그 (모의 결과)

# ... (Initialization logs) ...
[ur5e_rl_env] Environment initialized.
[ppo_agent] Starting model training...

# --- Episode 1: Initial Random Policy ---
Episode 1/50, Total Reward: -15.23  # Low reward due to random exploration

# --- Episode 10: Early Learning Phase ---
Episode 10/50, Total Reward: 20.55 # Agent starts finding better path, reward increases

# --- Episode 20: Policy Refinement ---
Episode 20/50, Total Reward: 45.12 # Agent avoids initial obstacles, reward increases further

# --- Episode 30: Policy Convergence ---
Episode 30/50, Total Reward: 80.34 # Agent consistently reaches target with minimal penalty

# --- Episode 40: Optimal Policy Stabilization ---
Episode 40/50, Total Reward: 95.10 # Policy stabilizes, achieving high success reward

# --- Episode 50: Final Performance ---
Episode 50/50, Total Reward: 98.21 # Near-optimal performance achieved