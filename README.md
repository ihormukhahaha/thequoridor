# The Quoridor (Concept & Prototype)

This repository presents a **concept and playable prototype** of Quoridor, not a finished production release. The goal is to demonstrate how the game mechanics can work in practice: representing the 9×9 board as an undirected graph, validating moves and jumps, enforcing wall placement rules with path reachability checks, and pairing the engine with a lightweight Flask/SVG web board.

- **Authorship note**: the backend and core game logic (`game_logic.py`, `game_state.py`, `main.py`) were implemented manually by me; the frontend prototype (`templates/index.html`) was built with AI assistance to test moves, wall previews, and turn flow.
- **Documentation PDF**: [thequoridor.pdf](./thequoridor.pdf)

## Core Idea & Graph Model
- **Board graph (`game_logic.py`)**: 9×9 4-connected grid stored as an adjacency dictionary (`dict[tuple[int, int], set[tuple[int, int]]]`). Walls remove undirected edges on a temporary copy of the graph.
- **Movement & jumps (`step`)**: standard 1-cell moves, straight jumps over an adjacent opponent, and perpendicular sidestep jumps when the straight cell is blocked.
- **Wall validation (`wall`)**: anchor bounds (`0..7`), overlap/crossing/collinear checks against `occupied_walls`, and BFS reachability (`can_reach_row`, `has_paths_for_points`) so neither player can be completely trapped.
- **State & turn flow (`game_state.py`)**: initial state setup (including randomized starting turn) and goal-row win checks (`row 8` for `p1`, `row 0` for `p2`).
- **Web demo (`main.py`, `templates/index.html`)**: minimal Flask API and SVG board with wall racks above/below the grid and hover wall previews.

## Visuals & Diagrams

### 1. Graph & Wall-Cut Check

```mermaid
flowchart LR
Grid["9×9 Undirected Grid Graph<br/>(adjacency sets)"] --> Anchor{"Anchor (r, c) in 0..7<br/>& no overlap / crossing / collinear"}
Anchor -->|Invalid| Reject["Return False"]
Anchor -->|Valid| Temp["Copy graph to temp_graph"]
Temp --> Cut["Remove 2 edges<br/>(vertical: 2 horiz. / horiz.: 2 vert.)"]
Cut --> BFS["BFS reachability<br/>p1 -> row 8, p2 -> row 0"]
BFS -->|Both reachable| Commit["Save temp_graph &<br/>add to occupied_walls"]
BFS -->|Path blocked| Reject
```

### 2. Turn & Move Execution Flow

```mermaid
sequenceDiagram
participant UI as Browser UI (SVG / AI prototype)
participant API as Flask API (main.py)
participant State as Game State (game_state.py)
participant Logic as Graph Logic (game_logic.py)

UI->>API: POST /api/move (dest, action, direction)
API->>State: get_winner(state)
API->>Logic: move(state, dest, action, direction)
alt action == 0 (step / jump)
Logic-->>API: update p1/p2 & flip turn
else action == 1 (wall)
Logic-->>API: validate, BFS check, update graph, walls_left & flip turn
end
API-->>UI: JSON state + ok/error
```

<!-- Optional exported assets (add PNG/SVG files to assets/):
![Graph checks](assets/graph_checks.png)
![Board preview](assets/board_ui.png)
-->

## Run Locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Open http://127.0.0.1:5000.