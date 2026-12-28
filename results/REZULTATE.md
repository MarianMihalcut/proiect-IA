# Rezultate experimente Connect Four

## 1. MCTS vs MCTS (50 / 200 / 1000 / 5000 simulări)

| Agent A | Agent B | Partide | Victorii A | Victorii B | Remize | Rata A (%) | Rata B (%) | Timp/mutare A (s) | Timp/mutare B (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MCTS(sim=50) | MCTS(sim=200) | 10 | 1 | 9 | 0 | 10.0 | 90.0 | 0.0042 | 0.0155 |
| MCTS(sim=50) | MCTS(sim=1000) | 10 | 1 | 9 | 0 | 10.0 | 90.0 | 0.0047 | 0.0768 |
| MCTS(sim=50) | MCTS(sim=5000) | 10 | 0 | 10 | 0 | 0.0 | 100.0 | 0.0043 | 0.4259 |
| MCTS(sim=200) | MCTS(sim=1000) | 10 | 1 | 9 | 0 | 10.0 | 90.0 | 0.0148 | 0.0753 |
| MCTS(sim=200) | MCTS(sim=5000) | 10 | 1 | 8 | 1 | 10.0 | 80.0 | 0.014 | 0.364 |
| MCTS(sim=1000) | MCTS(sim=5000) | 10 | 3 | 7 | 0 | 30.0 | 70.0 | 0.0699 | 0.3321 |

## 2. MCTS vs Minimax

| Agent A | Agent B | Partide | Victorii A | Victorii B | Remize | Rata A (%) | Rata B (%) | Timp/mutare A (s) | Timp/mutare B (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MCTS(sim=200) | Minimax(d=3) | 10 | 1 | 9 | 0 | 10.0 | 90.0 | 0.0144 | 0.0048 |
| MCTS(sim=1000) | Minimax(d=4) | 10 | 2 | 8 | 0 | 20.0 | 80.0 | 0.0638 | 0.0159 |
| MCTS(sim=1000) | Minimax(d=5) | 10 | 2 | 8 | 0 | 20.0 | 80.0 | 0.0653 | 0.0515 |
| MCTS(sim=5000) | Minimax(d=5) | 10 | 7 | 3 | 0 | 70.0 | 30.0 | 0.3131 | 0.0435 |
