import csv
import random
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

from model.connect4 import ConnectFour
from model.session import MCTS, MINIMAX, run_search

RESULTS_DIR = Path("results")

@dataclass(frozen=True)
class Agent:
    algorithm: str
    limit: int

    @property
    def label(self) -> str:
        unit = "sim" if self.algorithm == MCTS else "d"
        return f"{self.algorithm}({unit}={self.limit})"

def play_match(agent_p1: Agent, agent_p2: Agent) -> tuple[int | None, float, int, float, int]:
    """
    Joacă o partidă completă între agent_p1 (P1) și agent_p2 (P2).
    Returnează: (winner, time_p1, moves_p1, time_p2, moves_p2).
    """
    game = ConnectFour()
    agents = {ConnectFour.PLAYER_1: agent_p1, ConnectFour.PLAYER_2: agent_p2}
    total_time = {ConnectFour.PLAYER_1: 0.0, ConnectFour.PLAYER_2: 0.0}
    moves_count = {ConnectFour.PLAYER_1: 0, ConnectFour.PLAYER_2: 0}

    while not game.is_terminal():
        player = game.current_player()
        agent = agents[player]
        result = run_search(agent.algorithm, game, agent.limit)
        total_time[player] += result.seconds
        moves_count[player] += 1
        game.play(result.move)

    return (
        game.winner(),
        total_time[ConnectFour.PLAYER_1],
        moves_count[ConnectFour.PLAYER_1],
        total_time[ConnectFour.PLAYER_2],
        moves_count[ConnectFour.PLAYER_2],
    )

def evaluate_pair(a: Agent, b: Agent, games_per_side: int) -> dict:
    """
    Joacă 2 * games_per_side partide:
    - `games_per_side` cu A ca PLAYER_1 și B ca PLAYER_2
    - `games_per_side` cu B ca PLAYER_1 și A ca PLAYER_2
    """
    wins_a = wins_b = draws = 0
    time_a = time_b = 0.0
    moves_a = moves_b = 0

    for i in range(games_per_side):
        # 1) A este P1, B este P2
        winner, t1, m1, t2, m2 = play_match(a, b)
        time_a += t1
        moves_a += m1
        time_b += t2
        moves_b += m2
        if winner == ConnectFour.PLAYER_1:
            wins_a += 1
        elif winner == ConnectFour.PLAYER_2:
            wins_b += 1
        else:
            draws += 1

        # 2) B este P1, A este P2
        winner, t1, m1, t2, m2 = play_match(b, a)
        time_b += t1
        moves_b += m1
        time_a += t2
        moves_a += m2
        if winner == ConnectFour.PLAYER_1:
            wins_b += 1
        elif winner == ConnectFour.PLAYER_2:
            wins_a += 1
        else:
            draws += 1

        print(f"  [{a.label} vs {b.label}] runda {i + 1}/{games_per_side} gata", flush=True)

    total_games = 2 * games_per_side
    return {
        "Agent A": a.label,
        "Agent B": b.label,
        "Partide": total_games,
        "Victorii A": wins_a,
        "Victorii B": wins_b,
        "Remize": draws,
        "Rata A (%)": round(100 * wins_a / total_games, 1),
        "Rata B (%)": round(100 * wins_b / total_games, 1),
        "Timp/mutare A (s)": round(time_a / max(moves_a, 1), 4),
        "Timp/mutare B (s)": round(time_b / max(moves_b, 1), 4),
    }

def save_csv(rows: list[dict], path: Path) -> None:
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

def to_markdown_table(rows: list[dict]) -> str:
    if not rows:
        return ""
    headers = list(rows[0].keys())
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(row[h]) for h in headers) + " |")
    return "\n".join(lines)

def main() -> None:
    random.seed(42)  # pentru reproductibilitate
    RESULTS_DIR.mkdir(exist_ok=True)

    # 1. Experimente MCTS vs MCTS (50 / 200 / 1000 / 5000)
    mcts_levels = [50, 200, 1000, 5000]
    mcts_games_per_side = 15  # 30 de partide per pereche
    print("=== Experimente MCTS vs MCTS ===")
    mcts_rows = [
        evaluate_pair(Agent(MCTS, a), Agent(MCTS, b), mcts_games_per_side)
        for a, b in combinations(mcts_levels, 2)
    ]
    save_csv(mcts_rows, RESULTS_DIR / "mcts_vs_mcts.csv")

    # 2. Experimente MCTS vs Minimax
    mcts_vs_mm_pairs = [
        (Agent(MCTS, 200), Agent(MINIMAX, 3)),
        (Agent(MCTS, 1000), Agent(MINIMAX, 4)),
        (Agent(MCTS, 1000), Agent(MINIMAX, 5)),
        (Agent(MCTS, 5000), Agent(MINIMAX, 5)),
    ]
    mm_games_per_side = 15  # 30 de partide per pereche
    print("\n=== Experimente MCTS vs Minimax ===")
    mm_rows = [
        evaluate_pair(a, b, mm_games_per_side)
        for a, b in mcts_vs_mm_pairs
    ]
    save_csv(mm_rows, RESULTS_DIR / "mcts_vs_minimax.csv")

    # 3. Export complet in Markdown
    report = (
        "# Rezultate experimente Connect Four\n\n"
        "## 1. MCTS vs MCTS (50 / 200 / 1000 / 5000 simulări)\n\n"
        + to_markdown_table(mcts_rows)
        + "\n\n## 2. MCTS vs Minimax\n\n"
        + to_markdown_table(mm_rows)
        + "\n"
    )
    (RESULTS_DIR / "REZULTATE.md").write_text(report, encoding="utf-8")
    print("\n" + report)
    print(f"Rezultatele au fost salvate în folderul '{RESULTS_DIR}/'.")


if __name__ == "__main__":
    main()