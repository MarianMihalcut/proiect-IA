# Rezultate experimente Connect Four

## 1. MCTS vs MCTS (50 / 200 / 1000 / 5000 simulări)

| Agent A | Agent B | Partide | Victorii A | Victorii B | Remize | Rata A (%) | Rata B (%) | Timp/mutare A (s) | Timp/mutare B (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MCTS(sim=50) | MCTS(sim=200) | 30 | 2 | 28 | 0 | 6.7 | 93.3 | 0.001 | 0.0041 |
| MCTS(sim=50) | MCTS(sim=1000) | 30 | 0 | 30 | 0 | 0.0 | 100.0 | 0.0012 | 0.022 |
| MCTS(sim=50) | MCTS(sim=5000) | 30 | 0 | 30 | 0 | 0.0 | 100.0 | 0.0013 | 0.1227 |
| MCTS(sim=200) | MCTS(sim=1000) | 30 | 5 | 23 | 2 | 16.7 | 76.7 | 0.0038 | 0.0188 |
| MCTS(sim=200) | MCTS(sim=5000) | 30 | 2 | 28 | 0 | 6.7 | 93.3 | 0.005 | 0.1072 |
| MCTS(sim=1000) | MCTS(sim=5000) | 30 | 8 | 22 | 0 | 26.7 | 73.3 | 0.0195 | 0.096 |

## 2. MCTS vs Minimax

| Agent A | Agent B | Partide | Victorii A | Victorii B | Remize | Rata A (%) | Rata B (%) | Timp/mutare A (s) | Timp/mutare B (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MCTS(sim=200) | Minimax(d=3) | 30 | 8 | 22 | 0 | 26.7 | 73.3 | 0.0041 | 0.0019 |
| MCTS(sim=1000) | Minimax(d=4) | 30 | 11 | 19 | 0 | 36.7 | 63.3 | 0.0185 | 0.0066 |
| MCTS(sim=1000) | Minimax(d=5) | 30 | 13 | 17 | 0 | 43.3 | 56.7 | 0.0187 | 0.0175 |
| MCTS(sim=5000) | Minimax(d=5) | 30 | 20 | 10 | 0 | 66.7 | 33.3 | 0.0915 | 0.0174 |
