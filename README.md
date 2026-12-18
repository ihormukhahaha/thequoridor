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