def create_grid_graph(size: int = 9) -> dict[tuple[int, int], set[tuple[int, int]]]:
    """ create an undirected 4-connected grid graph of size x size """
    # four cardinal movement deltas
    directions = ((-1, 0), (1, 0), (0, -1), (0, 1))

    return {
        (r, c): {
            (r + dr, c + dc)
            for dr, dc in directions
            if 0 <= r + dr < size and 0 <= c + dc < size
        }
        for r in range(size)
        for c in range(size)
    }


def remove_edge(
    graph: dict[tuple[int, int], set[tuple[int, int]]],
    u: tuple[int, int],
    v: tuple[int, int],
) -> None:
    """ remove an undirected edge between vertices u and v """
    # discard avoids key errors if an edge is already absent
    graph[u].discard(v)
    graph[v].discard(u)


def can_reach_row(
    graph: dict[tuple[int, int], set[tuple[int, int]]],
    start: tuple[int, int],
    target_row: int,
) -> bool:
    """ check whether a path exists from start to any cell in target_row """
    if start not in graph:
        return False

    # breadth-first search from start to target_row
    queue = [start]
    visited = {start}

    idx = 0
    while idx < len(queue):
        curr = queue[idx]
        idx += 1

        if curr[0] == target_row:
            return True

        for nxt in graph[curr]:
            if nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)

    return False


def has_paths_for_points(
    graph: dict[tuple[int, int], set[tuple[int, int]]],
    p1: tuple[int, int],
    p2: tuple[int, int],
) -> bool:
    """ check whether both players can still reach their target rows """
    p1_can_reach = can_reach_row(graph, p1, 8)
    p2_can_reach = can_reach_row(graph, p2, 0)
    return p1_can_reach and p2_can_reach


def step(
    graph: dict[tuple[int, int], set[tuple[int, int]]],
    pos: tuple[int, int],
    dest: tuple[int, int],
    opponent_pos: tuple[int, int],
) -> tuple[bool, tuple[int, int]]:
    """ check if a step, straight jump, or sidestep jump to dest is valid """
    if dest == opponent_pos or dest not in graph:
        return False, pos

    # standard 1-cell move
    if dest in graph.get(pos, ()):
        return True, dest

    # jump over an adjacent opponent
    if opponent_pos in graph.get(pos, ()):
        dr = opponent_pos[0] - pos[0]
        dc = opponent_pos[1] - pos[1]

        # straight jump behind opponent
        straight_jump = (opponent_pos[0] + dr, opponent_pos[1] + dc)
        if straight_jump in graph.get(opponent_pos, ()):
            if dest == straight_jump:
                return True, dest
        else:
            # perpendicular sidestep when straight jump is blocked
            if dr != 0:
                side_cells = (
                    (opponent_pos[0], opponent_pos[1] - 1),
                    (opponent_pos[0], opponent_pos[1] + 1),
                )
            else:
                side_cells = (
                    (opponent_pos[0] - 1, opponent_pos[1]),
                    (opponent_pos[0] + 1, opponent_pos[1]),
                )

            for side in side_cells:
                if side in graph.get(opponent_pos, ()) and dest == side:
                    return True, dest

    return False, pos


def wall(
    state: dict,
    dest: tuple[int, int],
    direction: int,
) -> bool:
    """ validate and place a wall (direction=0 -> vertical, direction=1 -> horizontal) """
    r, c = dest
    graph = state["graph"]
    p1 = state["p1"]
    p2 = state["p2"]
    occupied_walls = state["occupied_walls"]

    # check wall anchor bounds for a 2-cell wall
    if not (0 <= r < 8 and 0 <= c < 8):
        return False

    # prevent exact overlap and crossing at the same anchor
    if (r, c, direction) in occupied_walls or (r, c, 1 - direction) in occupied_walls:
        return False

    # prevent partial overlap with adjacent collinear walls
    if direction == 0:
        if (r - 1, c, 0) in occupied_walls or (r + 1, c, 0) in occupied_walls:
            return False
    else:
        if (r, c - 1, 1) in occupied_walls or (r, c + 1, 1) in occupied_walls:
            return False

    # test wall placement on a temporary copy of the graph
    temp_graph = {vertex: neighbors.copy() for vertex, neighbors in graph.items()}

    # vertical wall cuts two horizontal edges
    if direction == 0:
        a_11 = (r, c)
        a_12 = (r, c + 1)
        a_21 = (r + 1, c)
        a_22 = (r + 1, c + 1)

        if a_12 in temp_graph.get(a_11, ()) and a_22 in temp_graph.get(a_21, ()):
            remove_edge(temp_graph, a_11, a_12)
            remove_edge(temp_graph, a_21, a_22)
        else:
            return False

    # horizontal wall cuts two vertical edges
    else:
        a_11 = (r, c)
        a_21 = (r + 1, c)
        a_12 = (r, c + 1)
        a_22 = (r + 1, c + 1)

        if a_21 in temp_graph.get(a_11, ()) and a_22 in temp_graph.get(a_12, ()):
            remove_edge(temp_graph, a_11, a_21)
            remove_edge(temp_graph, a_12, a_22)
        else:
            return False

    # both players must keep at least one path to their target row
    if has_paths_for_points(temp_graph, p1, p2):
        state["graph"] = temp_graph
        occupied_walls.add((r, c, direction))
        return True

    return False


# direction=0 -> vertical, direction=1 -> horizontal, action=0 -> step, action=1 -> wall
def move(
    state: dict,
    dest: tuple[int, int],
    action: int = 0,
    direction: int = 0,
) -> bool:
    """ perform one turn action: step or place a wall """
    # active player flag: 1 for p1, 0 for p2
    player = state["turn"]

    if player:
        # place wall for p1
        if action:
            if state["walls_left_p1"] > 0 and wall(state, dest, direction):
                state["walls_left_p1"] -= 1
                state["turn"] = 0
                return True
            return False
        # step for p1
        else:
            ok, new_pos = step(state["graph"], state["p1"], dest, state["p2"])
            if ok:
                state["p1"] = new_pos
                state["turn"] = 0
                return True
            return False

    else:
        # place wall for p2
        if action:
            if state["walls_left_p2"] > 0 and wall(state, dest, direction):
                state["walls_left_p2"] -= 1
                state["turn"] = 1
                return True
            return False
        # step for p2
        else:
            ok, new_pos = step(state["graph"], state["p2"], dest, state["p1"])
            if ok:
                state["p2"] = new_pos
                state["turn"] = 1
                return True
            return False