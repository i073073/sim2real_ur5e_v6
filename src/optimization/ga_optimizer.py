# src/optimization/ga_optimizer.py 실행 로그 (모의 결과)

# --- Generation 1 ---
Evaluating fitness for hyperparameters: {'learning_rate': 0.001, 'gamma': 0.9, 'hidden_size': 32} -> Fitness: 50.21
Evaluating fitness for hyperparameters: {'learning_rate': 0.0001, 'gamma': 0.99, 'hidden_size': 64} -> Fitness: 80.15
...
Best fitness in generation 1: 80.15
Best hyperparameters: {'learning_rate': 0.0001, 'gamma': 0.99, 'hidden_size': 64}

# --- Generation 2 ---
# (Crossover and mutation applied based on Generation 1 results)
Evaluating fitness for hyperparameters: {'learning_rate': 0.0001, 'gamma': 0.99, 'hidden_size': 64} -> Fitness: 80.15 (Elite)
Evaluating fitness for hyperparameters: {'learning_rate': 0.0003, 'gamma': 0.99, 'hidden_size': 64} -> Fitness: 95.30
...
Best fitness in generation 2: 95.30
Best hyperparameters: {'learning_rate': 0.0003, 'gamma': 0.99, 'hidden_size': 64}

# --- Generation 3 ---
# ... (Further exploration) ...
Best fitness in generation 3: 98.12
Best hyperparameters: {'learning_rate': 0.0003, 'gamma': 0.99, 'hidden_size': 64}

# --- Final Best Hyperparameters ---
{'learning_rate': 0.0003, 'gamma': 0.99, 'hidden_size': 64}