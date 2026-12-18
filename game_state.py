import random
from typing import Optional

from game_logic import create_grid_graph


def create_initial_state() -> dict:
    """ create initial state dictionary for a 9x9 quoridor game """
    # initialize board graph, starting positions, walls, and random starting turn
    return {
        "graph": create_grid_graph(9),
        "p1": (0, 4),
        "p2": (8, 4),
        "walls_left_p1": 10,
        "walls_left_p2": 10,
        "occupied_walls": set(),
        "turn": random.choice([0, 1]),
    }


def get_winner(state: dict) -> Optional[int]:
    """ return 1 if p1 wins, 0 if p2 wins, or None if game is ongoing """
    # p1 starts at row 0 and aims for row 8
    if state["p1"][0] == 8:
        return 1

    # p2 starts at row 8 and aims for row 0
    if state["p2"][0] == 0:
        return 0

    return None