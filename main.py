from flask import Flask, jsonify, render_template, request

from game_logic import move
from game_state import create_initial_state, get_winner

app = Flask(__name__)
# single in-memory game state for local two-player play
state = create_initial_state()


def serialize_state(game_state: dict) -> dict:
    """ convert python state into json-safe payload for the browser """
    graph = game_state["graph"]
    # collect blocked edges so svg can draw walls accurately
    blocked_h = []
    blocked_v = []

    for r in range(9):
        for c in range(9):
            pos = (r, c)
            if r > 0 and (r - 1, c) not in graph.get(pos, ()):
                blocked_h.append([r, c])
            if c < 8 and (r, c + 1) not in graph.get(pos, ()):
                blocked_v.append([r, c])

    return {
        "p1": list(game_state["p1"]),
        "p2": list(game_state["p2"]),
        "walls_left_p1": game_state["walls_left_p1"],
        "walls_left_p2": game_state["walls_left_p2"],
        "turn": game_state["turn"],
        "winner": get_winner(game_state),
        "occupied_walls": [list(w) for w in sorted(game_state["occupied_walls"])],
        "blocked_h": blocked_h,
        "blocked_v": blocked_v,
    }


@app.get("/")
def index():
    """ render single-page quoridor board """
    return render_template("index.html")


@app.get("/api/state")
def api_state():
    """ return current game state """
    return jsonify(serialize_state(state))


@app.post("/api/move")
def api_move():
    """ apply a step or wall action to the current game state """
    data = request.get_json(force=True)
    dest = (int(data["r"]), int(data["c"]))
    action = int(data.get("action", 0))
    direction = int(data.get("direction", 0))

    if get_winner(state) is not None:
        return jsonify({"ok": False, "error": "Game is already over", "state": serialize_state(state)}), 400

    ok = move(state, dest, action=action, direction=direction)
    return jsonify({
        "ok": ok,
        "error": None if ok else "Illegal move",
        "state": serialize_state(state),
    })


@app.post("/api/reset")
def api_reset():
    """ reset the game to initial state """
    global state
    state = create_initial_state()
    return jsonify({"ok": True, "state": serialize_state(state)})


if __name__ == "__main__":
    app.run(debug=True)